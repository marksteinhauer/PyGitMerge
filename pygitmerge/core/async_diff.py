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
Async diff computation for large files.

Uses threading.Thread to perform diff computations in background,
preventing UI freezes when loading large files.

Note: This module is UI-framework agnostic. For Qt integration,
use QtAsyncDiffLoader from pygitmerge/ui/workers/.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pygitmerge.core.diff_cache import cached_diff, get_diff_cache

if TYPE_CHECKING:
    from pygitmerge.core.diff_alignment import AlignedView

logger = logging.getLogger(__name__)
_log = logging.getLogger("pygitmerge.merge_editor.async_diff")


@dataclass
class AsyncDiffResult:
    """Result of async diff computation."""

    incoming_view: AlignedView
    result_view: AlignedView
    current_view: AlignedView
    incoming_blocks: list
    current_blocks: list
    elapsed_ms: float


# Type aliases for callbacks
ProgressCallback = Callable[[int, str], None]  # (percentage, status_message)
ResultCallback = Callable[[AsyncDiffResult], None]
ErrorCallback = Callable[[str], None]
VoidCallback = Callable[[], None]


class DiffWorker:
    """
    Worker that performs diff computation.

    Can run synchronously or be used with AsyncDiffLoader for background execution.
    """

    def __init__(self):
        self._cancelled = False
        self._incoming_lines: list[str] = []
        self._result_lines: list[str] = []
        self._current_lines: list[str] = []
        self._algorithm: str = "myers"

        # Callbacks
        self._on_progress: ProgressCallback | None = None
        self._on_finished: ResultCallback | None = None
        self._on_error: ErrorCallback | None = None

    def set_content(
        self,
        incoming_lines: list[str],
        result_lines: list[str],
        current_lines: list[str],
        algorithm: str = "myers",
    ) -> None:
        """Set content for diff computation."""
        self._incoming_lines = incoming_lines
        self._result_lines = result_lines
        self._current_lines = current_lines
        self._algorithm = algorithm

    def set_progress_callback(self, callback: ProgressCallback) -> None:
        """Set callback for progress updates."""
        self._on_progress = callback

    def set_finished_callback(self, callback: ResultCallback) -> None:
        """Set callback for successful completion."""
        self._on_finished = callback

    def set_error_callback(self, callback: ErrorCallback) -> None:
        """Set callback for errors."""
        self._on_error = callback

    def cancel(self) -> None:
        """Cancel the computation."""
        self._cancelled = True

    def run(self) -> None:
        """Perform the diff computation."""
        from pygitmerge.core.diff_alignment import create_three_way_alignment
        from pygitmerge.models.diff import DiffBlock

        _log.info("DiffWorker.run() started")
        _log.info(f"  incoming_lines: {len(self._incoming_lines)}")
        _log.info(f"  result_lines: {len(self._result_lines)}")
        _log.info(f"  current_lines: {len(self._current_lines)}")

        start_time = time.perf_counter()
        self._cancelled = False

        try:
            # Step 1: Create three-way alignment (40% of work)
            _log.debug("Step 1: Creating three-way alignment")
            if self._on_progress:
                self._on_progress(10, "Computing alignments...")

            if self._cancelled:
                _log.warning("Computation cancelled before alignment")
                return

            incoming_view, result_view, current_view = create_three_way_alignment(
                self._incoming_lines,
                self._result_lines,
                self._current_lines,
                algorithm=self._algorithm,
            )
            _log.debug(f"  Three-way alignment completed: {len(incoming_view)} aligned lines")

            if self._cancelled:
                return

            if self._on_progress:
                self._on_progress(50, "Computing diff mappings...")

            # Step 2: Compute incoming to result diff (25% of work)
            incoming_opcodes = cached_diff(
                self._result_lines,
                self._incoming_lines,
                get_diff_cache(),
            )

            incoming_blocks = []
            for tag, i1, i2, j1, j2 in incoming_opcodes:
                if tag != "equal":
                    incoming_blocks.append(
                        DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
                    )

            if self._cancelled:
                return

            if self._on_progress:
                self._on_progress(75, "Computing reverse mappings...")

            # Step 3: Compute current to result diff (25% of work)
            current_opcodes = cached_diff(
                self._result_lines,
                self._current_lines,
                get_diff_cache(),
            )

            current_blocks = []
            for tag, i1, i2, j1, j2 in current_opcodes:
                if tag != "equal":
                    current_blocks.append(
                        DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
                    )

            if self._cancelled:
                return

            if self._on_progress:
                self._on_progress(90, "Finalizing...")

            elapsed_ms = (time.perf_counter() - start_time) * 1000

            _log.info(f"DiffWorker.run() completed in {elapsed_ms:.1f}ms")
            _log.info(f"  incoming_blocks: {len(incoming_blocks)}")
            _log.info(f"  current_blocks: {len(current_blocks)}")

            result = AsyncDiffResult(
                incoming_view=incoming_view,
                result_view=result_view,
                current_view=current_view,
                incoming_blocks=incoming_blocks,
                current_blocks=current_blocks,
                elapsed_ms=elapsed_ms,
            )

            if self._on_progress:
                self._on_progress(100, "Complete")

            if self._on_finished:
                self._on_finished(result)

        except Exception as e:
            _log.exception(f"Error in diff computation: {e}")
            logger.exception("Error in diff computation")
            if self._on_error:
                self._on_error(str(e))


