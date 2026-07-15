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
Merge and rebase controller.

Handles merge and rebase operations including initiating,
continuing, aborting, and conflict resolution.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QApplication, QMessageBox

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.utils.logging_config import log_user_action

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class MergeRebaseController:
    """
    Controller for merge and rebase operations.

    Handles:
    - Merge operations (dialog, branch merge, abort, continue)
    - Rebase operations (interactive, onto, abort, continue, skip)
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    # =========================================================================
    # Merge Operations
    # =========================================================================

    def on_merge(self) -> None:
        """Handle merge action - shows merge dialog."""
        log_user_action("Merge Dialog")
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.commands.merge_command import MergeCommand
        from pygitmerge.ui.merge_dialog import MergeDialog
        from pygitmerge.ui.merge_resolution_window import MergeResolutionWindow

        # Show merge dialog
        dialog = MergeDialog(w._git_wrapper, w)
        if dialog.exec():
            result = dialog.get_merge_result()
            log_user_action(
                "Merge Initiated",
                {
                    "has_conflicts": result.has_conflicts if result else False,
                    "success": result.success if result else False,
                },
            )

            if result and result.has_conflicts:
                # Refresh GUI to show merge state (files with conflict markers, etc.)
                w._on_refresh()

                # Open merge resolution window
                merge_command = MergeCommand(w._git_wrapper)
                resolution_window = MergeResolutionWindow(merge_command, w)
                resolution_window.merge_completed.connect(w._on_refresh)
                resolution_window.merge_aborted.connect(w._on_refresh)
                resolution_window.repository_changed.connect(w._on_refresh)
                resolution_window.show()
            elif result and result.success:
                # Successful merge, refresh views
                w._on_refresh()

    def on_merge_branch(self, branch_name: str) -> None:
        """
        Merge the specified branch into current branch.

        Args:
            branch_name: Branch to merge
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            result = w._git_wrapper.merge(branch_name)

            if result.is_fast_forward:
                w._status_label.setText(
                    w.tr("Fast-forward merge: {branch}").format(branch=branch_name)
                )
                w._on_refresh()
            elif result.has_conflicts:
                # Refresh GUI to show merge state (files with conflict markers, etc.)
                w._on_refresh()

                # Open merge resolution window
                from pygitmerge.commands.merge_command import MergeCommand
                from pygitmerge.ui.merge_resolution_window import MergeResolutionWindow

                merge_command = MergeCommand(w._git_wrapper)
                window = MergeResolutionWindow(merge_command, w)
                window.merge_completed.connect(self.on_merge_completed)
                window.merge_aborted.connect(self.on_merge_aborted)
                window.repository_changed.connect(w._on_refresh)
                window.show()
            else:
                w._status_label.setText(w.tr("Merged: {branch}").format(branch=branch_name))
                w._on_refresh()
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Merge Failed"),
                w.tr("Failed to merge branch:\n{error}").format(error=e),
            )
            # Refresh to show any conflicts or state changes
            w._on_refresh()

    def on_merge_completed(self) -> None:
        """Handle merge completed signal."""
        w = self._window
        w._status_label.setText(w.tr("Merge completed"))
        w._on_refresh()

    def on_merge_aborted(self) -> None:
        """Handle merge aborted signal."""
        w = self._window
        w._status_label.setText(w.tr("Merge aborted"))
        w._on_refresh()

    def on_abort_merge(self) -> None:
        """Handle abort merge action."""
        w = self._window
        if not w._git_wrapper:
            return

        if not w._git_wrapper.is_merge_in_progress():
            QMessageBox.information(
                w,
                w.tr("No Merge in Progress"),
                w.tr("There is no merge operation in progress."),
            )
            return

        reply = QMessageBox.question(
            w,
            w.tr("Abort Merge"),
            w.tr(
                "Are you sure you want to abort the current merge?\n\n"
                "This will discard all merge changes and return to the state before the merge."
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            w._git_wrapper.abort_merge()
            w._status_label.setText(w.tr("Merge aborted"))
            w._on_refresh()

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Abort Merge Failed"), str(e))
            w._status_label.setText(w.tr("Merge abort failed"))

    def on_continue_merge(self) -> None:
        """Handle continue merge action - opens MergeResolutionWindow."""
        w = self._window
        if not w._git_wrapper:
            return

        if not w._git_wrapper.is_merge_in_progress():
            QMessageBox.information(
                w,
                w.tr("No Merge in Progress"),
                w.tr("There is no merge operation in progress."),
            )
            return

        from pygitmerge.commands.merge_command import MergeCommand
        from pygitmerge.ui.merge_resolution_window import MergeResolutionWindow

        merge_command = MergeCommand(w._git_wrapper)
        resolution_window = MergeResolutionWindow(merge_command, w)
        resolution_window.merge_completed.connect(self.on_merge_completed)
        resolution_window.merge_aborted.connect(self.on_merge_aborted)
        resolution_window.repository_changed.connect(w._on_refresh)
        resolution_window.show()

    # =========================================================================
    # Rebase Operations
    # =========================================================================

    def on_rebase(self) -> None:
        """Handle rebase action - shows interactive rebase dialog."""
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.rebase_dialog import InteractiveRebaseDialog

        # Check if rebase is already in progress
        if w._git_wrapper.is_rebase_in_progress():
            reply = QMessageBox.question(
                w,
                w.tr("Rebase In Progress"),
                w.tr("A rebase is already in progress. Do you want to continue it?"),
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
                | QMessageBox.StandardButton.Cancel,
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._continue_rebase()
            elif reply == QMessageBox.StandardButton.No:
                self._abort_rebase()
            return

        # Check for uncommitted changes
        status = w._git_wrapper.get_working_directory_status()
        if status.has_changes:
            QMessageBox.warning(
                w,
                w.tr("Uncommitted Changes"),
                w.tr("Please commit or stash your changes before rebasing."),
            )
            return

        # Open interactive rebase dialog
        dialog = InteractiveRebaseDialog(w._git_wrapper, w)
        dialog.rebase_requested.connect(self._execute_rebase)
        dialog.exec()

    def on_rebase_onto(self, target_branch: str) -> None:
        """
        Handle rebase onto branch request.

        Args:
            target_branch: Name of the branch to rebase onto
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            # Get current branch name for status message
            head = w._git_wrapper.get_head()
            current_branch = head.name if head else "current branch"

            w._status_label.setText(
                w.tr("Rebasing {current} onto {target}...").format(
                    current=current_branch, target=target_branch
                )
            )
            QApplication.processEvents()  # Update UI

            result = w._git_wrapper.rebase(target_branch)

            if result.completed:
                # Rebase completed successfully
                w._repository = w._git_wrapper.get_repository_info()
                w._update_repository_info()
                w._load_branches()
                w._load_commits()
                w._status_label.setText(
                    w.tr("Successfully rebased onto {target}").format(target=target_branch)
                )
                w._logger.info(f"Rebased {current_branch} onto {target_branch}")
                QMessageBox.information(
                    w,
                    w.tr("Rebase Complete"),
                    w.tr("Successfully rebased {current} onto {target}.").format(
                        current=current_branch, target=target_branch
                    ),
                )
            elif result.has_conflicts:
                # Rebase has conflicts - show conflict resolution dialog
                w._changes_view.refresh()  # Refresh to show conflicted files
                w._status_label.setText(
                    w.tr("Rebase conflicts: {count} file(s)").format(
                        count=len(result.conflicted_files)
                    )
                )
                conflict_list = "\n".join(f"  • {f}" for f in result.conflicted_files[:10])
                if len(result.conflicted_files) > 10:
                    conflict_list += w.tr("\n  ... and {count} more").format(
                        count=len(result.conflicted_files) - 10
                    )

                QMessageBox.warning(
                    w,
                    w.tr("Rebase Conflicts"),
                    w.tr(
                        "Conflicts occurred during rebase:\n\n{conflicts}\n\n"
                        "Resolve the conflicts in the Changes tab, then use:\n"
                        "• 'Continue Rebase' after staging resolved files\n"
                        "• 'Abort Rebase' to cancel the rebase"
                    ).format(conflicts=conflict_list),
                )
                w._logger.warning(f"Rebase conflicts: {result.conflicted_files}")
            else:
                # Rebase failed for other reason
                w._status_label.setText(w.tr("Rebase failed"))
                QMessageBox.critical(
                    w,
                    w.tr("Rebase Failed"),
                    w.tr("Rebase failed:\n{message}").format(message=result.message),
                )
                w._logger.error(f"Rebase failed: {result.message}")

        except Exception as e:
            w._logger.exception(f"Failed to rebase onto {target_branch}")
            QMessageBox.critical(
                w,
                w.tr("Error"),
                w.tr("Failed to rebase:\n{error}").format(error=e),
            )

    def on_rebase_interactive(self) -> None:
        """Handle interactive rebase action."""
        w = self._window
        if not w._git_wrapper:
            return

        # Use existing interactive rebase dialog from Branch context menu
        from pygitmerge.ui.rebase_dialog import InteractiveRebaseDialog

        dialog = InteractiveRebaseDialog(w._git_wrapper, parent=w)
        dialog.exec()
        w._on_refresh()

    def on_continue_rebase(self) -> None:
        """Handle continue rebase action after conflicts are resolved."""
        self._continue_rebase()

    def on_abort_rebase(self) -> None:
        """Handle abort rebase action."""
        w = self._window
        if not w._git_wrapper:
            return

        if not w._git_wrapper.is_rebase_in_progress():
            QMessageBox.information(
                w,
                w.tr("No Rebase in Progress"),
                w.tr("There is no rebase operation in progress."),
            )
            return

        reply = QMessageBox.question(
            w,
            w.tr("Abort Rebase"),
            w.tr(
                "Are you sure you want to abort the current rebase?\n\n"
                "This will discard all rebase changes and return to the state before the rebase."
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            w._git_wrapper.rebase_abort()
            w._status_label.setText(w.tr("Rebase aborted"))
            w._on_refresh()

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Abort Rebase Failed"), str(e))
            w._status_label.setText(w.tr("Rebase abort failed"))

    def on_rebase_skip(self) -> None:
        """Handle skip current commit during rebase."""
        w = self._window
        if not w._git_wrapper:
            return

        if not w._git_wrapper.is_rebase_in_progress():
            QMessageBox.information(
                w,
                w.tr("No Rebase in Progress"),
                w.tr("There is no rebase operation in progress."),
            )
            return

        reply = QMessageBox.question(
            w,
            w.tr("Skip Commit"),
            w.tr(
                "Are you sure you want to skip the current commit?\n\n"
                "This will discard all changes from this commit and continue with the next one."
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            result = w._git_wrapper.rebase_skip()

            if result.completed:
                w._status_label.setText(w.tr("Rebase completed"))
                w._on_refresh()
            elif result.has_conflicts:
                from pygitmerge.ui.rebase_dialog import RebaseProgressDialog

                progress_dialog = RebaseProgressDialog(w._git_wrapper, result, w)
                if progress_dialog.exec():
                    w._status_label.setText(w.tr("Rebase completed"))
                    w._on_refresh()
                else:
                    w._status_label.setText(w.tr("Rebase aborted"))
                    w._on_refresh()
            else:
                w._status_label.setText(result.message)

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Skip Failed"), str(e))
            w._status_label.setText(w.tr("Rebase skip failed"))

    # =========================================================================
    # Internal Methods
    # =========================================================================

    def _execute_rebase(self, todo_items: list) -> None:
        """Execute an interactive rebase with the given todo items."""
        w = self._window
        if not w._git_wrapper or not todo_items:
            return

        from pygitmerge.ui.rebase_dialog import RebaseProgressDialog

        try:
            w._status_label.setText(w.tr("Rebasing..."))
            w.repaint()

            result = w._git_wrapper.rebase_execute(todo_items)

            if result.completed:
                w._status_label.setText(w.tr("Rebase completed successfully"))
                w._on_refresh()
            elif result.has_conflicts:
                # Show progress dialog for conflict resolution
                progress_dialog = RebaseProgressDialog(w._git_wrapper, result, w)
                if progress_dialog.exec():
                    # Rebase completed
                    w._status_label.setText(w.tr("Rebase completed"))
                    w._on_refresh()
                else:
                    # Rebase aborted
                    w._status_label.setText(w.tr("Rebase aborted"))
                    w._on_refresh()
            else:
                # Stopped for editing
                w._status_label.setText(result.message)
                QMessageBox.information(
                    w,
                    w.tr("Rebase Paused"),
                    w.tr("{message}\n\nUse Git > Rebase to continue or abort.").format(
                        message=result.message
                    ),
                )

        except Exception as e:
            QMessageBox.critical(w, w.tr("Rebase Failed"), str(e))
            w._status_label.setText(w.tr("Rebase failed"))
            # Refresh to show any conflicts or state changes
            w._on_refresh()

    def _continue_rebase(self) -> None:
        """Continue an in-progress rebase."""
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.rebase_dialog import RebaseProgressDialog

        try:
            result = w._git_wrapper.rebase_continue()

            if result.completed:
                w._status_label.setText(w.tr("Rebase completed"))
                w._on_refresh()
            elif result.has_conflicts:
                progress_dialog = RebaseProgressDialog(w._git_wrapper, result, w)
                if progress_dialog.exec():
                    w._status_label.setText(w.tr("Rebase completed"))
                    w._on_refresh()
                else:
                    w._status_label.setText(w.tr("Rebase aborted"))
                    w._on_refresh()
            else:
                w._status_label.setText(result.message)

        except Exception as e:
            QMessageBox.warning(w, w.tr("Continue Failed"), str(e))

    def _abort_rebase(self) -> None:
        """Abort an in-progress rebase."""
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._git_wrapper.rebase_abort()
            w._status_label.setText(w.tr("Rebase aborted"))
            w._on_refresh()
        except Exception as e:
            QMessageBox.warning(w, w.tr("Abort Failed"), str(e))
