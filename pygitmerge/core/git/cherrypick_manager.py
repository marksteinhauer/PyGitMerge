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
Git cherry-pick and revert operations manager.

This module handles:
- Cherry-pick operations
- Revert operations
"""

from __future__ import annotations

import logging
import subprocess
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.models.repository import CherryPickResult, RevertResult
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitCherryPickManager:
    """
    Manages Git cherry-pick and revert operations.

    This class handles:
    - Cherry-picking commits onto the current branch
    - Reverting commits by creating inverse commits
    - Managing in-progress cherry-pick/revert state

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the cherry-pick manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    # =========================================================================
    # Cherry-Pick Operations
    # =========================================================================

    def cherry_pick(self, commit_sha: str) -> CherryPickResult:
        """
        Cherry-pick a commit onto the current branch.

        Args:
            commit_sha: SHA of the commit to cherry-pick

        Returns:
            CherryPickResult with success status and any conflicts

        Raises:
            GitOperationError: If cherry-pick fails
        """
        try:
            # Get the commit
            commit = self._repo.get(commit_sha)
            if commit is None:
                raise GitOperationError("cherry_pick", f"Commit '{commit_sha}' not found")

            # Perform cherry-pick
            self._repo.cherrypick(commit.id)

            # Check for conflicts
            if self._repo.index.conflicts:
                conflicted_files = list(self._repo.index.conflicts)
                conflict_paths = []
                for conflict in conflicted_files:
                    # conflict is a tuple of (ancestor, ours, theirs)
                    for entry in conflict:
                        if entry is not None:
                            conflict_paths.append(entry.path)
                            break

                return CherryPickResult(
                    success=False,
                    commit_sha=commit_sha,
                    has_conflicts=True,
                    conflicted_files=list(set(conflict_paths)),
                    message="Cherry-pick has conflicts that need to be resolved",
                )

            # No conflicts - commit the cherry-pick
            self._repo.index.write()
            tree = self._repo.index.write_tree()

            # Get signature
            sig = self._repo.default_signature

            # Create commit with original message
            new_commit_id = self._repo.create_commit(
                "HEAD",
                sig,
                sig,
                commit.message,
                tree,
                [self._repo.head.target],
            )

            # Clean up cherry-pick state
            self._repo.state_cleanup()

            return CherryPickResult(
                success=True,
                commit_sha=commit_sha,
                new_commit_sha=str(new_commit_id),
                message=f"Cherry-picked {commit_sha[:7]}",
            )

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("cherry_pick", str(e))

    def cherry_pick_abort(self) -> None:
        """
        Abort an in-progress cherry-pick operation.

        Raises:
            GitOperationError: If no cherry-pick is in progress
        """
        try:
            if self._repo.state() != pygit2.GIT_REPOSITORY_STATE_CHERRYPICK:
                raise GitOperationError("cherry_pick_abort", "No cherry-pick in progress")

            # Reset index and working directory
            self._repo.reset(self._repo.head.target, pygit2.GIT_RESET_HARD)
            self._repo.state_cleanup()

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("cherry_pick_abort", str(e))

    def cherry_pick_continue(self) -> CherryPickResult:
        """
        Continue a cherry-pick after resolving conflicts.

        Returns:
            CherryPickResult with success status

        Raises:
            GitOperationError: If cherry-pick cannot continue
        """
        try:
            if self._repo.state() != pygit2.GIT_REPOSITORY_STATE_CHERRYPICK:
                raise GitOperationError("cherry_pick_continue", "No cherry-pick in progress")

            # Check if there are still conflicts
            if self._repo.index.conflicts:
                conflicted_files = []
                for conflict in self._repo.index.conflicts:
                    for entry in conflict:
                        if entry is not None:
                            conflicted_files.append(entry.path)
                            break

                raise GitOperationError(
                    "cherry_pick_continue",
                    f"Cannot continue: {len(conflicted_files)} file(s) still have conflicts",
                )

            # Write tree and create commit
            self._repo.index.write()
            tree = self._repo.index.write_tree()

            # Get the cherry-picked commit message from CHERRY_PICK_HEAD
            cherry_pick_head = self._repo.lookup_reference("CHERRY_PICK_HEAD")
            original_commit = self._repo.get(cherry_pick_head.target)

            sig = self._repo.default_signature

            new_commit_id = self._repo.create_commit(
                "HEAD",
                sig,
                sig,
                original_commit.message,
                tree,
                [self._repo.head.target],
            )

            # Clean up
            self._repo.state_cleanup()

            return CherryPickResult(
                success=True,
                commit_sha=str(original_commit.id),
                new_commit_sha=str(new_commit_id),
                message="Cherry-pick completed",
            )

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("cherry_pick_continue", str(e))

    def is_cherry_pick_in_progress(self) -> bool:
        """Check if a cherry-pick is in progress."""
        return self._repo.state() == pygit2.GIT_REPOSITORY_STATE_CHERRYPICK

    # =========================================================================
    # Revert Operations
    # =========================================================================

    def revert_commit(self, commit_sha: str) -> RevertResult:
        """
        Revert a commit by creating a new commit that undoes the changes.

        Args:
            commit_sha: SHA of the commit to revert

        Returns:
            RevertResult with success status and any conflicts

        Raises:
            GitOperationError: If revert fails
        """
        try:
            # Get the commit to revert
            commit = self._repo.get(commit_sha)
            if commit is None:
                raise GitOperationError("revert", f"Commit '{commit_sha}' not found")

            # Get parent of the commit (we revert changes from parent to commit)
            if not commit.parents:
                raise GitOperationError("revert", "Cannot revert initial commit (no parent)")

            # Perform revert
            # For merge commits with CLI backend preference, use git CLI
            # Otherwise use pygit2's revert_commit
            is_merge_commit = len(commit.parents) > 1

            if is_merge_commit and self._wrapper._use_cli_for_status:
                # User prefers CLI backend - use git CLI for merge commit revert
                result = subprocess.run(
                    ["git", "revert", "-m", "1", "--no-commit", commit_sha],
                    cwd=self._wrapper.repo_path,
                    capture_output=True,
                    text=True,
                    **get_subprocess_kwargs(),
                )

                if result.returncode != 0:
                    # Check if it's a conflict or error
                    if "conflict" in result.stderr.lower() or "conflict" in result.stdout.lower():
                        # Reload index to get conflicts
                        self._repo.index.read()
                    else:
                        raise GitOperationError("revert", result.stderr or result.stdout)
                else:
                    # Reload index after git CLI operation
                    self._repo.index.read()
            else:
                # Use pygit2's revert_commit
                # Get the current HEAD commit (our_commit)
                head_commit = self._repo.get(self._repo.head.target)

                # For merge commits, specify mainline=1 (first parent)
                # For regular commits, mainline=0 (default)
                mainline = 1 if is_merge_commit else 0

                # Perform revert and get the resulting index
                revert_index = self._repo.revert_commit(commit, head_commit, mainline)

                # Check for conflicts BEFORE write_tree(): writing a tree from an
                # unmerged index raises, so the shared conflict handling below
                # would never be reached (BUG-C5).
                if revert_index.conflicts is not None:
                    conflict_paths = []
                    for ancestor, ours, theirs in revert_index.conflicts:
                        entry = ours or theirs or ancestor
                        if entry is not None and entry.path not in conflict_paths:
                            conflict_paths.append(entry.path)
                    return RevertResult(
                        success=False,
                        commit_sha=commit_sha,
                        has_conflicts=True,
                        conflicted_files=conflict_paths,
                        message="Revert has conflicts that need to be resolved",
                    )

                # Apply the revert result to the index AND the working tree.
                # revert_commit only produces an in-memory index; without the
                # checkout the working directory kept the un-reverted content,
                # so the revert looked "undone" as soon as the user refreshed
                # (BUG-C5).
                tree_oid = revert_index.write_tree(self._repo)
                revert_tree = self._repo.get(tree_oid)
                self._repo.checkout_tree(revert_tree, strategy=pygit2.GIT_CHECKOUT_SAFE)
                self._repo.index.read_tree(revert_tree)
                self._repo.index.write()

            # Check for conflicts
            if self._repo.index.conflicts:
                conflicted_files = list(self._repo.index.conflicts)
                conflict_paths = []
                for conflict in conflicted_files:
                    for entry in conflict:
                        if entry is not None:
                            conflict_paths.append(entry.path)
                            break

                return RevertResult(
                    success=False,
                    commit_sha=commit_sha,
                    has_conflicts=True,
                    conflicted_files=list(set(conflict_paths)),
                    message="Revert has conflicts that need to be resolved",
                )

            # No conflicts - commit the revert
            self._repo.index.write()
            tree = self._repo.index.write_tree()

            # Get signature
            sig = self._repo.default_signature

            # Create revert commit with standard revert message
            original_msg = commit.message.split("\n")[0]
            if len(commit.parents) > 1:
                # For merge commits, include mainline info in message
                revert_message = (
                    f'Revert "{original_msg}"\n\n'
                    f"This reverts merge commit {commit_sha}, reverting to first parent."
                )
            else:
                revert_message = f'Revert "{original_msg}"\n\nThis reverts commit {commit_sha}.'

            new_commit_id = self._repo.create_commit(
                "HEAD",
                sig,
                sig,
                revert_message,
                tree,
                [self._repo.head.target],
            )

            # Clean up revert state
            self._repo.state_cleanup()

            return RevertResult(
                success=True,
                commit_sha=commit_sha,
                new_commit_sha=str(new_commit_id),
                message=f"Reverted {commit_sha[:7]}",
            )

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("revert", str(e))

    def revert_abort(self) -> None:
        """
        Abort an in-progress revert operation.

        Raises:
            GitOperationError: If no revert is in progress
        """
        try:
            if self._repo.state() != pygit2.GIT_REPOSITORY_STATE_REVERT:
                raise GitOperationError("revert_abort", "No revert in progress")

            # Reset index and working directory
            self._repo.reset(self._repo.head.target, pygit2.GIT_RESET_HARD)
            self._repo.state_cleanup()

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("revert_abort", str(e))

    def is_revert_in_progress(self) -> bool:
        """Check if a revert is in progress."""
        return self._repo.state() == pygit2.GIT_REPOSITORY_STATE_REVERT
