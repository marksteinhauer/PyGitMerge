# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""File import operations for drag-and-drop into repository.

Provides:
- File comparison ignoring timestamps and line endings
- Recursive directory enumeration for import
- File copy with conflict detection
"""

from __future__ import annotations

import filecmp
import logging
import shutil
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ImportFileEntry:
    """Information about a single file to import."""

    source_path: Path
    relative_dest: Path
    exists_at_dest: bool
    is_identical: bool
    is_dir: bool


def files_are_identical(source: Path, dest: Path) -> bool:
    """Compare two files ignoring timestamps and line endings.

    First tries exact byte comparison (fast path). If sizes differ,
    falls back to line-ending-normalized comparison (CRLF vs LF).

    Args:
        source: Path to source file
        dest: Path to destination file

    Returns:
        True if files have identical content (ignoring timestamps and line endings)
    """
    if not source.is_file() or not dest.is_file():
        return False

    # Fast path: exact byte comparison (ignores timestamps via shallow=False)
    if source.stat().st_size == dest.stat().st_size:
        if filecmp.cmp(source, dest, shallow=False):
            return True

    # Slow path: normalize line endings and compare
    try:
        source_bytes = source.read_bytes()
        dest_bytes = dest.read_bytes()
        return source_bytes.replace(b"\r\n", b"\n") == dest_bytes.replace(b"\r\n", b"\n")
    except (OSError, MemoryError):
        return False


def enumerate_import_files(
    source_paths: list[Path],
    target_dir: Path,
    repo_root: Path,
) -> list[ImportFileEntry]:
    """Enumerate all files that would be copied during an import.

    Recursively expands directories. For each file, determines whether it
    already exists at the destination and whether it's identical.

    Args:
        source_paths: Absolute source paths (files and/or directories)
        target_dir: Relative target directory within the repository
        repo_root: Absolute path to repository root

    Returns:
        List of ImportFileEntry objects describing each file
    """
    entries: list[ImportFileEntry] = []

    for source_path in source_paths:
        if source_path.is_file():
            _add_file_entry(source_path, target_dir / source_path.name, repo_root, entries)
        elif source_path.is_dir():
            _enumerate_directory(source_path, source_path.parent, target_dir, repo_root, entries)

    return entries


def copy_import_files(
    files: list[ImportFileEntry],
    repo_root: Path,
    progress_callback: callable | None = None,
) -> tuple[int, list[tuple[Path, str]]]:
    """Copy files into the repository.

    Args:
        files: ImportFileEntry objects to copy (only non-dir entries are copied)
        repo_root: Absolute repository root path
        progress_callback: Optional callback(current, total) for progress

    Returns:
        Tuple of (success_count, list of (relative_dest, error_message) for failures)
    """
    copyable = [f for f in files if not f.is_dir]
    total = len(copyable)
    success_count = 0
    failures: list[tuple[Path, str]] = []

    for i, entry in enumerate(copyable):
        abs_dest = repo_root / entry.relative_dest
        try:
            abs_dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(entry.source_path, abs_dest)
            success_count += 1
        except Exception as e:
            failures.append((entry.relative_dest, str(e)))
            logger.error("Failed to copy %s -> %s: %s", entry.source_path, abs_dest, e)

        if progress_callback:
            progress_callback(i + 1, total)

    return success_count, failures


def _add_file_entry(
    source_path: Path,
    relative_dest: Path,
    repo_root: Path,
    entries: list[ImportFileEntry],
) -> None:
    """Add a single file entry with existence and identity checks."""
    abs_dest = repo_root / relative_dest
    exists = abs_dest.exists()
    identical = files_are_identical(source_path, abs_dest) if exists else False

    entries.append(
        ImportFileEntry(
            source_path=source_path,
            relative_dest=relative_dest,
            exists_at_dest=exists,
            is_identical=identical,
            is_dir=False,
        )
    )


def _enumerate_directory(
    source_dir: Path,
    source_root: Path,
    target_dir: Path,
    repo_root: Path,
    entries: list[ImportFileEntry],
) -> None:
    """Recursively enumerate files in a directory for import."""
    try:
        for child in sorted(source_dir.iterdir()):
            relative_within_source = child.relative_to(source_root)
            relative_dest = target_dir / relative_within_source

            if child.is_file():
                _add_file_entry(child, relative_dest, repo_root, entries)
            elif child.is_dir():
                _enumerate_directory(child, source_root, target_dir, repo_root, entries)
    except PermissionError as e:
        logger.warning("Cannot access directory %s: %s", source_dir, e)
