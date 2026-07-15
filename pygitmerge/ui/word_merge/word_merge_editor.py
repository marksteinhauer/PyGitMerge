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
Word-Level Merge Editor Window.

This module provides a specialized editor window for word-level merging.
It wraps the standard MergeEditor but works with virtual files created
from split lines.
"""

from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.virtual_line_merger import VirtualLineMerger
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.merge_editor import MergeEditorDialog
from pygitmerge.utils.logging_config import get_logger

logger = get_logger(__name__)


class WordMergeEditor(BaseDialog):
    """
    Word-Level Merge Editor Window.

    This editor splits a long line by delimiter and presents each word
    as a separate line for easier comparison and merging.

    Features:
    - Reuses full MergeEditor functionality
    - Breadcrumb navigation showing context
    - Word statistics display
    - "Back to Line" navigation
    - Automatic joining on save

    Signals:
        word_merge_completed: Emitted when merge is saved (line_number: int, merged_line: str)
        cancelled: Emitted when user cancels
    """

    word_merge_completed = pyqtSignal(int, str)  # line_number, merged_line
    cancelled = pyqtSignal()

    def __init__(
        self,
        virtual_merger: VirtualLineMerger,
        line_number: int,
        file_path: Path | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize word-merge editor.

        Args:
            virtual_merger: VirtualLineMerger instance with split lines
            line_number: Line number in original file
            file_path: Optional file path for context
            parent: Parent widget
        """
        self._virtual_merger = virtual_merger
        self._line_number = line_number
        self._file_path = file_path
        self._merge_editor: MergeEditorDialog | None = None

        super().__init__(
            parent,
            line_number=line_number,
            delimiter=virtual_merger.delimiter,
            word_count=len(virtual_merger.ours_words),
        )

        self.setModal(True)
        self._setup_ui()
        self._load_merge_editor()

    def _setup_ui(self):
        """Setup dialog UI."""
        # Window title
        file_name = self._file_path.name if self._file_path else "file"
        self.setWindowTitle(self.tr("Word-Level Merge - {0}").format(file_name))

        # Set size
        self.setMinimumSize(1200, 800)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header bar with breadcrumb and buttons
        header = self._create_header()
        layout.addWidget(header)

        # Merge editor will be added here
        self._editor_container = QWidget()
        editor_layout = QVBoxLayout(self._editor_container)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._editor_container)

        # Footer/Status bar
        footer = self._create_footer()
        layout.addWidget(footer)

    def _create_header(self) -> QWidget:
        """Create header bar with breadcrumb and actions."""
        header = QWidget()
        header.setStyleSheet("QWidget { background-color: palette(base); }")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(10, 5, 10, 5)

        # Breadcrumb
        file_name = self._file_path.name if self._file_path else "file"
        delimiter_display = self._format_delimiter(self._virtual_merger.delimiter)

        breadcrumb = QLabel(
            f"<b>{file_name}</b> › Line {self._line_number} › "
            f"Word-Merge (delimiter: {delimiter_display})"
        )
        breadcrumb.setStyleSheet("font-size: 11pt;")
        layout.addWidget(breadcrumb)

        layout.addStretch()

        # Change Delimiter button
        self._change_delimiter_button = QPushButton(self.tr("Change Delimiter"))
        self._change_delimiter_button.setToolTip(
            self.tr("Change the delimiter and re-split the line")
        )
        self._change_delimiter_button.clicked.connect(self._on_change_delimiter)
        layout.addWidget(self._change_delimiter_button)

        # Back to Line button
        self._back_button = QPushButton(self.tr("Back to Line View"))
        self._back_button.setToolTip(self.tr("Close word-merge editor without saving (Esc)"))
        self._back_button.clicked.connect(self._on_back_to_line)
        layout.addWidget(self._back_button)

        return header

    def _create_footer(self) -> QWidget:
        """Create footer/status bar."""
        footer = QWidget()
        footer.setStyleSheet(
            "QWidget { background-color: palette(base); border-top: 1px solid palette(mid); }"
        )
        layout = QHBoxLayout(footer)
        layout.setContentsMargins(10, 5, 10, 5)

        # Statistics label
        self._stats_label = QLabel()
        self._update_stats_label()
        layout.addWidget(self._stats_label)

        layout.addStretch()

        # Save button
        self._save_button = QPushButton(self.tr("Save && Apply"))
        self._save_button.setToolTip(
            self.tr("Join words and apply result to original line (Ctrl+S)")
        )
        self._save_button.clicked.connect(self._on_save)
        self._save_button.setDefault(True)
        layout.addWidget(self._save_button)

        return footer

    def _load_merge_editor(self):
        """Load the merge editor with virtual file contents."""
        # Get virtual file contents
        ours_content, base_content, theirs_content = self._virtual_merger.get_virtual_files()
        ours_label, base_label, theirs_label = self._virtual_merger.get_virtual_file_labels()

        # Check performance impact
        severity, message = self._virtual_merger.estimate_performance_impact()
        if severity == "critical":
            from PyQt6.QtWidgets import QMessageBox

            result = QMessageBox.warning(
                self,
                "Performance Warning",
                f"{message}\n\nDo you want to continue anyway?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if result != QMessageBox.StandardButton.Yes:
                self.reject()
                return

        # Create merge editor with correct API
        self._merge_editor = MergeEditorDialog(parent=self)

        # Mark as word-merge mode to disable "Open Word-Level Merge..." in context menu
        self._merge_editor._is_word_merge_mode = True

        # Set the content using the internal API (like in test code)
        self._merge_editor._incoming_lines = ours_content.splitlines()
        self._merge_editor._current_lines = theirs_content.splitlines()

        # Create aligned views for proper diff tracking and context menu functionality
        from pygitmerge.core.diff_alignment import create_three_way_alignment

        # CRITICAL: Result starts EMPTY to enable both "Use Left Block" and "Use Right Block"
        # - result = []: differs from both incoming (ours) and current (theirs)
        # - All lines will be marked as "phantom" or "added" in result
        # - This allows BOTH "Use Left Block" and "Use Right Block" context menu options
        # - User starts with empty result and can selectively copy from either side
        result_initial_lines = []

        # Create three-way alignment
        incoming_view, result_view, current_view = create_three_way_alignment(
            self._merge_editor._incoming_lines,  # ours (left panel)
            result_initial_lines,  # empty (starting point for result/middle panel)
            self._merge_editor._current_lines,  # theirs (right panel)
            algorithm="myers",
        )

        # Store aligned views in the merge editor (required for context menu functionality)
        self._merge_editor._incoming_view = incoming_view
        self._merge_editor._result_view = result_view
        self._merge_editor._current_view = current_view

        # Store original views for Restore Block functionality
        self._merge_editor._original_incoming_view = incoming_view
        self._merge_editor._original_current_view = current_view

        # Compute original diff mappings for Restore Block functionality
        self._merge_editor._compute_original_diff_mappings()

        # Set aligned content in panels
        self._merge_editor.left_panel.set_aligned_content(incoming_view)
        self._merge_editor.middle_panel.set_aligned_content(result_view)
        self._merge_editor.right_panel.set_aligned_content(current_view)

        # Set panel titles
        self._merge_editor.left_panel.title_label.setText(ours_label)
        self._merge_editor.right_panel.title_label.setText(theirs_label)

        # Apply diff highlighting using aligned views
        self._merge_editor._apply_aligned_highlighting()

        # Add merge editor to container
        editor_layout = self._editor_container.layout()
        if editor_layout:
            editor_layout.addWidget(self._merge_editor)

        logger.info(
            f"Loaded word-merge editor: line={self._line_number}, "
            f"delimiter={self._virtual_merger.delimiter!r}, "
            f"words=ours:{len(self._virtual_merger.ours_words)}, "
            f"theirs:{len(self._virtual_merger.theirs_words)}"
        )

    def _format_delimiter(self, delimiter: str) -> str:
        """Format delimiter for display."""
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

    def _update_stats_label(self):
        """Update statistics label."""
        stats = self._virtual_merger.get_stats()

        # Build stats text
        parts = [
            f"<b>Words:</b> Ours={stats.ours_count}",
            f"Theirs={stats.theirs_count}",
        ]

        if stats.base_count > 0:
            parts.insert(1, f"Base={stats.base_count}")

        if stats.result_count > 0:
            parts.append(f"<span style='color: #0066cc;'>Result={stats.result_count}</span>")

        if stats.changed_count > 0:
            parts.append(f"<span style='color: #cc6600;'>Changed≈{stats.changed_count}</span>")

        stats_text = " | ".join(parts)
        self._stats_label.setText(stats_text)

    def _on_save(self):
        """Handle save button click."""
        if not self._merge_editor:
            return

        # Get merged content from editor
        merged_content = self._merge_editor.get_result_text()

        # Join back to single line
        merged_line = self._virtual_merger.join_from_content(merged_content)

        # Update stats
        self._update_stats_label()

        # Emit signal
        self.word_merge_completed.emit(self._line_number, merged_line)

        logger.info(
            f"Word-merge saved: line={self._line_number}, "
            f"result_length={len(merged_line)}, "
            f"result_words={self._virtual_merger.result_words}"
        )

        # Close dialog
        self.accept()

    def _on_back_to_line(self):
        """Handle back to line button click."""
        self.cancelled.emit()
        self.reject()

    def _on_change_delimiter(self):
        """Handle change delimiter button click."""
        # This would reopen the delimiter dialog
        # For MVP, we'll show a simple message
        from PyQt6.QtWidgets import QMessageBox

        QMessageBox.information(
            self,
            "Change Delimiter",
            "Changing delimiter after opening is not yet implemented.\n\n"
            "Please close this editor and reopen with a different delimiter.",
        )

    def keyPressEvent(self, event):
        """Handle key press events."""
        # Escape = back to line
        if event.key() == Qt.Key.Key_Escape:
            self._on_back_to_line()
            event.accept()
            return

        # Ctrl+S = save
        if event.key() == Qt.Key.Key_S and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self._on_save()
            event.accept()
            return

        super().keyPressEvent(event)

    def get_merged_line(self) -> str | None:
        """
        Get the merged line result.

        This can be called after the dialog closes to retrieve the result
        without using the signal.

        Returns:
            Merged line or None if cancelled
        """
        if self.result() == QDialog.DialogCode.Accepted and self._merge_editor:
            merged_content = self._merge_editor.get_result_text()
            return self._virtual_merger.join_from_content(merged_content)
        return None
