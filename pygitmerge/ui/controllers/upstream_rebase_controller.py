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
Upstream rebase resolution controller.

Handles resolution of upstream rebase (force-push) situations.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QMessageBox

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.models.rebase import RebaseResult
from pygitmerge.models.remote import UpstreamRebaseInfo
from pygitmerge.ui.dialogs import ask_destructive_confirmation
from pygitmerge.ui.upstream_rebase_dialog import ResolutionStrategy, UpstreamRebaseDialog

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class UpstreamRebaseController:
    """
    Controller for upstream rebase resolution.

    Handles:
    - Detecting upstream rebase situations
    - Showing resolution dialog
    - Executing resolution strategies (accept remote, rebase onto, backup)
    - Creating backup branches
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def check_and_handle_upstream_rebase(self) -> bool:
        """
        Check for upstream rebase and handle if detected.

        This should be called after fetch and before pull operations.

        Returns:
            True if upstream rebase was detected and handled (caller should not proceed),
            False if no rebase detected (caller can proceed normally)
        """
        w = self._window
        if not w._git_wrapper:
            return False

        rebase_info = w._git_wrapper.detect_upstream_rebase()
        if rebase_info is None:
            return False

        # Show dialog and handle resolution
        self._show_resolution_dialog(rebase_info)
        return True

    def _show_resolution_dialog(self, rebase_info: UpstreamRebaseInfo) -> None:
        """
        Show the upstream rebase resolution dialog.

        Args:
            rebase_info: Information about the detected upstream rebase
        """
        w = self._window

        # Check for uncommitted changes first
        status = w._git_wrapper.get_working_directory_status()
        if status.has_changes:
            QMessageBox.warning(
                w,
                w.tr("Uncommitted Changes"),
                w.tr(
                    "You have uncommitted changes.\n\n"
                    "Please commit or stash your changes before resolving "
                    "the upstream rebase situation."
                ),
            )
            return

        dialog = UpstreamRebaseDialog(rebase_info, parent=w)
        dialog.resolution_requested.connect(
            lambda strategy, backup: self._on_resolution_requested(rebase_info, strategy, backup)
        )
        dialog.exec()

    def _on_resolution_requested(
        self,
        rebase_info: UpstreamRebaseInfo,
        strategy: ResolutionStrategy,
        create_backup: bool,
    ) -> None:
        """
        Handle resolution request from dialog.

        Args:
            rebase_info: Information about the upstream rebase
            strategy: Selected resolution strategy
            create_backup: Whether to create backup before operation
        """
        if strategy == ResolutionStrategy.ACCEPT_REMOTE:
            self._resolve_accept_remote(rebase_info, create_backup)
        elif strategy == ResolutionStrategy.REBASE_ONTO_REMOTE:
            self._resolve_rebase_onto_remote(rebase_info, create_backup)
        elif strategy == ResolutionStrategy.BACKUP_AND_ACCEPT:
            self._resolve_backup_and_accept(rebase_info)

    def _resolve_accept_remote(self, rebase_info: UpstreamRebaseInfo, create_backup: bool) -> None:
        """
        Accept remote version (reset --hard to remote).

        Args:
            rebase_info: Information about the upstream rebase
            create_backup: Whether to create backup first
        """
        w = self._window

        # Extra confirmation if user has local work
        if rebase_info.has_local_work:
            confirmed = ask_destructive_confirmation(
                w,
                f"This will discard your {rebase_info.local_commits_ahead} "
                "local commit(s).\n\n"
                "Are you sure you want to accept the remote version?",
                title="Discard Local Commits",
                confirm_text="Discard & Accept Remote",
            )
            if not confirmed:
                return

        try:
            backup_name = None
            if create_backup:
                backup_name = self._create_backup(rebase_info.local_branch)

            # Reset to remote
            w._status_label.setText(w.tr("Accepting remote version..."))
            w.repaint()

            remote_ref = rebase_info.remote_branch
            w._git_wrapper.reset_to_commit(remote_ref, mode="hard")

            # Success message
            w._status_label.setText(w.tr("Accepted remote version"))
            w._on_refresh()

            if backup_name:
                QMessageBox.information(
                    w,
                    w.tr("Resolution Complete"),
                    w.tr(
                        "Successfully reset to remote version.\n\n"
                        "Backup created: {backup}\n\n"
                        "You can cherry-pick commits from the backup branch if needed."
                    ).format(backup=backup_name),
                )
            else:
                QMessageBox.information(
                    w,
                    w.tr("Resolution Complete"),
                    w.tr("Successfully reset to remote version."),
                )

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Reset Failed"), str(e))
            w._status_label.setText(w.tr("Reset failed"))

    def _resolve_rebase_onto_remote(
        self, rebase_info: UpstreamRebaseInfo, create_backup: bool
    ) -> None:
        """
        Rebase local commits onto new remote.

        Args:
            rebase_info: Information about the upstream rebase
            create_backup: Whether to create backup first
        """
        w = self._window

        try:
            backup_name = None
            if create_backup:
                backup_name = self._create_backup(rebase_info.local_branch)

            # Perform rebase
            w._status_label.setText(w.tr("Rebasing onto remote..."))
            w.repaint()

            remote_ref = rebase_info.remote_branch
            result: RebaseResult = w._git_wrapper.rebase(remote_ref)

            if result.completed:
                w._status_label.setText(w.tr("Rebase completed"))
                w._on_refresh()

                if backup_name:
                    message = w.tr(
                        "Successfully rebased local commits onto remote.\n\nBackup: {backup}"
                    ).format(backup=backup_name)
                else:
                    message = w.tr("Successfully rebased local commits onto remote.")
                QMessageBox.information(w, w.tr("Rebase Complete"), message)

            elif result.has_conflicts:
                w._status_label.setText(
                    w.tr("Rebase conflicts: {count} files").format(
                        count=len(result.conflicted_files)
                    )
                )
                w._on_refresh()

                conflict_list = "\n".join(f"  - {f}" for f in result.conflicted_files[:10])
                if len(result.conflicted_files) > 10:
                    conflict_list += w.tr("\n  ... and {count} more").format(
                        count=len(result.conflicted_files) - 10
                    )

                message = w.tr(
                    "Rebase has conflicts that need to be resolved.\n\n"
                    "Conflicting files:\n{conflicts}\n\n"
                    "Resolve the conflicts, then:\n"
                    "  - Stage the resolved files\n"
                    "  - Use Git > Rebase > Continue\n\n"
                    "Or abort with Git > Rebase > Abort"
                ).format(conflicts=conflict_list)
                if backup_name:
                    message += w.tr("\n\nBackup branch: {backup}").format(backup=backup_name)

                QMessageBox.warning(w, w.tr("Rebase Conflicts"), message)

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Rebase Failed"), str(e))
            w._status_label.setText(w.tr("Rebase failed"))
            w._on_refresh()

    def _resolve_backup_and_accept(self, rebase_info: UpstreamRebaseInfo) -> None:
        """
        Create backup, then accept remote (safest option).

        Args:
            rebase_info: Information about the upstream rebase
        """
        w = self._window

        try:
            # Always create backup
            backup_name = self._create_backup(rebase_info.local_branch)

            # Reset to remote
            w._status_label.setText(w.tr("Accepting remote version..."))
            w.repaint()

            remote_ref = rebase_info.remote_branch
            w._git_wrapper.reset_to_commit(remote_ref, mode="hard")

            # Success message
            w._status_label.setText(w.tr("Accepted remote version"))
            w._on_refresh()

            QMessageBox.information(
                w,
                w.tr("Resolution Complete"),
                w.tr(
                    "Successfully reset to remote version.\n\n"
                    "Backup created: {backup}\n\n"
                    "Your original commits are preserved in the backup branch.\n"
                    "You can cherry-pick them to the current branch if needed."
                ).format(backup=backup_name),
            )

        except GitOperationError as e:
            QMessageBox.critical(w, w.tr("Operation Failed"), str(e))
            w._status_label.setText(w.tr("Operation failed"))

    def _create_backup(self, branch_name: str) -> str:
        """
        Create a timestamped backup branch.

        Args:
            branch_name: Name of the branch to backup

        Returns:
            Name of the created backup branch

        Raises:
            GitOperationError: If backup creation fails
        """
        w = self._window

        # Generate unique backup name
        today = date.today().isoformat()
        base_name = f"{branch_name}-backup-{today}"
        backup_name = base_name

        # Ensure unique name
        existing_branches = {b.name for b in w._git_wrapper.list_branches()}
        counter = 1
        while backup_name in existing_branches:
            backup_name = f"{base_name}-{counter}"
            counter += 1

        # Create backup branch at current HEAD
        w._git_wrapper.create_branch(backup_name)

        return backup_name
