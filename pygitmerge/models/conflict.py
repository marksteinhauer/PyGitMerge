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
Data models for merge conflicts and resolution.
"""

from datetime import datetime
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field


class ConflictType(Enum):
    """Type of merge conflict."""

    CONTENT = "content"  # File content differs
    RENAME = "rename"  # File renamed in both branches
    DELETE_MODIFY = "delete_modify"  # Deleted in one, modified in other
    MODIFY_DELETE = "modify_delete"  # Modified in one, deleted in other
    MODE = "mode"  # File mode changed
    BOTH_ADDED = "both_added"  # Same file added in both branches


class ResolutionStrategy(Enum):
    """Strategies for conflict resolution."""

    TAKE_OURS = "ours"  # Take our version
    TAKE_THEIRS = "theirs"  # Take their version
    TAKE_BOTH = "both"  # Concatenate both
    MANUAL = "manual"  # User manually resolved
    AUTO = "auto"  # Automatically resolved


class ConflictMarker(BaseModel):
    """A single conflict region within a file."""

    start_line: int
    end_line: int
    base_content: list[str] = Field(default_factory=list)  # Lines between |||||||
    ours_content: list[str] = Field(default_factory=list)  # Lines between <<<<<<< and |||||||
    theirs_content: list[str] = Field(default_factory=list)  # Lines between ||||||| and >>>>>>>
    resolved: bool = False
    resolution: list[str] | None = None  # Resolved content
    strategy: ResolutionStrategy | None = None

    @property
    def line_count(self) -> int:
        """Get total number of lines in conflict."""
        return self.end_line - self.start_line + 1

    @property
    def has_base(self) -> bool:
        """Check if conflict has base (common ancestor) content."""
        return len(self.base_content) > 0

    def is_trivial(self) -> bool:
        """
        Check if conflict is trivially resolvable.

        Trivial if:
        - One side identical to base (take other side)
        - Both sides identical (take either)
        """
        return (
            self.ours_content == self.base_content
            or self.theirs_content == self.base_content
            or self.ours_content == self.theirs_content
        )


class Conflict(BaseModel):
    """A merge conflict in a file."""

    file_path: Path
    conflict_type: ConflictType
    base_content: str | None = None
    our_content: str | None = None
    their_content: str | None = None
    markers: list[ConflictMarker] = Field(default_factory=list)
    resolved: bool = False
    resolution: str | None = None
    resolution_strategy: ResolutionStrategy | None = None

    @property
    def has_markers(self) -> bool:
        """Check if conflict has markers."""
        return len(self.markers) > 0

    @property
    def all_markers_resolved(self) -> bool:
        """Check if all markers are resolved."""
        return all(m.resolved for m in self.markers)

    @property
    def marker_count(self) -> int:
        """Get number of conflict markers."""
        return len(self.markers)

    @property
    def resolved_marker_count(self) -> int:
        """Get number of resolved markers."""
        return sum(1 for m in self.markers if m.resolved)


class MergeStatus(Enum):
    """Status of merge operation."""

    IDLE = "idle"
    MERGING = "merging"
    RESOLVING = "resolving"
    STAGING = "staging"
    COMMITTING = "committing"
    COMPLETED = "completed"
    ABORTED = "aborted"
    FAILED = "failed"


class MergeState(BaseModel):
    """State of an ongoing merge operation."""

    status: MergeStatus = MergeStatus.IDLE
    source_branch: str | None = None
    target_branch: str | None = None
    merge_base_sha: str | None = None
    conflicts: list[Conflict] = Field(default_factory=list)
    merge_commit_sha: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None

    @property
    def total_conflicts(self) -> int:
        """Get total number of conflicts."""
        return len(self.conflicts)

    @property
    def resolved_conflicts(self) -> int:
        """Get number of resolved conflicts."""
        return sum(1 for c in self.conflicts if c.resolved)

    @property
    def remaining_conflicts(self) -> int:
        """Get number of remaining conflicts."""
        return self.total_conflicts - self.resolved_conflicts

    @property
    def all_resolved(self) -> bool:
        """Check if all conflicts are resolved."""
        return self.remaining_conflicts == 0

    @property
    def in_progress(self) -> bool:
        """Check if merge is in progress."""
        return self.status in (MergeStatus.MERGING, MergeStatus.RESOLVING, MergeStatus.STAGING)


class RebaseStatus(Enum):
    """Status of rebase operation."""

    IDLE = "idle"
    REBASING = "rebasing"
    STOPPED = "stopped"  # Stopped for conflict resolution
    COMPLETED = "completed"
    ABORTED = "aborted"


class RebaseState(BaseModel):
    """State of an ongoing rebase operation."""

    status: RebaseStatus = RebaseStatus.IDLE
    onto_branch: str | None = None
    original_head: str | None = None
    current_commit: str | None = None
    remaining_commits: int = 0
    conflicts: list[Conflict] = Field(default_factory=list)
    started_at: datetime | None = None
    completed_at: datetime | None = None

    @property
    def in_progress(self) -> bool:
        """Check if rebase is in progress."""
        return self.status in (RebaseStatus.REBASING, RebaseStatus.STOPPED)

    @property
    def has_conflicts(self) -> bool:
        """Check if rebase has conflicts."""
        return len(self.conflicts) > 0


class MergeResult(BaseModel):
    """Result of a merge operation."""

    success: bool
    is_fast_forward: bool = False
    has_conflicts: bool = False
    conflicts: list[Conflict] = Field(default_factory=list)
    merge_commit_sha: str | None = None
    message: str | None = None


class ConflictContent(BaseModel):
    """Content of a conflicted file showing all three sides."""

    file_path: Path
    conflicted_content: str  # Full file with markers
    base_content: str | None = None  # Base version (merge base)
    ours_content: str | None = None  # Our version
    theirs_content: str | None = None  # Their version
