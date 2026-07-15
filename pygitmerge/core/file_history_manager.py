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
Business logic for File History Explorer.

This module provides the FileHistoryManager class which acts as a bridge
between the UI and the Git operations layer, handling data transformation,
filtering, caching, and business logic.
"""

import logging
from pathlib import Path

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.file_history import (
    CommitType,
    FileHistoryEntry,
    FileHistoryFilters,
)
from pygitmerge.models.repository import Commit

logger = logging.getLogger(__name__)


class FileHistoryManager:
    """
    Manages file history operations and data transformations.

    This class sits between the UI layer (FileHistoryDialog) and the
    Git operations layer (GitWrapper), providing:
    - Data transformation (Commit → FileHistoryEntry)
    - Filter application
    - Diff statistics calculation
    - Caching for performance
    """

    def __init__(self, git_wrapper: GitWrapper):
        """
        Initialize the file history manager.

        Args:
            git_wrapper: GitWrapper instance for Git operations
        """
        self._git = git_wrapper
        self._cache: dict[str, list[FileHistoryEntry]] = {}
        logger.debug("FileHistoryManager initialized")

    def load_history(
        self,
        file_path: Path,
        filters: FileHistoryFilters | None = None,
    ) -> list[FileHistoryEntry]:
        """
        Load file history with optional filters.

        Args:
            file_path: Path to file (relative to repository root)
            filters: Optional filters to apply (defaults to no filters)

        Returns:
            List of FileHistoryEntry objects, newest first

        Raises:
            GitOperationError: If loading history fails
        """
        if filters is None:
            filters = FileHistoryFilters()

        # Check cache (cache based on file path and filter hash)
        cache_key = self._build_cache_key(file_path, filters)
        if cache_key in self._cache:
            logger.debug(f"Cache hit for {file_path}")
            return self._cache[cache_key]

        logger.info(f"Loading history for {file_path} with filters: {filters}")

        # Load commits from git wrapper
        commits = self._git.get_file_history(
            file_path=file_path,
            limit=filters.limit,
            follow_renames=filters.follow_renames,
            since=filters.since,
            until=filters.until,
            author=filters.author,
            message_filter=filters.message_filter,
        )

        # Convert to FileHistoryEntry objects
        entries = [
            self._commit_to_entry(commit, file_path, idx == len(commits) - 1)
            for idx, commit in enumerate(commits)
        ]

        # Apply commit type filter if specified
        if filters.commit_types:
            entries = [e for e in entries if e.commit_type in filters.commit_types]

        # Cache the results
        self._cache[cache_key] = entries

        logger.info(f"Loaded {len(entries)} history entries for {file_path}")
        return entries

    def get_diff_for_entry(self, entry: FileHistoryEntry, parent_sha: str | None = None) -> str:
        """
        Get unified diff for a file history entry.

        Args:
            entry: FileHistoryEntry to get diff for
            parent_sha: Optional parent commit SHA (uses first parent if not specified)

        Returns:
            Unified diff text

        Raises:
            GitOperationError: If diff generation fails
        """
        # If parent SHA not specified, get first parent from commit
        if parent_sha is None:
            parent_sha = self._git.get_commit_parent_sha(entry.sha)

        # If no parent (root commit), show entire file as added
        if parent_sha is None:
            content = self._git.get_file_content(entry.file_path, entry.sha)
            lines = content.splitlines()
            header = f"--- /dev/null\n+++ b/{entry.file_path}\n@@ -0,0 +1,{len(lines)} @@\n"
            diff_lines = "\n".join(f"+{line}" for line in lines)
            return f"{header}{diff_lines}"

        # Get diff between parent and this commit
        return self._git.diff_file_between_commits(parent_sha, entry.sha, entry.file_path)

    def compare_commits(self, commit_sha_a: str, commit_sha_b: str, file_path: Path) -> str:
        """
        Compare file content between two commits.

        Args:
            commit_sha_a: First commit SHA
            commit_sha_b: Second commit SHA
            file_path: Path to file

        Returns:
            Unified diff between the two commits

        Raises:
            GitOperationError: If comparison fails
        """
        return self._git.diff_file_between_commits(commit_sha_a, commit_sha_b, file_path)

    def get_file_content_at_commit(self, commit_sha: str, file_path: Path) -> str:
        """
        Get file content at a specific commit.

        Args:
            commit_sha: Commit SHA
            file_path: Path to file

        Returns:
            File content as string

        Raises:
            GitOperationError: If file not found or operation fails
        """
        return self._git.get_file_content(file_path, commit_sha)

    def restore_file_to_commit(self, commit_sha: str, file_path: Path, stage: bool = True) -> None:
        """
        Restore file to its state at a specific commit.

        Args:
            commit_sha: Commit SHA to restore from
            file_path: Path to file
            stage: If True, stage the restored file

        Raises:
            GitOperationError: If restore operation fails
        """
        logger.info(f"Restoring {file_path} to commit {commit_sha[:7]}")
        self._git.restore_file_to_commit(commit_sha, file_path, stage)

    def clear_cache(self) -> None:
        """Clear the internal cache."""
        self._cache.clear()
        logger.debug("Cache cleared")

    def _commit_to_entry(
        self, commit: Commit, current_file_path: Path, is_first_commit: bool = False
    ) -> FileHistoryEntry:
        """
        Convert a Commit object to a FileHistoryEntry.

        Args:
            commit: Commit object from git_wrapper
            current_file_path: Current file path (may differ from path in this commit)
            is_first_commit: True if this is the first (oldest) commit in history

        Returns:
            FileHistoryEntry object
        """
        # Classify commit type
        commit_type = CommitType.from_message(commit.message, commit.is_merge)

        # Calculate diff statistics
        lines_added, lines_deleted = self._calculate_diff_stats(commit.sha, current_file_path)

        # Detect rename (simplified - can be enhanced later)
        old_file_path = None
        if commit.is_merge:
            # Merge commits may involve complex rename scenarios
            # For now, we don't track renames in merge commits
            pass

        # Get branches containing this commit
        branches = self._git.get_branches_containing_commit(commit.sha, include_remote=False)

        return FileHistoryEntry(
            sha=commit.sha,
            short_sha=commit.short_sha,
            message=commit.message,
            message_short=commit.message_short,
            author=commit.author.name,
            author_email=commit.author.email,
            date=commit.author.timestamp,
            file_path=current_file_path,
            old_file_path=old_file_path,
            lines_added=lines_added,
            lines_deleted=lines_deleted,
            commit_type=commit_type,
            is_merge=commit.is_merge,
            is_pinned=False,
            branches=branches,
        )

    def _calculate_diff_stats(self, commit_sha: str, file_path: Path) -> tuple[int, int]:
        """
        Calculate lines added and deleted for a file in a commit.

        Args:
            commit_sha: Commit SHA
            file_path: Path to file

        Returns:
            Tuple of (lines_added, lines_deleted)
        """
        try:
            # Get diff for this commit
            parent_sha = self._git.get_commit_parent_sha(commit_sha)
            if parent_sha is None:
                # Root commit - all lines are added
                content = self._git.get_file_content(file_path, commit_sha)
                return (len(content.splitlines()), 0)

            # Get diff and count added/deleted lines
            diff_text = self._git.diff_file_between_commits(parent_sha, commit_sha, file_path)

            lines_added = 0
            lines_deleted = 0

            for line in diff_text.splitlines():
                if line.startswith("+") and not line.startswith("+++"):
                    lines_added += 1
                elif line.startswith("-") and not line.startswith("---"):
                    lines_deleted += 1

            return (lines_added, lines_deleted)

        except Exception as e:
            logger.warning(
                f"Failed to calculate diff stats for {file_path} at {commit_sha[:7]}: {e}"
            )
            return (0, 0)

    def _build_cache_key(self, file_path: Path, filters: FileHistoryFilters) -> str:
        """
        Build a cache key from file path and filters.

        Args:
            file_path: Path to file
            filters: Filter parameters

        Returns:
            Cache key string
        """
        # Use hash of filters for cache key
        # Note: Pydantic models are hashable
        filter_parts = [
            str(file_path),
            str(filters.since) if filters.since else "",
            str(filters.until) if filters.until else "",
            filters.author or "",
            filters.message_filter or "",
            ",".join(ct.value for ct in filters.commit_types) if filters.commit_types else "",
            str(filters.follow_renames),
            str(filters.limit),
        ]
        return "|".join(filter_parts)
