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
Content search functionality for searching text in files.

Provides async file content searching with progress reporting and cancellation support.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)

# File extensions to skip (binary files)
BINARY_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".ico",
    ".webp",
    ".svg",
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".zip",
    ".tar",
    ".gz",
    ".bz2",
    ".7z",
    ".rar",
    ".exe",
    ".dll",
    ".so",
    ".dylib",
    ".bin",
    ".pyc",
    ".pyo",
    ".class",
    ".o",
    ".obj",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".eot",
    ".mp3",
    ".mp4",
    ".wav",
    ".avi",
    ".mov",
    ".mkv",
    ".sqlite",
    ".db",
    ".mdb",
}

# Maximum file size to search (1 MB)
MAX_FILE_SIZE = 1024 * 1024


@dataclass
class ContentMatch:
    """A single match within a file."""

    line_number: int
    line_content: str
    match_start: int  # Character position in line
    match_end: int


@dataclass
class FileSearchResult:
    """Search results for a single file."""

    path: Path
    matches: list[ContentMatch] = field(default_factory=list)
    error: str | None = None

    @property
    def match_count(self) -> int:
        """Number of matches in this file."""
        return len(self.matches)


@dataclass
class ContentSearchResults:
    """Complete search results."""

    query: str
    is_regex: bool
    files_searched: int
    files_with_matches: int
    total_matches: int
    results: list[FileSearchResult] = field(default_factory=list)
    cancelled: bool = False
    error: str | None = None


class ContentSearchWorker:
    """
    Worker for searching text content in files.

    Features:
    - Plain text or regex search
    - Case-sensitive option
    - Progress reporting
    - Cancellation support
    - Binary file detection
    - File size limit
    """

    def __init__(
        self,
        repo_path: Path,
        file_paths: list[Path],
        query: str,
        is_regex: bool = False,
        case_sensitive: bool = False,
        max_file_size: int | None = None,
    ):
        """
        Initialize content search worker.

        Args:
            repo_path: Repository root path
            file_paths: List of files to search (relative paths)
            query: Search query (plain text or regex)
            is_regex: If True, treat query as regex pattern
            case_sensitive: If True, perform case-sensitive search
            max_file_size: Maximum file size in bytes (default: MAX_FILE_SIZE)
        """
        self._repo_path = repo_path
        self._file_paths = file_paths
        self._query = query
        self._is_regex = is_regex
        self._case_sensitive = case_sensitive
        self._max_file_size = max_file_size if max_file_size is not None else MAX_FILE_SIZE

        self._cancelled = False
        self._running = False

        # Callbacks
        self._progress_callback: Callable[[int, int], None] | None = None
        self._file_searched_callback: Callable[[FileSearchResult], None] | None = None
        self._completion_callback: Callable[[ContentSearchResults], None] | None = None

        # Compile regex pattern
        self._pattern: re.Pattern | None = None

    def set_progress_callback(self, callback: Callable[[int, int], None]) -> None:
        """Set callback for progress updates (current, total)."""
        self._progress_callback = callback

    def set_file_searched_callback(self, callback: Callable[[FileSearchResult], None]) -> None:
        """Set callback for when a file is searched (result for that file)."""
        self._file_searched_callback = callback

    def set_completion_callback(self, callback: Callable[[ContentSearchResults], None]) -> None:
        """Set callback for when search is complete."""
        self._completion_callback = callback

    def stop(self) -> None:
        """Stop search gracefully."""
        self._cancelled = True

    @property
    def is_running(self) -> bool:
        """Check if search is currently running."""
        return self._running

    def _compile_pattern(self) -> bool:
        """Compile the search pattern. Returns False if invalid regex."""
        flags = 0 if self._case_sensitive else re.IGNORECASE

        try:
            if self._is_regex:
                self._pattern = re.compile(self._query, flags)
            else:
                # Escape special characters for plain text search
                self._pattern = re.compile(re.escape(self._query), flags)
            return True
        except re.error as e:
            logger.error(f"Invalid regex pattern '{self._query}': {e}")
            return False

    def _should_skip_file(self, file_path: Path) -> bool:
        """Check if file should be skipped (binary, too large, etc.)."""
        # Check extension
        if file_path.suffix.lower() in BINARY_EXTENSIONS:
            return True

        # Check file size
        full_path = self._repo_path / file_path
        try:
            if full_path.stat().st_size > self._max_file_size:
                logger.debug(f"Skipping large file: {file_path}")
                return True
        except OSError:
            return True

        return False

    def _search_file(self, file_path: Path) -> FileSearchResult:
        """Search a single file for matches."""
        result = FileSearchResult(path=file_path)
        full_path = self._repo_path / file_path

        try:
            # Try UTF-8 first, fall back to latin-1
            content = None
            for encoding in ["utf-8", "latin-1"]:
                try:
                    content = full_path.read_text(encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue

            if content is None:
                result.error = "Unable to decode file"
                return result

            # Search line by line
            for line_num, line in enumerate(content.splitlines(), start=1):
                if self._cancelled:
                    break

                for match in self._pattern.finditer(line):
                    result.matches.append(
                        ContentMatch(
                            line_number=line_num,
                            line_content=line,
                            match_start=match.start(),
                            match_end=match.end(),
                        )
                    )

        except OSError as e:
            result.error = str(e)
        except Exception as e:
            result.error = f"Unexpected error: {e}"
            logger.exception(f"Error searching file {file_path}")

        return result

    def _run(self) -> ContentSearchResults:
        """Run the search. Called from thread."""
        self._running = True
        self._cancelled = False

        results = ContentSearchResults(
            query=self._query,
            is_regex=self._is_regex,
            files_searched=0,
            files_with_matches=0,
            total_matches=0,
        )

        # Compile pattern
        if not self._compile_pattern():
            results.error = f"Invalid regex pattern: {self._query}"
            self._running = False
            if self._completion_callback:
                self._completion_callback(results)
            return results

        total_files = len(self._file_paths)

        for i, file_path in enumerate(self._file_paths):
            if self._cancelled:
                results.cancelled = True
                break

            # Report progress
            if self._progress_callback:
                self._progress_callback(i + 1, total_files)

            # Skip binary/large files
            if self._should_skip_file(file_path):
                continue

            # Search file
            file_result = self._search_file(file_path)
            results.files_searched += 1

            if file_result.matches:
                results.files_with_matches += 1
                results.total_matches += file_result.match_count
                results.results.append(file_result)

                # Report file result
                if self._file_searched_callback:
                    self._file_searched_callback(file_result)

        self._running = False

        # Report completion
        if self._completion_callback:
            self._completion_callback(results)

        return results

    def run_sync(self) -> ContentSearchResults:
        """Run search synchronously (blocking)."""
        return self._run()