class AsyncDiffLoader:
    """
    Manages async diff loading with worker thread.

    Usage:
        loader = AsyncDiffLoader()
        loader.set_result_callback(on_diff_ready)
        loader.load_async(incoming, result, current)
    """

    # Threshold for async loading (number of lines)
    ASYNC_THRESHOLD = 500

    def __init__(self):
        self._thread: threading.Thread | None = None
        self._worker: DiffWorker | None = None
        self._is_loading = False

        # Callbacks
        self._on_loading_started: VoidCallback | None = None
        self._on_progress_changed: ProgressCallback | None = None
        self._on_result_ready: ResultCallback | None = None
        self._on_loading_error: ErrorCallback | None = None
        self._on_loading_cancelled: VoidCallback | None = None

    def set_loading_started_callback(self, callback: VoidCallback) -> None:
        """Set callback for when loading starts."""
        self._on_loading_started = callback

    def set_progress_callback(self, callback: ProgressCallback) -> None:
        """Set callback for progress updates."""
        self._on_progress_changed = callback

    def set_result_callback(self, callback: ResultCallback) -> None:
        """Set callback for when result is ready."""
        self._on_result_ready = callback

    def set_error_callback(self, callback: ErrorCallback) -> None:
        """Set callback for errors."""
        self._on_loading_error = callback

    def set_cancelled_callback(self, callback: VoidCallback) -> None:
        """Set callback for when loading is cancelled."""
        self._on_loading_cancelled = callback

    @property
    def is_loading(self) -> bool:
        """Check if a diff is currently being loaded."""
        return self._is_loading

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
        total_lines = len(incoming_lines) + len(result_lines) + len(current_lines)
        return total_lines > self.ASYNC_THRESHOLD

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
        # Cancel any existing load
        self.cancel()

        self._is_loading = True
        if self._on_loading_started:
            self._on_loading_started()

        # Create worker
        self._worker = DiffWorker()
        self._worker.set_content(incoming_lines, result_lines, current_lines, algorithm)

        # Connect callbacks
        self._worker.set_progress_callback(self._on_progress)
        self._worker.set_finished_callback(self._on_finished)
        self._worker.set_error_callback(self._on_error)

        # Start thread
        self._thread = threading.Thread(target=self._worker.run, daemon=True)
        self._thread.start()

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
        from pygitmerge.core.diff_alignment import create_three_way_alignment
        from pygitmerge.models.diff import DiffBlock

        _log.info("AsyncDiffLoader.load_sync() started")
        _log.info(f"  incoming_lines: {len(incoming_lines)}")
        _log.info(f"  result_lines: {len(result_lines)}")
        _log.info(f"  current_lines: {len(current_lines)}")
        _log.info(f"  algorithm: {algorithm}")

        start_time = time.perf_counter()

        # Create alignment
        _log.debug("Creating three-way alignment")
        incoming_view, result_view, current_view = create_three_way_alignment(
            incoming_lines,
            result_lines,
            current_lines,
            algorithm=algorithm,
        )
        _log.debug(f"  Alignment created: {len(incoming_view)} aligned lines")

        # Compute diff mappings
        _log.debug("Computing incoming opcodes")
        incoming_opcodes = cached_diff(result_lines, incoming_lines, get_diff_cache())
        incoming_blocks = [
            DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
            for tag, i1, i2, j1, j2 in incoming_opcodes
            if tag != "equal"
        ]
        _log.debug(f"  incoming_blocks: {len(incoming_blocks)}")

        _log.debug("Computing current opcodes")
        current_opcodes = cached_diff(result_lines, current_lines, get_diff_cache())
        current_blocks = [
            DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
            for tag, i1, i2, j1, j2 in current_opcodes
            if tag != "equal"
        ]
        _log.debug(f"  current_blocks: {len(current_blocks)}")

        elapsed_ms = (time.perf_counter() - start_time) * 1000
        _log.info(f"AsyncDiffLoader.load_sync() completed in {elapsed_ms:.1f}ms")

        return AsyncDiffResult(
            incoming_view=incoming_view,
            result_view=result_view,
            current_view=current_view,
            incoming_blocks=incoming_blocks,
            current_blocks=current_blocks,
            elapsed_ms=elapsed_ms,
        )

    def cancel(self) -> None:
        """Cancel ongoing loading."""
        if self._worker:
            self._worker.cancel()

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

        self._cleanup()

        if self._is_loading:
            self._is_loading = False
            if self._on_loading_cancelled:
                self._on_loading_cancelled()

    def _on_progress(self, percentage: int, message: str) -> None:
        """Handle progress update from worker."""
        if self._on_progress_changed:
            self._on_progress_changed(percentage, message)

    def _on_finished(self, result: AsyncDiffResult) -> None:
        """Handle successful completion."""
        self._is_loading = False
        self._cleanup()
        if self._on_result_ready:
            self._on_result_ready(result)

    def _on_error(self, error_msg: str) -> None:
        """Handle error from worker."""
        self._is_loading = False
        self._cleanup()
        if self._on_loading_error:
            self._on_loading_error(error_msg)

    def _cleanup(self) -> None:
        """Clean up thread and worker."""
        # Don't try to join from within the worker thread (would deadlock)
        if self._thread and self._thread.is_alive():
            if threading.current_thread() != self._thread:
                self._thread.join(timeout=0.5)

        self._thread = None
        self._worker = None
