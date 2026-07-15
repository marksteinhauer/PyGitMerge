# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Dialog for handling upstream rebase (force-push) situations."""

from enum import Enum, auto

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QRadioButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.models.remote import UpstreamRebaseInfo
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.help_button import HelpButtonSmall


class ResolutionStrategy(Enum):
    """Available strategies for resolving an upstream rebase."""

    ACCEPT_REMOTE = auto()
    REBASE_ONTO_REMOTE = auto()
    BACKUP_AND_ACCEPT = auto()


class UpstreamRebaseDialog(BaseDialog):
    """
    Dialog for explaining and resolving upstream rebase situations.

    This dialog is shown when PyGitMerge detects that the upstream branch
    was force-pushed (rebased), causing local commits to become orphaned.

    It provides:
    - Clear explanation of what happened
    - List of affected local commits
    - List of new remote commits
    - Three resolution strategies with explanations
    - Option to create backup before any destructive action
    """

    resolution_requested = pyqtSignal(ResolutionStrategy, bool)  # strategy, create_backup

    def __init__(
        self,
        rebase_info: UpstreamRebaseInfo,
        parent: QWidget | None = None,
    ):
        """
        Initialize the upstream rebase dialog.

        Args:
            rebase_info: Information about the detected upstream rebase
            parent: Optional parent widget
        """
        self._rebase_info = rebase_info

        # Initialize base dialog with logging
        super().__init__(
            parent,
            local_branch=rebase_info.local_branch,
            remote_branch=rebase_info.remote_branch,
            local_commits=rebase_info.local_commits_ahead,
            remote_commits=rebase_info.remote_commits_ahead,
            severity=rebase_info.severity,
        )

        self._setup_ui()
        self._connect_signals()
        self._populate_commit_lists()
        self._update_resolution_descriptions()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Upstream Branch Was Rebased"))
        self.setMinimumSize(650, 550)
        self.resize(700, 600)

        layout = QVBoxLayout(self)

        # Explanation section
        explanation_group = self._create_explanation_section()
        layout.addWidget(explanation_group)

        # Commit lists section
        commits_group = self._create_commits_section()
        layout.addWidget(commits_group, 1)  # Give this section more space

        # Resolution options section
        resolution_group = self._create_resolution_section()
        layout.addWidget(resolution_group)

        # Backup checkbox
        self._backup_checkbox = QCheckBox(self.tr("Automatically create backup before any action"))
        self._backup_checkbox.setChecked(True)
        self._backup_checkbox.setToolTip(
            self.tr(
                "Creates a backup branch '{branch}-backup-YYYY-MM-DD' before making any changes"
            ).format(branch=self._rebase_info.local_branch)
        )
        layout.addWidget(self._backup_checkbox)

        # Dialog buttons
        button_layout = QHBoxLayout()

        # Help button on the left
        help_btn = HelpButtonSmall(
            "concepts/force-push",
            tooltip=self.tr("Help: Force-Push and Upstream Rebase"),
        )
        button_layout.addWidget(help_btn)

        button_layout.addStretch()

        self._cancel_btn = QPushButton(self.tr("Cancel"))
        button_layout.addWidget(self._cancel_btn)

        self._resolve_btn = QPushButton(self.tr("Resolve"))
        self._resolve_btn.setDefault(True)
        button_layout.addWidget(self._resolve_btn)

        layout.addLayout(button_layout)

    def _create_explanation_section(self) -> QGroupBox:
        """Create the explanation section explaining what happened."""
        group = QGroupBox(self.tr("What happened?"))
        layout = QVBoxLayout()

        # Main explanation - use plain text, bold via stylesheet
        explanation = QLabel(
            self.tr(
                "Someone force-pushed the branch '{remote_branch}'.\n\n"
                "The commits on the remote were rewritten (rebased), and your local branch "
                "'{local_branch}' is still based on the OLD commits "
                "that no longer exist on the remote."
            ).format(
                remote_branch=self._rebase_info.remote_branch,
                local_branch=self._rebase_info.local_branch,
            )
        )
        explanation.setWordWrap(True)
        layout.addWidget(explanation)

        # Impact warning if user has local work - use theme-aware warning class
        if self._rebase_info.has_local_work:
            impact = QLabel(
                self.tr(
                    "⚠ Warning: You have {count} local commit(s) "
                    "that need to be preserved or they will be lost!"
                ).format(count=self._rebase_info.local_commits_ahead)
            )
            impact.setWordWrap(True)
            impact.setProperty("class", "warning-text")
            impact.setStyleSheet("font-weight: bold;")
            layout.addWidget(impact)

        group.setLayout(layout)
        return group

    def _create_commits_section(self) -> QGroupBox:
        """Create the section showing affected commits."""
        group = QGroupBox(self.tr("Affected Commits"))
        layout = QVBoxLayout()

        # Splitter for two commit lists
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Local commits (orphaned)
        local_widget = QWidget()
        local_layout = QVBoxLayout(local_widget)
        local_layout.setContentsMargins(0, 0, 0, 0)

        # Local commits header with optional warning
        local_header_layout = QHBoxLayout()
        local_header_layout.setContentsMargins(0, 0, 0, 0)
        local_header_layout.setSpacing(5)

        local_header = QLabel(
            self.tr("Your local commits ({count}):").format(
                count=self._rebase_info.local_commits_ahead
            )
        )
        local_header.setStyleSheet("font-weight: bold;")
        local_header_layout.addWidget(local_header)

        if self._rebase_info.has_local_work:
            affected_label = QLabel(self.tr("Affected!"))
            affected_label.setProperty("class", "warning-text")
            affected_label.setStyleSheet("font-weight: bold;")
            local_header_layout.addWidget(affected_label)

        local_header_layout.addStretch()
        local_layout.addLayout(local_header_layout)

        self._local_commits_list = QListWidget()
        self._local_commits_list.setAlternatingRowColors(True)
        local_layout.addWidget(self._local_commits_list)
        splitter.addWidget(local_widget)

        # Remote commits (new)
        remote_widget = QWidget()
        remote_layout = QVBoxLayout(remote_widget)
        remote_layout.setContentsMargins(0, 0, 0, 0)

        remote_header = QLabel(
            self.tr("New remote commits ({count}):").format(
                count=self._rebase_info.remote_commits_ahead
            )
        )
        remote_header.setStyleSheet("font-weight: bold;")
        remote_layout.addWidget(remote_header)

        self._remote_commits_list = QListWidget()
        self._remote_commits_list.setAlternatingRowColors(True)
        remote_layout.addWidget(self._remote_commits_list)
        splitter.addWidget(remote_widget)

        layout.addWidget(splitter)
        group.setLayout(layout)
        return group

    def _create_resolution_section(self) -> QGroupBox:
        """Create the resolution options section."""
        group = QGroupBox(self.tr("How do you want to proceed?"))
        layout = QVBoxLayout()

        # Radio button group
        self._resolution_group = QButtonGroup()

        # Option 1: Accept remote
        self._accept_remote_radio = QRadioButton(self.tr("Accept remote version"))
        self._accept_remote_description = QLabel()
        self._accept_remote_description.setWordWrap(True)
        self._accept_remote_description.setStyleSheet("margin-left: 25px; color: palette(mid);")
        layout.addWidget(self._accept_remote_radio)
        layout.addWidget(self._accept_remote_description)
        self._resolution_group.addButton(self._accept_remote_radio)

        # Option 2: Rebase local onto remote
        self._rebase_onto_radio = QRadioButton(self.tr("Rebase local commits onto new remote"))
        self._rebase_onto_description = QLabel(
            self.tr(
                "Re-applies your local work on top of the new remote commits. "
                "This may require conflict resolution if changes overlap."
            )
        )
        self._rebase_onto_description.setWordWrap(True)
        self._rebase_onto_description.setStyleSheet("margin-left: 25px; color: palette(mid);")
        layout.addWidget(self._rebase_onto_radio)
        layout.addWidget(self._rebase_onto_description)
        self._resolution_group.addButton(self._rebase_onto_radio)

        # Option 3: Backup and accept (safest)
        self._backup_accept_radio = QRadioButton(
            self.tr("Create backup, then accept remote (safest)")
        )
        self._backup_accept_description = QLabel(
            self.tr(
                "Creates a backup branch with your current state, then resets to remote. "
                "You can cherry-pick your commits later if needed."
            )
        )
        self._backup_accept_description.setWordWrap(True)
        self._backup_accept_description.setStyleSheet("margin-left: 25px; color: palette(mid);")
        layout.addWidget(self._backup_accept_radio)
        layout.addWidget(self._backup_accept_description)
        self._resolution_group.addButton(self._backup_accept_radio)

        # Set default selection based on situation
        if self._rebase_info.has_local_work:
            # If user has local work, recommend backup & accept (safest)
            self._backup_accept_radio.setChecked(True)
        else:
            # If no local work, recommend accept remote
            self._accept_remote_radio.setChecked(True)

        group.setLayout(layout)
        return group

    def _connect_signals(self) -> None:
        """Connect signal handlers."""
        self._cancel_btn.clicked.connect(self.reject)
        self._resolve_btn.clicked.connect(self._on_resolve)
        self._resolution_group.buttonToggled.connect(self._on_resolution_changed)

    def _populate_commit_lists(self) -> None:
        """Populate the commit lists with data."""
        # Local commits
        self._local_commits_list.clear()
        for commit in self._rebase_info.orphaned_commits:
            sha = commit.get("sha", "")[:7]
            message = commit.get("message_short", "")
            item = QListWidgetItem(f"{sha} {message}")
            item.setToolTip(
                self.tr("SHA: {sha}\nMessage: {message}").format(
                    sha=commit.get("sha", ""), message=message
                )
            )
            self._local_commits_list.addItem(item)

        if not self._rebase_info.orphaned_commits:
            item = QListWidgetItem(self.tr("(no commits to display)"))
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            self._local_commits_list.addItem(item)

        # Remote commits
        self._remote_commits_list.clear()
        for commit in self._rebase_info.new_remote_commits:
            sha = commit.get("sha", "")[:7]
            message = commit.get("message_short", "")
            item = QListWidgetItem(f"{sha} {message}")
            item.setToolTip(
                self.tr("SHA: {sha}\nMessage: {message}").format(
                    sha=commit.get("sha", ""), message=message
                )
            )
            self._remote_commits_list.addItem(item)

        if not self._rebase_info.new_remote_commits:
            item = QListWidgetItem(self.tr("(no commits to display)"))
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            self._remote_commits_list.addItem(item)

    def _update_resolution_descriptions(self) -> None:
        """Update resolution option descriptions based on context."""
        if self._rebase_info.has_local_work:
            self._accept_remote_description.setText(
                self.tr(
                    "⚠ Warning: Resets your branch to the remote version. "
                    "Your {count} local commit(s) will be lost!"
                ).format(count=self._rebase_info.local_commits_ahead)
            )
            # Apply warning style - use class for theme-aware color
            self._accept_remote_description.setProperty("class", "warning-text")
            self._accept_remote_description.setStyleSheet("margin-left: 25px; font-weight: bold;")
            # Force style update
            self._accept_remote_description.style().unpolish(self._accept_remote_description)
            self._accept_remote_description.style().polish(self._accept_remote_description)
        else:
            self._accept_remote_description.setText(
                self.tr(
                    "Resets your branch to match the remote version. "
                    "This is safe since you have no additional local commits."
                )
            )
            # Reset to normal style
            self._accept_remote_description.setProperty("class", "")
            self._accept_remote_description.setStyleSheet("margin-left: 25px; color: palette(mid);")

    def _on_resolution_changed(self) -> None:
        """Handle resolution option change."""
        # Disable backup checkbox for backup_and_accept (it always creates backup)
        is_backup_accept = self._backup_accept_radio.isChecked()
        self._backup_checkbox.setEnabled(not is_backup_accept)
        if is_backup_accept:
            self._backup_checkbox.setChecked(True)

    def _on_resolve(self) -> None:
        """Handle resolve button click."""
        # Determine selected strategy
        if self._accept_remote_radio.isChecked():
            strategy = ResolutionStrategy.ACCEPT_REMOTE
        elif self._rebase_onto_radio.isChecked():
            strategy = ResolutionStrategy.REBASE_ONTO_REMOTE
        else:  # backup_accept_radio
            strategy = ResolutionStrategy.BACKUP_AND_ACCEPT

        create_backup = self._backup_checkbox.isChecked()

        # Emit signal and accept dialog
        self.resolution_requested.emit(strategy, create_backup)
        self.accept()

    def get_selected_strategy(self) -> ResolutionStrategy:
        """Get the currently selected resolution strategy."""
        if self._accept_remote_radio.isChecked():
            return ResolutionStrategy.ACCEPT_REMOTE
        elif self._rebase_onto_radio.isChecked():
            return ResolutionStrategy.REBASE_ONTO_REMOTE
        else:
            return ResolutionStrategy.BACKUP_AND_ACCEPT

    def get_create_backup(self) -> bool:
        """Get whether backup should be created."""
        return self._backup_checkbox.isChecked()

    def get_rebase_info(self) -> UpstreamRebaseInfo:
        """Get the rebase info this dialog is handling."""
        return self._rebase_info
