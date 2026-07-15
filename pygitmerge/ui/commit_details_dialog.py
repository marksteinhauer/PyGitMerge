# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Commit details dialog for viewing commit information and changed files."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.models.repository import Commit
from pygitmerge.ui.base_dialog import BaseDialog


class CommitDetailsDialog(BaseDialog):
    """
    Dialog for displaying detailed information about a commit.

    Shows commit metadata, full message, and list of changed files.

    Signals:
        view_file_requested(str, str, str): Emitted to view a file (path, status, commit_sha)
        compare_file_requested(str, str, str): Emitted to compare file (path, status, commit_sha)
    """

    view_file_requested = pyqtSignal(str, str, str)  # path, status, commit_sha
    compare_file_requested = pyqtSignal(str, str, str)  # path, status, commit_sha

    # Status colors (same as CommitFilesWidget)
    STATUS_COLORS = {
        "M": QColor("#e65100"),  # Orange for modified
        "A": QColor("#2e7d32"),  # Green for added
        "D": QColor("#c62828"),  # Red for deleted
        "R": QColor("#6a1b9a"),  # Purple for renamed
        "C": QColor("#1565c0"),  # Blue for copied
        "T": QColor("#f57c00"),  # Orange for type change
    }

    # Status labels (used as fallback keys)
    STATUS_LABELS = {
        "M": "Modified",
        "A": "Added",
        "D": "Deleted",
        "R": "Renamed",
        "C": "Copied",
        "T": "Type Changed",
    }

    def _get_status_label(self, status: str) -> str:
        """Get translated status label."""
        labels = {
            "M": self.tr("Modified"),
            "A": self.tr("Added"),
            "D": self.tr("Deleted"),
            "R": self.tr("Renamed"),
            "C": self.tr("Copied"),
            "T": self.tr("Type Changed"),
        }
        return labels.get(status, status)

    def __init__(self, commit: Commit, files: list[dict[str, str]], parent: QWidget | None = None):
        """
        Initialize the commit details dialog.

        Args:
            commit: Commit object with metadata
            files: List of file dicts with 'path', 'status', and optionally 'old_path'
            parent: Optional parent widget
        """
        self._commit = commit
        self._files = files

        super().__init__(parent, commit_sha=commit.sha[:7])

        self._setup_ui()
        self._populate_data()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Commit Details"))
        self.setMinimumSize(700, 600)
        self.resize(800, 700)

        layout = QVBoxLayout(self)

        # Commit metadata
        meta_group = QGroupBox(self.tr("Commit Information"))
        meta_layout = QVBoxLayout()

        # SHA
        sha_layout = QHBoxLayout()
        sha_layout.addWidget(QLabel(self.tr("<b>Commit:</b>")))
        self._sha_label = QLabel()
        self._sha_label.setStyleSheet("font-family: monospace; font-size: 12pt;")
        self._sha_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        sha_layout.addWidget(self._sha_label)
        sha_layout.addStretch()
        meta_layout.addLayout(sha_layout)

        # Author
        author_layout = QHBoxLayout()
        author_layout.addWidget(QLabel(self.tr("<b>Author:</b>")))
        self._author_label = QLabel()
        self._author_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        author_layout.addWidget(self._author_label)
        author_layout.addStretch()
        meta_layout.addLayout(author_layout)

        # Date
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel(self.tr("<b>Date:</b>")))
        self._date_label = QLabel()
        self._date_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        date_layout.addWidget(self._date_label)
        date_layout.addStretch()
        meta_layout.addLayout(date_layout)

        meta_group.setLayout(meta_layout)
        layout.addWidget(meta_group)

        # Commit message
        message_group = QGroupBox(self.tr("Commit Message"))
        message_layout = QVBoxLayout()

        self._message_text = QTextEdit()
        self._message_text.setReadOnly(True)
        self._message_text.setMaximumHeight(150)
        self._message_text.setStyleSheet("font-family: monospace;")
        message_layout.addWidget(self._message_text)

        message_group.setLayout(message_layout)
        layout.addWidget(message_group)

        # Changed files
        files_group = QGroupBox(self.tr("Changed Files"))
        files_layout = QVBoxLayout()

        self._stats_label = QLabel()
        self._stats_label.setStyleSheet("font-weight: bold; padding: 5px;")
        files_layout.addWidget(self._stats_label)

        self._file_list = QListWidget()
        self._file_list.setAlternatingRowColors(True)
        self._file_list.itemDoubleClicked.connect(self._on_file_double_clicked)
        files_layout.addWidget(self._file_list)

        files_group.setLayout(files_layout)
        layout.addWidget(files_group)

        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        view_btn = QPushButton(self.tr("View File"))
        view_btn.setToolTip(self.tr("View the selected file at this commit"))
        view_btn.clicked.connect(self._on_view_file)
        button_layout.addWidget(view_btn)

        compare_btn = QPushButton(self.tr("Compare File..."))
        compare_btn.setToolTip(self.tr("Compare the selected file with another version"))
        compare_btn.clicked.connect(self._on_compare_file)
        button_layout.addWidget(compare_btn)

        close_btn = QPushButton(self.tr("Close"))
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)

        layout.addLayout(button_layout)

    def _populate_data(self) -> None:
        """Populate the dialog with commit data."""
        # Commit metadata
        self._sha_label.setText(f"{self._commit.sha} ({self._commit.sha[:7]})")

        author_name = self._commit.author.name if self._commit.author else self.tr("Unknown")
        author_email = self._commit.author.email if self._commit.author else ""
        if author_email:
            self._author_label.setText(f"{author_name} <{author_email}>")
        else:
            self._author_label.setText(author_name)

        if self._commit.author and self._commit.author.timestamp:
            date_str = self._commit.author.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            self._date_label.setText(date_str)
        else:
            self._date_label.setText(self.tr("Unknown"))

        # Commit message
        message = self._commit.message if self._commit.message else self.tr("(No commit message)")
        self._message_text.setPlainText(message)

        # File statistics
        total = len(self._files)
        added = sum(1 for f in self._files if f["status"] == "A")
        modified = sum(1 for f in self._files if f["status"] == "M")
        deleted = sum(1 for f in self._files if f["status"] == "D")
        renamed = sum(1 for f in self._files if f["status"] == "R")

        stats_parts = [self.tr("{count} file(s) changed").format(count=total)]
        if added:
            stats_parts.append(self.tr("{count} added").format(count=added))
        if modified:
            stats_parts.append(self.tr("{count} modified").format(count=modified))
        if deleted:
            stats_parts.append(self.tr("{count} deleted").format(count=deleted))
        if renamed:
            stats_parts.append(self.tr("{count} renamed").format(count=renamed))

        self._stats_label.setText(", ".join(stats_parts))

        # File list
        for file_info in sorted(self._files, key=lambda f: f["path"].lower()):
            path = file_info["path"]
            status = file_info["status"]
            old_path = file_info.get("old_path")

            # Create display text
            status_label = self._get_status_label(status)
            if status == "R" and old_path:
                display_text = f"[{status}] {old_path} → {path}"
            else:
                display_text = f"[{status}] {path}"

            item = QListWidgetItem(display_text)

            # Apply color
            if status in self.STATUS_COLORS:
                item.setForeground(self.STATUS_COLORS[status])

            # Set tooltip
            tooltip = f"{status_label}: {path}"
            if old_path:
                tooltip = f"{status_label}: {old_path} → {path}"
            item.setToolTip(tooltip)

            # Store data
            item.setData(Qt.ItemDataRole.UserRole, file_info)

            self._file_list.addItem(item)

    def _on_file_double_clicked(self, item: QListWidgetItem) -> None:
        """Handle double-click on a file - view the file."""
        self._on_view_file()

    def _on_view_file(self) -> None:
        """View the selected file at this commit."""
        current_item = self._file_list.currentItem()
        if not current_item:
            return

        file_info = current_item.data(Qt.ItemDataRole.UserRole)
        if not file_info:
            return

        path = file_info["path"]
        status = file_info["status"]

        self.view_file_requested.emit(path, status, self._commit.sha)

    def _on_compare_file(self) -> None:
        """Compare the selected file with another version."""
        current_item = self._file_list.currentItem()
        if not current_item:
            return

        file_info = current_item.data(Qt.ItemDataRole.UserRole)
        if not file_info:
            return

        path = file_info["path"]
        status = file_info["status"]

        self.compare_file_requested.emit(path, status, self._commit.sha)
