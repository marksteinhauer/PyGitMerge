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
Conflict Resolution Manager - Handles conflict resolution operations.

This module extracts conflict resolution functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pygitmerge.ui.merge_editor_components.constants import ORIGIN_LEFT, ORIGIN_RIGHT

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class ConflictResolutionManager:
    """
    Manages conflict resolution operations.

    This class handles:
    - Accept left (incoming) for current conflict
    - Accept right (current) for current conflict
    - Accept both (combine) for current conflict
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the conflict resolution manager.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def accept_left_for_current_conflict(self) -> None:
        """Accept the incoming (left) version for the current conflict."""
        cursor_line = self._dialog.get_active_cursor_line()

        block_info = self._dialog._find_restorable_diff_block_at_line(cursor_line, "left")
        if block_info:
            left_block_content = self._dialog._get_block_content_by_real_lines(
                "left", block_info.this_start, block_info.this_end
            )
            if left_block_content:
                self._dialog._restore_block_from_real(
                    "left",
                    block_info.other_start,
                    block_info.other_end,
                    block_info.this_start,
                    block_info.this_end,
                )
            elif block_info.tag == "delete":
                self._dialog._delete_block_in_result(block_info.other_start, block_info.other_end)

            self._dialog._advance_to_next_diff_block()

    def accept_right_for_current_conflict(self) -> None:
        """Accept the current (right) version for the current conflict."""
        cursor_line = self._dialog.get_active_cursor_line()

        block_info = self._dialog._find_restorable_diff_block_at_line(cursor_line, "right")
        if block_info:
            right_block_content = self._dialog._get_block_content_by_real_lines(
                "right", block_info.this_start, block_info.this_end
            )
            if right_block_content:
                self._dialog._restore_block_from_real(
                    "right",
                    block_info.other_start,
                    block_info.other_end,
                    block_info.this_start,
                    block_info.this_end,
                )
            elif block_info.tag == "delete":
                self._dialog._delete_block_in_result(block_info.other_start, block_info.other_end)

            self._dialog._advance_to_next_diff_block()

    def accept_both_for_current_conflict(self) -> None:
        """
        Accept both versions for the current conflict (left then right).

        This creates a combined result with incoming changes first,
        followed by current changes.
        """
        cursor_line = self._dialog.get_active_cursor_line()

        # Use original views if available
        if (
            not hasattr(self._dialog, "_original_incoming_view")
            or self._dialog._original_incoming_view is None
        ):
            self._accept_both_legacy(cursor_line)
            return

        # Use original views for accurate diff info
        incoming_diff_map = self._dialog._original_incoming_view.get_diff_type_map()
        diff_type = incoming_diff_map.get(cursor_line)

        if diff_type not in ("changed", "added", "phantom"):
            return

        # Find the visual block extent
        display_start, display_end = self._find_visual_block_extent(cursor_line, incoming_diff_map)

        # Get content from both original views
        left_lines, right_lines = self._extract_both_contents(display_start, display_end)

        left_text = "\n".join(left_lines)
        right_text = "\n".join(right_lines)

        # Combine: left (incoming) first, then right (current)
        combined_text = self._combine_texts(left_text, right_text)
        if not combined_text:
            return

        # Get current result and find target position
        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)

        result_line_map = self._dialog._result_view.get_line_number_map()
        result_phantom_rows = set(self._dialog._result_view.get_phantom_rows())

        # Find target range in result
        target_start, target_end = self._find_target_range(
            display_start, display_end, result_phantom_rows, result_line_map
        )

        # Apply changes
        result_lines, insert_pos = self._apply_combined_changes(
            result_lines,
            combined_text,
            target_start,
            target_end,
            display_start,
            result_phantom_rows,
            result_line_map,
        )

        new_text = "\n".join(result_lines)

        # Track line origins
        self._track_line_origins(insert_pos, len(left_lines), len(right_lines))

        # Push to undo stack
        self._dialog._push_undo(old_text, new_text, "Use Both")

        # Update display
        scroll_pos = self._dialog.middle_panel.editor.firstVisibleLine()
        self._dialog._pending_result_lines = result_lines
        self._dialog._refresh_highlighting()
        self._dialog._apply_origin_markers()
        self._dialog.middle_panel.editor.setFirstVisibleLine(scroll_pos)

    def _accept_both_legacy(self, cursor_line: int) -> None:
        """Legacy fallback for accept both when original views not available."""
        left_block = self._dialog._find_block_at_cursor_for_panel("left", cursor_line)
        if not left_block:
            return

        left_lines = self._dialog.left_panel._panel_lines[
            left_block.this_start : left_block.this_end
        ]
        left_text = "\n".join(left_lines)

        right_lines = self._dialog.right_panel._panel_lines[
            left_block.this_start : left_block.this_end
        ]
        right_text = "\n".join(right_lines)

        combined_text = left_text + "\n" + right_text
        self._dialog._apply_block_from_panel(
            "left", left_block.this_start, left_block.this_end, combined_text
        )

    def _find_visual_block_extent(
        self, cursor_line: int, incoming_diff_map: dict
    ) -> tuple[int, int]:
        """Find the visual block extent from cursor position."""
        display_start = cursor_line
        display_end = cursor_line + 1

        # Extend backwards
        while display_start > 0:
            prev_type = incoming_diff_map.get(display_start - 1)
            if prev_type in ("changed", "added"):
                display_start -= 1
            else:
                break

        # Extend forwards
        max_line = max(incoming_diff_map.keys()) if incoming_diff_map else cursor_line
        while display_end <= max_line:
            next_type = incoming_diff_map.get(display_end)
            if next_type in ("changed", "added"):
                display_end += 1
            else:
                break

        return display_start, display_end

    def _extract_both_contents(
        self, display_start: int, display_end: int
    ) -> tuple[list[str], list[str]]:
        """Extract content from both views."""
        incoming_line_map = self._dialog._original_incoming_view.get_line_number_map()
        incoming_phantom_rows = set(self._dialog._original_incoming_view.get_phantom_rows())

        current_line_map = self._dialog._original_current_view.get_line_number_map()
        current_phantom_rows = set(self._dialog._original_current_view.get_phantom_rows())

        left_lines = self._dialog._extract_lines_from_view(
            display_start,
            display_end,
            incoming_phantom_rows,
            incoming_line_map,
            self._dialog._incoming_lines,
        )
        right_lines = self._dialog._extract_lines_from_view(
            display_start,
            display_end,
            current_phantom_rows,
            current_line_map,
            self._dialog._current_lines,
        )

        return left_lines, right_lines

    def _combine_texts(self, left_text: str, right_text: str) -> str | None:
        """Combine left and right texts."""
        if left_text and right_text:
            return left_text + "\n" + right_text
        elif left_text:
            return left_text
        elif right_text:
            return right_text
        return None

    def _find_target_range(
        self,
        display_start: int,
        display_end: int,
        result_phantom_rows: set,
        result_line_map: dict,
    ) -> tuple[int | None, int | None]:
        """Find target range in result."""
        target_start = None
        target_end = None

        for row in range(display_start, display_end):
            if row not in result_phantom_rows:
                real_line = result_line_map.get(row)
                if real_line is not None and real_line >= 0:
                    if target_start is None:
                        target_start = real_line
                    target_end = real_line + 1

        return target_start, target_end

    def _apply_combined_changes(
        self,
        result_lines: list[str],
        combined_text: str,
        target_start: int | None,
        target_end: int | None,
        display_start: int,
        result_phantom_rows: set,
        result_line_map: dict,
    ) -> tuple[list[str], int]:
        """Apply combined changes to result lines."""
        new_lines = combined_text.split("\n")

        if target_start is None:
            # All phantoms in result - insert at appropriate position
            insert_at = self._dialog._find_insert_position(
                display_start, result_phantom_rows, result_line_map
            )
            for i, line in enumerate(new_lines):
                result_lines.insert(insert_at + i, line)
            return result_lines, insert_at
        else:
            # Replace the range
            result_lines = result_lines[:target_start] + new_lines + result_lines[target_end:]
            return result_lines, target_start

    def _track_line_origins(
        self, insert_pos: int, left_line_count: int, right_line_count: int
    ) -> None:
        """Track line origins for combined changes."""
        for i in range(left_line_count):
            self._dialog._line_origins[insert_pos + i] = ORIGIN_LEFT
        for i in range(right_line_count):
            self._dialog._line_origins[insert_pos + left_line_count + i] = ORIGIN_RIGHT
