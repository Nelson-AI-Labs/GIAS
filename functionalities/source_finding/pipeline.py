#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The GIAS Authors
"""
Aquatic Species Source Finding Pipeline
A Haystack Pipeline-based approach for sequential source discovery workflow.

APIs run per search term:
  - Semantic Scholar:  broad academic coverage with citation metrics
  - Europe PMC:        life sciences + USDA agricultural research
  - OpenAlex:          250M+ works, open-access focused, topic-filtered
  - DOAJ:              AIS-specialist journals (management-core topics only)
  - Google Scholar:    opt-in via include_google_scholar=True (2 calls/run cap)
  - Tavily:            grey literature, institutional reports, government sites
"""

import logging
import threading
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import List, Dict, Any, Optional

# Haystack imports
from haystack import component, Pipeline

# Import all search functions
from functionalities.source_finding.api.tavily_search import (
    tavily_search_json,
    build_grey_lit_query,
    _GREY_LIT_DOMAINS,
    _DOMAIN_TO_INSTITUTION,
    _EXCLUDE_FROM_TAVILY,
)
from functionalities.source_finding.api.semantic_scholar_search import semantic_scholar_search_json
from functionalities.source_finding.api._common import extract_domain
from functionalities.source_finding.api.europe_pmc_search import europe_pmc_search_json
from functionalities.source_finding.api.openalex_search import openalex_search_json
from functionalities.source_finding.api.doaj_search import doaj_search_json
from functionalities.source_finding.api.google_scholar_search import google_scholar_search_json
from functionalities.source_finding.agents.relevance_filter import score_relevance
from functionalities.source_finding.paginated_fetch import normalize_doi, apply_filters
from core.registries.topic_registry import StandardTopicRegistry

# Import session-aware cache manager
from core.utils.cache_manager import get_search_results_dir
from core.utils.json_io import write_json_atomic

logger = logging.getLogger(__name__)


# ----------------------------------------------------------------------------
# Concurrent search calls (#95)
# ----------------------------------------------------------------------------
# One topic makes ~11 search terms x 4-5 APIs calls; run them concurrently.
# Per-API caps stay under each service's published limit (checked 2026-12-02):
# Semantic Scholar 1 req/s with a key, Europe PMC 10/s, OpenAlex 10/s without
# a key (in practice bursts of 3+ get 429), DOAJ 2/s. Tests set _SEARCH_WORKERS = 1 while recording (vcrpy).
_SEARCH_WORKERS = 8
_API_SLOTS = {
    "semantic_scholar": threading.Semaphore(3),  # starts still >= 1 s apart
    "europe_pmc": threading.Semaphore(3),
    "openalex": threading.Semaphore(2),  # 3 at once drew burst 429s (2026-12-02)
    "doaj": threading.Semaphore(2),
    "google_scholar": threading.Semaphore(1),
}
# Minimum gap between call starts, per API (rate per second, not open calls).
# OpenAlex without an API key: ~1 req/s per IP in practice (0.3 s apart got half
# refused, 1.1 s apart none; probed 2026-12-02).
_MIN_INTERVAL_S = {"semantic_scholar": 1.0, "openalex": 1.1}
_last_start = {api: 0.0 for api in _MIN_INTERVAL_S}
_start_locks = {api: threading.Lock() for api in _MIN_INTERVAL_S}


def _wait_for_start_slot(api: str) -> None:
    """Space call starts for APIs with a per-second limit."""
    if api not in _MIN_INTERVAL_S:
        return
    with _start_locks[api]:
        wait = _MIN_INTERVAL_S[api] - (time.monotonic() - _last_start[api])
        if wait > 0:
            time.sleep(wait)
        _last_start[api] = time.monotonic()

# Google Scholar: capped at the first 2 search terms per run to protect the
# SerpAPI free quota (100 credits/month).
_GS_TERM_CAP = 2
_GS_RESULT_CAP = 5


