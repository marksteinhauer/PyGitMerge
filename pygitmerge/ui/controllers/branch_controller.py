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
Branch operations controller.

Handles branch create, delete, rename, compare, publish, and upstream operations.
Note: The complex _on_branch_checkout method remains in MainWindow due to
its extensive dependencies on merge/rebase conflict handling.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
)

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class BranchController:
    """
    Controller for branch operations.

    Handles:
    - Branch creation and deletion
    - Branch renaming (local and remote)
    - Branch comparison
    - Branch publishing (push -u)
    - Upstream configuration
    - Remote branch deletion

    Note: Branch checkout is handled by MainWindow due to complex
    merge/rebase conflict handling requirements.
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_branch_create(self) -> None:
        """Handle branch create request."""
        w = self._window
        if not w._git_wrapper:
            return

        branch_name, ok = QInputDialog.getText(
            w,
            w.tr("Create Branch"),
            w.tr("Enter new branch name:"),
        )

        if ok and branch_name:
            try:
                w._git_wrapper.create_branch(branch_name)
                w._load_branches()
                w._status_label.setText(w.tr("Created branch: {name}").format(name=branch_name))
            except Exception as e:
                QMessageBox.critical(
                    w,
                    w.tr("Create Failed"),
                    w.tr("Failed to create branch:\n{error}").format(error=e),
                )

    def on_branch_delete(self, branch_name: str) -> None:
        """
        Handle branch delete request.

        Args:
            branch_name: Name of branch to delete
        """
        w = self._window
        if not w._git_wrapper:
            return

        reply = QMessageBox.question(
            w,
            w.tr("Delete Branch"),
            w.tr("Are you sure you want to delete branch '{name}'?").format(name=branch_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                w._git_wrapper.delete_branch(branch_name)
                w._load_branches()
                w._status_label.setText(w.tr("Deleted branch: {name}").format(name=branch_name))
            except Exception as e:
                QMessageBox.critical(
                    w,
                    w.tr("Delete Failed"),
                    w.tr("Failed to delete branch:\n{error}").format(error=e),
                )

    def on_branch_rename(self, branch_name: str) -> None:
        """
        Handle branch rename request.

        Args:
            branch_name: Current name of branch to rename
        """
        w = self._window
        if not w._git_wrapper:
            return

        tracking_info = w._git_wrapper.get_branch_tracking_info(branch_name)
        has_remote = False
        if tracking_info:
            has_remote = tracking_info.get("upstream") or tracking_info.get("remote_exists")

        dialog = QDialog(w)
        dialog.setWindowTitle(w.tr("Rename Branch"))
        dialog.setMinimumWidth(400)

        layout = QVBoxLayout(dialog)

        form_layout = QFormLayout()
        form_layout.addRow(w.tr("Current name:"), QLabel(branch_name))

        name_input = QLineEdit(branch_name)
        name_input.selectAll()
        form_layout.addRow(w.tr("New name:"), name_input)
        layout.addLayout(form_layout)

        rename_remote_checkbox = None
        if has_remote:
            layout.addSpacing(10)
            rename_remote_checkbox = QCheckBox(w.tr("Also rename on remote"))
            rename_remote_checkbox.setChecked(True)
            layout.addWidget(rename_remote_checkbox)

            warning_label = QLabel(
                w.tr(
                    "⚠ The remote branch will be renamed.\n"
                    "   Other developers will need to checkout the new branch.\n"
                    "   (No data will be lost)"
                )
            )
            warning_label.setProperty("class", "warning-text")
            warning_label.setStyleSheet("margin-left: 20px;")
            layout.addWidget(warning_label)

        layout.addSpacing(10)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        name_input.setFocus()

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        new_name = name_input.text().strip()
        if not new_name or new_name == branch_name:
            return

        rename_remote = rename_remote_checkbox.isChecked() if rename_remote_checkbox else False

        try:
            if rename_remote and has_remote:
                w._git_wrapper.rename_branch_with_remote(branch_name, new_name)
                w._status_label.setText(
                    w.tr("Renamed branch: {old} → {new} (local + remote)").format(
                        old=branch_name, new=new_name
                    )
                )
            else:
                w._git_wrapper.rename_branch(branch_name, new_name)
                w._status_label.setText(
                    w.tr("Renamed branch: {old} → {new}").format(old=branch_name, new=new_name)
                )
            w._load_branches()
        except Exception as e:
            QMessageBox.critical(
                w, w.tr("Rename Failed"), w.tr("Failed to rename branch:\n{error}").format(error=e)
            )

    def on_branch_compare(self, branch_name: str) -> None:
        """
        Handle compare branch request from branch view.

        Args:
            branch_name: Branch to compare with current
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.branch_compare_dialog import BranchCompareDialog

        dialog = BranchCompareDialog(w._git_wrapper, w)
        head_branch = w._git_wrapper.get_head()
        current_branch = head_branch.name if head_branch else None
        if current_branch:
            idx = dialog._base_combo.findText(current_branch)
            if idx >= 0:
                dialog._base_combo.setCurrentIndex(idx)
        idx = dialog._compare_combo.findText(branch_name)
        if idx >= 0:
            dialog._compare_combo.setCurrentIndex(idx)

        dialog._on_compare()

        if dialog.exec() == dialog.DialogCode.Accepted:
            w._on_merge_branch(branch_name)

    def on_branch_merge_selected(self, branch_name: str) -> None:
        """
        Handle merge branch request from branch view context menu.

        Args:
            branch_name: Branch to merge into current
        """
        self._window._on_merge_branch(branch_name)

    def on_branch_filter_changed(self, show_all: bool) -> None:
        """
        Handle branch filter change in commit view.

        Args:
            show_all: True to show commits from all branches
        """
        self._window._load_commits()

    def on_branch_selected(self, branch_name: str) -> None:
        """
        Handle branch selection in branch view (single-click).

        Updates commit history to show commits for the selected branch.

        Args:
            branch_name: Name of the selected branch
        """
        w = self._window
        w._selected_branch = branch_name
        w._load_commits()
        w._status_label.setText(w.tr("Showing commits for: {name}").format(name=branch_name))

    def on_branch_publish(self, branch_name: str) -> None:
        """
        Handle branch publish request (push -u).

        Args:
            branch_name: Name of the branch to publish
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._status_label.setText(w.tr("Publishing {name}...").format(name=branch_name))
            QApplication.processEvents()

            w._git_wrapper.publish_branch(branch_name)

            w._load_branches()
            w._status_label.setText(w.tr("Published branch: {name}").format(name=branch_name))
            w._logger.info(f"Published branch: {branch_name}")

            QMessageBox.information(
                w,
                w.tr("Branch Published"),
                w.tr(
                    "Branch '{name}' has been pushed to origin.\n\n"
                    "Tracking is now set up for origin/{name}."
                ).format(name=branch_name),
            )

        except Exception as e:
            w._logger.exception(f"Failed to publish branch: {branch_name}")
            QMessageBox.warning(w, w.tr("Publish Failed"), str(e))
            w._status_label.setText(w.tr("Publish failed"))

    def on_branch_set_upstream(self, branch_name: str) -> None:
        """
        Handle set upstream request.

        Args:
            branch_name: Name of the branch to set upstream for
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            upstream = f"origin/{branch_name}"
            w._status_label.setText(w.tr("Setting upstream for {name}...").format(name=branch_name))
            QApplication.processEvents()

            w._git_wrapper.set_upstream(branch_name, upstream)

            w._load_branches()
            w._status_label.setText(
                w.tr("Upstream set: {branch} → {upstream}").format(
                    branch=branch_name, upstream=upstream
                )
            )
            w._logger.info(f"Set upstream for {branch_name} to {upstream}")

        except Exception as e:
            w._logger.exception(f"Failed to set upstream for: {branch_name}")
            QMessageBox.warning(w, w.tr("Set Upstream Failed"), str(e))
            w._status_label.setText(w.tr("Set upstream failed"))

    def on_branch_unset_upstream(self, branch_name: str) -> None:
        """
        Handle unset upstream request.

        Args:
            branch_name: Name of the branch to unset upstream for
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._status_label.setText(
                w.tr("Removing upstream for {name}...").format(name=branch_name)
            )
            QApplication.processEvents()

            w._git_wrapper.unset_upstream(branch_name)

            w._load_branches()
            w._status_label.setText(w.tr("Upstream removed for {name}").format(name=branch_name))
            w._logger.info(f"Removed upstream for {branch_name}")

        except Exception as e:
            w._logger.exception(f"Failed to unset upstream for: {branch_name}")
            QMessageBox.warning(w, w.tr("Remove Upstream Failed"), str(e))
            w._status_label.setText(w.tr("Remove upstream failed"))

    def on_delete_remote_branch(self, remote_branch_name: str) -> None:
        """
        Handle delete remote branch request.

        Args:
            remote_branch_name: Full remote branch name (e.g., "origin/feature-xyz")
        """
        w = self._window
        if not w._git_wrapper:
            return

        if "/" not in remote_branch_name:
            w._logger.error(f"Invalid remote branch name: {remote_branch_name}")
            QMessageBox.warning(
                w,
                w.tr("Invalid Branch"),
                w.tr(
                    "'{name}' is not a valid remote branch name.\n\n"
                    "Expected format: remote/branch (e.g., origin/feature)"
                ).format(name=remote_branch_name),
            )
            return

        parts = remote_branch_name.split("/", 1)
        remote_name = parts[0]
        branch_name = parts[1]

        reply = QMessageBox.question(
            w,
            w.tr("Delete Remote Branch"),
            w.tr(
                "Are you sure you want to delete:\n\n"
                "  {branch}\n\n"
                "This will remove the branch from the remote server ({remote}).\n\n"
                "The local branch (if it exists) will remain unchanged.\n\n"
                "⚠️ Other team members will still have this branch in their\n"
                "   repositories until they prune."
            ).format(branch=remote_branch_name, remote=remote_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            w._status_label.setText(
                w.tr("Deleting remote branch {name}...").format(name=remote_branch_name)
            )
            w.repaint()

            w._git_wrapper.delete_remote_branch(branch_name, remote=remote_name)
            w._status_label.setText(
                w.tr("Deleted remote branch: {name}").format(name=remote_branch_name)
            )
            w._logger.info(f"Deleted remote branch: {remote_branch_name}")
            w._load_branches()
        except GitOperationError as e:
            w._logger.exception(f"Failed to delete remote branch: {remote_branch_name}")
            QMessageBox.warning(w, w.tr("Delete Failed"), str(e))
            w._status_label.setText(w.tr("Delete remote branch failed"))
