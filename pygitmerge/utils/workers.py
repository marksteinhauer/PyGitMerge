# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Background worker utilities for long-running operations."""

from collections.abc import Callable
from typing import Any

from PyQt6.QtCore import QThread, pyqtSignal


class BackgroundWorker(QThread):
    """
    Generic background worker for executing functions in a separate thread.

    Usage:
        worker = BackgroundWorker(my_function, arg1, arg2)
        worker.finished_with_result.connect(handle_result)
        worker.error_occurred.connect(handle_error)
        worker.start()
    """

    finished_with_result = pyqtSignal(object)
    error_occurred = pyqtSignal(str)
    progress_updated = pyqtSignal(int, int)  # current, total

    def __init__(self, func: Callable, *args, **kwargs):
        super().__init__()
        self._func = func
        self._args = args
        self._kwargs = kwargs

    def run(self):
        try:
            result = self._func(*self._args, **self._kwargs)
            self.finished_with_result.emit(result)
        except Exception as e:
            self.error_occurred.emit(str(e))


class LazyLoader:
    """
    Lazy loading utility for paginated data.

    Loads data in chunks on demand for better UI responsiveness.
    """

    def __init__(self, fetch_func: Callable[[int, int], list], page_size: int = 50):
        """
        Initialize lazy loader.

        Args:
            fetch_func: Function that takes (skip, limit) and returns a list of items
            page_size: Number of items to fetch per page
        """
        self._fetch_func = fetch_func
        self._page_size = page_size
        self._items: list = []
        self._total_loaded = 0
        self._has_more = True

    def load_next_page(self) -> list:
        """
        Load the next page of items.

        Returns:
            List of newly loaded items
        """
        if not self._has_more:
            return []

        new_items = self._fetch_func(self._total_loaded, self._page_size)

        if len(new_items) < self._page_size:
            self._has_more = False

        self._items.extend(new_items)
        self._total_loaded += len(new_items)

        return new_items

    def load_all(self) -> list:
        """Load all remaining items."""
        while self._has_more:
            self.load_next_page()
        return self._items

    def get_loaded(self) -> list:
        """Get all currently loaded items."""
        return self._items

    def reset(self):
        """Reset the loader to start fresh."""
        self._items = []
        self._total_loaded = 0
        self._has_more = True

    @property
    def has_more(self) -> bool:
        """Check if more items are available."""
        return self._has_more

    @property
    def loaded_count(self) -> int:
        """Get the number of loaded items."""
        return self._total_loaded


class CachedGitOperations:
    """
    Cache for expensive Git operations.

    Uses LRU cache with configurable max size.
    """

    def __init__(self, max_size: int = 128):
        self._max_size = max_size
        self._cache = {}

    def get_or_compute(self, key: str, compute_func: Callable) -> Any:
        """
        Get value from cache or compute it.

        Args:
            key: Cache key
            compute_func: Function to compute value if not cached

        Returns:
            Cached or computed value
        """
        if key in self._cache:
            return self._cache[key]

        value = compute_func()

        # Simple LRU: remove oldest if full
        if len(self._cache) >= self._max_size:
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]

        self._cache[key] = value
        return value

    def invalidate(self, key: str | None = None):
        """
        Invalidate cache entry or entire cache.

        Args:
            key: Specific key to invalidate, or None for entire cache
        """
        if key is None:
            self._cache.clear()
        elif key in self._cache:
            del self._cache[key]

    def invalidate_prefix(self, prefix: str):
        """Invalidate all keys starting with prefix."""
        keys_to_remove = [k for k in self._cache if k.startswith(prefix)]
        for key in keys_to_remove:
            del self._cache[key]


class BatchProcessor:
    """
    Process items in batches with progress reporting.

    Useful for operations that need to process many items
    while keeping the UI responsive.
    """

    def __init__(self, items: list, batch_size: int = 100):
        self._items = items
        self._batch_size = batch_size
        self._current_index = 0

    def process_batch(self, process_func: Callable[[Any], Any]) -> list:
        """
        Process the next batch of items.

        Args:
            process_func: Function to apply to each item

        Returns:
            List of processed items from this batch
        """
        start = self._current_index
        end = min(start + self._batch_size, len(self._items))

        results = []
        for i in range(start, end):
            results.append(process_func(self._items[i]))

        self._current_index = end
        return results

    @property
    def is_complete(self) -> bool:
        """Check if all items have been processed."""
        return self._current_index >= len(self._items)

    @property
    def progress(self) -> tuple:
        """Get current progress as (current, total)."""
        return (self._current_index, len(self._items))

    @property
    def progress_percent(self) -> int:
        """Get progress as percentage."""
        if len(self._items) == 0:
            return 100
        return int(self._current_index / len(self._items) * 100)
