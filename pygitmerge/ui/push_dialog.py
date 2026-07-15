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
Push confirmation dialog for PyGitMerge.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.repository import Commit
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.help_button import HelpButtonSmall


class PushDialog(BaseDialog):
    """
    Dialog for confirming push operation.

    Features:
    - Shows list of commits to be pushed
    - Remote selection
    - Force push option
    - Set upstream option
    """

    def __init__(
        self,
        git_wrapper: GitWrapper,
        commits_to_push: list[Commit] | None = None,
        up_to_sha: str | None = None,
        parent=None,
    ):
        """
        Initialize push dialog.

        Args:
            git_wrapper: GitWrapper instance for the repository
            commits_to_push: Optional list of commits to push (if None, fetches automatically)
            up_to_sha: Optional SHA to push up to (for partial push)
            parent: Parent widget
        """
        # Store attributes before calling super().__init__
        self._git = git_wrapper
        self._up_to_sha = up_to_sha
        self._commits: list[Commit] = commits_to_push or []

        # Get current branch for logging
        head = git_wrapper.get_head()
        current_branch = head.name if head else "(detached HEAD)"

        # Initialize base dialog with logging
        super().__init__(
            parent,
            branch=current_branch,
            commit_count=len(self._commits),
            up_to_sha=up_to_sha or "HEAD",
        )
        self.setModal(True)  # Prevent interaction with parent while dialog is open

        self.setWindowTitle(self.tr("Push to Remote"))
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)

        self._setup_ui()
        self._load_remotes()

        if commits_to_push:
            self._update_table()
        else:
            self._load_commits()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)

        # Current branch info
        head = self._git.get_head()
        current_branch = head.name if head else "(detached HEAD)"

        info_layout = QHBoxLayout()
        info_layout.addWidget(
            QLabel(self.tr("<b>Branch:</b> {branch}").format(branch=current_branch))
        )
        info_layout.addStretch()
        layout.addLayout(info_layout)

        # Remote selection
        remote_group = QGroupBox(self.tr("Remote"))
        remote_layout = QHBoxLayout(remote_group)

        remote_layout.addWidget(QLabel(self.tr("Push to:")))
        self._remote_combo = QComboBox()
        self._remote_combo.setMinimumWidth(200)
        remote_layout.addWidget(self._remote_combo)
        remote_layout.addStretch()

        layout.addWidget(remote_group)

        # Commits list
        commits_group = QGroupBox(self.tr("Commits to Push"))
        commits_layout = QVBoxLayout(commits_group)

        self._commits_label = QLabel(self.tr("Loading commits..."))
        commits_layout.addWidget(self._commits_label)

        self._commits_table = QTableWidget()
        self._commits_table.setColumnCount(3)
        self._commits_table.setHorizontalHeaderLabels(
            [self.tr("SHA"), self.tr("Author"), self.tr("Message")]
        )
        self._commits_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._commits_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._commits_table.verticalHeader().setVisible(False)
        self._commits_table.setAlternatingRowColors(True)

        header = self._commits_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)

        commits_layout.addWidget(self._commits_table)
        layout.addWidget(commits_group)

        # Options
        options_group = QGroupBox(self.tr("Options"))
        options_layout = QVBoxLayout(options_group)

        # Help button for options
        help_layout = QHBoxLayout()
        help_layout.addWidget(QLabel(self.tr("What do these options mean?")))
        help_layout.addWidget(
            HelpButtonSmall(
                "features/remote-operations",
                anchor="push-options",
                tooltip=self.tr("Learn about Push options"),
            )
        )
        help_layout.addStretch()
        options_layout.addLayout(help_layout)

        self._force_check = QCheckBox(self.tr("Force push (--force)"))
        self._force_check.setToolTip(
            self.tr(
                "Force push overwrites remote history.\n"
                "Use with caution - this can cause data loss for others!"
            )
        )
        options_layout.addWidget(self._force_check)

        self._set_upstream_check = QCheckBox(self.tr("Set upstream (-u)"))
        self._set_upstream_check.setToolTip(
            self.tr("Set this remote branch as the upstream tracking branch")
        )
        options_layout.addWidget(self._set_upstream_check)

        self._push_tags_check = QCheckBox(self.tr("Include tags (--tags)"))
        self._push_tags_check.setToolTip(self.tr("Push all local tags to the remote repository"))
        options_layout.addWidget(self._push_tags_check)

        layout.addWidget(options_group)

        # Buttons
        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self._push_button = self._button_box.button(QDialogButtonBox.StandardButton.Ok)
        self._push_button.setText(self.tr("Push"))
        self._push_button.setEnabled(False)

        self._button_box.accepted.connect(self._on_push)
        self._button_box.rejected.connect(self.reject)

        layout.addWidget(self._button_box)

    def _load_remotes(self) -> None:
        """Load available remotes."""
        try:
            remotes = self._git.list_remotes()
            for remote in remotes:
                self._remote_combo.addItem(remote.name, remote)

            # Select 'origin' by default if available
            origin_index = self._remote_combo.findText("origin")
            if origin_index >= 0:
                self._remote_combo.setCurrentIndex(origin_index)

        except Exception as e:
            QMessageBox.warning(
                self, self.tr("Error"), self.tr("Failed to load remotes: {error}").format(error=e)
            )

    def _load_commits(self) -> None:
        """Load commits to be pushed."""
        try:
            # Get unpushed commit SHAs
            unpushed_shas = self._git.get_unpushed_commits()

            if not unpushed_shas:
                self._commits_label.setText(self.tr("No commits to push"))
                self._commits = []
                self._update_table()
                return

            # If pushing up to specific SHA, filter commits
            if self._up_to_sha:
                # Find index of target SHA
                try:
                    target_index = unpushed_shas.index(self._up_to_sha)
                    # Keep all commits from target to end (inclusive)
                    # unpushed_shas is newest first, so we want from target to end
                    unpushed_shas = unpushed_shas[target_index:]
                except ValueError:
                    # SHA not in unpushed list
                    pass

            # Get full commit objects
            self._commits = []
            for sha in unpushed_shas:
                try:
                    commit = self._git.get_commit(sha)
                    self._commits.append(commit)
                except Exception:
                    pass

            self._update_table()

        except Exception as e:
            self._commits_label.setText(self.tr("Error loading commits: {error}").format(error=e))

    def _update_table(self) -> None:
        """Update the commits table."""
        self._commits_table.setRowCount(0)

        if not self._commits:
            self._commits_label.setText(self.tr("No commits to push"))
            self._push_button.setEnabled(False)
            return

        count = len(self._commits)
        if count == 1:
            self._commits_label.setText(
                self.tr("{count} commit will be pushed:").format(count=count)
            )
        else:
            self._commits_label.setText(
                self.tr("{count} commits will be pushed:").format(count=count)
            )
        self._push_button.setEnabled(True)

        for commit in self._commits:
            row = self._commits_table.rowCount()
            self._commits_table.insertRow(row)

            # SHA
            sha_item = QTableWidgetItem(commit.short_sha)
            sha_item.setData(Qt.ItemDataRole.UserRole, commit.sha)
            self._commits_table.setItem(row, 0, sha_item)

            # Author
            author_item = QTableWidgetItem(commit.author.name)
            self._commits_table.setItem(row, 1, author_item)

            # Message (first line)
            message = commit.message.split("\n")[0]
            message_item = QTableWidgetItem(message)
            message_item.setToolTip(commit.message)
            self._commits_table.setItem(row, 2, message_item)

    def _on_push(self) -> None:
        """Handle push button click."""
        remote = self._remote_combo.currentText()
        if not remote:
            QMessageBox.warning(
                self, self.tr("No Remote"), self.tr("Please select a remote to push to.")
            )
            return

        force = self._force_check.isChecked()
        set_upstream = self._set_upstream_check.isChecked()

        # Confirm force push
        if force:
            reply = QMessageBox.warning(
                self,
                self.tr("Force Push Warning"),
                self.tr(
                    "Force push will overwrite remote history!\n\n"
                    "This can cause data loss for others working on this branch.\n\n"
                    "Are you sure you want to force push?"
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

        # Store settings for caller
        self._selected_remote = remote
        self._force_push = force
        self._set_upstream = set_upstream
        self._push_tags = self._push_tags_check.isChecked()

        self.accept()

    def get_push_settings(self) -> dict:
        """
        Get the selected push settings.

        Returns:
            Dictionary with remote, force, set_upstream, and up_to_sha keys
        """
        return {
            "remote": getattr(self, "_selected_remote", None),
            "force": getattr(self, "_force_push", False),
            "set_upstream": getattr(self, "_set_upstream", False),
            "push_tags": getattr(self, "_push_tags", False),
            "up_to_sha": self._up_to_sha,
            "commit_count": len(self._commits),
        }

    def get_commits(self) -> list[Commit]:
        """Get the commits to be pushed."""
        return self._commits
