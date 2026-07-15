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
Conflict Navigator - Handles navigation between conflicts and diff blocks.

This module extracts conflict navigation functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QInputDialog

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class ConflictNavigator:
    """
    Manages navigation between conflicts and diff blocks.

    This class handles:
    - Navigating to specific conflicts/diff blocks
    - Next/previous conflict navigation
    - First/last conflict jumps
    - Diff hunk navigation
    - Go to line functionality
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the conflict navigator.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def navigate_to_conflict(self, index: int) -> None:
        """Jump to a specific diff block by index."""
        diff_blocks = self._dialog._get_navigation_diff_blocks()
        if not diff_blocks:
            return

        if index < 0:
            index = len(diff_blocks) - 1  # Wrap to last
        elif index >= len(diff_blocks):
            index = 0  # Wrap to first

        self._dialog._current_diff_block_index = index
        block = diff_blocks[index]

        # Scroll all panels to the diff block (with some context lines above)
        target_line = max(0, block.other_start - 2)
        self._dialog.left_panel.set_scroll_value(target_line)
        self._dialog.middle_panel.set_scroll_value(target_line)
        self._dialog.right_panel.set_scroll_value(target_line)

        # Place cursor at the start of the block in the result panel
        self._dialog.middle_panel.editor.setCursorPosition(block.other_start, 0)
        self._dialog.middle_panel.editor.setFocus()

        self._dialog._update_conflict_label()

        # Analyze conflict for smart suggestions (if applicable)
        self._dialog._analyze_current_conflict()

    def next_conflict(self) -> None:
        """Navigate to the next diff block relative to cursor position."""
        diff_blocks = self._dialog._get_navigation_diff_blocks()
        if not diff_blocks:
            return

        cursor_line = self._dialog.middle_panel.editor.getCursorPosition()[0]

        # Find the first diff block that starts after the cursor
        for i, block in enumerate(diff_blocks):
            if block.other_start > cursor_line:
                self.navigate_to_conflict(i)
                return

        # Wrap to first block
        self.navigate_to_conflict(0)

    def prev_conflict(self) -> None:
        """Navigate to the previous diff block relative to cursor position."""
        diff_blocks = self._dialog._get_navigation_diff_blocks()
        if not diff_blocks:
            return

        cursor_line = self._dialog.middle_panel.editor.getCursorPosition()[0]

        # Find the last diff block that starts before the cursor
        for i in range(len(diff_blocks) - 1, -1, -1):
            block = diff_blocks[i]
            if block.other_start < cursor_line:
                self.navigate_to_conflict(i)
                return

        # Wrap to last block
        self.navigate_to_conflict(len(diff_blocks) - 1)

    def first_conflict(self) -> None:
        """Jump directly to the first diff block."""
        diff_blocks = self._dialog._get_navigation_diff_blocks()
        if diff_blocks:
            self.navigate_to_conflict(0)

    def last_conflict(self) -> None:
        """Jump directly to the last diff block."""
        diff_blocks = self._dialog._get_navigation_diff_blocks()
        if diff_blocks:
            self.navigate_to_conflict(len(diff_blocks) - 1)

    def advance_to_next_diff_block(self) -> None:
        """
        Advance to the next diff block after processing one.

        Called after Accept Left/Right to maintain workflow continuity.
        """
        diff_blocks = self._dialog._get_navigation_diff_blocks()
        if not diff_blocks:
            return

        # Advance the index
        if self._dialog._current_diff_block_index < len(diff_blocks) - 1:
            self._dialog._current_diff_block_index += 1
            self.navigate_to_conflict(self._dialog._current_diff_block_index)
        else:
            # We were at the last block - just update the label
            self._dialog._update_conflict_label()

    def goto_line(self) -> None:
        """Open a dialog to jump to a specific line number."""
        max_lines = self._dialog.middle_panel.editor.lines()
        current_line = self._dialog.middle_panel.editor.getCursorPosition()[0] + 1  # 1-based

        line_num, ok = QInputDialog.getInt(
            self._dialog,
            self._dialog.tr("Go to Line"),
            self._dialog.tr("Line number (1-{max}):").format(max=max_lines),
            value=current_line,
            min=1,
            max=max_lines,
        )

        if ok:
            # Convert to 0-based line number
            target_line = line_num - 1

            # Set cursor position in result panel
            self._dialog.middle_panel.editor.setCursorPosition(target_line, 0)

            # Scroll all panels to show the target line (with some context)
            scroll_line = max(0, target_line - 5)
            self._dialog.left_panel.set_scroll_value(scroll_line)
            self._dialog.middle_panel.set_scroll_value(scroll_line)
            self._dialog.right_panel.set_scroll_value(scroll_line)

            self._dialog.middle_panel.editor.setFocus()

    def next_diff_hunk(self) -> None:
        """
        Navigate to the next diff hunk (changed region) in the left panel.

        This navigates between any changed regions, not just conflicts.
        Useful for reviewing all differences even in non-conflicting files.
        """
        if (
            not hasattr(self._dialog.left_panel, "_diff_blocks")
            or not self._dialog.left_panel._diff_blocks
        ):
            return

        cursor_line = self._dialog.middle_panel.editor.getCursorPosition()[0]

        # Find the first diff block that starts after the cursor
        for block in self._dialog.left_panel._diff_blocks:
            if block.other_start > cursor_line:
                # Navigate to this block
                self._scroll_to_block(block)
                return

        # Wrap to first diff block
        if self._dialog.left_panel._diff_blocks:
            self._scroll_to_block(self._dialog.left_panel._diff_blocks[0])

    def prev_diff_hunk(self) -> None:
        """
        Navigate to the previous diff hunk (changed region) in the left panel.

        This navigates between any changed regions, not just conflicts.
        """
        if (
            not hasattr(self._dialog.left_panel, "_diff_blocks")
            or not self._dialog.left_panel._diff_blocks
        ):
            return

        cursor_line = self._dialog.middle_panel.editor.getCursorPosition()[0]

        # Find the last diff block that starts before the cursor
        for block in reversed(self._dialog.left_panel._diff_blocks):
            if block.other_start < cursor_line:
                # Navigate to this block
                self._scroll_to_block(block)
                return

        # Wrap to last diff block
        if self._dialog.left_panel._diff_blocks:
            self._scroll_to_block(self._dialog.left_panel._diff_blocks[-1])

    def _scroll_to_block(self, block) -> None:
        """Helper to scroll all panels to a block."""
        target_line = max(0, block.other_start - 2)
        self._dialog.left_panel.set_scroll_value(target_line)
        self._dialog.middle_panel.set_scroll_value(target_line)
        self._dialog.right_panel.set_scroll_value(target_line)
        self._dialog.middle_panel.editor.setCursorPosition(block.other_start, 0)
