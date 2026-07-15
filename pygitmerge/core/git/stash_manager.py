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
Git stash operations manager.

This module handles:
- Listing stashes
- Creating stashes
- Applying and popping stashes
- Dropping stashes
- Showing stash contents
"""

from __future__ import annotations

import logging
import subprocess
from datetime import datetime
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError, MergeConflictError
from pygitmerge.models.repository import Author, Commit, Stash
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitStashManager:
    """
    Manages Git stash operations.

    This class handles all stash-related functionality including:
    - Listing all stashes
    - Creating new stashes
    - Applying stashes
    - Dropping stashes
    - Showing stash contents and diffs

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the stash manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    def _run_stash_command(
        self, args: list[str], operation: str, error_prefix: str
    ) -> subprocess.CompletedProcess:
        """
        Run a git stash command with consistent error handling.

        Args:
            args: Arguments to pass to 'git stash' (e.g., ['push', '-m', 'msg'])
            operation: Operation name for error reporting
            error_prefix: Prefix for error messages

        Returns:
            CompletedProcess result

        Raises:
            GitOperationError: If the command fails
        """
        try:
            result = subprocess.run(
                ["git", "stash"] + args,
                cwd=str(self._repo.workdir),
                capture_output=True,
                text=True,
                timeout=120,
                **get_subprocess_kwargs(),
            )
            if result.returncode != 0:
                error_msg = result.stderr.strip() or result.stdout.strip() or "Unknown error"
                raise GitOperationError(operation, f"{error_prefix}: {error_msg}")
            return result
        except (subprocess.SubprocessError, subprocess.TimeoutExpired) as e:
            raise GitOperationError(operation, f"{error_prefix}: {e}")

    def stash_list(self) -> list[Stash]:
        """
        List all stashes in the repository.

        Returns:
            List of Stash objects, newest first (index 0 is most recent)
        """
        stashes = []

        try:
            result = subprocess.run(
                ["git", "stash", "list", "--format=%H|%s"],
                cwd=str(self._repo.workdir),
                capture_output=True,
                text=True,
                **get_subprocess_kwargs(),
            )

            if result.returncode != 0:
                return []

            lines = result.stdout.strip().split("\n")
            for index, line in enumerate(lines):
                if not line:
                    continue

                parts = line.split("|", 1)
                if len(parts) == 2:
                    sha, message = parts
                    try:
                        commit_obj = self._repo.get(sha)
                        if commit_obj:
                            commit = self._wrapper._pygit2_commit_to_model(commit_obj)
                            stashes.append(Stash(index=index, message=message, commit=commit))
                    except Exception:
                        # If we can't get the commit, create a minimal stash entry
                        full_sha = sha.ljust(40, "0")
                        now = datetime.now()
                        unknown_author = Author(
                            name="Unknown",
                            email="unknown@unknown",
                            timestamp=now,
                        )
                        stashes.append(
                            Stash(
                                index=index,
                                message=message,
                                commit=Commit(
                                    sha=full_sha,
                                    message=message,
                                    author=unknown_author,
                                    committer=unknown_author,
                                    parents=[],
                                    tree_sha=full_sha,
                                ),
                            )
                        )

        except Exception as e:
            raise GitOperationError("stash_list", f"Failed to list stashes: {e}")

        return stashes

    def stash_save(self, message: str = "", include_untracked: bool = False) -> bool:
        """
        Create a new stash with the current changes.

        Args:
            message: Optional stash message
            include_untracked: Whether to include untracked files

        Returns:
            True if stash was created, False if there was nothing to stash

        Raises:
            GitOperationError: If stash operation fails
        """
        args = ["push"]
        if message:
            args.extend(["-m", message])
        if include_untracked:
            args.append("-u")

        try:
            self._run_stash_command(args, "stash_save", "Failed to create stash")
            return True
        except GitOperationError as e:
            if "No local changes to save" in str(e):
                return False
            raise

    def stash_apply(self, index: int = 0, drop: bool = False) -> None:
        """
        Apply a stash to the working directory.

        Args:
            index: Stash index (0 = most recent)
            drop: If True, drop the stash after applying (stash pop behavior)

        Raises:
            GitOperationError: If apply fails (e.g., conflicts)
        """
        action = "pop" if drop else "apply"
        args = [action, f"stash@{{{index}}}"]

        try:
            self._run_stash_command(args, "stash_apply", "Failed to apply stash")
        except GitOperationError as e:
            if "CONFLICT" in str(e):
                raise MergeConflictError(f"Conflicts while applying stash: {e}")
            raise

    def stash_drop(self, index: int = 0) -> None:
        """
        Drop (delete) a stash.

        Args:
            index: Stash index to drop (0 = most recent)

        Raises:
            GitOperationError: If drop fails
        """
        self._run_stash_command(
            ["drop", f"stash@{{{index}}}"], "stash_drop", "Failed to drop stash"
        )

    def stash_clear(self) -> None:
        """
        Clear all stashes.

        Raises:
            GitOperationError: If clear fails
        """
        self._run_stash_command(["clear"], "stash_clear", "Failed to clear stashes")

    def stash_show(self, index: int = 0) -> list[str]:
        """
        Show the files changed in a stash.

        Args:
            index: Stash index (0 = most recent)

        Returns:
            List of file paths changed in the stash

        Raises:
            GitOperationError: If show fails
        """
        result = self._run_stash_command(
            ["show", "--name-only", f"stash@{{{index}}}"],
            "stash_show",
            "Failed to show stash",
        )
        return [f for f in result.stdout.strip().split("\n") if f]

    def stash_diff(self, index: int = 0) -> str:
        """
        Get the diff of a stash.

        Args:
            index: Stash index (0 = most recent)

        Returns:
            Diff string

        Raises:
            GitOperationError: If diff fails
        """
        result = self._run_stash_command(
            ["show", "-p", f"stash@{{{index}}}"],
            "stash_diff",
            "Failed to get stash diff",
        )
        return result.stdout
