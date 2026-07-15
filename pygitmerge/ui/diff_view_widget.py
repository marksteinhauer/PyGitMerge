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
Diff view widget for displaying file changes.
"""

from PyQt6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QTextDocument
from PyQt6.QtWidgets import QPlainTextEdit

from pygitmerge.ui.font_utils import get_editor_font
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors, is_dark_theme


class DiffSyntaxHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for diff text."""

    def __init__(self, parent: QTextDocument, dark_theme: bool = False):
        """Initialize highlighter."""
        super().__init__(parent)
        self._dark_theme = dark_theme
        self._setup_formats()

    def _setup_formats(self):
        """Setup text formats based on theme using centralized color definitions."""
        # Get theme-aware diff colors
        diff_colors = get_diff_colors()

        # Added lines (use CHAR_ADDED for foreground, ADDED_BG for background)
        self.added_format = QTextCharFormat()
        self.added_format.setForeground(diff_colors.CHAR_ADDED)
        self.added_format.setBackground(diff_colors.ADDED_BG)

        # Removed lines (use CHAR_DELETED for foreground, DELETED_BG for background)
        self.removed_format = QTextCharFormat()
        self.removed_format.setForeground(diff_colors.CHAR_DELETED)
        self.removed_format.setBackground(diff_colors.DELETED_BG)

        # File headers (use FILEPATH_FG for consistency)
        self.header_format = QTextCharFormat()
        self.header_format.setForeground(diff_colors.FILEPATH_FG)
        self.header_format.setFontWeight(QFont.Weight.Bold)

        # Hunk headers (use HEADER_BG for background, FILEPATH_FG for foreground)
        self.hunk_format = QTextCharFormat()
        self.hunk_format.setForeground(diff_colors.FILEPATH_FG)
        self.hunk_format.setFontWeight(QFont.Weight.Bold)
        self.hunk_format.setBackground(diff_colors.HEADER_BG)

        # Context lines (use MARGIN_FG for subtle color)
        self.context_format = QTextCharFormat()
        self.context_format.setForeground(diff_colors.MARGIN_FG)

    def set_dark_theme(self, dark: bool):
        """Update theme and re-highlight."""
        if self._dark_theme != dark:
            self._dark_theme = dark
            self._setup_formats()
            self.rehighlight()

    def highlightBlock(self, text: str):
        """Highlight a single line of diff text."""
        if not text:
            return

        # Check what kind of line this is
        if text.startswith("+++") or text.startswith("---"):
            # File header
            self.setFormat(0, len(text), self.header_format)
        elif text.startswith("@@"):
            # Hunk header
            self.setFormat(0, len(text), self.hunk_format)
        elif text.startswith("+"):
            # Added line
            self.setFormat(0, len(text), self.added_format)
        elif text.startswith("-"):
            # Removed line
            self.setFormat(0, len(text), self.removed_format)
        elif text.startswith("diff --git") or text.startswith("index "):
            # Git header
            self.setFormat(0, len(text), self.header_format)
        else:
            # Context line
            self.setFormat(0, len(text), self.context_format)


class DiffViewWidget(QPlainTextEdit):
    """
    Widget for displaying file diffs.

    Features:
    - Syntax highlighting for diff text
    - Read-only display
    - Monospace font
    - Line wrapping disabled
    - Theme-aware colors
    """

    def __init__(self, parent=None):
        """Initialize diff view widget."""
        super().__init__(parent)

        # Make read-only
        self.setReadOnly(True)

        # Set configured editor font
        font = get_editor_font()
        self.setFont(font)

        # Disable line wrapping for diffs
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        # Set up syntax highlighter with theme detection
        self._dark_theme = is_dark_theme()
        self.highlighter = DiffSyntaxHighlighter(self.document(), self._dark_theme)

        # Set placeholder text
        self.setPlaceholderText(self.tr("Select a file to view diff"))

        # Listen for editor settings changes
        from pygitmerge.utils.editor_settings import get_editor_settings

        get_editor_settings().settings_changed.connect(self.apply_editor_settings)

    def apply_editor_settings(self) -> None:
        """Re-read font settings from EditorSettings and apply them."""
        font = get_editor_font()
        self.setFont(font)

    def changeEvent(self, event):
        """Handle change events including palette changes."""
        from PyQt6.QtCore import QEvent

        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            # Theme changed - update highlighter
            new_dark = is_dark_theme()
            if new_dark != self._dark_theme:
                self._dark_theme = new_dark
                self.highlighter.set_dark_theme(new_dark)

    def set_diff(self, diff_text: str):
        """
        Set the diff text to display.

        Args:
            diff_text: Unified diff text
        """
        if diff_text:
            self.setPlainText(diff_text)
        else:
            self.clear()
            self.setPlaceholderText(self.tr("No changes to display"))

    def clear_diff(self):
        """Clear the diff view."""
        self.clear()
        self.setPlaceholderText(self.tr("Select a file to view diff"))
