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
Git operations controller.

Handles fetch, pull, push, stash, and remote management operations.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMessageBox, QProgressDialog

from pygitmerge.core.exceptions import (
    CredentialRequiredError,
    GitOperationError,
    SSHAuthenticationFailedError,
    SSHPassphraseRequiredError,
)
from pygitmerge.ui.fetch_dialog import FetchDialog
from pygitmerge.ui.push_dialog import PushDialog
from pygitmerge.ui.remote_dialog import RemoteDialog
from pygitmerge.ui.stash_dialog import StashDialog
from pygitmerge.utils.logging_config import log_user_action

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class GitOperationsController:
    """
    Controller for Git remote operations.

    Handles:
    - Fetch operations
    - Pull operations
    - Push operations (including partial push)
    - Stash management
    - Remote management
    - Sync status updates
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_commit(self) -> None:
        """Handle commit action - switches to Changes tab and focuses message editor."""
        w = self._window
        if w._git_wrapper:
            w._tab_widget.setCurrentIndex(1)
            w._changes_view.commit_message.setFocus()

    def on_fetch(self) -> None:
        """Handle fetch action — shows dialog for remote/prune selection."""
        log_user_action("Fetch Dialog")
        w = self._window
        if not w._git_wrapper:
            return

        dialog = FetchDialog(w._git_wrapper, parent=w)
        if dialog.exec() != FetchDialog.DialogCode.Accepted:
            return

        settings = dialog.get_fetch_settings()
        self._do_fetch(
            fetch_all=settings["fetch_all"],
            prune=settings["prune"],
            remote_name=settings.get("remote_name"),
        )

    def _do_fetch(
        self, fetch_all: bool = False, prune: bool = False, remote_name: str | None = None
    ) -> None:
        """
        Execute the fetch operation.

        Args:
            fetch_all: If True, fetch from all remotes
            prune: If True, remove stale remote-tracking branches
            remote_name: The specific remote to fetch when not fetching all.
                Falls back to "origin" only if unset.
        """
        w = self._window

        progress_text = (
            w.tr("Fetching from all remotes...") if fetch_all else w.tr("Fetching from remote...")
        )
        progress = QProgressDialog(progress_text, None, 0, 0, w)
        progress.setWindowTitle(w.tr("Fetch"))
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        QApplication.processEvents()

        try:
            w._status_label.setText(w.tr("Fetching..."))

            if fetch_all:
                results = w._git_wrapper.fetch_all(prune=prune, callbacks=w._remote_callbacks)
                failed = [r for r in results if r.failed]
                updated = [r for r in results if r.has_updates]
                if updated:
                    summaries = [f"{r.remote}: {r.summary}" for r in updated]
                    w._status_label.setText(
                        w.tr("Fetched: {summary}").format(summary="; ".join(summaries))
                    )
                elif not failed:
                    w._status_label.setText(w.tr("Already up to date"))
                # Surface any per-remote failures instead of swallowing them.
                if failed:
                    detail = "; ".join(f"{r.remote}: {r.error}" for r in failed)
                    w._status_label.setText(w.tr("Some remotes failed: {detail}").format(detail=detail))
            else:
                result = w._git_wrapper.fetch(
                    remote_name or "origin", prune=prune, callbacks=w._remote_callbacks
                )
                if result.has_updates:
                    w._status_label.setText(
                        w.tr("Fetched: {summary}").format(summary=result.summary)
                    )
                else:
                    w._status_label.setText(w.tr("Already up to date"))

            # Always refresh to update ahead/behind for all branches
            w._on_refresh()
            self.update_sync_status()

            # Check for upstream rebase after fetch
            self._check_upstream_rebase_after_fetch()

        except CredentialRequiredError as e:
            w._handle_credential_error(e, self.on_fetch)
        except SSHPassphraseRequiredError as e:
            w._handle_ssh_passphrase_error(e, self.on_fetch)
        except SSHAuthenticationFailedError as e:
            reply = QMessageBox.warning(
                w,
                w.tr("SSH Authentication Failed"),
                w.tr(
                    "Git could not establish an SSH connection:\n\n"
                    "{error}\n\n"
                    "Possible cause: Wrong SSH program or missing/incorrect "
                    "permissions on the SSH key.\n\n"
                    "Open SSH settings now?"
                ).format(error=str(e)),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            if reply == QMessageBox.StandardButton.Yes:
                from pygitmerge.ui.git_settings_dialog import GitSettingsDialog

                w._on_git_settings(initial_page=GitSettingsDialog.PAGE_SSH)
            w._status_label.setText(w.tr("Fetch failed (SSH)"))
        except GitOperationError as e:
            QMessageBox.warning(w, w.tr("Fetch Failed"), str(e))
            w._status_label.setText(w.tr("Fetch failed"))
        finally:
            progress.close()

    def on_pull(self) -> None:
        """Handle pull action."""
        log_user_action("Pull")
        w = self._window
        if not w._git_wrapper:
            return

        # Check for upstream rebase before pulling
        # If detected, show resolution dialog and don't proceed with pull
        if self._check_upstream_rebase_before_pull():
            return

        progress = QProgressDialog(w.tr("Pulling from remote..."), None, 0, 0, w)
        progress.setWindowTitle(w.tr("Pull"))
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        QApplication.processEvents()

        try:
            w._status_label.setText(w.tr("Pulling..."))

            result = w._git_wrapper.pull(callbacks=w._remote_callbacks)

            if result.has_conflicts:
                conflicts_list = "\n".join(result.conflicts[:10])
                more_indicator = "\n..." if len(result.conflicts) > 10 else ""
                QMessageBox.warning(
                    w,
                    w.tr("Merge Conflicts"),
                    w.tr("Pull completed but conflicts exist in:\n{conflicts}{more}").format(
                        conflicts=conflicts_list, more=more_indicator
                    ),
                )
                w._status_label.setText(
                    w.tr("Pull: {count} conflicts").format(count=len(result.conflicts))
                )
            elif result.up_to_date:
                w._status_label.setText(w.tr("Already up to date"))
            else:
                w._status_label.setText(w.tr("Pulled: {summary}").format(summary=result.summary))

            w._on_refresh()
            self.update_sync_status()

        except CredentialRequiredError as e:
            w._handle_credential_error(e, self.on_pull)
        except SSHPassphraseRequiredError as e:
            w._handle_ssh_passphrase_error(e, self.on_pull)
        except GitOperationError as e:
            QMessageBox.warning(w, w.tr("Pull Failed"), str(e))
            w._status_label.setText(w.tr("Pull failed"))
            w._on_refresh()
        finally:
            progress.close()

    def on_push(self) -> None:
        """Handle push action - shows confirmation dialog."""
        log_user_action("Push Dialog")
        w = self._window
        if not w._git_wrapper:
            return

        dialog = PushDialog(w._git_wrapper, parent=w)
        if dialog.exec() != PushDialog.DialogCode.Accepted:
            return

        settings = dialog.get_push_settings()
        self._do_push(
            remote=settings.get("remote"),
            force=settings.get("force", False),
            set_upstream=settings.get("set_upstream", False),
            push_tags=settings.get("push_tags", False),
        )

    def on_push_up_to(self, commit_sha: str) -> None:
        """
        Handle push up to specific commit from context menu.

        Args:
            commit_sha: SHA of the commit to push up to
        """
        w = self._window
        if not w._git_wrapper:
            return

        dialog = PushDialog(w._git_wrapper, up_to_sha=commit_sha, parent=w)
        if dialog.exec() != PushDialog.DialogCode.Accepted:
            return

        settings = dialog.get_push_settings()
        self._do_push(
            remote=settings.get("remote"),
            force=settings.get("force", False),
            set_upstream=settings.get("set_upstream", False),
            up_to_sha=settings.get("up_to_sha"),
            push_tags=settings.get("push_tags", False),
        )

    def _do_push(
        self,
        remote: str = "origin",
        force: bool = False,
        set_upstream: bool = False,
        up_to_sha: str | None = None,
        push_tags: bool = False,
    ) -> None:
        """
        Perform the actual push operation.

        Args:
            remote: Remote name to push to
            force: Whether to force push
            set_upstream: Whether to set upstream tracking
            up_to_sha: Optional SHA to push up to (for partial push)
            push_tags: Whether to push all tags
        """
        w = self._window
        try:
            w._status_label.setText(w.tr("Pushing..."))
            w.repaint()

            result = w._git_wrapper.push(
                remote_name=remote,
                force=force,
                set_upstream=set_upstream,
                up_to_sha=up_to_sha,
                push_tags=push_tags,
                callbacks=w._remote_callbacks,
            )

            if result.rejected:
                QMessageBox.warning(w, w.tr("Push Rejected"), result.message)
                w._status_label.setText(w.tr("Push rejected"))
            elif result.up_to_date:
                w._status_label.setText(w.tr("Already up to date"))
            else:
                w._status_label.setText(w.tr("Pushed: {summary}").format(summary=result.summary))

            self.update_sync_status()
            w._on_refresh()

        except CredentialRequiredError as e:
            w._handle_credential_error(
                e,
                lambda: self._do_push(remote, force, set_upstream, up_to_sha, push_tags),
            )
        except SSHPassphraseRequiredError as e:
            w._handle_ssh_passphrase_error(
                e,
                lambda: self._do_push(remote, force, set_upstream, up_to_sha, push_tags),
            )
        except SSHAuthenticationFailedError as e:
            reply = QMessageBox.warning(
                w,
                w.tr("SSH Authentication Failed"),
                w.tr(
                    "Git could not establish an SSH connection:\n\n"
                    "{error}\n\n"
                    "Possible cause: Wrong SSH program or missing/incorrect "
                    "permissions on the SSH key.\n\n"
                    "Open SSH settings now?"
                ).format(error=str(e)),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            if reply == QMessageBox.StandardButton.Yes:
                from pygitmerge.ui.git_settings_dialog import GitSettingsDialog

                w._on_git_settings(initial_page=GitSettingsDialog.PAGE_SSH)
            w._status_label.setText(w.tr("Push failed (SSH)"))
        except GitOperationError as e:
            error_msg = str(e)

            if (
                "non-fastforwardable" in error_msg.lower()
                or "non-fast-forward" in error_msg.lower()
            ):
                reply = QMessageBox.question(
                    w,
                    w.tr("Force Push Required"),
                    w.tr(
                        "⚠️ Push Failed: Non-Fast-Forward\n\n"
                        "This usually happens when:\n"
                        "  • You amended a commit that was already pushed\n"
                        "  • You rebased commits\n"
                        "  • Someone else pushed to the same branch\n\n"
                        "To push your changes, you need to use Force Push.\n\n"
                        "⚠️ WARNING: Force Push will overwrite history on the remote!\n"
                        "Only do this if:\n"
                        "  ✓ You're sure no one else is working on this branch\n"
                        "  ✓ You know what you're doing\n\n"
                        "Do you want to Force Push now?"
                    ),
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )

                if reply == QMessageBox.StandardButton.Yes:
                    self._do_push(
                        remote=remote,
                        force=True,
                        set_upstream=set_upstream,
                        up_to_sha=up_to_sha,
                        push_tags=push_tags,
                    )
                else:
                    w._status_label.setText(w.tr("Push cancelled"))
            else:
                QMessageBox.warning(w, w.tr("Push Failed"), error_msg)
                w._status_label.setText(w.tr("Push failed"))

    def on_manage_remotes(self) -> None:
        """Handle manage remotes action."""
        w = self._window
        if not w._git_wrapper:
            return

        dialog = RemoteDialog(w._git_wrapper, w)
        dialog.exec()

    def on_stash(self) -> None:
        """Handle stash action."""
        w = self._window
        if not w._git_wrapper:
            return

        dialog = StashDialog(w._git_wrapper, w)
        dialog.stash_applied.connect(w._on_refresh)
        dialog.stash_created.connect(w._on_refresh)
        dialog.exec()

    def update_sync_status(self) -> None:
        """Update the sync status indicator in toolbar."""
        w = self._window
        if not w._git_wrapper:
            w._sync_status_label.setText("")
            return

        try:
            ahead, behind = w._git_wrapper.get_ahead_behind()

            if ahead == 0 and behind == 0:
                w._sync_status_label.setText("")
            else:
                parts = []
                if ahead > 0:
                    parts.append(f"\u2191{ahead}")
                if behind > 0:
                    parts.append(f"\u2193{behind}")
                w._sync_status_label.setText(" ".join(parts))

        except Exception:
            w._sync_status_label.setText("")

    def _check_upstream_rebase_after_fetch(self) -> None:
        """
        Check for upstream rebase after fetch operation.

        If detected, shows an informational message to the user.
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            rebase_info = w._git_wrapper.detect_upstream_rebase()
            if rebase_info is None:
                return

            # Show warning to user
            local_commits_text = (
                w.tr("\n\nYou have {count} local commit(s) that may be affected.").format(
                    count=rebase_info.local_commits_ahead
                )
                if rebase_info.has_local_work
                else ""
            )

            QMessageBox.warning(
                w,
                w.tr("Upstream Branch Was Rebased"),
                w.tr(
                    "The remote branch '{branch}' was force-pushed.\n"
                    "Your local branch is based on commits that no longer exist on the remote."
                    "{local_commits}\n\n"
                    "Use Git > Resolve Upstream Rebase to handle this situation,\n"
                    "or resolve it before your next pull."
                ).format(branch=rebase_info.remote_branch, local_commits=local_commits_text),
            )

        except Exception:
            # Don't fail the fetch just because detection failed
            pass

    def _check_upstream_rebase_before_pull(self) -> bool:
        """
        Check for upstream rebase before pull operation.

        If detected, shows the resolution dialog and returns True.
        The caller should not proceed with the pull if True is returned.

        Returns:
            True if upstream rebase was detected (caller should abort pull),
            False if no rebase detected (caller can proceed with pull)
        """
        w = self._window
        if not w._git_wrapper:
            return False

        try:
            rebase_info = w._git_wrapper.detect_upstream_rebase()
            if rebase_info is None:
                return False

            # Show the resolution dialog
            w._upstream_rebase_controller._show_resolution_dialog(rebase_info)
            return True

        except Exception:
            # Don't block the pull if detection fails
            return False
