# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Commit comparison dialog for comparing two commits."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog


class CommitCompareDialog(BaseDialog):
    """Dialog for comparing two commits."""

    view_file_diff_requested = pyqtSignal(str, str, str)  # path, sha1, sha2

    def __init__(
        self,
        git_wrapper: GitWrapper,
        commit_sha1: str,
        commit_sha2: str,
        parent: QWidget | None = None,
    ):
        """
        Initialize the commit compare dialog.

        Args:
            git_wrapper: GitWrapper instance for the repository
            commit_sha1: First commit SHA (older)
            commit_sha2: Second commit SHA (newer)
            parent: Optional parent widget
        """
        self._git_wrapper = git_wrapper
        self._commit_sha1 = commit_sha1
        self._commit_sha2 = commit_sha2
        self._comparison: dict | None = None
        self._files: list[dict[str, str]] = []

        super().__init__(parent, commit1=commit_sha1[:7], commit2=commit_sha2[:7])

        self._setup_ui()
        self._load_comparison()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Compare Commits"))
        self.setMinimumSize(700, 500)
        self.resize(800, 600)

        layout = QVBoxLayout(self)

        # Header with commit info
        header_group = QGroupBox(self.tr("Commits"))
        header_layout = QVBoxLayout()

        # Commit 1 (base/older)
        self._commit1_label = QLabel(self.tr("Loading..."))
        self._commit1_label.setStyleSheet("font-family: monospace;")
        header_layout.addWidget(self._commit1_label)

        # Arrow indicator
        arrow_label = QLabel(self.tr("  ↓  comparing changes"))
        arrow_label.setStyleSheet("color: palette(mid); font-style: italic;")
        header_layout.addWidget(arrow_label)

        # Commit 2 (compare/newer)
        self._commit2_label = QLabel(self.tr("Loading..."))
        self._commit2_label.setStyleSheet("font-family: monospace;")
        header_layout.addWidget(self._commit2_label)

        header_group.setLayout(header_layout)
        layout.addWidget(header_group)

        # Stats summary
        self._stats_label = QLabel("")
        self._stats_label.setStyleSheet("font-weight: bold; padding: 5px;")
        layout.addWidget(self._stats_label)

        # File list
        files_group = QGroupBox(self.tr("Changed Files"))
        files_layout = QVBoxLayout()

        self._file_list = QListWidget()
        self._file_list.setAlternatingRowColors(True)
        self._file_list.itemDoubleClicked.connect(self._on_file_double_clicked)
        files_layout.addWidget(self._file_list)

        files_group.setLayout(files_layout)
        layout.addWidget(files_group)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        view_diff_btn = QPushButton(self.tr("View Selected Diff"))
        view_diff_btn.clicked.connect(self._on_view_diff)
        button_layout.addWidget(view_diff_btn)

        close_btn = QPushButton(self.tr("Close"))
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)

        layout.addLayout(button_layout)

    def _load_comparison(self) -> None:
        """Load and display the comparison."""
        try:
            self._comparison = self._git_wrapper.compare_commits(
                self._commit_sha1, self._commit_sha2
            )

            commit1 = self._comparison["commit1"]
            commit2 = self._comparison["commit2"]
            stats = self._comparison["stats"]
            self._files = self._comparison["files"]

            # Update commit labels
            self._commit1_label.setText(
                f"<b>{commit1.short_sha}</b> - {commit1.message.split(chr(10))[0][:60]}"
            )
            self._commit2_label.setText(
                f"<b>{commit2.short_sha}</b> - {commit2.message.split(chr(10))[0][:60]}"
            )

            # Update stats
            self._stats_label.setText(
                f"{stats['files_changed']} file(s) changed, "
                f"<span style='color: green;'>+{stats['insertions']}</span> insertions, "
                f"<span style='color: red;'>-{stats['deletions']}</span> deletions"
            )

            # Populate file list
            self._file_list.clear()
            for file_info in self._files:
                path = file_info["path"]
                status = file_info["status"]
                old_path = file_info.get("old_path", "")

                # Status indicator
                status_map = {
                    "A": ("➕", self.tr("Added")),
                    "D": ("➖", self.tr("Deleted")),
                    "M": ("📝", self.tr("Modified")),
                    "R": ("🔄", self.tr("Renamed")),
                    "C": ("📋", self.tr("Copied")),
                    "T": ("🔀", self.tr("Type changed")),
                }
                icon, status_text = status_map.get(status, ("❓", self.tr("Unknown")))

                if status == "R" and old_path:
                    display_text = f"{icon} {old_path} → {path}"
                else:
                    display_text = f"{icon} {path}"

                item = QListWidgetItem(display_text)
                item.setData(Qt.ItemDataRole.UserRole, file_info)
                item.setToolTip(f"{status_text}: {path}")
                self._file_list.addItem(item)

        except Exception as e:
            self._stats_label.setText(self.tr("Error: {}").format(e))
            self._stats_label.setStyleSheet("color: red;")

    def _on_file_double_clicked(self, item: QListWidgetItem) -> None:
        """Handle file double-click."""
        self._view_file_diff(item)

    def _on_view_diff(self) -> None:
        """View diff for selected file."""
        current = self._file_list.currentItem()
        if current:
            self._view_file_diff(current)

    def _view_file_diff(self, item: QListWidgetItem) -> None:
        """View the diff for a specific file."""
        file_info = item.data(Qt.ItemDataRole.UserRole)
        path = file_info["path"]

        # Emit signal to view file diff between two commits
        self.view_file_diff_requested.emit(path, self._commit_sha1, self._commit_sha2)
