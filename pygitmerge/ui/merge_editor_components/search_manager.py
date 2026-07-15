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
Search Manager for the Merge Editor.

This module provides search/find functionality for the three-way merge editor,
including incremental search, match highlighting, and navigation between matches.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
)

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog


class SearchManager:
    """
    Manages search/find functionality for the merge editor.

    Provides:
    - Incremental search with highlighting
    - Case-sensitive/insensitive search
    - Navigation between matches (next/prev)
    - Search bar UI creation and management
    """

    def __init__(self, dialog: MergeEditorDialog) -> None:
        """
        Initialize the SearchManager.

        Args:
            dialog: The parent MergeEditorDialog instance.
        """
        self._dialog = dialog
        self._search_bar: QFrame | None = None
        self._search_input: QLineEdit | None = None
        self._search_count_label: QLabel | None = None
        self._search_case_sensitive: QCheckBox | None = None
        self._search_matches: list[tuple[int, int, int]] = []  # (line, start, end)
        self._current_match_index = -1

    def create_search_bar(self) -> QFrame:
        """
        Create and return the search bar widget.

        Returns:
            The configured search bar QFrame widget.
        """
        self._search_bar = QFrame()
        self._search_bar.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        self._search_bar.setStyleSheet("""
            QFrame {
                background-color: palette(window);
                border: 1px solid palette(mid);
                border-radius: 4px;
                padding: 2px;
            }
        """)

        layout = QHBoxLayout(self._search_bar)
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(4)

        # Search icon/label
        search_label = QLabel(self._dialog.tr("Find:"))
        layout.addWidget(search_label)

        # Search input
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText(self._dialog.tr("Search in result panel..."))
        self._search_input.setMinimumWidth(200)
        self._search_input.textChanged.connect(self._on_search_text_changed)
        self._search_input.returnPressed.connect(self.find_next)
        layout.addWidget(self._search_input)

        # Match count label
        self._search_count_label = QLabel("")
        self._search_count_label.setMinimumWidth(60)
        self._search_count_label.setStyleSheet("color: gray;")
        layout.addWidget(self._search_count_label)

        # Case sensitive checkbox
        self._search_case_sensitive = QCheckBox(self._dialog.tr("Aa"))
        self._search_case_sensitive.setToolTip(self._dialog.tr("Case sensitive search"))
        self._search_case_sensitive.toggled.connect(self._on_search_text_changed)
        layout.addWidget(self._search_case_sensitive)

        # Prev/Next buttons
        prev_btn = QPushButton("◀")
        prev_btn.setFixedWidth(30)
        prev_btn.setToolTip(self._dialog.tr("Previous match (Shift+Enter)"))
        prev_btn.clicked.connect(self.find_prev)
        layout.addWidget(prev_btn)

        next_btn = QPushButton("▶")
        next_btn.setFixedWidth(30)
        next_btn.setToolTip(self._dialog.tr("Next match (Enter)"))
        next_btn.clicked.connect(self.find_next)
        layout.addWidget(next_btn)

        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedWidth(24)
        close_btn.setToolTip(self._dialog.tr("Close search bar (Escape)"))
        close_btn.clicked.connect(self.hide_search_bar)
        layout.addWidget(close_btn)

        layout.addStretch()

        return self._search_bar

    def toggle_search_bar(self) -> None:
        """Toggle the search bar visibility."""
        if self._search_bar is None:
            return

        if self._search_bar.isVisible():
            self.hide_search_bar()
        else:
            self.show_search_bar()

    def show_search_bar(self) -> None:
        """Show the search bar and focus the input."""
        if self._search_bar is None or self._search_input is None:
            return

        self._search_bar.show()
        self._search_input.setFocus()
        self._search_input.selectAll()

        # If there's selected text in the editor, use it as search term
        editor = self._dialog.middle_panel.editor
        if editor.hasSelectedText():
            selected = editor.selectedText()
            if selected and len(selected) < 100:  # Reasonable length
                self._search_input.setText(selected)
                self._search_input.selectAll()

    def hide_search_bar(self) -> None:
        """Hide the search bar and clear highlights."""
        if self._search_bar is None or self._search_count_label is None:
            return

        self._search_bar.hide()
        self._clear_search_highlights()
        self._search_matches = []
        self._current_match_index = -1
        self._search_count_label.setText("")
        self._dialog.middle_panel.editor.setFocus()

    def _on_search_text_changed(self, _=None) -> None:
        """Handle search text changes - perform incremental search."""
        if self._search_input is None or self._search_count_label is None:
            return

        search_text = self._search_input.text()

        # Clear previous highlights
        self._clear_search_highlights()
        self._search_matches = []
        self._current_match_index = -1

        if not search_text:
            self._search_count_label.setText("")
            return

        # Search in the result panel
        editor = self._dialog.middle_panel.editor
        text = editor.text()

        # Find all matches
        case_sensitive = (
            self._search_case_sensitive.isChecked() if self._search_case_sensitive else False
        )

        # Use line-by-line search
        lines = text.split("\n")
        for line_num, line in enumerate(lines):
            pos = 0
            search_line = line if case_sensitive else line.lower()
            search_term = search_text if case_sensitive else search_text.lower()

            while True:
                idx = search_line.find(search_term, pos)
                if idx == -1:
                    break
                self._search_matches.append((line_num, idx, idx + len(search_text)))
                pos = idx + 1

        # Update count label
        if self._search_matches:
            self._search_count_label.setText(
                self._dialog.tr("{count} found").format(count=len(self._search_matches))
            )
            self._search_count_label.setStyleSheet("color: gray;")
            # Jump to first match
            self._current_match_index = 0
            self._highlight_current_match()
        else:
            self._search_count_label.setText(self._dialog.tr("No matches"))
            self._search_count_label.setStyleSheet("color: red;")

    def _highlight_current_match(self) -> None:
        """Highlight the current match and scroll to it."""
        if not self._search_matches or self._current_match_index < 0:
            return

        match = self._search_matches[self._current_match_index]
        line, start, end = match

        # Select the match in the editor
        editor = self._dialog.middle_panel.editor
        editor.setSelection(line, start, line, end)

        # Ensure the line is visible
        editor.ensureLineVisible(line)

        # Scroll all panels to the same line
        scroll_line = max(0, line - 5)
        self._dialog.left_panel.set_scroll_value(scroll_line)
        self._dialog.middle_panel.set_scroll_value(scroll_line)
        self._dialog.right_panel.set_scroll_value(scroll_line)

        # Update count label with current position
        if self._search_count_label:
            total = len(self._search_matches)
            current = self._current_match_index + 1
            self._search_count_label.setText(f"{current}/{total}")

    def _clear_search_highlights(self) -> None:
        """Clear all search highlighting."""
        # Clear selection in result panel
        editor = self._dialog.middle_panel.editor
        line, col = editor.getCursorPosition()
        editor.setSelection(line, col, line, col)  # Clear selection

    def find_next(self) -> None:
        """Find the next match."""
        if not self._search_matches:
            return

        self._current_match_index = (self._current_match_index + 1) % len(self._search_matches)
        self._highlight_current_match()

    def find_prev(self) -> None:
        """Find the previous match."""
        if not self._search_matches:
            return

        self._current_match_index = (self._current_match_index - 1) % len(self._search_matches)
        self._highlight_current_match()

    @property
    def search_bar(self) -> QFrame | None:
        """Return the search bar widget."""
        return self._search_bar