def _search_one_api(api: str, search_term: str, species_name: str,
                    research_topic: str, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    """One search call to one API; returns its results tagged with the query, [] on failure."""
    full_query = f'"{species_name}" {search_term}'
    year_min, year_max = filters.get("year_min"), filters.get("year_max")
    include_grey = filters.get("include_grey_literature", True)
    with _API_SLOTS[api]:
        _wait_for_start_slot(api)
        try:
            if api == "semantic_scholar":
                data = semantic_scholar_search_json(
                    query=full_query, research_topic=research_topic, year_min=year_min,
                    year_max=year_max, include_grey=include_grey, limit=10)
            elif api == "europe_pmc":
                data = europe_pmc_search_json(
                    query=full_query, page_size=10, year_min=year_min, year_max=year_max,
                    open_access_only=filters.get("open_access_only", False), include_grey=include_grey)
            elif api == "openalex":
                data = openalex_search_json(
                    query=full_query, research_topic=research_topic, year_min=year_min,
                    year_max=year_max, limit=10)
            elif api == "doaj":
                data = doaj_search_json(
                    query=full_query, research_topic=research_topic, year_min=year_min,
                    year_max=year_max, limit=10)
            else:
                data = google_scholar_search_json(
                    query=full_query, research_topic=research_topic, year_min=year_min,
                    year_max=year_max, limit=_GS_RESULT_CAP)
        except Exception as e:
            logger.warning("%s failed for '%s': %s", api, search_term, e)
            return []
    if "error" in data:
        return []
    results = data.get("results", [])
    for r in results:
        r["search_term_used"] = search_term
        r["full_query_used"] = full_query
        r["species_context"] = species_name
    return results


# ============================================================================
# COMPONENT: SEARCH EXECUTOR
# ============================================================================

@component
class SearchExecutorComponent:
    """
    Pipeline component that executes search terms across all configured APIs
    and caches results per API.

    APIs: Semantic Scholar, Europe PMC, OpenAlex, DOAJ (management-core only),
    Google Scholar (opt-in, 2-call cap), Tavily (grey literature, disabled by default).

    Results are deduplicated by DOI; papers found by multiple APIs have their
    source_api field merged into a list (e.g. ["semantic_scholar", "openalex"]).
    """

    def __init__(self, enable_caching: bool = True):
        """`enable_caching` toggles reuse of previously discovered sources across runs."""
        self.enable_caching = enable_caching

    # ------------------------------------------------------------------
    # Output type signature
    # ------------------------------------------------------------------
    @component.output_types(
        search_results=List[Dict[str, Any]],
        total_results=int,
        api_breakdown=Dict[str, Any],
    )
    def run(
        self,
        search_terms: List[str],
        species_name: str,
        research_topic: str = "",
        search_filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Execute search terms across all three APIs, deduplicate, and cache.

        Args:
            search_terms:    List of search terms to execute
            species_name:    Species name for context and query construction
            research_topic:  Research topic for metadata/caching
            search_filters:  Optional filter dict with keys:
                               year_min, year_max, min_citations,
                               open_access_only, include_grey_literature

        Returns:
            Dict with search_results, total_results, cache_filepath, api_breakdown
        """
        filters = search_filters or {}

        ss_results: List[Dict[str, Any]] = []
        pmc_results: List[Dict[str, Any]] = []
        tv_results: List[Dict[str, Any]] = []
        oa_results: List[Dict[str, Any]] = []
        doaj_results: List[Dict[str, Any]] = []
        gs_results: List[Dict[str, Any]] = []

        # Resolve topic priority tier for DOAJ guard (management-core only)
        topic_def = StandardTopicRegistry.get_topic(research_topic)
        is_management_core = topic_def and getattr(topic_def, "priority_tier", "") == "management_core"

        # Google Scholar: always runs, capped at first 2 search terms per run
        # to protect the SerpAPI free quota (100 credits/month).

        # Every (API, search term) call runs concurrently; per-API caps keep each
        # service within its published rate limit (#95).
        calls = []
        for i, search_term in enumerate(search_terms):
            calls += [("semantic_scholar", search_term), ("europe_pmc", search_term), ("openalex", search_term)]
            if is_management_core:
                calls.append(("doaj", search_term))
            if i < _GS_TERM_CAP:
                calls.append(("google_scholar", search_term))
        buckets = {"semantic_scholar": ss_results, "europe_pmc": pmc_results, "openalex": oa_results,
                   "doaj": doaj_results, "google_scholar": gs_results}
        with ThreadPoolExecutor(max_workers=_SEARCH_WORKERS) as pool:
            futures = [(api, pool.submit(_search_one_api, api, term, species_name, research_topic, filters))
                       for api, term in calls]
            for api, future in futures:  # submission order keeps results deterministic
                buckets[api].extend(future.result())
        gs_search_count = sum(1 for api, _ in calls if api == "google_scholar")
        if gs_search_count:
            logger.info("Google Scholar: %d results (credit %d/%d used this run)",
                        len(gs_results), gs_search_count, _GS_TERM_CAP)

        # -- Tavily: one call per topic run (1 credit), never per search term --
        try:
            grey_query = build_grey_lit_query(species_name, research_topic)
            domains = _GREY_LIT_DOMAINS.get(research_topic, [])
            data = tavily_search_json(
                query=grey_query,
                max_results=5,
                search_depth="basic",
                include_answer=False,
                include_domains=domains if domains else None,
                exclude_domains=_EXCLUDE_FROM_TAVILY,
            )
            if "error" not in data:
                for r in data.get("results", []):
                    enhanced = self._normalise_tavily_result(r, grey_query, grey_query, species_name)
                    tv_results.append(enhanced)
            elif data.get("error") == "credits_exhausted":
                logger.warning("Tavily credits exhausted — grey literature skipped for this run")

            # Post-process: drop any results from excluded domains.
            # exclude_domains in the API call is best-effort only — Tavily does
            # not guarantee it, so we filter here as a reliable safety net.
            tv_results = [
                r for r in tv_results
                if r.get("domain") not in _EXCLUDE_FROM_TAVILY
            ]

            # Title-based dedup: the same paper can appear from multiple hosts
            # (e.g., publisher site + ResearchGate mirror). Tavily results have
            # doi=None so URL-based dedup misses these. Results arrive ordered
            # by score, so keeping the first occurrence keeps the best-scored one.
            seen_titles: set = set()
            deduped_tv: list = []
            for r in tv_results:
                norm_title = r.get("title", "").strip().lower().rstrip(".")
                if norm_title and norm_title in seen_titles:
                    continue
                seen_titles.add(norm_title)
                deduped_tv.append(r)
            tv_results = deduped_tv
        except Exception as e:
            logger.warning("Tavily failed: %s", e)

        # Initial-run selection per API (#97): dedup, apply user filters, take the
        # most-cited _SCORE_POOL candidates, score them all for relevance in one
        # concurrent batch, then keep the top _FREE_API_CAP with relevant papers
        # first. Ranking by citations alone, then capping before scoring, let
        # highly cited generic papers crowd out species-specific ones.
        # Credit-metered (GS / Tavily): capped at 5; they run once per topic and
        # are never re-queried by "Show more sources".
        _FREE_API_CAP = 4
        _CREDIT_API_CAP = 5
        _SCORE_POOL = 8

        def _candidates(results, pool, by_citations=True):
            results = apply_filters(_deduplicate(results), filters)
            if by_citations:
                results.sort(key=lambda r: r.get("citation_count") or 0, reverse=True)
            return results[:pool]

        pools = {
            "ss": _candidates(ss_results, _SCORE_POOL),
            "pmc": _candidates(pmc_results, _SCORE_POOL),
            "oa": _candidates(oa_results, _SCORE_POOL),
            "doaj": _candidates(doaj_results, _SCORE_POOL, by_citations=False),
            "gs": _candidates(gs_results, _CREDIT_API_CAP, by_citations=False),
        }
        score_relevance([r for pool in pools.values() for r in pool] + tv_results,
                        species_name, research_topic)  # scores in place

        def _keep(pool, cap):
            # Stable sort: relevant first, citation order kept within each group.
            return sorted(pool, key=lambda r: bool(r.get("is_low_confidence")))[:cap]

        ss_results = _keep(pools["ss"], _FREE_API_CAP)
        pmc_results = _keep(pools["pmc"], _FREE_API_CAP)
        oa_results = _keep(pools["oa"], _FREE_API_CAP)
        doaj_results = _keep(pools["doaj"], _FREE_API_CAP)
        gs_results = _keep(pools["gs"], _CREDIT_API_CAP)

        # -- E6.3: Management relevance sort (management-core topics only) --
        # After relevance scoring, re-sort each API pool so management-applicable
        # papers bubble to the top. This ensures the highest-signal papers appear
        # first in the cached results and in the source-management UI.
        # Sort key: (is_low_confidence, not management_applicable) — False < True,
        # so confident management papers rank first; low-confidence/ecology-only last.
        if is_management_core:
            def _mgmt_sort_key(r: Dict[str, Any]) -> tuple:
                low_conf = r.get("is_low_confidence", False)
                not_mgmt = not r.get("management_applicable", True)
                return (low_conf, not_mgmt)
            for pool in [ss_results, pmc_results, oa_results, doaj_results, gs_results]:
                pool.sort(key=_mgmt_sort_key)

        # -- Deduplicate and merge all APIs --
        all_results = _deduplicate(ss_results + pmc_results + oa_results + doaj_results + gs_results + tv_results)

        # -- Caching (abstract already stripped by score_relevance) --
        api_cache_paths = self._cache_results(
            ss_results, pmc_results, tv_results, oa_results, doaj_results, gs_results,
            species_name, research_topic, search_terms,
        )

        api_breakdown = {
            "semantic_scholar": {
                "count": len(ss_results),
                "cache_filepath": api_cache_paths.get("semantic_scholar", ""),
            },
            "europe_pmc": {
                "count": len(pmc_results),
                "cache_filepath": api_cache_paths.get("europe_pmc", ""),
            },
            "openalex": {
                "count": len(oa_results),
                "cache_filepath": api_cache_paths.get("openalex", ""),
            },
            "doaj": {
                "count": len(doaj_results),
                "cache_filepath": api_cache_paths.get("doaj", ""),
            },
            "google_scholar": {
                "count": len(gs_results),
                "cache_filepath": api_cache_paths.get("google_scholar", ""),
            },
            "tavily": {
                "count": len(tv_results),
                "cache_filepath": api_cache_paths.get("tavily", ""),
            },
        }

        return {
            "search_results": all_results,
            "total_results": len(all_results),
            "api_breakdown": api_breakdown,
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _normalise_tavily_result(
        self,
        r: Dict[str, Any],
        search_term: str,
        full_query: str,
        species_name: str,
    ) -> Dict[str, Any]:
        """Convert a raw Tavily result into the standardised schema."""
        domain = extract_domain(r.get("url", ""))
        return {
            "title": r.get("title") or "",
            "url": r.get("url") or "",
            "domain": domain,
            "score": r.get("score") or 0.0,
            "source_api": "tavily",
            "doi": None,
            "has_pdf": False,
            "pdf_url": None,
            "publication_year": None,
            "journal_name": _DOMAIN_TO_INSTITUTION.get(domain),  # institution name
            "citation_count": None,
            "content_category": "web_search",
            "_abstract": r.get("content") or "",  # stripped after relevance scoring
            "search_term_used": search_term,
            "full_query_used": full_query,
            "species_context": species_name,
        }

    def _cache_results(
        self,
        ss_results: List[Dict[str, Any]],
        pmc_results: List[Dict[str, Any]],
        tv_results: List[Dict[str, Any]],
        oa_results: List[Dict[str, Any]],
        doaj_results: List[Dict[str, Any]],
        gs_results: List[Dict[str, Any]],
        species_name: str,
        research_topic: str,
        search_terms: List[str],
    ) -> Dict[str, str]:
        """Write per-API cache files into subdirectories and return {api: path}."""
        if not self.enable_caching:
            return {}

        api_cache_paths: Dict[str, str] = {}
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_species = species_name.replace(" ", "_").replace(".", "")

        try:
            base_dir = get_search_results_dir()

            api_data = {
                "semantic_scholar": ss_results,
                "europe_pmc": pmc_results,
                "openalex": oa_results,
                "doaj": doaj_results,
                "google_scholar": gs_results,
                "tavily": tv_results,
            }

            for api_name, results in api_data.items():
                if not results:
                    continue
                api_dir = base_dir / api_name
                api_dir.mkdir(parents=True, exist_ok=True)
                filename = f"{api_name}_search_results_{safe_species}_{timestamp}.json"
                filepath = str(api_dir / filename)
                _write_cache_file(
                    filepath,
                    species=species_name,
                    research_topic=research_topic,
                    search_terms=search_terms,
                    api=api_name,
                    results=results,
                )
                api_cache_paths[api_name] = filepath

        except Exception as e:
            logger.warning("Caching failed: %s", e)

        return api_cache_paths


# ============================================================================
# DEDUPLICATION
# ============================================================================

def _deduplicate(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Deduplicate results by DOI, then by URL for no-DOI entries.

    - Same DOI across multiple APIs/search terms: merge into one entry, accumulate source_api.
    - No DOI: deduplicate by URL instead (handles SS papers returned by multiple search terms).
    - No DOI and no URL: always kept (rare edge case).
    """
    seen_doi: Dict[str, Dict[str, Any]] = {}
    seen_url: Dict[str, Dict[str, Any]] = {}

    def _merge_api(existing: Dict[str, Any], incoming: Dict[str, Any]) -> None:
        """Accumulate source_api from incoming into existing."""
        api = incoming.get("source_api")
        new_apis = [api] if isinstance(api, str) else (api or [])
        for a in new_apis:
            if a not in existing["source_api"]:
                existing["source_api"].append(a)

    def _to_list_entry(result: Dict[str, Any]) -> Dict[str, Any]:
        entry = result.copy()
        api = entry.get("source_api")
        entry["source_api"] = [api] if isinstance(api, str) else (api or [])
        return entry

    for result in results:
        doi = normalize_doi(result.get("doi"))
        url = result.get("url") or ""

        if doi:
            if doi not in seen_doi:
                seen_doi[doi] = _to_list_entry(result)
            else:
                _merge_api(seen_doi[doi], result)
        elif url:
            if url not in seen_url:
                seen_url[url] = _to_list_entry(result)
            else:
                _merge_api(seen_url[url], result)
        else:
            # No DOI, no URL — keep as-is (shouldn't normally occur)
            seen_url[id(result)] = _to_list_entry(result)

    return list(seen_doi.values()) + list(seen_url.values())


# ============================================================================
# CACHE HELPERS
# ============================================================================

def _write_cache_file(
    filepath: str,
    *,
    species: str,
    research_topic: str,
    search_terms: List[str],
    api: str,
    results: List[Dict[str, Any]],
) -> None:
    cache_data = {
        "species": species,
        "research_topic": research_topic,
        "search_terms": search_terms,
        "api": api,
        "timestamp": datetime.now().isoformat(),
        "total_results": len(results),
        "results": results,
    }
    write_json_atomic(filepath, cache_data)


# ============================================================================
# PIPELINE CONSTRUCTION
# ============================================================================

def create_source_finding_pipeline(enable_caching: bool = True) -> Pipeline:
    """
    Create and configure the source finding pipeline.

    Pipeline flow: Search Terms → [Semantic Scholar + Europe PMC + Tavily] → Deduplicated Results
    Search terms are provided externally (from registry or AI agent).

    Returns:
        Configured Pipeline object ready for execution
    """
    pipeline = Pipeline()
    pipeline.add_component(
        "search_executor", SearchExecutorComponent(enable_caching=enable_caching)
    )
    return pipeline


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def run_source_finding_pipeline(
    research_topic: str,
    species_name: str,
    search_terms: Optional[List[str]] = None,
    enable_caching: bool = True,
    search_filters: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Convenience function to run the source finding pipeline with predefined search terms.

    For anchor topics: Search terms should come from StandardTopicRegistry
    For custom topics:  Search terms should come from SearchTermGeneratorAgent (CTS)

    Args:
        research_topic:  Research focus area (for context and caching)
        species_name:    Scientific name of the species (required)
        search_terms:    List of search terms to execute (required)
        enable_caching:  Whether to enable result caching
        search_filters:  Optional filter dict with keys:
                           year_min, year_max, min_citations,
                           open_access_only, include_grey_literature

    Returns:
        Dictionary containing pipeline results with search_results, total_results,
        cache_filepath, and api_breakdown.
    """
    if not search_terms:
        raise ValueError(
            "search_terms must be provided. "
            "Use StandardTopicRegistry.get_search_terms() for anchor topics "
            "or SearchTermGeneratorAgent for custom topics."
        )

    pipeline = create_source_finding_pipeline(enable_caching=enable_caching)

    result = pipeline.run({
        "search_executor": {
            "search_terms": search_terms,
            "species_name": species_name,
            "research_topic": research_topic,
            "search_filters": search_filters or {},
        }
    })

    return result
