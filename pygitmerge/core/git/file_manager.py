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
Git file operations manager.

Handles file content retrieval, file history, and file state operations.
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
)
from pygitmerge.models.repository import Commit

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


def _is_binary_file(file_path: Path) -> bool:
    """
    Check if a file is binary by trying to read it as UTF-8.

    Args:
        file_path: Absolute path to file

    Returns:
        True if file appears to be binary (not UTF-8 decodable)
    """
    binary_extensions = {
        # Images
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".bmp",
        ".ico",
        ".svg",
        ".webp",
        ".tiff",
        ".tif",
        # Videos
        ".mp4",
        ".avi",
        ".mov",
        ".mkv",
        ".flv",
        ".wmv",
        ".webm",
        # Audio
        ".mp3",
        ".wav",
        ".ogg",
        ".flac",
        ".aac",
        ".wma",
        # Archives
        ".zip",
        ".tar",
        ".gz",
        ".bz2",
        ".7z",
        ".rar",
        ".xz",
        # Executables
        ".exe",
        ".dll",
        ".so",
        ".dylib",
        ".bin",
        # Documents
        ".pdf",
        ".doc",
        ".docx",
        ".xls",
        ".xlsx",
        ".ppt",
        ".pptx",
        # Other
        ".pyc",
        ".pyo",
        ".class",
        ".o",
        ".a",
        ".wasm",
    }

    if file_path.suffix.lower() in binary_extensions:
        return True

    try:
        with open(file_path, "rb") as f:
            chunk = f.read(8192)
            if not chunk:
                return False
            chunk.decode("utf-8")
            return False
    except (UnicodeDecodeError, OSError):
        return True


def _normalize_path_for_git(file_path: Path | str) -> str:
    """
    Normalize a file path for use with Git/pygit2.

    Git always uses forward slashes (/), even on Windows.
    """
    if isinstance(file_path, Path):
        return file_path.as_posix()
    else:
        return str(file_path).replace("\\", "/")


