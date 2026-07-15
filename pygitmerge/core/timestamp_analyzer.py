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
Timestamp-only change detection for Git working directory.

Detects files that Git marks as "modified" but whose content is identical
to the HEAD version (only timestamp changed).

Note: This module is UI-framework agnostic. For Qt integration,
use QtTimestampAnalysisWorker from pygitmerge/ui/workers/.
"""

from __future__ import annotations

import hashlib
import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class TimestampAnalysisResult:
    """Result of analyzing a file for timestamp-only or line-ending-only changes."""

    file_path: Path
    is_timestamp_only: bool
    is_line_ending_only: bool = False  # True if only line endings differ (CRLF<->LF)
    content_hash: str | None = None
    head_hash: str | None = None
    error: str | None = None


# Type aliases for callbacks
# file_path, is_timestamp_only, is_line_ending_only
FileAnalyzedCallback = Callable[[Path, bool, bool], None]
ProgressCallback = Callable[[int, int], None]  # current, total
CompletionCallback = Callable[[int, int], None]  # total_files, timestamp_only_count


class TimestampChangeDetector:
    """
    Detect files with only timestamp changes (content identical to HEAD).

    Uses SHA256 hash comparison to determine if file content has actually changed.
    Includes heuristic pre-filters for performance optimization.
    """

    def __init__(
        self,
        max_file_size_mb: float = 10.0,
        binary_size_limit_mb: float = 5.0,
    ):
        """
        Initialize timestamp change detector.

        Args:
            max_file_size_mb: Maximum file size (MB) to analyze for text files
            binary_size_limit_mb: Maximum file size (MB) to analyze for binary files
        """
        self.max_file_size_mb = max_file_size_mb
        self.binary_size_limit_mb = binary_size_limit_mb
        self._cache: dict[str, TimestampAnalysisResult] = {}

    def analyze_file(
        self,
        repo_path: Path,
        file_path: Path,
        git_wrapper=None,
    ) -> bool:
        """
        Check if file has only timestamp changes (content identical to HEAD).

        Args:
            repo_path: Path to repository root
            file_path: Relative path to file within repository
            git_wrapper: GitWrapper instance for accessing HEAD content

        Returns:
            True if file has only timestamp changes, False otherwise
        """
        result = self.analyze_file_full(repo_path, file_path, git_wrapper)
        return result.is_timestamp_only

    def analyze_file_full(
        self,
        repo_path: Path,
        file_path: Path,
        git_wrapper=None,
    ) -> TimestampAnalysisResult:
        """
        Analyze file for timestamp-only and line-ending-only changes.

        Args:
            repo_path: Path to repository root
            file_path: Relative path to file within repository
            git_wrapper: GitWrapper instance for accessing HEAD content

        Returns:
            TimestampAnalysisResult with is_timestamp_only and is_line_ending_only
        """
        if git_wrapper is None:
            return TimestampAnalysisResult(
                file_path=file_path,
                is_timestamp_only=False,
                is_line_ending_only=False,
                error="No git wrapper provided",
            )

        # Generate cache key
        abs_file_path = repo_path / file_path
        cache_key = self._generate_cache_key(abs_file_path, git_wrapper)

        # Check cache first
        if cache_key in self._cache:
            result = self._cache[cache_key]
            if result.error is None:
                return result

        # Perform analysis
        result = self._analyze_file_internal(repo_path, file_path, git_wrapper)

        # Cache result
        if cache_key:
            self._cache[cache_key] = result

        return result

    def _analyze_file_internal(
        self,
        repo_path: Path,
        file_path: Path,
        git_wrapper,
    ) -> TimestampAnalysisResult:
        """
        Internal analysis logic.

        Returns:
            TimestampAnalysisResult with analysis results
        """
        abs_file_path = repo_path / file_path

        # Pre-filter 1: Check file exists
        if not abs_file_path.exists():
            return TimestampAnalysisResult(
                file_path=file_path,
                is_timestamp_only=False,
                error="File does not exist",
            )

        # Pre-filter 2: Check file size
        try:
            file_size_mb = abs_file_path.stat().st_size / (1024 * 1024)
            is_binary = self._is_binary_file(abs_file_path)

            size_limit = self.binary_size_limit_mb if is_binary else self.max_file_size_mb

            if file_size_mb > size_limit:
                logger.debug(
                    f"Skipping {file_path}: Size {file_size_mb:.2f}MB exceeds limit {size_limit}MB"
                )
                return TimestampAnalysisResult(
                    file_path=file_path,
                    is_timestamp_only=False,
                    error=f"File too large ({file_size_mb:.2f}MB)",
                )
        except OSError as e:
            return TimestampAnalysisResult(
                file_path=file_path,
                is_timestamp_only=False,
                error=f"Cannot stat file: {e}",
            )

        # Compute working tree file hash
        try:
            working_hash = self._compute_file_hash(abs_file_path)
        except Exception as e:
            logger.warning(f"Cannot compute hash for {file_path}: {e}")
            return TimestampAnalysisResult(
                file_path=file_path,
                is_timestamp_only=False,
                error=f"Cannot compute hash: {e}",
            )

        # Get HEAD version hash
        try:
            head_hash = self._get_head_file_hash(git_wrapper, file_path)
            if head_hash is None:
                # File not in HEAD (new file)
                return TimestampAnalysisResult(
                    file_path=file_path,
                    is_timestamp_only=False,
                    content_hash=working_hash,
                    head_hash=None,
                )
        except Exception as e:
            logger.warning(f"Cannot get HEAD hash for {file_path}: {e}")
            return TimestampAnalysisResult(
                file_path=file_path,
                is_timestamp_only=False,
                content_hash=working_hash,
                error=f"Cannot get HEAD hash: {e}",
            )

        # Compare hashes
        is_identical = working_hash == head_hash

        if is_identical:
            return TimestampAnalysisResult(
                file_path=file_path,
                is_timestamp_only=True,
                is_line_ending_only=False,
                content_hash=working_hash,
                head_hash=head_hash,
            )

        # Content differs - check if it's line-ending-only change
        # Skip binary files for this check
        if is_binary:
            return TimestampAnalysisResult(
                file_path=file_path,
                is_timestamp_only=False,
                is_line_ending_only=False,
                content_hash=working_hash,
                head_hash=head_hash,
            )

        is_line_ending_only = self._check_line_ending_only(abs_file_path, file_path, git_wrapper)

        return TimestampAnalysisResult(
            file_path=file_path,
            is_timestamp_only=False,
            is_line_ending_only=is_line_ending_only,
            content_hash=working_hash,
            head_hash=head_hash,
        )

    def _compute_file_hash(self, file_path: Path) -> str:
        """
        Compute SHA256 hash of file content.

        Args:
            file_path: Path to file

        Returns:
            Hex digest of SHA256 hash

        Raises:
            OSError: If file cannot be read
        """
        sha256 = hashlib.sha256()

        try:
            with open(file_path, "rb") as f:
                # Read in chunks for memory efficiency
                for chunk in iter(lambda: f.read(8192), b""):
                    sha256.update(chunk)
        except (OSError, PermissionError) as e:
            raise OSError(f"Cannot read file {file_path}: {e}") from e

        return sha256.hexdigest()

    def _get_head_file_hash(self, git_wrapper, file_path: Path) -> str | None:
        """
        Get SHA256 hash of file content at HEAD.

        Args:
            git_wrapper: GitWrapper instance
            file_path: Relative path to file

        Returns:
            Hex digest of SHA256 hash, or None if file not in HEAD
        """
        try:
            # Get file content from HEAD
            content = git_wrapper.get_file_content_at_commit(file_path, "HEAD")

            if content is None:
                return None

            # Compute hash of HEAD content
            sha256 = hashlib.sha256()
            sha256.update(content.encode("utf-8") if isinstance(content, str) else content)
            return sha256.hexdigest()

        except Exception as e:
            logger.debug(f"Cannot get HEAD content for {file_path}: {e}")
            return None

    def _is_binary_file(self, file_path: Path) -> bool:
        """
        Check if file is binary (heuristic).

        Args:
            file_path: Path to file

        Returns:
            True if file appears to be binary
        """
        try:
            # Read first 8KB to detect binary content
            with open(file_path, "rb") as f:
                chunk = f.read(8192)

            # Check for null bytes (common in binary files)
            if b"\x00" in chunk:
                return True

            # Check ratio of non-text bytes
            text_chars = bytearray(
                {7, 8, 9, 10, 12, 13, 27} | set(range(0x20, 0x7F)) | set(range(0x80, 0x100))
            )
            non_text = sum(1 for byte in chunk if byte not in text_chars)

            # If more than 30% non-text, consider binary
            return len(chunk) > 0 and (non_text / len(chunk)) > 0.30

        except (OSError, PermissionError):
            # If we can't read it, assume text (safer default)
            return False

    def _check_line_ending_only(
        self,
        abs_file_path: Path,
        rel_file_path: Path,
        git_wrapper,
    ) -> bool:
        """
        Check if the only difference between working file and HEAD is line endings.

        Requirements for line_ending_only=True:
        - Content is identical when line endings are normalized
        - Working file has consistent line endings (all CRLF or all LF)
        - HEAD file has consistent line endings (all CRLF or all LF)
        - The two files use different line ending styles

        This ensures we only flag complete CRLF<->LF conversions,
        not files where just a few lines have different line endings.

        Args:
            abs_file_path: Absolute path to working file
            rel_file_path: Relative path for git operations
            git_wrapper: GitWrapper instance

        Returns:
            True if only line endings differ (complete conversion)
        """
        try:
            # Read working file content
            with open(abs_file_path, "rb") as f:
                working_content = f.read()

            # Get HEAD content
            head_content = git_wrapper.get_file_content_at_commit(rel_file_path, "HEAD")
            if head_content is None:
                return False

            # Ensure HEAD content is bytes
            if isinstance(head_content, str):
                head_content = head_content.encode("utf-8")

            # Analyze line endings in both files
            working_style = self._detect_line_ending_style(working_content)
            head_style = self._detect_line_ending_style(head_content)

            # Both must have consistent line endings (not mixed)
            if working_style == "mixed" or head_style == "mixed":
                return False

            # Both must have line endings (not empty/single line)
            if working_style == "none" or head_style == "none":
                return False

            # Line ending styles must be different
            if working_style == head_style:
                return False

            # Normalize both to LF and compare
            working_normalized = working_content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            head_normalized = head_content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")

            return working_normalized == head_normalized

        except Exception as e:
            logger.debug(f"Line ending check failed for {rel_file_path}: {e}")
            return False

    def _detect_line_ending_style(self, content: bytes) -> str:
        """
        Detect the line ending style of content.

        Args:
            content: File content as bytes

        Returns:
            "crlf" - All line endings are CRLF
            "lf" - All line endings are LF (no CR present)
            "mixed" - Mix of CRLF and LF (inconsistent)
            "none" - No line endings found
        """
        # Count line endings
        crlf_count = content.count(b"\r\n")
        # Count standalone LF (not part of CRLF)
        # First remove all CRLF, then count remaining LF
        content_without_crlf = content.replace(b"\r\n", b"")
        lf_only_count = content_without_crlf.count(b"\n")
        # Count standalone CR (old Mac style, rare)
        cr_only_count = content_without_crlf.count(b"\r")

        total_line_endings = crlf_count + lf_only_count + cr_only_count

        if total_line_endings == 0:
            return "none"

        # Check for consistency
        if crlf_count > 0 and lf_only_count == 0 and cr_only_count == 0:
            return "crlf"
        elif lf_only_count > 0 and crlf_count == 0 and cr_only_count == 0:
            return "lf"
        else:
            return "mixed"

    def _generate_cache_key(self, file_path: Path, git_wrapper) -> str | None:
        """
        Generate cache key based on file mtime, size, and HEAD commit.

        Args:
            file_path: Absolute path to file
            git_wrapper: GitWrapper instance

        Returns:
            Cache key string, or None if cannot generate
        """
        try:
            stat = file_path.stat()
            mtime = stat.st_mtime
            size = stat.st_size

            # Get HEAD commit SHA
            try:
                head_sha = git_wrapper.get_head_commit_sha()
            except Exception:
                head_sha = "unknown"

            return f"{file_path}:{mtime}:{size}:{head_sha}"

        except OSError:
            return None

    def clear_cache(self):
        """Clear analysis cache."""
        self._cache.clear()

    def invalidate_file(self, file_path: Path):
        """
        Invalidate cache for specific file.

        Args:
            file_path: Path to file
        """
        # Remove all cache entries for this file path
        keys_to_remove = [key for key in self._cache if str(file_path) in key]
        for key in keys_to_remove:
            del self._cache[key]


class TimestampAnalysisWorker:
    """
    Background worker for analyzing files asynchronously.

    Uses threading.Thread for background execution with callbacks.
    For Qt signal integration, use QtTimestampAnalysisWorker.
    """

    def __init__(
        self,
        repo_path: Path,
        file_paths: list[Path],
        git_wrapper,
        detector: TimestampChangeDetector | None = None,
    ):
        """
        Initialize worker.

        Args:
            repo_path: Repository root path
            file_paths: List of files to analyze
            git_wrapper: GitWrapper instance
            detector: Optional TimestampChangeDetector instance (creates new if None)
        """
        self.repo_path = repo_path
        self.file_paths = file_paths
        self.git_wrapper = git_wrapper
        self.detector = detector or TimestampChangeDetector()

        self._should_stop = False
        self._thread: threading.Thread | None = None

        # Callbacks
        self._on_file_analyzed: FileAnalyzedCallback | None = None
        self._on_progress: ProgressCallback | None = None
        self._on_complete: CompletionCallback | None = None

    def set_file_analyzed_callback(self, callback: FileAnalyzedCallback) -> None:
        """Set callback for when a file is analyzed."""
        self._on_file_analyzed = callback

    def set_progress_callback(self, callback: ProgressCallback) -> None:
        """Set callback for progress updates."""
        self._on_progress = callback

    def set_completion_callback(self, callback: CompletionCallback) -> None:
        """Set callback for completion."""
        self._on_complete = callback

    def start(self) -> None:
        """Start analysis in background thread."""
        if self._thread is not None and self._thread.is_alive():
            return  # Already running

        self._should_stop = False
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop analysis gracefully."""
        self._should_stop = True
        if self._thread is not None:
            self._thread.join(timeout=1.0)

    def wait(self, timeout: float | None = None) -> None:
        """Wait for analysis to complete."""
        if self._thread is not None:
            self._thread.join(timeout=timeout)

    def is_running(self) -> bool:
        """Check if analysis is running."""
        return self._thread is not None and self._thread.is_alive()

    # Alias for Qt compatibility
    def isRunning(self) -> bool:
        """Check if analysis is running (Qt compatibility alias)."""
        return self.is_running()

    def _run(self) -> None:
        """Run analysis in background thread."""
        timestamp_only_count = 0
        total = len(self.file_paths)

        for idx, file_path in enumerate(self.file_paths):
            # Check if we should stop
            if self._should_stop:
                logger.info("Timestamp analysis stopped by user")
                break

            # Analyze file
            try:
                result = self.detector.analyze_file_full(
                    self.repo_path, file_path, self.git_wrapper
                )

                if result.is_timestamp_only:
                    timestamp_only_count += 1

                # Emit result (is_timestamp_only, is_line_ending_only)
                if self._on_file_analyzed:
                    self._on_file_analyzed(
                        file_path, result.is_timestamp_only, result.is_line_ending_only
                    )

            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")
                if self._on_file_analyzed:
                    self._on_file_analyzed(file_path, False, False)

            # Emit progress
            if self._on_progress:
                self._on_progress(idx + 1, total)

            # Yield CPU briefly
            time.sleep(0.001)

        # Emit completion
        if self._on_complete:
            self._on_complete(total, timestamp_only_count)
