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
Directory comparison functionality.

Provides recursive directory scanning and file comparison to identify:
- Identical files
- Modified files
- Files only in left directory
- Files only in right directory
"""

import hashlib
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class FileStatus(Enum):
    """File comparison status."""

    IDENTICAL = "identical"
    MODIFIED = "modified"
    TIMESTAMP_ONLY_CHANGE = "timestamp_only_change"  # Content identical, timestamps differ
    ONLY_LEFT = "only_left"
    ONLY_RIGHT = "only_right"


@dataclass
class FileComparisonResult:
    """Result of comparing a single file."""

    relative_path: str
    status: FileStatus
    left_path: Path | None
    right_path: Path | None
    left_size: int | None = None
    right_size: int | None = None


@dataclass
class DirectoryComparisonResult:
    """Result of comparing two directories."""

    left_dir: Path
    right_dir: Path
    files: list[FileComparisonResult]

    @property
    def identical_count(self) -> int:
        """Count of identical files."""
        return sum(1 for f in self.files if f.status == FileStatus.IDENTICAL)

    @property
    def modified_count(self) -> int:
        """Count of modified files."""
        return sum(1 for f in self.files if f.status == FileStatus.MODIFIED)

    @property
    def timestamp_only_count(self) -> int:
        """Count of timestamp-only changes."""
        return sum(1 for f in self.files if f.status == FileStatus.TIMESTAMP_ONLY_CHANGE)

    @property
    def only_left_count(self) -> int:
        """Count of files only in left directory."""
        return sum(1 for f in self.files if f.status == FileStatus.ONLY_LEFT)

    @property
    def only_right_count(self) -> int:
        """Count of files only in right directory."""
        return sum(1 for f in self.files if f.status == FileStatus.ONLY_RIGHT)


def _compute_file_hash(file_path: Path) -> str:
    """
    Compute SHA256 hash of a file.

    Args:
        file_path: Path to file

    Returns:
        Hex digest of file hash
    """
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        # Read in chunks for memory efficiency
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def _scan_directory(directory: Path) -> dict[str, Path]:
    """
    Recursively scan directory and return all files.

    Args:
        directory: Directory to scan

    Returns:
        Dict mapping relative paths to absolute paths
    """
    files = {}
    for item in directory.rglob("*"):
        if item.is_file():
            relative_path = item.relative_to(directory)
            files[str(relative_path)] = item
    return files


def compare_directories(
    left_dir: Path | str,
    right_dir: Path | str,
    ignore_patterns: list[str] | None = None,
) -> DirectoryComparisonResult:
    """
    Compare two directories recursively.

    Args:
        left_dir: Left directory path
        right_dir: Right directory path
        ignore_patterns: Optional list of glob patterns to ignore (e.g., "*.pyc", ".git")

    Returns:
        DirectoryComparisonResult with all file comparisons
    """
    left_dir = Path(left_dir)
    right_dir = Path(right_dir)

    if not left_dir.exists():
        raise ValueError(f"Left directory does not exist: {left_dir}")
    if not right_dir.exists():
        raise ValueError(f"Right directory does not exist: {right_dir}")
    if not left_dir.is_dir():
        raise ValueError(f"Left path is not a directory: {left_dir}")
    if not right_dir.is_dir():
        raise ValueError(f"Right path is not a directory: {right_dir}")

    # Scan both directories
    left_files = _scan_directory(left_dir)
    right_files = _scan_directory(right_dir)

    # Apply ignore patterns if provided
    if ignore_patterns:
        from fnmatch import fnmatch

        left_files = {
            rel_path: abs_path
            for rel_path, abs_path in left_files.items()
            if not any(fnmatch(rel_path, pattern) for pattern in ignore_patterns)
        }
        right_files = {
            rel_path: abs_path
            for rel_path, abs_path in right_files.items()
            if not any(fnmatch(rel_path, pattern) for pattern in ignore_patterns)
        }

    # Get all unique file paths
    all_paths = set(left_files.keys()) | set(right_files.keys())

    results = []
    for rel_path in sorted(all_paths):
        left_path = left_files.get(rel_path)
        right_path = right_files.get(rel_path)

        if left_path and right_path:
            # File exists in both directories - compare
            try:
                left_size = left_path.stat().st_size
                right_size = right_path.stat().st_size

                # Quick size check first
                if left_size != right_size:
                    status = FileStatus.MODIFIED
                else:
                    # Same size - compute hashes to verify
                    left_hash = _compute_file_hash(left_path)
                    right_hash = _compute_file_hash(right_path)
                    status = (
                        FileStatus.IDENTICAL if left_hash == right_hash else FileStatus.MODIFIED
                    )

                results.append(
                    FileComparisonResult(
                        relative_path=rel_path,
                        status=status,
                        left_path=left_path,
                        right_path=right_path,
                        left_size=left_size,
                        right_size=right_size,
                    )
                )
            except Exception:
                # If we can't read the file, mark as modified
                results.append(
                    FileComparisonResult(
                        relative_path=rel_path,
                        status=FileStatus.MODIFIED,
                        left_path=left_path,
                        right_path=right_path,
                    )
                )

        elif left_path:
            # File only in left directory
            left_size = left_path.stat().st_size if left_path.exists() else None
            results.append(
                FileComparisonResult(
                    relative_path=rel_path,
                    status=FileStatus.ONLY_LEFT,
                    left_path=left_path,
                    right_path=None,
                    left_size=left_size,
                    right_size=None,
                )
            )

        else:
            # File only in right directory
            right_size = right_path.stat().st_size if right_path.exists() else None
            results.append(
                FileComparisonResult(
                    relative_path=rel_path,
                    status=FileStatus.ONLY_RIGHT,
                    left_path=None,
                    right_path=right_path,
                    left_size=None,
                    right_size=right_size,
                )
            )

    return DirectoryComparisonResult(left_dir=left_dir, right_dir=right_dir, files=results)


def get_directory_tree_structure(comparison: DirectoryComparisonResult) -> dict:
    """
    Convert flat file list to hierarchical tree structure.

    Args:
        comparison: DirectoryComparisonResult

    Returns:
        Nested dict representing directory tree with file statuses
    """
    tree = {}

    for file_result in comparison.files:
        parts = Path(file_result.relative_path).parts
        current = tree

        # Build nested structure
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                # Leaf node (file)
                current[part] = {
                    "_type": "file",
                    "_status": file_result.status,
                    "_result": file_result,
                }
            else:
                # Directory node
                if part not in current:
                    current[part] = {"_type": "directory"}
                current = current[part]

    return tree
