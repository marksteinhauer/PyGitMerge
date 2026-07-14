"""Tests for UpstreamRebaseController."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.upstream_rebase_controller import (
        UpstreamRebaseController,
    )


# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------


class TestUpstreamRebaseControllerInit:
    """Tests for UpstreamRebaseController initialization."""

    def test_init(
        self,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        assert upstream_rebase_controller._window is mock_main_window


# ---------------------------------------------------------------------------
# check_and_handle_upstream_rebase
# ---------------------------------------------------------------------------


class TestCheckAndHandleUpstreamRebase:
    """Tests for check_and_handle_upstream_rebase method."""

    def test_no_git_wrapper(
        self,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        mock_main_window._git_wrapper = None
        result = upstream_rebase_controller.check_and_handle_upstream_rebase()
        assert result is False

    def test_no_rebase_detected(
        self,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        mock_main_window._git_wrapper.detect_upstream_rebase.return_value = None
        result = upstream_rebase_controller.check_and_handle_upstream_rebase()
        assert result is False

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.UpstreamRebaseDialog")
    def test_rebase_detected_shows_dialog(
        self,
        mock_dialog_cls,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock()
        mock_main_window._git_wrapper.detect_upstream_rebase.return_value = rebase_info
        # No uncommitted changes
        mock_main_window._git_wrapper.get_working_directory_status.return_value = MagicMock(
            has_changes=False
        )

        mock_dialog = MagicMock()
        mock_dialog_cls.return_value = mock_dialog

        result = upstream_rebase_controller.check_and_handle_upstream_rebase()

        assert result is True
        mock_dialog.exec.assert_called_once()

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.UpstreamRebaseDialog")
    def test_rebase_detected_uncommitted_changes(
        self,
        mock_dialog_cls,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock()
        mock_main_window._git_wrapper.detect_upstream_rebase.return_value = rebase_info
        mock_main_window._git_wrapper.get_working_directory_status.return_value = MagicMock(
            has_changes=True
        )

        result = upstream_rebase_controller.check_and_handle_upstream_rebase()

        assert result is True
        mock_dialog_cls.assert_not_called()


# ---------------------------------------------------------------------------
# _resolve_accept_remote
# ---------------------------------------------------------------------------


class TestResolveAcceptRemote:
    """Tests for _resolve_accept_remote method."""

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_success_without_backup(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(has_local_work=False, remote_branch="origin/main")

        upstream_rebase_controller._resolve_accept_remote(rebase_info, create_backup=False)

        mock_main_window._git_wrapper.reset_to_commit.assert_called_once_with(
            "origin/main", mode="hard"
        )
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_success_with_backup(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(
            has_local_work=False,
            remote_branch="origin/main",
            local_branch="main",
        )
        mock_main_window._git_wrapper.list_branches.return_value = []

        upstream_rebase_controller._resolve_accept_remote(rebase_info, create_backup=True)

        mock_main_window._git_wrapper.create_branch.assert_called_once()
        mock_main_window._git_wrapper.reset_to_commit.assert_called_once()

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.ask_destructive_confirmation")
    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_local_work_user_declines(
        self,
        mock_qmb,
        mock_confirm,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(has_local_work=True, local_commits_ahead=3)
        mock_confirm.return_value = False

        upstream_rebase_controller._resolve_accept_remote(rebase_info, create_backup=False)

        mock_main_window._git_wrapper.reset_to_commit.assert_not_called()

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_error(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(has_local_work=False, remote_branch="origin/main")
        mock_main_window._git_wrapper.reset_to_commit.side_effect = GitOperationError(
            "operation", "fail"
        )

        upstream_rebase_controller._resolve_accept_remote(rebase_info, create_backup=False)

        mock_qmb.critical.assert_called_once()


# ---------------------------------------------------------------------------
# _resolve_rebase_onto_remote
# ---------------------------------------------------------------------------


class TestResolveRebaseOntoRemote:
    """Tests for _resolve_rebase_onto_remote method."""

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_success(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(remote_branch="origin/main", local_branch="main")
        mock_main_window._git_wrapper.rebase.return_value = MagicMock(
            completed=True, has_conflicts=False
        )

        upstream_rebase_controller._resolve_rebase_onto_remote(rebase_info, create_backup=False)

        mock_main_window._git_wrapper.rebase.assert_called_once_with("origin/main")
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_conflicts(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(remote_branch="origin/main", local_branch="main")
        mock_main_window._git_wrapper.rebase.return_value = MagicMock(
            completed=False,
            has_conflicts=True,
            conflicted_files=["file1.py"],
        )

        upstream_rebase_controller._resolve_rebase_onto_remote(rebase_info, create_backup=False)

        mock_main_window._on_refresh.assert_called_once()
        mock_qmb.warning.assert_called_once()

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_error(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(remote_branch="origin/main", local_branch="main")
        mock_main_window._git_wrapper.rebase.side_effect = GitOperationError("operation", "fail")

        upstream_rebase_controller._resolve_rebase_onto_remote(rebase_info, create_backup=False)

        mock_qmb.critical.assert_called_once()
        mock_main_window._on_refresh.assert_called_once()


# ---------------------------------------------------------------------------
# _resolve_backup_and_accept
# ---------------------------------------------------------------------------


class TestResolveBackupAndAccept:
    """Tests for _resolve_backup_and_accept method."""

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_success(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(remote_branch="origin/main", local_branch="main")
        mock_main_window._git_wrapper.list_branches.return_value = []

        upstream_rebase_controller._resolve_backup_and_accept(rebase_info)

        mock_main_window._git_wrapper.create_branch.assert_called_once()
        mock_main_window._git_wrapper.reset_to_commit.assert_called_once_with(
            "origin/main", mode="hard"
        )
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.controllers.upstream_rebase_controller.QMessageBox")
    def test_error(
        self,
        mock_qmb,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        rebase_info = MagicMock(remote_branch="origin/main", local_branch="main")
        mock_main_window._git_wrapper.list_branches.return_value = []
        mock_main_window._git_wrapper.reset_to_commit.side_effect = GitOperationError(
            "operation", "fail"
        )

        upstream_rebase_controller._resolve_backup_and_accept(rebase_info)

        mock_qmb.critical.assert_called_once()


# ---------------------------------------------------------------------------
# _create_backup
# ---------------------------------------------------------------------------


class TestCreateBackup:
    """Tests for _create_backup method."""

    def test_creates_unique_branch(
        self,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        mock_main_window._git_wrapper.list_branches.return_value = []

        result = upstream_rebase_controller._create_backup("main")

        assert result.startswith("main-backup-")
        mock_main_window._git_wrapper.create_branch.assert_called_once_with(result)

    def test_increments_counter_for_existing(
        self,
        upstream_rebase_controller: UpstreamRebaseController,
        mock_main_window: MagicMock,
    ):
        from datetime import date

        today = date.today().isoformat()
        existing_name = f"main-backup-{today}"

        branch_mock = MagicMock()
        branch_mock.name = existing_name
        mock_main_window._git_wrapper.list_branches.return_value = [branch_mock]

        result = upstream_rebase_controller._create_backup("main")

        assert result == f"main-backup-{today}-1"
