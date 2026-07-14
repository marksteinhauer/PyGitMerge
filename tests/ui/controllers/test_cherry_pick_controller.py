"""Tests for CherryPickController."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.cherry_pick_controller import CherryPickController


# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------


class TestCherryPickControllerInit:
    """Tests for CherryPickController initialization."""

    def test_init(self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock):
        assert cherry_pick_controller._window is mock_main_window


# ---------------------------------------------------------------------------
# on_cherry_pick
# ---------------------------------------------------------------------------


class TestOnCherryPick:
    """Tests for on_cherry_pick method."""

    def test_no_git_wrapper(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper = None
        cherry_pick_controller.on_cherry_pick()
        mock_main_window._on_refresh.assert_not_called()

    def test_no_commit_selected(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._commit_view.get_selected_commit.return_value = None
        cherry_pick_controller.on_cherry_pick()
        mock_main_window._on_refresh.assert_not_called()


# ---------------------------------------------------------------------------
# _do_cherry_pick
# ---------------------------------------------------------------------------


class TestDoCherryPick:
    """Tests for _do_cherry_pick method."""

    def test_no_git_wrapper(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper = None
        cherry_pick_controller._do_cherry_pick("abc1234")
        mock_main_window._on_refresh.assert_not_called()

    def test_commit_already_reachable(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper.is_commit_reachable_from_head.return_value = True
        cherry_pick_controller._do_cherry_pick("abc1234567890")
        mock_main_window._git_wrapper.cherry_pick.assert_not_called()

    def test_commit_already_applied(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper.is_commit_already_applied.return_value = True
        cherry_pick_controller._do_cherry_pick("abc1234567890")
        mock_main_window._git_wrapper.cherry_pick.assert_not_called()

    def test_uncommitted_changes(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper.get_working_directory_status.return_value = MagicMock(
            has_changes=True
        )
        cherry_pick_controller._do_cherry_pick("abc1234567890")
        mock_main_window._git_wrapper.cherry_pick.assert_not_called()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_user_declines(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.No

        cherry_pick_controller._do_cherry_pick("abc1234567890")
        mock_main_window._git_wrapper.cherry_pick.assert_not_called()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_success(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes
        mock_main_window._git_wrapper.cherry_pick.return_value = MagicMock(
            success=True, has_conflicts=False
        )

        cherry_pick_controller._do_cherry_pick("abc1234567890")

        mock_main_window._git_wrapper.cherry_pick.assert_called_once_with("abc1234567890")
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_conflicts(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes
        mock_main_window._git_wrapper.cherry_pick.return_value = MagicMock(
            success=False, has_conflicts=True, conflicted_files=["file1.py", "file2.py"]
        )

        cherry_pick_controller._do_cherry_pick("abc1234567890")

        mock_main_window._on_refresh.assert_called_once()
        mock_qmb.warning.assert_called_once()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_error(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes
        mock_main_window._git_wrapper.cherry_pick.side_effect = GitOperationError(
            "cherry-pick", "fail"
        )

        cherry_pick_controller._do_cherry_pick("abc1234567890")

        mock_qmb.critical.assert_called_once()


# ---------------------------------------------------------------------------
# on_cherry_pick_continue
# ---------------------------------------------------------------------------


class TestOnCherryPickContinue:
    """Tests for on_cherry_pick_continue method."""

    def test_no_git_wrapper(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper = None
        cherry_pick_controller.on_cherry_pick_continue()
        mock_main_window._on_refresh.assert_not_called()

    def test_no_operation_in_progress(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = False
        cherry_pick_controller.on_cherry_pick_continue()
        mock_main_window._git_wrapper.cherry_pick_continue.assert_not_called()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_success(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = True
        mock_main_window._git_wrapper.cherry_pick_continue.return_value = MagicMock(
            success=True, has_conflicts=False
        )

        cherry_pick_controller.on_cherry_pick_continue()

        mock_main_window._on_refresh.assert_called_once()
        mock_qmb.information.assert_called_once()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_still_has_conflicts(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = True
        mock_main_window._git_wrapper.cherry_pick_continue.return_value = MagicMock(
            success=False, has_conflicts=True
        )

        cherry_pick_controller.on_cherry_pick_continue()

        mock_qmb.warning.assert_called_once()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_error(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = True
        mock_main_window._git_wrapper.cherry_pick_continue.side_effect = GitOperationError(
            "cherry-pick", "fail"
        )

        cherry_pick_controller.on_cherry_pick_continue()

        mock_qmb.critical.assert_called_once()


# ---------------------------------------------------------------------------
# on_cherry_pick_abort
# ---------------------------------------------------------------------------


class TestOnCherryPickAbort:
    """Tests for on_cherry_pick_abort method."""

    def test_no_git_wrapper(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper = None
        cherry_pick_controller.on_cherry_pick_abort()
        mock_main_window._on_refresh.assert_not_called()

    def test_no_operation_in_progress(
        self, cherry_pick_controller: CherryPickController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = False
        cherry_pick_controller.on_cherry_pick_abort()
        mock_main_window._git_wrapper.cherry_pick_abort.assert_not_called()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_user_declines(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = True
        mock_qmb.question.return_value = QMessageBox.StandardButton.No

        cherry_pick_controller.on_cherry_pick_abort()
        mock_main_window._git_wrapper.cherry_pick_abort.assert_not_called()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_success(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = True
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes

        cherry_pick_controller.on_cherry_pick_abort()

        mock_main_window._git_wrapper.cherry_pick_abort.assert_called_once()
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_error(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = True
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes
        mock_main_window._git_wrapper.cherry_pick_abort.side_effect = GitOperationError(
            "cherry-pick", "fail"
        )

        cherry_pick_controller.on_cherry_pick_abort()

        mock_qmb.critical.assert_called_once()


# ---------------------------------------------------------------------------
# do_cherry_pick (public wrapper)
# ---------------------------------------------------------------------------


class TestDoCherryPickPublic:
    """Tests for public do_cherry_pick method."""

    @patch("pygitmerge.ui.controllers.cherry_pick_controller.QMessageBox")
    def test_delegates_to_internal(
        self,
        mock_qmb,
        cherry_pick_controller: CherryPickController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes

        cherry_pick_controller.do_cherry_pick("abc1234567890")

        mock_main_window._git_wrapper.cherry_pick.assert_called_once_with("abc1234567890")
