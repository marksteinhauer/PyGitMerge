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
Word Merge Manager - Handles word-level merge operations.

This module extracts word-level merge functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QDialog, QMessageBox

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class WordMergeManager:
    """
    Manages word-level merge operations for the merge editor.

    This class handles:
    - Opening word-level merge dialogs
    - Configuring merge dialogs for word-level operations
    - Applying word merge results back to the result panel
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the word merge manager.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def get_word_merge_line_info(
        self, display_line: int, source_panel: str
    ) -> tuple[int, str, str, str] | None:
        """
        Get line information for word-level merge.

        Args:
            display_line: Display line number in the panel
            source_panel: Which panel triggered this ("left", "right", or "result")

        Returns:
            Tuple of (real_line, left_line, right_line, result_line) or None if invalid
        """
        result_lines = self._dialog._get_real_result_lines()
        left_lines = self._dialog._incoming_lines
        right_lines = self._dialog._current_lines

        # Determine which view to use
        if source_panel == "left":
            view = self._dialog._incoming_view
            source_lines = left_lines
        elif source_panel == "right":
            view = self._dialog._current_view
            source_lines = right_lines
        else:
            view = self._dialog._result_view
            source_lines = result_lines

        # Map display line to real line
        line_map = view.get_line_number_map()
        phantom_rows = set(view.get_phantom_rows())

        if display_line in phantom_rows:
            _log.warning(f"  Cannot open word-merge for phantom line {display_line}")
            QMessageBox.warning(
                self._dialog,
                "Word-Level Merge",
                "Cannot open word-merge for empty/phantom lines.\n"
                "Please select a line with content.",
            )
            return None

        real_line = line_map.get(display_line)
        if real_line is None or real_line < 0 or real_line >= len(source_lines):
            _log.warning(f"  Invalid line mapping: display={display_line}, real={real_line}")
            return None

        # Get corresponding lines from all panels
        source_line = source_lines[real_line] if real_line < len(source_lines) else ""
        left_line = left_lines[real_line] if real_line < len(left_lines) else source_line
        right_line = right_lines[real_line] if real_line < len(right_lines) else source_line
        result_line = result_lines[real_line] if real_line < len(result_lines) else source_line

        return (real_line, left_line, right_line, result_line)

    def configure_word_merge_dialog(
        self,
        dialog: MergeEditorDialog,
        ours_content: str,
        theirs_content: str,
        ours_label: str,
        theirs_label: str,
        file_path: Path | None,
        real_line: int,
        delimiter: str,
    ) -> None:
        """
        Configure a MergeEditorDialog for word-level merge.

        Args:
            dialog: The dialog to configure
            ours_content: Content for left panel
            theirs_content: Content for right panel
            ours_label: Label for left panel
            theirs_label: Label for right panel
            file_path: Path to the file being merged
            real_line: Real line number being merged
            delimiter: Delimiter used for splitting
        """
        from pygitmerge.core.diff_alignment import create_three_way_alignment

        # Hide "Stage after save" checkbox (not relevant for word-merge)
        dialog.stage_after_save_cb.setVisible(False)

        # Set window title
        file_name = file_path.name if file_path else "file"
        delimiter_display = self.format_delimiter_for_display(delimiter)
        dialog.setWindowTitle(
            f"Word-Level Merge - {file_name} - Line {real_line + 1} - Delimiter: {delimiter_display}"
        )

        # Set content
        dialog._incoming_lines = ours_content.splitlines()
        dialog._current_lines = theirs_content.splitlines()

        dialog.left_panel.set_text(ours_content)
        dialog.middle_panel.set_text(ours_content)  # Start with ours
        dialog.right_panel.set_text(theirs_content)

        dialog.left_panel.title_label.setText(ours_label)
        dialog.right_panel.title_label.setText(theirs_label)

        # Create and apply aligned views
        incoming_view, result_view, current_view = create_three_way_alignment(
            dialog._incoming_lines,
            dialog._incoming_lines,  # Start with ours as result
            dialog._current_lines,
            algorithm=dialog._diff_algorithm,
        )

        dialog._incoming_view = incoming_view
        dialog._result_view = result_view
        dialog._current_view = current_view

        dialog.left_panel.set_aligned_content(incoming_view)
        dialog.middle_panel.set_aligned_content(result_view)
        dialog.right_panel.set_aligned_content(current_view)
        dialog._apply_aligned_highlighting()

    def open_word_level_merge(self, display_line: int, source_panel: str = "result") -> None:
        """
        Open word-level merge editor for the current line.

        Args:
            display_line: Display line number in the panel
            source_panel: Which panel triggered this ("left", "right", or "result")
        """
        from pygitmerge.core.virtual_line_merger import VirtualLineMerger
        from pygitmerge.ui.merge_editor import MergeEditorDialog
        from pygitmerge.ui.word_merge import DelimiterDialog

        _log.info(f"open_word_level_merge() called: display_line={display_line}")

        try:
            # Get line info
            line_info = self.get_word_merge_line_info(display_line, source_panel)
            if line_info is None:
                return
            real_line, left_line, right_line, result_line = line_info

            # Check line length
            max_length = max(len(left_line), len(right_line), len(result_line))
            if max_length < 80:
                reply = QMessageBox.question(
                    self._dialog,
                    "Word-Level Merge",
                    f"This line is relatively short ({max_length} characters).\n\n"
                    "Word-level merge is most useful for long lines.\n\nContinue anyway?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

            # Get file path
            file_path = None
            if hasattr(self._dialog, "_file_path") and self._dialog._file_path:
                file_path = (
                    Path(self._dialog._file_path)
                    if isinstance(self._dialog._file_path, str)
                    else self._dialog._file_path
                )

            # Show delimiter dialog
            delimiter_dialog = DelimiterDialog(
                ours_line=left_line,
                theirs_line=right_line,
                base_line=None,
                file_path=file_path,
                parent=self._dialog,
            )
            if delimiter_dialog.exec() != QDialog.DialogCode.Accepted:
                return

            delimiter = delimiter_dialog.get_delimiter()
            options = delimiter_dialog.get_options()

            # Create virtual merger
            virtual_merger = VirtualLineMerger(
                ours_line=left_line,
                theirs_line=right_line,
                base_line=None,
                delimiter=delimiter,
                file_path=file_path,
                **options,
            )

            # Check performance
            severity, message = virtual_merger.estimate_performance_impact()
            if severity == "critical":
                if (
                    QMessageBox.warning(
                        self._dialog,
                        "Performance Warning",
                        f"{message}\n\nContinue anyway?",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No,
                    )
                    != QMessageBox.StandardButton.Yes
                ):
                    return

            # Get virtual contents
            ours_content, _, theirs_content = virtual_merger.get_virtual_files()
            ours_label, _, theirs_label = virtual_merger.get_virtual_file_labels()

            # Create and configure dialog
            word_merge_dialog = MergeEditorDialog(parent=self._dialog)
            self.configure_word_merge_dialog(
                word_merge_dialog,
                ours_content,
                theirs_content,
                ours_label,
                theirs_label,
                file_path,
                real_line,
                delimiter,
            )

            # Show dialog and apply result
            if word_merge_dialog.exec() == QDialog.DialogCode.Accepted:
                merged_content = word_merge_dialog.get_result_text()
                merged_line = virtual_merger.join_from_content(merged_content)
                self.apply_word_merge_result(real_line, merged_line)
                _log.info(f"  Word-merge completed: {len(merged_line)} chars")

        except Exception as e:
            _log.error(f"Error opening word-level merge: {e}", exc_info=True)
            QMessageBox.critical(
                self._dialog,
                self._dialog.tr("Word-Level Merge Error"),
                self._dialog.tr("Failed:\n\n{0}").format(e),
            )

    def apply_word_merge_result(self, real_line: int, merged_line: str) -> None:
        """
        Apply the result from word-level merge back to the result panel.

        Args:
            real_line: Real line number in result
            merged_line: Merged line content (without leading whitespace)
        """
        _log.info(f"apply_word_merge_result() called: line={real_line}, length={len(merged_line)}")

        try:
            result_lines = self._dialog._get_real_result_lines()
            old_text = "\n".join(result_lines)

            if real_line < 0 or real_line >= len(result_lines):
                _log.warning(f"  Invalid line number: {real_line}")
                return

            # Get old line and extract its leading whitespace
            old_line = result_lines[real_line]
            leading_whitespace = ""
            for char in old_line:
                if char in " \t":
                    leading_whitespace += char
                else:
                    break

            # Prepend original leading whitespace to merged line
            merged_line_with_indent = leading_whitespace + merged_line

            # Replace the line
            result_lines[real_line] = merged_line_with_indent
            _log.info(f"  Preserved {len(leading_whitespace)} chars of leading whitespace")

            new_text = "\n".join(result_lines)

            # Push to undo stack
            self._dialog._push_undo(old_text, new_text, "Word-level merge")

            # Update result
            _log.info(
                f"  Replaced line {real_line}: "
                f"'{old_line[:50]}...' -> '{merged_line_with_indent[:50]}...'"
            )
            self._dialog._update_result_display(result_lines)

            _log.info("apply_word_merge_result() completed")

        except Exception as e:
            _log.error(f"Error applying word-merge result: {e}", exc_info=True)
            QMessageBox.warning(
                self._dialog,
                self._dialog.tr("Word-Merge Error"),
                self._dialog.tr("Failed to apply word-merge result:\n\n{0}").format(e),
            )

    def format_delimiter_for_display(self, delimiter: str) -> str:
        """Format delimiter for display in title."""
        if delimiter.startswith("regex:"):
            return f"regex: {delimiter[6:]}"

        special_names = {
            ",": "','",
            ";": "';'",
            "/": "'/'",
            "\\": "'\\'",
            "|": "'|'",
            ":": "':'",
            "\t": "'\\t'",
            " ": "space",
        }
        return special_names.get(delimiter, f"'{delimiter}'")
