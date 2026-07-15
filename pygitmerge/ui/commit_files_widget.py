# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Widget for displaying files changed in a commit."""

from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction, QColor
from PyQt6.QtWidgets import QLabel, QMenu, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget


class CommitFilesWidget(QWidget):
    """
    Widget for displaying files changed in a specific commit.

    Shows files in a tree structure with status indicators.

    Signals:
        file_selected(str, str): Emitted when a file is selected (path, status)
        file_double_clicked(str, str): Emitted when a file is double-clicked (path, status)
        view_file_requested(str, str, str): Emitted to view file (path, status, commit_sha)
    """

    file_selected = pyqtSignal(str, str)  # path, status
    file_double_clicked = pyqtSignal(str, str)  # path, status
    view_file_requested = pyqtSignal(str, str, str)  # path, status, commit_sha
    compare_file_requested = pyqtSignal(str, str, str)  # path, status, commit_sha
    open_in_editor_requested = pyqtSignal(str)  # path
    view_file_history_requested = pyqtSignal(Path)  # path

    # Status colors
    STATUS_COLORS = {
        "M": QColor("#e65100"),  # Orange for modified
        "A": QColor("#2e7d32"),  # Green for added
        "D": QColor("#c62828"),  # Red for deleted
        "R": QColor("#6a1b9a"),  # Purple for renamed
        "C": QColor("#1565c0"),  # Blue for copied
        "T": QColor("#f57c00"),  # Orange for type change
    }

    # Status labels
    STATUS_LABELS = {
        "M": "Modified",
        "A": "Added",
        "D": "Deleted",
        "R": "Renamed",
        "C": "Copied",
        "T": "Type Changed",
    }

    def __init__(self, parent=None):
        """Initialize commit files widget."""
        super().__init__(parent)
        self.setObjectName("commitFilesWidget")

        self._current_commit_sha: str | None = None
        self._files: list[dict[str, str]] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header
        self._header = QLabel(self.tr("Changed Files"))
        self._header.setObjectName("sectionHeader")
        layout.addWidget(self._header)

        # Tree widget
        self._tree = QTreeWidget()
        self._tree.setHeaderLabel(self.tr("Files"))
        self._tree.setColumnCount(1)
        self._tree.setAlternatingRowColors(True)
        self._tree.setRootIsDecorated(True)

        # Connect signals
        self._tree.itemClicked.connect(self._on_item_clicked)
        self._tree.itemDoubleClicked.connect(self._on_item_double_clicked)

        # Enable context menu
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._on_context_menu)

        layout.addWidget(self._tree)

        # Info label (hidden, used for test compatibility)
        self._info_label = QLabel(self.tr("Select a commit to see changed files"))
        self._info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._info_label.setObjectName("placeholderLabel")
        self._info_label.setVisible(False)
        layout.addWidget(self._info_label)

        # Tree is always visible, show placeholder text when empty
        self._tree.setVisible(True)
        self._show_placeholder()

    def set_commit(self, commit_sha: str, files: list[dict[str, str]]) -> None:
        """
        Set the commit and its files to display.

        Args:
            commit_sha: The commit SHA
            files: List of file dicts with 'path', 'status', and optionally 'old_path'
        """
        self._current_commit_sha = commit_sha
        self._files = files

        # Update header
        short_sha = commit_sha[:7] if len(commit_sha) > 7 else commit_sha
        self._header.setText(
            self.tr("Changed Files ({count}) - {sha}").format(count=len(files), sha=short_sha)
        )

        # Populate tree
        self._populate_tree()

    def clear(self) -> None:
        """Clear the widget."""
        self._current_commit_sha = None
        self._files = []
        self._tree.clear()
        self._header.setText(self.tr("Changed Files"))

        # Show placeholder in tree
        self._show_placeholder()

    def _show_placeholder(self) -> None:
        """Show placeholder item in empty tree."""
        self._tree.clear()
        placeholder = QTreeWidgetItem()
        placeholder.setText(0, self.tr("Select a commit to see changed files"))
        placeholder.setForeground(0, QColor("#888888"))
        placeholder.setFlags(Qt.ItemFlag.NoItemFlags)  # Not selectable
        self._tree.addTopLevelItem(placeholder)

    def _populate_tree(self) -> None:
        """Populate tree with files."""
        self._tree.clear()

        # Build directory structure
        dir_items: dict[str, QTreeWidgetItem] = {}

        for file_info in sorted(self._files, key=lambda f: f["path"].lower()):
            path = Path(file_info["path"])
            status = file_info["status"]
            old_path = file_info.get("old_path")

            parts = path.parts

            # Create parent directories if needed
            current_path = Path()
            parent_item = None

            for _i, part in enumerate(parts[:-1]):  # All except last (filename)
                current_path = current_path / part
                path_str = str(current_path)

                if path_str not in dir_items:
                    # Create directory item
                    dir_item = QTreeWidgetItem()
                    dir_item.setText(0, f"📁 {part}")
                    dir_item.setData(0, Qt.ItemDataRole.UserRole, None)  # Mark as directory
                    dir_item.setData(0, Qt.ItemDataRole.UserRole + 1, True)  # is_dir flag

                    if parent_item:
                        parent_item.addChild(dir_item)
                    else:
                        self._tree.addTopLevelItem(dir_item)

                    dir_items[path_str] = dir_item
                    parent_item = dir_item
                else:
                    parent_item = dir_items[path_str]

            # Create file item
            filename = parts[-1]
            display_text = f"[{status}] {filename}"

            # For renames, show old path
            if status == "R" and old_path:
                old_filename = Path(old_path).name
                display_text = f"[{status}] {old_filename} → {filename}"

            file_item = QTreeWidgetItem()
            file_item.setText(0, display_text)
            file_item.setData(0, Qt.ItemDataRole.UserRole, file_info["path"])
            file_item.setData(0, Qt.ItemDataRole.UserRole + 1, False)  # is_dir flag
            file_item.setData(0, Qt.ItemDataRole.UserRole + 2, status)  # status

            # Apply color
            if status in self.STATUS_COLORS:
                file_item.setForeground(0, self.STATUS_COLORS[status])

            # Set tooltip
            status_label = self.STATUS_LABELS.get(status, status)
            tooltip = f"{status_label}: {file_info['path']}"
            if old_path:
                tooltip = f"{status_label}: {old_path} → {file_info['path']}"
            file_item.setToolTip(0, tooltip)

            if parent_item:
                parent_item.addChild(file_item)
            else:
                self._tree.addTopLevelItem(file_item)

        # Expand all
        self._tree.expandAll()

    def _on_item_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle item click."""
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if is_dir:
            return

        path = item.data(0, Qt.ItemDataRole.UserRole)
        status = item.data(0, Qt.ItemDataRole.UserRole + 2)

        if path:
            self.file_selected.emit(path, status)

    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle item double-click - open file view dialog."""
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if is_dir:
            return

        path = item.data(0, Qt.ItemDataRole.UserRole)
        status = item.data(0, Qt.ItemDataRole.UserRole + 2)

        if path and self._current_commit_sha:
            self.file_double_clicked.emit(path, status)
            # Also emit view file request
            self.view_file_requested.emit(path, status, self._current_commit_sha)

    def _on_context_menu(self, position) -> None:
        """Show context menu for file."""
        item = self._tree.itemAt(position)
        if not item:
            return

        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if is_dir:
            return

        path = item.data(0, Qt.ItemDataRole.UserRole)
        status = item.data(0, Qt.ItemDataRole.UserRole + 2)

        if not path or not self._current_commit_sha:
            return

        menu = QMenu(self)

        # View File action
        status_label = self.STATUS_LABELS.get(status, status)
        view_action = QAction(self.tr("View File ({0})...").format(status_label), self)
        view_action.setToolTip(self.tr("View file content and diff at this commit"))
        view_action.triggered.connect(
            lambda: self.view_file_requested.emit(path, status, self._current_commit_sha)
        )
        menu.addAction(view_action)

        # Compare with Branch/Commit action
        compare_action = QAction(self.tr("Compare with Branch/Commit..."), self)
        compare_action.setToolTip(
            self.tr("Compare this file with a version from another commit or branch")
        )
        compare_action.triggered.connect(
            lambda: self.compare_file_requested.emit(path, status, self._current_commit_sha)
        )
        menu.addAction(compare_action)

        # View File History action (only for files with history - not newly added)
        history_action = QAction(self.tr("View File History..."), self)
        if status == "A":
            # Newly added files have no history before this commit
            history_action.setEnabled(False)
            history_action.setToolTip(
                self.tr("No history available - file was newly added in this commit")
            )
        else:
            history_action.setToolTip(self.tr("View complete commit history for this file"))
            history_action.triggered.connect(
                lambda: self.view_file_history_requested.emit(Path(path))
            )
        menu.addAction(history_action)

        menu.addSeparator()

        # Open in Editor action (only for non-deleted files)
        if status != "D":
            open_in_editor_action = QAction(self.tr("Open in Editor"), self)
            open_in_editor_action.setToolTip(self.tr("Open file in default external editor"))
            open_in_editor_action.triggered.connect(
                lambda: self.open_in_editor_requested.emit(path)
            )
            menu.addAction(open_in_editor_action)

        menu.exec(self._tree.mapToGlobal(position))

    def get_file_count(self) -> int:
        """Get the number of files."""
        return len(self._files)
