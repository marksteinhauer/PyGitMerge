# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Data models for Git rebase operations."""

from enum import Enum

from pydantic import BaseModel, Field


class RebaseOperation(str, Enum):
    """Operations available during interactive rebase."""

    PICK = "pick"  # Use commit as-is
    REWORD = "reword"  # Use commit but edit message
    EDIT = "edit"  # Use commit but stop for amending
    SQUASH = "squash"  # Meld into previous commit, keep message
    FIXUP = "fixup"  # Meld into previous commit, discard message
    DROP = "drop"  # Remove commit

    @property
    def short_name(self) -> str:
        """Get short name for operation."""
        return {
            RebaseOperation.PICK: "p",
            RebaseOperation.REWORD: "r",
            RebaseOperation.EDIT: "e",
            RebaseOperation.SQUASH: "s",
            RebaseOperation.FIXUP: "f",
            RebaseOperation.DROP: "d",
        }[self]

    @property
    def description(self) -> str:
        """Get description for operation."""
        return {
            RebaseOperation.PICK: "use commit",
            RebaseOperation.REWORD: "use commit, but edit the commit message",
            RebaseOperation.EDIT: "use commit, but stop for amending",
            RebaseOperation.SQUASH: "meld into previous commit",
            RebaseOperation.FIXUP: "like squash, but discard this commit's message",
            RebaseOperation.DROP: "remove commit entirely (changes will be lost!)",
        }[self]


class RebaseTodoItem(BaseModel):
    """An item in the interactive rebase todo list."""

    operation: RebaseOperation = RebaseOperation.PICK
    commit_sha: str
    short_sha: str = ""
    message: str = ""
    new_message: str | None = None  # For reword operation

    def model_post_init(self, __context) -> None:
        """Set short_sha if not provided."""
        if not self.short_sha and self.commit_sha:
            self.short_sha = self.commit_sha[:7]

    @property
    def display_line(self) -> str:
        """Get display line like git rebase -i format."""
        return f"{self.operation.value} {self.short_sha} {self.message}"


class RebaseState(BaseModel):
    """Current state of an in-progress rebase."""

    onto_branch: str = ""  # Branch being rebased onto
    onto_sha: str = ""  # SHA of onto commit
    head_name: str = ""  # Original branch being rebased (refs/heads/...)
    original_head: str = ""  # Original HEAD SHA before rebase
    current_step: int = 0  # Current step (1-indexed)
    total_steps: int = 0  # Total number of steps
    current_commit: str | None = None  # SHA of commit being applied
    has_conflicts: bool = False
    conflicted_files: list[str] = Field(default_factory=list)

    @property
    def branch_name(self) -> str:
        """Get simple branch name from head_name."""
        if self.head_name.startswith("refs/heads/"):
            return self.head_name[11:]
        return self.head_name

    @property
    def progress(self) -> str:
        """Get progress string."""
        if self.total_steps == 0:
            return ""
        return f"{self.current_step}/{self.total_steps}"

    @property
    def is_interactive(self) -> bool:
        """Check if this is an interactive rebase."""
        # Interactive rebases have a todo file
        return self.total_steps > 0


class RebaseResult(BaseModel):
    """Result of a rebase operation."""

    success: bool = False
    completed: bool = False  # True if rebase finished completely
    has_conflicts: bool = False
    conflicted_files: list[str] = Field(default_factory=list)
    current_step: int = 0
    total_steps: int = 0
    message: str = ""

    @property
    def summary(self) -> str:
        """Get human-readable summary."""
        if self.completed:
            return "Rebase completed successfully"
        if self.has_conflicts:
            file_count = len(self.conflicted_files)
            return f"Rebase paused: {file_count} file(s) with conflicts"
        if self.success:
            return f"Rebase in progress: step {self.current_step}/{self.total_steps}"
        return self.message or "Rebase failed"

    @property
    def needs_resolution(self) -> bool:
        """Check if rebase needs conflict resolution."""
        return self.has_conflicts and not self.completed
