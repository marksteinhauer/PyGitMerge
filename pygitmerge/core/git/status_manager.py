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
Git status and staging operations manager.

This module handles:
- Working directory status queries
- File staging/unstaging operations
- Change discarding
- Status caching
"""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper
    from pygitmerge.models.changes import FileChange, WorkingDirectoryStatus

logger = logging.getLogger(__name__)


def _normalize_path_for_git(file_path: Path | str) -> str:
    """
    Normalize a file path for use with Git/pygit2.

    Git always uses forward slashes (/), even on Windows.
    """
    if isinstance(file_path, Path):
        return file_path.as_posix()
    else:
        return str(file_path).replace("\\", "/")


class GitStatusManager:
    """
    Manages Git status queries and staging operations.

    This class handles all status-related functionality including:
    - Querying working directory status (staged, unstaged, untracked files)
    - Staging and unstaging files
    - Discarding changes
    - Status caching for performance

    The manager receives a reference to the GitWrapper to access the repository
    and other shared resources. This coupling is intentional for Phase 1 to
    minimize changes while splitting the god class.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the status manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

        # Status cache - invalidated after short time or by git operations
        self._status_cache: WorkingDirectoryStatus | None = None
        self._status_cache_time: float = 0.0
        self._status_cache_ttl: float = 2.0  # Default: 2s cache TTL

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    @property
    def _repo_path(self) -> Path:
        """Access the repository path."""
        return self._wrapper._repo_path

    @property
    def _cli_backend(self):
        """Access the CLI backend if available."""
        return getattr(self._wrapper, "_cli_backend", None)

    @property
    def _use_cli_for_status(self) -> bool:
        """Check if CLI backend should be used for status."""
        return getattr(self._wrapper, "_use_cli_for_status", False)

    def invalidate_cache(self) -> None:
        """Invalidate the status cache. Call after git operations that modify status."""
        self._status_cache = None
        self._status_cache_time = 0.0

    def _adjust_cache_ttl_for_repo_size(self, file_count: int) -> None:
        """
        Dynamically adjust the cache TTL based on repository size.

        Larger repositories benefit from longer cache times.

        Args:
            file_count: Number of files in the repository (changed + untracked)
        """
        if file_count > 5000:
            new_ttl = 30.0
            logger.info(
                f"Adjusted cache TTL to {new_ttl}s for large repository ({file_count} files)"
            )
        elif file_count > 1000:
            new_ttl = 10.0
            logger.debug(
                f"Adjusted cache TTL to {new_ttl}s for medium repository ({file_count} files)"
            )
        elif file_count > 100:
            new_ttl = 5.0
            logger.debug(
                f"Adjusted cache TTL to {new_ttl}s for small/medium repository ({file_count} files)"
            )
        else:
            new_ttl = 2.0

        self._status_cache_ttl = new_ttl

    def get_working_directory_status(self, use_cache: bool = True) -> WorkingDirectoryStatus:
        """
        Get status of all files in working directory.

        Args:
            use_cache: Whether to use cached status if available (default: True)

        Returns:
            WorkingDirectoryStatus with unstaged and staged files
        """
        from pygitmerge.models.changes import (
            FileChange,
            FileStatus,
            WorkingDirectoryStatus,
        )
        from pygitmerge.utils.logging_config import PerfTimer

        # Check cache first
        if use_cache and self._status_cache is not None:
            cache_age = time.time() - self._status_cache_time
            if cache_age < self._status_cache_ttl:
                logger.debug(f"Using cached status (age: {cache_age * 1000:.1f}ms)")
                return self._status_cache

        # Use CLI backend if available (much faster on Windows)
        if self._use_cli_for_status and self._cli_backend:
            try:
                with PerfTimer("git_status") as timer:
                    result = self._cli_backend.get_working_directory_status()
                    file_count = len(result.get_all_changes()) + len(result.untracked_files)
                    timer.add_detail("files", file_count)
                    timer.add_detail("backend", "cli")

                # Adjust cache TTL based on repository size
                self._adjust_cache_ttl_for_repo_size(file_count)

                # Cache the result
                self._status_cache = result
                self._status_cache_time = time.time()
                return result
            except Exception as e:
                logger.warning(f"CLI backend failed, falling back to pygit2: {e}")
                # Fall through to pygit2

        try:
            unstaged: list[FileChange] = []
            staged: list[FileChange] = []
            untracked: list[Path] = []
            conflicted: list[FileChange] = []

            with PerfTimer("git_status") as timer:
                status_dict = self._repo.status()
                timer.add_detail("files", len(status_dict))
                timer.add_detail("backend", "pygit2")

            for filepath, flags in status_dict.items():
                path = Path(filepath)

                # Check if file is untracked
                if flags & pygit2.GIT_STATUS_WT_NEW:
                    untracked.append(path)
                    continue

                # Check if file is ignored
                if flags & pygit2.GIT_STATUS_IGNORED:
                    continue

                # Check for conflicts FIRST - conflicts are handled separately
                if flags & pygit2.GIT_STATUS_CONFLICTED:
                    conflicted.append(
                        FileChange(path=path, status=FileStatus.CONFLICTED, staged=False)
                    )
                    continue

                # Determine status
                status = None
                is_staged = False

                # Check index (staged) status
                if flags & pygit2.GIT_STATUS_INDEX_NEW:
                    status = FileStatus.ADDED
                    is_staged = True
                elif flags & pygit2.GIT_STATUS_INDEX_MODIFIED:
                    status = FileStatus.MODIFIED
                    is_staged = True
                elif flags & pygit2.GIT_STATUS_INDEX_DELETED:
                    status = FileStatus.DELETED
                    is_staged = True
                elif flags & pygit2.GIT_STATUS_INDEX_RENAMED:
                    status = FileStatus.RENAMED
                    is_staged = True

                # Check working tree (unstaged) status
                if flags & pygit2.GIT_STATUS_WT_MODIFIED:
                    if not is_staged:
                        status = FileStatus.MODIFIED
                    else:
                        # File has both staged and unstaged changes
                        unstaged.append(
                            FileChange(path=path, status=FileStatus.MODIFIED, staged=False)
                        )
                elif flags & pygit2.GIT_STATUS_WT_DELETED:
                    if not is_staged:
                        status = FileStatus.DELETED
                    else:
                        unstaged.append(
                            FileChange(path=path, status=FileStatus.DELETED, staged=False)
                        )
                elif flags & pygit2.GIT_STATUS_WT_RENAMED:
                    if not is_staged:
                        status = FileStatus.RENAMED

                if status:
                    change = FileChange(path=path, status=status, staged=is_staged)
                    if is_staged:
                        staged.append(change)
                    else:
                        unstaged.append(change)

            # During a merge, also show files that differ from MERGE_HEAD
            if self._wrapper.is_merge_in_progress():
                staged = self._add_merge_staged_files(staged)

            # Check for files with conflict markers that Git doesn't report as
            # CONFLICTED — but ONLY while an operation that can leave such
            # markers is in progress. Running this always meant any file that
            # merely *contains* "<<<<<<<"/"======="/">>>>>>>" (docs about git,
            # test fixtures, generated files) was permanently shown as
            # CONFLICTED and could not be staged (BUG-C11).
            if (
                self._wrapper.is_merge_in_progress()
                or self._wrapper.is_rebase_in_progress()
                or self._wrapper.is_cherry_pick_in_progress()
            ):
                conflicted = self._add_files_with_conflict_markers(
                    conflicted, unstaged, staged, untracked
                )

            result = WorkingDirectoryStatus(
                unstaged_changes=unstaged,
                staged_changes=staged,
                untracked_files=untracked,
                conflicted_files=conflicted,
            )

            # Adjust cache TTL based on repository size
            file_count = len(result.get_all_changes()) + len(result.untracked_files)
            self._adjust_cache_ttl_for_repo_size(file_count)

            # Cache the result
            self._status_cache = result
            self._status_cache_time = time.time()

            return result

        except Exception as e:
            raise GitOperationError("get_working_directory_status", str(e))

    def _add_merge_staged_files(self, staged: list[FileChange]) -> list[FileChange]:
        """
        Add files that are staged for a merge commit but don't appear in normal status.

        During a merge, if a conflict is resolved with content identical to HEAD,
        pygit2's status() won't show it as changed. But it should still appear
        in staged changes because it will be part of the merge commit.

        Args:
            staged: Current list of staged FileChange objects

        Returns:
            Updated list with merge-related staged files added
        """
        from pygitmerge.models.changes import FileChange, FileStatus

        try:
            merge_head_path = Path(self._repo.path) / "MERGE_HEAD"
            if not merge_head_path.exists():
                return staged

            # Get files already in staged list
            staged_paths = {change.path for change in staged}

            # Get conflicted files from git status - never add conflicted files to staged
            status_dict = self._repo.status()
            conflicted_paths = {
                Path(filepath)
                for filepath, flags in status_dict.items()
                if flags & pygit2.GIT_STATUS_CONFLICTED
            }

            # Read MERGE_HEAD commit
            merge_head_id = pygit2.Oid(hex=merge_head_path.read_text().strip())
            merge_commit = self._repo[merge_head_id]

            # Get HEAD tree for comparison
            try:
                head_commit = self._repo.head.peel(pygit2.Commit)
                head_tree = head_commit.tree
            except Exception:
                return staged

            # Compare index to MERGE_HEAD tree
            diff_to_merge = self._repo.index.diff_to_tree(merge_commit.tree)

            # Compare index to HEAD tree to check if actually staged
            diff_to_head = self._repo.index.diff_to_tree(head_tree)
            staged_in_index = {Path(patch.delta.new_file.path) for patch in diff_to_head}

            for patch in diff_to_merge:
                file_path = Path(patch.delta.new_file.path)

                if file_path in staged_paths:
                    continue
                if file_path in conflicted_paths:
                    continue
                if file_path not in staged_in_index:
                    continue

                status_char = patch.delta.status_char()
                if status_char == "M":
                    status = FileStatus.MODIFIED
                elif status_char == "A":
                    status = FileStatus.ADDED
                elif status_char == "D":
                    status = FileStatus.DELETED
                else:
                    status = FileStatus.MODIFIED

                staged.append(FileChange(path=file_path, status=status, staged=True))

            return staged

        except Exception:
            return staged

    def _add_files_with_conflict_markers(
        self,
        conflicted: list[FileChange],
        unstaged: list[FileChange],
        staged: list[FileChange],
        untracked: list[Path],
    ) -> list[FileChange]:
        """
        Check for files with conflict markers that Git doesn't report as CONFLICTED.

        Args:
            conflicted: Current list of conflicted FileChange objects
            unstaged: List of unstaged FileChange objects
            staged: List of staged FileChange objects
            untracked: List of untracked file paths

        Returns:
            Updated list of conflicted files
        """
        from pygitmerge.models.changes import FileChange, FileStatus

        conflicted_paths = {change.path for change in conflicted}

        files_to_check: list[tuple[Path, FileChange | None]] = []

        for change in unstaged:
            if change.path not in conflicted_paths:
                files_to_check.append((change.path, change))

        for change in staged:
            if change.path not in conflicted_paths:
                files_to_check.append((change.path, change))

        for path in untracked:
            if path not in conflicted_paths:
                files_to_check.append((path, None))

        for path, _existing_change in files_to_check:
            if self._wrapper.file_has_conflict_markers(path):
                unstaged[:] = [c for c in unstaged if c.path != path]
                staged[:] = [c for c in staged if c.path != path]
                untracked[:] = [p for p in untracked if p != path]

                conflicted.append(FileChange(path=path, status=FileStatus.CONFLICTED, staged=False))

        return conflicted

    def stage_file(self, file_path: Path) -> None:
        """
        Stage a file for commit.

        Handles both existing files (add) and deleted files (remove from index).

        Args:
            file_path: Path to file to stage (relative to repo root)
        """
        try:
            index = self._repo.index
            index.read()
            file_str = _normalize_path_for_git(file_path)

            # Check if file exists on disk
            full_path = Path(self._repo.workdir) / file_path
            if full_path.exists():
                # File exists: add to index
                index.add(file_str)
            else:
                # File deleted: remove from index to stage the deletion
                index.remove(file_str)

            index.write()
            self._status_cache = None

        except Exception as e:
            raise GitOperationError("stage_file", str(e))

    def unstage_file(self, file_path: Path) -> None:
        """
        Unstage a file.

        Args:
            file_path: Path to file to unstage
        """
        try:
            index = self._repo.index
            index.read()
            file_str = _normalize_path_for_git(file_path)

            try:
                head_commit = self._repo.head.peel(pygit2.Commit)
                head_tree = head_commit.tree

                try:
                    entry = head_tree[file_str]
                    # File exists in HEAD - restore it to index
                    index.add(pygit2.IndexEntry(file_str, entry.id, entry.filemode))
                except KeyError:
                    # File doesn't exist in HEAD (new file) - remove from index
                    try:
                        index.remove(file_str)
                    except (KeyError, OSError):
                        pass

            except pygit2.GitError:
                # No HEAD commit (empty repo) - remove from index
                try:
                    index.remove(file_str)
                except (KeyError, OSError):
                    pass

            index.write()
            self._status_cache = None

        except Exception as e:
            raise GitOperationError("unstage_file", str(e))

    def stage_all(self) -> None:
        """Stage all changed files."""
        try:
            index = self._repo.index
            index.read()
            index.add_all()
            index.write()
            self._status_cache = None

        except Exception as e:
            raise GitOperationError("stage_all", str(e))

    def unstage_all(self) -> None:
        """Unstage all files."""
        try:
            status = self.get_working_directory_status()
            staged_files = [change.path for change in status.staged_changes]

            for file_path in staged_files:
                try:
                    self.unstage_file(file_path)
                except GitOperationError:
                    pass

        except Exception as e:
            raise GitOperationError("unstage_all", str(e))

    def discard_changes(self, file_path: Path) -> None:
        """
        Discard changes to a file (restore to HEAD).

        Args:
            file_path: Path to file (absolute or relative to repo)
        """
        try:
            if file_path.is_absolute():
                rel_path = file_path.relative_to(self._repo_path)
            else:
                rel_path = file_path

            rel_path_str = _normalize_path_for_git(rel_path)

            self._repo.checkout_head(
                paths=[rel_path_str],
                strategy=pygit2.GIT_CHECKOUT_FORCE,
            )

            # Update index to refresh stat cache
            # This is necessary for timestamp-only changes where the content
            # is identical to HEAD but the stat info differs
            full_path = self._repo_path / rel_path
            if full_path.exists():
                index = self._repo.index
                index.read()
                index.add(rel_path_str)
                index.write()

            self._status_cache = None

        except Exception as e:
            raise GitOperationError("discard_changes", str(e))

    def delete_untracked_file(self, file_path: Path) -> None:
        """
        Delete an untracked file from the working directory.

        Args:
            file_path: Path to file (absolute or relative to repo)
        """
        try:
            if file_path.is_absolute():
                abs_path = file_path
            else:
                abs_path = self._repo_path / file_path

            if abs_path.exists():
                abs_path.unlink()
                self._status_cache = None
            else:
                raise GitOperationError(
                    "delete_untracked_file",
                    f"File does not exist: {file_path}",
                )

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("delete_untracked_file", str(e))

    def analyze_timestamp_changes_async(
        self,
        modified_files: list,
        callback=None,
    ):
        """
        Analyze modified files for timestamp-only changes asynchronously.

        Args:
            modified_files: List of FileChange objects with status MODIFIED
            callback: Optional callback(file_path, is_timestamp_only) called for each file

        Returns:
            TimestampAnalysisWorker instance (call .start() to begin analysis)

        Note:
            The worker uses a callback-based API. For Qt signal integration,
            wrap with QtTimestampAnalysisWorker from pygitmerge.ui.workers.
        """
        from pygitmerge.core.timestamp_analyzer import (
            TimestampAnalysisWorker,
            TimestampChangeDetector,
        )

        # Extract file paths
        file_paths = [fc.path for fc in modified_files if fc.status.value == "M"]

        if not file_paths:
            return None

        # Create detector (reuse if exists)
        if not hasattr(self, "_timestamp_detector"):
            self._timestamp_detector = TimestampChangeDetector()

        # Create worker
        worker = TimestampAnalysisWorker(
            repo_path=self._repo_path,
            file_paths=file_paths,
            git_wrapper=self._wrapper,
            detector=self._timestamp_detector,
        )

        # Set callback if provided
        if callback:
            worker.set_file_analyzed_callback(callback)

        return worker
