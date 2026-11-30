#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The GIAS Authors
"""
PDF to Markdown Converter Component

Converts PDF bytes to markdown-formatted text for AI processing.
Uses pymupdf (fitz) for table-aware extraction and falls back to pypdf for plain text.

Requirements:
    pip install pymupdf pypdf

Two modes, chosen with the GIAS_PDF_CONVERTER environment variable:
- "ocr" (default): Mistral OCR, which also handles scanned pages, keeps reading
  order and returns tables as markdown. Measured on the quality fixtures (#83):
  must-find facts 36% -> 46%, all expected facts 32% -> 45% versus "text".
  Falls back to "text" if the OCR call fails, so a paper is never lost to OCR.
- "text": the PDF's own text layer via pymupdf / pypdf, no API call.
Both modes produce the same "## Page N" structure the paragraph resolver uses.
"""

import base64
import hashlib
import io
import os
import re
import threading
from collections import OrderedDict
from typing import Dict, Any, List, Optional
from haystack import component

from core.utils.config_loader import get_api_key
from core.utils.http_client import http_post

_OCR_URL = "https://api.mistral.ai/v1/ocr"
_OCR_MODEL = "mistral-ocr-latest"
_OCR_TIMEOUT_S = 300
_IMAGE_REF = re.compile(r"!\[[^\]]*\]\([^)]*\)")  # OCR image placeholders: ![img-0.jpeg](img-0.jpeg)


def _converter_mode() -> str:
    return os.environ.get("GIAS_PDF_CONVERTER", "ocr").strip().lower()


# Each research topic runs its own pipeline and converts the same PDF again; keep
# recent OCR results so one paper is sent to OCR once, not once per topic.
_OCR_CACHE: "OrderedDict[str, List[str]]" = OrderedDict()
_OCR_CACHE_MAX = 32
_OCR_CACHE_LOCK = threading.Lock()


def _ocr_pages(pdf_bytes: bytes) -> List[str]:
    """Markdown per page from Mistral OCR, cached per PDF."""
    key = hashlib.sha256(pdf_bytes).hexdigest()
    with _OCR_CACHE_LOCK:
        if key in _OCR_CACHE:
            _OCR_CACHE.move_to_end(key)
            return _OCR_CACHE[key]
    pages = _request_ocr(pdf_bytes)
    with _OCR_CACHE_LOCK:
        _OCR_CACHE[key] = pages
        while len(_OCR_CACHE) > _OCR_CACHE_MAX:
            _OCR_CACHE.popitem(last=False)
    return pages


def _request_ocr(pdf_bytes: bytes) -> List[str]:
    """Markdown per page from Mistral OCR, in page order (API pages are 0-based)."""
    body = {
        "model": _OCR_MODEL,
        "document": {
            "type": "document_url",
            "document_url": "data:application/pdf;base64," + base64.b64encode(pdf_bytes).decode(),
        },
        "include_image_base64": False,
    }
    response = http_post(_OCR_URL, json=body, timeout=_OCR_TIMEOUT_S,
                         headers={"Authorization": f"Bearer {get_api_key('MISTRAL_API_KEY')}"})
    response.raise_for_status()
    pages = sorted(response.json().get("pages", []), key=lambda p: p.get("index", 0))
    return [_IMAGE_REF.sub("", p.get("markdown", "")).strip() for p in pages]

try:
    from pypdf import PdfReader
    _PYPDF_AVAILABLE = True
except ImportError:
    _PYPDF_AVAILABLE = False

try:
    import pymupdf as fitz
    _FITZ_AVAILABLE = True
except ImportError:
    _FITZ_AVAILABLE = False

if not _PYPDF_AVAILABLE and not _FITZ_AVAILABLE:
    raise ImportError(
        "At least one of pypdf or pymupdf is required for PDF processing."
    )


