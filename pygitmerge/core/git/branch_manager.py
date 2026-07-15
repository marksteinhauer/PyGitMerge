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
Git branch operations manager.

This module handles:
- Branch listing and information
- Branch creation, deletion, checkout
- Branch renaming
- HEAD state queries
- Remote branch operations (publish, delete, rename)
"""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import (
    BranchAlreadyExistsError,
    BranchNotFoundError,
    GitOperationError,
)
from pygitmerge.models.repository import Branch, BranchComparison
from pygitmerge.utils.ssh_config import get_env_with_ssh
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitBranchManager:
    """
    Manages Git branch operations.

    This class handles all branch-related functionality including:
    - Listing local and remote branches
    - Creating, deleting, and renaming branches
    - Checking out branches
    - Querying HEAD state

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the branch manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    @property
    def _repo_path(self) -> Path:
        """Access the repository path."""
        return self._wrapper._repo_path

    def is_head_detached(self) -> bool:
        """Check if HEAD is detached."""
        try:
            return self._repo.head_is_detached
        except Exception:
            return False

    def is_head_unborn(self) -> bool:
        """Check if HEAD points to an unborn branch (no commits yet)."""
        try:
            return self._repo.head_is_unborn
        except Exception:
            return True

    def initialize_empty_repository(self, branch_name: str) -> None:
        """
        Set HEAD to point to the desired branch for an empty repository.

        This sets the symbolic reference of HEAD to refs/heads/<branch_name>,
        so the first commit will create that branch.

        Args:
            branch_name: Name of the default branch (e.g., "main", "master")
        """
        if not self.is_head_unborn():
            return
        try:
            self._repo.references.create("HEAD", f"refs/heads/{branch_name}", force=True)
            logger.info(f"Set HEAD to refs/heads/{branch_name} for empty repository")
        except Exception as e:
            raise GitOperationError("initialize_empty_repository", str(e))

    def get_head_sha(self) -> str | None:
        """Get the SHA of HEAD."""
        try:
            return str(self._repo.head.target)
        except Exception:
            return None

    def get_current_branch(self) -> str | None:
        """
        Get the name of the current branch.

        Returns:
            Branch name or None if HEAD is detached or unborn
        """
        if self.is_head_detached() or self.is_head_unborn():
            return None
        try:
            return self._repo.head.shorthand
        except pygit2.GitError:
            return None

    def get_head(self) -> Branch | None:
        """
        Get current HEAD branch.

        Returns:
            Current branch or None if HEAD is detached or unborn
        """
        if self.is_head_detached():
            return None

        if self.is_head_unborn():
            return None

        try:
            head_ref = self._repo.head
            branch_name = head_ref.shorthand

            if head_ref.target is None:
                return None

            commit = self._wrapper._commit_to_model(self._repo[head_ref.target])

            # Get upstream info
            upstream = None
            ahead = 0
            behind = 0
            try:
                branch = self._repo.branches.get(branch_name)
                if branch and branch.upstream:
                    upstream = branch.upstream.shorthand
                    ahead, behind = self._repo.ahead_behind(head_ref.target, branch.upstream.target)
            except (KeyError, AttributeError):
                pass

            return Branch(
                name=branch_name,
                full_name=head_ref.name,
                is_head=True,
                is_remote=False,
                upstream=upstream,
                commit=commit,
                ahead=ahead,
                behind=behind,
            )
        except pygit2.GitError:
            return None
        except Exception as e:
            raise GitOperationError("get_head", str(e))

    def list_branches(self, local: bool = True, remote: bool = False) -> list[Branch]:
        """
        List branches.

        Args:
            local: Include local branches
            remote: Include remote branches (only untracked ones)

        Returns:
            List of branches
        """
        branches = []
        current_branch_name = None

        if not self.is_head_detached() and not self.is_head_unborn():
            try:
                current_branch_name = self._repo.head.shorthand
            except pygit2.GitError:
                pass

        try:
            tracked_remote_branches = set()

            if local:
                for branch_name in self._repo.branches.local:
                    branch = self._repo.branches.get(branch_name)
                    if branch:
                        if branch.upstream:
                            tracked_remote_branches.add(branch.upstream.branch_name)
                        branches.append(
                            self._wrapper._branch_to_model(
                                branch, is_current=branch_name == current_branch_name
                            )
                        )

            if remote:
                for branch_name in self._repo.branches.remote:
                    if branch_name.endswith("/HEAD"):
                        continue
                    if branch_name in tracked_remote_branches:
                        continue
                    branch = self._repo.branches.remote.get(branch_name)
                    if branch:
                        branches.append(self._wrapper._branch_to_model(branch, is_remote=True))

        except Exception as e:
            raise GitOperationError("list_branches", str(e))

        return branches

    def create_branch(self, name: str, start_point: str = "HEAD") -> Branch:
        """
        Create a new branch.

        Args:
            name: Branch name
            start_point: Commit reference to branch from

        Returns:
            Created branch

        Raises:
            BranchAlreadyExistsError: If branch already exists
        """
        if name in self._repo.branches.local:
            raise BranchAlreadyExistsError(name)

        try:
            commit = self._wrapper._resolve_commit(start_point)
            branch = self._repo.branches.local.create(name, commit)
            return self._wrapper._branch_to_model(branch)

        except BranchAlreadyExistsError:
            raise
        except Exception as e:
            raise GitOperationError("create_branch", str(e))

    def delete_branch(self, name: str, force: bool = False) -> None:
        """
        Delete a branch.

        Args:
            name: Branch name
            force: Force delete even if unmerged

        Raises:
            BranchNotFoundError: If branch doesn't exist
        """
        if name not in self._repo.branches.local:
            raise BranchNotFoundError(name)

        try:
            branch = self._repo.branches.get(name)
            if branch:
                branch.delete()
        except Exception as e:
            raise GitOperationError("delete_branch", str(e))

    def checkout_branch(self, name: str) -> None:
        """
        Switch to a branch.

        Args:
            name: Branch name (local or remote ref like "origin/branch")

        Raises:
            BranchNotFoundError: If branch doesn't exist
            GitOperationError: If checkout fails
        """
        # Handle remote branch reference
        if "/" in name and name in self._repo.branches.remote:
            logger.info(f"Checking out remote branch: {name}")
            parts = name.split("/", 1)
            if len(parts) == 2:
                local_branch_name = parts[1]
                if local_branch_name in self._repo.branches.local:
                    logger.info(f"Local branch '{local_branch_name}' already exists, checking out")
                    name = local_branch_name
                else:
                    logger.info(
                        f"Creating local tracking branch '{local_branch_name}' from '{name}'"
                    )
                    remote_branch = self._repo.branches.remote.get(name)
                    if not remote_branch:
                        raise BranchNotFoundError(name)
                    local_branch = self._repo.branches.local.create(
                        local_branch_name, remote_branch.peel(pygit2.Commit)
                    )
                    local_branch.upstream = remote_branch
                    name = local_branch_name

        if name not in self._repo.branches.local:
            raise BranchNotFoundError(name)

        # Pre-check for conflicts
        conflicting_files = self.get_checkout_conflicting_files(name)

        try:
            branch = self._repo.branches.get(name)
            if branch:
                self._repo.checkout(branch)
                self._repo.set_head(branch.name)
        except Exception as e:
            error_msg = str(e)
            if "conflict" in error_msg.lower() and conflicting_files:
                file_list = "\n  - ".join(conflicting_files[:5])
                if len(conflicting_files) > 5:
                    file_list += f"\n  - ... and {len(conflicting_files) - 5} more"
                error_msg = (
                    f"Cannot switch to branch '{name}' due to uncommitted changes.\n\n"
                    f"The following files have local changes:\n  - {file_list}\n\n"
                    f"Please commit, stash, or discard your changes before switching."
                )
            raise GitOperationError("checkout_branch", error_msg)

    def rename_branch(self, old_name: str, new_name: str) -> None:
        """
        Rename a branch.

        Args:
            old_name: Current branch name
            new_name: New branch name

        Raises:
            BranchNotFoundError: If old branch doesn't exist
            BranchAlreadyExistsError: If new name already exists
        """
        if old_name not in self._repo.branches.local:
            raise BranchNotFoundError(old_name)

        if new_name in self._repo.branches.local:
            raise BranchAlreadyExistsError(new_name)

        try:
            branch = self._repo.branches.get(old_name)
            if branch:
                branch.rename(new_name)
        except Exception as e:
            raise GitOperationError("rename_branch", str(e))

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
        try:
            cmd = ["git", "branch"]
            if include_remote:
                cmd.append("-a")
            cmd.extend(["--contains", commit_sha])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=self._repo.workdir or self._repo.path,
                timeout=30,
                **get_subprocess_kwargs(),
            )

            if result.returncode != 0:
                if "no such commit" in result.stderr.lower():
                    return []
                raise GitOperationError(
                    "get_branches_containing_commit",
                    result.stderr.strip() or "Failed to get branches",
                )

            branches = []
            for line in result.stdout.strip().split("\n"):
                if not line:
                    continue
                branch_name = line.strip()
                if branch_name.startswith("* "):
                    branch_name = branch_name[2:]
                if branch_name.startswith("remotes/"):
                    branch_name = branch_name[8:]
                if branch_name and not branch_name.endswith("/HEAD"):
                    branches.append(branch_name)

            return branches

        except subprocess.TimeoutExpired:
            raise GitOperationError("get_branches_containing_commit", "Command timed out")
        except Exception as e:
            if isinstance(e, GitOperationError):
                raise
            raise GitOperationError("get_branches_containing_commit", str(e))

    def has_remote_branch(self, branch_name: str, remote: str = "origin") -> bool:
        """
        Check if a remote branch exists.

        Args:
            branch_name: Local branch name (e.g., "feature/login")
            remote: Remote name (default: "origin")

        Returns:
            True if the remote branch exists
        """
        remote_branch_name = f"{remote}/{branch_name}"
        return remote_branch_name in self._repo.branches.remote

    def get_branch_tracking_info(self, branch_name: str) -> dict | None:
        """
        Get detailed tracking information for a branch.

        Args:
            branch_name: Local branch name

        Returns:
            Dictionary with tracking info or None if branch not found:
            {
                'upstream': 'origin/branch-name' or None,
                'ahead': int,
                'behind': int,
                'remote_exists': bool,
                'can_set_upstream': bool,
                'can_publish': bool,
            }
        """
        if branch_name not in self._repo.branches.local:
            return None

        try:
            branch = self._repo.branches.get(branch_name)
            if not branch:
                return None

            upstream = None
            ahead = 0
            behind = 0

            try:
                if branch.upstream:
                    upstream = branch.upstream.shorthand
                    ahead, behind = self._repo.ahead_behind(branch.target, branch.upstream.target)
            except (AttributeError, KeyError):
                pass

            remote_exists = self.has_remote_branch(branch_name)

            return {
                "upstream": upstream,
                "ahead": ahead,
                "behind": behind,
                "remote_exists": remote_exists,
                "can_set_upstream": upstream is None and remote_exists,
                "can_publish": upstream is None and not remote_exists,
            }
        except Exception as e:
            logger.warning(f"Failed to get tracking info for {branch_name}: {e}")
            return None

    def set_upstream(self, branch_name: str, upstream: str) -> None:
        """
        Set the upstream tracking branch for a local branch.

        Args:
            branch_name: Local branch name
            upstream: Upstream reference (e.g., "origin/main")

        Raises:
            BranchNotFoundError: If branch doesn't exist
            GitOperationError: If upstream doesn't exist or operation fails
        """
        if branch_name not in self._repo.branches.local:
            raise BranchNotFoundError(branch_name)

        # Verify upstream exists
        if upstream not in self._repo.branches.remote:
            raise GitOperationError(
                "set_upstream",
                f"Remote branch '{upstream}' does not exist. "
                f"Use 'Publish Branch' to push the branch to the remote first.",
            )

        try:
            branch = self._repo.branches.get(branch_name)
            if branch:
                upstream_branch = self._repo.branches.get(upstream)
                if upstream_branch:
                    branch.upstream = upstream_branch
                    logger.info(f"Set upstream for '{branch_name}' to '{upstream}'")
                else:
                    raise GitOperationError(
                        "set_upstream", f"Could not find remote branch '{upstream}'"
                    )
        except BranchNotFoundError:
            raise
        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("set_upstream", str(e))

    def unset_upstream(self, branch_name: str) -> None:
        """
        Remove the upstream tracking for a local branch.

        Args:
            branch_name: Local branch name

        Raises:
            BranchNotFoundError: If branch doesn't exist
        """
        if branch_name not in self._repo.branches.local:
            raise BranchNotFoundError(branch_name)

        try:
            branch = self._repo.branches.get(branch_name)
            if branch:
                branch.upstream = None
                logger.info(f"Removed upstream tracking for '{branch_name}'")
        except Exception as e:
            raise GitOperationError("unset_upstream", str(e))

    def get_checkout_conflicting_files(self, target_branch: str) -> list[str]:
        """
        Get list of modified files that would conflict with checkout to target branch.

        Args:
            target_branch: Name of the branch to check against

        Returns:
            List of file paths that have local modifications and differ in target branch
        """
        conflicting = []
        try:
            # Get current working directory changes
            status = self._repo.status()
            modified_flags = (
                pygit2.GIT_STATUS_WT_MODIFIED
                | pygit2.GIT_STATUS_INDEX_MODIFIED
                | pygit2.GIT_STATUS_WT_NEW
                | pygit2.GIT_STATUS_INDEX_NEW
            )

            # Get target branch tree
            target_ref = self._repo.branches.get(target_branch)
            if not target_ref:
                return []
            target_tree = self._repo[target_ref.target].peel(pygit2.Tree)

            # Get current HEAD tree (if exists)
            current_tree = None
            if not self._repo.head_is_unborn:
                current_tree = self._repo.head.peel(pygit2.Tree)

            for filepath, flags in status.items():
                if flags & modified_flags:
                    # Check if this file would conflict
                    file_in_target = self._tree_has_file(target_tree, filepath)
                    file_in_current = (
                        self._tree_has_file(current_tree, filepath) if current_tree else False
                    )

                    if file_in_target and file_in_current:
                        # File exists in both - check if different
                        target_entry = target_tree[filepath]
                        current_entry = current_tree[filepath]
                        if target_entry.id != current_entry.id:
                            conflicting.append(filepath)
                    elif file_in_target and not file_in_current:
                        # File exists in target but not current - would conflict
                        conflicting.append(filepath)
                    elif not file_in_target and file_in_current:
                        # File exists in current but not target - would be deleted
                        conflicting.append(filepath)

        except Exception:
            # If we can't determine conflicting files, return empty list
            pass

        return conflicting

    def _tree_has_file(self, tree: pygit2.Tree, filepath: str) -> bool:
        """Check if a file exists in a tree, handling nested paths."""
        if tree is None:
            return False
        try:
            tree[filepath]
            return True
        except KeyError:
            return False

    # ============================================================================
    # Remote Branch Operations
    # ============================================================================

    def delete_remote_branch(
        self,
        branch_name: str,
        remote: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """
        Delete a branch on the remote.

        This is equivalent to: git push origin --delete <branch-name>

        Args:
            branch_name: Branch name to delete on remote
            remote: Remote name (default: "origin")
            callbacks: Optional callbacks for credentials/progress

        Raises:
            GitOperationError: If deletion fails
        """
        try:
            remote_obj = self._repo.remotes[remote]
        except KeyError:
            raise GitOperationError("delete_remote_branch", f"Remote '{remote}' not found")

        # Use pygit2 - push empty refspec to delete
        if callbacks is None:
            from pygitmerge.utils.credentials import get_remote_callbacks

            callbacks = get_remote_callbacks()

        try:
            # Empty source deletes the remote branch
            refspec = f":refs/heads/{branch_name}"
            remote_obj.push([refspec], callbacks=callbacks)
            logger.info(f"Deleted remote branch '{remote}/{branch_name}'")
        except Exception as e:
            raise GitOperationError("delete_remote_branch", str(e))

    def rename_branch_with_remote(
        self,
        old_name: str,
        new_name: str,
        remote: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """
        Rename a branch locally and on the remote.

        This performs:
        1. git branch -m old-name new-name
        2. git push origin --delete old-name
        3. git push -u origin new-name

        Args:
            old_name: Current branch name
            new_name: New branch name
            remote: Remote name (default: "origin")
            callbacks: Optional callbacks for credentials/progress

        Raises:
            BranchNotFoundError: If old branch doesn't exist
            BranchAlreadyExistsError: If new name already exists
            GitOperationError: If any step fails
        """
        # Validate inputs first
        if old_name not in self._repo.branches.local:
            raise BranchNotFoundError(old_name)

        if new_name in self._repo.branches.local:
            raise BranchAlreadyExistsError(new_name)

        # Check if remote branch exists (either same-name remote OR has tracking)
        has_remote = self.has_remote_branch(old_name, remote)
        remote_branch_to_delete = old_name  # Default: same name as local

        # Also check if branch has upstream tracking to a different remote branch
        if not has_remote:
            tracking_info = self.get_branch_tracking_info(old_name)
            if tracking_info and tracking_info.get("upstream"):
                # Branch tracks a remote branch with different name
                upstream = tracking_info["upstream"]  # e.g., "origin/feature/old"
                if upstream.startswith(f"{remote}/"):
                    remote_branch_to_delete = upstream[len(f"{remote}/") :]
                    has_remote = True
                    logger.info(f"Branch '{old_name}' tracks '{upstream}', will delete that")

        # Use git CLI for the entire operation to avoid pygit2 cache issues
        # Step 1: Rename locally
        result = subprocess.run(
            ["git", "branch", "-m", old_name, new_name],
            cwd=str(self._repo_path),
            capture_output=True,
            text=True,
            **get_subprocess_kwargs(),
        )
        if result.returncode != 0:
            raise GitOperationError(
                "rename_branch_with_remote", f"Local rename failed: {result.stderr}"
            )

        logger.info(f"Renamed local branch '{old_name}' to '{new_name}'")

        if has_remote:
            try:
                # Step 2: Delete old remote branch
                logger.info(f"Deleting remote branch '{remote}/{remote_branch_to_delete}'")
                result = subprocess.run(
                    ["git", "push", remote, "--delete", remote_branch_to_delete],
                    cwd=str(self._repo_path),
                    capture_output=True,
                    text=True,
                    timeout=300,
                    env=get_env_with_ssh(),
                    **get_subprocess_kwargs(),
                )
                if result.returncode != 0:
                    raise GitOperationError("delete_remote", result.stderr)

                logger.info(f"Deleted remote branch '{remote}/{remote_branch_to_delete}'")

                # Step 3: Push new branch with tracking
                result = subprocess.run(
                    ["git", "push", "-u", remote, new_name],
                    cwd=str(self._repo_path),
                    capture_output=True,
                    text=True,
                    timeout=300,
                    env=get_env_with_ssh(),
                    **get_subprocess_kwargs(),
                )
                if result.returncode != 0:
                    raise GitOperationError("push_new_branch", result.stderr)

                logger.info(f"Renamed branch '{old_name}' to '{new_name}' (local + remote)")
            except Exception as e:
                # Rollback: undo local rename
                logger.warning(f"Remote ops failed, rolling back local rename: {e}")
                rollback = subprocess.run(
                    ["git", "branch", "-m", new_name, old_name],
                    cwd=str(self._repo_path),
                    capture_output=True,
                    text=True,
                    **get_subprocess_kwargs(),
                )
                if rollback.returncode != 0:
                    logger.error(f"Rollback failed: {rollback.stderr}")
                    raise GitOperationError(
                        "rename_branch_with_remote",
                        f"Remote operation failed AND rollback failed.\n"
                        f"Branch is locally named '{new_name}', "
                        f"remote still has '{old_name}'.\n"
                        f"Please fix manually.\n\nError: {e}",
                    )
                raise GitOperationError(
                    "rename_branch_with_remote",
                    f"Remote operation failed. Local rename was rolled back.\n\n{e}",
                )

    def publish_branch(
        self,
        branch_name: str | None = None,
        remote: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """
        Publish a local branch to a remote and set up tracking.

        This is equivalent to: git push -u origin <branch-name>

        Args:
            branch_name: Branch name (defaults to current branch)
            remote: Remote name (default: "origin")
            callbacks: Optional callbacks for credentials/progress

        Raises:
            GitOperationError: If branch already has remote or push fails
        """
        if branch_name is None:
            if self._repo.head_is_detached:
                raise GitOperationError("publish_branch", "Cannot publish detached HEAD")
            branch_name = self._repo.head.shorthand

        if branch_name not in self._repo.branches.local:
            raise BranchNotFoundError(branch_name)

        # Check if remote branch already exists
        if self.has_remote_branch(branch_name, remote):
            raise GitOperationError(
                "publish_branch",
                f"Remote branch '{remote}/{branch_name}' already exists. "
                f"Use 'Set Upstream' to link to it, or 'Push' to update it.",
            )

        # Use the wrapper's push method with set_upstream=True
        self._wrapper.push(
            remote_name=remote,
            branch=branch_name,
            set_upstream=True,
            callbacks=callbacks,
        )
        logger.info(f"Published branch '{branch_name}' to '{remote}'")

    def checkout_commit(self, commit_sha: str) -> None:
        """
        Checkout a specific commit (results in detached HEAD state).

        This is equivalent to: git checkout <commit-sha>

        After checking out a commit, you'll be in detached HEAD state.
        This means you're not on any branch. If you want to make changes,
        create a new branch first.

        Args:
            commit_sha: Commit SHA (full or short) to checkout

        Raises:
            GitOperationError: If commit doesn't exist or checkout fails
        """
        try:
            # Resolve commit (handles full SHA, short SHA, HEAD~1, etc.)
            commit = self._wrapper._resolve_commit(commit_sha)

            # Check for uncommitted changes that would be overwritten
            status = self._repo.status()
            has_changes = any(
                flags
                & (
                    pygit2.GIT_STATUS_WT_MODIFIED
                    | pygit2.GIT_STATUS_INDEX_MODIFIED
                    | pygit2.GIT_STATUS_WT_NEW
                    | pygit2.GIT_STATUS_INDEX_NEW
                )
                for flags in status.values()
            )

            if has_changes:
                # Check if any of the modified files would conflict
                modified_files = [
                    path
                    for path, flags in status.items()
                    if flags
                    & (
                        pygit2.GIT_STATUS_WT_MODIFIED
                        | pygit2.GIT_STATUS_INDEX_MODIFIED
                        | pygit2.GIT_STATUS_WT_NEW
                        | pygit2.GIT_STATUS_INDEX_NEW
                    )
                ]

                # Get target tree
                target_tree = commit.peel(pygit2.Tree)

                # Check if any modified files exist in target and are different
                conflicting = []
                for filepath in modified_files:
                    try:
                        # Check if file exists in target tree
                        target_tree[filepath]
                        # If we get here, file exists in both - potential conflict
                        conflicting.append(filepath)
                    except KeyError:
                        # File doesn't exist in target - safe to keep
                        pass

                if conflicting:
                    file_list = "\n  - ".join(conflicting[:5])
                    if len(conflicting) > 5:
                        file_list += f"\n  - ... and {len(conflicting) - 5} more"
                    raise GitOperationError(
                        "checkout_commit",
                        f"Cannot checkout commit due to uncommitted changes.\n\n"
                        f"The following files have local changes that would be overwritten:\n"
                        f"  - {file_list}\n\n"
                        f"Please commit, stash, or discard your changes before checking out.",
                    )

            # Perform the checkout (detached HEAD)
            self._repo.checkout_tree(commit)
            self._repo.set_head(commit.id)

            # Invalidate caches
            self._wrapper.invalidate_status_cache()

            logger.info(
                f"Checked out commit {commit_sha[:7] if len(commit_sha) > 7 else commit_sha} "
                f"(detached HEAD)"
            )

        except GitOperationError:
            # Re-raise GitOperationError from _resolve_commit or conflict check
            raise
        except Exception as e:
            raise GitOperationError(
                "checkout_commit", f"Failed to checkout commit {commit_sha}: {str(e)}"
            )

    def compare_branches(self, base_branch: str, compare_branch: str) -> BranchComparison:
        """
        Compare two branches and return their relationship.

        Args:
            base_branch: The base branch to compare against
            compare_branch: The branch to compare

        Returns:
            BranchComparison with ahead/behind counts and commits

        Raises:
            BranchNotFoundError: If either branch doesn't exist
        """
        # Get branch references
        base_ref = self._repo.branches.get(base_branch)
        if base_ref is None:
            # Try remote branch with exact name first (e.g., "origin/main")
            base_ref = self._repo.branches.remote.get(base_branch)
        if base_ref is None and "/" not in base_branch:
            # If name doesn't contain "/" (not already prefixed), try with "origin/" prefix
            base_ref = self._repo.branches.remote.get(f"origin/{base_branch}")
        if base_ref is None:
            raise BranchNotFoundError(base_branch)

        compare_ref = self._repo.branches.get(compare_branch)
        if compare_ref is None:
            # Try remote branch with exact name first (e.g., "origin/main")
            compare_ref = self._repo.branches.remote.get(compare_branch)
        if compare_ref is None and "/" not in compare_branch:
            # If name doesn't contain "/" (not already prefixed), try with "origin/" prefix
            compare_ref = self._repo.branches.remote.get(f"origin/{compare_branch}")
        if compare_ref is None:
            raise BranchNotFoundError(compare_branch)

        # Get OIDs
        base_oid = base_ref.target
        compare_oid = compare_ref.target

        # Get ahead/behind counts
        ahead, behind = self._repo.ahead_behind(compare_oid, base_oid)

        # Get commits that are ahead (in compare but not in base)
        commits_ahead = []
        if ahead > 0:
            # Walk from compare to find commits not in base
            for commit in self._repo.walk(compare_oid, pygit2.GIT_SORT_TOPOLOGICAL):
                if self._repo.descendant_of(base_oid, commit.id):
                    break
                if commit.id == base_oid:
                    break
                commits_ahead.append(self._wrapper._commit_to_model(commit))
                if len(commits_ahead) >= ahead:
                    break

        # Get commits that are behind (in base but not in compare)
        commits_behind = []
        if behind > 0:
            # Walk from base to find commits not in compare
            for commit in self._repo.walk(base_oid, pygit2.GIT_SORT_TOPOLOGICAL):
                if self._repo.descendant_of(compare_oid, commit.id):
                    break
                if commit.id == compare_oid:
                    break
                commits_behind.append(self._wrapper._commit_to_model(commit))
                if len(commits_behind) >= behind:
                    break

        return BranchComparison(
            base_branch=base_branch,
            compare_branch=compare_branch,
            ahead=ahead,
            behind=behind,
            commits_ahead=commits_ahead,
            commits_behind=commits_behind,
        )
