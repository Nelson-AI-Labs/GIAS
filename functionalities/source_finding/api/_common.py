#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The GIAS Authors
"""Result-field helpers shared by the source-finding API modules (#52)."""

import html
import re
from urllib.parse import urlparse


def clean_title(raw: str) -> str:
    """Strip HTML tags and decode entities from API-returned titles."""
    return html.unescape(re.sub(r"<[^>]+>", "", raw or "")).strip()


def extract_domain(url: str) -> str:
    """Host of a result URL without a leading "www.", or "" when unparseable."""
    try:
        netloc = urlparse(url).netloc
        return netloc.replace("www.", "") if netloc else ""
    except Exception:
        return ""
