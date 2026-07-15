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
Diff alignment module for synchronized multi-panel views.

Creates aligned views where corresponding lines appear on the same
display row across all panels, with phantom (padding) lines inserted
where content exists in one panel but not others.

This enables WinMerge-style synchronized line numbers in the merge editor.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from typing import Literal

from pygitmerge.core.git_diff_algorithm import compute_diff_opcodes

# Module-level logger
_log = logging.getLogger("pygitmerge.merge_editor.diff_alignment")

DiffAlgorithm = Literal["myers", "patience", "histogram"]


@dataclass
class AlignedLine:
    """Represents one line in the aligned view."""

    display_row: int  # Row in the visual display (0-indexed)
    content: str  # Actual text content (empty string for phantom)
    is_phantom: bool  # True if this is a padding line
    real_line_number: int  # Original line number (0-indexed), -1 for phantom
    diff_type: str  # "equal", "added", "deleted", "changed", "phantom"


@dataclass
class AlignedView:
    """Complete aligned view for one panel."""

    lines: list[AlignedLine] = field(default_factory=list)

    def get_display_text(self) -> str:
        """Get text with phantom lines inserted (empty lines for phantoms)."""
        return "\n".join(line.content for line in self.lines)

    def get_line_number_map(self) -> dict[int, int]:
        """
        Map display row -> real line number.

        Returns -1 for phantom lines (no real line number).
        """
        return {line.display_row: line.real_line_number for line in self.lines}

    def get_phantom_rows(self) -> list[int]:
        """Get list of display rows that are phantom lines."""
        return [line.display_row for line in self.lines if line.is_phantom]

    def get_diff_type_map(self) -> dict[int, str]:
        """Map display row -> diff type for highlighting."""
        return {line.display_row: line.diff_type for line in self.lines}

    def __len__(self) -> int:
        return len(self.lines)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _get_opcodes(
    left_lines: list[str],
    right_lines: list[str],
    algorithm: DiffAlgorithm,
) -> list[tuple]:
    """Compute diff opcodes using the selected algorithm."""
    if algorithm in ("patience", "histogram"):
        return compute_diff_opcodes(left_lines, right_lines, algorithm)
    matcher = SequenceMatcher(None, left_lines, right_lines, autojunk=False)
    return list(matcher.get_opcodes())


def _build_line_mapping(
    opcodes: list[tuple],
    source_lines: list[str],
) -> tuple[dict[int, int], list[tuple[int, int, int]]]:
    """
    Build result-to-source mapping and source-only line ranges from opcodes.

    Args:
        opcodes: Diff opcodes (source vs result).
        source_lines: The source side lines (incoming or current).

    Returns:
        (result_to_source, source_only) where:
        - result_to_source maps result line index -> source line index
        - source_only is a list of (start, end, after_result_line) for lines
          that exist only in source (deleted from result)
    """
    result_to_source: dict[int, int] = {}
    source_only: list[tuple[int, int, int]] = []

    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "equal":
            for i, j in zip(range(i1, i2), range(j1, j2), strict=False):
                result_to_source[j] = i
        elif tag == "replace":
            for offset, j in enumerate(range(j1, j2)):
                if offset < (i2 - i1):
                    result_to_source[j] = i1 + offset
            if (i2 - i1) > (j2 - j1):
                extra_start = i1 + (j2 - j1)
                after_result = j2 - 1 if j2 > 0 else -1
                source_only.append((extra_start, i2, after_result))
        elif tag == "delete":
            after_result = j1 - 1 if j1 > 0 else -1
            source_only.append((i1, i2, after_result))
        # "insert" => result lines not in source, no mapping needed

    return result_to_source, source_only


# ---------------------------------------------------------------------------
# Two-way alignment
# ---------------------------------------------------------------------------


