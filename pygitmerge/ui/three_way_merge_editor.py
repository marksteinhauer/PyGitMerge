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
3-Way merge editor for resolving conflicts.

Shows base, ours, theirs in side-by-side panels with result editor.
"""

from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QTextCursor
from PyQt6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.commands.merge_command import MergeCommand
from pygitmerge.models.conflict import ConflictContent
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors


class ConflictMarkerHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for conflict markers in merge resolution."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_formats()

    def _setup_formats(self):
        """Setup text formats using centralized theme-aware colors."""
        colors = get_diff_colors()

        # Format for conflict markers (<<<<<<, =======, >>>>>>>)
        self._marker_format = QTextCharFormat()
        self._marker_format.setForeground(colors.CONFLICT_MARKER_FG)
        self._marker_format.setFontWeight(QFont.Weight.Bold)
        self._marker_format.setBackground(colors.CONFLICT_MARKER_BG)

        # Format for "ours" section (between <<<<<<< and =======)
        self._ours_format = QTextCharFormat()
        self._ours_format.setBackground(colors.CONFLICT_OURS_BG)

        # Format for "theirs" section (between ======= and >>>>>>>)
        self._theirs_format = QTextCharFormat()
        self._theirs_format.setBackground(colors.CONFLICT_THEIRS_BG)

    def highlightBlock(self, text: str) -> None:
        """Highlight conflict markers in the text block."""
        # Highlight marker lines
        if text.startswith("<<<<<<<") or text.startswith("=======") or text.startswith(">>>>>>>"):
            self.setFormat(0, len(text), self._marker_format)


class ThreeWayMergeEditor(QWidget):
    """
    3-Way merge editor with side-by-side view.

    Features:
    - Base (common ancestor) view
    - Ours (current branch) view
    - Theirs (merging branch) view
    - Result editor (editable)
    - Quick action buttons (Take Ours/Theirs/Both)
    - Save resolution
    """

    # Signal emitted when conflict is resolved
    conflict_resolved = pyqtSignal(Path)  # file_path

    def __init__(self, merge_command: MergeCommand, parent=None):
        """
        Initialize 3-way merge editor.

        Args:
            merge_command: MergeCommand instance
            parent: Parent widget
        """
        super().__init__(parent)

        self._merge_command = merge_command
        self._current_file: Path | None = None
        self._conflict_content: ConflictContent | None = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)

        # File path label
        self.file_label = QLabel(self.tr("No file selected"))
        self.file_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(self.file_label)

        # Main splitter - top (3 panels) and bottom (result)
        main_splitter = QSplitter(Qt.Orientation.Vertical)

        # Top section - 3-way view
        top_widget = QWidget()
        top_layout = QHBoxLayout(top_widget)
        top_layout.setContentsMargins(0, 0, 0, 0)

        # Base panel
        base_group, self.base_text = self._create_view_panel(self.tr("Base (Common Ancestor)"))
        top_layout.addWidget(base_group)

        # Ours panel
        ours_group, self.ours_text = self._create_view_panel(self.tr("Ours (Current)"))
        top_layout.addWidget(ours_group)

        # Theirs panel
        theirs_group, self.theirs_text = self._create_view_panel(self.tr("Theirs (Incoming)"))
        top_layout.addWidget(theirs_group)

        main_splitter.addWidget(top_widget)

        # Bottom section - result editor
        result_group = QGroupBox(self.tr("Result (Editable)"))
        result_layout = QVBoxLayout(result_group)

        self.result_text = QTextEdit()
        self.result_text.setPlaceholderText(self.tr("Edit the merged result here..."))
        self._set_editor_font(self.result_text)

        result_layout.addWidget(self.result_text)

        main_splitter.addWidget(result_group)

        # Set initial sizes (3-way panels take 60%, result takes 40%)
        main_splitter.setSizes([600, 400])

        layout.addWidget(main_splitter)

        # Action buttons
        button_layout = QHBoxLayout()

        self.take_ours_button = QPushButton(self.tr("← Take Ours"))
        self.take_ours_button.setToolTip(self.tr("Use content from current branch"))
        self.take_ours_button.clicked.connect(self._on_take_ours)
        button_layout.addWidget(self.take_ours_button)

        self.take_theirs_button = QPushButton(self.tr("Take Theirs →"))
        self.take_theirs_button.setToolTip(self.tr("Use content from incoming branch"))
        self.take_theirs_button.clicked.connect(self._on_take_theirs)
        button_layout.addWidget(self.take_theirs_button)

        self.take_both_button = QPushButton(self.tr("Take Both ↕"))
        self.take_both_button.setToolTip(self.tr("Use content from both branches"))
        self.take_both_button.clicked.connect(self._on_take_both)
        button_layout.addWidget(self.take_both_button)

        button_layout.addStretch()

        self.save_button = QPushButton(self.tr("Save Resolution"))
        self.save_button.setStyleSheet("font-weight: bold;")
        self.save_button.clicked.connect(self._on_save)
        button_layout.addWidget(self.save_button)

        layout.addLayout(button_layout)

        # Initially disable all buttons
        self._set_buttons_enabled(False)

    def _create_view_panel(self, title: str) -> tuple[QGroupBox, QTextEdit]:
        """
        Create a read-only view panel.

        Args:
            title: Panel title

        Returns:
            Tuple of (GroupBox, QTextEdit)
        """
        group = QGroupBox(title)
        layout = QVBoxLayout(group)

        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        self._set_editor_font(text_edit)

        layout.addWidget(text_edit)

        return group, text_edit

    def _set_editor_font(self, text_edit: QTextEdit) -> None:
        """Set configured editor font for editor."""
        from pygitmerge.ui.font_utils import get_editor_font

        font = get_editor_font()
        text_edit.setFont(font)

    def load_conflict(self, file_path: Path) -> None:
        """
        Load a conflict for editing.

        Args:
            file_path: Path to conflicted file
        """
        try:
            self._current_file = file_path
            self._conflict_content = self._merge_command.get_conflict_content(file_path)

            # Update UI
            self.file_label.setText(f"<b>File:</b> {file_path}")

            # Load content into panels
            self.base_text.setPlainText(self._conflict_content.base_content or "(none)")
            self.ours_text.setPlainText(self._conflict_content.ours_content or "(none)")
            self.theirs_text.setPlainText(self._conflict_content.theirs_content or "(none)")

            # Load conflicted content into result (with markers)
            self.result_text.setPlainText(self._conflict_content.conflicted_content)

            # Highlight conflict markers in result
            self._highlight_conflict_markers()

            # Enable buttons
            self._set_buttons_enabled(True)

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Loading Conflict"),
                self.tr("Failed to load conflict for {path}:\n\n{error}").format(
                    path=str(file_path), error=str(e)
                ),
            )

    def _highlight_conflict_markers(self) -> None:
        """Highlight conflict markers in result text."""
        # Apply syntax highlighter for conflict markers
        if not hasattr(self, "_highlighter"):
            self._highlighter = ConflictMarkerHighlighter(self.result_text.document())

        # Scroll to first conflict marker
        cursor = self.result_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        self.result_text.setTextCursor(cursor)

        # Find first <<<<<<< (find() automatically updates cursor position)
        if self.result_text.find("<<<<<<<"):
            self.result_text.ensureCursorVisible()

    def _on_take_ours(self) -> None:
        """Handle Take Ours button."""
        if self._conflict_content and self._conflict_content.ours_content:
            self.result_text.setPlainText(self._conflict_content.ours_content)

    def _on_take_theirs(self) -> None:
        """Handle Take Theirs button."""
        if self._conflict_content and self._conflict_content.theirs_content:
            self.result_text.setPlainText(self._conflict_content.theirs_content)

    def _on_take_both(self) -> None:
        """Handle Take Both button."""
        if self._conflict_content:
            ours = self._conflict_content.ours_content or ""
            theirs = self._conflict_content.theirs_content or ""
            combined = ours + "\n" + theirs
            self.result_text.setPlainText(combined)

    def _on_save(self) -> None:
        """Handle Save Resolution button."""
        if not self._current_file:
            return

        # Get resolved content
        resolved_content = self.result_text.toPlainText()

        # Confirm if still has conflict markers
        if "<<<<<<" in resolved_content or ">>>>>>>" in resolved_content:
            reply = QMessageBox.question(
                self,
                self.tr("Conflict Markers Present"),
                self.tr(
                    "The resolved content still contains conflict markers.\n\n"
                    "Are you sure you want to save?"
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )

            if reply != QMessageBox.StandardButton.Yes:
                return

        try:
            # Resolve conflict
            self._merge_command.resolve_conflict_manual(self._current_file, resolved_content)

            QMessageBox.information(
                self,
                self.tr("Conflict Resolved"),
                self.tr("Successfully resolved conflict in:\n{path}").format(
                    path=str(self._current_file)
                ),
            )

            # Emit signal
            self.conflict_resolved.emit(self._current_file)

            # Clear editor
            self.clear()

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Saving Resolution"),
                self.tr("Failed to save resolution:\n\n{error}").format(error=str(e)),
            )

    def _set_buttons_enabled(self, enabled: bool) -> None:
        """Enable/disable action buttons."""
        self.take_ours_button.setEnabled(enabled)
        self.take_theirs_button.setEnabled(enabled)
        self.take_both_button.setEnabled(enabled)
        self.save_button.setEnabled(enabled)

    def clear(self) -> None:
        """Clear editor."""
        self._current_file = None
        self._conflict_content = None

        self.file_label.setText(self.tr("No file selected"))
        self.base_text.clear()
        self.ours_text.clear()
        self.theirs_text.clear()
        self.result_text.clear()

        self._set_buttons_enabled(False)
