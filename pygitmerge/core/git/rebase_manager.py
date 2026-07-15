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
Git rebase operations manager.

This module handles:
- Basic rebase operations
- Interactive rebase (prepare, execute)
- Rebase state management (continue, abort, skip)
- Commit message rewording

Note: Interactive rebase execution is handled by GitInteractiveRebaseExecutor.
"""

from __future__ import annotations

import json
import logging
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git.interactive_rebase_executor import GitInteractiveRebaseExecutor
from pygitmerge.models.rebase import (
    RebaseResult,
    RebaseState,
    RebaseTodoItem,
)

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitRebaseManager:
    """
    Manages Git rebase operations.

    This class handles all rebase-related functionality including:
    - Starting and completing rebases
    - Interactive rebase (prepare todo list, execute)
    - Managing rebase state (continue, abort, skip)
    - Rewording commit messages

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods (like cherry_pick for interactive rebase).
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the rebase manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper
        self._executor = GitInteractiveRebaseExecutor(wrapper)

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    @property
    def _repo_path(self) -> Path:
        """Access the repository path."""
        return self._wrapper._repo_path

    # =========================================================================
    # Basic Rebase Operations
    # =========================================================================

    def rebase(self, onto: str) -> RebaseResult:
        """
        Start a rebase onto another branch or commit.

        Args:
            onto: Branch name or commit SHA to rebase onto

        Returns:
            RebaseResult with status

        Raises:
            GitOperationError: If rebase fails
        """
        try:
            # Resolve the onto reference
            onto_commit = self._wrapper._resolve_commit(onto)
            onto_oid = onto_commit.id

            # Get current HEAD
            if self._repo.head_is_detached:
                raise GitOperationError("rebase", "Cannot rebase with detached HEAD")

            head_ref = self._repo.head
            head_commit = head_ref.peel(pygit2.Commit)

            # Check if already up to date
            if onto_oid == head_commit.id:
                return RebaseResult(
                    success=True,
                    completed=True,
                    message="Already up to date",
                )

            # Check merge analysis
            merge_analysis, _ = self._repo.merge_analysis(onto_oid)

            if merge_analysis & pygit2.GIT_MERGE_ANALYSIS_UP_TO_DATE:
                return RebaseResult(
                    success=True,
                    completed=True,
                    message="Already up to date",
                )

            # Run the rebase via the git CLI. pygit2 1.19 has no working
            # rebase_init (BUG-C4), and hand-rolling rebase on top of libgit2
            # primitives silently dropped commits. The CLI is the tool git
            # itself ships and handles all edge cases correctly.
            result = self._run_git_rebase(["rebase", str(onto_oid)])
            return self._interpret_rebase_result(result, "rebase")

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("rebase", str(e))

    def _run_git_rebase(self, args: list[str]) -> subprocess.CompletedProcess:
        """Run a git rebase subcommand non-interactively.

        Editors are stubbed out (``true``) so ``--continue``/interactive steps
        never block on a prompt, terminal prompts are disabled, and the locale
        is pinned to C so output/exit handling is stable across machines.
        """
        import os

        from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

        env = {
            **os.environ,
            "LC_ALL": "C",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_EDITOR": "true",
            "GIT_SEQUENCE_EDITOR": "true",
        }
        return subprocess.run(
            ["git", *args],
            cwd=str(self._repo_path),
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
            **get_subprocess_kwargs(),
        )

    def _interpret_rebase_result(
        self, result: subprocess.CompletedProcess, operation: str
    ) -> RebaseResult:
        """Turn a git-rebase CLI result into a RebaseResult.

        Refreshes the in-memory index first so conflict/state checks see the
        post-command state.
        """
        try:
            self._repo.index.read()
        except Exception:
            pass

        if result.returncode == 0:
            return RebaseResult(
                success=True,
                completed=True,
                message="Rebase completed successfully",
            )

        # Non-zero exit: a conflict leaves the rebase in progress.
        if self.is_rebase_in_progress() or self._repo.index.conflicts:
            conflicted_files = self._get_rebase_conflicts()
            return RebaseResult(
                success=False,
                has_conflicts=True,
                conflicted_files=conflicted_files,
                message="Conflict during rebase — resolve and continue",
            )

        # A genuine failure (bad ref, etc.).
        raise GitOperationError(operation, result.stderr.strip() or result.stdout.strip())

    # =========================================================================
    # Interactive Rebase Operations (delegated to GitInteractiveRebaseExecutor)
    # =========================================================================

    def rebase_interactive(self, onto: str) -> tuple:
        """
        Prepare for interactive rebase by returning the commits to be rebased.

        Delegates to GitInteractiveRebaseExecutor.

        Args:
            onto: Branch name or commit SHA to rebase onto

        Returns:
            Tuple of (RebaseState, List[RebaseTodoItem]) for UI manipulation

        Raises:
            GitOperationError: If preparation fails
        """
        return self._executor.prepare(onto)

    def rebase_execute(self, todo_items: list) -> RebaseResult:
        """
        Execute an interactive rebase with the given todo items.

        Delegates to GitInteractiveRebaseExecutor.

        Args:
            todo_items: List of RebaseTodoItem with operations

        Returns:
            RebaseResult with status

        Raises:
            GitOperationError: If rebase fails
        """
        return self._executor.execute(todo_items)

    # =========================================================================
    # Rebase State Operations
    # =========================================================================

    def is_rebase_in_progress(self) -> bool:
        """
        Check if a rebase is currently in progress.

        Returns:
            True if rebase in progress
        """
        state = self._repo.state()
        if state in (
            pygit2.GIT_REPOSITORY_STATE_REBASE,
            pygit2.GIT_REPOSITORY_STATE_REBASE_INTERACTIVE,
            pygit2.GIT_REPOSITORY_STATE_REBASE_MERGE,
            pygit2.GIT_REPOSITORY_STATE_CHERRYPICK,  # Our rebase uses cherry-pick
        ):
            return True

        # Also check for our manual rebase state file
        return self._executor.has_saved_state()

    def get_rebase_state(self) -> RebaseState:
        """
        Get the current rebase state.

        Returns:
            RebaseState with progress info

        Raises:
            GitOperationError: If no rebase in progress
        """
        if not self.is_rebase_in_progress():
            raise GitOperationError("get_rebase_state", "No rebase in progress")

        try:
            # Try to read our manual state file first (via executor)
            data = self._executor.load_state()
            if data is not None:
                return RebaseState(
                    onto_branch=data.get("onto_branch", ""),
                    onto_sha=data.get("onto_sha", ""),
                    head_name=data.get("head_name", ""),
                    original_head=data.get("original_head", ""),
                    current_step=data.get("current_step", 0),
                    total_steps=data.get("total_steps", 0),
                    has_conflicts=bool(self._repo.index.conflicts),
                    conflicted_files=self._get_rebase_conflicts(),
                )

            # Fall back to reading git's rebase state
            git_dir = Path(self._repo.path)

            # Check for rebase-merge (interactive rebase)
            rebase_merge_dir = git_dir / "rebase-merge"
            if rebase_merge_dir.exists():
                onto_sha = ""
                head_name = ""
                current_step = 0
                total_steps = 0
                original_head = ""

                onto_file = rebase_merge_dir / "onto"
                if onto_file.exists():
                    onto_sha = onto_file.read_text().strip()

                head_name_file = rebase_merge_dir / "head-name"
                if head_name_file.exists():
                    head_name = head_name_file.read_text().strip()

                msgnum_file = rebase_merge_dir / "msgnum"
                if msgnum_file.exists():
                    current_step = int(msgnum_file.read_text().strip())

                end_file = rebase_merge_dir / "end"
                if end_file.exists():
                    total_steps = int(end_file.read_text().strip())

                orig_head_file = rebase_merge_dir / "orig-head"
                if orig_head_file.exists():
                    original_head = orig_head_file.read_text().strip()

                return RebaseState(
                    onto_sha=onto_sha,
                    head_name=head_name,
                    original_head=original_head,
                    current_step=current_step,
                    total_steps=total_steps,
                    has_conflicts=bool(self._repo.index.conflicts),
                    conflicted_files=self._get_rebase_conflicts(),
                )

            # Check for rebase-apply (non-interactive rebase)
            rebase_apply_dir = git_dir / "rebase-apply"
            if rebase_apply_dir.exists():
                onto_sha = ""
                original_head = ""
                current_step = 0
                total_steps = 0

                onto_file = rebase_apply_dir / "onto"
                if onto_file.exists():
                    onto_sha = onto_file.read_text().strip()

                orig_head_file = rebase_apply_dir / "orig-head"
                if orig_head_file.exists():
                    original_head = orig_head_file.read_text().strip()

                next_file = rebase_apply_dir / "next"
                if next_file.exists():
                    current_step = int(next_file.read_text().strip())

                last_file = rebase_apply_dir / "last"
                if last_file.exists():
                    total_steps = int(last_file.read_text().strip())

                return RebaseState(
                    onto_sha=onto_sha,
                    original_head=original_head,
                    current_step=current_step,
                    total_steps=total_steps,
                    has_conflicts=bool(self._repo.index.conflicts),
                    conflicted_files=self._get_rebase_conflicts(),
                )

            # Default empty state
            return RebaseState(
                has_conflicts=bool(self._repo.index.conflicts),
                conflicted_files=self._get_rebase_conflicts(),
            )

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("get_rebase_state", str(e))

    def rebase_continue(self) -> RebaseResult:
        """
        Continue a rebase after resolving conflicts.

        Returns:
            RebaseResult with status

        Raises:
            GitOperationError: If continue fails
        """
        if not self.is_rebase_in_progress():
            raise GitOperationError("rebase_continue", "No rebase in progress")

        try:
            # Re-read the on-disk index so a resolution staged outside this
            # process (git add, another view) is seen instead of a stale cache.
            try:
                self._repo.index.read()
            except Exception:
                pass

            # Check for unresolved conflicts
            if self._repo.index.conflicts:
                conflicted = self._get_rebase_conflicts()
                raise GitOperationError(
                    "rebase_continue",
                    f"Cannot continue: {len(conflicted)} file(s) still have conflicts",
                )

            # Native git rebase in progress -> continue it via the CLI. The old
            # pygit2 path only wrote the index without committing and then
            # cleaned up state, silently discarding the resolution and the
            # remaining steps (BUG-C4).
            git_dir = Path(self._repo.path)
            if (git_dir / "rebase-merge").exists() or (git_dir / "rebase-apply").exists():
                self._repo.index.write()
                result = self._run_git_rebase(["rebase", "--continue"])
                return self._interpret_rebase_result(result, "rebase_continue")

            # Check for our manual rebase state (via executor)
            data = self._executor.load_state()
            if data is not None:
                remaining_items = data.get("remaining_items", [])

                if remaining_items:
                    # Continue with remaining items
                    todo_items = [RebaseTodoItem(**item) for item in remaining_items]
                    return self.rebase_execute(todo_items)

                # All done
                self._executor.clear_state()
                return RebaseResult(
                    success=True,
                    completed=True,
                    message="Rebase completed",
                )

            return RebaseResult(
                success=True,
                completed=True,
                message="Rebase continued",
            )

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("rebase_continue", str(e))

    def rebase_abort(self) -> None:
        """
        Abort an in-progress rebase.

        Raises:
            GitOperationError: If abort fails
        """
        if not self.is_rebase_in_progress():
            raise GitOperationError("rebase_abort", "No rebase in progress")

        try:
            # Try to get original HEAD to reset to
            git_dir = Path(self._repo.path)
            original_head = None

            # Check various locations for original HEAD
            for state_dir in ["rebase-merge", "rebase-apply"]:
                orig_head_file = git_dir / state_dir / "orig-head"
                if orig_head_file.exists():
                    original_head = orig_head_file.read_text().strip()
                    break

            # Check for cherry-pick original head
            cherry_head_file = git_dir / "CHERRY_PICK_HEAD"
            orig_head_file = git_dir / "ORIG_HEAD"
            if orig_head_file.exists() and not original_head:
                original_head = orig_head_file.read_text().strip()

            # Check our manual state (via executor)
            data = self._executor.load_state()
            if data is not None:
                original_head = data.get("original_head", original_head)

            # Reset to original HEAD
            if original_head:
                self._repo.reset(pygit2.Oid(hex=original_head), pygit2.GIT_RESET_HARD)
            else:
                # Fallback: reset to HEAD (hard reset to discard changes)
                self._repo.reset(self._repo.head.target, pygit2.GIT_RESET_HARD)

            # Cleanup state (handles cherry-pick, merge, rebase states)
            self._repo.state_cleanup()
            self._executor.clear_state()

            # Also remove CHERRY_PICK_HEAD if it still exists
            if cherry_head_file.exists():
                cherry_head_file.unlink()

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("rebase_abort", str(e))

    def rebase_skip(self) -> RebaseResult:
        """
        Skip the current commit during a rebase.

        Returns:
            RebaseResult with status

        Raises:
            GitOperationError: If skip fails
        """
        if not self.is_rebase_in_progress():
            raise GitOperationError("rebase_skip", "No rebase in progress")

        try:
            # Native git rebase in progress -> skip the current commit via the
            # CLI. The old pygit2 path did `reset --hard` + `state_cleanup`,
            # which aborted the whole rebase instead of skipping one commit
            # (BUG-C4).
            git_dir = Path(self._repo.path)
            if (git_dir / "rebase-merge").exists() or (git_dir / "rebase-apply").exists():
                result = self._run_git_rebase(["rebase", "--skip"])
                return self._interpret_rebase_result(result, "rebase_skip")

            # Check for our manual rebase state (via executor)
            data = self._executor.load_state()
            if data is not None:
                # Discard the current step's changes before skipping it.
                self._repo.reset(self._repo.head.target, pygit2.GIT_RESET_HARD)

                remaining_items = data.get("remaining_items", [])

                if remaining_items:
                    # Skip first item and continue
                    remaining_items = remaining_items[1:]
                    if remaining_items:
                        # Update state with remaining items
                        data["remaining_items"] = remaining_items
                        data["current_step"] = data.get("current_step", 0) + 1
                        state_file = Path(self._repo.path) / "PYGITMERGE_REBASE"
                        state_file.write_text(json.dumps(data))

                        # Continue with remaining
                        todo_items = [RebaseTodoItem(**item) for item in remaining_items]
                        return self.rebase_execute(todo_items)

                # All done
                self._executor.clear_state()
                return RebaseResult(
                    success=True,
                    completed=True,
                    message="Rebase completed after skip",
                )

            # For git's native rebase, we'd need to handle it differently
            self._repo.state_cleanup()
            return RebaseResult(
                success=True,
                completed=True,
                message="Skipped commit",
            )

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("rebase_skip", str(e))

    def _get_rebase_conflicts(self) -> list:
        """Get list of conflicted files during rebase."""
        conflicts = []
        if self._repo.index.conflicts:
            for conflict in self._repo.index.conflicts:
                ancestor, ours, theirs = conflict
                path = None
                if ours:
                    path = ours.path
                elif theirs:
                    path = theirs.path
                elif ancestor:
                    path = ancestor.path
                if path and path not in conflicts:
                    conflicts.append(path)
        return conflicts

    def _amend_commit_message(self, new_message: str) -> None:
        """Amend the last commit with a new message."""
        try:
            head_commit = self._repo.head.peel(pygit2.Commit)
            tree = head_commit.tree_id

            sig = self._repo.default_signature

            # Get parents
            parents = [p.id for p in head_commit.parents]

            # Create new commit with same content but new message
            self._repo.create_commit(
                "HEAD",
                sig,
                sig,
                new_message,
                tree,
                parents,
            )

        except Exception as e:
            raise GitOperationError("amend_commit_message", str(e))

    def reword_commit_message(self, commit_sha: str, new_message: str) -> None:
        """
        Change the commit message of a commit.

        For the HEAD commit (most recent), this uses git commit --amend.
        For older commits, this would require interactive rebase (not yet implemented).

        Args:
            commit_sha: SHA of the commit to reword
            new_message: New commit message

        Raises:
            GitOperationError: If reword fails
            ValueError: If trying to reword non-HEAD commit (not yet supported)
        """
        try:
            # Get HEAD commit SHA
            head_commit = self._repo.head.peel(pygit2.Commit)
            head_sha = str(head_commit.id)

            # Check if this is the HEAD commit
            if commit_sha == head_sha or commit_sha.startswith(head_sha[:7]):
                # Use git CLI for amending message (more reliable than pygit2 for this)
                from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

                result = subprocess.run(
                    ["git", "commit", "--amend", "--no-edit", "-m", new_message],
                    cwd=self._repo_path,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    **get_subprocess_kwargs(),
                )
                if result.returncode != 0:
                    raise GitOperationError(
                        "reword_commit_message",
                        f"Git amend failed: {result.stderr or result.stdout}",
                    )
                # Reload index to reflect the change
                self._repo.index.read()
            else:
                # For older commits, we would need interactive rebase
                raise ValueError(
                    "Rewording non-HEAD commits requires interactive rebase, "
                    "which is not yet implemented for this operation. "
                    "Use the 'Interactive Rebase' feature from the menu instead."
                )

        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise GitOperationError("reword_commit_message", str(e))

    # =========================================================================
    # Backwards Compatibility (delegate to executor)
    # =========================================================================

    def _clear_rebase_state(self) -> None:
        """Clear saved rebase state. Delegates to executor for backwards compatibility."""
        self._executor.clear_state()

    def _save_rebase_state(
        self, current_step: int, total_steps: int, remaining_items: list
    ) -> None:
        """Save rebase state. Delegates to executor for backwards compatibility."""
        self._executor.save_state(current_step, total_steps, remaining_items)
