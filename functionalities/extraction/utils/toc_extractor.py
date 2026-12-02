#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The GIAS Authors
"""
Document structure for topic analysis: abstract, keywords and section headings,
read from the prepared (OCR) markdown of a source (#90).

Usage:
    from functionalities.extraction.utils.toc_extractor import get_document_structure

    structure = get_document_structure(document["markdown_text"])
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


def extract_abstract_and_keywords(markdown_text: str) -> Optional[str]:
    """
    Extract abstract and keywords sections from markdown text.

    Academic papers almost always contain an abstract and keywords, which
    provide strong signals for topic relevance analysis.

    Args:
        markdown_text: Markdown-formatted text from PDF

    Returns:
        Formatted string with abstract and/or keywords, or None if neither found
    """
    import re

    parts = []

    # --- Extract Abstract ---
    abstract_patterns = [
        r'(?:^|\n)#{1,3}\s*(?:ABSTRACT|Abstract)\s*\n+(.*?)(?=\n#{1,3}\s|\n(?:Keywords|KEYWORDS|Key\s*words|KEY\s*WORDS))',
        r'(?:^|\n)(?:ABSTRACT|Abstract)\s*\n+(.*?)(?=\n#{1,3}\s|\n(?:Keywords|KEYWORDS|Key\s*words|KEY\s*WORDS|INTRODUCTION|Introduction|\d+\.\s))',
        r'(?:^|\n)(?:ABSTRACT|Abstract)[:\.\s—–-]\s*(.*?)(?=\n#{1,3}\s|\n(?:Keywords|KEYWORDS|Key\s*words|KEY\s*WORDS|INTRODUCTION|Introduction|\d+\.\s))',
    ]

    abstract_text = None
    for pattern in abstract_patterns:
        match = re.search(pattern, markdown_text, re.DOTALL | re.MULTILINE)
        if match:
            abstract_text = match.group(1).strip()
            if len(abstract_text) > 50 and len(abstract_text) < 5000:
                break
            abstract_text = None

    if abstract_text:
        abstract_text = re.sub(r'\s+', ' ', abstract_text).strip()
        if len(abstract_text) > 2000:
            abstract_text = abstract_text[:2000] + "..."
        parts.append(f"ABSTRACT:\n{abstract_text}")

    # --- Extract Keywords ---
    keyword_patterns = [
        r'(?:^|\n)\s*(?:Keywords|KEYWORDS|Key\s*words|KEY\s*WORDS)[:\s—–-]\s*(.+?)(?=\n#{1,3}\s|\n\n|\n(?:INTRODUCTION|Introduction|\d+\.\s))',
        r'(?:^|\n)#{1,3}\s*(?:Keywords|Key\s*words)\s*\n+(.+?)(?=\n#{1,3}\s|\n\n)',
    ]

    keywords_text = None
    for pattern in keyword_patterns:
        match = re.search(pattern, markdown_text, re.DOTALL | re.MULTILINE)
        if match:
            keywords_text = match.group(1).strip()
            if len(keywords_text) > 10 and len(keywords_text) < 1000:
                break
            keywords_text = None

    if keywords_text:
        keywords_text = re.sub(r'\s+', ' ', keywords_text).strip()
        parts.append(f"KEYWORDS:\n{keywords_text}")

    if not parts:
        return None

    return "\n\n".join(parts)


def extract_section_headings_from_text(markdown_text: str, max_headings: int = 50) -> Optional[str]:
    """
    Extract section headings (## / ### lines, page markers skipped) from markdown.

    Args:
        markdown_text: Markdown-formatted text from PDF
        max_headings: Maximum number of headings to extract (prevents overwhelming output)

    Returns:
        Formatted list of section headings, or None if none found
    """
    import re

    try:
        heading_pattern = r'^(##|###)\s+(.+)$'

        headings = []
        for line in markdown_text.split('\n'):
            match = re.match(heading_pattern, line.strip())
            if match:
                level = len(match.group(1)) - 1  # ## = level 1, ### = level 2
                heading_text = match.group(2).strip()

                if heading_text.lower().startswith('page '):
                    continue

                indent = "   " * (level - 1)
                headings.append(f"{indent}{heading_text}")

                if len(headings) >= max_headings:
                    break

        if not headings:
            return None

        return "\n".join(headings)

    except Exception as e:
        logger.warning("Failed to extract headings from text: %s", e)
        return None


def get_document_structure(markdown_text: str) -> Optional[str]:
    """
    Document structure for topic scoring: abstract, keywords and section headings.

    OCR markdown marks headings in every paper, so the PDF's own outline
    metadata (present in a minority of papers) is not needed (#90).

    Args:
        markdown_text: Prepared markdown of the source (prepare_document)

    Returns:
        Document structure as formatted text, or None if nothing was found
    """
    sections = []

    abstract_keywords = extract_abstract_and_keywords(markdown_text)
    if abstract_keywords:
        sections.append(abstract_keywords)

    headings = extract_section_headings_from_text(markdown_text)
    if headings:
        sections.append(f"SECTION HEADINGS:\n{headings}")

    if not sections:
        return None

    return "\n\n---\n\n".join(sections)
