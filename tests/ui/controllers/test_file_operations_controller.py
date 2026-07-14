"""
Unit tests for FileOperationsController.

Tests file staging, unstaging, discarding, stashing, and deletion.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QMessageBox

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.file_operations_controller import (
        FileOperationsController,
    )


class TestFileOperationsControllerInit:
    """Tests for FileOperationsController initialization."""

    def test_init_stores_window_reference(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Controller should store reference to window."""
        assert file_operations_controller._window is mock_main_window


class TestOnStageAll:
    """Tests for on_stage_all method."""

    def test_stage_all_no_git_wrapper(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle missing git wrapper gracefully."""
        mock_main_window._git_wrapper = None

        file_operations_controller.on_stage_all()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._changes_controller.on_stage_all.assert_not_called()

    def test_stage_all_delegates_to_changes_controller(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should delegate to changes controller."""
        file_operations_controller.on_stage_all()

        mock_main_window._changes_controller.on_stage_all.assert_called_once()


class TestOnUnstageAll:
    """Tests for on_unstage_all method."""

    def test_unstage_all_no_git_wrapper(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should handle missing git wrapper gracefully."""
        mock_main_window._git_wrapper = None

        file_operations_controller.on_unstage_all()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._changes_controller.on_unstage_all.assert_not_called()

    def test_unstage_all_delegates_to_changes_controller(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should delegate to changes controller."""
        file_operations_controller.on_unstage_all()

        mock_main_window._changes_controller.on_unstage_all.assert_called_once()


class TestOnStashFile:
    """Tests for on_stash_file method."""

    def test_stash_file_no_git_wrapper(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        file_operations_controller.on_stash_file(Path("test.py"))

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._changes_view.refresh.assert_not_called()

    @patch("PyQt6.QtWidgets.QInputDialog")
    def test_stash_file_user_cancels(
        self,
        mock_input_dialog: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should not stash if user cancels dialog."""
        mock_input_dialog.getText.return_value = ("", False)

        file_operations_controller.on_stash_file(Path("test.py"))

        # Should have shown dialog but not stashed
        mock_input_dialog.getText.assert_called_once()

    @patch("subprocess.run")
    @patch("PyQt6.QtWidgets.QInputDialog")
    def test_stash_file_success(
        self,
        mock_input_dialog: MagicMock,
        mock_subprocess_run: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should stash file and refresh views on success."""
        mock_input_dialog.getText.return_value = ("WIP: test.py", True)
        mock_subprocess_run.return_value = MagicMock(returncode=0)

        file_operations_controller.on_stash_file(Path("test.py"))

        mock_subprocess_run.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()
        mock_main_window._files_view.refresh.assert_called_once()

    @patch("subprocess.run")
    @patch("PyQt6.QtWidgets.QInputDialog")
    def test_stash_file_nothing_to_stash(
        self,
        mock_input_dialog: MagicMock,
        mock_subprocess_run: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show info dialog if nothing to stash."""
        mock_input_dialog.getText.return_value = ("WIP: test.py", True)
        mock_subprocess_run.return_value = MagicMock(
            returncode=1, stderr="No local changes to save", stdout=""
        )

        file_operations_controller.on_stash_file(Path("test.py"))

        # Should not have refreshed views since nothing was stashed
        mock_main_window._changes_view.refresh.assert_not_called()

    @patch("subprocess.run")
    @patch("PyQt6.QtWidgets.QInputDialog")
    def test_stash_file_error(
        self,
        mock_input_dialog: MagicMock,
        mock_subprocess_run: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show error on stash failure."""
        mock_input_dialog.getText.return_value = ("WIP: test.py", True)
        mock_subprocess_run.return_value = MagicMock(
            returncode=1, stderr="Unknown error", stdout=""
        )

        file_operations_controller.on_stash_file(Path("test.py"))

        # Should not have refreshed views due to error
        mock_main_window._changes_view.refresh.assert_not_called()


class TestOnOpenInEditor:
    """Tests for on_open_in_editor method."""

    def test_open_in_editor_no_git_wrapper(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        file_operations_controller.on_open_in_editor(Path("test.py"))

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._changes_view.refresh.assert_not_called()

    @patch("subprocess.Popen")
    @patch("platform.system")
    def test_open_in_editor_linux(
        self,
        mock_platform_system: MagicMock,
        mock_subprocess_popen: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should use xdg-open on Linux."""
        mock_platform_system.return_value = "Linux"
        test_file = temp_dir / "test.py"
        test_file.write_text("content")

        file_operations_controller.on_open_in_editor(test_file)

        mock_subprocess_popen.assert_called_once()
        call_args = mock_subprocess_popen.call_args[0][0]
        assert call_args[0] == "xdg-open"

    @patch("subprocess.Popen")
    @patch("platform.system")
    def test_open_in_editor_macos(
        self,
        mock_platform_system: MagicMock,
        mock_subprocess_popen: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should use 'open' on macOS."""
        mock_platform_system.return_value = "Darwin"
        test_file = temp_dir / "test.py"
        test_file.write_text("content")

        file_operations_controller.on_open_in_editor(test_file)

        mock_subprocess_popen.assert_called_once()
        call_args = mock_subprocess_popen.call_args[0][0]
        assert call_args[0] == "open"

    def test_open_in_editor_file_not_found(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should show warning if file doesn't exist."""
        file_operations_controller.on_open_in_editor(Path("nonexistent.py"))

        # File doesn't exist — QMessageBox.warning shown instead of opening editor
        QMessageBox.warning.assert_called_once()


class TestOnFileOrFolderCreated:
    """Tests for on_file_or_folder_created method."""

    def test_file_created_refreshes_changes_view(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should refresh changes view."""
        file_operations_controller.on_file_or_folder_created(Path("new_file.py"))

        mock_main_window._changes_view.refresh.assert_called_once()


class TestOnFileSaved:
    """Tests for on_file_saved method."""

    def test_file_saved_refreshes_views(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should refresh both files and changes views."""
        file_operations_controller.on_file_saved(Path("modified.py"))

        mock_main_window._files_view.refresh.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()


class TestOnDiscardChanges:
    """Tests for on_discard_changes method."""

    def test_discard_no_git_wrapper(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        file_operations_controller.on_discard_changes(Path("test.py"))

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._files_view.refresh.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_discard_user_cancels(
        self,
        mock_question: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should not discard if user cancels."""
        file_operations_controller.on_discard_changes(Path("test.py"))

        mock_main_window._git_wrapper.discard_changes.assert_not_called()

    def test_discard_success(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should discard changes and refresh views."""
        # QMessageBox.question is mocked to return Yes

        file_operations_controller.on_discard_changes(Path("test.py"))

        mock_main_window._git_wrapper.discard_changes.assert_called_once_with(Path("test.py"))
        mock_main_window._files_view.refresh.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()

    def test_discard_failure(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should show error on failure."""
        mock_main_window._git_wrapper.discard_changes.side_effect = Exception("Discard failed")

        file_operations_controller.on_discard_changes(Path("test.py"))

        # Error should prevent view refresh
        mock_main_window._files_view.refresh.assert_not_called()


class TestOnDiscardChangesBulk:
    """Tests for on_discard_changes_bulk method."""

    def test_discard_bulk_no_git_wrapper(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        file_operations_controller.on_discard_changes_bulk([Path("test.py")])

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._files_view.refresh.assert_not_called()

    def test_discard_bulk_empty_list(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if empty list."""
        file_operations_controller.on_discard_changes_bulk([])

        mock_main_window._git_wrapper.discard_changes.assert_not_called()

    def test_discard_bulk_all_success(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should discard all files and refresh views."""
        files = [Path("file1.py"), Path("file2.py"), Path("file3.py")]

        file_operations_controller.on_discard_changes_bulk(files)

        assert mock_main_window._git_wrapper.discard_changes.call_count == 3
        mock_main_window._files_view.refresh.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()

    def test_discard_bulk_partial_failure(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should continue on partial failure and show warning."""
        files = [Path("file1.py"), Path("file2.py")]
        mock_main_window._git_wrapper.discard_changes.side_effect = [
            None,  # Success for file1
            Exception("Error"),  # Fail for file2
        ]

        file_operations_controller.on_discard_changes_bulk(files)

        assert mock_main_window._git_wrapper.discard_changes.call_count == 2
        # Views still refreshed
        mock_main_window._files_view.refresh.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()


class TestOnDeleteFile:
    """Tests for on_delete_file method."""

    def test_delete_no_git_wrapper(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        file_operations_controller.on_delete_file(Path("test.py"))

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._files_view.refresh.assert_not_called()

    @patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No)
    def test_delete_user_cancels(
        self,
        mock_question: MagicMock,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
    ):
        """Should not delete if user cancels."""
        file_operations_controller.on_delete_file(Path("test.py"))

        mock_main_window._files_view.refresh.assert_not_called()

    def test_delete_success(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should delete file and refresh views."""
        # Create test file
        test_file = temp_dir / "test.py"
        test_file.write_text("content")

        file_operations_controller.on_delete_file(Path("test.py"))

        mock_main_window._files_view.refresh.assert_called_once()
        mock_main_window._changes_view.refresh.assert_called_once()

    def test_delete_file_not_found(
        self,
        file_operations_controller: FileOperationsController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should show warning if file doesn't exist."""
        file_operations_controller.on_delete_file(Path("nonexistent.py"))

        # Warning dialog shown (mocked)
        mock_main_window._files_view.refresh.assert_not_called()
