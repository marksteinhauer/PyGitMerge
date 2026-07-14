"""
Unit tests for MergeRebaseController.

Tests merge and rebase operations including initiating, continuing, and aborting.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QMessageBox

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.merge_rebase_controller import (
        MergeRebaseController,
    )


class TestMergeRebaseControllerInit:
    """Tests for MergeRebaseController initialization."""

    def test_init_stores_window_reference(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Controller should store reference to window."""
        assert merge_rebase_controller._window is mock_main_window


# =========================================================================
# Merge Operations
# =========================================================================


class TestOnMerge:
    """Tests for on_merge method."""

    def test_merge_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_merge()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.merge_dialog.MergeDialog")
    @patch("pygitmerge.commands.merge_command.MergeCommand")
    def test_merge_dialog_cancelled(
        self,
        mock_merge_command: MagicMock,
        mock_merge_dialog_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should not merge if dialog cancelled."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = False
        mock_merge_dialog_class.return_value = mock_dialog

        merge_rebase_controller.on_merge()

        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.merge_resolution_window.MergeResolutionWindow")
    @patch("pygitmerge.commands.merge_command.MergeCommand")
    @patch("pygitmerge.ui.merge_dialog.MergeDialog")
    def test_merge_with_conflicts_opens_resolution_window(
        self,
        mock_merge_dialog_class: MagicMock,
        mock_merge_command_class: MagicMock,
        mock_resolution_window_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should open resolution window when conflicts occur."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = True
        mock_dialog.get_merge_result.return_value = MagicMock(has_conflicts=True, success=False)
        mock_merge_dialog_class.return_value = mock_dialog

        mock_resolution_window = MagicMock()
        mock_resolution_window_class.return_value = mock_resolution_window

        merge_rebase_controller.on_merge()

        mock_main_window._on_refresh.assert_called_once()
        mock_resolution_window.show.assert_called_once()

    @patch("pygitmerge.ui.merge_dialog.MergeDialog")
    def test_merge_success_refreshes(
        self,
        mock_merge_dialog_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should refresh views on successful merge."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = True
        mock_dialog.get_merge_result.return_value = MagicMock(has_conflicts=False, success=True)
        mock_merge_dialog_class.return_value = mock_dialog

        merge_rebase_controller.on_merge()

        mock_main_window._on_refresh.assert_called_once()


class TestOnMergeBranch:
    """Tests for on_merge_branch method."""

    def test_merge_branch_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_merge_branch("feature")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    def test_merge_branch_fast_forward(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show fast-forward status."""
        mock_main_window._git_wrapper.merge.return_value = MagicMock(
            is_fast_forward=True, has_conflicts=False
        )

        merge_rebase_controller.on_merge_branch("feature")

        mock_main_window._status_label.setText.assert_called_with("Fast-forward merge: feature")
        mock_main_window._on_refresh.assert_called_once()

    @patch("pygitmerge.ui.merge_resolution_window.MergeResolutionWindow")
    @patch("pygitmerge.commands.merge_command.MergeCommand")
    def test_merge_branch_with_conflicts(
        self,
        mock_merge_command_class: MagicMock,
        mock_resolution_window_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should open resolution window on conflicts."""
        mock_main_window._git_wrapper.merge.return_value = MagicMock(
            is_fast_forward=False, has_conflicts=True
        )

        mock_resolution_window = MagicMock()
        mock_resolution_window_class.return_value = mock_resolution_window

        merge_rebase_controller.on_merge_branch("feature")

        mock_resolution_window.show.assert_called_once()

    def test_merge_branch_success(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show success status."""
        mock_main_window._git_wrapper.merge.return_value = MagicMock(
            is_fast_forward=False, has_conflicts=False
        )

        merge_rebase_controller.on_merge_branch("feature")

        mock_main_window._status_label.setText.assert_called_with("Merged: feature")

    def test_merge_branch_failure(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show error on merge failure."""
        mock_main_window._git_wrapper.merge.side_effect = Exception("Merge error")

        merge_rebase_controller.on_merge_branch("feature")

        mock_main_window._on_refresh.assert_called_once()


class TestOnMergeCompleted:
    """Tests for on_merge_completed method."""

    def test_merge_completed_updates_status(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should update status and refresh."""
        merge_rebase_controller.on_merge_completed()

        mock_main_window._status_label.setText.assert_called_with("Merge completed")
        mock_main_window._on_refresh.assert_called_once()


class TestOnMergeAborted:
    """Tests for on_merge_aborted method."""

    def test_merge_aborted_updates_status(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should update status and refresh."""
        merge_rebase_controller.on_merge_aborted()

        mock_main_window._status_label.setText.assert_called_with("Merge aborted")
        mock_main_window._on_refresh.assert_called_once()


class TestOnAbortMerge:
    """Tests for on_abort_merge method."""

    def test_abort_merge_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_abort_merge()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    def test_abort_merge_no_merge_in_progress(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show info if no merge in progress."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = False

        merge_rebase_controller.on_abort_merge()

        mock_main_window._git_wrapper.abort_merge.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_abort_merge_user_cancels(
        self,
        mock_question: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should not abort if user cancels."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = True

        merge_rebase_controller.on_abort_merge()

        mock_main_window._git_wrapper.abort_merge.assert_not_called()

    def test_abort_merge_success(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should abort merge and refresh."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = True

        merge_rebase_controller.on_abort_merge()

        mock_main_window._git_wrapper.abort_merge.assert_called_once()
        mock_main_window._status_label.setText.assert_called_with("Merge aborted")
        mock_main_window._on_refresh.assert_called_once()

    def test_abort_merge_failure(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show error on failure."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = True
        mock_main_window._git_wrapper.abort_merge.side_effect = GitOperationError(
            "abort", "Abort failed"
        )

        merge_rebase_controller.on_abort_merge()

        mock_main_window._status_label.setText.assert_called_with("Merge abort failed")


class TestOnContinueMerge:
    """Tests for on_continue_merge method."""

    def test_continue_merge_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_continue_merge()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    def test_continue_merge_no_merge_in_progress(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show info if no merge in progress."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = False

        merge_rebase_controller.on_continue_merge()

        mock_main_window._git_wrapper.complete_merge.assert_not_called()

    @patch("pygitmerge.ui.merge_resolution_window.MergeResolutionWindow")
    @patch("pygitmerge.commands.merge_command.MergeCommand")
    def test_continue_merge_unresolved_conflicts(
        self,
        mock_merge_command_class: MagicMock,
        mock_resolution_window_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should open resolution window even if conflicts remain (window handles resolution)."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = True
        mock_main_window._git_wrapper.get_conflicted_files.return_value = ["file1.py"]

        mock_resolution_window = MagicMock()
        mock_resolution_window_class.return_value = mock_resolution_window

        merge_rebase_controller.on_continue_merge()

        mock_resolution_window.show.assert_called_once()

    @patch("pygitmerge.ui.merge_resolution_window.MergeResolutionWindow")
    @patch("pygitmerge.commands.merge_command.MergeCommand")
    def test_continue_merge_no_staged_changes(
        self,
        mock_merge_command_class: MagicMock,
        mock_resolution_window_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should open resolution window even without staged changes (window handles everything)."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = True
        mock_main_window._git_wrapper.get_conflicted_files.return_value = []
        mock_main_window._git_wrapper.has_staged_changes.return_value = False

        mock_resolution_window = MagicMock()
        mock_resolution_window_class.return_value = mock_resolution_window

        merge_rebase_controller.on_continue_merge()

        mock_resolution_window.show.assert_called_once()

    @patch("pygitmerge.ui.merge_resolution_window.MergeResolutionWindow")
    @patch("pygitmerge.commands.merge_command.MergeCommand")
    def test_continue_merge_success(
        self,
        mock_merge_command_class: MagicMock,
        mock_resolution_window_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should open resolution window and connect signals."""
        mock_main_window._git_wrapper.is_merge_in_progress.return_value = True

        mock_resolution_window = MagicMock()
        mock_resolution_window_class.return_value = mock_resolution_window

        merge_rebase_controller.on_continue_merge()

        mock_resolution_window.show.assert_called_once()
        mock_resolution_window.merge_completed.connect.assert_called_once()
        mock_resolution_window.merge_aborted.connect.assert_called_once()
        mock_resolution_window.repository_changed.connect.assert_called_once()


# =========================================================================
# Rebase Operations
# =========================================================================


class TestOnRebase:
    """Tests for on_rebase method."""

    def test_rebase_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_rebase()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel)
    def test_rebase_in_progress_user_cancels(
        self,
        mock_question: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should do nothing if user cancels during in-progress rebase."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True

        merge_rebase_controller.on_rebase()

        # No continue or abort called
        mock_main_window._git_wrapper.rebase_continue.assert_not_called()
        mock_main_window._git_wrapper.rebase_abort.assert_not_called()

    def test_rebase_uncommitted_changes(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should warn about uncommitted changes."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = False
        mock_main_window._git_wrapper.get_working_directory_status.return_value = MagicMock(
            has_changes=True
        )

        merge_rebase_controller.on_rebase()

        # Should not start a rebase due to uncommitted changes
        mock_main_window._git_wrapper.rebase.assert_not_called()

    @patch("pygitmerge.ui.rebase_dialog.InteractiveRebaseDialog")
    def test_rebase_opens_dialog(
        self,
        mock_dialog_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should open interactive rebase dialog."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = False
        mock_main_window._git_wrapper.get_working_directory_status.return_value = MagicMock(
            has_changes=False
        )

        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        merge_rebase_controller.on_rebase()

        mock_dialog_class.assert_called_once()
        mock_dialog.rebase_requested.connect.assert_called_once()


class TestOnRebaseOnto:
    """Tests for on_rebase_onto method."""

    def test_rebase_onto_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_rebase_onto("main")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.controllers.merge_rebase_controller.QApplication")
    def test_rebase_onto_success(
        self,
        mock_qapp: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should rebase and refresh on success."""
        mock_main_window._git_wrapper.rebase.return_value = MagicMock(
            completed=True, has_conflicts=False
        )

        merge_rebase_controller.on_rebase_onto("main")

        mock_main_window._git_wrapper.rebase.assert_called_once_with("main")
        mock_main_window._load_branches.assert_called_once()
        mock_main_window._load_commits.assert_called_once()
        mock_main_window._logger.info.assert_called()

    @patch("pygitmerge.ui.controllers.merge_rebase_controller.QApplication")
    def test_rebase_onto_with_conflicts(
        self,
        mock_qapp: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show conflict warning."""
        mock_main_window._git_wrapper.rebase.return_value = MagicMock(
            completed=False, has_conflicts=True, conflicted_files=["file1.py"]
        )

        merge_rebase_controller.on_rebase_onto("main")

        mock_main_window._changes_view.refresh.assert_called_once()
        mock_main_window._logger.warning.assert_called()

    @patch("pygitmerge.ui.controllers.merge_rebase_controller.QApplication")
    def test_rebase_onto_failure(
        self,
        mock_qapp: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show error on failure."""
        mock_main_window._git_wrapper.rebase.return_value = MagicMock(
            completed=False, has_conflicts=False, message="Rebase failed"
        )

        merge_rebase_controller.on_rebase_onto("main")

        mock_main_window._status_label.setText.assert_called_with("Rebase failed")
        mock_main_window._logger.error.assert_called()


class TestOnAbortRebase:
    """Tests for on_abort_rebase method."""

    def test_abort_rebase_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_abort_rebase()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    def test_abort_rebase_no_rebase_in_progress(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show info if no rebase in progress."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = False

        merge_rebase_controller.on_abort_rebase()

        mock_main_window._git_wrapper.rebase_abort.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_abort_rebase_user_cancels(
        self,
        mock_question: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should not abort if user cancels."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True

        merge_rebase_controller.on_abort_rebase()

        mock_main_window._git_wrapper.rebase_abort.assert_not_called()

    def test_abort_rebase_success(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should abort rebase and refresh."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True

        merge_rebase_controller.on_abort_rebase()

        mock_main_window._git_wrapper.rebase_abort.assert_called_once()
        mock_main_window._status_label.setText.assert_called_with("Rebase aborted")

    def test_abort_rebase_failure(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show error on failure."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True
        mock_main_window._git_wrapper.rebase_abort.side_effect = GitOperationError(
            "abort", "Abort failed"
        )

        merge_rebase_controller.on_abort_rebase()

        mock_main_window._status_label.setText.assert_called_with("Rebase abort failed")


class TestOnRebaseSkip:
    """Tests for on_rebase_skip method."""

    def test_rebase_skip_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_rebase_skip()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    def test_rebase_skip_no_rebase_in_progress(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show info if no rebase in progress."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = False

        merge_rebase_controller.on_rebase_skip()

        mock_main_window._git_wrapper.rebase_skip.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_rebase_skip_user_cancels(
        self,
        mock_question: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should not skip if user cancels."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True

        merge_rebase_controller.on_rebase_skip()

        mock_main_window._git_wrapper.rebase_skip.assert_not_called()

    def test_rebase_skip_completed(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should complete rebase after skip."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True
        mock_main_window._git_wrapper.rebase_skip.return_value = MagicMock(
            completed=True, has_conflicts=False
        )

        merge_rebase_controller.on_rebase_skip()

        mock_main_window._status_label.setText.assert_called_with("Rebase completed")
        mock_main_window._on_refresh.assert_called_once()

    def test_rebase_skip_failure(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should show error on failure."""
        mock_main_window._git_wrapper.is_rebase_in_progress.return_value = True
        mock_main_window._git_wrapper.rebase_skip.side_effect = GitOperationError(
            "skip", "Skip failed"
        )

        merge_rebase_controller.on_rebase_skip()

        mock_main_window._status_label.setText.assert_called_with("Rebase skip failed")


class TestOnContinueRebase:
    """Tests for on_continue_rebase method."""

    def test_continue_rebase_delegates(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should delegate to _continue_rebase."""
        with patch.object(merge_rebase_controller, "_continue_rebase") as mock_continue:
            merge_rebase_controller.on_continue_rebase()
            mock_continue.assert_called_once()


class TestOnRebaseInteractive:
    """Tests for on_rebase_interactive method."""

    def test_rebase_interactive_no_git_wrapper(
        self,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        merge_rebase_controller.on_rebase_interactive()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.rebase_dialog.InteractiveRebaseDialog")
    def test_rebase_interactive_opens_dialog(
        self,
        mock_dialog_class: MagicMock,
        merge_rebase_controller: MergeRebaseController,
        mock_main_window: MagicMock,
    ):
        """Should open interactive rebase dialog."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        merge_rebase_controller.on_rebase_interactive()

        mock_dialog_class.assert_called_once()
        mock_dialog.exec.assert_called_once()
        mock_main_window._on_refresh.assert_called_once()