def create_two_way_alignment(
    left_lines: list[str],
    right_lines: list[str],
    algorithm: DiffAlgorithm = "myers",
) -> tuple[AlignedView, AlignedView]:
    """
    Create aligned views for a two-panel diff.

    Args:
        left_lines: Lines from the left panel (e.g., incoming version)
        right_lines: Lines from the right panel (e.g., current version)
        algorithm: Diff algorithm to use ('myers', 'patience', or 'histogram')

    Returns:
        Tuple of (left_aligned_view, right_aligned_view) where both views
        have the same number of lines, with phantoms inserted as needed.
    """
    opcodes = _get_opcodes(left_lines, right_lines, algorithm)

    left_aligned: list[AlignedLine] = []
    right_aligned: list[AlignedLine] = []
    display_row = 0

    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "equal":
            # Both sides have same content - no phantoms needed
            for i, j in zip(range(i1, i2), range(j1, j2), strict=False):
                left_aligned.append(
                    AlignedLine(
                        display_row=display_row,
                        content=left_lines[i],
                        is_phantom=False,
                        real_line_number=i,
                        diff_type="equal",
                    )
                )
                right_aligned.append(
                    AlignedLine(
                        display_row=display_row,
                        content=right_lines[j],
                        is_phantom=False,
                        real_line_number=j,
                        diff_type="equal",
                    )
                )
                display_row += 1

        elif tag == "replace":
            # Changed lines - show both sides, pad shorter side with phantoms
            left_count = i2 - i1
            right_count = j2 - j1
            max_count = max(left_count, right_count)

            for k in range(max_count):
                # Left side
                if k < left_count:
                    left_aligned.append(
                        AlignedLine(
                            display_row=display_row,
                            content=left_lines[i1 + k],
                            is_phantom=False,
                            real_line_number=i1 + k,
                            diff_type="changed",
                        )
                    )
                else:
                    left_aligned.append(
                        AlignedLine(
                            display_row=display_row,
                            content="",
                            is_phantom=True,
                            real_line_number=-1,
                            diff_type="phantom",
                        )
                    )

                # Right side
                if k < right_count:
                    right_aligned.append(
                        AlignedLine(
                            display_row=display_row,
                            content=right_lines[j1 + k],
                            is_phantom=False,
                            real_line_number=j1 + k,
                            diff_type="changed",
                        )
                    )
                else:
                    right_aligned.append(
                        AlignedLine(
                            display_row=display_row,
                            content="",
                            is_phantom=True,
                            real_line_number=-1,
                            diff_type="phantom",
                        )
                    )
                display_row += 1

        elif tag == "delete":
            # Lines only in left - add phantoms on right
            for i in range(i1, i2):
                left_aligned.append(
                    AlignedLine(
                        display_row=display_row,
                        content=left_lines[i],
                        is_phantom=False,
                        real_line_number=i,
                        diff_type="deleted",
                    )
                )
                right_aligned.append(
                    AlignedLine(
                        display_row=display_row,
                        content="",
                        is_phantom=True,
                        real_line_number=-1,
                        diff_type="phantom",
                    )
                )
                display_row += 1

        elif tag == "insert":
            # Lines only in right - add phantoms on left
            for j in range(j1, j2):
                left_aligned.append(
                    AlignedLine(
                        display_row=display_row,
                        content="",
                        is_phantom=True,
                        real_line_number=-1,
                        diff_type="phantom",
                    )
                )
                right_aligned.append(
                    AlignedLine(
                        display_row=display_row,
                        content=right_lines[j],
                        is_phantom=False,
                        real_line_number=j,
                        diff_type="added",
                    )
                )
                display_row += 1

    return AlignedView(left_aligned), AlignedView(right_aligned)


# ---------------------------------------------------------------------------
# Three-way alignment builder
# ---------------------------------------------------------------------------


