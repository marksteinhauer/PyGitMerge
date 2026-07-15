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
Git operations wrapper using pygit2.

This module provides the GitWrapper class which acts as a facade for all Git operations.
Most functionality is delegated to specialized manager classes in the pygitmerge.core.git package.
"""

from __future__ import annotations

import logging
import subprocess
from datetime import datetime
from pathlib import Path

import pygit2

from pygitmerge.core.exceptions import (
    GitOperationError,
    InvalidRepositoryError,
    RepositoryNotFoundError,
)
from pygitmerge.core.git.utils import log_git_operation
from pygitmerge.models.conflict import (
    Conflict,
    ConflictContent,
    MergeResult,
    MergeState,
)
from pygitmerge.models.rebase import (
    RebaseResult,
    RebaseState,
)
from pygitmerge.models.remote import UpstreamRebaseInfo
from pygitmerge.models.repository import (
    Author,
    Branch,
    BranchComparison,
    CherryPickResult,
    Commit,
    GraphCommit,
    Remote,
    Repository,
    RevertResult,
    Stash,
    Tag,
)

logger = logging.getLogger(__name__)


# ============================================================================
# Note: Helper functions have been moved to reduce file size:
# - _is_binary_file, _normalize_path_for_git → pygitmerge/core/git/file_manager.py
# - log_git_operation, is_internal_command, generate_pygit2_output → pygitmerge/core/git/utils.py
# ============================================================================


class FileStatus:
    """Git file status flags."""

    UNMODIFIED = 0
    MODIFIED = 1 << 0
    ADDED = 1 << 1
    DELETED = 1 << 2
    RENAMED = 1 << 3
    COPIED = 1 << 4
    UNTRACKED = 1 << 5
    IGNORED = 1 << 6
    CONFLICTED = 1 << 7


class CloneResult:
    """Result of a clone operation."""

    def __init__(self, path: Path, remote_url: str):
        self.path = path
        self.remote_url = remote_url

    @property
    def success(self) -> bool:
        return self.path.exists()


class GitWrapper:
    """
    High-level wrapper around pygit2 for Git operations.

    All methods raise appropriate exceptions on failure.
    """

    @staticmethod
    @log_git_operation("clone")
    def clone(
        url: str,
        target_path: Path,
        bare: bool = False,
        checkout_branch: str | None = None,
        callbacks: pygit2.RemoteCallbacks | None = None,
        ssh_env: dict | None = None,
    ) -> GitWrapper:
        """
        Clone a repository from a URL.

        Args:
            url: Remote repository URL (HTTPS or SSH)
            target_path: Local path to clone into
            bare: Create a bare repository
            checkout_branch: Branch to checkout after clone
            callbacks: Optional callbacks for credentials/progress
            ssh_env: Pre-resolved SSH environment dict (thread-safe).
                     If None, resolved at call time via get_env_with_ssh().

        Returns:
            GitWrapper instance for the cloned repository

        Raises:
            GitOperationError: If clone fails
        """
        from pygitmerge.core.git.clone_utils import clone_repository

        return clone_repository(url, target_path, bare, checkout_branch, callbacks, ssh_env=ssh_env)

    @staticmethod
    def _clone_with_cli(
        url: str, target_path: Path, bare: bool = False, checkout_branch: str | None = None
    ) -> GitWrapper:
        """
        Clone a repository using git CLI as fallback.

        Args:
            url: Remote repository URL
            target_path: Local path to clone into
            bare: Create a bare repository
            checkout_branch: Branch to checkout after clone

        Returns:
            GitWrapper instance for the cloned repository

        Raises:
            GitOperationError: If clone fails
        """
        from pygitmerge.core.git.clone_utils import clone_with_cli

        return clone_with_cli(url, target_path, bare, checkout_branch)

    def __init__(self, repo_path: Path, backend: str | None = None):
        """
        Initialize Git wrapper for a repository.

        Args:
            repo_path: Path to Git repository
            backend: Backend to use: 'auto', 'cli', or 'pygit2'.
                     If None or 'auto', uses platform-specific default.

        Raises:
            RepositoryNotFoundError: If path is not a Git repository
            InvalidRepositoryError: If repository is corrupted
        """
        self._repo_path = Path(repo_path).resolve()

        try:
            self._repo: pygit2.Repository = pygit2.Repository(str(self._repo_path))
        except pygit2.GitError as e:
            if "not found" in str(e).lower():
                raise RepositoryNotFoundError(str(self._repo_path))
            raise InvalidRepositoryError(str(self._repo_path), str(e))

        # Initialize managers (handles specific Git operations)
        from pygitmerge.core.git.branch_manager import GitBranchManager
        from pygitmerge.core.git.cherrypick_manager import GitCherryPickManager
        from pygitmerge.core.git.commit_manager import GitCommitManager
        from pygitmerge.core.git.diff_manager import GitDiffManager
        from pygitmerge.core.git.file_manager import GitFileManager
        from pygitmerge.core.git.merge_manager import GitMergeManager
        from pygitmerge.core.git.rebase_manager import GitRebaseManager
        from pygitmerge.core.git.remote_manager import GitRemoteManager
        from pygitmerge.core.git.stash_manager import GitStashManager
        from pygitmerge.core.git.status_manager import GitStatusManager
        from pygitmerge.core.git.tag_manager import GitTagManager

        self._status_manager = GitStatusManager(self)
        self._branch_manager = GitBranchManager(self)
        self._cherrypick_manager = GitCherryPickManager(self)
        self._commit_manager = GitCommitManager(self)
        self._diff_manager = GitDiffManager(self)
        self._file_manager = GitFileManager(self)
        self._merge_manager = GitMergeManager(self)
        self._rebase_manager = GitRebaseManager(self)
        self._remote_manager = GitRemoteManager(self)
        self._stash_manager = GitStashManager(self)
        self._tag_manager = GitTagManager(self)

        # Track current backend for operation logging
        self._current_backend = "pygit2"  # Default, can be changed by CLI fallback methods
        self._default_backend = "pygit2"  # Store configured backend for reset

        # Initialize CLI backend if requested or on Windows
        self._cli_backend = None
        self._use_cli_for_status = False
        self._init_backend(backend)

    def _init_backend(self, backend: str | None):
        """
        Initialize the backend based on setting and platform.

        Args:
            backend: 'auto', 'cli', 'pygit2', or None (same as 'auto')
        """
        import os

        from pygitmerge.core.git_cli_backend import (
            GitCliBackend,
            get_configured_backend,
            get_default_backend,
            is_git_cli_available,
        )

        # Check environment variable override (for testing)
        env_backend = os.environ.get("GIT_BACKEND")
        if env_backend:
            backend = env_backend

        # If not explicitly specified, check application settings
        if backend is None:
            backend = get_configured_backend()

        # Determine which backend to use
        if backend == "auto":
            backend = get_default_backend()

        if backend == "cli":
            if is_git_cli_available():
                try:
                    self._cli_backend = GitCliBackend(self._repo_path)
                    self._use_cli_for_status = True
                    # Set default backend to CLI for all operations
                    self._current_backend = "cli"
                    self._default_backend = "cli"  # Store as default for decorator reset
                    logger.info(f"Using Git CLI backend (git {self._cli_backend._git_version})")
                except Exception as e:
                    logger.warning(
                        f"Failed to initialize Git CLI backend: {e}, falling back to pygit2"
                    )
                    self._cli_backend = None
                    self._use_cli_for_status = False
            else:
                logger.warning("Git CLI requested but not available, using pygit2")
                self._use_cli_for_status = False
        else:
            # pygit2 backend
            self._use_cli_for_status = False
            logger.debug("Using pygit2 backend")

    def _invalidate_tags_cache(self):
        """Invalidate the tags cache - called after operations that may change tags."""
        self._tags_cache = None
        self._tags_cache_time = 0.0
        self._remote_tags_cache = None
        self._remote_tags_cache_time = 0.0
        logger.debug("Tags cache invalidated")

    def _adjust_cache_ttl_for_repo_size(self, file_count: int):
        """
        Dynamically adjust the cache TTL based on repository size.

        Delegates to StatusManager.

        Args:
            file_count: Number of files in the repository (changed + untracked)
        """
        self._status_manager._adjust_cache_ttl_for_repo_size(file_count)

    # Properties for backward compatibility with status cache
    @property
    def _status_cache(self):
        """Backward compatibility: access status cache from StatusManager."""
        return self._status_manager._status_cache

    @_status_cache.setter
    def _status_cache(self, value):
        """Backward compatibility: set status cache in StatusManager."""
        self._status_manager._status_cache = value

    @property
    def _status_cache_time(self):
        """Backward compatibility: access status cache time from StatusManager."""
        return self._status_manager._status_cache_time

    @_status_cache_time.setter
    def _status_cache_time(self, value):
        """Backward compatibility: set status cache time in StatusManager."""
        self._status_manager._status_cache_time = value

    @property
    def _status_cache_ttl(self):
        """Backward compatibility: access status cache TTL from StatusManager."""
        return self._status_manager._status_cache_ttl

    @_status_cache_ttl.setter
    def _status_cache_ttl(self, value):
        """Backward compatibility: set status cache TTL in StatusManager."""
        self._status_manager._status_cache_ttl = value

    @property
    def backend_name(self) -> str:
        """Get the name of the active backend for status operations."""
        return "cli" if self._use_cli_for_status else "pygit2"

    def invalidate_status_cache(self):
        """Invalidate the status cache. Call after git operations that modify status."""
        self._status_manager.invalidate_cache()

    @property
    def repo_path(self) -> Path:
        """Get repository path."""
        return self._repo_path

    # ============================================================================
    # Repository Info
    # ============================================================================

    @log_git_operation(invalidates_status=False)
    def get_repository_info(self) -> Repository:
        """Get repository metadata and current state."""
        return Repository(
            path=self._repo_path,
            name=self._repo_path.name,
            current_branch=self.get_head(),
            branches=self.list_branches(local=True, remote=False),
            remotes=self.list_remotes(),
            is_bare=self.is_bare(),
            head_detached=self.is_head_detached(),
            work_dir=Path(self._repo.workdir) if self._repo.workdir else None,
        )

    def is_bare(self) -> bool:
        """Check if repository is bare."""
        return self._repo.is_bare

    def is_head_detached(self) -> bool:
        """Check if HEAD is detached."""
        return self._branch_manager.is_head_detached()

    def get_head_sha(self) -> str | None:
        """Get the SHA of HEAD."""
        return self._branch_manager.get_head_sha()

    def is_head_unborn(self) -> bool:
        """Check if HEAD points to an unborn branch (no commits yet)."""
        return self._branch_manager.is_head_unborn()

    def initialize_empty_repository(self, branch_name: str) -> None:
        """
        Set HEAD to point to the desired branch for an empty repository.

        Args:
            branch_name: Name of the default branch (e.g., "main", "master")
        """
        self._branch_manager.initialize_empty_repository(branch_name)

    def get_user_identity(self) -> tuple[str | None, str | None]:
        """
        Get configured git user identity.

        Returns:
            Tuple of (user.name, user.email), either may be None if not configured
        """
        try:
            sig = self._repo.default_signature
            return sig.name, sig.email
        except Exception:
            return None, None

    def set_user_identity(self, name: str, email: str) -> None:
        """
        Set git user identity in local repository config.

        Args:
            name: User name
            email: User email
        """
        config = self._repo.config
        config["user.name"] = name
        config["user.email"] = email

    def get_head(self) -> Branch | None:
        """
        Get current HEAD branch.

        Returns:
            Current branch or None if HEAD is detached or unborn
        """
        return self._branch_manager.get_head()

    def get_current_branch(self) -> str | None:
        """
        Get the name of the current branch.

        Returns:
            Branch name or None if HEAD is detached or unborn
        """
        return self._branch_manager.get_current_branch()

    # ============================================================================
    # Branch Operations
    # ============================================================================

    @log_git_operation(invalidates_status=False)
    def list_branches(self, local: bool = True, remote: bool = False) -> list[Branch]:
        """
        List branches.

        Args:
            local: Include local branches
            remote: Include remote branches (only untracked ones)

        Returns:
            List of branches
        """
        return self._branch_manager.list_branches(local, remote)

    def get_branches_containing_commit(
        self, commit_sha: str, include_remote: bool = False
    ) -> list[str]:
        """
        Get all branches that contain a specific commit.

        Args:
            commit_sha: Full or short commit SHA
            include_remote: If True, include remote branches

        Returns:
            List of branch names containing the commit
        """
        return self._branch_manager.get_branches_containing_commit(commit_sha, include_remote)

    @log_git_operation("branch_create")
    def create_branch(self, name: str, start_point: str = "HEAD") -> Branch:
        """
        Create a new branch.

        Args:
            name: Branch name
            start_point: Commit reference to branch from

        Returns:
            Created branch
        """
        return self._branch_manager.create_branch(name, start_point)

    @log_git_operation("branch_delete")
    def delete_branch(self, name: str, force: bool = False) -> None:
        """
        Delete a branch.

        Args:
            name: Branch name
            force: Force delete even if unmerged
        """
        self._branch_manager.delete_branch(name, force)

    @log_git_operation("checkout")
    def checkout_branch(self, name: str) -> None:
        """
        Switch to a branch.

        Args:
            name: Branch name (local or remote ref like "origin/branch")

        Raises:
            BranchNotFoundError: If branch doesn't exist
            GitOperationError: If checkout fails
        """
        self._branch_manager.checkout_branch(name)

    def _get_checkout_conflicting_files(self, target_branch: str) -> list[str]:
        """Get list of modified files that would conflict with checkout."""
        return self._branch_manager.get_checkout_conflicting_files(target_branch)

    @log_git_operation("reset")
    def reset_to_commit(self, commit_sha: str, mode: str = "mixed") -> None:
        """Reset current branch to a specific commit."""
        self._commit_manager.reset_to_commit(commit_sha, mode)

    @log_git_operation("branch_rename")
    def rename_branch(self, old_name: str, new_name: str) -> None:
        """
        Rename a branch.

        Args:
            old_name: Current branch name
            new_name: New branch name
        """
        self._branch_manager.rename_branch(old_name, new_name)

    @log_git_operation("delete_remote_branch")
    def delete_remote_branch(
        self,
        branch_name: str,
        remote: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """Delete a branch on the remote."""
        self._branch_manager.delete_remote_branch(branch_name, remote, callbacks)

    @log_git_operation("rename_branch_with_remote")
    def rename_branch_with_remote(
        self,
        old_name: str,
        new_name: str,
        remote: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """Rename a branch locally and on the remote."""
        self._branch_manager.rename_branch_with_remote(old_name, new_name, remote, callbacks)

    def has_remote_branch(self, branch_name: str, remote: str = "origin") -> bool:
        """Check if a remote branch exists."""
        return self._branch_manager.has_remote_branch(branch_name, remote)

    def get_branch_tracking_info(self, branch_name: str) -> dict | None:
        """Get detailed tracking information for a branch."""
        return self._branch_manager.get_branch_tracking_info(branch_name)

    @log_git_operation("set_upstream")
    def set_upstream(self, branch_name: str, upstream: str) -> None:
        """Set the upstream tracking branch for a local branch."""
        return self._branch_manager.set_upstream(branch_name, upstream)

    @log_git_operation("unset_upstream")
    def unset_upstream(self, branch_name: str) -> None:
        """Remove the upstream tracking for a local branch."""
        return self._branch_manager.unset_upstream(branch_name)

    @log_git_operation("publish_branch")
    def publish_branch(
        self,
        branch_name: str | None = None,
        remote: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """Publish a local branch to a remote and set up tracking."""
        self._branch_manager.publish_branch(branch_name, remote, callbacks)

    # ============================================================================
    # Tag Operations (delegated to GitTagManager)
    # ============================================================================

    def get_remote_tag_names(self, remote: str = "origin") -> set[str]:
        """Get the set of tag names that exist on the remote."""
        return self._tag_manager.get_remote_tag_names(remote)

    def get_remote_tags(self, remote: str = "origin", use_cache: bool = True) -> dict[str, str]:
        """Get remote tags with their commit SHAs."""
        return self._tag_manager.get_remote_tags(remote, use_cache)

    @log_git_operation(invalidates_status=False)
    def list_tags(
        self,
        sort_by_date: bool = False,
        use_cache: bool = True,
        include_remote: bool = True,
    ) -> list[Tag]:
        """
        List all tags in the repository.

        Args:
            sort_by_date: Sort by commit date (newest first). Default: alphabetical.
            use_cache: Use cached tags if available. Default: True.
            include_remote: Include remote-only tags and check remote status.
                           Set to False for fast startup (avoids network call).
                           Default: True.

        Returns:
            List of Tag objects.
        """
        return self._tag_manager.list_tags(sort_by_date, use_cache, include_remote)

    @log_git_operation("tag_create", invalidates_tags=True)
    def create_tag(
        self, name: str, target: str = "HEAD", message: str | None = None, annotated: bool = True
    ) -> Tag:
        """Create a new tag."""
        return self._tag_manager.create_tag(name, target, message, annotated)

    @log_git_operation("tag_delete", invalidates_tags=True)
    def delete_tag(self, name: str) -> None:
        """Delete a tag."""
        return self._tag_manager.delete_tag(name)

    @log_git_operation("tag_delete_remote", invalidates_status=False, invalidates_tags=True)
    def delete_tag_from_remote(self, name: str, remote: str = "origin") -> None:
        """Delete a tag from the remote repository."""
        return self._tag_manager.delete_tag_from_remote(name, remote)

    @log_git_operation("fetch_tag", invalidates_tags=True)
    def fetch_tag(self, name: str, remote: str = "origin") -> None:
        """Fetch a specific tag from the remote repository."""
        return self._tag_manager.fetch_tag(name, remote)

    @log_git_operation("push_tag", invalidates_tags=True)
    def push_tag(
        self,
        name: str,
        remote_name: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """Push a single tag to a remote."""
        return self._tag_manager.push_tag(name, remote_name, callbacks)

    @log_git_operation("push_all_tags", invalidates_status=False, invalidates_tags=True)
    def push_all_tags(self, remote: str = "origin") -> int:
        """Push all tags to the remote repository."""
        return self._tag_manager.push_all_tags(remote)

    def get_tag(self, name: str) -> Tag | None:
        """Get a tag by name."""
        return self._tag_manager.get_tag(name)

    def checkout_tag(self, name: str) -> None:
        """Checkout a tag (results in detached HEAD)."""
        return self._tag_manager.checkout_tag(name)

    @log_git_operation("checkout_commit")
    def checkout_commit(self, commit_sha: str) -> None:
        """Checkout a specific commit (results in detached HEAD state)."""
        self._branch_manager.checkout_commit(commit_sha)

    @log_git_operation("checkout_file")
    def checkout_file(self, file_path: Path, ref: str = "HEAD") -> None:
        """Restore a file to its state at a specific ref."""
        self._commit_manager.checkout_file(file_path, ref)

    # ============================================================================
    # Commit Operations
    # ============================================================================

    def get_commit(self, sha: str) -> Commit:
        """
        Get commit by SHA.

        Args:
            sha: Commit SHA (full or short)

        Returns:
            Commit object
        """
        return self._commit_manager.get_commit(sha)

    def is_commit_reachable_from_head(self, commit_sha: str) -> bool:
        """
        Check if a commit is reachable from HEAD (i.e., is in current branch's history).

        Args:
            commit_sha: SHA of the commit to check

        Returns:
            True if the commit is an ancestor of HEAD (already in current branch)
        """
        return self._commit_manager.is_commit_reachable_from_head(commit_sha)

    def is_commit_already_applied(self, commit_sha: str, search_limit: int = 100) -> bool:
        """
        Check if a commit's changes have already been applied to HEAD.

        This is useful for cherry-pick detection - after cherry-picking, the original
        commit SHA won't be in the history, but a commit with the same changes will be.

        We check by comparing the commit message (first line) and the diff/patch content.

        Args:
            commit_sha: SHA of the commit to check
            search_limit: How many commits to search back in history

        Returns:
            True if a commit with equivalent changes already exists on HEAD
        """
        return self._commit_manager.is_commit_already_applied(commit_sha, search_limit)

    @log_git_operation(invalidates_status=False)
    def list_commits(
        self,
        branch: str | None = None,
        limit: int = 100,
        skip: int = 0,
        exclusive: bool = False,
    ) -> list[Commit]:
        """
        Get commit history.

        Args:
            branch: Branch name (None = current branch)
            limit: Max commits to return
            skip: Number of commits to skip
            exclusive: If True, only return commits exclusive to this branch
                       (not reachable from any other branch). If no exclusive
                       commits exist, falls back to showing all commits.

        Returns:
            List of commits
        """
        return self._commit_manager.list_commits(branch, limit, skip, exclusive)

    def list_all_commits(self, limit: int = 100) -> list[Commit]:
        """
        Get commit history from all branches.

        Args:
            limit: Max commits to return

        Returns:
            List of commits sorted by time (newest first)
        """
        return self._commit_manager.list_all_commits(limit)

    # ============================================================================
    # Remote Operations
    # ============================================================================

    @log_git_operation(invalidates_status=False)
    def list_remotes(self) -> list[Remote]:
        """List configured remotes."""
        return self._remote_manager.list_remotes()

    def add_remote(self, name: str, url: str) -> Remote:
        """
        Add a new remote.

        Args:
            name: Remote name (e.g., "origin")
            url: Remote URL

        Returns:
            Remote model for the created remote
        """
        return self._remote_manager.add_remote(name, url)

    def remove_remote(self, name: str) -> None:
        """
        Remove a remote.

        Args:
            name: Remote name to remove
        """
        return self._remote_manager.remove_remote(name)

    def rename_remote(self, old_name: str, new_name: str) -> None:
        """
        Rename a remote.

        Args:
            old_name: Current remote name
            new_name: New remote name
        """
        return self._remote_manager.rename_remote(old_name, new_name)

    @log_git_operation("fetch", invalidates_status=False, invalidates_tags=True)
    def fetch(
        self,
        remote_name: str = "origin",
        prune: bool = False,
        callbacks: pygit2.RemoteCallbacks | None = None,
    ):
        """
        Fetch from a remote.

        Args:
            remote_name: Name of remote to fetch from
            prune: Remove local refs that no longer exist on remote
            callbacks: Optional callbacks for credentials/progress

        Returns:
            FetchResult with updated refs information
        """
        return self._remote_manager.fetch(remote_name, prune, callbacks)

    def _fetch_via_cli(self, remote_name: str = "origin", prune: bool = False):
        """Fetch using Git CLI backend as fallback when pygit2 fails."""
        return self._remote_manager._fetch_via_cli(remote_name, prune)

    def _push_via_cli(
        self,
        remote_name: str = "origin",
        branch: str = None,
        force: bool = False,
        set_upstream: bool = False,
    ):
        """Push using Git CLI backend as fallback when pygit2 fails."""
        return self._remote_manager._push_via_cli(remote_name, branch, force, set_upstream)

    @log_git_operation("fetch_all", invalidates_status=False, invalidates_tags=True)
    def fetch_all(self, prune: bool = False, callbacks: pygit2.RemoteCallbacks = None):
        """
        Fetch from all remotes.

        Args:
            prune: Remove local refs that no longer exist on remotes
            callbacks: Optional callbacks for credentials/progress

        Returns:
            List of FetchResult for each remote
        """
        return self._remote_manager.fetch_all(prune, callbacks)

    @log_git_operation("push", invalidates_tags=True)
    def push(
        self,
        remote_name: str = "origin",
        branch: str = None,
        force: bool = False,
        set_upstream: bool = False,
        callbacks: pygit2.RemoteCallbacks | None = None,
        up_to_sha: str = None,
        push_tags: bool = False,
    ):
        """
        Push to a remote.

        Args:
            remote_name: Name of remote to push to
            branch: Branch name (defaults to current branch)
            force: Force push (overwrite remote)
            set_upstream: Set upstream tracking
            callbacks: Optional callbacks for credentials/progress
            up_to_sha: Optional SHA to push up to (for partial push)
            push_tags: Push all tags to the remote

        Returns:
            PushResult with operation status
        """
        return self._remote_manager.push(
            remote_name, branch, force, set_upstream, callbacks, up_to_sha, push_tags
        )

    @log_git_operation("pull", invalidates_tags=True)
    def pull(
        self,
        remote_name: str = "origin",
        branch: str = None,
        callbacks: pygit2.RemoteCallbacks | None = None,
    ):
        """
        Pull from a remote (fetch + merge).

        Args:
            remote_name: Name of remote to pull from
            branch: Remote branch name (defaults to current branch)
            callbacks: Optional callbacks for credentials/progress

        Returns:
            PullResult with operation status
        """
        return self._remote_manager.pull(remote_name, branch, callbacks)

    @log_git_operation(operation_name="ahead_behind", invalidates_status=False)
    def get_ahead_behind(self, branch_name: str = None) -> tuple:
        """
        Get ahead/behind counts for a branch relative to its upstream.

        Args:
            branch_name: Branch name (defaults to current branch)

        Returns:
            Tuple of (ahead, behind) counts
        """
        return self._remote_manager.get_ahead_behind(branch_name)

    def get_unpushed_commits(self, branch_name: str = None) -> list[str]:
        """
        Get list of commit SHAs that haven't been pushed to upstream.

        For branches with upstream tracking, compares against the upstream.
        For branches without upstream, compares against the default remote branch
        (origin/master or origin/main) to show commits not yet in the main branch.

        Args:
            branch_name: Branch name (defaults to current branch)

        Returns:
            List of commit SHA strings that are ahead of upstream/default branch
        """
        return self._remote_manager.get_unpushed_commits(branch_name)

    def detect_upstream_rebase(self, branch_name: str | None = None) -> UpstreamRebaseInfo | None:
        """
        Detect if upstream branch was force-pushed (rebased).

        This detects the situation where a colleague has rebased and force-pushed
        a branch, causing the local branch to become "orphaned" - its base commits
        no longer exist in the remote history.

        Args:
            branch_name: Branch to check (defaults to current branch)

        Returns:
            UpstreamRebaseInfo if force-push detected, None otherwise
        """
        return self._remote_manager.detect_upstream_rebase(branch_name)

    # ============================================================================
    # Branch Comparison & Cherry-pick
    # ============================================================================

    def compare_branches(self, base_branch: str, compare_branch: str) -> BranchComparison:
        """Compare two branches and return their relationship."""
        return self._branch_manager.compare_branches(base_branch, compare_branch)

    @log_git_operation("cherry_pick")
    def cherry_pick(self, commit_sha: str) -> CherryPickResult:
        """Cherry-pick a commit onto the current branch."""
        return self._cherrypick_manager.cherry_pick(commit_sha)

    @log_git_operation("cherry_pick_abort")
    def cherry_pick_abort(self) -> None:
        """Abort an in-progress cherry-pick operation."""
        self._cherrypick_manager.cherry_pick_abort()

    @log_git_operation("cherry_pick_continue")
    def cherry_pick_continue(self) -> CherryPickResult:
        """Continue a cherry-pick after resolving conflicts."""
        return self._cherrypick_manager.cherry_pick_continue()

    def is_cherry_pick_in_progress(self) -> bool:
        """Check if a cherry-pick is in progress."""
        return self._cherrypick_manager.is_cherry_pick_in_progress()

    # =========================================================================
    # Revert Operations
    # =========================================================================

    @log_git_operation("revert")
    def revert_commit(self, commit_sha: str) -> RevertResult:
        """Revert a commit by creating a new commit that undoes the changes."""
        return self._cherrypick_manager.revert_commit(commit_sha)

    @log_git_operation("revert_abort")
    def revert_abort(self) -> None:
        """Abort an in-progress revert operation."""
        self._cherrypick_manager.revert_abort()

    def is_revert_in_progress(self) -> bool:
        """Check if a revert is in progress."""
        return self._cherrypick_manager.is_revert_in_progress()

    def get_branch_graph(self, max_commits: int = 100) -> list[GraphCommit]:
        """
        Get commit graph data for visualization.

        Args:
            max_commits: Maximum number of commits to include

        Returns:
            List of GraphCommit objects with position info
        """
        return self._commit_manager.get_branch_graph(max_commits)

    # ============================================================================
    # Working Directory & Staging
    # ============================================================================

    def _add_merge_staged_files(self, staged: list) -> list:
        """
        Add files that are staged for a merge commit but don't appear in normal status.

        Delegates to StatusManager.

        Args:
            staged: Current list of staged FileChange objects

        Returns:
            Updated list with merge-related staged files added
        """
        return self._status_manager._add_merge_staged_files(staged)

    def _add_files_with_conflict_markers(
        self,
        conflicted: list,
        unstaged: list,
        staged: list,
        untracked: list[Path],
    ) -> list:
        """
        Check for files with conflict markers that Git doesn't report as CONFLICTED.

        Delegates to StatusManager.

        Args:
            conflicted: Current list of conflicted FileChange objects
            unstaged: List of unstaged FileChange objects
            staged: List of staged FileChange objects
            untracked: List of untracked file paths

        Returns:
            Updated list of conflicted files
        """
        return self._status_manager._add_files_with_conflict_markers(
            conflicted, unstaged, staged, untracked
        )

    @log_git_operation(operation_name="status", invalidates_status=False)
    def get_working_directory_status(self, use_cache: bool = True):
        """
        Get status of all files in working directory.

        Args:
            use_cache: Whether to use cached status if available (default: True)

        Returns:
            WorkingDirectoryStatus with unstaged and staged files
        """
        return self._status_manager.get_working_directory_status(use_cache)

    def analyze_timestamp_changes_async(
        self,
        modified_files: list,
        callback=None,
    ):
        """
        Analyze modified files for timestamp-only changes asynchronously.

        Args:
            modified_files: List of FileChange objects with status MODIFIED
            callback: Optional callback(file_path, is_timestamp_only) called for each file

        Returns:
            TimestampAnalysisWorker thread (start it manually if needed)
        """
        return self._status_manager.analyze_timestamp_changes_async(modified_files, callback)

    def get_head_commit_sha(self) -> str:
        """
        Get SHA of HEAD commit.

        Returns:
            SHA string of HEAD commit

        Raises:
            GitOperationError: If HEAD does not exist
        """
        head_sha = self.get_head_sha()
        if head_sha is None:
            raise GitOperationError("get_head_commit_sha", "No HEAD commit (empty repository?)")
        return head_sha

    def has_head(self) -> bool:
        """
        Check if repository has HEAD (not an empty repository).

        Returns:
            True if HEAD exists
        """
        return self.get_head_sha() is not None

    def get_file_diff(self, file_path: Path, staged: bool = False) -> str:
        """
        Get diff for a specific file.

        Args:
            file_path: Path to file
            staged: If True, show staged diff; if False, show unstaged diff

        Returns:
            Diff text in unified format
        """
        return self._diff_manager.get_file_diff(file_path, staged)

    @log_git_operation("stage")
    def stage_file(self, file_path: Path) -> None:
        """
        Stage a file for commit.

        Args:
            file_path: Path to file to stage
        """
        self._status_manager.stage_file(file_path)

    @log_git_operation("unstage")
    def unstage_file(self, file_path: Path) -> None:
        """
        Unstage a file.

        Args:
            file_path: Path to file to unstage
        """
        self._status_manager.unstage_file(file_path)

    @log_git_operation("stage_all")
    def stage_all(self) -> None:
        """Stage all changed files."""
        self._status_manager.stage_all()

    @log_git_operation("unstage_all")
    def unstage_all(self) -> None:
        """Unstage all files."""
        self._status_manager.unstage_all()

    @log_git_operation("discard", invalidates_status=True)
    def discard_changes(self, file_path: Path) -> None:
        """
        Discard changes to a file (restore to HEAD).

        Args:
            file_path: Path to file (absolute or relative to repo)
        """
        self._status_manager.discard_changes(file_path)

    @log_git_operation("delete_untracked", invalidates_status=True)
    def delete_untracked_file(self, file_path: Path) -> None:
        """
        Delete an untracked file from the working directory.

        Args:
            file_path: Path to file (absolute or relative to repo)
        """
        self._status_manager.delete_untracked_file(file_path)

    @log_git_operation("commit", invalidates_status=True)
    def create_commit(self, message: str, amend: bool = False, allow_empty: bool = False) -> str:
        """
        Create a commit with staged changes.

        Args:
            message: Commit message
            amend: If True, amend last commit
            allow_empty: If True, allow commit with no staged changes

        Returns:
            SHA of created commit

        Raises:
            NothingToCommitError: If no staged changes (and allow_empty is False)
            GitOperationError: If commit fails
        """
        return self._commit_manager.create_commit(message, amend, allow_empty=allow_empty)

    # ============================================================================
    # File Operations
    # ============================================================================

    def get_repository_files(self, include_ignored: bool = False) -> list[Path]:
        """Get all files in repository working directory."""
        return self._file_manager.get_repository_files(include_ignored)

    def is_file_ignored(self, file_path: Path) -> bool:
        """Check if file is ignored by .gitignore."""
        return self._file_manager.is_file_ignored(file_path)

    def get_file_content(self, file_path: Path, ref: str = "HEAD") -> str:
        """Get file content from a specific commit/ref."""
        return self._file_manager.get_file_content(file_path, ref)

    # ============================================================================
    # Conflict Handling
    # ============================================================================

    def get_conflicted_files(self) -> list[Path]:
        """Get list of files with merge conflicts."""
        return self._merge_manager.get_conflicted_files()

    # ============================================================================
    # Merge Operations
    # ============================================================================

    @log_git_operation("merge")
    def merge(self, branch: str, strategy: str = "recursive") -> MergeResult:
        """
        Merge a branch into the current branch.

        Args:
            branch: Branch name to merge (local or remote ref like "origin/branch")
            strategy: Merge strategy (recursive, ours, theirs)

        Returns:
            MergeResult with status and conflicts if any

        Raises:
            BranchNotFoundError: If branch doesn't exist
            GitOperationError: On merge failure
        """
        return self._merge_manager.merge(branch, strategy)

    def is_merge_in_progress(self) -> bool:
        """
        Check if a merge is currently in progress.

        Returns:
            True if merge in progress
        """
        return self._merge_manager.is_merge_in_progress()

    def get_merge_state(self) -> MergeState:
        """
        Get current merge state.

        Returns:
            MergeState with current status and conflicts
        """
        return self._merge_manager.get_merge_state()

    @log_git_operation("merge_abort")
    def abort_merge(self) -> None:
        """
        Abort an in-progress merge.

        Raises:
            GitOperationError: If no merge in progress or abort fails
        """
        self._merge_manager.abort_merge()

    def _get_stage_content(self, file_path: Path, stage: int) -> str | None:
        """
        Get content from a specific index stage using git show.

        Args:
            file_path: Path to the file
            stage: Index stage (1=base/ancestor, 2=ours, 3=theirs)

        Returns:
            File content as string, or None if stage doesn't exist
        """
        return self._merge_manager._get_stage_content(file_path, stage)

    def get_conflict_content(self, file_path: Path) -> ConflictContent:
        """
        Get conflict content for a file showing all three sides.

        Args:
            file_path: Path to conflicted file

        Returns:
            ConflictContent with base, ours, theirs versions

        Raises:
            GitOperationError: If file not in conflict
        """
        return self._merge_manager.get_conflict_content(file_path)

    def resolve_conflict(self, file_path: Path, content: str) -> None:
        """
        Resolve a conflict by writing resolved content and staging the file.

        Args:
            file_path: Path to conflicted file
            content: Resolved content

        Raises:
            GitOperationError: On resolution failure
        """
        self._merge_manager.resolve_conflict(file_path, content)

    @log_git_operation("stage_resolved")
    def stage_resolved_file(self, file_path: Path) -> None:
        """
        Stage a resolved file.

        Args:
            file_path: Path to file to stage

        Raises:
            GitOperationError: On staging failure
        """
        self._merge_manager.stage_resolved_file(file_path)

    @log_git_operation("restore_conflict", invalidates_status=True)
    def restore_conflict(self, file_path: Path) -> None:
        """
        Restore a file to its conflicted state.

        This is useful when a file with conflict markers was accidentally
        staged (marking the conflict as "resolved") but the conflict
        markers are still in the file.

        Uses: git checkout --conflict=merge -- <file>

        Args:
            file_path: Path to file to restore to conflict state

        Raises:
            GitOperationError: If not in a merge or restore fails
        """
        self._merge_manager.restore_conflict(file_path)

    def file_has_conflict_markers(self, file_path: Path) -> bool:
        """
        Check if a file contains Git conflict markers.

        Args:
            file_path: Path to file to check

        Returns:
            True if file contains conflict markers
        """
        return self._merge_manager.file_has_conflict_markers(file_path)

    def complete_merge(self, message: str) -> str:
        """
        Complete a merge after resolving all conflicts.

        Args:
            message: Commit message

        Returns:
            Commit SHA

        Raises:
            GitOperationError: If merge cannot be completed
        """
        return self._merge_manager.complete_merge(message)

    def _parse_merge_conflicts(self) -> list[Conflict]:
        """
        Parse merge conflicts from index.

        Returns:
            List of Conflict objects
        """
        return self._merge_manager._parse_merge_conflicts()

    # ============================================================================
    # Helper Methods
    # ============================================================================

    def _commit_to_model(self, commit: pygit2.Commit) -> Commit:
        """Convert pygit2 Commit to our Commit model."""
        return Commit(
            sha=str(commit.id),
            author=Author(
                name=commit.author.name,
                email=commit.author.email,
                timestamp=commit.author.time,
            ),
            committer=Author(
                name=commit.committer.name,
                email=commit.committer.email,
                timestamp=commit.committer.time,
            ),
            message=commit.message,
            parents=[str(p.id) for p in commit.parents],
            tree_sha=str(commit.tree_id),
        )

    def _branch_to_model(
        self, branch: pygit2.Branch, is_current: bool = False, is_remote: bool = False
    ) -> Branch:
        """Convert pygit2 Branch to our Branch model."""
        commit = self._commit_to_model(branch.peel(pygit2.Commit))

        upstream = None
        ahead = 0
        behind = 0
        remote_exists = False

        if not is_remote:
            try:
                if branch.upstream:
                    upstream = branch.upstream.shorthand
                    ahead, behind = self._repo.ahead_behind(branch.target, branch.upstream.target)
            except (AttributeError, KeyError):
                pass

            # Check if remote branch exists (origin/<branch-name>)
            if not upstream:
                remote_branch_name = f"origin/{branch.shorthand}"
                remote_exists = remote_branch_name in self._repo.branches.remote

        remote_name = None
        if is_remote:
            parts = branch.shorthand.split("/", 1)
            if len(parts) == 2:
                remote_name = parts[0]

        return Branch(
            name=branch.shorthand if not is_remote else branch.shorthand.split("/", 1)[1],
            full_name=branch.name,
            is_head=is_current,
            is_remote=is_remote,
            remote_name=remote_name,
            upstream=upstream,
            commit=commit,
            ahead=ahead,
            behind=behind,
            remote_exists=remote_exists,
        )

    def _resolve_commit(self, ref: str) -> pygit2.Commit:
        """Resolve a reference to a commit."""
        try:
            obj = self._repo.revparse_single(ref)
            if isinstance(obj, pygit2.Tag):
                obj = obj.peel(pygit2.Commit)
            return obj
        except Exception as e:
            raise GitOperationError("resolve_commit", f"Cannot resolve '{ref}': {e}")

    # ============================================================================
    # Rebase Operations (delegated to GitRebaseManager)
    # ============================================================================

    @log_git_operation("rebase")
    def rebase(self, onto: str) -> RebaseResult:
        """Start a rebase onto another branch or commit."""
        return self._rebase_manager.rebase(onto)

    @log_git_operation("rebase_interactive")
    def rebase_interactive(self, onto: str) -> tuple:
        """Prepare for interactive rebase by returning the commits to be rebased."""
        return self._rebase_manager.rebase_interactive(onto)

    @log_git_operation("rebase_execute")
    def rebase_execute(self, todo_items: list) -> RebaseResult:
        """Execute an interactive rebase with the given todo items."""
        return self._rebase_manager.rebase_execute(todo_items)

    def is_rebase_in_progress(self) -> bool:
        """Check if a rebase is currently in progress."""
        return self._rebase_manager.is_rebase_in_progress()

    def get_rebase_state(self) -> RebaseState:
        """Get the current rebase state."""
        return self._rebase_manager.get_rebase_state()

    @log_git_operation("rebase_continue")
    def rebase_continue(self) -> RebaseResult:
        """Continue a rebase after resolving conflicts."""
        return self._rebase_manager.rebase_continue()

    @log_git_operation("rebase_abort")
    def rebase_abort(self) -> None:
        """Abort an in-progress rebase."""
        return self._rebase_manager.rebase_abort()

    @log_git_operation("rebase_skip")
    def rebase_skip(self) -> RebaseResult:
        """Skip the current commit during a rebase."""
        return self._rebase_manager.rebase_skip()

    @log_git_operation("reword_commit_message")
    def reword_commit_message(self, commit_sha: str, new_message: str) -> None:
        """Change the commit message of a commit."""
        return self._rebase_manager.reword_commit_message(commit_sha, new_message)

    # ============================================================================
    # File Comparison Operations
    # ============================================================================

    def get_file_content_at_head(self, file_path: Path) -> str:
        """Get file content from HEAD commit."""
        return self._file_manager.get_file_content_at_head(file_path)

    def get_file_content_staged(self, file_path: Path) -> str:
        """Get file content from staging area (index)."""
        return self._file_manager.get_file_content_staged(file_path)

    def get_file_content_at_branch(self, file_path: Path, branch_name: str) -> str:
        """Get file content from tip of a branch."""
        return self._file_manager.get_file_content_at_branch(file_path, branch_name)

    def get_file_content_at_commit(self, file_path: Path, commit_sha: str) -> str:
        """Get file content from a specific commit."""
        return self._file_manager.get_file_content_at_commit(file_path, commit_sha)

    def get_file_content_working(self, file_path: Path) -> str:
        """Get file content from working directory."""
        return self._file_manager.get_file_content_working(file_path)

    def get_file_history(
        self,
        file_path: Path,
        limit: int = 20,
        follow_renames: bool = True,
        since: datetime | None = None,
        until: datetime | None = None,
        author: str | None = None,
        message_filter: str | None = None,
    ) -> list[Commit]:
        """Get commits that modified a specific file."""
        return self._file_manager.get_file_history(
            file_path, limit, follow_renames, since, until, author, message_filter
        )

    def _commit_touches_file(
        self, commit: pygit2.Commit, file_path: Path, follow_renames: bool = False
    ) -> bool | str:
        """Check if a commit modified a specific file."""
        return self._file_manager._commit_touches_file(commit, file_path, follow_renames)

    def get_commit_files(self, commit_sha: str) -> list[dict[str, str]]:
        """
        Get list of files changed in a specific commit.

        Args:
            commit_sha: Full or short commit SHA

        Returns:
            List of dicts with 'path', 'status', and optionally 'old_path' for renames

        Raises:
            GitOperationError: If commit not found or operation fails
        """
        return self._diff_manager.get_commit_files(commit_sha)

    def compare_commits(self, commit_sha1: str, commit_sha2: str) -> dict[str, any]:
        """
        Compare two commits and return the differences.

        Args:
            commit_sha1: First commit SHA (older/base)
            commit_sha2: Second commit SHA (newer/compare)

        Returns:
            Dict with:
                - 'files': List of changed files with path, status, old_path
                - 'commit1': Commit model for first commit
                - 'commit2': Commit model for second commit
                - 'stats': Dict with insertions, deletions, files_changed counts

        Raises:
            GitOperationError: If commits not found or operation fails
        """
        return self._diff_manager.compare_commits(commit_sha1, commit_sha2)

    def _delta_status_to_char(self, status: int) -> str:
        """Convert pygit2 delta status to single character."""
        return self._diff_manager._delta_status_to_char(status)

    def is_file_staged(self, file_path: Path) -> bool:
        """Check if a file is staged (in the index with changes)."""
        return self._file_manager.is_file_staged(file_path)

    def get_file_diff_at_commit(self, file_path: Path, commit_sha: str) -> str:
        """
        Get diff for a specific file at a commit (compared to its parent).

        Args:
            file_path: Path to file (relative to repository root)
            commit_sha: Full or short commit SHA

        Returns:
            Diff text in unified format

        Raises:
            GitOperationError: If operation fails or commit not found
        """
        return self._diff_manager.get_file_diff_at_commit(file_path, commit_sha)

    def get_commit_parent_sha(self, commit_sha: str) -> str | None:
        """
        Get the first parent SHA of a commit.

        Args:
            commit_sha: Full or short commit SHA

        Returns:
            Parent commit SHA or None if no parent (root commit)

        Raises:
            GitOperationError: If commit not found
        """
        return self._diff_manager.get_commit_parent_sha(commit_sha)

    def diff_file_between_commits(
        self, commit_sha_a: str, commit_sha_b: str, file_path: Path
    ) -> str:
        """
        Get diff for a specific file between two arbitrary commits.

        Args:
            commit_sha_a: First commit SHA (older commit)
            commit_sha_b: Second commit SHA (newer commit)
            file_path: Path to file (relative to repository root)

        Returns:
            Diff text in unified format showing changes from commit_a to commit_b

        Raises:
            GitOperationError: If operation fails or commits not found
        """
        return self._diff_manager.diff_file_between_commits(commit_sha_a, commit_sha_b, file_path)

    @log_git_operation("restore", invalidates_status=True)
    def restore_file_to_commit(self, commit_sha: str, file_path: Path, stage: bool = True) -> None:
        """Restore a file to its state at a specific commit."""
        return self._file_manager.restore_file_to_commit(commit_sha, file_path, stage)

    # =========================================================================
    # Stash Operations
    # =========================================================================

    @log_git_operation("stash_list", invalidates_status=False)
    def stash_list(self) -> list[Stash]:
        """
        List all stashes in the repository.

        Returns:
            List of Stash objects, newest first (index 0 is most recent)
        """
        return self._stash_manager.stash_list()

    def _run_stash_command(
        self, args: list[str], operation: str, error_prefix: str
    ) -> subprocess.CompletedProcess:
        """Run a git stash command with consistent error handling."""
        return self._stash_manager._run_stash_command(args, operation, error_prefix)

    @log_git_operation("stash_save")
    def stash_save(self, message: str = "", include_untracked: bool = False) -> bool:
        """
        Create a new stash with the current changes.

        Args:
            message: Optional stash message
            include_untracked: Whether to include untracked files

        Returns:
            True if stash was created, False if there was nothing to stash
        """
        return self._stash_manager.stash_save(message, include_untracked)

    @log_git_operation("stash_apply")
    def stash_apply(self, index: int = 0, drop: bool = False) -> None:
        """
        Apply a stash to the working directory.

        Args:
            index: Stash index (0 = most recent)
            drop: If True, drop the stash after applying (stash pop behavior)
        """
        return self._stash_manager.stash_apply(index, drop)

    @log_git_operation("stash_drop")
    def stash_drop(self, index: int = 0) -> None:
        """
        Drop (delete) a stash.

        Args:
            index: Stash index to drop (0 = most recent)
        """
        return self._stash_manager.stash_drop(index)

    @log_git_operation("stash_clear")
    def stash_clear(self) -> None:
        """Clear all stashes."""
        return self._stash_manager.stash_clear()

    def stash_show(self, index: int = 0) -> list[str]:
        """
        Show the files changed in a stash.

        Args:
            index: Stash index (0 = most recent)

        Returns:
            List of file paths changed in the stash
        """
        return self._stash_manager.stash_show(index)

    def stash_diff(self, index: int = 0) -> str:
        """
        Get the diff of a stash.

        Args:
            index: Stash index (0 = most recent)

        Returns:
            Diff string
        """
        return self._stash_manager.stash_diff(index)
