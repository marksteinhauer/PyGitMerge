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
UnifiedDiffDialog - Side-by-side diff viewer with synchronized scrolling.

This dialog provides:
- 2-panel layout with ScintillaEditor components
- Diff-based alignment with phantom lines
- Synchronized vertical and horizontal scrolling
- Navigation between changes (Previous/Next)
- Syntax highlighting based on file extension
- Diff markers (Added/Deleted/Changed/Phantom)
"""

import logging
import os
from functools import partial

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.diff_alignment import AlignedView, create_two_way_alignment
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors
from pygitmerge.ui.merge_editor_components.constants import (
    MARKER_ADDED,
    MARKER_CHANGED,
    MARKER_DELETED,
    MARKER_PHANTOM,
    SETTINGS_SHOW_WORD_DIFF,
)
from pygitmerge.ui.merge_editor_components.scintilla_editor import ScintillaEditor
from pygitmerge.ui.merge_editor_components.word_diff_highlighter import WordDiffHighlighter

logger = logging.getLogger(__name__)


class UnifiedDiffDialog(BaseDialog):
    """
    Dialog for side-by-side file comparison with synchronized scrolling.

    Features:
    - Two ScintillaEditor panels side-by-side
    - Diff alignment with phantom lines
    - Synchronized scrolling (vertical + horizontal)
    - Navigation between changes
    - Syntax highlighting based on file extension
    """

    def __init__(
        self,
        left_content: str,
        right_content: str,
        left_label: str = "Left",
        right_label: str = "Right",
        file_path: str | None = None,
        parent=None,
    ):
        """
        Initialize unified diff dialog.

        Args:
            left_content: Content for left panel
            right_content: Content for right panel
            left_label: Label for left panel header
            right_label: Label for right panel header
            file_path: Optional file path for syntax highlighting and window title
            parent: Parent widget
        """
        # Store attributes before calling super().__init__
        self._left_content = left_content
        self._right_content = right_content
        self._left_label = left_label
        self._right_label = right_label
        self._file_path = file_path

        # Initialize base dialog with logging
        super().__init__(
            parent,
            left_label=left_label,
            right_label=right_label,
            file_path=file_path or "unknown",
        )

        # Get theme colors
        self._colors = get_diff_colors()

        # Track diff positions for navigation
        self._diff_blocks: list[int] = []  # Display rows where diffs start
        self._current_diff_index = -1

        # Flag to prevent scroll recursion
        self._syncing_scroll = False

        # Aligned views from diff alignment
        self._left_aligned: AlignedView | None = None
        self._right_aligned: AlignedView | None = None

        # Word diff state (shared setting with MergeEditor)
        settings = QSettings()
        self._show_word_diff = settings.value(SETTINGS_SHOW_WORD_DIFF, False, type=bool)

        # Set window properties
        if file_path:
            title = self.tr("Compare: {filename}").format(filename=os.path.basename(file_path))
        else:
            title = self.tr("Compare Files")
        self.setWindowTitle(title)
        self.setMinimumSize(1000, 600)
        self.resize(1200, 700)

        self._setup_ui()
        self._compute_and_display_diff()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # File path header (if provided)
        if self._file_path:
            file_label = QLabel(self.tr("<b>File:</b> {path}").format(path=self._file_path))
            file_label.setStyleSheet("font-size: 13px; padding: 5px;")
            layout.addWidget(file_label)

        # Main splitter for side-by-side panels
        self._splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel
        left_widget = self._create_panel(self._left_label, is_left=True)
        self._splitter.addWidget(left_widget)

        # Right panel
        right_widget = self._create_panel(self._right_label, is_left=False)
        self._splitter.addWidget(right_widget)

        # Equal sizes (50/50 split)
        self._splitter.setSizes([600, 600])

        layout.addWidget(self._splitter, 1)  # Stretch factor 1

        # Bottom toolbar with navigation
        bottom_layout = QHBoxLayout()

        self._prev_button = QPushButton(self.tr("< Previous"))
        self._prev_button.setToolTip(self.tr("Go to previous change (Shift+F7)"))
        self._prev_button.clicked.connect(self._on_previous)
        self._prev_button.setEnabled(False)
        bottom_layout.addWidget(self._prev_button)

        self._next_button = QPushButton(self.tr("Next >"))
        self._next_button.setToolTip(self.tr("Go to next change (F7)"))
        self._next_button.clicked.connect(self._on_next)
        self._next_button.setEnabled(False)
        bottom_layout.addWidget(self._next_button)

        self._nav_label = QLabel(self.tr("No changes"))
        self._nav_label.setStyleSheet("color: palette(mid); margin-left: 10px;")
        bottom_layout.addWidget(self._nav_label)

        # Word diff toggle button
        self._word_diff_button = QPushButton(self.tr("Word Diff"))
        self._word_diff_button.setCheckable(True)
        self._word_diff_button.setChecked(self._show_word_diff)
        self._word_diff_button.setToolTip(
            self.tr("Show inline word-level differences within changed lines")
        )
        self._word_diff_button.clicked.connect(self._toggle_word_diff)
        bottom_layout.addWidget(self._word_diff_button)

        bottom_layout.addStretch()

        close_button = QPushButton(self.tr("Close"))
        close_button.setToolTip(self.tr("Close dialog (Esc)"))
        close_button.clicked.connect(self.accept)
        bottom_layout.addWidget(close_button)

        layout.addLayout(bottom_layout)

    def _create_panel(self, label: str, is_left: bool) -> QWidget:
        """
        Create a panel with header label and ScintillaEditor.

        Args:
            label: Header label text
            is_left: True for left panel, False for right panel

        Returns:
            QWidget containing the panel
        """
        widget = QWidget()
        panel_layout = QVBoxLayout(widget)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        panel_layout.setSpacing(0)

        # Header label
        header = QLabel(f"<b>{label}</b>")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet(
            "background-color: palette(button); padding: 8px; border: 1px solid palette(mid); font-size: 12px;"
        )
        panel_layout.addWidget(header)

        # ScintillaEditor
        editor = ScintillaEditor()
        editor.setReadOnly(True)

        # Enable custom context menu for word-level diff
        editor.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        editor.customContextMenuRequested.connect(partial(self._show_context_menu, editor=editor))

        # Store reference
        if is_left:
            self._left_editor = editor
        else:
            self._right_editor = editor

        panel_layout.addWidget(editor)

        return widget

    def _compute_and_display_diff(self) -> None:
        """Compute diff alignment and display with markers."""
        # Split content into lines
        left_lines = self._left_content.splitlines()
        right_lines = self._right_content.splitlines()

        # Create aligned views
        self._left_aligned, self._right_aligned = create_two_way_alignment(left_lines, right_lines)

        # Set text in editors
        self._left_editor.setText(self._left_aligned.get_display_text())
        self._right_editor.setText(self._right_aligned.get_display_text())

        # Enable custom line numbers for phantom line support
        self._left_editor.enable_custom_line_numbers(True)
        self._right_editor.enable_custom_line_numbers(True)

        # Set line number maps
        self._left_editor.set_line_number_map(self._left_aligned.get_line_number_map())
        self._right_editor.set_line_number_map(self._right_aligned.get_line_number_map())

        # Apply syntax highlighting if file path provided
        if self._file_path:
            self._left_editor.set_lexer_for_file(self._file_path)
            self._right_editor.set_lexer_for_file(self._file_path)

        # Apply diff markers
        self._apply_diff_markers()

        # Apply word-level diff highlighting if enabled
        if self._show_word_diff:
            self._apply_word_diff()

        # Setup synchronized scrolling
        self._setup_scroll_sync()

        # Build diff positions for navigation
        self._build_diff_positions()

        # Update navigation UI
        self._update_navigation_ui()

        # Auto-scroll to first change
        if self._diff_blocks:
            self._current_diff_index = -1
            self._on_next()

    def _apply_diff_markers(self) -> None:
        """Apply diff markers (Added/Deleted/Changed/Phantom) to both editors."""
        # Get diff type maps
        left_diff_map = self._left_aligned.get_diff_type_map()
        right_diff_map = self._right_aligned.get_diff_type_map()

        # Apply markers to left editor
        for display_row, diff_type in left_diff_map.items():
            if diff_type == "added":
                self._left_editor.mark_line(display_row, MARKER_ADDED)
            elif diff_type == "deleted":
                self._left_editor.mark_line(display_row, MARKER_DELETED)
            elif diff_type == "changed":
                self._left_editor.mark_line(display_row, MARKER_CHANGED)
            elif diff_type == "phantom":
                self._left_editor.mark_line(display_row, MARKER_PHANTOM)

        # Apply markers to right editor
        for display_row, diff_type in right_diff_map.items():
            if diff_type == "added":
                self._right_editor.mark_line(display_row, MARKER_ADDED)
            elif diff_type == "deleted":
                self._right_editor.mark_line(display_row, MARKER_DELETED)
            elif diff_type == "changed":
                self._right_editor.mark_line(display_row, MARKER_CHANGED)
            elif diff_type == "phantom":
                self._right_editor.mark_line(display_row, MARKER_PHANTOM)

    def _apply_word_diff(self) -> None:
        """Apply word-level diff highlighting to both editors."""
        if self._left_aligned and self._right_aligned:
            WordDiffHighlighter.apply_word_diff_for_two_way_views(
                self._left_editor,
                self._right_editor,
                self._left_aligned,
                self._right_aligned,
            )

    def _toggle_word_diff(self, checked: bool) -> None:
        """Toggle inline word-level diff display and save preference."""
        self._show_word_diff = checked
        settings = QSettings()
        settings.setValue(SETTINGS_SHOW_WORD_DIFF, checked)

        if checked:
            self._apply_word_diff()
        else:
            # Clear word-diff indicators
            self._left_editor.clear_indicators()
            self._right_editor.clear_indicators()

    def _show_context_menu(self, pos, *, editor: ScintillaEditor) -> None:
        """Show context menu for editor at given position."""
        display_row = editor.lineAt(pos)
        if display_row < 0 or not self._left_aligned or not self._right_aligned:
            return

        # Check diff type for this row
        left_lines = self._left_aligned.lines
        right_lines = self._right_aligned.lines
        if display_row >= len(left_lines) or display_row >= len(right_lines):
            return

        left_line = left_lines[display_row]
        right_line = right_lines[display_row]

        menu = QMenu(self)

        # Word-level diff option for changed lines
        is_changed = (
            left_line.diff_type == "changed"
            and not left_line.is_phantom
            and not right_line.is_phantom
        )
        if is_changed:
            word_diff_action = menu.addAction(self.tr("Open Word-Level Diff..."))
            word_diff_action.triggered.connect(partial(self._open_word_level_diff, display_row))
            menu.addSeparator()

        # Standard context menu actions (Copy etc.)
        standard_menu = editor.createStandardContextMenu()
        for action in standard_menu.actions():
            menu.addAction(action)

        menu.exec(editor.mapToGlobal(pos))

    def _open_word_level_diff(self, display_row: int) -> None:
        """Open word-level diff dialog for a changed line."""
        from pygitmerge.core.virtual_line_merger import VirtualLineMerger
        from pygitmerge.ui.word_merge.delimiter_dialog import DelimiterDialog

        if not self._left_aligned or not self._right_aligned:
            return

        left_lines = self._left_aligned.lines
        right_lines = self._right_aligned.lines
        if display_row >= len(left_lines) or display_row >= len(right_lines):
            return

        left_content = left_lines[display_row].content
        right_content = right_lines[display_row].content

        if not left_content or not right_content:
            return

        # Show delimiter dialog
        dlg = DelimiterDialog(
            ours_line=left_content,
            theirs_line=right_content,
            base_line=None,
            parent=self,
        )
        if dlg.exec() != dlg.DialogCode.Accepted:
            return

        delimiter, options = dlg.get_delimiter_and_options()

        # Create virtual line merger
        merger = VirtualLineMerger(
            ours_line=left_content,
            theirs_line=right_content,
            base_line=None,
            delimiter=delimiter,
            preserve_whitespace=options.get("preserve_whitespace", True),
            treat_consecutive_as_one=options.get("treat_consecutive_as_one", False),
            quote_aware=options.get("quote_aware", False),
        )

        # Get virtual files (split words as lines)
        ours_virtual, _, theirs_virtual = merger.get_virtual_files()
        ours_label, _, theirs_label = merger.get_virtual_file_labels()

        # Open a new UnifiedDiffDialog with split content
        word_diff_dialog = UnifiedDiffDialog(
            left_content=ours_virtual,
            right_content=theirs_virtual,
            left_label=ours_label,
            right_label=theirs_label,
            parent=self,
        )
        word_diff_dialog.setWindowTitle(
            self.tr("Word-Level Diff (Line {line})").format(line=display_row + 1)
        )
        word_diff_dialog.exec()

    def _setup_scroll_sync(self) -> None:
        """Setup synchronized scrolling between editors."""
        # Connect vertical scroll synchronization
        self._left_editor.scroll_changed.connect(self._on_left_scroll)
        self._right_editor.scroll_changed.connect(self._on_right_scroll)

        # Connect horizontal scroll synchronization
        self._left_editor.horizontalScrollBar().valueChanged.connect(self._on_left_hscroll)
        self._right_editor.horizontalScrollBar().valueChanged.connect(self._on_right_hscroll)

    def _on_left_scroll(self, first_visible_line: int) -> None:
        """Handle left editor vertical scroll - sync to right."""
        if not self._syncing_scroll:
            self._syncing_scroll = True
            self._right_editor.set_scroll_value(first_visible_line)
            self._syncing_scroll = False

    def _on_right_scroll(self, first_visible_line: int) -> None:
        """Handle right editor vertical scroll - sync to left."""
        if not self._syncing_scroll:
            self._syncing_scroll = True
            self._left_editor.set_scroll_value(first_visible_line)
            self._syncing_scroll = False

    def _on_left_hscroll(self, value: int) -> None:
        """Handle left editor horizontal scroll - sync to right."""
        if not self._syncing_scroll:
            self._syncing_scroll = True
            self._right_editor.horizontalScrollBar().setValue(value)
            self._syncing_scroll = False

    def _on_right_hscroll(self, value: int) -> None:
        """Handle right editor horizontal scroll - sync to left."""
        if not self._syncing_scroll:
            self._syncing_scroll = True
            self._left_editor.horizontalScrollBar().setValue(value)
            self._syncing_scroll = False

    def _build_diff_positions(self) -> None:
        """Build list of diff block positions for navigation."""
        self._diff_blocks = []

        # Get diff type maps
        left_diff_map = self._left_aligned.get_diff_type_map()
        right_diff_map = self._right_aligned.get_diff_type_map()

        # Track diff blocks (continuous ranges of non-equal lines)
        in_diff_block = False
        current_block_start = -1

        for display_row in range(len(self._left_aligned)):
            left_type = left_diff_map.get(display_row, "equal")
            right_type = right_diff_map.get(display_row, "equal")

            # Consider it a diff if either side is not equal and not phantom
            is_diff_line = left_type in ("added", "deleted", "changed") or right_type in (
                "added",
                "deleted",
                "changed",
            )

            if is_diff_line:
                if not in_diff_block:
                    # Start of new diff block
                    current_block_start = display_row
                    in_diff_block = True
            else:
                if in_diff_block:
                    # End of diff block
                    self._diff_blocks.append(current_block_start)
                    in_diff_block = False

        # Handle last block if still in one
        if in_diff_block and current_block_start >= 0:
            self._diff_blocks.append(current_block_start)

    def _update_navigation_ui(self) -> None:
        """Update navigation buttons and label."""
        change_count = len(self._diff_blocks)

        if change_count == 0:
            self._nav_label.setText(self.tr("No changes"))
            self._prev_button.setEnabled(False)
            self._next_button.setEnabled(False)
        else:
            if self._current_diff_index >= 0:
                self._nav_label.setText(
                    self.tr("Change {current} of {total}").format(
                        current=self._current_diff_index + 1, total=change_count
                    )
                )
            else:
                self._nav_label.setText(self.tr("Changes: {count}").format(count=change_count))

            self._prev_button.setEnabled(True)
            self._next_button.setEnabled(True)

    def _on_previous(self) -> None:
        """Navigate to previous change."""
        if not self._diff_blocks:
            return

        self._current_diff_index -= 1
        if self._current_diff_index < 0:
            self._current_diff_index = len(self._diff_blocks) - 1

        self._scroll_to_current_diff()
        self._update_navigation_ui()

    def _on_next(self) -> None:
        """Navigate to next change."""
        if not self._diff_blocks:
            return

        self._current_diff_index += 1
        if self._current_diff_index >= len(self._diff_blocks):
            self._current_diff_index = 0

        self._scroll_to_current_diff()
        self._update_navigation_ui()

    def _scroll_to_current_diff(self) -> None:
        """Scroll both editors to the current diff position."""
        if self._current_diff_index < 0 or self._current_diff_index >= len(self._diff_blocks):
            return

        target_line = self._diff_blocks[self._current_diff_index]

        # Scroll to the line (center it in viewport if possible)
        # First, move the cursor to that line
        self._left_editor.setCursorPosition(target_line, 0)
        self._left_editor.ensureLineVisible(target_line)

        # Right editor will sync automatically via scroll signals
        # But we also explicitly set its cursor for consistency
        self._right_editor.setCursorPosition(target_line, 0)
        self._right_editor.ensureLineVisible(target_line)

    def keyPressEvent(self, event):
        """Handle keyboard shortcuts."""
        from PyQt6.QtCore import Qt

        key = event.key()
        modifiers = event.modifiers()

        # F7 - Next change
        if key == Qt.Key.Key_F7 and modifiers == Qt.KeyboardModifier.NoModifier:
            if self._diff_blocks:
                self._on_next()
            event.accept()
            return

        # Shift+F7 - Previous change
        if key == Qt.Key.Key_F7 and modifiers == Qt.KeyboardModifier.ShiftModifier:
            if self._diff_blocks:
                self._on_previous()
            event.accept()
            return

        # Esc - Close dialog
        if key == Qt.Key.Key_Escape:
            self.accept()
            event.accept()
            return

        # Call parent handler
        super().keyPressEvent(event)
