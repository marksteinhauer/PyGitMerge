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
Data models for File History Explorer.
"""

from datetime import datetime
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class CommitType(str, Enum):
    """Classification of commit types based on message patterns."""

    FEATURE = "feature"  # feat:, feature:, add, implement
    BUGFIX = "bugfix"  # fix:, bugfix:, bug, fixed
    REFACTOR = "refactor"  # refactor:, refactoring, restructure
    DOCS = "docs"  # docs:, documentation, readme
    STYLE = "style"  # style:, formatting, whitespace
    TEST = "test"  # test:, tests, testing
    CHORE = "chore"  # chore:, build, ci, deps
    MERGE = "merge"  # merge commit (multiple parents)
    REVERT = "revert"  # revert:, reverts
    INITIAL = "initial"  # initial commit, first commit
    OTHER = "other"  # anything else

    @classmethod
    def from_message(cls, message: str, is_merge: bool = False) -> "CommitType":
        """
        Classify commit type from commit message.

        Args:
            message: Commit message (first line sufficient)
            is_merge: True if commit has multiple parents

        Returns:
            CommitType classification
        """
        if is_merge:
            return cls.MERGE

        # Get first line and lowercase for matching
        first_line = message.split("\n")[0].lower()

        # Check for conventional commit prefixes first
        if first_line.startswith(("feat:", "feature:")):
            return cls.FEATURE
        if first_line.startswith(("fix:", "bugfix:", "bug:")):
            return cls.BUGFIX
        if first_line.startswith("refactor:"):
            return cls.REFACTOR
        if first_line.startswith("docs:"):
            return cls.DOCS
        if first_line.startswith("style:"):
            return cls.STYLE
        if first_line.startswith(("test:", "tests:")):
            return cls.TEST
        if first_line.startswith(("chore:", "build:", "ci:")):
            return cls.CHORE
        if first_line.startswith("revert:"):
            return cls.REVERT

        # Check for keywords in message
        if any(
            keyword in first_line for keyword in ["initial commit", "first commit", "initialize"]
        ):
            return cls.INITIAL
        if any(keyword in first_line for keyword in ["add", "implement", "create"]):
            return cls.FEATURE
        if any(keyword in first_line for keyword in ["fix", "bug", "issue", "patch"]):
            return cls.BUGFIX
        if any(keyword in first_line for keyword in ["refactor", "restructure", "reorganize"]):
            return cls.REFACTOR
        if any(keyword in first_line for keyword in ["doc", "readme", "comment"]):
            return cls.DOCS
        if any(keyword in first_line for keyword in ["format", "style", "indent", "whitespace"]):
            return cls.STYLE
        if any(keyword in first_line for keyword in ["test", "testing", "spec"]):
            return cls.TEST
        if any(keyword in first_line for keyword in ["merge", "merging"]):
            return cls.MERGE
        if any(keyword in first_line for keyword in ["revert", "rollback", "undo"]):
            return cls.REVERT

        return cls.OTHER

    @property
    def icon(self) -> str:
        """Get emoji icon for commit type."""
        icons = {
            CommitType.FEATURE: "✨",
            CommitType.BUGFIX: "🐛",
            CommitType.REFACTOR: "♻️",
            CommitType.DOCS: "📝",
            CommitType.STYLE: "💄",
            CommitType.TEST: "✅",
            CommitType.CHORE: "🔧",
            CommitType.MERGE: "🔀",
            CommitType.REVERT: "⏪",
            CommitType.INITIAL: "🎉",
            CommitType.OTHER: "📦",
        }
        return icons.get(self, "📦")

    @property
    def display_name(self) -> str:
        """Get human-readable display name."""
        return self.value.capitalize()


class FileHistoryEntry(BaseModel):
    """Represents a single entry in file history (one commit that modified the file)."""

    model_config = ConfigDict(frozen=True)

    sha: str = Field(..., description="Full commit SHA")
    short_sha: str = Field(..., description="Short SHA (7 chars)")
    message: str = Field(..., description="Full commit message")
    message_short: str = Field(..., description="First line of commit message")
    author: str = Field(..., description="Author name")
    author_email: str = Field(..., description="Author email")
    date: datetime = Field(..., description="Commit timestamp")
    file_path: Path = Field(..., description="Current file path at this commit")
    old_file_path: Path | None = Field(
        None, description="Previous file path if renamed in this commit"
    )
    lines_added: int = Field(0, description="Lines added in this commit", ge=0)
    lines_deleted: int = Field(0, description="Lines deleted in this commit", ge=0)
    commit_type: CommitType = Field(..., description="Classified commit type")
    is_merge: bool = Field(False, description="True if merge commit")
    is_pinned: bool = Field(False, description="User-pinned for quick access")
    branches: list[str] = Field(
        default_factory=list, description="Branch names containing this commit"
    )

    @property
    def was_renamed(self) -> bool:
        """Check if file was renamed in this commit."""
        return self.old_file_path is not None

    @property
    def lines_changed(self) -> int:
        """Total lines changed (added + deleted)."""
        return self.lines_added + self.lines_deleted

    @property
    def date_formatted(self) -> str:
        """Get formatted date string (e.g., '2024-02-05 14:30')."""
        return self.date.strftime("%Y-%m-%d %H:%M")

    @property
    def relative_date(self) -> str:
        """Get relative date string (e.g., '2 hours ago', '3 days ago')."""
        from pygitmerge.utils.date_utils import format_relative_date

        return format_relative_date(self.date)

    @property
    def rename_info(self) -> str:
        """Get rename information string (empty if not renamed)."""
        if not self.was_renamed:
            return ""
        return f"{self.old_file_path} → {self.file_path}"

    @property
    def branches_display(self) -> str:
        """Get formatted branch names for display (empty if no branches)."""
        if not self.branches:
            return ""
        # Limit display to first 3 branches, add "..." if more
        if len(self.branches) <= 3:
            return ", ".join(self.branches)
        else:
            return ", ".join(self.branches[:3]) + f", ... (+{len(self.branches) - 3})"


class FileHistoryFilters(BaseModel):
    """Filter parameters for file history queries."""

    since: datetime | None = Field(None, description="Only commits after this date")
    until: datetime | None = Field(None, description="Only commits before this date")
    author: str | None = Field(
        None, description="Filter by author name (case-insensitive substring)"
    )
    message_filter: str | None = Field(
        None, description="Filter by commit message (case-insensitive substring)"
    )
    commit_types: list[CommitType] | None = Field(
        None, description="Filter by commit types (empty = all)"
    )
    follow_renames: bool = Field(True, description="Track file across renames")
    limit: int = Field(100, description="Maximum number of commits to fetch", gt=0)

    @property
    def is_active(self) -> bool:
        """Check if any filters are active."""
        return (
            self.since is not None
            or self.until is not None
            or self.author is not None
            or self.message_filter is not None
            or (self.commit_types is not None and len(self.commit_types) > 0)
        )

    @property
    def active_filter_count(self) -> int:
        """Count how many filters are currently active."""
        count = 0
        if self.since is not None:
            count += 1
        if self.until is not None:
            count += 1
        if self.author is not None:
            count += 1
        if self.message_filter is not None:
            count += 1
        if self.commit_types is not None and len(self.commit_types) > 0:
            count += 1
        return count

    def clear(self) -> "FileHistoryFilters":
        """Return a new FileHistoryFilters instance with all filters cleared."""
        return FileHistoryFilters(follow_renames=self.follow_renames, limit=self.limit)
