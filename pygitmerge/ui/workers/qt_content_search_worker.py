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
Qt wrapper for content search worker.

Provides Qt signal-based interface to the pure Python ContentSearchWorker.
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QObject, QThread, pyqtSignal

from pygitmerge.core.content_search import (
    ContentSearchResults,
    ContentSearchWorker,
    FileSearchResult,
)


class QtContentSearchWorker(QThread):
    """
    Qt wrapper for ContentSearchWorker.

    Provides pyqtSignal interface for async file content searching.
    Runs in a separate thread to keep UI responsive.

    Signals:
        progress_update(int, int): Emitted with (current_file, total_files)
        file_matched(FileSearchResult): Emitted when a file with matches is found
        search_complete(ContentSearchResults): Emitted when search finishes
        search_error(str): Emitted on error
    """

    # Signals
    progress_update = pyqtSignal(int, int)  # current, total
    file_matched = pyqtSignal(object)  # FileSearchResult
    search_complete = pyqtSignal(object)  # ContentSearchResults
    search_error = pyqtSignal(str)

    def __init__(
        self,
        repo_path: Path,
        file_paths: list[Path],
        query: str,
        is_regex: bool = False,
        case_sensitive: bool = False,
        max_file_size: int | None = None,
        parent: QObject | None = None,
    ):
        """
        Initialize Qt content search worker.

        Args:
            repo_path: Repository root path
            file_paths: List of files to search (relative paths)
            query: Search query (plain text or regex)
            is_regex: If True, treat query as regex pattern
            case_sensitive: If True, perform case-sensitive search
            max_file_size: Maximum file size in bytes (default: 1 MB)
            parent: Optional Qt parent object
        """
        super().__init__(parent)

        # Create the pure Python worker
        self._worker = ContentSearchWorker(
            repo_path=repo_path,
            file_paths=file_paths,
            query=query,
            is_regex=is_regex,
            case_sensitive=case_sensitive,
            max_file_size=max_file_size,
        )

        # Wire up callbacks to signals
        self._worker.set_progress_callback(self._on_progress)
        self._worker.set_file_searched_callback(self._on_file_matched)
        self._worker.set_completion_callback(self._on_complete)

    def _on_progress(self, current: int, total: int) -> None:
        """Forward progress event to Qt signal."""
        self.progress_update.emit(current, total)

    def _on_file_matched(self, result: FileSearchResult) -> None:
        """Forward file match event to Qt signal."""
        self.file_matched.emit(result)

    def _on_complete(self, results: ContentSearchResults) -> None:
        """Forward completion event to Qt signal."""
        if results.error:
            self.search_error.emit(results.error)
        self.search_complete.emit(results)

    def run(self) -> None:
        """Run search (called by QThread.start())."""
        try:
            self._worker._run()
        except Exception as e:
            self.search_error.emit(str(e))

    def stop(self) -> None:
        """Stop search gracefully."""
        self._worker.stop()

    @property
    def is_running(self) -> bool:
        """Check if search is currently running."""
        return self._worker.is_running
