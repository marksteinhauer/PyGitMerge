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
Fixed-Width Format Detection.

Detects column boundaries in fixed-width formatted lines by analyzing
whitespace patterns across multiple line versions.
"""

import re


def detect_fixed_width_columns(
    ours: str, theirs: str, base: str | None = None
) -> tuple[list[int], float]:
    """
    Auto-detect column widths by finding common whitespace boundaries.

    Analyzes all provided lines to find consistent column boundaries,
    looking for positions where 2+ consecutive spaces appear in all lines.

    Args:
        ours: Line from "ours" version
        theirs: Line from "theirs" version
        base: Optional line from "base" version

    Returns:
        Tuple of (column_widths, confidence_score)
        - column_widths: List of integer widths for each column
        - confidence: 0.0-1.0 score indicating detection reliability

    Example:
        >>> ours =   "John Doe    25  New York     50000"
        >>> theirs = "Jane Smith  30  Los Angeles  60000"
        >>> widths, conf = detect_fixed_width_columns(ours, theirs)
        >>> widths
        [12, 4, 13, 5]
        >>> conf > 0.8
        True
    """
    lines = [ours, theirs]
    if base:
        lines.append(base)

    # Strategy: Find positions where multi-space runs end (column boundaries)
    # These mark the START of the next column
    all_boundaries = []

    for line in lines:
        boundaries = {0}  # Start of line is always a boundary

        # Find positions where 2+ consecutive spaces END
        # This marks where the next column starts
        for match in re.finditer(r"  +", line):
            # Add the position AFTER the spaces (start of next column)
            boundaries.add(match.end())

        # End of line is always a boundary
        boundaries.add(len(line))

        all_boundaries.append(boundaries)

    # Find COMMON boundaries (appear in ALL lines)
    if not all_boundaries:
        return [], 0.0

    common = set.intersection(*all_boundaries)
    if len(common) < 2:
        # Need at least start and end to have any columns
        return [], 0.0

    positions = sorted(common)

    # Calculate widths from positions
    widths = [positions[i + 1] - positions[i] for i in range(len(positions) - 1)]

    # Filter out zero-width or very small columns (noise)
    widths = [w for w in widths if w >= 2]

    if not widths:
        return [], 0.0

    # Calculate confidence
    # Higher confidence if:
    # 1. More common boundaries found (more consistent structure)
    # 2. Boundaries are evenly distributed (not clustered)
    # 3. Similar column widths (homogeneous)

    # Factor 1: Boundary consistency
    avg_boundaries_per_line = sum(len(b) for b in all_boundaries) / len(all_boundaries)
    consistency_score = len(common) / avg_boundaries_per_line if avg_boundaries_per_line > 0 else 0

    # Factor 2: Column count (more columns = more evidence)
    column_count_score = min(1.0, len(widths) / 5.0)  # Cap at 5 columns

    # Factor 3: At least 2 columns required for fixed-width
    if len(widths) < 2:
        return widths, 0.0

    # Combined confidence
    confidence = consistency_score * 0.6 + column_count_score * 0.4
    confidence = min(1.0, max(0.0, confidence))

    return widths, round(confidence, 2)


def detect_padding_direction(line: str, widths: list[int]) -> list[str]:
    """
    Detect if each column is left- or right-padded in the original line.

    Analyzes whitespace at column boundaries to determine alignment:
    - Left padding (right-aligned): Common for numbers, IDs
    - Right padding (left-aligned): Common for text, names

    Args:
        line: Original line to analyze
        widths: Column widths

    Returns:
        List of padding directions, one per column ('left' or 'right')

    Example:
        >>> line = "John Doe    25  New York     50000"
        >>> widths = [12, 4, 13, 5]
        >>> detect_padding_direction(line, widths)
        ['right', 'left', 'right', 'left']  # Name/City left-aligned, Age/Salary right-aligned
    """
    directions = []
    pos = 0

    for width in widths:
        if pos >= len(line):
            # Past end of line, default to right padding for all remaining
            directions.append("right")
            pos += width
            continue

        # Extract column (might be shorter than expected if line is short)
        if pos + width > len(line):
            column = line[pos:]  # Take what's left
        else:
            column = line[pos : pos + width]

        # Analyze leading and trailing whitespace
        stripped = column.strip()

        if not stripped:
            # Empty column, default to right padding
            directions.append("right")
        else:
            # Check if content is numeric (common indicator of right-alignment)
            is_numeric = stripped.replace(".", "").replace(",", "").replace("-", "").isdigit()

            # Count leading and trailing spaces
            leading_spaces = len(column) - len(column.lstrip())
            trailing_spaces = len(column) - len(column.rstrip())

            # Decision logic:
            # 1. Numeric content is USUALLY right-aligned (left-padded)
            # 2. If clearly more leading spaces → right-aligned
            # 3. If clearly more trailing spaces → left-aligned
            # 4. Default to right padding (left-aligned) for text

            if is_numeric:
                # Numeric content: prefer right-alignment (left padding)
                # UNLESS there's significantly more trailing spaces (unusual but possible)
                if trailing_spaces > leading_spaces + 2:
                    directions.append("right")  # Unusually left-aligned number
                else:
                    directions.append("left")  # Normal right-aligned number
            elif leading_spaces > trailing_spaces:
                directions.append("left")  # Right-aligned text content
            else:
                directions.append("right")  # Left-aligned text content (default)

        pos += width

    return directions


def is_fixed_width_likely(
    ours: str, theirs: str, base: str | None = None, min_confidence: float = 0.6
) -> bool:
    """
    Quick check if lines are likely in fixed-width format.

    Args:
        ours: Line from "ours" version
        theirs: Line from "theirs" version
        base: Optional line from "base" version
        min_confidence: Minimum confidence threshold (default 0.6)

    Returns:
        True if fixed-width format is detected with sufficient confidence
    """
    widths, confidence = detect_fixed_width_columns(ours, theirs, base)
    return len(widths) >= 2 and confidence >= min_confidence
