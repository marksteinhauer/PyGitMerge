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
Cherry-pick controller.

Handles cherry-pick operations including picking commits,
continuing and aborting cherry-picks.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QMessageBox

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class CherryPickController:
    """
    Controller for cherry-pick operations.

    Handles:
    - Cherry-picking commits
    - Continuing cherry-picks after conflict resolution
    - Aborting cherry-picks
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_cherry_pick(self) -> None:
        """
        Handle cherry-pick request from menu.

        Cherry-picks the currently selected commit in the history view.
        """
        w = self._window
        if not w._git_wrapper:
            return

        # Get currently selected commit from history view
        selected_sha = w._commit_view.get_selected_commit()
        if not selected_sha:
            QMessageBox.information(
                w,
                w.tr("No Commit Selected"),
                w.tr("Please select a commit from the history to cherry-pick."),
            )
            return

        # Call the actual cherry-pick implementation
        self._do_cherry_pick(selected_sha)

    def do_cherry_pick(self, commit_sha: str) -> None:
        """
        Public method to perform cherry-pick on a specific commit.

        Args:
            commit_sha: SHA of the commit to cherry-pick
        """
        self._do_cherry_pick(commit_sha)

    def _do_cherry_pick(self, commit_sha: str) -> None:
        """
        Perform cherry-pick operation on a specific commit.

        Args:
            commit_sha: SHA of the commit to cherry-pick
        """
        w = self._window
        if not w._git_wrapper:
            return

        # Get commit info for the dialog
        short_sha = commit_sha[:7]
        commit_info = w._git_wrapper.get_commit(commit_sha)
        commit_message = commit_info.message.split("\n")[0] if commit_info else "Unknown"

        # Get current branch name
        head = w._git_wrapper.get_head()
        current_branch = head.name if head else "current branch"

        # Check if commit already exists on the current branch (exact SHA match)
        if w._git_wrapper.is_commit_reachable_from_head(commit_sha):
            QMessageBox.information(
                w,
                w.tr("Commit Already Exists"),
                w.tr(
                    "Commit {sha} is already part of {branch}.\n\n"
                    '"{message}"\n\n'
                    "Cherry-pick is not needed."
                ).format(sha=short_sha, branch=current_branch, message=commit_message),
            )
            return

        # Check if commit was already cherry-picked (same changes, different SHA)
        if w._git_wrapper.is_commit_already_applied(commit_sha):
            QMessageBox.information(
                w,
                w.tr("Commit Already Applied"),
                w.tr(
                    "Commit {sha} has already been cherry-picked to {branch}.\n\n"
                    '"{message}"\n\n'
                    "A commit with the same changes already exists."
                ).format(sha=short_sha, branch=current_branch, message=commit_message),
            )
            return

        # Check for uncommitted changes
        status = w._git_wrapper.get_working_directory_status()
        if status.has_changes:
            QMessageBox.warning(
                w,
                w.tr("Uncommitted Changes"),
                w.tr("Please commit or stash your changes before cherry-picking."),
            )
            return

        # Source branch (what we're viewing)
        source_branch = w._selected_branch or "another branch"

        # Confirm cherry-pick with detailed message
        reply = QMessageBox.question(
            w,
            w.tr("Cherry-Pick Commit"),
            w.tr(
                "Cherry-pick commit {sha}?\n\n"
                '"{message}"\n\n'
                "This will copy the commit's changes from {source}\n"
                "to your current branch ({current}) and create a new commit."
            ).format(
                sha=short_sha,
                message=commit_message,
                source=source_branch,
                current=current_branch,
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            w._status_label.setText(w.tr("Cherry-picking {sha}...").format(sha=short_sha))
            w.repaint()

            result = w._git_wrapper.cherry_pick(commit_sha)

            if result.success:
                w._status_label.setText(w.tr("Cherry-picked: {sha}").format(sha=short_sha))
                w._on_refresh()
                QMessageBox.information(
                    w,
                    w.tr("Cherry-Pick Complete"),
                    w.tr("Successfully applied commit {sha} to the current branch.").format(
                        sha=short_sha
                    ),
                )
            elif result.has_conflicts:
                w._status_label.setText(w.tr("Cherry-pick conflicts: {sha}").format(sha=short_sha))
                w._on_refresh()
                files_list = "\n".join(f"  - {f}" for f in result.conflicted_files[:10])
                more_indicator = "\n  ..." if len(result.conflicted_files) > 10 else ""
                QMessageBox.warning(
                    w,
                    w.tr("Cherry-Pick Conflicts"),
                    w.tr(
                        "Cherry-pick of {sha} has conflicts.\n\n"
                        "Conflicting files:\n{files}{more}\n\n"
                        "Resolve conflicts and commit, or abort with:\n"
                        "  Git > Cherry-Pick > Abort"
                    ).format(sha=short_sha, files=files_list, more=more_indicator),
                )

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Cherry-Pick Failed"), str(e))
            w._status_label.setText(w.tr("Cherry-pick failed"))

    def on_cherry_pick_continue(self) -> None:
        """Handle cherry-pick continue action."""
        w = self._window
        if not w._git_wrapper:
            return

        if not w._git_wrapper.is_cherry_pick_in_progress():
            QMessageBox.information(
                w,
                w.tr("No Cherry-Pick in Progress"),
                w.tr("There is no cherry-pick operation in progress."),
            )
            return

        try:
            w._status_label.setText(w.tr("Continuing cherry-pick..."))
            w.repaint()

            result = w._git_wrapper.cherry_pick_continue()

            if result.success:
                w._status_label.setText(w.tr("Cherry-pick completed"))
                w._on_refresh()
                QMessageBox.information(
                    w,
                    w.tr("Cherry-Pick Complete"),
                    w.tr("Successfully completed the cherry-pick."),
                )
            elif result.has_conflicts:
                w._status_label.setText(w.tr("Cherry-pick still has conflicts"))
                w._on_refresh()
                QMessageBox.warning(
                    w,
                    w.tr("Conflicts Remain"),
                    w.tr(
                        "There are still unresolved conflicts.\n\n"
                        "Please resolve all conflicts before continuing."
                    ),
                )

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Cherry-Pick Continue Failed"), str(e))
            w._status_label.setText(w.tr("Cherry-pick continue failed"))

    def on_cherry_pick_abort(self) -> None:
        """Handle cherry-pick abort action."""
        w = self._window
        if not w._git_wrapper:
            return

        if not w._git_wrapper.is_cherry_pick_in_progress():
            QMessageBox.information(
                w,
                w.tr("No Cherry-Pick in Progress"),
                w.tr("There is no cherry-pick operation in progress."),
            )
            return

        reply = QMessageBox.question(
            w,
            w.tr("Abort Cherry-Pick"),
            w.tr(
                "Are you sure you want to abort the current cherry-pick?\n\n"
                "This will discard all changes from the cherry-pick operation."
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            w._git_wrapper.cherry_pick_abort()
            w._status_label.setText(w.tr("Cherry-pick aborted"))
            w._on_refresh()

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Cherry-Pick Abort Failed"), str(e))
            w._status_label.setText(w.tr("Cherry-pick abort failed"))