class _ThreeWayAlignmentBuilder:
    """Builds aligned views for three-panel merge view.

    Encapsulates the state and logic for walking result lines and
    emitting aligned rows with phantom padding.
    """

    def __init__(
        self,
        incoming_lines: list[str],
        result_lines: list[str],
        current_lines: list[str],
        result_to_incoming: dict[int, int],
        result_to_current: dict[int, int],
        incoming_only: list[tuple[int, int, int]],
        current_only: list[tuple[int, int, int]],
    ):
        self._incoming_lines = incoming_lines
        self._result_lines = result_lines
        self._current_lines = current_lines
        self._result_to_incoming = result_to_incoming
        self._result_to_current = result_to_current
        self._incoming_only = sorted(incoming_only, key=lambda x: x[2])
        self._current_only = sorted(current_only, key=lambda x: x[2])

        self._incoming_aligned: list[AlignedLine] = []
        self._result_aligned: list[AlignedLine] = []
        self._current_aligned: list[AlignedLine] = []
        self._display_row = 0
        self._inc_only_idx = 0
        self._cur_only_idx = 0

    def _add_row(
        self,
        inc_line: int | None,
        inc_content: str,
        res_line: int | None,
        res_content: str,
        cur_line: int | None,
        cur_content: str,
        diff_type_inc: str,
        diff_type_res: str,
        diff_type_cur: str,
    ) -> None:
        """Append one aligned row to all three panels."""
        row = self._display_row
        self._incoming_aligned.append(
            AlignedLine(
                display_row=row,
                content=inc_content,
                is_phantom=inc_line is None,
                real_line_number=inc_line if inc_line is not None else -1,
                diff_type=diff_type_inc,
            )
        )
        self._result_aligned.append(
            AlignedLine(
                display_row=row,
                content=res_content,
                is_phantom=res_line is None,
                real_line_number=res_line if res_line is not None else -1,
                diff_type=diff_type_res,
            )
        )
        self._current_aligned.append(
            AlignedLine(
                display_row=row,
                content=cur_content,
                is_phantom=cur_line is None,
                real_line_number=cur_line if cur_line is not None else -1,
                diff_type=diff_type_cur,
            )
        )
        self._display_row += 1

    def _insert_incoming_only_before(self, res_line: int) -> set[int]:
        """Insert incoming-only lines before a result line, pairing with current-only if possible."""
        consumed_current_only: set[int] = set()

        while self._inc_only_idx < len(self._incoming_only):
            i_start, i_end, after_res = self._incoming_only[self._inc_only_idx]
            if after_res >= res_line:
                break

            for i in range(i_start, i_end):
                cur_content = ""
                cur_line_num = None
                cur_diff = "phantom"

                if self._cur_only_idx < len(self._current_only):
                    c_start, c_end, c_after = self._current_only[self._cur_only_idx]
                    if c_after == after_res and (c_start + (i - i_start)) < c_end:
                        cur_idx = c_start + (i - i_start)
                        cur_content = self._current_lines[cur_idx]
                        cur_line_num = cur_idx
                        cur_diff = "deleted"
                        if cur_idx == c_end - 1:
                            consumed_current_only.add(self._cur_only_idx)

                self._add_row(
                    inc_line=i,
                    inc_content=self._incoming_lines[i],
                    res_line=None,
                    res_content="",
                    cur_line=cur_line_num,
                    cur_content=cur_content,
                    diff_type_inc="deleted",
                    diff_type_res="phantom",
                    diff_type_cur=cur_diff,
                )
            self._inc_only_idx += 1

        return consumed_current_only

    def _insert_current_only_before(self, res_line: int, consumed: set[int]) -> None:
        """Insert current-only lines before a result line, skipping consumed entries."""
        while self._cur_only_idx in consumed:
            self._cur_only_idx += 1

        while self._cur_only_idx < len(self._current_only):
            c_start, c_end, after_res = self._current_only[self._cur_only_idx]
            if after_res >= res_line:
                break

            for c in range(c_start, c_end):
                self._add_row(
                    inc_line=None,
                    inc_content="",
                    res_line=None,
                    res_content="",
                    cur_line=c,
                    cur_content=self._current_lines[c],
                    diff_type_inc="phantom",
                    diff_type_res="phantom",
                    diff_type_cur="deleted",
                )
            self._cur_only_idx += 1

    def _add_result_line(self, res_line: int) -> None:
        """Add a result line with its corresponding incoming/current content."""
        inc_line_num = self._result_to_incoming.get(res_line)
        cur_line_num = self._result_to_current.get(res_line)

        inc_content = self._incoming_lines[inc_line_num] if inc_line_num is not None else ""
        cur_content = self._current_lines[cur_line_num] if cur_line_num is not None else ""
        res_content = self._result_lines[res_line]

        if inc_line_num is not None and cur_line_num is not None:
            self._add_result_line_all_three(
                res_line, inc_line_num, cur_line_num, inc_content, res_content, cur_content
            )
        elif inc_line_num is not None:
            self._add_row(
                inc_line=inc_line_num,
                inc_content=inc_content,
                res_line=res_line,
                res_content=res_content,
                cur_line=None,
                cur_content="",
                diff_type_inc="equal" if inc_content == res_content else "changed",
                diff_type_res="added",
                diff_type_cur="phantom",
            )
        elif cur_line_num is not None:
            self._add_row(
                inc_line=None,
                inc_content="",
                res_line=res_line,
                res_content=res_content,
                cur_line=cur_line_num,
                cur_content=cur_content,
                diff_type_inc="phantom",
                diff_type_res="added",
                diff_type_cur="equal" if cur_content == res_content else "changed",
            )
        else:
            self._add_row(
                inc_line=None,
                inc_content="",
                res_line=res_line,
                res_content=res_content,
                cur_line=None,
                cur_content="",
                diff_type_inc="phantom",
                diff_type_res="added",
                diff_type_cur="phantom",
            )

    def _add_result_line_all_three(
        self,
        res_line: int,
        inc_line_num: int,
        cur_line_num: int,
        inc_content: str,
        res_content: str,
        cur_content: str,
    ) -> None:
        """Handle result line that exists in all three panels."""
        if inc_content == res_content == cur_content:
            diff_type = "equal"
        else:
            diff_type = "changed"
            _log.debug(f"  CHANGED Row {res_line}: inc[{inc_line_num}], cur[{cur_line_num}]")
            _log.debug(f"    inc: {inc_content[:70]!r}")
            _log.debug(f"    res: {res_content[:70]!r}")
            _log.debug(f"    cur: {cur_content[:70]!r}")
            _log.debug(
                f"    inc==res: {inc_content == res_content}, "
                f"res==cur: {res_content == cur_content}, "
                f"inc==cur: {inc_content == cur_content}"
            )

        self._add_row(
            inc_line=inc_line_num,
            inc_content=inc_content,
            res_line=res_line,
            res_content=res_content,
            cur_line=cur_line_num,
            cur_content=cur_content,
            diff_type_inc=diff_type if inc_content != res_content else "equal",
            diff_type_res=diff_type,
            diff_type_cur=diff_type if cur_content != res_content else "equal",
        )

    def _drain_remaining(self) -> None:
        """Emit any remaining incoming-only and current-only lines."""
        while self._inc_only_idx < len(self._incoming_only):
            i_start, i_end, _ = self._incoming_only[self._inc_only_idx]
            for i in range(i_start, i_end):
                self._add_row(
                    inc_line=i,
                    inc_content=self._incoming_lines[i],
                    res_line=None,
                    res_content="",
                    cur_line=None,
                    cur_content="",
                    diff_type_inc="deleted",
                    diff_type_res="phantom",
                    diff_type_cur="phantom",
                )
            self._inc_only_idx += 1

        while self._cur_only_idx < len(self._current_only):
            c_start, c_end, _ = self._current_only[self._cur_only_idx]
            for c in range(c_start, c_end):
                self._add_row(
                    inc_line=None,
                    inc_content="",
                    res_line=None,
                    res_content="",
                    cur_line=c,
                    cur_content=self._current_lines[c],
                    diff_type_inc="phantom",
                    diff_type_res="phantom",
                    diff_type_cur="deleted",
                )
            self._cur_only_idx += 1

    def build(self) -> tuple[AlignedView, AlignedView, AlignedView]:
        """Walk result lines and build aligned views."""
        for res_line in range(len(self._result_lines)):
            consumed = self._insert_incoming_only_before(res_line)
            self._insert_current_only_before(res_line, consumed)
            self._add_result_line(res_line)

        self._drain_remaining()

        return (
            AlignedView(self._incoming_aligned),
            AlignedView(self._result_aligned),
            AlignedView(self._current_aligned),
        )


