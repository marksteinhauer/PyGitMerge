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
Checkout controller.

Handles checkout operations for branches and commits.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import QApplication, QCheckBox, QMessageBox, QProgressDialog

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class CheckoutController:
    """
    Controller for checkout operations.

    Handles:
    - Branch checkout
    - Commit checkout (detached HEAD)
    - Uncommitted changes warnings
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_checkout_commit(self, commit_sha: str) -> None:
        """
        Handle checkout commit request.

        Args:
            commit_sha: SHA of the commit to checkout
        """
        w = self._window
        if not w._git_wrapper:
            return

        # Get commit info for the dialog
        short_sha = commit_sha[:7]
        commit_info = w._git_wrapper.get_commit(commit_sha)
        commit_message = commit_info.message.split("\n")[0] if commit_info else "Unknown"

        # Truncate message if too long
        if len(commit_message) > 60:
            commit_message = commit_message[:57] + "..."

        # Detached HEAD warning
        result = QMessageBox.warning(
            w,
            w.tr("Checkout Commit (Detached HEAD)"),
            w.tr(
                "⚠️ Detached HEAD Warning\n\n"
                "This will checkout:\n\n"
                "  {sha}: {message}\n\n"
                "You are about to enter 'detached HEAD' state.\n"
                "This means:\n\n"
                "  • You are NOT on any branch\n"
                "  • Any commits you make will not belong to any branch\n"
                "  • When you switch away, those commits may be lost\n\n"
                "If you want to make changes:\n"
                "  1. Checkout this commit\n"
                "  2. Create a new branch from here\n"
                "  3. Make your changes\n\n"
                "Continue with checkout?"
            ).format(sha=short_sha, message=commit_message),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result != QMessageBox.StandardButton.Yes:
            w._status_label.setText(w.tr("Checkout cancelled"))
            return

        # Progress dialog - only shows if checkout takes > 500ms
        progress = QProgressDialog(
            w.tr("Checking out {sha}...").format(sha=short_sha),
            None,
            0,
            4,
            w,
        )
        progress.setWindowTitle(w.tr("Commit Checkout"))
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(500)
        progress.setAutoClose(True)

        # Perform the checkout
        try:
            progress.setValue(0)
            QApplication.processEvents()

            w._git_wrapper.checkout_commit(commit_sha)
            progress.setValue(1)
            QApplication.processEvents()

            # Reload everything
            w._repository = w._git_wrapper.get_repository_info()
            w._update_repository_info()
            progress.setValue(2)
            QApplication.processEvents()

            w._load_commits()
            w._changes_view.refresh()
            w._files_view.refresh()
            progress.setValue(3)
            QApplication.processEvents()

            w._load_branches()
            progress.setValue(4)

            w._status_label.setText(w.tr("Checked out {sha} (detached HEAD)").format(sha=short_sha))
            w._logger.info(f"Checked out commit {short_sha} (detached HEAD)")

            # Info dialog with next steps
            QMessageBox.information(
                w,
                w.tr("Detached HEAD"),
                w.tr(
                    "Successfully checked out {sha}\n\n"
                    "⚠️ You are now in detached HEAD state.\n\n"
                    "If you want to make changes:\n"
                    "  → Right-click a branch and select 'Create Branch'\n"
                    "  → Or use Git → Branches → Create Branch\n\n"
                    "To return to a branch:\n"
                    "  → Double-click any branch in the Branches tab"
                ).format(sha=short_sha),
            )

        except Exception as e:
            w._logger.exception(f"Failed to checkout commit {short_sha}")
            QMessageBox.critical(
                w,
                w.tr("Checkout Failed"),
                w.tr("Failed to checkout commit {sha}:\n\n{error}").format(
                    sha=short_sha, error=str(e)
                ),
            )
            w._status_label.setText(w.tr("Checkout failed"))

    def on_branch_checkout(self, branch_name: str) -> None:
        """
        Handle branch checkout request.

        Args:
            branch_name: Name of branch to checkout
        """
        from pygitmerge.core.exceptions import GitOperationError

        w = self._window
        if not w._git_wrapper:
            return

        if not self._check_uncommitted_changes_warning(branch_name):
            return

        try:
            self._do_branch_checkout(branch_name)
        except GitOperationError as e:
            if not self._handle_conflict_checkout_error(branch_name, str(e)):
                QMessageBox.critical(
                    w,
                    w.tr("Checkout Failed"),
                    w.tr("Failed to checkout branch:\n{error}").format(error=e),
                )
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Checkout Failed"),
                w.tr("Failed to checkout branch:\n{error}").format(error=e),
            )

    def _do_branch_checkout(self, branch_name: str) -> None:
        """Perform the branch checkout with progress feedback and UI reload."""
        w = self._window

        progress = QProgressDialog(
            w.tr("Switching to branch '{branch}'...").format(branch=branch_name),
            None,
            0,
            5,
            w,
        )
        progress.setWindowTitle(w.tr("Branch Checkout"))
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(500)
        progress.setAutoClose(True)

        progress.setValue(0)
        QApplication.processEvents()

        w._git_wrapper.checkout_branch(branch_name)
        progress.setValue(1)
        QApplication.processEvents()

        w._repository = w._git_wrapper.get_repository_info()
        progress.setValue(2)
        QApplication.processEvents()

        w._update_repository_info()
        w._load_branches()
        progress.setValue(3)
        QApplication.processEvents()

        w._branch_view.select_current_branch()
        w._selected_branch = None
        w._load_commits()
        progress.setValue(4)
        QApplication.processEvents()

        w._changes_view.refresh()
        w._files_view.refresh()
        w._recent_projects_panel.update_current_repository_branch()
        progress.setValue(5)

        w._status_label.setText(w.tr("Checked out: {branch}").format(branch=branch_name))

    def _handle_conflict_checkout_error(self, branch_name: str, error_msg: str) -> bool:
        """Handle GitOperationError that may be caused by conflicts.

        Returns True if the error was handled (conflict abort offered), False otherwise.
        """
        if "conflicts" not in error_msg.lower():
            return False

        w = self._window
        # Detect which operation is in progress and offer to abort it
        operations = [
            (
                w._git_wrapper.is_cherry_pick_in_progress,
                "Cherry-Pick",
                w._git_wrapper.cherry_pick_abort,
            ),
            (w._git_wrapper.is_merge_in_progress, "Merge", w._git_wrapper.abort_merge),
            (w._git_wrapper.is_rebase_in_progress, "Rebase", w._git_wrapper.rebase_abort),
        ]

        for check_fn, op_name, abort_fn in operations:
            if check_fn():
                self._offer_abort_and_checkout(branch_name, op_name, abort_fn)
                return True

        # Conflicts but no known operation in progress
        QMessageBox.warning(
            w,
            w.tr("Unresolved Conflicts"),
            w.tr(
                "There are unresolved conflicts in the working directory.\n\n"
                "Please resolve them or reset before switching branches."
            ),
        )
        return True

    def _offer_abort_and_checkout(self, branch_name: str, op_name: str, abort_fn: object) -> None:
        """Ask user to abort an in-progress operation, then retry checkout."""
        from pygitmerge.ui.message_box_logger import show_logged_message_box

        w = self._window
        reply = show_logged_message_box(
            w,
            QMessageBox.Icon.Warning,
            w.tr("⚠️ {op} in Progress").format(op=op_name),
            w.tr(
                "A {op} operation is in progress with unresolved conflicts.\n\n"
                "⚠️ WARNING: If you abort the {op_lower}, ALL your conflict\n"
                "resolutions will be PERMANENTLY LOST!\n\n"
                "Do you really want to abort the {op_lower} to switch branches?"
            ).format(op=op_name, op_lower=op_name.lower()),
            QMessageBox.StandardButton.No | QMessageBox.StandardButton.Yes,
            QMessageBox.StandardButton.No,
            {
                QMessageBox.StandardButton.No: w.tr("No (Recommended)"),
                QMessageBox.StandardButton.Yes: w.tr("Yes, Abort {op}").format(op=op_name),
            },
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            abort_fn()
            w._git_wrapper.checkout_branch(branch_name)
            w._repository = w._git_wrapper.get_repository_info()
            w._update_repository_info()
            w._load_branches()
            w._changes_view.refresh()
            w._files_view.refresh()
            w._recent_projects_panel.update_current_repository_branch()
            w._status_label.setText(w.tr("Checked out: {branch}").format(branch=branch_name))
        except Exception as abort_error:
            QMessageBox.critical(
                w,
                w.tr("Abort Failed"),
                w.tr("Failed to abort {op_lower}:\n{error}").format(
                    op_lower=op_name.lower(), error=abort_error
                ),
            )

    def _check_uncommitted_changes_warning(self, target_branch: str) -> bool:
        """
        Check for uncommitted changes and show warning if enabled.

        Args:
            target_branch: Name of branch user wants to switch to

        Returns:
            True if checkout should proceed, False if user cancelled
        """
        w = self._window
        settings = QSettings("PyGitMerge", "PyGitMerge")
        warn_enabled = settings.value("warnings/warn_uncommitted_on_checkout", True, type=bool)

        if not warn_enabled:
            return True

        # Check if there are uncommitted changes
        try:
            status = w._git_wrapper.get_working_directory_status()
            has_changes = (
                len(status.unstaged_changes) > 0
                or len(status.staged_changes) > 0
                or len(status.untracked_files) > 0
            )

            if not has_changes:
                return True

            # Build list of changed files for the message
            changed_files = []
            for change in status.staged_changes[:3]:
                changed_files.append(f"  \u2022 {change.path} (staged)")
            for change in status.unstaged_changes[:3]:
                changed_files.append(f"  \u2022 {change.path}")
            for path in status.untracked_files[:3]:
                changed_files.append(f"  \u2022 {path} (untracked)")

            total_changes = (
                len(status.staged_changes)
                + len(status.unstaged_changes)
                + len(status.untracked_files)
            )
            if total_changes > 9:
                changed_files.append(f"  \u2022 ... and {total_changes - 9} more files")

            files_text = "\n".join(changed_files)

            # Create custom message box with checkbox
            msg_box = QMessageBox(w)
            msg_box.setIcon(QMessageBox.Icon.Information)
            msg_box.setWindowTitle(w.tr("Uncommitted Changes"))
            msg_box.setText(
                w.tr(
                    "You have uncommitted changes that will be carried over to '{branch}'."
                ).format(branch=target_branch)
            )
            msg_box.setInformativeText(
                w.tr(
                    "Changed files:\n{files}\n\n"
                    "Git will carry these changes to the new branch if there are no conflicts.\n"
                    "Consider committing or stashing your changes first."
                ).format(files=files_text)
            )

            # Add checkbox for "Don't show again"
            dont_show_checkbox = QCheckBox(w.tr("Don't show this warning again"))
            msg_box.setCheckBox(dont_show_checkbox)

            msg_box.setStandardButtons(
                QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel
            )
            msg_box.setDefaultButton(QMessageBox.StandardButton.Ok)
            msg_box.button(QMessageBox.StandardButton.Ok).setText(w.tr("Switch Anyway"))
            msg_box.button(QMessageBox.StandardButton.Cancel).setText(w.tr("Cancel"))

            result = msg_box.exec()

            # Save preference if checkbox was checked
            if dont_show_checkbox.isChecked():
                settings.setValue("warnings/warn_uncommitted_on_checkout", False)

            return result == QMessageBox.StandardButton.Ok

        except Exception as e:
            w._logger.warning(f"Could not check for uncommitted changes: {e}")
            return True  # Proceed with checkout if we can't check
