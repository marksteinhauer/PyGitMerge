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
File list widget for displaying changed files with status icons.
"""

from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import QDialog, QListWidget, QListWidgetItem, QMessageBox

from pygitmerge.models.changes import FileChange, FileStatus
from pygitmerge.ui.file_list_context_menu import FileListContextMenuBuilder


class FileListWidget(QListWidget):
    """
    Widget for displaying a list of changed files with status icons.

    Features:
    - Status icons (M/A/D/U/?)
    - Color coding by status
    - Context menu support
    - Multi-selection
    - Double-click signal

    Signals:
        file_selected(Path): Emitted when a file is selected
        file_double_clicked(Path): Emitted when a file is double-clicked
        files_selected(List[Path]): Emitted when multiple files are selected
        compare_with_head_requested(Path): Emitted when user wants to compare with HEAD
        compare_with_staged_requested(Path): Emitted when user wants to compare with staged
        compare_with_version_requested(Path): Emitted when user wants to compare with branch/commit
    """

    file_selected = pyqtSignal(Path)
    file_double_clicked = pyqtSignal(Path)
    files_selected = pyqtSignal(list)
    compare_with_head_requested = pyqtSignal(Path)
    compare_with_staged_requested = pyqtSignal(Path)
    compare_with_version_requested = pyqtSignal(Path)
    compare_with_file_requested = pyqtSignal(Path)  # Opens file compare dialog
    compare_two_files_requested = pyqtSignal(
        Path, Path
    )  # left_path, right_path - compare 2 selected files
    merge_with_file_requested = pyqtSignal(Path)  # Opens file merge dialog
    merge_two_files_requested = pyqtSignal(
        Path, Path
    )  # left_path, right_path - merge 2 selected files
    restore_conflict_requested = pyqtSignal(Path)
    view_file_content_requested = pyqtSignal(
        Path, str
    )  # path, version ("HEAD", "STAGED", "WORKDIR")
    view_file_comparison_requested = pyqtSignal(Path, str)  # path, status (M/A/D/R)
    open_in_editor_requested = pyqtSignal(Path)
    add_to_gitignore_requested = pyqtSignal(Path)
    stash_file_requested = pyqtSignal(Path)  # Stash changes for a specific file
    discard_changes_requested = pyqtSignal(object)  # FileChange - Discard changes for a file
    discard_changes_bulk_requested = pyqtSignal(list)  # list[FileChange] - no per-file confirmation
    view_file_history_requested = pyqtSignal(Path)  # emitted when user wants to view file history
    revert_timestamp_requested = pyqtSignal(Path)  # Revert timestamp for a single file
    revert_all_timestamp_requested = pyqtSignal(
        list
    )  # list[Path] - Revert all timestamp-only files

    # Status colors (matching GitHub style)
    STATUS_COLORS = {
        FileStatus.MODIFIED: QColor("#f9826c"),  # Orange
        FileStatus.ADDED: QColor("#34d058"),  # Green
        FileStatus.DELETED: QColor("#d73a49"),  # Red
        FileStatus.RENAMED: QColor("#0366d6"),  # Blue
        FileStatus.UNTRACKED: QColor("#6a737d"),  # Gray
        FileStatus.CONFLICTED: QColor("#d73a49"),  # Red (same as deleted)
    }

    def __init__(self, title: str = "Files", list_type: str = "unstaged", parent=None):
        """
        Initialize file list widget.

        Args:
            title: Title for the list
            list_type: Type of list - "unstaged", "staged", or "conflicts"
            parent: Parent widget
        """
        super().__init__(parent)

        self._title = title
        self._list_type = list_type
        self._files: list[FileChange] = []
        self._show_restore_conflict_callback = None
        self._context_menu_builder = FileListContextMenuBuilder(self)

        # Enable multi-selection
        self.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)

        # Connect signals
        self.itemSelectionChanged.connect(self._on_selection_changed)
        self.itemDoubleClicked.connect(self._on_double_clicked)

        # Enable context menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._on_context_menu)

    def set_files(self, files: list[FileChange]):
        """
        Set the list of files to display.

        Args:
            files: List of FileChange objects
        """
        self._files = files
        self._update_list()

    def clear_files(self):
        """Clear the file list."""
        self._files = []
        self.clear()

    def get_selected_file(self) -> FileChange | None:
        """
        Get the currently selected file.

        Returns:
            Selected FileChange or None
        """
        items = self.selectedItems()
        if items:
            path = items[0].data(Qt.ItemDataRole.UserRole)
            if path:
                return next((f for f in self._files if f.path == path), None)
        return None

    def get_selected_files(self) -> list[FileChange]:
        """
        Get all selected files.

        Returns:
            List of selected FileChange objects
        """
        selected = []
        for item in self.selectedItems():
            path = item.data(Qt.ItemDataRole.UserRole)
            if path:
                file_change = next((f for f in self._files if f.path == path), None)
                if file_change:
                    selected.append(file_change)
        return selected

    def _update_list(self):
        """Update the list display."""
        self.clear()

        # Sort files case-insensitively
        sorted_files = sorted(self._files, key=lambda f: str(f.path).lower())

        for file_change in sorted_files:
            # Create item text with status icon
            # Show [M*] for timestamp-only, [M~] for line-ending-only, regular icon otherwise
            if file_change.timestamp_only and file_change.status == FileStatus.MODIFIED:
                status_icon = "M*"
            elif file_change.line_ending_only and file_change.status == FileStatus.MODIFIED:
                status_icon = "M~"
            else:
                status_icon = file_change.status.value
            text = f"[{status_icon}]  {file_change.display_name}"

            item = QListWidgetItem(text)

            # Set color based on status
            # Use gray color for timestamp-only and line-ending-only changes
            if file_change.timestamp_only and file_change.status == FileStatus.MODIFIED:
                color = QColor("#6a737d")  # Gray
            elif file_change.line_ending_only and file_change.status == FileStatus.MODIFIED:
                color = QColor("#6f42c1")  # Purple for line endings
            else:
                color = self.STATUS_COLORS.get(file_change.status, QColor("#24292e"))
            item.setForeground(QBrush(color))

            # Set tooltip
            if file_change.timestamp_only:
                item.setToolTip(self.tr("Only timestamp changed - content is identical to HEAD"))
            elif file_change.line_ending_only:
                item.setToolTip(self.tr("Only line endings changed (CRLF↔LF conversion)"))
            else:
                item.setToolTip(f"{file_change.status.name.title()}: {file_change.display_name}")

            # Store file path in item data
            item.setData(Qt.ItemDataRole.UserRole, file_change.path)

            self.addItem(item)

    def _on_selection_changed(self):
        """Handle selection change."""
        selected = self.get_selected_files()
        if len(selected) == 0:
            # Emit empty list when selection is cleared
            self.files_selected.emit([])
        elif len(selected) == 1:
            self.file_selected.emit(selected[0].path)
        else:
            self.files_selected.emit([f.path for f in selected])

    def _on_double_clicked(self, item: QListWidgetItem):
        """Handle double-click."""
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            self.file_double_clicked.emit(path)

    def _on_context_menu(self, position):
        """Show context menu for file comparison."""
        self._context_menu_builder.show_context_menu(position)

    def set_restore_conflict_callback(self, callback):
        """
        Set a callback to determine if 'Restore Conflict' should be shown.

        Args:
            callback: Function that takes a Path and returns bool
        """
        self._show_restore_conflict_callback = callback

    def _on_discard_files(self, file_changes: list[FileChange]):
        """Handle discard changes for one or more files."""
        if not file_changes:
            return

        # Import here to avoid circular dependency
        from pygitmerge.ui.file_list_dialog import DiscardConfirmationDialog

        # Show confirmation dialog
        if len(file_changes) == 1:
            # Single file - use simple QMessageBox with type-aware message
            fc = file_changes[0]
            if fc.status == FileStatus.UNTRACKED:
                msg = self.tr(
                    "Are you sure you want to delete the untracked file '{name}'?\n\n"
                    "This action cannot be undone."
                ).format(name=fc.path.name)
            else:
                msg = self.tr(
                    "Are you sure you want to discard all changes to '{name}'?\n\n"
                    "This action cannot be undone."
                ).format(name=fc.path.name)
            reply = QMessageBox.question(
                self,
                self.tr("Discard Changes"),
                msg,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            skip_individual_confirmation = False
        else:
            # Multiple files - use custom scrollable dialog with FileChange objects
            dialog = DiscardConfirmationDialog(file_changes=file_changes, parent=self)
            reply = dialog.exec()
            skip_individual_confirmation = dialog.skip_individual_confirmation()

        # Check if user confirmed
        if reply not in (QMessageBox.StandardButton.Yes, QDialog.DialogCode.Accepted):
            return

        # Emit signals based on checkbox state
        if skip_individual_confirmation and len(file_changes) > 1:
            # Use bulk signal - no per-file confirmation
            self.discard_changes_bulk_requested.emit(file_changes)
        else:
            # Use individual signals - allows per-file confirmation
            for fc in file_changes:
                self.discard_changes_requested.emit(fc)
