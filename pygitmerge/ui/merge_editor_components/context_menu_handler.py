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
Context Menu Handler - Handles result panel context menu operations.

This module extracts context menu functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from PyQt6.QtCore import QPoint
from PyQt6.QtWidgets import QMenu

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class ContextMenuHandler:
    """
    Handles context menu operations for the merge editor result panel.

    This class handles:
    - Showing the result panel context menu
    - Adding block restore actions
    - Deleting result lines
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the context menu handler.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def show_result_context_menu(self, pos: QPoint) -> None:
        """Show context menu for the result (middle) panel with restore options."""
        _log.info("=" * 40)
        _log.info("show_result_context_menu() called")

        # Create empty menu - we'll add context-specific actions first, then standard actions
        menu = QMenu(self._dialog.middle_panel.editor)

        # Get line number at click position
        line = self._dialog.middle_panel.editor.lineAt(pos)
        _log.info(f"  Click position line: {line}")

        # Add restore options if we have aligned views and valid line
        if (
            line >= 0
            and hasattr(self._dialog, "_incoming_view")
            and self._dialog._incoming_view is not None
        ):
            # Get the diff type for this line in result
            diff_type_map = self._dialog._result_view.get_diff_type_map()
            result_diff_type = diff_type_map.get(line)

            # Restore options depend on diff type:
            # - "changed" (yellow): can restore to original from left or right
            # - "phantom" (red/deleted in result): can insert content from left or right
            # - "added" (green): exists only in result, nothing to restore FROM
            # - "equal" (white): no change, no restore needed

            has_restore_options = False

            if result_diff_type == "changed":
                # Yellow: line exists in result but differs from original
                # Block restore options - use helper method for DRY
                self.add_block_restore_actions(menu, line)

            elif result_diff_type == "phantom":
                # Red/phantom in result: line exists in original but not in current result
                # Block insert options - use helper method for DRY
                self.add_block_restore_actions(menu, line)

            elif result_diff_type == "added":
                # Green: line exists only in result (was added)
                # Can offer to delete it or restore block from source
                if not has_restore_options:
                    menu.addSeparator()
                    has_restore_options = True
                action = menu.addAction(self._dialog.tr("Delete Line"))
                action.triggered.connect(lambda checked=False, ln=line: self.delete_result_line(ln))

                # Find contiguous block of "added" lines for "Delete Block"
                block_start, block_end = self._dialog._find_contiguous_added_block(line)
                if block_end - block_start > 1:
                    action = menu.addAction(
                        self._dialog.tr("Delete Block ({count} lines)").format(
                            count=block_end - block_start
                        )
                    )
                    action.triggered.connect(
                        lambda checked=False,
                        bs=block_start,
                        be=block_end: self._dialog._delete_block_in_result(bs, be)
                    )

                # Block restore for added blocks - use helper (separator already added)
                self.add_block_restore_actions(menu, line, add_separator=True)

            # Word-Level Merge option (only available on conflict lines and not in word-merge mode)
            if result_diff_type == "changed" and not self._dialog._is_word_merge_mode:
                menu.addSeparator()
                word_merge_action = menu.addAction(self._dialog.tr("Open Word-Level Merge..."))
                word_merge_action.setShortcut("Ctrl+Shift+W")
                word_merge_action.triggered.connect(
                    lambda checked=False, ln=line: self._dialog._open_word_level_merge(
                        ln, source_panel="result"
                    )
                )

        # Add standard editing actions with translations
        editor = self._dialog.middle_panel.editor
        menu.addSeparator()

        undo_action = menu.addAction(self._dialog.tr("Undo"))
        undo_action.setShortcut("Ctrl+Z")
        undo_action.setEnabled(editor.isUndoAvailable())
        undo_action.triggered.connect(editor.undo)

        redo_action = menu.addAction(self._dialog.tr("Redo"))
        redo_action.setShortcut("Ctrl+Y")
        redo_action.setEnabled(editor.isRedoAvailable())
        redo_action.triggered.connect(editor.redo)

        menu.addSeparator()

        cut_action = menu.addAction(self._dialog.tr("Cut"))
        cut_action.setShortcut("Ctrl+X")
        cut_action.setEnabled(editor.hasSelectedText())
        cut_action.triggered.connect(editor.cut)

        copy_action = menu.addAction(self._dialog.tr("Copy"))
        copy_action.setShortcut("Ctrl+C")
        copy_action.setEnabled(editor.hasSelectedText())
        copy_action.triggered.connect(editor.copy)

        paste_action = menu.addAction(self._dialog.tr("Paste"))
        paste_action.setShortcut("Ctrl+V")
        paste_action.triggered.connect(editor.paste)

        delete_action = menu.addAction(self._dialog.tr("Delete"))
        delete_action.setEnabled(editor.hasSelectedText())
        delete_action.triggered.connect(editor.removeSelectedText)

        menu.addSeparator()

        select_all_action = menu.addAction(self._dialog.tr("Select All"))
        select_all_action.setShortcut("Ctrl+A")
        select_all_action.triggered.connect(editor.selectAll)

        # Show the menu
        menu.exec(self._dialog.middle_panel.editor.mapToGlobal(pos))

    def add_block_restore_actions(self, menu: QMenu, line: int, add_separator: bool = True) -> bool:
        """
        Add "Use Left Block" and "Use Right Block" actions to context menu.

        Args:
            menu: QMenu to add actions to
            line: Display line number
            add_separator: Whether to add a separator before first action

        Returns:
            True if any actions were added
        """
        left_block_info = self._dialog._find_restorable_diff_block_at_line(line, "left")
        right_block_info = self._dialog._find_restorable_diff_block_at_line(line, "right")

        has_actions = False

        # Add "Use Left Block" if content available
        if left_block_info is not None:
            left_content = self._dialog._get_block_content_by_real_lines(
                "left", left_block_info.this_start, left_block_info.this_end
            )
            if left_content:
                if add_separator and not has_actions:
                    menu.addSeparator()
                has_actions = True
                action = menu.addAction(self._dialog.tr("Use Left Block"))
                action.triggered.connect(
                    lambda checked=False,
                    ds=left_block_info.other_start,
                    de=left_block_info.other_end,
                    ss=left_block_info.this_start,
                    se=left_block_info.this_end: self._dialog._restore_block_from_real(
                        "left", ds, de, ss, se
                    )
                )

        # Add "Use Right Block" if content available, or "Delete Block" if right is empty
        if right_block_info is not None:
            right_content = self._dialog._get_block_content_by_real_lines(
                "right", right_block_info.this_start, right_block_info.this_end
            )
            if right_content:
                if add_separator and not has_actions:
                    menu.addSeparator()
                has_actions = True
                action = menu.addAction(self._dialog.tr("Use Right Block"))
                action.triggered.connect(
                    lambda checked=False,
                    ds=right_block_info.other_start,
                    de=right_block_info.other_end,
                    ss=right_block_info.this_start,
                    se=right_block_info.this_end: self._dialog._restore_block_from_real(
                        "right", ds, de, ss, se
                    )
                )
            elif right_block_info.tag == "delete":
                # Right side is phantom (empty) - offer to delete this block
                if add_separator and not has_actions:
                    menu.addSeparator()
                has_actions = True
                action = menu.addAction(self._dialog.tr("Delete Block (Use Right)"))
                action.triggered.connect(
                    lambda checked=False,
                    ds=right_block_info.other_start,
                    de=right_block_info.other_end: self._dialog._delete_block_in_result(ds, de)
                )

        return has_actions

    def delete_result_line(self, display_line: int) -> None:
        """Delete a line from the result."""
        _log.info(f"delete_result_line() called with display_line={display_line}")

        result_lines = self._dialog._get_real_result_lines()
        old_text = "\n".join(result_lines)
        _log.info(f"  result_lines has {len(result_lines)} lines")

        # Find the real line number
        result_view = self._dialog._result_view
        result_phantom_rows = set(result_view.get_phantom_rows())
        result_line_map = result_view.get_line_number_map()

        _log.debug(f"  phantom_rows: {result_phantom_rows}")
        _log.debug(f"  line_map keys: {list(result_line_map.keys())[:10]}...")

        if display_line in result_phantom_rows:
            _log.warning(f"  ABORT: display_line {display_line} is a phantom row")
            return  # Can't delete a phantom

        real_line = result_line_map.get(display_line)
        _log.info(f"  display_line {display_line} -> real_line {real_line}")

        if real_line is None or real_line < 0 or real_line >= len(result_lines):
            _log.warning(
                f"  ABORT: real_line {real_line} is invalid (result has {len(result_lines)} lines)"
            )
            return

        _log.info(f"  Deleting real_line {real_line}: '{result_lines[real_line][:50]}...'")
        del result_lines[real_line]
        new_text = "\n".join(result_lines)
        _log.info(f"  After deletion: {len(result_lines)} lines")

        self._dialog._push_undo(old_text, new_text, self._dialog.tr("Delete line"))

        _log.info(f"  Set _pending_result_lines with {len(result_lines)} lines")
        self._dialog._update_result_display(result_lines)
        _log.info("delete_result_line() completed")
