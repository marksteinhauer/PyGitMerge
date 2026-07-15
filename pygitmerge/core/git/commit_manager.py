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
Git commit operations manager.

This module handles:
- Creating commits
- Retrieving commit information
- Listing commit history
- Cherry-pick and revert operations
- File restore from commits
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import (
    BranchNotFoundError,
    GitOperationError,
    NothingToCommitError,
)
from pygitmerge.models.repository import Commit, GraphCommit

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitCommitManager:
    """
    Manages Git commit operations.

    This class handles all commit-related functionality including:
    - Creating new commits
    - Retrieving commit details
    - Listing commit history
    - Checking commit reachability

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the commit manager.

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

    def create_commit(self, message: str, amend: bool = False, allow_empty: bool = False) -> str:
        """
        Create a commit with staged changes.

        Args:
            message: Commit message
            amend: If True, amend last commit
            allow_empty: If True, allow commit with no staged changes
                (used for initial commit in empty repositories)

        Returns:
            SHA of created commit

        Raises:
            NothingToCommitError: If no staged changes (and allow_empty is False)
            GitOperationError: If commit fails
        """
        try:
            index = self._repo.index
            index.read()

            # Check if there are staged changes
            if not allow_empty:
                if self._repo.head_is_unborn:
                    if len(list(index)) == 0:
                        raise NothingToCommitError()
                elif index.diff_to_tree(self._repo.head.peel(pygit2.Tree)).stats.files_changed == 0:
                    raise NothingToCommitError()

            # Create tree from index
            tree_id = index.write_tree()

            # Get author and committer
            try:
                signature = self._repo.default_signature
            except Exception:
                signature = pygit2.Signature("Unknown", "unknown@example.com")

            # Get parent commits
            is_merge = self._wrapper.is_merge_in_progress()

            if amend and self._repo.head.peel(pygit2.Commit):
                current_commit = self._repo.head.peel(pygit2.Commit)
                parents = (
                    list(current_commit.parent_ids) if len(current_commit.parent_ids) > 0 else []
                )
            elif is_merge:
                parents = [self._repo.head.target]
                merge_head_path = Path(self._repo.path) / "MERGE_HEAD"
                if merge_head_path.exists():
                    merge_head_sha = merge_head_path.read_text().strip()
                    parents.append(pygit2.Oid(hex=merge_head_sha))
            else:
                parents = [self._repo.head.target] if not self._repo.head_is_unborn else []

            logger.debug(f"create_commit: tree_id={tree_id}, num_parents={len(parents)}")

            # Create commit
            commit_id = self._repo.create_commit(
                "HEAD",
                signature,
                signature,
                message,
                tree_id,
                parents,
            )
            logger.debug(f"create_commit: success, commit_id={commit_id}")

            # Clean up merge state files after successful commit
            # Must run regardless of amend — if a merge was in progress,
            # MERGE_HEAD etc. need to be removed even if user chose amend
            if is_merge:
                git_dir = Path(self._repo.path)
                for merge_file in ["MERGE_HEAD", "MERGE_MSG", "MERGE_MODE"]:
                    merge_path = git_dir / merge_file
                    if merge_path.exists():
                        merge_path.unlink()

            return str(commit_id)

        except NothingToCommitError:
            raise
        except Exception as e:
            logger.error(f"create_commit failed: {e}", exc_info=True)
            raise GitOperationError("create_commit", str(e))

    def get_commit(self, sha: str) -> Commit:
        """
        Get commit by SHA.

        Args:
            sha: Commit SHA (full or short)

        Returns:
            Commit object
        """
        try:
            commit = self._repo.revparse_single(sha)
            return self._wrapper._commit_to_model(commit)
        except Exception as e:
            raise GitOperationError("get_commit", str(e))

    def is_commit_reachable_from_head(self, commit_sha: str) -> bool:
        """
        Check if a commit is reachable from HEAD.

        Args:
            commit_sha: SHA of the commit to check

        Returns:
            True if the commit is an ancestor of HEAD
        """
        try:
            head_oid = self._repo.head.target
            commit_oid = self._repo.revparse_single(commit_sha).id

            if head_oid == commit_oid:
                return True

            return self._repo.descendant_of(head_oid, commit_oid)
        except Exception:
            return False

    def is_commit_already_applied(self, commit_sha: str, search_limit: int = 100) -> bool:
        """
        Check if a commit's changes have already been applied to HEAD.

        Args:
            commit_sha: SHA of the commit to check
            search_limit: How many commits to search back in history

        Returns:
            True if a commit with equivalent changes already exists on HEAD
        """
        try:
            source_commit = self._repo.revparse_single(commit_sha)
            if not hasattr(source_commit, "message"):
                source_commit = source_commit.peel(pygit2.Commit)

            source_message = source_commit.message.split("\n")[0].strip()

            if source_commit.parents:
                source_diff = self._repo.diff(source_commit.parents[0], source_commit)
            else:
                source_diff = self._repo.diff(None, source_commit)

            source_patch = source_diff.patch if source_diff.patch else ""

            head_oid = self._repo.head.target
            walker = self._repo.walk(head_oid, pygit2.GIT_SORT_TIME)

            count = 0
            for commit in walker:
                if count >= search_limit:
                    break
                count += 1

                commit_message = commit.message.split("\n")[0].strip()
                if commit_message != source_message:
                    continue

                if commit.parents:
                    commit_diff = self._repo.diff(commit.parents[0], commit)
                else:
                    commit_diff = self._repo.diff(None, commit)

                commit_patch = commit_diff.patch if commit_diff.patch else ""

                if commit_patch == source_patch:
                    return True

            return False
        except Exception:
            return False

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

        Returns:
            List of commits
        """
        try:
            if self._wrapper.is_head_unborn():
                return []

            if branch:
                ref = self._repo.branches.get(branch)
                if not ref and "/" in branch:
                    ref = self._repo.branches.remote.get(branch)
                if not ref:
                    raise BranchNotFoundError(branch)
                start = ref.target
                branch_name = branch
            else:
                start = self._repo.head.target
                if self._repo.head_is_detached:
                    branch_name = None
                else:
                    branch_name = self._repo.head.shorthand

            # If exclusive mode, find commits not reachable from other branches
            exclude_shas = set()
            if exclusive and branch_name:
                for other_branch_name in self._repo.branches.local:
                    if other_branch_name == branch_name:
                        continue
                    other_branch = self._repo.branches.get(other_branch_name)
                    if other_branch:
                        other_walker = self._repo.walk(other_branch.target, pygit2.GIT_SORT_TIME)
                        for commit in other_walker:
                            exclude_shas.add(str(commit.id))

            # Check for fallback
            should_show_fallback = False
            if exclusive and branch_name:
                main_branch_names = {
                    "master",
                    "main",
                    "develop",
                    "development",
                    "trunk",
                }
                is_main_branch = branch_name.lower() in main_branch_names
                should_show_fallback = is_main_branch

            commits = []
            total_commits_walked = 0
            walker = self._repo.walk(start, pygit2.GIT_SORT_TIME)

            for _ in range(skip):
                try:
                    next(walker)
                except StopIteration:
                    break

            for commit in walker:
                commit_sha = str(commit.id)
                total_commits_walked += 1

                if exclusive and commit_sha in exclude_shas:
                    continue

                commits.append(self._wrapper._commit_to_model(commit))

                if len(commits) >= limit:
                    break

            # Fallback for main branches
            if exclusive and not commits and total_commits_walked > 0 and should_show_fallback:
                walker = self._repo.walk(start, pygit2.GIT_SORT_TIME)
                for _ in range(skip):
                    try:
                        next(walker)
                    except StopIteration:
                        break
                for commit in walker:
                    commits.append(self._wrapper._commit_to_model(commit))
                    if len(commits) >= limit:
                        break

            return commits

        except BranchNotFoundError:
            raise
        except Exception as e:
            raise GitOperationError("list_commits", str(e))

    def reset_to_commit(self, commit_sha: str, mode: str = "mixed") -> None:
        """
        Reset current branch to a specific commit.

        This is equivalent to: git reset [--soft|--mixed|--hard] <commit>

        Args:
            commit_sha: Target commit SHA (full or short)
            mode: Reset mode (default: "mixed")
                - "soft": Keep changes staged (index and working tree unchanged)
                - "mixed": Keep changes unstaged (index reset, working tree unchanged)
                - "hard": Discard all changes (⚠️ index and working tree reset)

        Raises:
            GitOperationError: If reset fails or invalid mode specified

        Examples:
            # Undo last commit, keep changes staged
            wrapper.reset_to_commit("HEAD~1", mode="soft")

            # Undo last commit, keep changes unstaged (default)
            wrapper.reset_to_commit("HEAD~1", mode="mixed")

            # Completely reset to previous commit (⚠️ destroys uncommitted work)
            wrapper.reset_to_commit("abc1234", mode="hard")
        """
        # Map string modes to pygit2 constants
        reset_type_map = {
            "soft": pygit2.GIT_RESET_SOFT,
            "mixed": pygit2.GIT_RESET_MIXED,
            "hard": pygit2.GIT_RESET_HARD,
        }

        if mode not in reset_type_map:
            raise GitOperationError(
                "reset", f"Invalid reset mode '{mode}'. Must be 'soft', 'mixed', or 'hard'."
            )

        try:
            # Resolve commit reference (handles full SHA, short SHA, HEAD~1, etc.)
            commit = self._wrapper._resolve_commit(commit_sha)

            # Perform the reset
            self._repo.reset(commit.id, reset_type_map[mode])

            # Invalidate caches to force reload
            self._wrapper.invalidate_status_cache()

            logger.info(
                f"Reset to {commit_sha[:7] if len(commit_sha) > 7 else commit_sha} (mode={mode})"
            )

        except GitOperationError:
            # Re-raise GitOperationError from _resolve_commit
            raise
        except Exception as e:
            raise GitOperationError("reset", f"Failed to reset to {commit_sha}: {str(e)}")

    def list_all_commits(self, limit: int = 100) -> list[Commit]:
        """
        Get commit history from all branches.

        Args:
            limit: Max commits to return

        Returns:
            List of commits sorted by time (newest first)
        """
        try:
            # Collect starting points from all branches
            seen_shas = set()
            commits = []

            # Walk from all branch heads
            for branch_name in self._repo.branches.local:
                branch = self._repo.branches.get(branch_name)
                if not branch:
                    continue

                walker = self._repo.walk(branch.target, pygit2.GIT_SORT_TIME)
                for commit in walker:
                    commit_sha = str(commit.id)
                    if commit_sha in seen_shas:
                        continue
                    seen_shas.add(commit_sha)
                    commits.append((commit.commit_time, self._wrapper._commit_to_model(commit)))

                    # Stop early if we have enough unique commits
                    if len(commits) >= limit * 2:  # Over-collect for sorting
                        break

            # Sort by time (newest first) and limit
            commits.sort(key=lambda x: x[0], reverse=True)
            return [c[1] for c in commits[:limit]]

        except Exception as e:
            raise GitOperationError("list_all_commits", str(e))

    def get_branch_graph(self, max_commits: int = 100) -> list[GraphCommit]:
        """
        Get commit graph data for visualization.

        Args:
            max_commits: Maximum number of commits to include

        Returns:
            List of GraphCommit objects with position info
        """
        commits = []
        branch_tips = {}  # sha -> list of branch names
        head_sha = None

        # Collect branch tips
        for branch in self._repo.branches.local:
            branch_obj = self._repo.branches.get(branch)
            if branch_obj:
                sha = str(branch_obj.target)
                if sha not in branch_tips:
                    branch_tips[sha] = []
                branch_tips[sha].append(branch)

        # Get HEAD
        if not self._repo.head_is_detached:
            head_sha = str(self._repo.head.target)

        # Walk commits
        try:
            walker = self._repo.walk(
                self._repo.head.target, pygit2.GIT_SORT_TOPOLOGICAL | pygit2.GIT_SORT_TIME
            )
        except Exception:
            return []

        # Track columns for graph layout
        active_columns = {}  # sha -> column
        next_column = 0

        for commit in walker:
            sha = str(commit.id)

            # Assign column
            if sha in active_columns:
                column = active_columns[sha]
            else:
                column = next_column
                next_column += 1

            # Get parent SHAs
            parent_shas = [str(p.id) for p in commit.parents]

            # Assign columns to parents
            for i, parent_sha in enumerate(parent_shas):
                if parent_sha not in active_columns:
                    if i == 0:
                        # First parent inherits column
                        active_columns[parent_sha] = column
                    else:
                        # Other parents get new column
                        active_columns[parent_sha] = next_column
                        next_column += 1

            # Create timestamp
            timestamp = datetime.fromtimestamp(commit.commit_time, tz=timezone.utc)

            graph_commit = GraphCommit(
                sha=sha,
                short_sha=sha[:7],
                message_short=commit.message.split("\n")[0],
                author_name=commit.author.name,
                author_email=commit.author.email,
                timestamp=timestamp,
                parents=parent_shas,
                branches=branch_tips.get(sha, []),
                column=column,
                is_merge=len(parent_shas) > 1,
                is_head=(sha == head_sha),
            )
            commits.append(graph_commit)

            if len(commits) >= max_commits:
                break

        return commits

    def checkout_file(self, file_path: Path, ref: str = "HEAD") -> None:
        """
        Restore a file to its state at a specific ref (default: HEAD).

        This is equivalent to: git checkout <ref> -- <file>

        Use this to:
        - Discard local changes to a file
        - Revert timestamp-only changes
        - Restore a file from a specific commit

        Args:
            file_path: Path to file (relative to repository root)
            ref: Git reference (commit SHA, branch name, tag, or "HEAD")

        Raises:
            GitOperationError: If file doesn't exist in ref or checkout fails
        """
        try:
            # Resolve the reference
            if ref == "HEAD":
                commit = self._repo.head.peel(pygit2.Commit)
            else:
                commit = self._wrapper._resolve_commit(ref)

            # Get tree at that commit
            tree = commit.tree

            # Normalize file path for git
            file_path_str = str(file_path).replace("\\", "/")

            # Check if file exists in tree
            try:
                tree_entry = tree[file_path_str]
            except KeyError:
                raise GitOperationError(
                    "checkout_file", f"File '{file_path}' does not exist in {ref}"
                )

            # Get file blob
            blob = self._repo[tree_entry.id]

            # Write file content to working directory
            target_path = self._wrapper.repo_path / file_path
            target_path.parent.mkdir(parents=True, exist_ok=True)

            # Write blob data to file
            with open(target_path, "wb") as f:
                f.write(blob.data)

            # Update index to match
            # This stages the file, removing it from modified list
            index = self._repo.index
            index.add(file_path_str)
            index.write()

            # Invalidate caches
            self._wrapper.invalidate_status_cache()

            logger.info(f"Restored file '{file_path}' from {ref}")

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError(
                "checkout_file", f"Failed to checkout file '{file_path}' from {ref}: {str(e)}"
            )