class GitFileManager:
    """
    Manager for Git file operations.

    Handles:
    - Repository file listing
    - File content retrieval (HEAD, staged, working, branch, commit)
    - File history tracking
    - File state operations (staged, ignored)
    - File restoration
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize file manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Get the pygit2 Repository instance."""
        return self._wrapper._repo

    def get_repository_files(self, include_ignored: bool = False) -> list[Path]:
        """
        Get all files in repository working directory.

        Args:
            include_ignored: If True, include ignored files

        Returns:
            List of file paths relative to repository root

        Raises:
            GitOperationError: If operation fails
        """
        try:
            files = []
            repo_root = Path(self._repo.workdir)

            # Skip common build/cache directories for performance
            skip_dirs = {
                "node_modules",
                "__pycache__",
                ".venv",
                "venv",
                "build",
                "dist",
                ".pytest_cache",
                "htmlcov",
            }

            # Build set of ignored directories for efficient checking
            ignored_dirs: set[Path] = set()

            # Walk the directory tree
            for item in repo_root.rglob("*"):
                # Skip .git directory
                if ".git" in item.parts:
                    continue

                # Get relative path
                rel_path = item.relative_to(repo_root)

                # Skip common build/cache directories for performance
                if any(part in skip_dirs for part in rel_path.parts):
                    continue

                # Check if any parent directory is already known to be ignored
                if not include_ignored:
                    parent_ignored = False
                    for ignored_dir in ignored_dirs:
                        try:
                            rel_path.relative_to(ignored_dir)
                            parent_ignored = True
                            break
                        except ValueError:
                            pass

                    if parent_ignored:
                        continue

                    # Check if this path is ignored by .gitignore
                    try:
                        is_ignored = self._repo.path_is_ignored(str(rel_path))
                    except Exception:
                        is_ignored = False

                    if is_ignored:
                        # If it's a directory, remember it to skip children
                        if item.is_dir():
                            ignored_dirs.add(rel_path)
                        continue

                # Include empty directories so they appear in the file tree
                if item.is_dir():
                    if not any(item.iterdir()):
                        files.append(rel_path)
                    continue

                files.append(rel_path)

            return sorted(files, key=lambda p: str(p).lower())

        except Exception as e:
            raise GitOperationError("get_repository_files", str(e))

    def is_file_ignored(self, file_path: Path) -> bool:
        """
        Check if file is ignored by .gitignore.

        Args:
            file_path: Path to check (relative to repository root)

        Returns:
            True if file is ignored

        Raises:
            GitOperationError: If operation fails
        """
        try:
            status = self._repo.status_file(str(file_path))
            return status == pygit2.GIT_STATUS_IGNORED

        except KeyError:
            # File doesn't exist in git's view, might be ignored
            return True
        except Exception as e:
            raise GitOperationError("is_file_ignored", str(e))

    def get_file_content(self, file_path: Path, ref: str = "HEAD") -> str:
        """
        Get file content from a specific commit/ref.

        Args:
            file_path: Path to file (relative to repository root)
            ref: Git ref (commit SHA, branch name, "HEAD", or "WORKDIR" for working directory)

        Returns:
            File content as string, or "<binary file>" for binary files

        Raises:
            GitOperationError: If operation fails
            FileNotFoundError: If file doesn't exist at ref
        """
        try:
            # Special case: read from working directory
            if ref == "WORKDIR":
                repo_root = Path(self._repo.workdir)
                full_path = repo_root / file_path
                if not full_path.exists():
                    raise FileNotFoundError(f"File not found: {file_path}")

                if _is_binary_file(full_path):
                    return "<binary file>"

                return full_path.read_text(encoding="utf-8")

            # Read from git object
            commit = self._repo.revparse_single(ref)
            tree = commit.tree

            # Navigate to file in tree
            try:
                entry = tree[_normalize_path_for_git(file_path)]
                blob = self._repo[entry.id]

                if blob.is_binary:
                    return "<binary file>"

                return blob.data.decode("utf-8")

            except KeyError:
                raise FileNotFoundError(f"File not found in {ref}: {file_path}")

        except FileNotFoundError:
            raise
        except Exception as e:
            raise GitOperationError("get_file_content", str(e))

    def get_file_content_at_head(self, file_path: Path) -> str:
        """
        Get file content from HEAD commit.

        Args:
            file_path: Path to file (relative to repository root)

        Returns:
            File content as string

        Raises:
            GitOperationError: If operation fails
            FileNotFoundError: If file doesn't exist at HEAD
        """
        return self.get_file_content(file_path, "HEAD")

    def get_file_content_staged(self, file_path: Path) -> str:
        """
        Get file content from staging area (index).

        Args:
            file_path: Path to file (relative to repository root)

        Returns:
            File content as string

        Raises:
            GitOperationError: If operation fails
            FileNotFoundError: If file is not staged
        """
        try:
            index = self._repo.index
            index.read()

            try:
                entry = index[str(file_path)]
            except KeyError:
                raise FileNotFoundError(f"File not staged: {file_path}")

            blob = self._repo.get(entry.id)
            if blob is None:
                raise FileNotFoundError(f"Blob not found for staged file: {file_path}")

            if blob.is_binary:
                return "<binary file>"

            return blob.data.decode("utf-8")

        except FileNotFoundError:
            raise
        except Exception as e:
            raise GitOperationError("get_file_content_staged", str(e))

    def get_file_content_at_branch(self, file_path: Path, branch_name: str) -> str:
        """
        Get file content from tip of a branch.

        Args:
            file_path: Path to file (relative to repository root)
            branch_name: Name of the branch

        Returns:
            File content as string

        Raises:
            BranchNotFoundError: If branch doesn't exist
            GitOperationError: If operation fails
            FileNotFoundError: If file doesn't exist in branch
        """
        # Check if branch exists (check both local and remote branches)
        branch_exists = branch_name in self._repo.branches.local or (
            "/" in branch_name and branch_name in self._repo.branches.remote
        )
        if not branch_exists:
            raise BranchNotFoundError(branch_name)

        return self.get_file_content(file_path, branch_name)

    def get_file_content_at_commit(self, file_path: Path, commit_sha: str) -> str:
        """
        Get file content from a specific commit.

        Args:
            file_path: Path to file (relative to repository root)
            commit_sha: Full or short commit SHA

        Returns:
            File content as string

        Raises:
            GitOperationError: If operation fails or commit not found
            FileNotFoundError: If file doesn't exist in commit
        """
        return self.get_file_content(file_path, commit_sha)

    def get_file_content_working(self, file_path: Path) -> str:
        """
        Get file content from working directory.

        Args:
            file_path: Path to file (relative to repository root)

        Returns:
            File content as string

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        return self.get_file_content(file_path, "WORKDIR")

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
        """
        Get commits that modified a specific file.

        Args:
            file_path: Path to file (relative to repository root)
            limit: Maximum number of commits to return
            follow_renames: If True, track file across renames
            since: Only commits after this date (inclusive)
            until: Only commits before this date (inclusive)
            author: Filter by author name (case-insensitive substring match)
            message_filter: Filter by commit message (case-insensitive substring match)

        Returns:
            List of Commit objects that touched the file

        Raises:
            GitOperationError: If operation fails
        """
        try:
            commits = []
            count = 0
            current_path = file_path

            for commit in self._repo.walk(self._repo.head.target, pygit2.GIT_SORT_TIME):
                if count >= limit:
                    break

                # Apply date filters
                commit_time = datetime.fromtimestamp(commit.commit_time, tz=timezone.utc)
                if since and commit_time < since:
                    continue
                if until and commit_time > until:
                    continue

                # Apply author filter
                if author and author.lower() not in commit.author.name.lower():
                    continue

                # Apply message filter
                if message_filter and message_filter.lower() not in commit.message.lower():
                    continue

                # Check if this commit modified the file
                result = self._commit_touches_file(commit, current_path, follow_renames)
                if result:
                    commits.append(self._wrapper._commit_to_model(commit))
                    count += 1

                    # If following renames and file was renamed, track the old name
                    if follow_renames and isinstance(result, str):
                        current_path = Path(result)

            return commits

        except Exception as e:
            raise GitOperationError("get_file_history", str(e))

    def _commit_touches_file(
        self, commit: pygit2.Commit, file_path: Path, follow_renames: bool = False
    ) -> bool | str:
        """
        Check if a commit modified a specific file.

        Args:
            commit: The commit to check
            file_path: Path to the file
            follow_renames: If True, detect renames and return old path

        Returns:
            - False if file not touched
            - True if file was touched (not renamed)
            - str (old path) if file was renamed in this commit
        """
        try:
            file_str = _normalize_path_for_git(file_path)
            if file_str.startswith("/"):
                repo_path = _normalize_path_for_git(self._repo.workdir).rstrip("/")
                if file_str.startswith(repo_path):
                    file_str = file_str[len(repo_path) :].lstrip("/")

            # For root commit, check if file exists
            if not commit.parents:
                try:
                    commit.tree[file_str]
                    return True
                except KeyError:
                    return False

            # Compare with first parent
            parent = commit.parents[0]

            # Enable rename detection if follow_renames is True
            if follow_renames:
                diff = self._repo.diff(parent, commit, flags=pygit2.GIT_DIFF_INCLUDE_TYPECHANGE)
                diff.find_similar(flags=pygit2.GIT_DIFF_FIND_RENAMES)
            else:
                diff = self._repo.diff(parent, commit)

            for patch in diff:
                delta = patch.delta

                # Check if file matches new path
                if delta.new_file.path == file_str:
                    # If it's a rename, return the old path for tracking
                    if follow_renames and delta.status == pygit2.GIT_DELTA_RENAMED:
                        return delta.old_file.path
                    return True

                # Check if file matches old path (for deletions or renames)
                if delta.old_file.path == file_str:
                    return True

            return False

        except Exception:
            return False

    def is_file_staged(self, file_path: Path) -> bool:
        """
        Check if a file is staged (in the index with changes).

        Args:
            file_path: Path to file (relative to repository root)

        Returns:
            True if the file has staged changes
        """
        try:
            status = self._repo.status()
            file_str = str(file_path)

            if file_str in status:
                flags = status[file_str]
                staged_flags = (
                    pygit2.GIT_STATUS_INDEX_NEW
                    | pygit2.GIT_STATUS_INDEX_MODIFIED
                    | pygit2.GIT_STATUS_INDEX_DELETED
                    | pygit2.GIT_STATUS_INDEX_RENAMED
                    | pygit2.GIT_STATUS_INDEX_TYPECHANGE
                )
                return bool(flags & staged_flags)

            return False

        except Exception:
            return False

    def restore_file_to_commit(self, commit_sha: str, file_path: Path, stage: bool = True) -> None:
        """
        Restore a file to its state at a specific commit.

        Args:
            commit_sha: Commit SHA to restore from
            file_path: Path to file (relative to repository root)
            stage: If True, stage the restored file (default: True)

        Raises:
            GitOperationError: If operation fails or file not found in commit
        """
        try:
            # Look up the commit
            try:
                obj = self._repo.revparse_single(commit_sha)
                commit = obj.peel(pygit2.Commit) if hasattr(obj, "peel") else obj
            except KeyError:
                raise GitOperationError("restore_file_to_commit", f"Commit not found: {commit_sha}")

            file_str = _normalize_path_for_git(file_path)

            # Get file content from commit
            try:
                blob = commit.tree[file_str]
                content = self._repo[blob.id].data
            except KeyError:
                raise GitOperationError(
                    "restore_file_to_commit", f"File '{file_path}' not found in commit {commit_sha}"
                )

            # Write content to working directory
            full_path = Path(self._repo.workdir) / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)

            # Handle binary vs text files
            if isinstance(content, bytes):
                full_path.write_bytes(content)
            else:
                full_path.write_text(content, encoding="utf-8")

            # Stage the file if requested
            if stage:
                self._repo.index.read()
                self._repo.index.add(file_str)
                self._repo.index.write()

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("restore_file_to_commit", str(e))