# ---------------------------------------------------------------------------
# Three-way alignment (public API)
# ---------------------------------------------------------------------------


def create_three_way_alignment(
    incoming_lines: list[str],
    result_lines: list[str],
    current_lines: list[str],
    algorithm: DiffAlgorithm = "myers",
) -> tuple[AlignedView, AlignedView, AlignedView]:
    """
    Create aligned views for three-panel merge view.

    The result panel is the editable merge result (middle panel).
    Incoming (left) and Current (right) are aligned relative to Result.

    Args:
        incoming_lines: Lines from incoming/theirs version (left panel)
        result_lines: Lines from merge result (middle panel, editable)
        current_lines: Lines from current/ours version (right panel)
        algorithm: Diff algorithm to use ('myers', 'patience', or 'histogram')

    Returns:
        Tuple of (incoming_view, result_view, current_view) all with
        the same number of display rows.
    """
    _log.info("create_three_way_alignment() called")
    _log.info(f"  incoming_lines: {len(incoming_lines)}")
    _log.info(f"  result_lines: {len(result_lines)}")
    _log.info(f"  current_lines: {len(current_lines)}")
    _log.info(f"  algorithm: {algorithm}")

    # Compute opcodes for both diffs
    incoming_opcodes = _get_opcodes(incoming_lines, result_lines, algorithm)
    current_opcodes = _get_opcodes(current_lines, result_lines, algorithm)

    _log.debug(f"  incoming_opcodes: {len(incoming_opcodes)}")
    for op in incoming_opcodes:
        _log.debug(f"    incoming opcode: {op}")
    _log.debug(f"  current_opcodes: {len(current_opcodes)}")
    for op in current_opcodes:
        _log.debug(f"    current opcode: {op}")

    # Build mappings
    result_to_incoming, incoming_only = _build_line_mapping(incoming_opcodes, incoming_lines)
    result_to_current, current_only = _build_line_mapping(current_opcodes, current_lines)

    # Build aligned views
    builder = _ThreeWayAlignmentBuilder(
        incoming_lines,
        result_lines,
        current_lines,
        result_to_incoming,
        result_to_current,
        incoming_only,
        current_only,
    )
    result = builder.build()

    _log.info("  create_three_way_alignment() result:")
    _log.info(f"    incoming_aligned: {len(result[0])} lines")
    _log.info(f"    result_aligned: {len(result[1])} lines")
    _log.info(f"    current_aligned: {len(result[2])} lines")
    _log.debug(f"    phantom_rows incoming: {len(result[0].get_phantom_rows())}")
    _log.debug(f"    phantom_rows result: {len(result[1].get_phantom_rows())}")
    _log.debug(f"    phantom_rows current: {len(result[2].get_phantom_rows())}")

    return result
