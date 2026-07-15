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
Git interactive rebase execution.

This module handles the preparation and execution of interactive rebase operations,
including processing todo items with various operations (pick, reword,
edit, squash, fixup).
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.models.rebase import (
    RebaseOperation,
    RebaseResult,
    RebaseState,
    RebaseTodoItem,
)

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitInteractiveRebaseExecutor:
    """
    Executes interactive rebase operations.

    This class handles the execution of interactive rebase todo items,
    processing each operation (pick, reword, edit, squash, fixup) and
    managing the rebase state for continue/abort/skip operations.

    The executor receives a reference to the GitWrapper to access the repository
    and helper methods (like cherry_pick for applying commits).
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the interactive rebase executor.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    def prepare(self, onto: str) -> tuple[RebaseState, list[RebaseTodoItem]]:
        """
        Prepare for interactive rebase by returning the commits to be rebased.

        Args:
            onto: Branch name or commit SHA to rebase onto

        Returns:
            Tuple of (RebaseState, List[RebaseTodoItem]) for UI manipulation

        Raises:
            GitOperationError: If preparation fails
        """
        try:
            # Resolve the onto reference
            onto_commit = self._wrapper._resolve_commit(onto)
            onto_oid = onto_commit.id

            # Get current HEAD
            if self._repo.head_is_detached:
                raise GitOperationError("rebase_interactive", "Cannot rebase with detached HEAD")

            head_ref = self._repo.head
            head_commit = head_ref.peel(pygit2.Commit)
            head_name = head_ref.name

            # Find commits to rebase (between onto and HEAD)
            commits_to_rebase = []
            walker = self._repo.walk(
                head_commit.id, pygit2.GIT_SORT_TOPOLOGICAL | pygit2.GIT_SORT_REVERSE
            )

            for commit in walker:
                # Stop when we reach the onto commit or an ancestor
                if self._repo.descendant_of(onto_oid, commit.id) or commit.id == onto_oid:
                    continue
                commits_to_rebase.append(commit)

            # Create todo items
            todo_items = []
            for commit in commits_to_rebase:
                todo_items.append(
                    RebaseTodoItem(
                        operation=RebaseOperation.PICK,
                        commit_sha=str(commit.id),
                        short_sha=str(commit.id)[:7],
                        message=commit.message.split("\n")[0],
                    )
                )

            # Create rebase state
            state = RebaseState(
                onto_branch=onto,
                onto_sha=str(onto_oid),
                head_name=head_name,
                original_head=str(head_commit.id),
                total_steps=len(todo_items),
            )

            return state, todo_items

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("rebase_interactive", str(e))

    # Map our operations to git rebase-todo verbs.
    _OP_VERBS = {
        RebaseOperation.PICK: "pick",
        RebaseOperation.REWORD: "reword",
        RebaseOperation.EDIT: "edit",
        RebaseOperation.SQUASH: "squash",
        RebaseOperation.FIXUP: "fixup",
        RebaseOperation.DROP: "drop",
    }

    def execute(self, todo_items: list[RebaseTodoItem]) -> RebaseResult:
        """
        Execute an interactive rebase with the given todo items.

        This drives ``git rebase -i`` through a scripted GIT_SEQUENCE_EDITOR
        (which injects our todo list) and GIT_EDITOR (which supplies reword
        messages). The previous implementation cherry-picked onto the current
        HEAD without resetting to ``onto`` — duplicating commits — and treated
        squash/fixup as a no-op that silently dropped changes (BUG-C1).

        Args:
            todo_items: List of RebaseTodoItem with operations, in the desired
                order.

        Returns:
            RebaseResult with status

        Raises:
            GitOperationError: If rebase fails
        """
        try:
            if not todo_items:
                return RebaseResult(success=True, completed=True, message="Nothing to rebase")

            if all(item.operation == RebaseOperation.DROP for item in todo_items):
                return RebaseResult(success=True, completed=True, message="All commits were dropped")

            base_sha = self._compute_rebase_base(todo_items)
            return self._run_interactive_rebase(todo_items, base_sha)

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("rebase_execute", str(e))

    def _compute_rebase_base(self, todo_items: list[RebaseTodoItem]) -> str:
        """Return the SHA the rebase should replay onto.

        That is the parent of the oldest commit in the todo set, found
        independently of the (possibly user-reordered) list order.
        """
        todo_shas = {item.commit_sha for item in todo_items}
        for item in todo_items:
            commit = self._repo.get(item.commit_sha)
            if commit is None:
                raise GitOperationError("rebase_execute", f"Commit not found: {item.commit_sha}")
            parent = commit.parents[0] if commit.parents else None
            if parent is None:
                raise GitOperationError(
                    "rebase_execute", "Cannot interactively rebase a root commit"
                )
            if str(parent.id) not in todo_shas:
                return str(parent.id)
        # Should be unreachable for a linear history.
        raise GitOperationError("rebase_execute", "Could not determine rebase base")

    def _run_interactive_rebase(
        self, todo_items: list[RebaseTodoItem], base_sha: str
    ) -> RebaseResult:
        import json
        import os
        import subprocess
        import sys
        import tempfile

        from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

        # Build the todo sheet in the requested order.
        todo_lines = [
            f"{self._OP_VERBS[item.operation]} {item.commit_sha}" for item in todo_items
        ]
        # Reword messages keyed by full SHA (git passes the current message to
        # the editor; we match on the original subject that git seeds it with).
        reword_messages = {
            item.message: item.new_message
            for item in todo_items
            if item.operation == RebaseOperation.REWORD and item.new_message
        }

        work = tempfile.mkdtemp(prefix="pygitmerge-rebase-")
        todo_path = os.path.join(work, "todo.txt")
        msg_path = os.path.join(work, "messages.json")
        seq_editor = os.path.join(work, "seq_editor.py")
        msg_editor = os.path.join(work, "msg_editor.py")

        with open(todo_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(todo_lines) + "\n")
        with open(msg_path, "w", encoding="utf-8") as fh:
            json.dump(reword_messages, fh)

        # Sequence editor: overwrite git's generated todo with ours.
        with open(seq_editor, "w", encoding="utf-8") as fh:
            fh.write(
                "import os, sys, shutil\n"
                "shutil.copyfile(os.environ['PYGITMERGE_TODO'], sys.argv[1])\n"
            )
        # Commit-message editor: replace the message with the mapped reword text
        # when the current first line matches an original subject; otherwise keep
        # git's default (safe: no data loss, message just unchanged).
        with open(msg_editor, "w", encoding="utf-8") as fh:
            fh.write(
                "import os, sys, json\n"
                "path = sys.argv[1]\n"
                "with open(path, encoding='utf-8') as f: cur = f.read()\n"
                "msgs = json.load(open(os.environ['PYGITMERGE_MSGS'], encoding='utf-8'))\n"
                "subject = cur.splitlines()[0] if cur.splitlines() else ''\n"
                "if subject in msgs:\n"
                "    with open(path, 'w', encoding='utf-8') as f: f.write(msgs[subject])\n"
            )

        env = {
            **os.environ,
            "LC_ALL": "C",
            "GIT_TERMINAL_PROMPT": "0",
            "PYGITMERGE_TODO": todo_path,
            "PYGITMERGE_MSGS": msg_path,
            "GIT_SEQUENCE_EDITOR": f'"{sys.executable}" "{seq_editor}"',
            "GIT_EDITOR": f'"{sys.executable}" "{msg_editor}"',
        }

        result = subprocess.run(
            ["git", "rebase", "-i", base_sha],
            cwd=str(self._wrapper._repo_path),
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
            **get_subprocess_kwargs(),
        )

        try:
            self._repo.index.read()
        except Exception:
            pass

        if result.returncode == 0:
            self.clear_state()
            return RebaseResult(
                success=True,
                completed=True,
                total_steps=len(todo_items),
                message="Interactive rebase completed successfully",
            )

        # Conflict (or an `edit` stop) leaves the rebase in progress.
        git_dir = Path(self._repo.path)
        if (git_dir / "rebase-merge").exists() or (git_dir / "rebase-apply").exists():
            conflicted = self._get_conflicts()
            if conflicted:
                return RebaseResult(
                    success=False,
                    has_conflicts=True,
                    conflicted_files=conflicted,
                    message="Conflict during interactive rebase — resolve and continue",
                )
            # Stopped for `edit` with no conflicts.
            return RebaseResult(
                success=True,
                completed=False,
                message="Stopped for editing — continue when ready",
            )

        raise GitOperationError(
            "rebase_execute", result.stderr.strip() or result.stdout.strip()
        )

    def _get_conflicts(self) -> list[str]:
        conflicts: list[str] = []
        if self._repo.index.conflicts:
            for ancestor, ours, theirs in self._repo.index.conflicts:
                entry = ours or theirs or ancestor
                if entry is not None and entry.path not in conflicts:
                    conflicts.append(entry.path)
        return conflicts

    def save_state(
        self, current_step: int, total_steps: int, remaining_items: list[RebaseTodoItem]
    ) -> None:
        """
        Save rebase state for continue/abort.

        Args:
            current_step: Current step number
            total_steps: Total number of steps
            remaining_items: List of remaining todo items
        """
        state_file = Path(self._repo.path) / "PYGITMERGE_REBASE"
        state = {
            "current_step": current_step,
            "total_steps": total_steps,
            "remaining_items": [
                {
                    "operation": item.operation.value,
                    "commit_sha": item.commit_sha,
                    "short_sha": item.short_sha,
                    "message": item.message,
                    "new_message": item.new_message,
                }
                for item in remaining_items[current_step:]
            ],
            "original_head": str(self._repo.head.target),
        }
        state_file.write_text(json.dumps(state))

    def clear_state(self) -> None:
        """Clear saved rebase state."""
        state_file = Path(self._repo.path) / "PYGITMERGE_REBASE"
        if state_file.exists():
            state_file.unlink()

    def has_saved_state(self) -> bool:
        """Check if there is a saved rebase state."""
        state_file = Path(self._repo.path) / "PYGITMERGE_REBASE"
        return state_file.exists()

    def load_state(self) -> dict | None:
        """
        Load saved rebase state.

        Returns:
            State dictionary or None if no state saved
        """
        state_file = Path(self._repo.path) / "PYGITMERGE_REBASE"
        if state_file.exists():
            return json.loads(state_file.read_text())
        return None
