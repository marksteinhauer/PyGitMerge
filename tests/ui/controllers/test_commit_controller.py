"""
Unit tests for CommitController.

Tests commit operations: revert, reset, and message editing.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QMessageBox

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.commit_controller import CommitController


class TestCommitControllerInit:
    """Tests for CommitController initialization."""

    def test_init_stores_window_reference(
        self, commit_controller: CommitController, mock_main_window: MagicMock
    ):
        """Controller should store reference to window."""
        assert commit_controller._window is mock_main_window


class TestOnCommitCreated:
    """Tests for on_commit_created method."""

    def test_commit_created_no_git_wrapper(
        self, commit_controller: CommitController, mock_main_window: MagicMock
    ):
        """Should handle missing git wrapper gracefully."""
        mock_main_window._git_wrapper = None

        commit_controller.on_commit_created("abc123")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_commits.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_commit_created_refreshes_views(
        self,
        mock_question: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should refresh all relevant views after commit."""
        commit_controller.on_commit_created("abc1234567890")

        mock_main_window._load_commits.assert_called_once()
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._files_view.refresh.assert_called_once()
        # Tab should switch to History (index 0)
        mock_main_window._tab_widget.setCurrentIndex.assert_called_with(0)


class TestOnRevertCommit:
    """Tests for on_revert_commit method."""

    def test_revert_no_git_wrapper(
        self, commit_controller: CommitController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        commit_controller.on_revert_commit("abc123")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_commits.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_revert_user_cancels(
        self,
        mock_question: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should not revert if user cancels confirmation."""
        commit_controller.on_revert_commit("abc1234567890")

        mock_main_window._git_wrapper.revert_commit.assert_not_called()

    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_revert_success(
        self,
        mock_qapp: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should revert commit and refresh views on success."""
        # QMessageBox.question already mocked to return Yes
        revert_result = MagicMock(success=True, has_conflicts=False, new_commit_sha="new1234567890")
        mock_main_window._git_wrapper.revert_commit.return_value = revert_result

        commit_controller.on_revert_commit("abc1234567890")

        mock_main_window._git_wrapper.revert_commit.assert_called_once_with("abc1234567890")
        mock_main_window._load_commits.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_revert_with_conflicts(
        self,
        mock_qapp: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should show conflict warning when revert has conflicts."""
        revert_result = MagicMock(
            success=False,
            has_conflicts=True,
            conflicted_files=["file1.py", "file2.py"],
        )
        mock_main_window._git_wrapper.revert_commit.return_value = revert_result

        commit_controller.on_revert_commit("abc1234567890")

        mock_main_window._changes_view.refresh.assert_called_once()
        mock_main_window._logger.warning.assert_called()

    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_revert_failure(
        self,
        mock_qapp: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should show error when revert fails."""
        revert_result = MagicMock(success=False, has_conflicts=False, message="Cannot revert")
        mock_main_window._git_wrapper.revert_commit.return_value = revert_result

        commit_controller.on_revert_commit("abc1234567890")

        mock_main_window._logger.error.assert_called()

    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_revert_exception(
        self,
        mock_qapp: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should handle exceptions during revert."""
        mock_main_window._git_wrapper.revert_commit.side_effect = Exception("Git error")

        commit_controller.on_revert_commit("abc1234567890")

        mock_main_window._logger.exception.assert_called()


class TestOnResetToCommit:
    """Tests for on_reset_to_commit method."""

    def test_reset_no_git_wrapper(
        self, commit_controller: CommitController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        commit_controller.on_reset_to_commit("abc123", "soft")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_commits.assert_not_called()

    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_reset_soft_success(
        self,
        mock_qapp: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should perform soft reset when confirmed."""
        # QMessageBox.question is mocked to return Yes

        commit_controller.on_reset_to_commit("abc1234567890", "soft")

        mock_main_window._git_wrapper.reset_to_commit.assert_called_once_with(
            "abc1234567890", mode="soft"
        )
        mock_main_window._load_commits.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_reset_mixed_cancelled(
        self,
        mock_qapp: MagicMock,
        mock_question: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should not reset if user cancels mixed reset."""
        commit_controller.on_reset_to_commit("abc1234567890", "mixed")

        mock_main_window._git_wrapper.reset_to_commit.assert_not_called()

    @patch("PyQt6.QtWidgets.QInputDialog")
    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_reset_hard_requires_confirmation_text(
        self,
        mock_qapp: MagicMock,
        mock_input_dialog: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Hard reset should require typing 'RESET'."""
        mock_input_dialog.getText.return_value = ("RESET", True)

        commit_controller.on_reset_to_commit("abc1234567890", "hard")

        mock_main_window._git_wrapper.reset_to_commit.assert_called_once_with(
            "abc1234567890", mode="hard"
        )

    @patch("PyQt6.QtWidgets.QInputDialog")
    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_reset_hard_wrong_confirmation(
        self,
        mock_qapp: MagicMock,
        mock_input_dialog: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Hard reset should be cancelled if wrong text entered."""
        mock_input_dialog.getText.return_value = ("reset", True)  # lowercase

        commit_controller.on_reset_to_commit("abc1234567890", "hard")

        mock_main_window._git_wrapper.reset_to_commit.assert_not_called()
        mock_main_window._status_label.setText.assert_called_with("Reset cancelled")

    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_reset_failure(
        self,
        mock_qapp: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should handle reset failure."""
        mock_main_window._git_wrapper.reset_to_commit.side_effect = Exception("Reset failed")

        commit_controller.on_reset_to_commit("abc1234567890", "soft")

        mock_main_window._logger.exception.assert_called()
        mock_main_window._status_label.setText.assert_called_with("Reset failed")


class TestOnEditCommitMessage:
    """Tests for on_edit_commit_message method."""

    def test_edit_no_git_wrapper(
        self, commit_controller: CommitController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        commit_controller.on_edit_commit_message("abc123", "Old message")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_commits.assert_not_called()

    def test_edit_non_head_commit_shows_dialog(
        self, commit_controller: CommitController, mock_main_window: MagicMock
    ):
        """Should show explanation dialog for non-HEAD commits."""
        # Set HEAD to different commit
        mock_main_window._git_wrapper.get_head_sha.return_value = "different123"

        with patch.object(commit_controller, "_show_non_head_edit_dialog") as mock_show:
            commit_controller.on_edit_commit_message("abc1234567890", "Old message")
            mock_show.assert_called_once_with("abc1234")

    @patch("PyQt6.QtWidgets.QInputDialog")
    def test_edit_head_commit_user_cancels(
        self,
        mock_input_dialog: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should not edit if user cancels dialog."""
        # Make the commit be HEAD
        mock_main_window._git_wrapper.get_head_sha.return_value = "abc1234567890"
        mock_input_dialog.getMultiLineText.return_value = ("", False)

        commit_controller.on_edit_commit_message("abc1234567890", "Old message")

        mock_main_window._git_wrapper.reword_commit_message.assert_not_called()

    @patch("PyQt6.QtWidgets.QInputDialog")
    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_edit_head_commit_success(
        self,
        mock_qapp: MagicMock,
        mock_input_dialog: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should edit commit message and refresh."""
        mock_main_window._git_wrapper.get_head_sha.return_value = "abc1234567890"
        mock_input_dialog.getMultiLineText.return_value = ("New message", True)
        mock_main_window._commit_view._unpushed_shas = {"abc1234567890"}

        commit_controller.on_edit_commit_message("abc1234567890", "Old message")

        mock_main_window._git_wrapper.reword_commit_message.assert_called_once_with(
            "abc1234567890", "New message"
        )
        mock_main_window._load_commits.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch("PyQt6.QtWidgets.QInputDialog")
    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_edit_pushed_commit_offers_force_push(
        self,
        mock_qapp: MagicMock,
        mock_input_dialog: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should offer force push for already-pushed commits."""
        mock_main_window._git_wrapper.get_head_sha.return_value = "abc1234567890"
        mock_input_dialog.getMultiLineText.return_value = ("New message", True)
        mock_main_window._commit_view._unpushed_shas = set()  # Not in unpushed
        mock_main_window._git_wrapper.get_repository_info.return_value = MagicMock(has_remotes=True)

        commit_controller.on_edit_commit_message("abc1234567890", "Old message")

        # Should have called reword
        mock_main_window._git_wrapper.reword_commit_message.assert_called_once()

    @patch("PyQt6.QtWidgets.QInputDialog")
    @patch("pygitmerge.ui.controllers.commit_controller.QApplication")
    def test_edit_reword_failure(
        self,
        mock_qapp: MagicMock,
        mock_input_dialog: MagicMock,
        commit_controller: CommitController,
        mock_main_window: MagicMock,
    ):
        """Should handle reword failure."""
        mock_main_window._git_wrapper.get_head_sha.return_value = "abc1234567890"
        mock_input_dialog.getMultiLineText.return_value = ("New message", True)
        mock_main_window._git_wrapper.reword_commit_message.side_effect = ValueError(
            "Not HEAD commit"
        )

        commit_controller.on_edit_commit_message("abc1234567890", "Old message")

        mock_main_window._logger.warning.assert_called()
        mock_main_window._status_label.setText.assert_called_with(
            "Reword failed - use Interactive Rebase"
        )
