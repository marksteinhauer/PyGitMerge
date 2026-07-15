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
Block Restore Manager - Handles block restoration operations.

This module extracts block restoration functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pygitmerge.ui.merge_editor_components.constants import ORIGIN_LEFT, ORIGIN_RIGHT

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class BlockRestoreManager:
    """
    Manages block restoration operations in the merge editor.

    This class handles:
    - Deleting blocks from result
    - Restoring blocks from source panels
    - Finding insertion positions for phantom lines
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the block restore manager.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def delete_block_in_result(self, display_start: int, display_end: int) -> None:
        """
        Delete a block in the result (use empty content from right/current).

        Args:
            display_start: Start display line in result (includes phantoms)
            display_end: End display line in result (exclusive)
        """
        _log.info(
            f"delete_block_in_result: display_start={display_start}, display_end={display_end}"
        )

        # Get current result lines
        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)

        # Find the real line range in result from display lines
        result_view = self._dialog._result_view
        result_phantom_rows = set(result_view.get_phantom_rows())
        result_line_map = result_view.get_line_number_map()

        real_start = None
        real_end = None

        for display_line in range(display_start, display_end):
            if display_line not in result_phantom_rows:
                real_line = result_line_map.get(display_line)
                if real_line is not None and real_line >= 0:
                    if real_start is None:
                        real_start = real_line
                    real_end = real_line + 1

        _log.info(f"  Computed real_start={real_start}, real_end={real_end}")

        if real_start is None or real_end is None:
            _log.warning("  No real lines to delete")
            return

        # Delete the lines
        del result_lines[real_start:real_end]

        new_text = "\n".join(result_lines)

        # Push to undo stack
        self._dialog._push_undo(old_text, new_text, f"Delete lines {real_start + 1}-{real_end}")

        # Refresh with new result
        self._dialog._pending_result_lines = result_lines
        self._dialog._refresh_highlighting()

        # Flash visual feedback
        if real_start < len(result_lines):
            self._dialog.middle_panel.editor.flash_lines(real_start, real_start + 1)

        _log.info(f"  Deleted {real_end - real_start} lines")

    def restore_block_from_real(
        self,
        source: str,
        display_start: int,
        display_end: int,
        source_start: int,
        source_end: int,
    ) -> None:
        """
        Restore a block in the result from the original source.

        Args:
            source: "left" or "right"
            display_start: Start display line in result (includes phantoms)
            display_end: End display line in result (exclusive)
            source_start: Start real line in source
            source_end: End real line in source (exclusive)
        """
        _log.info(f"restore_block_from_real: source={source}")
        _log.info(
            f"restore_block_from_real: display_start={display_start}, display_end={display_end}"
        )
        _log.info(f"restore_block_from_real: source_start={source_start}, source_end={source_end}")

        source_content = self._dialog._get_block_content_by_real_lines(
            source, source_start, source_end
        )
        _log.info(f"restore_block_from_real: source_content has {len(source_content)} lines")
        if not source_content:
            return

        # Get current result lines
        result_lines = self._dialog._get_real_result_lines()
        _log.info(f"restore_block_from_real: result_lines has {len(result_lines)} lines")
        old_text = "\n".join(result_lines)

        # Find the real line range in result from display lines
        result_view = self._dialog._result_view
        result_phantom_rows = set(result_view.get_phantom_rows())
        result_line_map = result_view.get_line_number_map()

        real_start = None
        real_end = None

        for display_line in range(display_start, display_end):
            if display_line not in result_phantom_rows:
                real_line = result_line_map.get(display_line)
                if real_line is not None and real_line >= 0:
                    if real_start is None:
                        real_start = real_line
                    real_end = real_line + 1

        _log.info(f"restore_block_from_real: computed real_start={real_start}, real_end={real_end}")

        if real_start is None:
            # All phantoms - need to insert
            insert_at = self.find_insert_position(
                display_start, result_phantom_rows, result_line_map
            )
            for i, line in enumerate(source_content):
                result_lines.insert(insert_at + i, line)
            target_start = insert_at
        else:
            # Replace the range
            result_lines = result_lines[:real_start] + source_content + result_lines[real_end:]
            target_start = real_start

        new_text = "\n".join(result_lines)

        # Push to undo stack
        source_name = "Left" if source == "left" else "Right"
        self._dialog._push_undo(old_text, new_text, f"Use {source_name} Block")

        # Track line origins for the new/replaced lines
        origin = ORIGIN_LEFT if source == "left" else ORIGIN_RIGHT
        self._dialog._track_line_origins(target_start, len(source_content), origin)

        # Update display
        self._dialog._update_result_display(result_lines)

    def restore_line_from(self, source: str, display_line: int) -> None:
        """Restore a line in the result from the original source."""
        content = self._dialog._get_original_content_for_line(source, display_line)
        if content is None:
            return

        # Get current result lines
        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)

        # Find the real line number in result
        result_view = self._dialog._result_view
        result_phantom_rows = set(result_view.get_phantom_rows())
        result_line_map = result_view.get_line_number_map()

        if display_line in result_phantom_rows:
            # Result has phantom - need to insert
            insert_at = self.find_insert_position(
                display_line, result_phantom_rows, result_line_map
            )
            result_lines.insert(insert_at, content)
        else:
            # Result has content - replace
            real_line = result_line_map.get(display_line)
            if real_line is not None and 0 <= real_line < len(result_lines):
                result_lines[real_line] = content

        new_text = "\n".join(result_lines)

        # Push to undo stack
        source_name = "Left" if source == "left" else "Right"
        self._dialog._push_undo(old_text, new_text, f"Use {source_name}")

        # Update display
        self._dialog._update_result_display(result_lines)

    def restore_block_from(self, source: str, start: int, end: int) -> None:
        """Restore a block in the result from the original source (display line coordinates)."""
        source_content = self._dialog._get_original_block_content(source, start, end)
        if not source_content:
            return

        # Get current result lines
        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)

        # Find the real line range in result
        result_view = self._dialog._result_view
        result_phantom_rows = set(result_view.get_phantom_rows())
        result_line_map = result_view.get_line_number_map()

        # Find real start and end in result
        real_start = None
        real_end = None

        for display_line in range(start, end):
            if display_line not in result_phantom_rows:
                real_line = result_line_map.get(display_line)
                if real_line is not None and real_line >= 0:
                    if real_start is None:
                        real_start = real_line
                    real_end = real_line + 1

        if real_start is None:
            # All phantoms - need to insert
            insert_at = self.find_insert_position(start, result_phantom_rows, result_line_map)
            for i, line in enumerate(source_content):
                result_lines.insert(insert_at + i, line)
        else:
            # Replace the range
            result_lines = result_lines[:real_start] + source_content + result_lines[real_end:]

        new_text = "\n".join(result_lines)

        # Push to undo stack
        source_name = "Left" if source == "left" else "Right"
        self._dialog._push_undo(old_text, new_text, f"Use {source_name} Block")

        # Update display
        self._dialog._update_result_display(result_lines)

    def find_insert_position(self, display_line: int, phantom_rows: set, line_map: dict) -> int:
        """Find the insertion position in result for a phantom display line."""
        for row in range(display_line - 1, -1, -1):
            if row not in phantom_rows:
                real = line_map.get(row)
                if real is not None and real >= 0:
                    return real + 1
        return 0
