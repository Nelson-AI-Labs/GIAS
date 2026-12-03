# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 The GIAS Authors

"""
Small thread-safe LRU cache for per-process results (#42): OCR pages and
paragraph embeddings. A long-lived app process would otherwise keep every
paper it ever saw in memory.
"""
import threading
from collections import OrderedDict


class BoundedCache:
    """Keeps the `max_items` most recently used entries; the oldest are dropped."""

    def __init__(self, max_items: int = 32):
        self._items: OrderedDict = OrderedDict()
        self._max_items = max_items
        self._lock = threading.Lock()

    def get(self, key):
        """The cached value, or None. A hit counts as recent use."""
        with self._lock:
            if key not in self._items:
                return None
            self._items.move_to_end(key)
            return self._items[key]

    def put(self, key, value) -> None:
        with self._lock:
            self._items[key] = value
            self._items.move_to_end(key)
            while len(self._items) > self._max_items:
                self._items.popitem(last=False)
