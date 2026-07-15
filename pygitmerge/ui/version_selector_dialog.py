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
Version selector dialog for PyGitMerge.

Allows selecting a branch or commit to compare with.
"""

from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.repository import Commit
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.font_utils import get_monospace_font


class VersionSelectorDialog(BaseDialog):
    """
    Dialog for selecting a version (branch or commit) to compare with.

    Features:
    - Branch selector dropdown
    - Commit search/filter
    - Recent commits table for the file
    """

    # Signal emitted when a version is selected
    # (version_type, version_value) - e.g., ("branch", "main") or ("commit", "abc123")
    version_selected = pyqtSignal(str, str)

    def __init__(
        self,
        git_wrapper: GitWrapper,
        file_path: Path,
        parent=None,
    ):
        """
        Initialize version selector dialog.

        Args:
            git_wrapper: GitWrapper instance
            file_path: Path to the file being compared
            parent: Parent widget
        """
        self._git_wrapper = git_wrapper
        self._file_path = file_path
        self._selected_type: str | None = None
        self._selected_value: str | None = None

        super().__init__(parent, file=str(file_path))

        self.setWindowTitle(self.tr("Select Version to Compare"))
        self.setMinimumSize(500, 450)
        self.resize(550, 500)

        self._setup_ui()
        self._load_data()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)

        # File path label
        file_label = QLabel(self.tr("<b>File:</b> {path}").format(path=self._file_path))
        file_label.setStyleSheet("font-size: 12px; padding: 5px;")
        layout.addWidget(file_label)

        # Selection group
        selection_group = QGroupBox(self.tr("Compare with:"))
        selection_layout = QVBoxLayout(selection_group)

        # Radio buttons for selection type
        self._button_group = QButtonGroup(self)

        # Branch option
        branch_layout = QHBoxLayout()
        self._branch_radio = QRadioButton(self.tr("Branch:"))
        self._branch_radio.setChecked(True)
        self._button_group.addButton(self._branch_radio)
        branch_layout.addWidget(self._branch_radio)

        self._branch_combo = QComboBox()
        self._branch_combo.setMinimumWidth(200)
        self._branch_combo.setEnabled(True)  # Explicitly enable
        self._branch_combo.currentIndexChanged.connect(self._on_branch_changed)
        branch_layout.addWidget(self._branch_combo)
        branch_layout.addStretch()

        selection_layout.addLayout(branch_layout)

        # Commit option
        commit_layout = QHBoxLayout()
        self._commit_radio = QRadioButton(self.tr("Commit:"))
        self._button_group.addButton(self._commit_radio)
        commit_layout.addWidget(self._commit_radio)

        self._commit_input = QLineEdit()
        self._commit_input.setPlaceholderText(self.tr("Enter commit SHA..."))
        self._commit_input.setMinimumWidth(200)
        commit_layout.addWidget(self._commit_input)
        commit_layout.addStretch()

        selection_layout.addLayout(commit_layout)

        layout.addWidget(selection_group)

        # Recent commits table
        history_label = QLabel(self.tr("<b>Recent commits for this file:</b>"))
        history_label.setStyleSheet("margin-top: 10px;")
        layout.addWidget(history_label)

        self._commits_table = QTableWidget()
        self._commits_table.setColumnCount(3)
        self._commits_table.setHorizontalHeaderLabels(
            [self.tr("SHA"), self.tr("Message"), self.tr("Date")]
        )
        self._commits_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._commits_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._commits_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._commits_table.verticalHeader().setVisible(False)

        # Set column widths
        header = self._commits_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self._commits_table.setColumnWidth(0, 80)
        self._commits_table.setColumnWidth(2, 120)

        self._commits_table.itemSelectionChanged.connect(self._on_commit_selected)
        self._commits_table.itemDoubleClicked.connect(self._on_commit_double_clicked)

        layout.addWidget(self._commits_table)

        # Button row
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_button = QPushButton(self.tr("Cancel"))
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)

        self._compare_button = QPushButton(self.tr("Compare"))
        self._compare_button.setStyleSheet("font-weight: bold;")
        self._compare_button.clicked.connect(self._on_compare)
        button_layout.addWidget(self._compare_button)

        layout.addLayout(button_layout)

        # Connect radio button changes
        self._branch_radio.toggled.connect(self._on_selection_type_changed)
        self._commit_radio.toggled.connect(self._on_selection_type_changed)

    def _load_data(self) -> None:
        """Load branches and file history."""
        # Load branches
        try:
            branches = self._git_wrapper.list_branches()
            current_branch = self._git_wrapper.get_current_branch()

            # Add all branches except the current one
            # (comparing with current branch is the same as comparing with HEAD)
            for branch in branches:
                if branch.name != current_branch:
                    self._branch_combo.addItem(branch.name)
        except Exception:
            pass

        # Load file history
        try:
            commits = self._git_wrapper.get_file_history(self._file_path, limit=15)
            self._populate_commits_table(commits)
        except Exception:
            pass

    def _populate_commits_table(self, commits: list[Commit]) -> None:
        """Populate the commits table."""
        self._commits_table.setRowCount(len(commits))

        for row, commit in enumerate(commits):
            # SHA
            sha_item = QTableWidgetItem(commit.short_sha)
            sha_item.setData(Qt.ItemDataRole.UserRole, commit.sha)  # Store full SHA
            # Platform-appropriate monospace font for SHA
            sha_font = get_monospace_font(10)
            sha_item.setFont(sha_font)
            self._commits_table.setItem(row, 0, sha_item)

            # Message (first line)
            message = commit.message.split("\n")[0][:60]
            if len(commit.message.split("\n")[0]) > 60:
                message += "..."
            self._commits_table.setItem(row, 1, QTableWidgetItem(message))

            # Date
            date_str = self._format_relative_date(commit.author.timestamp)
            self._commits_table.setItem(row, 2, QTableWidgetItem(date_str))

    def _format_relative_date(self, dt: datetime) -> str:
        """Format a datetime as relative time."""
        # Handle timezone-aware datetimes by using UTC
        if dt.tzinfo is not None:
            from datetime import timezone

            now = datetime.now(timezone.utc)
        else:
            now = datetime.now()
        diff = now - dt

        if diff.days == 0:
            if diff.seconds < 3600:
                minutes = diff.seconds // 60
                return (
                    self.tr("{count} min ago").format(count=minutes)
                    if minutes > 1
                    else self.tr("just now")
                )
            else:
                hours = diff.seconds // 3600
                return self.tr("{count} hours ago").format(count=hours)
        elif diff.days == 1:
            return self.tr("yesterday")
        elif diff.days < 7:
            return self.tr("{count} days ago").format(count=diff.days)
        elif diff.days < 30:
            weeks = diff.days // 7
            return self.tr("{count} weeks ago").format(count=weeks)
        else:
            return dt.strftime("%Y-%m-%d")

    def _on_branch_changed(self, index: int) -> None:
        """Handle branch combo selection change."""
        # When user explicitly selects a branch, switch to branch mode
        if index >= 0 and not self._branch_radio.isChecked():
            self._branch_radio.setChecked(True)

    def _on_selection_type_changed(self) -> None:
        """Handle selection type change."""
        if self._branch_radio.isChecked():
            self._branch_combo.setEnabled(True)
            self._commit_input.setEnabled(False)
            self._commits_table.clearSelection()
            # Reset selection state for branch mode
            self._selected_type = None
            self._selected_value = None
        else:
            self._branch_combo.setEnabled(False)
            self._commit_input.setEnabled(True)
            # Reset selection state for commit mode
            self._selected_type = None
            self._selected_value = None

    def _on_commit_selected(self) -> None:
        """Handle commit selection from table."""
        selected = self._commits_table.selectedItems()
        if selected:
            # Get the SHA from the first column
            row = selected[0].row()
            sha_item = self._commits_table.item(row, 0)
            if sha_item:
                full_sha = sha_item.data(Qt.ItemDataRole.UserRole)
                self._commit_input.setText(sha_item.text())
                self._commit_radio.setChecked(True)
                self._selected_value = full_sha

    def _on_commit_double_clicked(self, item: QTableWidgetItem) -> None:
        """Handle double-click on commit - immediately compare."""
        self._on_commit_selected()
        self._on_compare()

    def _on_compare(self) -> None:
        """Handle Compare button click."""
        if self._branch_radio.isChecked():
            branch = self._branch_combo.currentText()
            if branch:
                self._selected_type = "branch"
                self._selected_value = branch
                self.version_selected.emit("branch", branch)
                self.accept()
        else:
            commit_sha = self._commit_input.text().strip()
            if commit_sha:
                self._selected_type = "commit"
                self._selected_value = commit_sha
                self.version_selected.emit("commit", commit_sha)
                self.accept()

    def get_selected_version(self) -> tuple | None:
        """
        Get the selected version.

        Returns:
            Tuple of (type, value) or None if nothing selected
        """
        if self._selected_type and self._selected_value:
            return (self._selected_type, self._selected_value)
        return None
