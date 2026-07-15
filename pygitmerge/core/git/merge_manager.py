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
Git merge operations manager.

This module handles:
- Merge operations (merge, abort, complete)
- Cherry-pick operations
- Revert operations
- Conflict resolution
"""

from __future__ import annotations

import logging
import re
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import BranchNotFoundError, GitOperationError
from pygitmerge.models.conflict import (
    Conflict,
    ConflictContent,
    ConflictType,
    MergeResult,
    MergeState,
    MergeStatus,
)
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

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


class GitMergeManager:
    """
    Manages Git merge, cherry-pick, and revert operations.

    This class handles all merge-related functionality including:
    - Merging branches
    - Cherry-picking commits
    - Reverting commits
    - Conflict detection and resolution

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the merge manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    @property
    def _repo_path(self) -> Path:
        """Access the repository path."""
        return self._wrapper._repo_path

    # =========================================================================
    # Merge Operations
    # =========================================================================

    def get_conflicted_files(self) -> list[Path]:
        """Get list of files with merge conflicts."""
        conflicted = []
        try:
            index = self._repo.index
            index.read()

            for entry in index:
                if index.conflicts and entry.path in [c[0].path for c in index.conflicts if c[0]]:
                    conflicted.append(Path(entry.path))

        except Exception as e:
            raise GitOperationError("get_conflicted_files", str(e))

        return list(set(conflicted))

    def merge(self, branch: str, strategy: str = "recursive") -> MergeResult:
        """
        Merge a branch into the current branch.

        Args:
            branch: Branch name to merge (local or remote ref like "origin/branch")
            strategy: Merge strategy (recursive, ours, theirs)

        Returns:
            MergeResult with status and conflicts if any

        Raises:
            BranchNotFoundError: If branch doesn't exist
            GitOperationError: On merge failure
        """
        # Check if branch exists (local or remote)
        branch_exists = branch in self._repo.branches.local or (
            "/" in branch and branch in self._repo.branches.remote
        )
        if not branch_exists:
            raise BranchNotFoundError(branch)

        try:
            # Get branch reference (try local first, then remote)
            merge_branch = self._repo.branches.get(branch)
            if not merge_branch and "/" in branch:
                merge_branch = self._repo.branches.remote.get(branch)
            if not merge_branch:
                raise BranchNotFoundError(branch)

            # Get current branch name
            current_branch = (
                self._repo.head.shorthand if not self._wrapper.is_head_detached() else None
            )

            # Try to merge
            merge_result, _ = self._repo.merge_analysis(merge_branch.target)

            # Fast-forward merge
            if merge_result & pygit2.GIT_MERGE_ANALYSIS_FASTFORWARD:
                self._repo.checkout_tree(self._repo.get(merge_branch.target))
                ref = self._repo.lookup_reference(self._repo.head.name)
                ref.set_target(merge_branch.target)

                return MergeResult(
                    success=True,
                    is_fast_forward=True,
                    has_conflicts=False,
                    conflicts=[],
                    merge_commit_sha=str(merge_branch.target),
                )

            # Normal merge
            if merge_result & pygit2.GIT_MERGE_ANALYSIS_NORMAL:
                self._repo.merge(merge_branch.target)

                # Check for conflicts
                index = self._repo.index
                if index.conflicts:
                    # Has conflicts
                    conflicts = self._parse_merge_conflicts()

                    # Store merge state
                    merge_head_file = Path(self._repo.path) / "MERGE_HEAD"
                    merge_head_file.write_text(str(merge_branch.target))

                    merge_msg_file = Path(self._repo.path) / "MERGE_MSG"
                    merge_msg_file.write_text(
                        f"Merge branch '{branch}' into {current_branch or 'HEAD'}"
                    )

                    return MergeResult(
                        success=False,
                        is_fast_forward=False,
                        has_conflicts=True,
                        conflicts=conflicts,
                    )
                else:
                    # No conflicts, can auto-commit
                    tree = index.write_tree()

                    # Get signature from config or use default
                    try:
                        sig = self._repo.default_signature
                    except Exception:
                        sig = pygit2.Signature("PyGitMerge", "noreply@pygitmerge.local")

                    message = f"Merge branch '{branch}' into {current_branch or 'HEAD'}"
                    commit_sha = self._repo.create_commit(
                        "HEAD",
                        sig,
                        sig,
                        message,
                        tree,
                        [self._repo.head.target, merge_branch.target],
                    )

                    # Cleanup merge state
                    self._repo.state_cleanup()

                    # NOTE: Do NOT force-checkout HEAD here. repo.merge() already
                    # updated the working tree with the merge result (verified) and
                    # deliberately preserves unrelated uncommitted changes. A
                    # GIT_CHECKOUT_FORCE would hard-reset every tracked file and
                    # silently destroy the user's uncommitted work (BUG-C2).

                    return MergeResult(
                        success=True,
                        is_fast_forward=False,
                        has_conflicts=False,
                        conflicts=[],
                        merge_commit_sha=str(commit_sha),
                    )

            # Already up to date
            return MergeResult(
                success=True,
                is_fast_forward=False,
                has_conflicts=False,
                conflicts=[],
                message="Already up to date",
            )

        except BranchNotFoundError:
            raise
        except Exception as e:
            raise GitOperationError("merge", str(e))

    def is_merge_in_progress(self) -> bool:
        """
        Check if a merge is currently in progress.

        Returns:
            True if merge in progress
        """
        merge_head_file = Path(self._repo.path) / "MERGE_HEAD"
        return merge_head_file.exists()

    def get_merge_state(self) -> MergeState:
        """
        Get current merge state.

        Returns:
            MergeState with current status and conflicts
        """
        if not self.is_merge_in_progress():
            return MergeState(status=MergeStatus.IDLE)

        try:
            # Read merge metadata
            merge_head_file = Path(self._repo.path) / "MERGE_HEAD"
            merge_msg_file = Path(self._repo.path) / "MERGE_MSG"

            # Check if merge is in progress
            _ = merge_head_file.read_text().strip() if merge_head_file.exists() else None

            # Parse merge message to get source branch
            source_branch = None
            if merge_msg_file.exists():
                msg = merge_msg_file.read_text(encoding="utf-8")
                # Extract branch name from "Merge branch 'feature' into main"
                match = re.search(r"Merge branch '([^']+)'", msg)
                if match:
                    source_branch = match.group(1)

            # Get current branch
            target_branch = (
                self._repo.head.shorthand if not self._wrapper.is_head_detached() else None
            )

            # Get conflicts
            conflicts = self._parse_merge_conflicts()

            return MergeState(
                status=MergeStatus.MERGING,
                source_branch=source_branch,
                target_branch=target_branch,
                conflicts=conflicts,
            )

        except Exception as e:
            raise GitOperationError("get_merge_state", str(e))

    def abort_merge(self) -> None:
        """
        Abort an in-progress merge.

        Raises:
            GitOperationError: If no merge in progress or abort fails
        """
        if not self.is_merge_in_progress():
            raise GitOperationError("abort_merge", "No merge in progress")

        try:
            # Reset to HEAD
            self._repo.reset(self._repo.head.target, pygit2.GIT_RESET_HARD)

            # Cleanup merge state
            self._repo.state_cleanup()

        except Exception as e:
            raise GitOperationError("abort_merge", str(e))

    def _get_stage_content(self, file_path: Path, stage: int) -> str | None:
        """
        Get content from a specific index stage using git show.

        Args:
            file_path: Path to the file
            stage: Index stage (1=base/ancestor, 2=ours, 3=theirs)

        Returns:
            File content as string, or None if stage doesn't exist
        """
        try:
            result = subprocess.run(
                ["git", "show", f":{stage}:{file_path}"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(self._repo_path),
                **get_subprocess_kwargs(),
            )
            if result.returncode == 0:
                return result.stdout
            return None
        except Exception:
            return None

    def get_conflict_content(self, file_path: Path) -> ConflictContent:
        """
        Get conflict content for a file showing all three sides.

        Args:
            file_path: Path to conflicted file

        Returns:
            ConflictContent with base, ours, theirs versions

        Raises:
            GitOperationError: If file not in conflict
        """
        try:
            index = self._repo.index
            index.read()

            # Get conflict entries by iterating
            # Normalize file_path to string for comparison
            file_path_str = str(file_path)
            conflict = None

            # index.conflicts may be None if there are no conflicts
            if index.conflicts is not None:
                for conf in index.conflicts:
                    ancestor, ours, theirs = conf
                    path = (
                        ours.path
                        if ours
                        else (theirs.path if theirs else ancestor.path if ancestor else None)
                    )
                    if path and (path == file_path_str or Path(path) == file_path):
                        conflict = conf
                        break

            if not conflict:
                # Try alternative method using git ls-files -u to check for unmerged entries
                # and git show :N:path to get content
                try:
                    # Check if file has unmerged stages
                    result = subprocess.run(
                        ["git", "ls-files", "-u", "--", str(file_path)],
                        capture_output=True,
                        text=True,
                        cwd=str(self._repo_path),
                        **get_subprocess_kwargs(),
                    )
                    if result.returncode == 0 and result.stdout.strip():
                        # File has unmerged stages, try to get them
                        base_content = self._get_stage_content(file_path, 1)  # Stage 1 = Base
                        ours_content = self._get_stage_content(file_path, 2)  # Stage 2 = Ours
                        theirs_content = self._get_stage_content(file_path, 3)  # Stage 3 = Theirs

                        file_full_path = self._repo_path / file_path
                        conflicted_content = (
                            file_full_path.read_text(encoding="utf-8")
                            if file_full_path.exists()
                            else ""
                        )

                        return ConflictContent(
                            file_path=file_path,
                            conflicted_content=conflicted_content,
                            base_content=base_content,
                            ours_content=ours_content,
                            theirs_content=theirs_content,
                        )
                except Exception:
                    pass

                raise GitOperationError("get_conflict_content", f"No conflict for {file_path}")

            ancestor, ours, theirs = conflict

            # Read versions
            base_content = None
            if ancestor:
                blob = self._repo[ancestor.id]
                base_content = blob.data.decode("utf-8", errors="replace")

            ours_content = None
            if ours:
                blob = self._repo[ours.id]
                ours_content = blob.data.decode("utf-8", errors="replace")

            theirs_content = None
            if theirs:
                blob = self._repo[theirs.id]
                theirs_content = blob.data.decode("utf-8", errors="replace")

            # Read conflicted file from disk
            file_full_path = self._repo_path / file_path
            conflicted_content = (
                file_full_path.read_text(encoding="utf-8") if file_full_path.exists() else ""
            )

            return ConflictContent(
                file_path=file_path,
                conflicted_content=conflicted_content,
                base_content=base_content,
                ours_content=ours_content,
                theirs_content=theirs_content,
            )

        except Exception as e:
            raise GitOperationError("get_conflict_content", str(e))

    def resolve_conflict(self, file_path: Path, content: str) -> None:
        """
        Resolve a conflict by writing resolved content and staging the file.

        Args:
            file_path: Path to conflicted file
            content: Resolved content

        Raises:
            GitOperationError: On resolution failure
        """
        try:
            # Write resolved content
            file_full_path = self._repo_path / file_path
            file_full_path.write_text(content, encoding="utf-8")

            # Stage the file
            index = self._repo.index
            index.read()
            index.add(_normalize_path_for_git(file_path))
            index.write()

        except Exception as e:
            raise GitOperationError("resolve_conflict", str(e))

    def stage_resolved_file(self, file_path: Path) -> None:
        """
        Stage a resolved file.

        Args:
            file_path: Path to file to stage

        Raises:
            GitOperationError: On staging failure
        """
        try:
            index = self._repo.index
            index.read()
            index.add(_normalize_path_for_git(file_path))
            index.write()

        except Exception as e:
            raise GitOperationError("stage_resolved_file", str(e))

    def restore_conflict(self, file_path: Path) -> None:
        """
        Restore a file to its conflicted state.

        This is useful when a file with conflict markers was accidentally
        staged (marking the conflict as "resolved") but the conflict
        markers are still in the file.

        Uses: git checkout --conflict=merge -- <file>

        Args:
            file_path: Path to file to restore to conflict state

        Raises:
            GitOperationError: If not in a merge or restore fails
        """
        if not self.is_merge_in_progress():
            raise GitOperationError("restore_conflict", "No merge in progress")

        try:
            # Check if the file is tracked by Git
            # git ls-files returns empty if file is not tracked
            check_result = subprocess.run(
                ["git", "ls-files", "--", str(file_path)],
                cwd=str(self._repo_path),
                capture_output=True,
                text=True,
                **get_subprocess_kwargs(),
            )

            if not check_result.stdout.strip():
                raise GitOperationError(
                    "restore_conflict",
                    f"File '{file_path}' is not tracked by Git. "
                    "Only tracked files can have their conflict state restored.",
                )

            # Use git checkout --conflict=merge to restore the conflict state
            result = subprocess.run(
                ["git", "checkout", "--conflict=merge", "--", str(file_path)],
                cwd=str(self._repo_path),
                capture_output=True,
                text=True,
                **get_subprocess_kwargs(),
            )

            if result.returncode != 0:
                raise GitOperationError(
                    "restore_conflict", result.stderr or "Failed to restore conflict"
                )

        except subprocess.SubprocessError as e:
            raise GitOperationError("restore_conflict", str(e))

    def file_has_conflict_markers(self, file_path: Path) -> bool:
        """
        Check if a file contains Git conflict markers.

        Args:
            file_path: Path to file to check

        Returns:
            True if file contains conflict markers
        """
        try:
            full_path = self._repo_path / file_path
            if not full_path.exists():
                return False

            content = full_path.read_text(encoding="utf-8", errors="replace")

            # Check for standard Git conflict markers at the start of lines
            # Git markers are: <<<<<<< (ours), ======= (separator), >>>>>>> (theirs)
            # They must be at line start and have exactly 7 characters
            has_ours = bool(re.search(r"^<{7}\s", content, re.MULTILINE))
            has_separator = bool(re.search(r"^={7}$", content, re.MULTILINE))
            has_theirs = bool(re.search(r"^>{7}\s", content, re.MULTILINE))

            return has_ours and has_separator and has_theirs

        except Exception:
            return False

    def complete_merge(self, message: str) -> str:
        """
        Complete a merge after resolving all conflicts.

        Args:
            message: Commit message

        Returns:
            Commit SHA

        Raises:
            GitOperationError: If merge cannot be completed
        """
        if not self.is_merge_in_progress():
            raise GitOperationError("complete_merge", "No merge in progress")

        try:
            index = self._repo.index
            index.read()

            # Check for remaining conflicts
            if index.conflicts:
                raise GitOperationError("complete_merge", "Unresolved conflicts remain")

            # Read MERGE_HEAD to get parent commits
            merge_head_file = Path(self._repo.path) / "MERGE_HEAD"
            merge_head = merge_head_file.read_text().strip()
            merge_parent = pygit2.Oid(hex=merge_head)

            # Create merge commit
            tree = index.write_tree()

            # Get signature from config or use default
            try:
                sig = self._repo.default_signature
            except Exception:
                sig = pygit2.Signature("PyGitMerge", "noreply@pygitmerge.local")

            commit_sha = self._repo.create_commit(
                "HEAD",
                sig,
                sig,
                message,
                tree,
                [self._repo.head.target, merge_parent],
            )

            # Cleanup merge state
            self._repo.state_cleanup()

            return str(commit_sha)

        except Exception as e:
            raise GitOperationError("complete_merge", str(e))

    def _parse_merge_conflicts(self) -> list[Conflict]:
        """
        Parse merge conflicts from index.

        Returns:
            List of Conflict objects
        """
        conflicts = []

        try:
            index = self._repo.index
            index.read()

            if not index.conflicts:
                return []

            for conflict in index.conflicts:
                ancestor, ours, theirs = conflict

                if not ours and not theirs:
                    continue

                file_path = Path(ours.path if ours else theirs.path)

                # Determine conflict type
                conflict_type = ConflictType.CONTENT
                if not ancestor:
                    conflict_type = ConflictType.BOTH_ADDED
                elif not ours:
                    conflict_type = ConflictType.DELETE_MODIFY
                elif not theirs:
                    conflict_type = ConflictType.MODIFY_DELETE

                conflicts.append(
                    Conflict(
                        file_path=file_path,
                        conflict_type=conflict_type,
                        resolved=False,
                    )
                )

        except Exception:
            pass

        return conflicts
