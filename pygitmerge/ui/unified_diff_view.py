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
Unified diff view for displaying merge conflicts in a readable format.

Shows a color-coded unified diff (like git diff) with:
- Green background for added lines
- Red background for removed lines
- Yellow background for changed lines
- Legend with tooltips
"""

import difflib
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.commands.merge_command import MergeCommand
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors


class UnifiedDiffHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for unified diff output with theme-aware colors."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_formats()

    def _setup_formats(self) -> None:
        """Setup text formats using central theme colors."""
        # Get theme-appropriate colors from central color system
        colors = get_diff_colors()

        # Format for added lines (start with +)
        self._added_format = QTextCharFormat()
        self._added_format.setBackground(colors.ADDED_BG)

        # Format for deleted lines (start with -)
        self._deleted_format = QTextCharFormat()
        self._deleted_format.setBackground(colors.DELETED_BG)

        # Format for header lines (@@ -x,y +a,b @@)
        self._header_format = QTextCharFormat()
        self._header_format.setBackground(colors.HEADER_BG)
        self._header_format.setFontWeight(QFont.Weight.Bold)

        # Format for file path lines (--- and +++)
        self._filepath_format = QTextCharFormat()
        self._filepath_format.setFontWeight(QFont.Weight.Bold)
        self._filepath_format.setForeground(colors.FILEPATH_FG)

    def refresh_colors(self) -> None:
        """Refresh colors for current theme and rehighlight all text."""
        self._setup_formats()
        # Trigger rehighlighting of entire document
        if self.document():
            self.rehighlight()

    def highlightBlock(self, text: str) -> None:
        """Highlight a text block based on diff syntax."""
        if not text:
            return

        # Header lines (@@ -x,y +a,b @@)
        if text.startswith("@@"):
            self.setFormat(0, len(text), self._header_format)
        # File path lines
        elif text.startswith("---") or text.startswith("+++"):
            self.setFormat(0, len(text), self._filepath_format)
        # Added lines (start with +, but not +++)
        elif text.startswith("+") and not text.startswith("+++"):
            self.setFormat(0, len(text), self._added_format)
        # Deleted lines (start with -, but not ---)
        elif text.startswith("-") and not text.startswith("---"):
            self.setFormat(0, len(text), self._deleted_format)
        # Context lines (start with space) - no special formatting


class UnifiedDiffView(QWidget):
    """
    Widget for displaying unified diff of merge conflicts.

    Features:
    - Read-only unified diff display
    - Color-coded highlighting (green=added, red=deleted)
    - Legend with tooltips
    - Clean, readable format
    """

    def __init__(self, merge_command: MergeCommand, parent=None):
        """
        Initialize unified diff view.

        Args:
            merge_command: MergeCommand instance
            parent: Parent widget
        """
        super().__init__(parent)

        self._merge_command = merge_command
        self._current_file: Path | None = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Header with file info and legend button
        header_layout = QHBoxLayout()

        self.file_label = QLabel(self.tr("No file selected"))
        self.file_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        header_layout.addWidget(self.file_label)

        header_layout.addStretch()

        # Legend button
        self.legend_button = QToolButton()
        self.legend_button.setText("❓ " + self.tr("Legend"))
        self.legend_button.setToolTip(self.tr("Show color explanation"))
        self.legend_button.setStyleSheet("""
            QToolButton {
                border: none;
                background: transparent;
                color: #0066cc;
                text-decoration: underline;
                padding: 2px 4px;
            }
            QToolButton:hover {
                color: #004499;
            }
        """)
        self.legend_button.clicked.connect(self._show_legend)
        header_layout.addWidget(self.legend_button)

        # "Open Merge Editor" button
        self.open_editor_button = QPushButton(self.tr("Open Merge Editor"))
        self.open_editor_button.setEnabled(False)
        self.open_editor_button.setToolTip(
            self.tr("Double-click or use this button for complete 3-way editor")
        )
        header_layout.addWidget(self.open_editor_button)

        layout.addLayout(header_layout)

        # Diff text display (read-only)
        self.diff_text = QTextEdit()
        self.diff_text.setReadOnly(True)
        self.diff_text.setPlaceholderText(
            self.tr("Select a conflict from the list to see the differences here...")
        )

        # Set configured editor font
        from pygitmerge.ui.font_utils import get_editor_font

        font = get_editor_font()
        self.diff_text.setFont(font)

        # Apply syntax highlighter
        self._highlighter = UnifiedDiffHighlighter(self.diff_text.document())

        layout.addWidget(self.diff_text)

    def load_conflict(self, file_path: Path) -> None:
        """
        Load and display unified diff for a conflicted file.

        Args:
            file_path: Path to conflicted file
        """
        try:
            self._current_file = file_path

            # Get conflict content
            conflict_content = self._merge_command.get_conflict_content(file_path)

            # Update file label
            self.file_label.setText("<b>" + self.tr("File:") + f"</b> {file_path}")

            # Generate unified diff
            diff_text = self._generate_unified_diff(
                conflict_content.ours_content or "",
                conflict_content.theirs_content or "",
                str(file_path),
            )

            # Display diff
            self.diff_text.setPlainText(diff_text)

            # Enable "Open Merge Editor" button
            self.open_editor_button.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error loading diff"),
                self.tr("Could not generate diff for {0}:\n\n{1}").format(file_path, str(e)),
            )
            self.clear()

    def _generate_unified_diff(self, ours: str, theirs: str, filename: str) -> str:
        """
        Generate unified diff between ours and theirs.

        Args:
            ours: Our version (current branch)
            theirs: Their version (incoming branch)
            filename: File name for headers

        Returns:
            Unified diff as string
        """
        # Split into lines for difflib
        ours_lines = ours.splitlines(keepends=True)
        theirs_lines = theirs.splitlines(keepends=True)

        # Generate unified diff
        diff_lines = difflib.unified_diff(
            ours_lines,
            theirs_lines,
            fromfile=f"a/{filename} (Ours - Current)",
            tofile=f"b/{filename} (Theirs - Incoming)",
            lineterm="",
            n=3,  # 3 lines of context
        )

        diff_text = "".join(diff_lines)

        if not diff_text:
            # No differences found
            return self.tr(
                "No differences found between versions.\n\n(Both versions may be identical)"
            )

        return diff_text

    def _get_legend_colors(self) -> tuple[str, str, str]:
        """Get current theme-appropriate colors for legend from central color system."""
        from pygitmerge.ui.merge_editor_components.colors import get_diff_colors

        colors = get_diff_colors()
        # Convert QColor to hex string for HTML
        return (
            colors.ADDED_BG.name(),
            colors.DELETED_BG.name(),
            colors.HEADER_BG.name(),
        )

    def _show_legend(self) -> None:
        """Show legend dialog explaining colors."""
        color_added, color_deleted, color_header = self._get_legend_colors()

        legend_html = (
            "<h3>" + self.tr("Color Legend for Unified Diff") + "</h3>"
            '<table style="border-collapse: collapse; margin-top: 10px;">'
            "<tr>"
            f'    <td style="background: {color_added}; border: 1px solid #888; width: 30px; height: 20px;">&nbsp;</td>'
            '    <td style="padding: 4px 8px;"><b>'
            + self.tr("Green (Added)")
            + "</b> - "
            + self.tr("Line was added (only in Incoming)")
            + "</td>"
            "</tr>"
            "<tr>"
            f'    <td style="background: {color_deleted}; border: 1px solid #888;">&nbsp;</td>'
            '    <td style="padding: 4px 8px;"><b>'
            + self.tr("Red (Deleted)")
            + "</b> - "
            + self.tr("Line was removed (only in Current)")
            + "</td>"
            "</tr>"
            "<tr>"
            f'    <td style="background: {color_header}; border: 1px solid #888;">&nbsp;</td>'
            '    <td style="padding: 4px 8px;"><b>'
            + self.tr("Gray (Header)")
            + "</b> - "
            + self.tr("Diff header with line position")
            + "</td>"
            "</tr>"
            "</table>"
            '<p style="margin-top: 15px;">'
            "<b>"
            + self.tr("Diff Format:")
            + "</b><br>"
            + self.tr("Lines starting with <b>+</b>: Added lines (green)")
            + "<br>"
            + self.tr("Lines starting with <b>-</b>: Removed lines (red)")
            + "<br>"
            + self.tr("Lines starting with space: Context (unchanged)")
            + "<br>"
            + self.tr("Lines starting with <b>@@</b>: Position in diff")
            + "</p>"
            '<p style="margin-top: 15px;">'
            "<b>"
            + self.tr("Tip:")
            + "</b> "
            + self.tr(
                "For simple conflicts, you can often see directly what changed. "
                "For complex conflicts, open the full Merge Editor (double-click or button)."
            )
            + "</p>"
        )

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(self.tr("Diff Legend"))
        msg_box.setTextFormat(Qt.TextFormat.RichText)
        msg_box.setText(legend_html)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.exec()

    def clear(self) -> None:
        """Clear the diff view."""
        self._current_file = None
        self.file_label.setText(self.tr("No file selected"))
        self.diff_text.clear()
        self.open_editor_button.setEnabled(False)

    def changeEvent(self, event) -> None:
        """Handle change events, including palette changes for theme switching."""
        from PyQt6.QtCore import QEvent

        if event.type() == QEvent.Type.PaletteChange:
            # Theme changed - refresh highlighter colors
            if self._highlighter:
                self._highlighter.refresh_colors()
        super().changeEvent(event)

    @property
    def current_file(self) -> Path | None:
        """Get currently displayed file path."""
        return self._current_file
