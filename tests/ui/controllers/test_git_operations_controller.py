"""
Unit tests for GitOperationsController.

Tests fetch, pull, push, stash, and remote management operations.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QMessageBox

from pygitmerge.core.exceptions import (
    CredentialRequiredError,
    GitOperationError,
    SSHPassphraseRequiredError,
)

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.git_operations_controller import (
        GitOperationsController,
    )


class TestGitOperationsControllerInit:
    """Tests for GitOperationsController initialization."""

    def test_init_stores_window_reference(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Controller should store reference to window."""
        assert git_operations_controller._window is mock_main_window


class TestOnCommit:
    """Tests for on_commit method."""

    def test_commit_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle missing git wrapper gracefully."""
        mock_main_window._git_wrapper = None

        git_operations_controller.on_commit()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._tab_widget.setCurrentIndex.assert_not_called()

    def test_commit_switches_to_changes_tab(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should switch to Changes tab and focus message editor."""
        git_operations_controller.on_commit()

        mock_main_window._tab_widget.setCurrentIndex.assert_called_once_with(1)
        mock_main_window._changes_view.commit_message.setFocus.assert_called_once()


class TestOnFetch:
    """Tests for on_fetch method."""

    def test_fetch_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        git_operations_controller.on_fetch()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.FetchDialog")
    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_fetch_dialog_cancelled(
        self,
        mock_progress_dialog: MagicMock,
        mock_fetch_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should not fetch if dialog cancelled."""
        from PyQt6.QtWidgets import QDialog

        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Rejected
        mock_fetch_dialog_class.return_value = mock_dialog
        mock_fetch_dialog_class.DialogCode = QDialog.DialogCode

        git_operations_controller.on_fetch()

        mock_main_window._git_wrapper.fetch.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.FetchDialog")
    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_fetch_with_updates(
        self,
        mock_progress_dialog: MagicMock,
        mock_fetch_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should refresh views when fetch has updates."""
        from PyQt6.QtWidgets import QDialog

        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_dialog.get_fetch_settings.return_value = {"fetch_all": False, "prune": False}
        mock_fetch_dialog_class.return_value = mock_dialog
        mock_fetch_dialog_class.DialogCode = QDialog.DialogCode

        fetch_result = MagicMock(has_updates=True, summary="2 new commits")
        mock_main_window._git_wrapper.fetch.return_value = fetch_result

        git_operations_controller.on_fetch()

        mock_main_window._git_wrapper.fetch.assert_called_once()
        mock_main_window._on_refresh.assert_called_once()
        mock_main_window._status_label.setText.assert_called_with("Fetched: 2 new commits")

    @patch("pygitmerge.ui.controllers.git_operations_controller.FetchDialog")
    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_fetch_no_updates(
        self,
        mock_progress_dialog: MagicMock,
        mock_fetch_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show 'up to date' when no updates."""
        from PyQt6.QtWidgets import QDialog

        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_dialog.get_fetch_settings.return_value = {"fetch_all": False, "prune": False}
        mock_fetch_dialog_class.return_value = mock_dialog
        mock_fetch_dialog_class.DialogCode = QDialog.DialogCode

        fetch_result = MagicMock(has_updates=False)
        mock_main_window._git_wrapper.fetch.return_value = fetch_result

        git_operations_controller.on_fetch()

        mock_main_window._status_label.setText.assert_any_call("Already up to date")
        # Refresh is always called after fetch to update ahead/behind for all branches
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.controllers.git_operations_controller.FetchDialog")
    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_fetch_credential_error(
        self,
        mock_progress_dialog: MagicMock,
        mock_fetch_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle credential errors."""
        from PyQt6.QtWidgets import QDialog

        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_dialog.get_fetch_settings.return_value = {"fetch_all": False, "prune": False}
        mock_fetch_dialog_class.return_value = mock_dialog
        mock_fetch_dialog_class.DialogCode = QDialog.DialogCode

        error = CredentialRequiredError("https://github.com", 1)  # url, allowed_types
        mock_main_window._git_wrapper.fetch.side_effect = error

        git_operations_controller.on_fetch()

        mock_main_window._handle_credential_error.assert_called_once()

    @patch("pygitmerge.ui.controllers.git_operations_controller.FetchDialog")
    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_fetch_ssh_passphrase_error(
        self,
        mock_progress_dialog: MagicMock,
        mock_fetch_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle SSH passphrase errors."""
        from PyQt6.QtWidgets import QDialog

        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_dialog.get_fetch_settings.return_value = {"fetch_all": False, "prune": False}
        mock_fetch_dialog_class.return_value = mock_dialog
        mock_fetch_dialog_class.DialogCode = QDialog.DialogCode

        error = SSHPassphraseRequiredError("/path/to/key")  # key_path only
        mock_main_window._git_wrapper.fetch.side_effect = error

        git_operations_controller.on_fetch()

        mock_main_window._handle_ssh_passphrase_error.assert_called_once()

    @patch("pygitmerge.ui.controllers.git_operations_controller.FetchDialog")
    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_fetch_git_operation_error(
        self,
        mock_progress_dialog: MagicMock,
        mock_fetch_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show warning on git operation error."""
        from PyQt6.QtWidgets import QDialog

        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_dialog.get_fetch_settings.return_value = {"fetch_all": False, "prune": False}
        mock_fetch_dialog_class.return_value = mock_dialog
        mock_fetch_dialog_class.DialogCode = QDialog.DialogCode

        mock_main_window._git_wrapper.fetch.side_effect = GitOperationError(
            "fetch", "Network error"
        )

        git_operations_controller.on_fetch()

        mock_main_window._status_label.setText.assert_called_with("Fetch failed")


class TestOnPull:
    """Tests for on_pull method."""

    def test_pull_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        git_operations_controller.on_pull()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_pull_up_to_date(
        self,
        mock_progress_dialog: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show 'up to date' status."""
        pull_result = MagicMock(has_conflicts=False, up_to_date=True, conflicts=[], summary="")
        mock_main_window._git_wrapper.pull.return_value = pull_result

        git_operations_controller.on_pull()

        mock_main_window._status_label.setText.assert_called_with("Already up to date")
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_pull_with_changes(
        self,
        mock_progress_dialog: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show summary when pull has changes."""
        pull_result = MagicMock(
            has_conflicts=False, up_to_date=False, conflicts=[], summary="3 commits"
        )
        mock_main_window._git_wrapper.pull.return_value = pull_result

        git_operations_controller.on_pull()

        mock_main_window._status_label.setText.assert_called_with("Pulled: 3 commits")

    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_pull_with_conflicts(
        self,
        mock_progress_dialog: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show conflict warning."""
        pull_result = MagicMock(
            has_conflicts=True,
            up_to_date=False,
            conflicts=["file1.py", "file2.py"],
            summary="",
        )
        mock_main_window._git_wrapper.pull.return_value = pull_result

        git_operations_controller.on_pull()

        mock_main_window._status_label.setText.assert_called_with("Pull: 2 conflicts")

    @patch("pygitmerge.ui.controllers.git_operations_controller.QProgressDialog")
    def test_pull_credential_error(
        self,
        mock_progress_dialog: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle credential errors."""
        error = CredentialRequiredError("https://github.com", 1)  # url, allowed_types
        mock_main_window._git_wrapper.pull.side_effect = error

        git_operations_controller.on_pull()

        mock_main_window._handle_credential_error.assert_called_once()


class TestOnPush:
    """Tests for on_push method."""

    def test_push_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        git_operations_controller.on_push()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.PushDialog")
    def test_push_dialog_cancelled(
        self,
        mock_push_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should not push if dialog cancelled."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = 0  # Rejected
        mock_push_dialog_class.return_value = mock_dialog

        git_operations_controller.on_push()

        mock_main_window._git_wrapper.push.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.PushDialog")
    def test_push_dialog_accepted(
        self,
        mock_push_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should push when dialog accepted."""
        from PyQt6.QtWidgets import QDialog

        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_dialog.get_push_settings.return_value = {
            "remote": "origin",
            "force": False,
            "set_upstream": False,
            "push_tags": False,
        }
        mock_push_dialog_class.return_value = mock_dialog
        # Make the class comparison work by setting the class's DialogCode
        mock_push_dialog_class.DialogCode = QDialog.DialogCode

        push_result = MagicMock(rejected=False, up_to_date=False, summary="1 commit")
        mock_main_window._git_wrapper.push.return_value = push_result

        git_operations_controller.on_push()

        mock_main_window._git_wrapper.push.assert_called_once()


class TestDoPush:
    """Tests for _do_push method."""

    def test_do_push_success(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should update status on successful push."""
        push_result = MagicMock(rejected=False, up_to_date=False, summary="2 commits")
        mock_main_window._git_wrapper.push.return_value = push_result

        git_operations_controller._do_push()

        mock_main_window._status_label.setText.assert_called_with("Pushed: 2 commits")
        mock_main_window._on_refresh.assert_called_once()

    def test_do_push_up_to_date(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show 'up to date' status."""
        push_result = MagicMock(rejected=False, up_to_date=True, summary="")
        mock_main_window._git_wrapper.push.return_value = push_result

        git_operations_controller._do_push()

        mock_main_window._status_label.setText.assert_called_with("Already up to date")

    def test_do_push_rejected(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show warning when push rejected."""
        push_result = MagicMock(rejected=True, up_to_date=False, message="Non-fast-forward")
        mock_main_window._git_wrapper.push.return_value = push_result

        git_operations_controller._do_push()

        mock_main_window._status_label.setText.assert_called_with("Push rejected")

    def test_do_push_credential_error(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle credential errors."""
        error = CredentialRequiredError("https://github.com", 1)  # url, allowed_types
        mock_main_window._git_wrapper.push.side_effect = error

        git_operations_controller._do_push()

        mock_main_window._handle_credential_error.assert_called_once()

    def test_do_push_non_fast_forward_offers_force(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should offer force push on non-fast-forward error."""
        error = GitOperationError("push", "non-fast-forward update rejected")
        # First call raises error, second call (force push) succeeds
        success_result = MagicMock(rejected=False, up_to_date=False, summary="1 commit")
        mock_main_window._git_wrapper.push.side_effect = [error, success_result]

        git_operations_controller._do_push()

        # Should have shown question dialog (mocked to return Yes)
        # The method recursively called _do_push with force=True
        assert mock_main_window._git_wrapper.push.call_count == 2


class TestOnPushUpTo:
    """Tests for on_push_up_to method."""

    def test_push_up_to_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        git_operations_controller.on_push_up_to("abc123")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.PushDialog")
    def test_push_up_to_passes_sha(
        self,
        mock_push_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should pass commit SHA to push dialog."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = 0  # Cancelled
        mock_push_dialog_class.return_value = mock_dialog

        git_operations_controller.on_push_up_to("abc123456")

        mock_push_dialog_class.assert_called_once()
        call_kwargs = mock_push_dialog_class.call_args
        assert call_kwargs[1]["up_to_sha"] == "abc123456"


class TestOnManageRemotes:
    """Tests for on_manage_remotes method."""

    def test_manage_remotes_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        git_operations_controller.on_manage_remotes()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.RemoteDialog")
    def test_manage_remotes_opens_dialog(
        self,
        mock_remote_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should open RemoteDialog."""
        mock_dialog = MagicMock()
        mock_remote_dialog_class.return_value = mock_dialog

        git_operations_controller.on_manage_remotes()

        mock_remote_dialog_class.assert_called_once()
        mock_dialog.exec.assert_called_once()


class TestOnStash:
    """Tests for on_stash method."""

    def test_stash_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        git_operations_controller.on_stash()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.controllers.git_operations_controller.StashDialog")
    def test_stash_opens_dialog(
        self,
        mock_stash_dialog_class: MagicMock,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should open StashDialog and connect signals."""
        mock_dialog = MagicMock()
        mock_stash_dialog_class.return_value = mock_dialog

        git_operations_controller.on_stash()

        mock_stash_dialog_class.assert_called_once()
        mock_dialog.stash_applied.connect.assert_called()
        mock_dialog.stash_created.connect.assert_called()
        mock_dialog.exec.assert_called_once()


class TestUpdateSyncStatus:
    """Tests for update_sync_status method."""

    def test_update_sync_no_git_wrapper(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should clear sync status if no git wrapper."""
        mock_main_window._git_wrapper = None

        git_operations_controller.update_sync_status()

        mock_main_window._sync_status_label.setText.assert_called_with("")

    def test_update_sync_no_diff(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show empty status when in sync."""
        mock_main_window._git_wrapper.get_ahead_behind.return_value = (0, 0)

        git_operations_controller.update_sync_status()

        mock_main_window._sync_status_label.setText.assert_called_with("")

    def test_update_sync_ahead(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show ahead count."""
        mock_main_window._git_wrapper.get_ahead_behind.return_value = (3, 0)

        git_operations_controller.update_sync_status()

        mock_main_window._sync_status_label.setText.assert_called_with("\u21913")

    def test_update_sync_behind(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show behind count."""
        mock_main_window._git_wrapper.get_ahead_behind.return_value = (0, 5)

        git_operations_controller.update_sync_status()

        mock_main_window._sync_status_label.setText.assert_called_with("\u21935")

    def test_update_sync_ahead_and_behind(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show both ahead and behind counts."""
        mock_main_window._git_wrapper.get_ahead_behind.return_value = (2, 3)

        git_operations_controller.update_sync_status()

        mock_main_window._sync_status_label.setText.assert_called_with("\u21912 \u21933")

    def test_update_sync_handles_exception(
        self,
        git_operations_controller: GitOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle exceptions gracefully."""
        mock_main_window._git_wrapper.get_ahead_behind.side_effect = Exception("No upstream")

        git_operations_controller.update_sync_status()

        mock_main_window._sync_status_label.setText.assert_called_with("")
