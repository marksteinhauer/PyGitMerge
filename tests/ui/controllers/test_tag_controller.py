"""Tests for TagController."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.tag_controller import TagController


# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------


class TestTagControllerInit:
    """Tests for TagController initialization."""

    def test_init(self, tag_controller: TagController, mock_main_window: MagicMock):
        assert tag_controller._window is mock_main_window


# ---------------------------------------------------------------------------
# on_tag_checkout
# ---------------------------------------------------------------------------


class TestOnTagCheckout:
    """Tests for on_tag_checkout method."""

    def test_no_git_wrapper(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper = None
        tag_controller.on_tag_checkout("v1.0.0")
        mock_main_window._load_branches.assert_not_called()

    def test_success(self, tag_controller: TagController, mock_main_window: MagicMock):
        tag_controller.on_tag_checkout("v1.0.0")

        mock_main_window._git_wrapper.checkout_tag.assert_called_once_with("v1.0.0")
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._load_commits.assert_called_once()
        assert mock_main_window._selected_branch is None
        status_text = mock_main_window._status_label.setText.call_args[0][0]
        assert "v1.0.0" in status_text

    def test_error(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper.checkout_tag.side_effect = Exception("tag not found")
        tag_controller.on_tag_checkout("v1.0.0")
        mock_main_window._logger.exception.assert_called_once()


# ---------------------------------------------------------------------------
# on_tag_create
# ---------------------------------------------------------------------------


class TestOnTagCreate:
    """Tests for on_tag_create method."""

    def test_no_git_wrapper(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper = None
        tag_controller.on_tag_create()
        mock_main_window._load_branches.assert_not_called()


# ---------------------------------------------------------------------------
# on_tag_delete
# ---------------------------------------------------------------------------


class TestOnTagDelete:
    """Tests for on_tag_delete method."""

    def test_no_git_wrapper(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper = None
        tag_controller.on_tag_delete("v1.0.0")
        mock_main_window._load_branches.assert_not_called()

    def test_success(self, tag_controller: TagController, mock_main_window: MagicMock):
        tag_controller.on_tag_delete("v1.0.0")

        mock_main_window._git_wrapper.delete_tag.assert_called_once_with("v1.0.0")
        mock_main_window._load_branches.assert_called_once()
        status_text = mock_main_window._status_label.setText.call_args[0][0]
        assert "v1.0.0" in status_text

    def test_error(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper.delete_tag.side_effect = Exception("tag not found")
        tag_controller.on_tag_delete("v1.0.0")
        mock_main_window._logger.exception.assert_called_once()


# ---------------------------------------------------------------------------
# on_tag_push
# ---------------------------------------------------------------------------


class TestOnTagPush:
    """Tests for on_tag_push method."""

    def test_no_git_wrapper(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper = None
        tag_controller.on_tag_push("v1.0.0")
        mock_main_window._load_branches.assert_not_called()

    def test_success(self, tag_controller: TagController, mock_main_window: MagicMock):
        tag_controller.on_tag_push("v1.0.0")

        mock_main_window._git_wrapper.push_tag.assert_called_once_with("v1.0.0")
        mock_main_window._load_branches.assert_called_once()

    def test_error(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper.push_tag.side_effect = GitOperationError(
            "push", "push failed"
        )
        tag_controller.on_tag_push("v1.0.0")
        mock_main_window._logger.exception.assert_called_once()


# ---------------------------------------------------------------------------
# on_tag_delete_from_remote
# ---------------------------------------------------------------------------


class TestOnTagDeleteFromRemote:
    """Tests for on_tag_delete_from_remote method."""

    def test_no_git_wrapper(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper = None
        tag_controller.on_tag_delete_from_remote("v1.0.0")
        mock_main_window._load_branches.assert_not_called()

    @patch("pygitmerge.ui.controllers.tag_controller.QMessageBox")
    def test_user_declines(
        self,
        mock_qmb,
        tag_controller: TagController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.No

        tag_controller.on_tag_delete_from_remote("v1.0.0")
        mock_main_window._git_wrapper.delete_tag_from_remote.assert_not_called()

    @patch("pygitmerge.ui.controllers.tag_controller.QMessageBox")
    def test_success(
        self,
        mock_qmb,
        tag_controller: TagController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes

        tag_controller.on_tag_delete_from_remote("v1.0.0")

        mock_main_window._git_wrapper.delete_tag_from_remote.assert_called_once_with("v1.0.0")
        mock_main_window._load_branches.assert_called_once()

    @patch("pygitmerge.ui.controllers.tag_controller.QMessageBox")
    def test_error(
        self,
        mock_qmb,
        tag_controller: TagController,
        mock_main_window: MagicMock,
    ):
        from PyQt6.QtWidgets import QMessageBox

        mock_qmb.StandardButton = QMessageBox.StandardButton
        mock_qmb.question.return_value = QMessageBox.StandardButton.Yes
        mock_main_window._git_wrapper.delete_tag_from_remote.side_effect = GitOperationError(
            "delete", "delete failed"
        )

        tag_controller.on_tag_delete_from_remote("v1.0.0")
        mock_qmb.warning.assert_called_once()


# ---------------------------------------------------------------------------
# on_tag_fetch
# ---------------------------------------------------------------------------


class TestOnTagFetch:
    """Tests for on_tag_fetch method."""

    def test_no_git_wrapper(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper = None
        tag_controller.on_tag_fetch("v1.0.0")
        mock_main_window._load_branches.assert_not_called()

    def test_success(self, tag_controller: TagController, mock_main_window: MagicMock):
        tag_controller.on_tag_fetch("v1.0.0")

        mock_main_window._git_wrapper.fetch_tag.assert_called_once_with("v1.0.0")
        mock_main_window._load_branches.assert_called_once()

    def test_error(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper.fetch_tag.side_effect = GitOperationError(
            "fetch", "fetch failed"
        )
        tag_controller.on_tag_fetch("v1.0.0")
        mock_main_window._logger.exception.assert_called_once()


# ---------------------------------------------------------------------------
# on_push_all_tags
# ---------------------------------------------------------------------------


class TestOnPushAllTags:
    """Tests for on_push_all_tags method."""

    def test_no_git_wrapper(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper = None
        tag_controller.on_push_all_tags()
        mock_main_window._load_branches.assert_not_called()

    def test_success_with_pushed_tags(
        self, tag_controller: TagController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper.push_all_tags.return_value = 5

        tag_controller.on_push_all_tags()

        mock_main_window._git_wrapper.push_all_tags.assert_called_once()
        mock_main_window._load_branches.assert_called_once()
        status_text = mock_main_window._status_label.setText.call_args[0][0]
        assert "5" in status_text

    def test_no_updates(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper.push_all_tags.return_value = 0

        tag_controller.on_push_all_tags()

        mock_main_window._load_branches.assert_called_once()

    def test_error(self, tag_controller: TagController, mock_main_window: MagicMock):
        mock_main_window._git_wrapper.push_all_tags.side_effect = GitOperationError(
            "push", "push failed"
        )
        tag_controller.on_push_all_tags()
        mock_main_window._logger.exception.assert_called_once()
