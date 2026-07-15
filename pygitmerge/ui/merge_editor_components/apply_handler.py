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
Apply Handler - Handles applying content from source panels to result.

This module extracts apply functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pygitmerge.ui.merge_editor_components.constants import (
    ORIGIN_LEFT,
    ORIGIN_MANUAL,
    ORIGIN_RIGHT,
)

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class ApplyHandler:
    """
    Handles applying content from source panels to the result panel.

    This class handles:
    - Applying single lines from left/right panels
    - Applying blocks of content from left/right panels
    - Handling drag and drop content
    - Finding corresponding lines and blocks between panels
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the apply handler.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def apply_line_from_panel(self, source: str, line: int, text: str) -> None:
        """Apply a single line from source panel to the result panel."""
        _log.info(
            f"apply_line_from_panel() called: source={source}, line={line}, text='{text[:50]}...'"
        )

        # Get real result lines (excluding phantom lines for aligned views)
        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)

        # Find the corresponding line in result based on diff mapping
        target_line = self.find_corresponding_line(source, line)
        _log.info(f"  -> target_line={target_line}, result_lines_count={len(result_lines)}")

        if target_line is not None:
            # Save scroll position before changing text
            scroll_pos = self._dialog.middle_panel.editor.firstVisibleLine()

            # Check if we need to determine insert vs replace mode
            # This happens when display_line was phantom in result
            is_insert = False
            if hasattr(self._dialog, "_incoming_view") and self._dialog._incoming_view is not None:
                result_phantom_rows = set(self._dialog._result_view.get_phantom_rows())
                # The original display line (before mapping to target_line)
                # If line was in phantom_rows, we're inserting
                is_insert = line in result_phantom_rows

            # Apply the change
            if is_insert and target_line <= len(result_lines):
                # Insert the line at target position
                _log.info(f"  -> Inserting line at position {target_line}")
                result_lines.insert(target_line, text)
            elif target_line < len(result_lines):
                # Replace existing line
                _log.info(f"  -> Replacing line {target_line}")
                result_lines[target_line] = text
            else:
                # Append at end
                _log.info(f"  -> Appending line at end (position {target_line})")
                result_lines.append(text)

            new_text = "\n".join(result_lines)

            # Track line origin
            origin = ORIGIN_LEFT if source == "left" else ORIGIN_RIGHT
            self._dialog._line_origins[target_line] = origin

            # Push to undo stack
            self._dialog._push_undo(
                old_text, new_text, f"Use {source.capitalize()} line {line + 1}"
            )

            # For aligned views, we need to refresh which will re-align
            # For non-aligned views, set_text directly
            if hasattr(self._dialog, "_incoming_view") and self._dialog._incoming_view is not None:
                # Store the new result for realignment
                self._dialog._pending_result_lines = result_lines
                self._dialog._refresh_highlighting()
            else:
                self._dialog.middle_panel.set_text(new_text)
                self._dialog._refresh_highlighting()

            # Apply origin markers to the result editor
            self._dialog._apply_origin_markers()

            # Restore scroll position
            self._dialog.middle_panel.editor.setFirstVisibleLine(scroll_pos)

            # Flash the changed line to provide visual feedback
            self._dialog.middle_panel.editor.flash_lines(target_line, target_line + 1)
            _log.info("  -> Line applied successfully")
        else:
            _log.warning(f"  -> Could not apply line: target_line={target_line} is invalid")

    def apply_block_from_panel(self, source: str, start: int, end: int, text: str) -> None:
        """Apply a block of lines from source panel to the result panel."""
        # Get real result lines (excluding phantom lines for aligned views)
        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)

        # Find the corresponding block in result
        target_start, target_end = self.find_corresponding_block(source, start, end)

        if target_start is not None:
            # Save scroll position before changing text
            scroll_pos = self._dialog.middle_panel.editor.firstVisibleLine()

            # Replace the block in result
            new_lines = text.split("\n")
            result_lines = result_lines[:target_start] + new_lines + result_lines[target_end:]
            new_text = "\n".join(result_lines)

            # Track line origins for the new lines
            origin = ORIGIN_LEFT if source == "left" else ORIGIN_RIGHT
            self._dialog._track_line_origins(target_start, len(new_lines), origin)

            # Push to undo stack
            self._dialog._push_undo(old_text, new_text, f"Use {source.capitalize()} Block")

            # For aligned views, we need to refresh which will re-align
            # For non-aligned views, set_text directly
            if hasattr(self._dialog, "_incoming_view") and self._dialog._incoming_view is not None:
                # Store the new result for realignment
                self._dialog._pending_result_lines = result_lines
                self._dialog._refresh_highlighting()
            else:
                self._dialog.middle_panel.set_text(new_text)
                self._dialog._refresh_highlighting()

            # Apply origin markers to the result editor
            self._dialog._apply_origin_markers()

            # Restore scroll position
            self._dialog.middle_panel.editor.setFirstVisibleLine(scroll_pos)

            # Flash the changed block to provide visual feedback
            self._dialog.middle_panel.editor.flash_lines(
                target_start, target_start + len(new_lines)
            )

    def on_content_dropped(self, text: str, target_line: int) -> None:
        """Handle content dropped onto the result panel via drag & drop."""
        if not text.strip():
            return

        # Get real result lines
        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)

        # Insert the dropped text at the target line
        new_lines = text.split("\n")

        # Clamp target line to valid range
        target_line = max(0, min(target_line, len(result_lines)))

        # Insert at position (after the target line)
        result_lines = result_lines[:target_line] + new_lines + result_lines[target_line:]
        new_text = "\n".join(result_lines)

        # Track line origins - mark as manual edit since it's a drop
        self._dialog._track_line_origins(target_line, len(new_lines), ORIGIN_MANUAL)

        # Push to undo stack
        self._dialog._push_undo(old_text, new_text, "Drop Content")

        # Refresh
        if hasattr(self._dialog, "_incoming_view") and self._dialog._incoming_view is not None:
            self._dialog._pending_result_lines = result_lines
            self._dialog._refresh_highlighting()
        else:
            self._dialog.middle_panel.set_text(new_text)
            self._dialog._refresh_highlighting()

        # Apply origin markers
        self._dialog._apply_origin_markers()

    def find_corresponding_line(self, source: str, display_line: int) -> int | None:
        """Find the corresponding line number in the result panel.

        For aligned views, converts display row to real line number.
        """
        _log.info(f"  find_corresponding_line: source={source}, display_line={display_line}")

        # For aligned views, use the aligned view's line mapping
        if hasattr(self._dialog, "_incoming_view") and self._dialog._incoming_view is not None:
            # Get the source panel's aligned view
            if source == "left":
                source_view = self._dialog._incoming_view
            else:
                source_view = self._dialog._current_view

            # Check if this display row is a phantom line (no corresponding real line)
            phantom_rows = set(source_view.get_phantom_rows())
            _log.info(f"    Source phantom rows: {sorted(phantom_rows)[:10]}... (showing first 10)")

            if display_line in phantom_rows:
                _log.info(f"    -> Display line {display_line} is phantom in source, can't apply")
                return None  # Can't apply a phantom line

            # Map display row to real line number in source
            line_map = source_view.get_line_number_map()
            source_real_line = line_map.get(display_line)
            _log.info(f"    Source real line: {source_real_line}")

            if source_real_line is None:
                _log.info("    -> Source real line is None, can't apply")
                return None

            # Now find the corresponding line in result
            # The aligned views should have the same display row point to matching content
            result_view = self._dialog._result_view
            result_phantom_rows = set(result_view.get_phantom_rows())
            _log.info(
                f"    Result phantom rows: {sorted(result_phantom_rows)[:10]}... (showing first 10)"
            )
            _log.info(
                f"    Is display_line {display_line} phantom in result? "
                f"{display_line in result_phantom_rows}"
            )

            # If this display row is not a phantom in result, it has content there
            if display_line not in result_phantom_rows:
                result_line_map = result_view.get_line_number_map()
                result_real_line = result_line_map.get(display_line)
                _log.info(f"    -> Result real line: {result_real_line}")
                return result_real_line

            # The display row is a phantom in result, but real in source
            # This means source has content here but result doesn't
            # Find the appropriate insertion point in result
            _log.info(
                f"    Display line {display_line} is phantom in result, finding insertion point..."
            )

            # Count non-phantom lines before this display row in result
            insertion_point = 0
            for display_row in range(display_line):
                if display_row not in result_phantom_rows:
                    insertion_point += 1

            _log.info(
                f"    -> Insertion point: {insertion_point} (after {insertion_point} real lines)"
            )
            return insertion_point

        # Legacy mode: use diff blocks
        if source == "left":
            diff_blocks = self._dialog._incoming_to_result_map
        else:
            diff_blocks = self._dialog._current_to_result_map

        # Check if line is in a diff block
        for block in diff_blocks:
            if block.this_start <= display_line < block.this_end:
                # Line is in this block - map to corresponding position in result
                offset = display_line - block.this_start
                return block.other_start + offset

        # Line is not in a diff block - it's unchanged
        return display_line  # Simplified: assume same line number for unchanged lines

    def find_corresponding_block(
        self, source: str, start: int, end: int
    ) -> tuple[int | None, int | None]:
        """Find the corresponding block range in the result panel.

        For aligned views, converts display rows to real line numbers.
        """
        # For aligned views, use the aligned view's line mapping
        if hasattr(self._dialog, "_incoming_view") and self._dialog._incoming_view is not None:
            # Get the source panel's aligned view
            if source == "left":
                source_view = self._dialog._incoming_view
            else:
                source_view = self._dialog._current_view

            # Get phantom rows for source
            source_phantom_rows = set(source_view.get_phantom_rows())
            source_line_map = source_view.get_line_number_map()

            # Find the range of real lines in source that corresponds to this display range
            source_real_start = None
            for display_row in range(start, end):
                if display_row not in source_phantom_rows:
                    real_line = source_line_map.get(display_row)
                    if real_line is not None:
                        if source_real_start is None:
                            source_real_start = real_line

            if source_real_start is None:
                return None, None  # All phantom lines, nothing to apply

            # Now find the corresponding range in result
            result_view = self._dialog._result_view
            result_phantom_rows = set(result_view.get_phantom_rows())
            result_line_map = result_view.get_line_number_map()

            # Find result lines for the same display range
            result_real_start = None
            result_real_end = None
            for display_row in range(start, end):
                if display_row not in result_phantom_rows:
                    real_line = result_line_map.get(display_row)
                    if real_line is not None:
                        if result_real_start is None:
                            result_real_start = real_line
                        result_real_end = real_line + 1

            if result_real_start is None:
                # Result has phantoms where source has content - this is a new block
                # Find the insertion point
                for display_row in range(start, -1, -1):
                    if display_row not in result_phantom_rows:
                        real_line = result_line_map.get(display_row)
                        if real_line is not None:
                            return real_line + 1, real_line + 1
                return 0, 0

            return result_real_start, result_real_end

        # Legacy mode: use diff blocks
        if source == "left":
            diff_blocks = self._dialog._incoming_to_result_map
        else:
            diff_blocks = self._dialog._current_to_result_map

        # First try exact match
        for block in diff_blocks:
            if block.this_start == start and block.this_end == end:
                return block.other_start, block.other_end

        # If no exact match, find a block that overlaps with the given range
        for block in diff_blocks:
            # Check if ranges overlap
            if block.this_start < end and block.this_end > start:
                return block.other_start, block.other_end

        # If still no match, try to find block containing the start line
        for block in diff_blocks:
            if block.this_start <= start < block.this_end:
                return block.other_start, block.other_end

        # Last resort: use the start and end directly
        result_lines = self._dialog._get_real_result_lines()
        if start < len(result_lines):
            return start, min(end, len(result_lines))

        return None, None

    def update_result_display(self, result_lines: list[str]) -> None:
        """
        Update the result panel with new content, preserving scroll position.

        This is a common operation used by many methods that modify the result.
        It handles:
        - Setting pending result lines
        - Preserving scroll position
        - Refreshing highlighting
        - Restoring scroll position

        Args:
            result_lines: The new result lines to display
        """
        self._dialog._pending_result_lines = result_lines
        scroll_pos = self._dialog.middle_panel.editor.firstVisibleLine()
        self._dialog._refresh_highlighting()
        self._dialog.middle_panel.editor.setFirstVisibleLine(scroll_pos)
