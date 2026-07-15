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
Empty Repository Dialog for PyGitMerge.

Appears automatically when loading an empty repository (no commits).
Guides users through initial repository setup.
"""

from pathlib import Path

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QCheckBox,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QMessageBox,
    QRadioButton,
    QTextEdit,
    QVBoxLayout,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.utils.logging_config import get_logger

logger = get_logger(__name__)


class EmptyRepositoryDialog(BaseDialog):
    """
    Dialog for initializing an empty repository.

    Features:
    - Choice of default branch name (main/master/custom)
    - Option to create initial commit
    - Custom commit message
    - Option to push to remote (if configured)
    - Remembers user preferences
    """

    def __init__(
        self,
        parent=None,
        repo_path: Path | None = None,
        has_remote: bool = False,
        git_user_name: str | None = None,
        git_user_email: str | None = None,
    ):
        """
        Initialize empty repository dialog.

        Args:
            parent: Parent widget
            repo_path: Path to the repository
            has_remote: Whether repository has a remote configured
            git_user_name: Configured git user.name (None if not set)
            git_user_email: Configured git user.email (None if not set)
        """
        self._repo_path = repo_path
        self._has_remote = has_remote
        self._has_git_identity = bool(git_user_name and git_user_email)
        self._git_user_name = git_user_name or ""
        self._git_user_email = git_user_email or ""

        super().__init__(
            parent,
            repo_path=str(repo_path) if repo_path else None,
            has_remote=has_remote,
        )

        self._setup_ui()
        self._load_preferences()

    def _setup_ui(self) -> None:
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Initialize Repository"))
        self.setMinimumWidth(500)
        self.setMinimumHeight(520)

        layout = QVBoxLayout(self)

        # Content area - groups stay compact at the top
        content_layout = QVBoxLayout()
        content_layout.setSpacing(8)

        # Info label
        info_label = QLabel(
            self.tr("This repository is empty (no commits).\nConfigure the initial setup below:")
        )
        info_label.setWordWrap(True)
        content_layout.addWidget(info_label)

        # Branch name section
        branch_group = QGroupBox(self.tr("Default Branch"))
        branch_layout = QVBoxLayout(branch_group)

        self.radio_main = QRadioButton(self.tr("main (recommended)"))
        self.radio_main.setChecked(True)
        self.radio_main.toggled.connect(self._on_branch_selection_changed)
        branch_layout.addWidget(self.radio_main)

        self.radio_master = QRadioButton(self.tr("master (legacy)"))
        self.radio_master.toggled.connect(self._on_branch_selection_changed)
        branch_layout.addWidget(self.radio_master)

        self.radio_custom = QRadioButton(self.tr("Custom:"))
        self.radio_custom.toggled.connect(self._on_branch_selection_changed)
        branch_layout.addWidget(self.radio_custom)

        self.custom_branch_input = QLineEdit()
        self.custom_branch_input.setPlaceholderText(self.tr("e.g., develop"))
        self.custom_branch_input.setEnabled(False)
        self.custom_branch_input.textChanged.connect(self._validate_input)
        branch_layout.addWidget(self.custom_branch_input)

        content_layout.addWidget(branch_group)

        # Git identity section (only if not configured)
        if not self._has_git_identity:
            identity_group = QGroupBox(self.tr("Git Identity"))
            identity_layout = QVBoxLayout(identity_group)

            warning_label = QLabel(
                self.tr("No git user configured. Please enter your identity for commits:")
            )
            warning_label.setWordWrap(True)
            warning_label.setProperty("class", "warning")
            identity_layout.addWidget(warning_label)

            form_layout = QFormLayout()
            self._name_input = QLineEdit()
            self._name_input.setPlaceholderText(self.tr("e.g., John Doe"))
            self._name_input.textChanged.connect(self._validate_input)
            form_layout.addRow(self.tr("Name:"), self._name_input)

            self._email_input = QLineEdit()
            self._email_input.setPlaceholderText(self.tr("e.g., john@example.com"))
            self._email_input.textChanged.connect(self._validate_input)
            form_layout.addRow(self.tr("Email:"), self._email_input)

            identity_layout.addLayout(form_layout)
            content_layout.addWidget(identity_group)

        # Initial commit section
        commit_group = QGroupBox(self.tr("Initial Commit"))
        commit_layout = QVBoxLayout(commit_group)

        self.create_commit_checkbox = QCheckBox(self.tr("Create initial commit"))
        self.create_commit_checkbox.setChecked(True)
        self.create_commit_checkbox.toggled.connect(self._on_commit_checkbox_changed)
        commit_layout.addWidget(self.create_commit_checkbox)

        commit_msg_label = QLabel(self.tr("Commit message:"))
        commit_layout.addWidget(commit_msg_label)

        self.commit_message_input = QTextEdit()
        self.commit_message_input.setPlaceholderText(self.tr("Initial commit"))
        self.commit_message_input.setMaximumHeight(80)
        self.commit_message_input.setText(self.tr("Initial commit"))
        commit_layout.addWidget(self.commit_message_input)

        content_layout.addWidget(commit_group)

        # Push to remote section (only if remote exists)
        if self._has_remote:
            push_group = QGroupBox(self.tr("Remote"))
            push_layout = QVBoxLayout(push_group)

            self.push_checkbox = QCheckBox(self.tr("Push to remote after initialization"))
            self.push_checkbox.setChecked(False)
            push_layout.addWidget(self.push_checkbox)

            content_layout.addWidget(push_group)
        else:
            self.push_checkbox = None

        # Add content at top, stretch pushes buttons to bottom
        layout.addLayout(content_layout)
        layout.addStretch()

        # Button box
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)

        layout.addWidget(self.button_box)

        # Initial validation
        self._validate_input()

    def _on_branch_selection_changed(self) -> None:
        """Handle branch selection radio button changes."""
        self.custom_branch_input.setEnabled(self.radio_custom.isChecked())
        self._validate_input()

    def _on_commit_checkbox_changed(self, checked: bool) -> None:
        """
        Handle commit checkbox changes.

        Args:
            checked: Whether checkbox is checked
        """
        self.commit_message_input.setEnabled(checked)
        if self.push_checkbox:
            # Can only push if creating a commit
            self.push_checkbox.setEnabled(checked)
            if not checked:
                self.push_checkbox.setChecked(False)

    def _validate_input(self) -> None:
        """Validate user input and enable/disable OK button."""
        ok_button = self.button_box.button(QDialogButtonBox.StandardButton.Ok)

        # Check git identity (if fields are shown)
        if not self._has_git_identity:
            if not self._name_input.text().strip() or not self._email_input.text().strip():
                ok_button.setEnabled(False)
                return

        # Check branch name
        if self.radio_custom.isChecked():
            branch_name = self.custom_branch_input.text().strip()
            if not branch_name:
                ok_button.setEnabled(False)
                return
            # Basic branch name validation
            if any(c in branch_name for c in [" ", "~", "^", ":", "?", "*", "["]):
                ok_button.setEnabled(False)
                return

        ok_button.setEnabled(True)

    def _load_preferences(self) -> None:
        """Load user preferences from QSettings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")

        # Load preferred branch name
        preferred_branch = settings.value("repository/default_branch", "main")
        if preferred_branch == "main":
            self.radio_main.setChecked(True)
        elif preferred_branch == "master":
            self.radio_master.setChecked(True)
        else:
            self.radio_custom.setChecked(True)
            self.custom_branch_input.setText(preferred_branch)

        # Load create commit preference
        create_commit = settings.value("repository/create_initial_commit", True, type=bool)
        self.create_commit_checkbox.setChecked(create_commit)

    def _save_preferences(self) -> None:
        """Save user preferences to QSettings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")

        # Save branch preference
        branch_name = self.get_branch_name()
        settings.setValue("repository/default_branch", branch_name)

        # Save create commit preference
        settings.setValue(
            "repository/create_initial_commit", self.create_commit_checkbox.isChecked()
        )

    def _on_accept(self) -> None:
        """Handle OK button click."""
        # Validate one more time
        if self.radio_custom.isChecked():
            branch_name = self.custom_branch_input.text().strip()
            if not branch_name:
                QMessageBox.warning(
                    self,
                    self.tr("Invalid Branch Name"),
                    self.tr("Please enter a branch name."),
                )
                return

        # Save preferences for next time
        self._save_preferences()

        # Update log params with final values
        self.update_log_params(
            branch=self.get_branch_name(),
            create_commit=self.should_create_commit(),
            push=self.should_push() if self._has_remote else False,
        )

        self.accept()

    def get_branch_name(self) -> str:
        """
        Get selected branch name.

        Returns:
            Branch name (e.g., "main", "master", or custom)
        """
        if self.radio_main.isChecked():
            return "main"
        elif self.radio_master.isChecked():
            return "master"
        else:
            return self.custom_branch_input.text().strip()

    def should_create_commit(self) -> bool:
        """
        Check if initial commit should be created.

        Returns:
            True if commit should be created
        """
        return self.create_commit_checkbox.isChecked()

    def get_commit_message(self) -> str:
        """
        Get commit message.

        Returns:
            Commit message text
        """
        return self.commit_message_input.toPlainText().strip() or self.tr("Initial commit")

    def needs_git_identity(self) -> bool:
        """Check if git identity needs to be configured."""
        return not self._has_git_identity

    def get_author_name(self) -> str:
        """Get author name (from input or existing config)."""
        if self._has_git_identity:
            return self._git_user_name
        return self._name_input.text().strip()

    def get_author_email(self) -> str:
        """Get author email (from input or existing config)."""
        if self._has_git_identity:
            return self._git_user_email
        return self._email_input.text().strip()

    def should_push(self) -> bool:
        """
        Check if changes should be pushed to remote.

        Returns:
            True if should push (only if remote exists)
        """
        if not self._has_remote or not self.push_checkbox:
            return False
        return self.push_checkbox.isChecked()
