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
Git diff operations manager.

This module handles:
- Getting file diffs (staged, unstaged, at commit)
- Comparing commits
- Listing files changed in commits
- Diffing files between commits
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pygit2

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


def _normalize_path_for_git(file_path: Path | str) -> str:
    """
    Normalize a file path for use with Git/pygit2.

    Git always uses forward slashes (/), even on Windows.
    This function converts Path objects or strings with backslashes to forward-slash paths.

    Args:
        file_path: Path object or string path

    Returns:
        Normalized path string with forward slashes
    """
    if isinstance(file_path, Path):
        return file_path.as_posix()
    else:
        return str(file_path).replace("\\", "/")


class GitDiffManager:
    """
    Manages Git diff operations.

    This class handles all diff-related functionality including:
    - Getting diffs for specific files (staged or unstaged)
    - Getting file changes in commits
    - Comparing commits
    - Diffing files between arbitrary commits

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the diff manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    def _delta_status_to_char(self, status: int) -> str:
        """Convert pygit2 delta status to single character."""
        status_map = {
            pygit2.GIT_DELTA_ADDED: "A",
            pygit2.GIT_DELTA_DELETED: "D",
            pygit2.GIT_DELTA_MODIFIED: "M",
            pygit2.GIT_DELTA_RENAMED: "R",
            pygit2.GIT_DELTA_COPIED: "C",
            pygit2.GIT_DELTA_TYPECHANGE: "T",
        }
        return status_map.get(status, "M")

    def get_file_diff(self, file_path: Path, staged: bool = False) -> str:
        """
        Get diff for a specific file.

        Args:
            file_path: Path to file
            staged: If True, show staged diff; if False, show unstaged diff

        Returns:
            Diff text in unified format
        """
        try:
            if staged:
                # Diff between HEAD and index (staged changes)
                head_tree = self._repo.head.peel(pygit2.Tree)
                diff = self._repo.diff(head_tree, cached=True)
            else:
                # Diff between index and working directory (unstaged changes)
                diff = self._repo.diff()

            # Filter patches for specific file
            patches = []
            file_path_normalized = _normalize_path_for_git(file_path)
            for patch in diff:
                if (
                    patch.delta.new_file.path == file_path_normalized
                    or patch.delta.old_file.path == file_path_normalized
                ):
                    patches.append(patch.text)

            return "\n".join(patches) if patches else ""

        except Exception as e:
            raise GitOperationError("get_file_diff", str(e))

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
        try:
            # Resolve the commit
            try:
                obj = self._repo.revparse_single(commit_sha)
                if hasattr(obj, "peel"):
                    commit = obj.peel(pygit2.Commit)
                else:
                    commit = obj
            except KeyError:
                raise GitOperationError("get_commit_files", f"Commit not found: {commit_sha}")

            files = []

            # For root commit (no parent), diff against empty tree
            if not commit.parents:
                # All files in tree are "added"
                def walk_tree(tree, prefix=""):
                    for entry in tree:
                        path = f"{prefix}/{entry.name}" if prefix else entry.name
                        if entry.type_str == "tree":
                            subtree = self._repo[entry.id]
                            walk_tree(subtree, path)
                        else:
                            files.append(
                                {
                                    "path": path,
                                    "status": "A",
                                }
                            )

                walk_tree(commit.tree)
            else:
                # Compare with first parent
                parent = commit.parents[0]
                diff = self._repo.diff(parent, commit)

                for patch in diff:
                    delta = patch.delta
                    status_char = self._delta_status_to_char(delta.status)

                    file_info = {
                        "path": delta.new_file.path,
                        "status": status_char,
                    }

                    # For renames, include old path
                    if delta.status == pygit2.GIT_DELTA_RENAMED:
                        file_info["old_path"] = delta.old_file.path

                    files.append(file_info)

            return files

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("get_commit_files", str(e))

    def compare_commits(self, commit_sha1: str, commit_sha2: str) -> dict[str, Any]:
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
        try:
            # Resolve both commits
            try:
                obj1 = self._repo.revparse_single(commit_sha1)
                if hasattr(obj1, "peel"):
                    commit1 = obj1.peel(pygit2.Commit)
                else:
                    commit1 = obj1
            except KeyError:
                raise GitOperationError("compare_commits", f"Commit not found: {commit_sha1}")

            try:
                obj2 = self._repo.revparse_single(commit_sha2)
                if hasattr(obj2, "peel"):
                    commit2 = obj2.peel(pygit2.Commit)
                else:
                    commit2 = obj2
            except KeyError:
                raise GitOperationError("compare_commits", f"Commit not found: {commit_sha2}")

            # Generate diff between the two commits
            diff = self._repo.diff(commit1, commit2)

            files = []
            insertions = 0
            deletions = 0

            for patch in diff:
                delta = patch.delta
                status_char = self._delta_status_to_char(delta.status)

                file_info = {
                    "path": delta.new_file.path,
                    "status": status_char,
                }

                # For renames/deletes, include old path
                if delta.status == pygit2.GIT_DELTA_RENAMED:
                    file_info["old_path"] = delta.old_file.path
                elif delta.status == pygit2.GIT_DELTA_DELETED:
                    file_info["path"] = delta.old_file.path

                files.append(file_info)

                # Count stats
                insertions += patch.line_stats[1]
                deletions += patch.line_stats[2]

            return {
                "files": files,
                "commit1": self._wrapper._commit_to_model(commit1),
                "commit2": self._wrapper._commit_to_model(commit2),
                "stats": {
                    "insertions": insertions,
                    "deletions": deletions,
                    "files_changed": len(files),
                },
            }

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("compare_commits", str(e))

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
        try:
            # Look up the commit
            try:
                obj = self._repo.revparse_single(commit_sha)
                if hasattr(obj, "peel"):
                    commit = obj.peel(pygit2.Commit)
                else:
                    commit = obj
            except KeyError:
                raise GitOperationError(
                    "get_file_diff_at_commit", f"Commit not found: {commit_sha}"
                )

            file_str = _normalize_path_for_git(file_path)

            # For root commit (no parent), show entire file as added
            if not commit.parents:
                try:
                    blob = commit.tree[file_str]
                    content = self._repo[blob.id].data.decode("utf-8", errors="replace")
                    lines = content.splitlines()
                    diff_lines = [
                        f"diff --git a/{file_str} b/{file_str}",
                        "new file mode 100644",
                        "--- /dev/null",
                        f"+++ b/{file_str}",
                        f"@@ -0,0 +1,{len(lines)} @@",
                    ]
                    diff_lines.extend(f"+{line}" for line in lines)
                    return "\n".join(diff_lines)
                except KeyError:
                    return ""

            # Compare with first parent
            parent = commit.parents[0]
            diff = self._repo.diff(parent, commit)

            # Filter patches for specific file
            for patch in diff:
                if patch.delta.new_file.path == file_str or patch.delta.old_file.path == file_str:
                    return patch.text

            return ""

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("get_file_diff_at_commit", str(e))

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
        try:
            obj = self._repo.revparse_single(commit_sha)
            if hasattr(obj, "peel"):
                commit = obj.peel(pygit2.Commit)
            else:
                commit = obj

            if commit.parents:
                return str(commit.parents[0].id)
            return None

        except KeyError:
            raise GitOperationError("get_commit_parent_sha", f"Commit not found: {commit_sha}")
        except Exception as e:
            raise GitOperationError("get_commit_parent_sha", str(e))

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
        try:
            # Look up both commits
            try:
                obj_a = self._repo.revparse_single(commit_sha_a)
                commit_a = obj_a.peel(pygit2.Commit) if hasattr(obj_a, "peel") else obj_a
            except KeyError:
                raise GitOperationError(
                    "diff_file_between_commits", f"Commit not found: {commit_sha_a}"
                )

            try:
                obj_b = self._repo.revparse_single(commit_sha_b)
                commit_b = obj_b.peel(pygit2.Commit) if hasattr(obj_b, "peel") else obj_b
            except KeyError:
                raise GitOperationError(
                    "diff_file_between_commits", f"Commit not found: {commit_sha_b}"
                )

            file_str = _normalize_path_for_git(file_path)

            # Create diff between the two commits
            diff = self._repo.diff(commit_a, commit_b)

            # Filter patches for specific file
            for patch in diff:
                delta = patch.delta
                if delta.new_file.path == file_str or delta.old_file.path == file_str:
                    return patch.text

            # If file not found in diff, it might not exist in one or both commits
            # Try to check if file exists in both trees
            file_in_a = False
            file_in_b = False

            try:
                commit_a.tree[file_str]
                file_in_a = True
            except KeyError:
                pass

            try:
                commit_b.tree[file_str]
                file_in_b = True
            except KeyError:
                pass

            if not file_in_a and not file_in_b:
                raise GitOperationError(
                    "diff_file_between_commits",
                    f"File '{file_path}' not found in either commit",
                )
            elif not file_in_a:
                # File was added - show entire file as added
                blob = commit_b.tree[file_str]
                content = self._repo[blob.id].data.decode("utf-8", errors="replace")
                lines = content.splitlines()
                diff_lines = [
                    f"diff --git a/{file_str} b/{file_str}",
                    "new file mode 100644",
                    "--- /dev/null",
                    f"+++ b/{file_str}",
                    f"@@ -0,0 +1,{len(lines)} @@",
                ]
                diff_lines.extend(f"+{line}" for line in lines)
                return "\n".join(diff_lines)
            elif not file_in_b:
                # File was deleted - show entire file as deleted
                blob = commit_a.tree[file_str]
                content = self._repo[blob.id].data.decode("utf-8", errors="replace")
                lines = content.splitlines()
                diff_lines = [
                    f"diff --git a/{file_str} b/{file_str}",
                    "deleted file mode 100644",
                    f"--- a/{file_str}",
                    "+++ /dev/null",
                    f"@@ -1,{len(lines)} +0,0 @@",
                ]
                diff_lines.extend(f"-{line}" for line in lines)
                return "\n".join(diff_lines)

            # File exists in both but no changes
            return ""

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("diff_file_between_commits", str(e))
