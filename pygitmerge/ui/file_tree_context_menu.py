# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Context menu builder for FileTreeWidget.

This module extracts context menu building logic from FileTreeWidget.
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
    from PyQt6.QtWidgets import QTreeWidgetItem

    from pygitmerge.ui.file_tree_widget import FileTreeWidget


class FileTreeContextMenuBuilder(QObject):
    """
    Builds context menus for FileTreeWidget.

    This class handles:
    - Building menus for empty areas, directories, and files
    - Adding appropriate actions based on context
    - Connecting signals for each action
    """

    def __init__(self, widget: FileTreeWidget):
        """
        Initialize the context menu builder.

        Args:
            widget: The FileTreeWidget instance
        """
        super().__init__(widget)
        self._widget = widget

    def show_context_menu(self, position: QPoint) -> None:
        """Show context menu at the given position."""
        item = self._widget.itemAt(position)
        menu = QMenu(self._widget)

        if not item:
            self._build_empty_area_menu(menu)
        else:
            file_path = item.data(0, Qt.ItemDataRole.UserRole)
            is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)

            if is_dir:
                self._build_directory_menu(menu, item, file_path)
            else:
                if file_path:
                    self._build_file_menu(menu, file_path)

        if not menu.isEmpty():
            menu.exec(self._widget.mapToGlobal(position))

    def _build_empty_area_menu(self, menu: QMenu) -> None:
        """Build context menu for clicks on empty area."""
        # Global expand/collapse all
        self._add_expand_collapse_all_actions(menu)

        menu.addSeparator()

        # Create in root
        self._add_create_actions(menu, Path())

    def _build_directory_menu(self, menu: QMenu, item: QTreeWidgetItem, file_path: Path) -> None:
        """Build context menu for directory items."""
        # Refresh folder option
        refresh_action = QAction(self.tr("Refresh Folder"), self._widget)
        refresh_action.setToolTip(self.tr("Reload contents of this folder from disk"))
        refresh_action.triggered.connect(lambda: self._widget._refresh_folder(item, file_path))
        menu.addAction(refresh_action)

        menu.addSeparator()

        # Expand/Collapse options for this folder
        if item.childCount() > 0:
            self._add_folder_expand_collapse_actions(menu, item)
            menu.addSeparator()

        # Global expand/collapse all
        self._add_expand_collapse_all_actions(menu)

        menu.addSeparator()

        # Create file/folder in this directory
        self._add_create_actions(menu, file_path)

    def _build_file_menu(self, menu: QMenu, file_path: Path) -> None:
        """Build context menu for file items."""
        # View File Comparison (side-by-side dialog) - only for changed files
        self._add_view_comparison_action(menu, file_path)

        # Compare actions
        self._add_compare_actions(menu, file_path)

        menu.addSeparator()

        # View File History
        self._add_history_action(menu, file_path)

        menu.addSeparator()

        # Merge actions
        self._add_merge_actions(menu, file_path)

        menu.addSeparator()

        # Create file/folder in same directory
        parent_dir = file_path.parent if file_path.parent != file_path else Path()
        self._add_create_actions(menu, parent_dir, in_folder=True)

        # Stash and Discard options for changed files
        self._add_stash_discard_actions(menu, file_path)

        # File operations: Rename, Delete
        menu.addSeparator()
        self._add_rename_action(menu, file_path)
        self._add_delete_action(menu, file_path)

        # Open actions
        menu.addSeparator()
        self._add_open_in_editor_action(menu, file_path)
        self._add_reveal_in_file_manager_action(menu, file_path)

        # Copy path
        menu.addSeparator()
        self._add_copy_path_action(menu, file_path)

    # --- Helper methods for adding action groups ---

    def _add_expand_collapse_all_actions(self, menu: QMenu) -> None:
        """Add global expand/collapse all actions."""
        expand_all_action = QAction(self.tr("Expand All"), self._widget)
        if self._widget._use_lazy_loading and not self._widget._background_walk_complete:
            expand_all_action.setEnabled(False)
            expand_all_action.setToolTip(
                self.tr("Expand all folders (waiting for background loading to complete...)")
            )
        else:
            expand_all_action.setToolTip(self.tr("Expand all folders in the entire tree"))
        expand_all_action.triggered.connect(self._widget.expand_all_lazy)
        menu.addAction(expand_all_action)

        collapse_all_action = QAction(self.tr("Collapse All"), self._widget)
        collapse_all_action.setToolTip(self.tr("Collapse all folders in the entire tree"))
        collapse_all_action.triggered.connect(self._widget.collapse_all_lazy)
        menu.addAction(collapse_all_action)

    def _add_folder_expand_collapse_actions(self, menu: QMenu, item: QTreeWidgetItem) -> None:
        """Add expand/collapse actions for a specific folder."""
        expand_action = QAction(self.tr("Expand Folder"), self._widget)
        expand_action.setToolTip(self.tr("Expand this folder and all subfolders"))
        expand_action.triggered.connect(lambda: self._widget._expand_recursive(item))
        menu.addAction(expand_action)

        collapse_action = QAction(self.tr("Collapse Folder"), self._widget)
        collapse_action.setToolTip(self.tr("Collapse this folder and all subfolders"))
        collapse_action.triggered.connect(lambda: self._widget._collapse_recursive(item))
        menu.addAction(collapse_action)

    def _add_create_actions(self, menu: QMenu, directory: Path, in_folder: bool = False) -> None:
        """Add create file/folder actions."""
        if in_folder:
            create_file_text = self.tr("Create File in this Folder...")
            create_folder_text = self.tr("Create Folder in this Folder...")
        else:
            create_file_text = self.tr("Create File...")
            create_folder_text = self.tr("Create Folder...")

        create_file_action = QAction(create_file_text, self._widget)
        create_file_action.triggered.connect(lambda: self._widget._create_file(directory))
        menu.addAction(create_file_action)

        create_folder_action = QAction(create_folder_text, self._widget)
        create_folder_action.triggered.connect(lambda: self._widget._create_folder(directory))
        menu.addAction(create_folder_action)

    def _add_view_comparison_action(self, menu: QMenu, file_path: Path) -> None:
        """Add view file comparison action for changed files."""
        file_change = self._widget._change_map.get(file_path)
        file_status = file_change.status if file_change else None

        if file_status and file_status != FileStatus.UNTRACKED:
            status_char = file_status.value
            action = QAction(self.tr("View File Comparison..."), self._widget)
            action.setToolTip(self.tr("Open side-by-side comparison dialog"))
            action.triggered.connect(
                lambda: self._widget.view_file_comparison_requested.emit(file_path, status_char)
            )
            menu.addAction(action)
            menu.addSeparator()

    def _add_compare_actions(self, menu: QMenu, file_path: Path) -> None:
        """Add compare with HEAD/version/file actions."""
        # Compare with HEAD
        compare_head_action = QAction(self.tr("Compare with HEAD"), self._widget)
        compare_head_action.triggered.connect(
            lambda: self._widget.compare_with_head_requested.emit(file_path)
        )
        menu.addAction(compare_head_action)

        # Compare with Branch/Commit...
        compare_version_action = QAction(self.tr("Compare with Branch/Commit..."), self._widget)
        compare_version_action.triggered.connect(
            lambda: self._widget.compare_with_version_requested.emit(file_path)
        )
        menu.addAction(compare_version_action)

        # Compare with Another File... or Compare Selected Files
        selected_files = self._get_selected_files()

        if len(selected_files) == 2:
            # Two files selected: Show "Compare Files"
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
            # One file selected: Show "Compare with Another File..."
            action = QAction(self.tr("Compare with Another File..."), self._widget)
            action.setToolTip(self.tr("Open file compare dialog to select another file"))
            action.triggered.connect(
                lambda: self._widget.compare_with_file_requested.emit(file_path)
            )
            menu.addAction(action)

    def _add_history_action(self, menu: QMenu, file_path: Path) -> None:
        """Add view file history action."""
        action = QAction(self.tr("📜 View File History..."), self._widget)
        action.setToolTip(self.tr("View complete commit history for this file (Ctrl+H)"))
        action.triggered.connect(lambda: self._widget.view_file_history_requested.emit(file_path))
        action.setShortcut("Ctrl+H")
        menu.addAction(action)

    def _add_merge_actions(self, menu: QMenu, file_path: Path) -> None:
        """Add merge with file actions."""
        selected_files = self._get_selected_files()

        if len(selected_files) == 2:
            # Two files selected: Show "Merge Files"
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
            # One file selected: Show "Merge with Another File..."
            action = QAction(self.tr("Merge with Another File..."), self._widget)
            action.setToolTip(self.tr("Open file merge dialog to select another file"))
            action.triggered.connect(lambda: self._widget.merge_with_file_requested.emit(file_path))
            menu.addAction(action)

    def _add_stash_discard_actions(self, menu: QMenu, file_path: Path) -> None:
        """Add stash and discard change actions for modified files."""
        selected_files = self._get_selected_changed_files()

        if not selected_files:
            return

        menu.addSeparator()

        # Stash option
        if len(selected_files) == 1:
            stash_action = QAction(self.tr("Stash This File..."), self._widget)
            stash_action.setToolTip(self.tr("Stash changes for this file only"))
        else:
            stash_action = QAction(
                self.tr("Stash {count} Files...").format(count=len(selected_files)), self._widget
            )
            stash_action.setToolTip(
                self.tr("Stash changes for {count} selected files").format(
                    count=len(selected_files)
                )
            )
        stash_action.triggered.connect(lambda: self._widget.stash_file_requested.emit(file_path))
        menu.addAction(stash_action)

        # Discard option - only for modified files
        modified_file_changes = [
            self._widget._change_map.get(f)
            for f in selected_files
            if (fc := self._widget._change_map.get(f)) and fc.status == FileStatus.MODIFIED
        ]
        if modified_file_changes:
            if len(modified_file_changes) > 1:
                discard_action = QAction(
                    self.tr("Discard Changes ({count} files)").format(
                        count=len(modified_file_changes)
                    ),
                    self._widget,
                )
                discard_action.setToolTip(
                    self.tr(
                        "Discard local changes for {count} selected files and restore to HEAD"
                    ).format(count=len(modified_file_changes))
                )
            else:
                discard_action = QAction(self.tr("Discard Changes..."), self._widget)
                discard_action.setToolTip(self.tr("Discard all changes and restore file to HEAD"))

            discard_action.triggered.connect(
                lambda checked=False, files=modified_file_changes: self._widget._on_discard_files(
                    files
                )
            )
            menu.addAction(discard_action)

    def _add_delete_action(self, menu: QMenu, file_path: Path) -> None:
        """Add delete file action."""
        action = QAction(self.tr("Delete File..."), self._widget)
        action.setToolTip(self.tr("Delete this file from the working directory"))
        action.triggered.connect(lambda: self._widget.delete_file_requested.emit(file_path))
        menu.addAction(action)

    def _add_open_in_editor_action(self, menu: QMenu, file_path: Path) -> None:
        """Add open in editor action."""
        action = QAction(self.tr("Open in Editor"), self._widget)
        action.setToolTip(self.tr("Open file in default external editor"))
        action.triggered.connect(lambda: self._widget.open_in_editor_requested.emit(file_path))
        menu.addAction(action)

    def _add_rename_action(self, menu: QMenu, file_path: Path) -> None:
        """Add rename file action."""
        action = QAction(self.tr("Rename..."), self._widget)
        action.setToolTip(self.tr("Rename this file"))
        action.triggered.connect(lambda: self._widget.rename_file_requested.emit(file_path))
        menu.addAction(action)

    def _add_reveal_in_file_manager_action(self, menu: QMenu, file_path: Path) -> None:
        """Add reveal in file manager action."""
        action = QAction(self.tr("Reveal in File Manager"), self._widget)
        action.setToolTip(self.tr("Open the containing folder in the system file manager"))
        action.triggered.connect(
            lambda: self._widget.reveal_in_file_manager_requested.emit(file_path)
        )
        menu.addAction(action)

    def _add_copy_path_action(self, menu: QMenu, file_path: Path) -> None:
        """Add copy path action."""
        from PyQt6.QtWidgets import QApplication

        if self._widget._repo_root:
            abs_path = self._widget._repo_root / file_path
            action = QAction(self.tr("Copy Path"), self._widget)
            action.setToolTip(self.tr("Copy file path to clipboard"))
            action.triggered.connect(lambda: QApplication.clipboard().setText(str(abs_path)))
            menu.addAction(action)

    # --- Helper methods for getting selection info ---

    def _get_selected_files(self) -> list[Path]:
        """Get list of selected file paths (excluding directories)."""
        selected_items = self._widget.selectedItems()
        return [
            item.data(0, Qt.ItemDataRole.UserRole)
            for item in selected_items
            if item.data(0, Qt.ItemDataRole.UserRole)
            and not item.data(0, Qt.ItemDataRole.UserRole + 1)  # Not a directory
        ]

    def _get_selected_changed_files(self) -> list[Path]:
        """Get list of selected files that have changes."""
        selected_files = []
        for item in self._widget.selectedItems():
            path = item.data(0, Qt.ItemDataRole.UserRole)
            if path and isinstance(path, Path):
                file_change = self._widget._change_map.get(path)
                if file_change and file_change.status in (
                    FileStatus.MODIFIED,
                    FileStatus.ADDED,
                    FileStatus.DELETED,
                ):
                    selected_files.append(path)
        return selected_files
