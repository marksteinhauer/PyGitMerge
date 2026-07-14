"""
Unit tests for BranchController.

Tests branch creation, deletion, renaming, publishing, and upstream management.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QMessageBox

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.branch_controller import BranchController


class TestBranchControllerInit:
    """Tests for BranchController initialization."""

    def test_init_stores_window_reference(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Controller should store reference to window."""
        assert branch_controller._window is mock_main_window


class TestBranchCreate:
    """Tests for on_branch_create method."""

    def test_create_branch_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_branch_create()

        # No operations should be called
        mock_main_window._load_branches.assert_not_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QInputDialog")
    def test_create_branch_user_cancels(
        self,
        mock_input_dialog: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should not create branch if user cancels dialog."""
        mock_input_dialog.getText.return_value = ("", False)

        branch_controller.on_branch_create()

        mock_main_window._git_wrapper.create_branch.assert_not_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QInputDialog")
    def test_create_branch_success(
        self,
        mock_input_dialog: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should create branch and refresh on success."""
        mock_input_dialog.getText.return_value = ("feature-new", True)

        branch_controller.on_branch_create()

        mock_main_window._git_wrapper.create_branch.assert_called_once_with("feature-new")
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._status_label.setText.assert_called_with("Created branch: feature-new")

    @patch("pygitmerge.ui.controllers.branch_controller.QInputDialog")
    def test_create_branch_failure_shows_error(
        self,
        mock_input_dialog: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should show error dialog if branch creation fails."""
        mock_input_dialog.getText.return_value = ("feature-new", True)
        mock_main_window._git_wrapper.create_branch.side_effect = Exception("Branch exists")

        branch_controller.on_branch_create()

        # Branch creation was attempted
        mock_main_window._git_wrapper.create_branch.assert_called_once()
        # But branches not reloaded due to error
        mock_main_window._load_branches.assert_not_called()


class TestBranchDelete:
    """Tests for on_branch_delete method."""

    def test_delete_branch_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_branch_delete("feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_branches.assert_not_called()

    def test_delete_branch_user_confirms(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should delete branch when user confirms."""
        # QMessageBox is already mocked in conftest to return Yes

        branch_controller.on_branch_delete("feature-old")

        mock_main_window._git_wrapper.delete_branch.assert_called_once_with("feature-old")
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._status_label.setText.assert_called_with("Deleted branch: feature-old")

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_delete_branch_user_cancels(
        self,
        mock_question: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should not delete branch when user cancels."""
        branch_controller.on_branch_delete("feature")

        mock_main_window._git_wrapper.delete_branch.assert_not_called()

    def test_delete_branch_failure_shows_error(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should show error if deletion fails."""
        mock_main_window._git_wrapper.delete_branch.side_effect = Exception(
            "Cannot delete current branch"
        )

        branch_controller.on_branch_delete("main")

        # Deletion attempted
        mock_main_window._git_wrapper.delete_branch.assert_called_once()
        # But branches not reloaded due to error
        mock_main_window._load_branches.assert_not_called()


class TestBranchRename:
    """Tests for on_branch_rename method."""

    def test_rename_branch_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_branch_rename("feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_branches.assert_not_called()

    @pytest.mark.skip(reason="Requires complex Qt widget mocking")
    def test_rename_branch_user_cancels(
        self,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should not rename if user cancels dialog."""
        # This test requires mocking Qt widgets created within the method
        pass


class TestBranchCompare:
    """Tests for on_branch_compare method."""

    def test_compare_branch_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_branch_compare("feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_branches.assert_not_called()


class TestBranchMergeSelected:
    """Tests for on_branch_merge_selected method."""

    def test_merge_selected_delegates_to_window(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should delegate merge to window._on_merge_branch."""
        branch_controller.on_branch_merge_selected("feature")

        mock_main_window._on_merge_branch.assert_called_once_with("feature")


class TestBranchFilterChanged:
    """Tests for on_branch_filter_changed method."""

    def test_filter_changed_reloads_commits(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should reload commits when filter changes."""
        branch_controller.on_branch_filter_changed(show_all=True)

        mock_main_window._load_commits.assert_called_once()


class TestBranchSelected:
    """Tests for on_branch_selected method."""

    def test_branch_selected_updates_state(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should update selected branch and reload commits."""
        branch_controller.on_branch_selected("feature-xyz")

        assert mock_main_window._selected_branch == "feature-xyz"
        mock_main_window._load_commits.assert_called_once()
        mock_main_window._status_label.setText.assert_called_with(
            "Showing commits for: feature-xyz"
        )


class TestBranchPublish:
    """Tests for on_branch_publish method."""

    def test_publish_branch_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_branch_publish("feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_branches.assert_not_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QApplication")
    def test_publish_branch_success(
        self,
        mock_qapp: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should publish branch and show success message."""
        branch_controller.on_branch_publish("feature-new")

        mock_main_window._git_wrapper.publish_branch.assert_called_once_with("feature-new")
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QApplication")
    def test_publish_branch_failure(
        self,
        mock_qapp: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should show warning if publish fails."""
        mock_main_window._git_wrapper.publish_branch.side_effect = Exception("No remote")

        branch_controller.on_branch_publish("feature")

        mock_main_window._logger.exception.assert_called()
        mock_main_window._status_label.setText.assert_called_with("Publish failed")


class TestBranchSetUpstream:
    """Tests for on_branch_set_upstream method."""

    def test_set_upstream_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_branch_set_upstream("feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_branches.assert_not_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QApplication")
    def test_set_upstream_success(
        self,
        mock_qapp: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should set upstream and refresh."""
        branch_controller.on_branch_set_upstream("feature")

        mock_main_window._git_wrapper.set_upstream.assert_called_once_with(
            "feature", "origin/feature"
        )
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QApplication")
    def test_set_upstream_failure(
        self,
        mock_qapp: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should show warning if set upstream fails."""
        mock_main_window._git_wrapper.set_upstream.side_effect = Exception("Remote not found")

        branch_controller.on_branch_set_upstream("feature")

        mock_main_window._logger.exception.assert_called()
        mock_main_window._status_label.setText.assert_called_with("Set upstream failed")


class TestBranchUnsetUpstream:
    """Tests for on_branch_unset_upstream method."""

    def test_unset_upstream_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_branch_unset_upstream("feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_branches.assert_not_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QApplication")
    def test_unset_upstream_success(
        self,
        mock_qapp: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should unset upstream and refresh."""
        branch_controller.on_branch_unset_upstream("feature")

        mock_main_window._git_wrapper.unset_upstream.assert_called_once_with("feature")
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch("pygitmerge.ui.controllers.branch_controller.QApplication")
    def test_unset_upstream_failure(
        self,
        mock_qapp: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should show warning if unset upstream fails."""
        mock_main_window._git_wrapper.unset_upstream.side_effect = Exception("No upstream set")

        branch_controller.on_branch_unset_upstream("feature")

        mock_main_window._logger.exception.assert_called()
        mock_main_window._status_label.setText.assert_called_with("Remove upstream failed")


class TestDeleteRemoteBranch:
    """Tests for on_delete_remote_branch method."""

    def test_delete_remote_no_git_wrapper(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        branch_controller.on_delete_remote_branch("origin/feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._load_branches.assert_not_called()

    def test_delete_remote_invalid_name(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should show warning for invalid remote branch name."""
        branch_controller.on_delete_remote_branch("feature")  # Missing remote/

        mock_main_window._git_wrapper.delete_remote_branch.assert_not_called()
        mock_main_window._logger.error.assert_called()

    def test_delete_remote_success(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should delete remote branch and refresh."""
        # QMessageBox.question is mocked to return Yes

        branch_controller.on_delete_remote_branch("origin/feature-old")

        mock_main_window._git_wrapper.delete_remote_branch.assert_called_once_with(
            "feature-old", remote="origin"
        )
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_delete_remote_user_cancels(
        self,
        mock_question: MagicMock,
        branch_controller: BranchController,
        mock_main_window: MagicMock,
    ):
        """Should not delete if user cancels."""
        branch_controller.on_delete_remote_branch("origin/feature")

        mock_main_window._git_wrapper.delete_remote_branch.assert_not_called()

    def test_delete_remote_failure(
        self, branch_controller: BranchController, mock_main_window: MagicMock
    ):
        """Should show warning if deletion fails."""
        from pygitmerge.core.exceptions import GitOperationError

        mock_main_window._git_wrapper.delete_remote_branch.side_effect = GitOperationError(
            "delete", "Access denied"
        )

        branch_controller.on_delete_remote_branch("origin/feature")

        mock_main_window._logger.exception.assert_called()
        mock_main_window._status_label.setText.assert_called_with("Delete remote branch failed")
