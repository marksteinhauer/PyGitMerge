# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Diff cache for optimizing repeated diff computations.

Provides:
- LRU caching of diff results
- Hash-based cache keys for content comparison
- Thread-safe access for async operations
- Configurable cache size via QSettings
"""

from __future__ import annotations

import hashlib
import threading
from collections import OrderedDict
from dataclasses import dataclass
from difflib import SequenceMatcher

# Default cache size (can be overridden via QSettings)
DEFAULT_CACHE_SIZE = 100


def _get_cache_size_from_settings() -> int:
    """Get cache size from QSettings, with fallback to default."""
    try:
        from PyQt6.QtCore import QSettings

        settings = QSettings("PyGitMerge", "PyGitMerge")
        size = settings.value("cache/diff_max_items", DEFAULT_CACHE_SIZE, type=int)
        # Sanity check: must be between 10 and 1000
        return max(10, min(1000, size))
    except Exception:
        return DEFAULT_CACHE_SIZE


@dataclass(frozen=True)
class DiffCacheKey:
    """Immutable cache key for diff results."""

    left_hash: str
    right_hash: str

    @classmethod
    def from_content(cls, left: str | list[str], right: str | list[str]) -> DiffCacheKey:
        """Create cache key from content."""
        left_text = "\n".join(left) if isinstance(left, list) else left
        right_text = "\n".join(right) if isinstance(right, list) else right

        left_hash = hashlib.md5(left_text.encode(), usedforsecurity=False).hexdigest()
        right_hash = hashlib.md5(right_text.encode(), usedforsecurity=False).hexdigest()

        return cls(left_hash=left_hash, right_hash=right_hash)


@dataclass
class CachedDiffResult:
    """Cached diff computation result."""

    opcodes: list[tuple[str, int, int, int, int]]
    left_lines: list[str]
    right_lines: list[str]


class DiffCache:
    """
    LRU cache for diff computations.

    Thread-safe for use with async diff operations.
    """

    def __init__(self, max_size: int = 50):
        """
        Initialize diff cache.

        Args:
            max_size: Maximum number of cached diffs
        """
        self._cache: OrderedDict[DiffCacheKey, CachedDiffResult] = OrderedDict()
        self._max_size = max_size
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0

    def get(self, key: DiffCacheKey) -> CachedDiffResult | None:
        """
        Get cached diff result.

        Args:
            key: Cache key

        Returns:
            Cached result or None if not found
        """
        with self._lock:
            if key in self._cache:
                # Move to end (most recently used)
                self._cache.move_to_end(key)
                self._hits += 1
                return self._cache[key]
            self._misses += 1
            return None

    def put(self, key: DiffCacheKey, result: CachedDiffResult) -> None:
        """
        Store diff result in cache.

        Args:
            key: Cache key
            result: Diff result to cache
        """
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            else:
                self._cache[key] = result
                # Evict oldest if over capacity
                while len(self._cache) > self._max_size:
                    self._cache.popitem(last=False)

    def clear(self) -> None:
        """Clear the cache."""
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0

    @property
    def stats(self) -> dict:
        """Get cache statistics."""
        with self._lock:
            total = self._hits + self._misses
            hit_rate = self._hits / total if total > 0 else 0.0
            return {
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
                "size": len(self._cache),
                "max_size": self._max_size,
            }


# Global cache instance (initialized lazily to allow settings to be loaded)
_global_cache: DiffCache | None = None


def get_diff_cache() -> DiffCache:
    """Get the global diff cache instance."""
    global _global_cache
    if _global_cache is None:
        _global_cache = DiffCache(max_size=_get_cache_size_from_settings())
    return _global_cache


def reset_diff_cache() -> None:
    """Reset the global cache (e.g., after settings change)."""
    global _global_cache
    if _global_cache is not None:
        _global_cache.clear()
    _global_cache = DiffCache(max_size=_get_cache_size_from_settings())


def cached_diff(
    left_lines: list[str],
    right_lines: list[str],
    cache: DiffCache | None = None,
) -> list[tuple[str, int, int, int, int]]:
    """
    Compute diff with caching.

    Args:
        left_lines: Lines from left side
        right_lines: Lines from right side
        cache: Optional cache instance (uses global if None)

    Returns:
        List of opcodes (tag, i1, i2, j1, j2)
    """
    if cache is None:
        cache = get_diff_cache()

    key = DiffCacheKey.from_content(left_lines, right_lines)

    # Check cache
    cached = cache.get(key)
    if cached is not None:
        return cached.opcodes

    # Compute diff
    matcher = SequenceMatcher(None, left_lines, right_lines, autojunk=False)
    opcodes = list(matcher.get_opcodes())

    # Cache result
    result = CachedDiffResult(
        opcodes=opcodes,
        left_lines=left_lines,
        right_lines=right_lines,
    )
    cache.put(key, result)

    return opcodes


class ChunkedDiffProcessor:
    """
    Process large diffs in chunks to avoid blocking the UI.

    Splits word-level diff highlighting into smaller batches
    that can be processed incrementally.
    """

    def __init__(self, chunk_size: int = 50):
        """
        Initialize chunked processor.

        Args:
            chunk_size: Number of lines to process per chunk
        """
        self.chunk_size = chunk_size
        self._current_chunk = 0
        self._total_chunks = 0
        self._cancelled = False

    def reset(self) -> None:
        """Reset processor state."""
        self._current_chunk = 0
        self._total_chunks = 0
        self._cancelled = False

    def cancel(self) -> None:
        """Cancel ongoing processing."""
        self._cancelled = True

    @property
    def progress(self) -> float:
        """Get processing progress (0.0 to 1.0)."""
        if self._total_chunks == 0:
            return 0.0
        return self._current_chunk / self._total_chunks

    @property
    def is_cancelled(self) -> bool:
        """Check if processing was cancelled."""
        return self._cancelled

    def iter_chunks(self, lines: list[str]) -> ChunkedDiffProcessor.ChunkIterator:
        """
        Iterate over line chunks.

        Args:
            lines: Lines to process

        Yields:
            Tuples of (start_index, end_index, chunk_lines)
        """
        return self.ChunkIterator(self, lines)

    class ChunkIterator:
        """Iterator for processing chunks."""

        def __init__(self, processor: ChunkedDiffProcessor, lines: list[str]):
            self._processor = processor
            self._lines = lines
            self._index = 0
            processor._total_chunks = (
                len(lines) + processor.chunk_size - 1
            ) // processor.chunk_size
            processor._current_chunk = 0

        def __iter__(self):
            return self

        def __next__(self) -> tuple[int, int, list[str]]:
            if self._processor._cancelled:
                raise StopIteration

            if self._index >= len(self._lines):
                raise StopIteration

            start = self._index
            end = min(start + self._processor.chunk_size, len(self._lines))
            chunk = self._lines[start:end]

            self._index = end
            self._processor._current_chunk += 1

            return start, end, chunk
