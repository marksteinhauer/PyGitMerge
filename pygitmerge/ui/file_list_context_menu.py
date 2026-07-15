# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Context menu builder for FileListWidget.

This module extracts context menu building logic from FileListWidget.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtCore import QObject, Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMenu

from pygitmerge.models.changes import FileStatus

if TYPE_CHECKING:
    from PyQt6.QtCore import QPoint

    from pygitmerge.ui.file_list_widget import FileListWidget


class FileListContextMenuBuilder(QObject):
    """
    Builds context menus for FileListWidget.

    This class handles:
    - Building menus based on file status and list type
    - Adding appropriate actions (compare, merge, view, etc.)
    - Connecting signals for each action
    """

    def __init__(self, widget: FileListWidget):
        """
        Initialize the context menu builder.

        Args:
            widget: The FileListWidget instance
        """
        super().__init__(widget)
        self._widget = widget

    def show_context_menu(self, position: QPoint) -> None:
        """Show context menu at the given position."""
        file_change = self._widget.get_selected_file()
        if not file_change:
            return

        menu = QMenu(self._widget)

        # View File Comparison (side-by-side dialog)
        self._add_view_comparison_action(menu, file_change)

        # Compare actions
        self._add_compare_actions(menu, file_change)

        # Merge actions
        self._add_merge_actions(menu, file_change)

        # View File History
        self._add_history_action(menu, file_change)

        # View file content submenu
        self._add_view_content_submenu(menu, file_change)

        # Restore Conflict action
        self._add_restore_conflict_action(menu, file_change)

        # Open in Editor / Merge Editor
        self._add_editor_actions(menu, file_change)

        # Add to .gitignore
        self._add_gitignore_action(menu, file_change)

        # Stash option
        self._add_stash_action(menu, file_change)

        # Discard changes option
        self._add_discard_action(menu)

        # Revert timestamp actions
        self._add_revert_timestamp_actions(menu)

        if menu.actions():
            menu.exec(self._widget.mapToGlobal(position))

    # --- Helper methods for adding action groups ---

    def _add_view_comparison_action(self, menu: QMenu, file_change) -> None:
        """Add view file comparison action for modified/added/deleted files."""
        if (
            self._widget._list_type in ("unstaged", "staged")
            and file_change.status != FileStatus.UNTRACKED
        ):
            status_char = file_change.status.value
            action = QAction(self.tr("View File Comparison..."), self._widget)
            action.setToolTip(self.tr("Open side-by-side comparison dialog"))
            action.triggered.connect(
                lambda: self._widget.view_file_comparison_requested.emit(
                    file_change.path, status_char
                )
            )
            menu.addAction(action)
            menu.addSeparator()

    def _add_compare_actions(self, menu: QMenu, file_change) -> None:
        """Add compare with HEAD/staged/version/file actions."""
        list_type = self._widget._list_type

        # Compare with HEAD
        if list_type in ("unstaged", "staged"):
            action = QAction(self.tr("Compare with HEAD"), self._widget)
            action.triggered.connect(
                lambda: self._widget.compare_with_head_requested.emit(file_change.path)
            )
            menu.addAction(action)

        # Compare with Staged (only for unstaged files)
        if list_type == "unstaged" and file_change.status != FileStatus.UNTRACKED:
            action = QAction(self.tr("Compare with Staged"), self._widget)
            action.triggered.connect(
                lambda: self._widget.compare_with_staged_requested.emit(file_change.path)
            )
            menu.addAction(action)

        # Compare with Branch/Commit
        if list_type in ("unstaged", "staged"):
            action = QAction(self.tr("Compare with Branch/Commit..."), self._widget)
            action.triggered.connect(
                lambda: self._widget.compare_with_version_requested.emit(file_change.path)
            )
            menu.addAction(action)

        # Compare with Another File or Compare Selected Files
        if list_type in ("unstaged", "staged"):
            selected_files = self._get_selected_file_paths()

            if len(selected_files) == 2:
                left_file, right_file = selected_files[0], selected_files[1]
                action = QAction(self.tr("Compare Files"), self._widget)
                action.setToolTip(self.tr("Compare the two selected files"))
                action.triggered.connect(
                    lambda *args, lf=left_file, rf=right_file: (
                        self._widget.compare_two_files_requested.emit(lf, rf)
                    )
                )
                menu.addAction(action)
            else:
                action = QAction(self.tr("Compare with Another File..."), self._widget)
                action.setToolTip(self.tr("Open file compare dialog to select another file"))
                action.triggered.connect(
                    lambda: self._widget.compare_with_file_requested.emit(file_change.path)
                )
                menu.addAction(action)

    def _add_merge_actions(self, menu: QMenu, file_change) -> None:
        """Add merge with file actions."""
        if self._widget._list_type not in ("unstaged", "staged"):
            return

        menu.addSeparator()
        selected_files = self._get_selected_file_paths()

        if len(selected_files) == 2:
            left_file, right_file = selected_files[0], selected_files[1]
            action = QAction(self.tr("Merge Files"), self._widget)
            action.setToolTip(self.tr("Merge the two selected files"))
            action.triggered.connect(
                lambda *args, lf=left_file, rf=right_file: (
                    self._widget.merge_two_files_requested.emit(lf, rf)
                )
            )
            menu.addAction(action)
        else:
            action = QAction(self.tr("Merge with Another File..."), self._widget)
            action.setToolTip(self.tr("Open file merge dialog to select another file"))
            action.triggered.connect(
                lambda: self._widget.merge_with_file_requested.emit(file_change.path)
            )
            menu.addAction(action)

    def _add_history_action(self, menu: QMenu, file_change) -> None:
        """Add view file history action."""
        menu.addSeparator()
        action = QAction(self.tr("📜 View File History..."), self._widget)
        action.setToolTip(self.tr("View complete commit history for this file (Ctrl+H)"))
        action.triggered.connect(
            lambda: self._widget.view_file_history_requested.emit(file_change.path)
        )
        action.setShortcut("Ctrl+H")
        menu.addAction(action)

    def _add_view_content_submenu(self, menu: QMenu, file_change) -> None:
        """Add view file content submenu."""
        if self._widget._list_type not in ("unstaged", "staged"):
            return

        menu.addSeparator()
        view_menu = menu.addMenu(self.tr("View File Content"))

        # View HEAD version
        action = QAction(self.tr("HEAD Version"), self._widget)
        action.setToolTip(self.tr("View the file as it is in HEAD (last commit)"))
        action.triggered.connect(
            lambda: self._widget.view_file_content_requested.emit(file_change.path, "HEAD")
        )
        view_menu.addAction(action)

        # View Staged version
        if file_change.status != FileStatus.UNTRACKED:
            action = QAction(self.tr("Staged Version"), self._widget)
            action.setToolTip(self.tr("View the file as it is in the staging area"))
            action.triggered.connect(
                lambda: self._widget.view_file_content_requested.emit(file_change.path, "STAGED")
            )
            view_menu.addAction(action)

        # View Working Directory version
        action = QAction(self.tr("Working Directory Version"), self._widget)
        action.setToolTip(self.tr("View the current file in the working directory"))
        action.triggered.connect(
            lambda: self._widget.view_file_content_requested.emit(file_change.path, "WORKDIR")
        )
        view_menu.addAction(action)

    def _add_restore_conflict_action(self, menu: QMenu, file_change) -> None:
        """Add restore conflict state action."""
        callback = self._widget._show_restore_conflict_callback
        if callback and callback(file_change.path):
            menu.addSeparator()
            action = QAction(self.tr("Restore Conflict State"), self._widget)
            action.setToolTip(
                self.tr(
                    "Restore the conflict markers in this file.\n"
                    "Use this to re-resolve a merge conflict."
                )
            )
            action.triggered.connect(
                lambda: self._widget.restore_conflict_requested.emit(file_change.path)
            )
            menu.addAction(action)

    def _add_editor_actions(self, menu: QMenu, file_change) -> None:
        """Add editor actions (Merge Editor or Open in Editor)."""
        menu.addSeparator()

        if self._widget._list_type == "conflicts":
            # For conflicts, show "Merge Editor" as primary action
            action = QAction(self.tr("Merge Editor"), self._widget)
            action.setToolTip(self.tr("Open merge editor to resolve conflict"))
            action.triggered.connect(
                lambda: self._widget.file_double_clicked.emit(file_change.path)
            )
            menu.addAction(action)

            # Also provide option to open in external editor
            action = QAction(self.tr("Open in External Editor"), self._widget)
            action.setToolTip(self.tr("Open file in default external editor"))
            action.triggered.connect(
                lambda: self._widget.open_in_editor_requested.emit(file_change.path)
            )
            menu.addAction(action)
        else:
            # For other modes, just show "Open in Editor"
            action = QAction(self.tr("Open in Editor"), self._widget)
            action.setToolTip(self.tr("Open file in default external editor"))
            action.triggered.connect(
                lambda: self._widget.open_in_editor_requested.emit(file_change.path)
            )
            menu.addAction(action)

    def _add_gitignore_action(self, menu: QMenu, file_change) -> None:
        """Add 'Add to .gitignore' action for untracked files."""
        if file_change.status == FileStatus.UNTRACKED:
            action = QAction(self.tr("Add to .gitignore"), self._widget)
            action.setToolTip(self.tr("Add this file/pattern to .gitignore"))
            action.triggered.connect(
                lambda: self._widget.add_to_gitignore_requested.emit(file_change.path)
            )
            menu.addAction(action)

    def _add_stash_action(self, menu: QMenu, file_change) -> None:
        """Add stash action for modified files."""
        if self._widget._list_type not in ("unstaged", "staged"):
            return

        if file_change.status not in (FileStatus.MODIFIED, FileStatus.ADDED, FileStatus.DELETED):
            return

        menu.addSeparator()
        action = QAction(self.tr("Stash This File..."), self._widget)
        action.setToolTip(self.tr("Stash changes for this file only"))
        action.triggered.connect(lambda: self._widget.stash_file_requested.emit(file_change.path))
        menu.addAction(action)

    def _add_discard_action(self, menu: QMenu) -> None:
        """Add discard changes action for modified and untracked unstaged files."""
        if self._widget._list_type != "unstaged":
            return

        selected_files = self._widget.get_selected_files()
        # Include both modified files (revert to HEAD) and untracked files (delete)
        discardable_files = [
            f for f in selected_files if f.status in (FileStatus.MODIFIED, FileStatus.UNTRACKED)
        ]

        if not discardable_files:
            return

        if len(discardable_files) > 1:
            action = QAction(
                self.tr("Discard Changes ({count} files)").format(count=len(discardable_files)),
                self._widget,
            )
            action.setToolTip(
                self.tr(
                    "Discard changes for {count} selected files (revert modified, delete untracked)"
                ).format(count=len(discardable_files))
            )
        else:
            file = discardable_files[0]
            if file.status == FileStatus.UNTRACKED:
                action = QAction(self.tr("Discard Changes"), self._widget)
                action.setToolTip(self.tr("Delete this untracked file"))
            else:
                action = QAction(self.tr("Discard Changes"), self._widget)
                action.setToolTip(self.tr("Discard local changes and restore file to HEAD"))

        action.triggered.connect(lambda: self._widget._on_discard_files(discardable_files))
        menu.addAction(action)

    def _add_revert_timestamp_actions(self, menu: QMenu) -> None:
        """Add revert timestamp actions for timestamp-only files."""
        if self._widget._list_type != "unstaged":
            return

        selected_files = self._widget.get_selected_files()
        timestamp_only_files = [f for f in selected_files if f.timestamp_only]

        if not timestamp_only_files:
            return

        menu.addSeparator()

        # Single file revert timestamp
        if len(timestamp_only_files) == 1 and len(selected_files) == 1:
            action = QAction(self.tr("🔄 Revert Timestamp"), self._widget)
            action.setToolTip(self.tr("Restore timestamp from HEAD (undo false modification)"))
            action.triggered.connect(
                lambda: self._widget.revert_timestamp_requested.emit(timestamp_only_files[0].path)
            )
            menu.addAction(action)

        # Bulk revert all timestamp-only files
        if len(timestamp_only_files) > 1 or len(selected_files) > 1:
            all_timestamp_only = [f for f in self._widget._files if f.timestamp_only]
            if len(all_timestamp_only) > 0:
                action = QAction(
                    self.tr("🔄 Revert All Timestamp-Only Changes ({count})").format(
                        count=len(all_timestamp_only)
                    ),
                    self._widget,
                )
                action.setToolTip(
                    self.tr(
                        "Revert timestamp changes for all {count} files with only timestamp changes"
                    ).format(count=len(all_timestamp_only))
                )
                action.triggered.connect(
                    lambda: self._widget.revert_all_timestamp_requested.emit(
                        [f.path for f in all_timestamp_only]
                    )
                )
                menu.addAction(action)

    # --- Helper methods for getting selection info ---

    def _get_selected_file_paths(self) -> list[Path]:
        """Get list of selected file paths."""
        return [
            item.data(Qt.ItemDataRole.UserRole)
            for item in self._widget.selectedItems()
            if item.data(Qt.ItemDataRole.UserRole)
        ]
