"""Tests for CheckoutController."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.checkout_controller import CheckoutController


# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------


class TestCheckoutControllerInit:
    """Tests for CheckoutController initialization."""

    def test_init(self, checkout_controller: CheckoutController, mock_main_window: MagicMock):
        assert checkout_controller._window is mock_main_window


# ---------------------------------------------------------------------------
# on_checkout_commit
# ---------------------------------------------------------------------------


class TestOnCheckoutCommit:
    """Tests for on_checkout_commit method."""

    def test_no_git_wrapper(
        self, checkout_controller: CheckoutController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper = None
        checkout_controller.on_checkout_commit("abc1234567890")
        mock_main_window._load_commits.assert_not_called()

    @patch("pygitmerge.ui.controllers.checkout_controller.QMessageBox")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_user_declines(
        self,
        mock_progress,
        mock_qmb,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.warning.return_value = QMessageBox.StandardButton.No

        checkout_controller.on_checkout_commit("abc1234567890")

        mock_main_window._git_wrapper.checkout_commit.assert_not_called()
        status_text = mock_main_window._status_label.setText.call_args[0][0]
        assert "cancelled" in status_text.lower()

    @patch("pygitmerge.ui.controllers.checkout_controller.QApplication")
    @patch("pygitmerge.ui.controllers.checkout_controller.QMessageBox")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_success(
        self,
        mock_progress_cls,
        mock_qmb,
        mock_qapp,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.warning.return_value = QMessageBox.StandardButton.Yes

        checkout_controller.on_checkout_commit("abc1234567890")

        mock_main_window._git_wrapper.checkout_commit.assert_called_once_with("abc1234567890")
        mock_main_window._load_commits.assert_called_once()
        mock_main_window._load_branches.assert_called_once()

    @patch("pygitmerge.ui.controllers.checkout_controller.QApplication")
    @patch("pygitmerge.ui.controllers.checkout_controller.QMessageBox")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_error(
        self,
        mock_progress_cls,
        mock_qmb,
        mock_qapp,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.warning.return_value = QMessageBox.StandardButton.Yes
        mock_main_window._git_wrapper.checkout_commit.side_effect = Exception("checkout failed")

        checkout_controller.on_checkout_commit("abc1234567890")

        mock_main_window._logger.exception.assert_called_once()
        mock_qmb.critical.assert_called_once()


# ---------------------------------------------------------------------------
# on_branch_checkout
# ---------------------------------------------------------------------------


class TestOnBranchCheckout:
    """Tests for on_branch_checkout method."""

    def test_no_git_wrapper(
        self, checkout_controller: CheckoutController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper = None
        checkout_controller.on_branch_checkout("feature")
        mock_main_window._load_branches.assert_not_called()

    @patch("pygitmerge.ui.controllers.checkout_controller.QSettings")
    @patch("pygitmerge.ui.controllers.checkout_controller.QApplication")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_success(
        self,
        mock_progress_cls,
        mock_qapp,
        mock_settings_cls,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        # Disable uncommitted changes warning
        mock_settings = MagicMock()
        mock_settings.value.return_value = False
        mock_settings_cls.return_value = mock_settings

        checkout_controller.on_branch_checkout("feature")

        mock_main_window._git_wrapper.checkout_branch.assert_called_once_with("feature")
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()
        mock_main_window._files_view.refresh.assert_called_once()
        status_text = mock_main_window._status_label.setText.call_args[0][0]
        assert "feature" in status_text

    @patch("pygitmerge.ui.controllers.checkout_controller.QSettings")
    @patch("pygitmerge.ui.controllers.checkout_controller.QMessageBox")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_error_generic(
        self,
        mock_progress_cls,
        mock_qmb,
        mock_settings_cls,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_settings = MagicMock()
        mock_settings.value.return_value = False
        mock_settings_cls.return_value = mock_settings
        mock_main_window._git_wrapper.checkout_branch.side_effect = Exception("generic error")

        checkout_controller.on_branch_checkout("feature")

        mock_qmb.critical.assert_called_once()

    @patch("pygitmerge.ui.message_box_logger.show_logged_message_box")
    @patch("pygitmerge.ui.controllers.checkout_controller.QSettings")
    @patch("pygitmerge.ui.controllers.checkout_controller.QApplication")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_conflict_with_cherry_pick_abort(
        self,
        mock_progress_cls,
        mock_qapp,
        mock_settings_cls,
        mock_show_logged,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_settings = MagicMock()
        mock_settings.value.return_value = False
        mock_settings_cls.return_value = mock_settings

        # First checkout fails with conflicts
        mock_main_window._git_wrapper.checkout_branch.side_effect = [
            GitOperationError("checkout", "unresolved conflicts"),
            None,  # Second call succeeds after abort
        ]
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = True
        mock_show_logged.return_value = QMessageBox.StandardButton.Yes

        checkout_controller.on_branch_checkout("feature")

        mock_main_window._git_wrapper.cherry_pick_abort.assert_called_once()
        # Second checkout_branch call should happen
        assert mock_main_window._git_wrapper.checkout_branch.call_count == 2

    @patch("pygitmerge.ui.message_box_logger.show_logged_message_box")
    @patch("pygitmerge.ui.controllers.checkout_controller.QSettings")
    @patch("pygitmerge.ui.controllers.checkout_controller.QApplication")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_conflict_with_merge_abort(
        self,
        mock_progress_cls,
        mock_qapp,
        mock_settings_cls,
        mock_show_logged,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_settings = MagicMock()
        mock_settings.value.return_value = False
        mock_settings_cls.return_value = mock_settings

        mock_main_window._git_wrapper.checkout_branch.side_effect = [
            GitOperationError("checkout", "unresolved conflicts"),
            None,
        ]
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = False
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = True
        mock_show_logged.return_value = QMessageBox.StandardButton.Yes

        checkout_controller.on_branch_checkout("feature")

        mock_main_window._git_wrapper.abort_merge.assert_called_once()

    @patch("pygitmerge.ui.message_box_logger.show_logged_message_box")
    @patch("pygitmerge.ui.controllers.checkout_controller.QSettings")
    @patch("pygitmerge.ui.controllers.checkout_controller.QApplication")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_conflict_with_rebase_abort(
        self,
        mock_progress_cls,
        mock_qapp,
        mock_settings_cls,
        mock_show_logged,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_settings = MagicMock()
        mock_settings.value.return_value = False
        mock_settings_cls.return_value = mock_settings

        mock_main_window._git_wrapper.checkout_branch.side_effect = [
            GitOperationError("checkout", "unresolved conflicts"),
            None,
        ]
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = False
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = False
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True
        mock_show_logged.return_value = QMessageBox.StandardButton.Yes

        checkout_controller.on_branch_checkout("feature")

        mock_main_window._git_wrapper.rebase_abort.assert_called_once()

    @patch("pygitmerge.ui.message_box_logger.show_logged_message_box")
    @patch("pygitmerge.ui.controllers.checkout_controller.QSettings")
    @patch("pygitmerge.ui.controllers.checkout_controller.QApplication")
    @patch("pygitmerge.ui.controllers.checkout_controller.QMessageBox")
    @patch("pygitmerge.ui.controllers.checkout_controller.QProgressDialog")
    def test_conflict_no_operation_in_progress(
        self,
        mock_progress_cls,
        mock_qmb,
        mock_qapp,
        mock_settings_cls,
        mock_show_logged,
        checkout_controller: CheckoutController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_settings = MagicMock()
        mock_settings.value.return_value = False
        mock_settings_cls.return_value = mock_settings

        mock_main_window._git_wrapper.checkout_branch.side_effect = GitOperationError(
            "checkout", "unresolved conflicts"
        )
        mock_main_window._git_wrapper.is_cherry_pick_in_progress.return_value = False
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = False
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = False

        checkout_controller.on_branch_checkout("feature")

        mock_qmb.warning.assert_called_once()
