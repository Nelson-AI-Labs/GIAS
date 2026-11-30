# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The GIAS Authors

"""
Shared HTTP client for external APIs: retries with backoff (#27).

    from core.utils.http_client import http_get, http_post
    response = http_get(url, params=..., headers=..., timeout=15)

Drop-in for requests.get / requests.post. Rate limits (429) and server errors
(5xx) are retried up to MAX_RETRIES times, waiting 1 s, 2 s, 4 s, or what the
server's Retry-After header asks (seconds or HTTP date), capped at
MAX_RETRY_AFTER_S so one slow server cannot hang a search. After the last try
the final response is returned unchanged, so callers' raise_for_status() and
status checks behave as before.

Not used by Tavily: its 429 can mean "credits exhausted", which retrying
cannot fix, and it classifies its 429s itself.
"""

import threading

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

MAX_RETRIES = 3
BACKOFF_FACTOR = 1          # waits 1 s, 2 s, 4 s between tries
MAX_RETRY_AFTER_S = 30
RETRY_STATUSES = (429, 500, 502, 503, 504)


class _CappedRetry(Retry):
    """Retry that honours Retry-After but never waits longer than MAX_RETRY_AFTER_S."""

    def get_retry_after(self, response):
        seconds = super().get_retry_after(response)
        return None if seconds is None else min(seconds, MAX_RETRY_AFTER_S)


def _retry_policy() -> Retry:
    return _CappedRetry(
        total=MAX_RETRIES,
        backoff_factor=BACKOFF_FACTOR,
        status_forcelist=RETRY_STATUSES,
        allowed_methods=frozenset({"GET", "POST", "HEAD"}),  # these APIs' POSTs are searches
        respect_retry_after_header=True,
        raise_on_status=False,  # hand the last response back instead of raising
    )


# One session per thread: requests.Session is not guaranteed thread-safe, and the
# data-aggregation and extraction pipelines call APIs from worker threads.
_local = threading.local()


def _session() -> requests.Session:
    session = getattr(_local, "session", None)
    if session is None:
        session = requests.Session()
        adapter = HTTPAdapter(max_retries=_retry_policy())
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        _local.session = session
    return session


def http_get(url: str, **kwargs) -> requests.Response:
    return _session().get(url, **kwargs)


def http_post(url: str, **kwargs) -> requests.Response:
    return _session().post(url, **kwargs)
