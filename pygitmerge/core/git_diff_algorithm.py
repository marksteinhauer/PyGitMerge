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
Git-based diff algorithm support.

This module provides functions to compute diffs using Git's various algorithms
(myers, patience, histogram) instead of Python's difflib.
"""

import logging
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Literal

from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

_log = logging.getLogger(__name__)

DiffAlgorithm = Literal["myers", "patience", "histogram"]


def compute_diff_opcodes(
    left_lines: list[str], right_lines: list[str], algorithm: DiffAlgorithm = "myers"
) -> list[tuple[str, int, int, int, int]]:
    """
    Compute diff opcodes using Git's diff algorithms.

    Returns opcodes in the same format as difflib.SequenceMatcher.get_opcodes():
    List of tuples: (tag, i1, i2, j1, j2) where:
    - tag: 'equal', 'delete', 'insert', 'replace'
    - i1, i2: start and end indices in left_lines
    - j1, j2: start and end indices in right_lines

    Args:
        left_lines: Lines from the left/first version
        right_lines: Lines from the right/second version
        algorithm: Diff algorithm to use ('myers', 'patience', or 'histogram')

    Returns:
        List of diff opcodes
    """
    _log.debug(
        f"compute_diff_opcodes: algorithm={algorithm}, left={len(left_lines)}, right={len(right_lines)}"
    )

    # Create temporary files - must close them before git can read them
    left_fd, left_path = tempfile.mkstemp(suffix=".txt", text=True)
    right_fd, right_path = tempfile.mkstemp(suffix=".txt", text=True)

    try:
        # Write left content
        with open(left_fd, "w", encoding="utf-8", closefd=True) as f:
            for line in left_lines:
                f.write(line)
                f.write("\n")

        # Write right content
        with open(right_fd, "w", encoding="utf-8", closefd=True) as f:
            for line in right_lines:
                f.write(line)
                f.write("\n")
        # Run git diff with specified algorithm
        result = subprocess.run(
            [
                "git",
                "diff",
                "--no-index",
                f"--diff-algorithm={algorithm}",
                "--unified=0",  # No context lines
                "--no-color",
                left_path,
                right_path,
            ],
            capture_output=True,
            text=True,
            **get_subprocess_kwargs(),
        )

        # git diff --no-index returns exit code 1 when files differ (normal)
        if result.returncode not in (0, 1):
            _log.warning(f"git diff returned unexpected code {result.returncode}: {result.stderr}")

        # Parse unified diff output
        opcodes = _parse_unified_diff(result.stdout, len(left_lines), len(right_lines))
        _log.debug(f"  -> {len(opcodes)} opcodes")

        return opcodes

    finally:
        # Cleanup temp files
        Path(left_path).unlink(missing_ok=True)
        Path(right_path).unlink(missing_ok=True)


def _parse_unified_diff(
    diff_output: str, left_len: int, right_len: int
) -> list[tuple[str, int, int, int, int]]:
    """
    Parse unified diff output into opcodes.

    Unified diff format:
    @@ -start,count +start,count @@
    -deleted line
    +added line

    Args:
        diff_output: Output from git diff --unified=0
        left_len: Number of lines in left file
        right_len: Number of lines in right file

    Returns:
        List of opcodes (tag, i1, i2, j1, j2)
    """
    opcodes: list[tuple[str, int, int, int, int]] = []

    # Track current position in both files
    left_pos = 0
    right_pos = 0

    # Parse hunks
    hunk_pattern = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")

    lines = diff_output.splitlines()
    i = 0

    while i < len(lines):
        line = lines[i]

        # Look for hunk header
        match = hunk_pattern.match(line)
        if match:
            left_start = int(match.group(1)) - 1  # Git uses 1-indexed
            _left_count = int(match.group(2)) if match.group(2) else 1  # noqa: F841
            right_start = int(match.group(3)) - 1
            _right_count = int(match.group(4)) if match.group(4) else 1  # noqa: F841

            # Add 'equal' opcode for any lines before this hunk
            if left_start > left_pos or right_start > right_pos:
                equal_left_count = left_start - left_pos
                equal_right_count = right_start - right_pos
                if equal_left_count == equal_right_count and equal_left_count > 0:
                    opcodes.append(("equal", left_pos, left_start, right_pos, right_start))
                    left_pos = left_start
                    right_pos = right_start

            # Process hunk content
            i += 1
            deleted_count = 0
            inserted_count = 0

            while i < len(lines) and not lines[i].startswith("@@"):
                if lines[i].startswith("-"):
                    deleted_count += 1
                elif lines[i].startswith("+"):
                    inserted_count += 1
                elif lines[i].startswith("\\"):
                    # "\ No newline at end of file" - ignore
                    pass
                i += 1

            # Create opcode for this hunk
            if deleted_count > 0 and inserted_count > 0:
                # Replace operation
                opcodes.append(
                    (
                        "replace",
                        left_pos,
                        left_pos + deleted_count,
                        right_pos,
                        right_pos + inserted_count,
                    )
                )
            elif deleted_count > 0:
                # Delete operation
                opcodes.append(("delete", left_pos, left_pos + deleted_count, right_pos, right_pos))
            elif inserted_count > 0:
                # Insert operation
                opcodes.append(
                    ("insert", left_pos, left_pos, right_pos, right_pos + inserted_count)
                )

            left_pos += deleted_count
            right_pos += inserted_count
            continue

        i += 1

    # Add final 'equal' opcode for any remaining lines
    if left_pos < left_len or right_pos < right_len:
        opcodes.append(("equal", left_pos, left_len, right_pos, right_len))

    return opcodes
