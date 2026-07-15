# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Data models for remote operations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    pass


class FetchResult(BaseModel):
    """Result of a fetch operation."""

    remote: str
    updated_refs: list[str] = Field(default_factory=list)
    new_refs: list[str] = Field(default_factory=list)
    deleted_refs: list[str] = Field(default_factory=list)
    total_objects: int = 0
    received_objects: int = 0
    indexed_objects: int = 0
    # Populated by fetch_all() when a single remote fails, so the caller can
    # report it instead of silently swallowing the error (BUG-F3).
    error: str | None = None

    @property
    def has_updates(self) -> bool:
        """Check if fetch brought any updates."""
        return bool(self.updated_refs or self.new_refs or self.deleted_refs)

    @property
    def failed(self) -> bool:
        """Check if this remote's fetch failed."""
        return self.error is not None

    @property
    def summary(self) -> str:
        """Get human-readable summary."""
        parts = []
        if self.new_refs:
            parts.append(f"{len(self.new_refs)} new")
        if self.updated_refs:
            parts.append(f"{len(self.updated_refs)} updated")
        if self.deleted_refs:
            parts.append(f"{len(self.deleted_refs)} deleted")
        if not parts:
            return "Already up to date"
        return ", ".join(parts)


class PushResult(BaseModel):
    """Result of a push operation."""

    remote: str
    branch: str
    old_sha: str | None = None
    new_sha: str | None = None
    rejected: bool = False
    up_to_date: bool = False
    message: str = ""

    @property
    def success(self) -> bool:
        """Check if push was successful."""
        return not self.rejected

    @property
    def summary(self) -> str:
        """Get human-readable summary."""
        if self.rejected:
            return f"Rejected: {self.message}"
        if self.up_to_date:
            return "Already up to date"
        if self.old_sha and self.new_sha:
            return f"{self.old_sha[:7]}..{self.new_sha[:7]}"
        return self.message or "Pushed successfully"


class PullResult(BaseModel):
    """Result of a pull operation."""

    fetch_result: FetchResult
    fast_forward: bool = False
    merge_commit: str | None = None
    conflicts: list[str] = Field(default_factory=list)
    up_to_date: bool = False

    @property
    def success(self) -> bool:
        """Check if pull was successful (no conflicts)."""
        return len(self.conflicts) == 0

    @property
    def has_conflicts(self) -> bool:
        """Check if pull resulted in merge conflicts."""
        return len(self.conflicts) > 0

    @property
    def summary(self) -> str:
        """Get human-readable summary."""
        if self.up_to_date:
            return "Already up to date"
        if self.has_conflicts:
            return f"Conflicts in {len(self.conflicts)} file(s)"
        if self.fast_forward:
            return "Fast-forward"
        if self.merge_commit:
            return f"Merged ({self.merge_commit[:7]})"
        return "Pulled successfully"


class TransferProgress(BaseModel):
    """Progress information during fetch/push operations."""

    total_objects: int = 0
    received_objects: int = 0
    indexed_objects: int = 0
    total_deltas: int = 0
    indexed_deltas: int = 0
    received_bytes: int = 0

    @property
    def percent_complete(self) -> int:
        """Get completion percentage (0-100)."""
        if self.total_objects == 0:
            return 0
        return int((self.received_objects / self.total_objects) * 100)

    @property
    def received_kb(self) -> float:
        """Get received size in KB."""
        return self.received_bytes / 1024

    @property
    def received_mb(self) -> float:
        """Get received size in MB."""
        return self.received_bytes / (1024 * 1024)


class UpstreamRebaseInfo(BaseModel):
    """
    Information about a detected upstream rebase (force-push).

    This model is returned when PyGitMerge detects that the upstream branch
    was force-pushed, causing the local branch to become "orphaned" from
    the remote history.

    Attributes:
        is_force_push: True if force-push was detected
        reason: Why force-push was detected (for debugging/logging)
        local_branch: Name of the local branch
        remote_branch: Name of the remote tracking branch
        local_commits_ahead: Number of local commits that are orphaned
        remote_commits_ahead: Number of new commits on remote
        orphaned_commits: List of local commits that would be lost
        new_remote_commits: List of new commits on remote
    """

    is_force_push: bool = Field(..., description="True if force-push detected")
    reason: str = Field(
        ...,
        description="Detection reason: no_common_ancestor|orphaned_parent|reflog_forced",
    )

    local_branch: str = Field(..., description="Local branch name")
    remote_branch: str = Field(..., description="Remote tracking branch (e.g., origin/main)")

    # Commit statistics
    local_commits_ahead: int = Field(default=0, description="Number of orphaned local commits")
    remote_commits_ahead: int = Field(default=0, description="Number of new remote commits")

    # Detailed commit lists (populated on demand for display)
    # Using list[dict] to avoid circular import with Commit model
    orphaned_commits: list[dict] = Field(
        default_factory=list,
        description="Local commits that are orphaned (sha, message_short)",
    )
    new_remote_commits: list[dict] = Field(
        default_factory=list,
        description="New commits on remote (sha, message_short)",
    )

    @property
    def has_local_work(self) -> bool:
        """Check if there are local commits that would be lost."""
        return self.local_commits_ahead > 0

    @property
    def severity(self) -> str:
        """
        Get severity level for UI styling.

        Returns:
            'critical' if local work would be lost, 'high' otherwise
        """
        if self.local_commits_ahead > 0:
            return "critical"
        return "high"

    @property
    def summary(self) -> str:
        """Get human-readable summary of the situation."""
        parts = []
        if self.local_commits_ahead > 0:
            parts.append(f"{self.local_commits_ahead} local commit(s) orphaned")
        if self.remote_commits_ahead > 0:
            parts.append(f"{self.remote_commits_ahead} new remote commit(s)")
        return ", ".join(parts) if parts else "Upstream was rebased"
