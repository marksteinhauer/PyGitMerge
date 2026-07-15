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
Qt wrapper for timestamp analysis worker.

Provides Qt signal-based interface to the pure Python TimestampAnalysisWorker.
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QObject, QThread, pyqtSignal

from pygitmerge.core.timestamp_analyzer import (
    TimestampAnalysisWorker,
    TimestampChangeDetector,
)


class QtTimestampAnalysisWorker(QThread):
    """
    Qt wrapper for TimestampAnalysisWorker.

    Provides pyqtSignal interface compatible with the previous QThread-based
    implementation. Delegates actual work to the pure Python worker.
    """

    # Signals
    # file_path, is_timestamp_only, is_line_ending_only
    file_analyzed = pyqtSignal(Path, bool, bool)
    analysis_complete = pyqtSignal(int, int)  # total_files, timestamp_only_count
    progress_update = pyqtSignal(int, int)  # current, total

    def __init__(
        self,
        repo_path: Path,
        file_paths: list[Path],
        git_wrapper,
        detector: TimestampChangeDetector | None = None,
        parent: QObject | None = None,
    ):
        """
        Initialize Qt wrapper.

        Args:
            repo_path: Repository root path
            file_paths: List of files to analyze
            git_wrapper: GitWrapper instance
            detector: Optional TimestampChangeDetector instance
            parent: Optional Qt parent object
        """
        super().__init__(parent)

        # Create the pure Python worker
        self._worker = TimestampAnalysisWorker(
            repo_path=repo_path,
            file_paths=file_paths,
            git_wrapper=git_wrapper,
            detector=detector,
        )

        # Wire up callbacks to signals
        self._worker.set_file_analyzed_callback(self._on_file_analyzed)
        self._worker.set_progress_callback(self._on_progress)
        self._worker.set_completion_callback(self._on_complete)

    def _on_file_analyzed(
        self, file_path: Path, is_timestamp_only: bool, is_line_ending_only: bool
    ) -> None:
        """Forward file analyzed event to Qt signal."""
        self.file_analyzed.emit(file_path, is_timestamp_only, is_line_ending_only)

    def _on_progress(self, current: int, total: int) -> None:
        """Forward progress event to Qt signal."""
        self.progress_update.emit(current, total)

    def _on_complete(self, total_files: int, timestamp_only_count: int) -> None:
        """Forward completion event to Qt signal."""
        self.analysis_complete.emit(total_files, timestamp_only_count)

    def run(self) -> None:
        """Run analysis (called by QThread.start())."""
        # Run synchronously in this thread (QThread manages the threading)
        self._worker._run()

    def stop(self) -> None:
        """Stop analysis gracefully."""
        self._worker.stop()
