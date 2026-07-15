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
Data models for Git repository structures.
"""

from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class Author(BaseModel):
    """Git author/committer information."""

    model_config = ConfigDict(frozen=True)

    name: str
    email: str
    timestamp: datetime


class Commit(BaseModel):
    """A Git commit."""

    model_config = ConfigDict(frozen=True)

    sha: str = Field(..., min_length=40, max_length=40)
    author: Author
    committer: Author
    message: str
    parents: list[str] = Field(default_factory=list)
    tree_sha: str

    @property
    def short_sha(self) -> str:
        """Get short SHA (7 characters)."""
        return self.sha[:7]

    @property
    def message_short(self) -> str:
        """Get first line of commit message."""
        return self.message.split("\n")[0]

    @property
    def is_merge(self) -> bool:
        """Check if commit is a merge commit."""
        return len(self.parents) > 1


class Branch(BaseModel):
    """A Git branch."""

    name: str
    full_name: str  # refs/heads/main
    is_head: bool = False
    is_remote: bool = False
    remote_name: str | None = None
    upstream: str | None = None
    commit: Commit
    ahead: int = 0  # Commits ahead of upstream
    behind: int = 0  # Commits behind upstream
    remote_exists: bool = False  # True if origin/<branch> exists (for local branches)

    @property
    def has_tracking(self) -> bool:
        """Check if branch has upstream tracking configured."""
        return self.upstream is not None

    @property
    def can_set_upstream(self) -> bool:
        """Check if upstream can be set (remote exists but no tracking)."""
        return not self.is_remote and not self.upstream and self.remote_exists

    @property
    def can_publish(self) -> bool:
        """Check if branch can be published (local only, no remote)."""
        return not self.is_remote and not self.upstream and not self.remote_exists

    @property
    def tracking_status(self) -> str:
        """Get tracking status string (e.g., '↑3 ↓2')."""
        if not self.upstream:
            return ""
        parts = []
        if self.ahead > 0:
            parts.append(f"↑{self.ahead}")
        if self.behind > 0:
            parts.append(f"↓{self.behind}")
        return " ".join(parts)

    @property
    def display_name(self) -> str:
        """Get display name (with remote prefix if remote)."""
        if self.is_remote and self.remote_name:
            return f"{self.remote_name}/{self.name}"
        return self.name


class Remote(BaseModel):
    """A Git remote."""

    name: str
    url: str
    fetch_url: str | None = None
    push_url: str | None = None

    @property
    def effective_fetch_url(self) -> str:
        """Get fetch URL (falls back to url if not specified)."""
        return self.fetch_url or self.url

    @property
    def effective_push_url(self) -> str:
        """Get push URL (falls back to url if not specified)."""
        return self.push_url or self.url

    @property
    def is_github(self) -> bool:
        """Check if remote is GitHub."""
        return "github.com" in self.url

    @property
    def is_gitlab(self) -> bool:
        """Check if remote is GitLab."""
        return "gitlab.com" in self.url


class Tag(BaseModel):
    """A Git tag."""

    name: str
    full_name: str  # refs/tags/v1.0.0
    sha: str  # SHA of the commit this tag points to
    is_annotated: bool = False
    message: str | None = None  # For annotated tags
    tagger: Author | None = None  # For annotated tags
    commit: Commit | None = None  # The commit this tag points to
    is_on_remote: bool = False  # True if tag exists on origin
    is_local: bool = True  # True if tag exists locally

    @property
    def short_sha(self) -> str:
        """Get short SHA (7 characters)."""
        return self.sha[:7]


class Stash(BaseModel):
    """A stash entry."""

    index: int
    message: str
    commit: Commit


class ReflogEntry(BaseModel):
    """A reflog entry."""

    sha: str
    message: str
    timestamp: datetime
    old_sha: str | None = None


class Repository(BaseModel):
    """A Git repository."""

    path: Path
    name: str
    current_branch: Branch | None = None
    branches: list[Branch] = Field(default_factory=list)
    remotes: list[Remote] = Field(default_factory=list)
    is_bare: bool = False
    head_detached: bool = False
    work_dir: Path | None = None

    @property
    def has_remotes(self) -> bool:
        """Check if repository has any remotes."""
        return len(self.remotes) > 0

    @property
    def default_remote(self) -> Remote | None:
        """Get 'origin' or first remote."""
        for remote in self.remotes:
            if remote.name == "origin":
                return remote
        return self.remotes[0] if self.remotes else None

    @property
    def local_branches(self) -> list[Branch]:
        """Get only local branches."""
        return [b for b in self.branches if not b.is_remote]

    @property
    def remote_branches(self) -> list[Branch]:
        """Get only remote branches."""
        return [b for b in self.branches if b.is_remote]


class BranchComparison(BaseModel):
    """Result of comparing two branches."""

    base_branch: str
    compare_branch: str
    ahead: int = 0  # commits in compare not in base
    behind: int = 0  # commits in base not in compare
    commits_ahead: list[Commit] = Field(default_factory=list)
    commits_behind: list[Commit] = Field(default_factory=list)

    @property
    def is_identical(self) -> bool:
        """Check if branches point to same commit."""
        return self.ahead == 0 and self.behind == 0

    @property
    def can_fast_forward(self) -> bool:
        """Check if compare can be fast-forwarded to base."""
        return self.behind > 0 and self.ahead == 0

    @property
    def summary(self) -> str:
        """Get human-readable summary."""
        if self.is_identical:
            return "Branches are identical"
        parts = []
        if self.ahead > 0:
            parts.append(f"{self.ahead} commit(s) ahead")
        if self.behind > 0:
            parts.append(f"{self.behind} commit(s) behind")
        return ", ".join(parts)


class CherryPickResult(BaseModel):
    """Result of a cherry-pick operation."""

    success: bool
    commit_sha: str
    new_commit_sha: str | None = None  # SHA of new commit if successful
    has_conflicts: bool = False
    conflicted_files: list[str] = Field(default_factory=list)
    message: str = ""

    @property
    def summary(self) -> str:
        """Get human-readable summary."""
        if self.success:
            return f"Cherry-picked {self.commit_sha[:7]}"
        if self.has_conflicts:
            return f"Cherry-pick has conflicts in {len(self.conflicted_files)} file(s)"
        return self.message or "Cherry-pick failed"


class RevertResult(BaseModel):
    """Result of a revert operation."""

    success: bool
    commit_sha: str  # Original commit that was reverted
    new_commit_sha: str | None = None  # SHA of the revert commit if successful
    has_conflicts: bool = False
    conflicted_files: list[str] = Field(default_factory=list)
    message: str = ""

    @property
    def summary(self) -> str:
        """Get human-readable summary."""
        if self.success:
            return f"Reverted {self.commit_sha[:7]}"
        if self.has_conflicts:
            return f"Revert has conflicts in {len(self.conflicted_files)} file(s)"
        return self.message or "Revert failed"


class GraphCommit(BaseModel):
    """Commit with graph position info for visualization."""

    sha: str
    short_sha: str
    message_short: str
    author_name: str
    author_email: str
    timestamp: datetime
    parents: list[str] = Field(default_factory=list)
    children: list[str] = Field(default_factory=list)
    branches: list[str] = Field(default_factory=list)  # branch names pointing here
    tags: list[str] = Field(default_factory=list)
    column: int = 0  # x position in graph
    is_merge: bool = False
    is_head: bool = False
