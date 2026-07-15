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
Data models for working directory changes.
"""

from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field


class FileStatus(str, Enum):
    """File status in working directory."""

    MODIFIED = "M"
    ADDED = "A"
    DELETED = "D"
    RENAMED = "R"
    COPIED = "C"
    UNTRACKED = "?"
    IGNORED = "!"
    CONFLICTED = "X"  # Conflict marker - displayed with special styling


class FileChange(BaseModel):
    """A file change in the working directory."""

    path: Path
    status: FileStatus
    staged: bool = False
    old_path: Path | None = None  # For renames
    timestamp_only: bool = False  # True if only timestamp changed (content identical to HEAD)
    line_ending_only: bool = False  # True if only line endings changed (CRLF<->LF conversion)

    @property
    def display_name(self) -> str:
        """Get display name with rename info if applicable."""
        if self.status == FileStatus.RENAMED and self.old_path:
            return f"{self.old_path} → {self.path}"
        return str(self.path)

    @property
    def status_icon(self) -> str:
        """Get colored status icon for display."""
        return self.status.value


class WorkingDirectoryStatus(BaseModel):
    """Status of working directory."""

    unstaged_changes: list[FileChange] = Field(default_factory=list)
    staged_changes: list[FileChange] = Field(default_factory=list)
    untracked_files: list[Path] = Field(default_factory=list)
    conflicted_files: list[FileChange] = Field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        """Check if there are any changes."""
        return bool(self.unstaged_changes or self.staged_changes or self.untracked_files)

    @property
    def has_conflicts(self) -> bool:
        """Check if there are any conflicts."""
        return bool(self.conflicted_files)

    @property
    def can_commit(self) -> bool:
        """Check if there are staged changes to commit."""
        return bool(self.staged_changes)

    @property
    def unstaged_count(self) -> int:
        """Get count of unstaged changes."""
        return len(self.unstaged_changes) + len(self.untracked_files)

    @property
    def staged_count(self) -> int:
        """Get count of staged changes."""
        return len(self.staged_changes)

    @property
    def conflict_count(self) -> int:
        """Get count of conflicted files."""
        return len(self.conflicted_files)

    def get_all_changes(self) -> list[FileChange]:
        """Get all changes (staged and unstaged)."""
        return self.staged_changes + self.unstaged_changes
