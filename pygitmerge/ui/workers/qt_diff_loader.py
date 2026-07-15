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
Qt wrapper for async diff loader.

Provides Qt signal-based interface to the pure Python AsyncDiffLoader.
"""

from __future__ import annotations

from PyQt6.QtCore import QObject, pyqtSignal

from pygitmerge.core.async_diff import AsyncDiffLoader, AsyncDiffResult


class QtAsyncDiffLoader(QObject):
    """
    Qt wrapper for AsyncDiffLoader.

    Provides pyqtSignal interface compatible with the previous QThread-based
    implementation. Delegates actual work to the pure Python loader.
    """

    # Signals (matching original API)
    loading_started = pyqtSignal()
    progress_changed = pyqtSignal(int, str)  # (percentage, message)
    result_ready = pyqtSignal(object)  # AsyncDiffResult
    loading_error = pyqtSignal(str)
    loading_cancelled = pyqtSignal()

    # Threshold for async loading (delegate to core)
    ASYNC_THRESHOLD = AsyncDiffLoader.ASYNC_THRESHOLD

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)

        # Create the pure Python loader
        self._loader = AsyncDiffLoader()

        # Wire up callbacks to signals
        self._loader.set_loading_started_callback(self._on_loading_started)
        self._loader.set_progress_callback(self._on_progress_changed)
        self._loader.set_result_callback(self._on_result_ready)
        self._loader.set_error_callback(self._on_loading_error)
        self._loader.set_cancelled_callback(self._on_loading_cancelled)

    def _on_loading_started(self) -> None:
        """Forward loading started event to Qt signal."""
        self.loading_started.emit()

    def _on_progress_changed(self, percentage: int, message: str) -> None:
        """Forward progress event to Qt signal."""
        self.progress_changed.emit(percentage, message)

    def _on_result_ready(self, result: AsyncDiffResult) -> None:
        """Forward result event to Qt signal."""
        self.result_ready.emit(result)

    def _on_loading_error(self, error_msg: str) -> None:
        """Forward error event to Qt signal."""
        self.loading_error.emit(error_msg)

    def _on_loading_cancelled(self) -> None:
        """Forward cancelled event to Qt signal."""
        self.loading_cancelled.emit()

    @property
    def is_loading(self) -> bool:
        """Check if a diff is currently being loaded."""
        return self._loader.is_loading

    def should_load_async(
        self,
        incoming_lines: list[str],
        result_lines: list[str],
        current_lines: list[str],
    ) -> bool:
        """
        Determine if async loading should be used.

        Returns True for large files that would benefit from background loading.
        """
        return self._loader.should_load_async(incoming_lines, result_lines, current_lines)

    def load_async(
        self,
        incoming_lines: list[str],
        result_lines: list[str],
        current_lines: list[str],
        algorithm: str = "myers",
    ) -> None:
        """
        Start async diff loading.

        Args:
            incoming_lines: Lines from incoming version
            result_lines: Lines for result (initial state)
            current_lines: Lines from current version
            algorithm: Diff algorithm to use ('myers', 'patience', or 'histogram')
        """
        self._loader.load_async(incoming_lines, result_lines, current_lines, algorithm)

    def load_sync(
        self,
        incoming_lines: list[str],
        result_lines: list[str],
        current_lines: list[str],
        algorithm: str = "myers",
    ) -> AsyncDiffResult:
        """
        Synchronous diff loading for small files.

        Args:
            incoming_lines: Lines from incoming version
            result_lines: Lines for result (initial state)
            current_lines: Lines from current version
            algorithm: Diff algorithm to use ('myers', 'patience', or 'histogram')

        Returns:
            AsyncDiffResult with computed diffs
        """
        return self._loader.load_sync(incoming_lines, result_lines, current_lines, algorithm)

    def cancel(self) -> None:
        """Cancel ongoing loading."""
        self._loader.cancel()
