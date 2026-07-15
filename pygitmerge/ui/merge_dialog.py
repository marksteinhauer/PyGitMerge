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
Merge dialog for selecting branch and initiating merge.
"""

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialogButtonBox,
    QGroupBox,
    QLabel,
    QMessageBox,
    QVBoxLayout,
)

from pygitmerge.commands.merge_command import MergeCommand
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.conflict import MergeResult
from pygitmerge.ui.base_dialog import BaseDialog


class MergeDialog(BaseDialog):
    """
    Dialog for selecting branch to merge and initiating merge operation.

    Features:
    - Branch selection dropdown
    - Current branch display
    - Auto-resolve option
    - Merge execution
    - Success/conflict reporting
    """

    def __init__(self, git_wrapper: GitWrapper, parent=None):
        """
        Initialize merge dialog.

        Args:
            git_wrapper: GitWrapper instance for the repository
            parent: Parent widget
        """
        self._git = git_wrapper
        self._merge_command = MergeCommand(git_wrapper)
        self._merge_result: MergeResult | None = None

        # Get current branch before super().__init__() so we can log it
        current_branch = self._git.get_head()
        current_branch_name = current_branch.name if current_branch else "HEAD (detached)"

        super().__init__(parent, current_branch=current_branch_name)

        self.setWindowTitle(self.tr("Merge Branch"))
        self.setMinimumWidth(500)

        self._setup_ui()
        self._load_branches()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)

        # Current branch info
        info_group = QGroupBox(self.tr("Merge Into"))
        info_layout = QVBoxLayout(info_group)

        current_branch = self._git.get_head()
        current_branch_name = current_branch.name if current_branch else "HEAD (detached)"

        self.current_branch_label = QLabel(f"<b>{current_branch_name}</b>")
        info_layout.addWidget(self.current_branch_label)

        layout.addWidget(info_group)

        # Branch selection
        branch_group = QGroupBox(self.tr("Select Branch to Merge"))
        branch_layout = QVBoxLayout(branch_group)

        self.branch_combo = QComboBox()
        self.branch_combo.setPlaceholderText(self.tr("Select a branch..."))
        branch_layout.addWidget(self.branch_combo)

        layout.addWidget(branch_group)

        # Options
        options_group = QGroupBox(self.tr("Options"))
        options_layout = QVBoxLayout(options_group)

        self.auto_resolve_checkbox = QCheckBox(self.tr("Automatically resolve trivial conflicts"))
        self.auto_resolve_checkbox.setChecked(True)
        self.auto_resolve_checkbox.setToolTip(
            self.tr(
                "Automatically resolve conflicts where one side matches the base "
                "or both sides are identical"
            )
        )
        options_layout.addWidget(self.auto_resolve_checkbox)

        layout.addWidget(options_group)

        # Button box
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._on_merge)
        button_box.rejected.connect(self.reject)

        # Change OK button text to "Merge"
        merge_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        if merge_button:
            merge_button.setText(self.tr("Merge"))

        layout.addWidget(button_box)

    def _load_branches(self) -> None:
        """Load available branches into combo box."""
        try:
            branches = self._git.list_branches(local=True, remote=False)

            # Filter out current branch
            current_branch = self._git.get_head()
            current_name = current_branch.name if current_branch else None

            for branch in branches:
                if not branch.is_head and branch.name != current_name:
                    self.branch_combo.addItem(branch.name, branch)

        except Exception as e:
            QMessageBox.warning(
                self,
                self.tr("Error Loading Branches"),
                self.tr("Failed to load branches: {error}").format(error=str(e)),
            )

    def _on_merge(self) -> None:
        """Handle merge button click."""
        selected_branch = self.branch_combo.currentText()

        if not selected_branch:
            QMessageBox.warning(
                self, self.tr("No Branch Selected"), self.tr("Please select a branch to merge.")
            )
            return

        # Confirm merge
        current_branch = self._git.get_head()
        current_name = current_branch.name if current_branch else "HEAD"

        reply = QMessageBox.question(
            self,
            self.tr("Confirm Merge"),
            self.tr("Merge branch '{source}' into '{target}'?").format(
                source=selected_branch, target=current_name
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        # Perform merge
        try:
            auto_resolve = self.auto_resolve_checkbox.isChecked()
            self._merge_result = self._merge_command.start_merge(
                selected_branch, auto_resolve=auto_resolve
            )

            # Handle result
            if self._merge_result.success:
                if self._merge_result.is_fast_forward:
                    QMessageBox.information(
                        self,
                        self.tr("Merge Successful"),
                        self.tr("Fast-forward merge completed.\n\nCommit: {commit}").format(
                            commit=self._merge_result.merge_commit_sha[:8]
                        ),
                    )
                else:
                    message = self.tr("Merge completed successfully.")
                    if self._merge_result.message:
                        message = self._merge_result.message
                    if self._merge_result.merge_commit_sha:
                        message += self.tr("\n\nCommit: {commit}").format(
                            commit=self._merge_result.merge_commit_sha[:8]
                        )

                    QMessageBox.information(self, self.tr("Merge Successful"), message)
                self.accept()

            else:
                # Has conflicts
                conflict_count = len(self._merge_result.conflicts)
                QMessageBox.warning(
                    self,
                    self.tr("Merge Conflicts"),
                    self.tr(
                        "Merge resulted in {count} conflict(s).\n\n"
                        "Please resolve conflicts and complete the merge."
                    ).format(count=conflict_count),
                )
                self.accept()  # Still close dialog but return result

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Merge Failed"),
                self.tr("Failed to merge branch:\n\n{error}").format(error=str(e)),
            )

    def get_merge_result(self) -> MergeResult | None:
        """
        Get the merge result.

        Returns:
            MergeResult or None if merge was not performed
        """
        return self._merge_result
