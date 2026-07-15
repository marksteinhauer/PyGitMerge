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
Multi-File Manager - Handles multi-file conflict resolution.

This module extracts multi-file handling functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class MultiFileManager:
    """
    Manages multi-file conflict resolution.

    This class handles:
    - Creating the file sidebar UI
    - Loading multiple conflict files
    - Tracking file resolution state
    - Navigating between files
    - Saving and retrieving resolutions
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the multi-file manager.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog
        # UI elements (created by create_file_sidebar)
        self.file_sidebar: QWidget | None = None
        self.file_list: QListWidget | None = None
        self.file_progress_label: QLabel | None = None
        self.prev_file_btn: QPushButton | None = None
        self.next_file_btn: QPushButton | None = None

    def create_file_sidebar(self) -> None:
        """Create the file sidebar for multi-file mode."""
        self.file_sidebar = QWidget()
        self.file_sidebar.setMinimumWidth(200)
        self.file_sidebar.setMaximumWidth(300)

        layout = QVBoxLayout(self.file_sidebar)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # Header with progress
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)

        header_label = QLabel(self._dialog.tr("Conflict Files"))
        header_label.setStyleSheet("font-weight: bold;")
        header_layout.addWidget(header_label)

        self.file_progress_label = QLabel("0/0")
        self.file_progress_label.setStyleSheet("color: gray;")
        header_layout.addWidget(self.file_progress_label)

        layout.addWidget(header)

        # File list
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.file_list.currentRowChanged.connect(self._on_file_list_selection_changed)
        layout.addWidget(self.file_list, 1)

        # Navigation buttons
        nav_widget = QWidget()
        nav_layout = QHBoxLayout(nav_widget)
        nav_layout.setContentsMargins(0, 0, 0, 0)

        self.prev_file_btn = QPushButton(self._dialog.tr("< Prev"))
        self.prev_file_btn.setToolTip(self._dialog.tr("Previous file (Ctrl+PageUp)"))
        self.prev_file_btn.clicked.connect(self.prev_file)
        nav_layout.addWidget(self.prev_file_btn)

        self.next_file_btn = QPushButton(self._dialog.tr("Next >"))
        self.next_file_btn.setToolTip(self._dialog.tr("Next file (Ctrl+PageDown)"))
        self.next_file_btn.clicked.connect(self.next_file)
        nav_layout.addWidget(self.next_file_btn)

        layout.addWidget(nav_widget)

        # Insert sidebar at the left of the main layout
        main_layout = self._dialog.layout()
        if main_layout and main_layout.count() > 0:
            # Find the splitter (should be at index 1 or 2 depending on suggestion banner)
            for i in range(main_layout.count()):
                widget = main_layout.itemAt(i).widget()
                if isinstance(widget, QSplitter):
                    # Create a new horizontal splitter for sidebar + editor
                    outer_splitter = QSplitter(Qt.Orientation.Horizontal)
                    outer_splitter.addWidget(self.file_sidebar)

                    # Remove old splitter and add to outer
                    main_layout.removeWidget(widget)
                    outer_splitter.addWidget(widget)
                    outer_splitter.setSizes([200, 1200])

                    main_layout.insertWidget(i, outer_splitter, 1)
                    break

        # Also store reference on dialog for backward compatibility
        self._dialog.file_sidebar = self.file_sidebar
        self._dialog.file_list = self.file_list
        self._dialog.file_progress_label = self.file_progress_label
        self._dialog.prev_file_btn = self.prev_file_btn
        self._dialog.next_file_btn = self.next_file_btn

    def load_conflict_files(self, files: list[tuple[str, str, str, str]]) -> None:
        """
        Load multiple conflict files for multi-file resolution.

        Args:
            files: List of (file_path, content, base_content, incoming_branch) tuples
        """
        self._dialog._conflict_files = files
        self._dialog._file_resolved = [False] * len(files)
        self._dialog._file_resolutions = {}
        self._dialog._current_file_index = -1

        # Populate file list
        if self.file_list is not None:
            self.file_list.clear()
            for path, _, _, _ in files:
                # Extract filename from path
                filename = os.path.basename(path)
                item = QListWidgetItem(f"○ {filename}")
                item.setToolTip(path)
                self.file_list.addItem(item)

        # Update progress
        self.update_file_progress()

        # Load first file
        if files and self.file_list is not None:
            self.file_list.setCurrentRow(0)

    def _on_file_list_selection_changed(self, row: int) -> None:
        """Handle file selection change in the sidebar."""
        if row < 0 or row >= len(self._dialog._conflict_files):
            return

        # Save current file's resolution if we're switching away
        if self._dialog._current_file_index >= 0:
            self.save_current_file_resolution()

        # Load selected file
        self._dialog._current_file_index = row
        path, content, base_content, incoming_branch = self._dialog._conflict_files[row]

        # Clear undo stack for new file
        self._dialog._undo_stack.clear()
        self._dialog._update_undo_redo_buttons()

        # Load the conflict file
        self._dialog.load_conflict_file(
            content, incoming_name=incoming_branch, file_path=path, base_content=base_content
        )

        # Update window title
        filename = os.path.basename(path)
        self._dialog.setWindowTitle(
            self._dialog.tr("Merge Editor - {filename}").format(filename=filename)
        )

        # Update navigation button states
        self.update_file_navigation_buttons()

    def save_current_file_resolution(self) -> None:
        """Save the current file's resolution for later retrieval."""
        if self._dialog._current_file_index < 0:
            return

        path = self._dialog._conflict_files[self._dialog._current_file_index][0]
        resolution = self._dialog.middle_panel.get_text()
        self._dialog._file_resolutions[path] = resolution

        # Check if file is resolved (no conflict markers)
        has_markers = any(
            line.startswith(marker)
            for line in resolution.splitlines()
            for marker in ["<<<<<<<", "=======", ">>>>>>>"]
        )

        if not has_markers:
            self.mark_file_resolved(self._dialog._current_file_index)

    def mark_file_resolved(self, index: int) -> None:
        """Mark a file as resolved and update UI."""
        if index < 0 or index >= len(self._dialog._file_resolved):
            return

        if not self._dialog._file_resolved[index]:
            self._dialog._file_resolved[index] = True

            # Update file list item
            if self.file_list is not None:
                item = self.file_list.item(index)
                if item is not None:
                    path = self._dialog._conflict_files[index][0]
                    filename = os.path.basename(path)
                    item.setText(f"✓ {filename}")

            # Update progress
            self.update_file_progress()

            # Emit signal
            self._dialog.file_resolved.emit(index)

    def update_file_progress(self) -> None:
        """Update the file progress label."""
        if self.file_progress_label is None:
            return

        resolved = sum(self._dialog._file_resolved)
        total = len(self._dialog._file_resolved)
        self.file_progress_label.setText(f"{resolved}/{total}")

        # Change color based on progress
        if resolved == total and total > 0:
            self.file_progress_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.file_progress_label.setStyleSheet("color: gray;")

    def update_file_navigation_buttons(self) -> None:
        """Update prev/next file button states."""
        if self.prev_file_btn is None:
            return

        total = len(self._dialog._conflict_files)
        current = self._dialog._current_file_index

        self.prev_file_btn.setEnabled(current > 0)
        self.next_file_btn.setEnabled(current < total - 1)

    def next_file(self) -> None:
        """Navigate to the next conflict file."""
        if not self._dialog._multi_file_mode or not self._dialog._conflict_files:
            return

        if self._dialog._current_file_index < len(self._dialog._conflict_files) - 1:
            if self.file_list is not None:
                self.file_list.setCurrentRow(self._dialog._current_file_index + 1)

    def prev_file(self) -> None:
        """Navigate to the previous conflict file."""
        if not self._dialog._multi_file_mode or not self._dialog._conflict_files:
            return

        if self._dialog._current_file_index > 0:
            if self.file_list is not None:
                self.file_list.setCurrentRow(self._dialog._current_file_index - 1)

    def get_all_resolutions(self) -> dict:
        """
        Get all file resolutions.

        Returns:
            Dict mapping file paths to their resolved content.
        """
        # Save current file first
        self.save_current_file_resolution()
        return dict(self._dialog._file_resolutions)

    def are_all_files_resolved(self) -> bool:
        """Check if all files have been resolved."""
        return all(self._dialog._file_resolved)