@component
class PDFToMarkdownConverter:
    """
    Haystack component that converts PDF bytes to markdown text.

    This component extracts text from PDF files and structures it in markdown format
    to make it easier for AI models to process and understand the document structure.
    """

    def __init__(self):
        """Initialize the PDF to Markdown converter."""
        # Optional callback(label) — set externally before pipeline.run().
        self.progress_callback = None

    @component.output_types(
        markdown_text=str,
        extraction_status=str,
        error_message=Optional[str],
        page_count=int,
        character_count=int
    )
    def run(
        self,
        pdf_bytes: bytes,
        source_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Convert PDF bytes to markdown text.

        Args:
            pdf_bytes: Binary PDF content (from file upload or download)
            source_metadata: Optional metadata dict with URL, title, domain

        Returns:
            Dict containing:
                - markdown_text: Extracted text formatted as markdown
                - extraction_status: "success" or "failed"
                - error_message: Error description if failed, None otherwise
                - page_count: Number of pages processed
                - character_count: Total characters extracted
        """
        if self.progress_callback:
            self.progress_callback("Converting PDF")
        try:
            # Create PDF reader from bytes
            pdf_file = io.BytesIO(pdf_bytes)
            pdf_reader = PdfReader(pdf_file)

            page_count = len(pdf_reader.pages)

            if page_count == 0:
                return {
                    "markdown_text": "",
                    "extraction_status": "failed",
                    "error_message": "PDF contains no pages",
                    "page_count": 0,
                    "character_count": 0
                }

            # Build markdown document
            markdown_parts = []

            # Add title if available from metadata
            if source_metadata and source_metadata.get('title'):
                markdown_parts.append(f"# {source_metadata['title']}\n")
                if source_metadata.get('url'):
                    markdown_parts.append(f"**Source:** {source_metadata['url']}\n")
                markdown_parts.append("\n---\n\n")

            ocr_pages = None
            if _converter_mode() == "ocr":
                try:
                    ocr_pages = _ocr_pages(pdf_bytes)
                except Exception as e:
                    print(f"[PDFConverter] OCR failed, using the text layer instead: {e}")

            if ocr_pages is not None:
                for page_num, page_md in enumerate(ocr_pages, start=1):
                    if page_md:
                        markdown_parts.append(f"## Page {page_num}\n\n{page_md}\n\n")
            # Extract text from each page.
            # pymupdf preferred over pypdf — better unicode/ligature handling.
            # Table detection intentionally removed: find_tables() misdetects
            # figures as tables, injecting garbage pipe-table markdown that
            # pollutes retrieval with study-specific noise unusable for IAS management.
            elif _FITZ_AVAILABLE:
                fitz_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
                for page_num in range(len(fitz_doc)):
                    page_text = fitz_doc[page_num].get_text("text")
                    if page_text.strip():
                        markdown_parts.append(f"## Page {page_num + 1}\n\n")
                        markdown_parts.append(f"{self._clean_text(page_text)}\n\n")
                fitz_doc.close()
            else:
                for page_num, page in enumerate(pdf_reader.pages, start=1):
                    page_text = page.extract_text()
                    if page_text.strip():
                        markdown_parts.append(f"## Page {page_num}\n\n")
                        cleaned_text = self._clean_text(page_text)
                        markdown_parts.append(f"{cleaned_text}\n\n")

            # Combine all parts
            markdown_text = "".join(markdown_parts)
            character_count = len(markdown_text)

            # Check if we actually extracted any content
            if character_count < 50:  # Arbitrary minimum
                return {
                    "markdown_text": markdown_text,
                    "extraction_status": "failed",
                    "error_message": "Extracted text is too short - PDF may be image-based or corrupted",
                    "page_count": page_count,
                    "character_count": character_count
                }

            return {
                "markdown_text": markdown_text,
                "extraction_status": "success",
                "error_message": None,
                "page_count": page_count,
                "character_count": character_count
            }

        except Exception as e:
            return {
                "markdown_text": "",
                "extraction_status": "failed",
                "error_message": f"PDF extraction error: {str(e)}",
                "page_count": 0,
                "character_count": 0
            }

    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text to improve readability.

        Args:
            text: Raw extracted text from PDF

        Returns:
            Cleaned text with improved formatting
        """
        import re as _re
        _LINE_NUMBER = _re.compile(r'^\d{1,4}$')

        # Remove excessive whitespace; drop bare PDF line-number artefacts
        lines = text.split('\n')
        cleaned_lines = []

        for line in lines:
            line = line.strip()
            # Drop standalone numeric lines — PDF extractors emit page line numbers
            # (e.g. "486\n487\n") as separate lines that corrupt retrieved passages.
            if line and _LINE_NUMBER.match(line):
                continue
            if line:
                cleaned_lines.append(line)

        # Rejoin with single newlines
        cleaned_text = '\n'.join(cleaned_lines)

        # Replace multiple spaces with single space
        import re
        cleaned_text = re.sub(r' +', ' ', cleaned_text)

        # Try to detect section headers and format them as markdown headers.
        # paragraph_resolver skips any segment starting with '#', so marking
        # headings here prevents them from being indexed as extractable paragraphs.
        formatted_lines = []
        for line in cleaned_text.split('\n'):
            # ALL-CAPS short lines (e.g. "INTRODUCTION", "RESULTS")
            # Exclude lines that start with a digit — these are page footers like
            # "188 F. GHERARDI" that PDF extractors emit at the bottom of each page.
            is_allcaps_header = (
                len(line) < 80
                and line.isupper()
                and len(line.split()) <= 10
                and not re.match(r'^\d', line)
            )
            # Numbered section headings: "4. Conclusions", "2.1 Materials and Methods"
            # Requires a capital letter after the number so "30 degrees..." doesn't match.
            is_numbered_header = (
                bool(re.match(r'^\d+(\.\d+)*\.?\s+[A-Z]', line))
                and len(line.split()) <= 10
                and len(line) < 80
            )
            if is_allcaps_header or is_numbered_header:
                formatted_lines.append(f"\n### {line}\n")
            else:
                formatted_lines.append(line)

        return '\n'.join(formatted_lines)
