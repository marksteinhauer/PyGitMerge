"""
Unit tests for ViewCompareController.

Tests file viewing, comparison, and diff operations.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QDialog, QMessageBox

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.view_compare_controller import (
        ViewCompareController,
    )


class TestViewCompareControllerInit:
    """Tests for ViewCompareController initialization."""

    def test_init_stores_window_reference(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Controller should store reference to window."""
        assert view_compare_controller._window is mock_main_window


# =========================================================================
# Commit Comparisons
# =========================================================================


class TestOnCompareCommits:
    """Tests for on_compare_commits method."""

    def test_compare_commits_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_compare_commits("abc123", "def456")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.commit_compare_dialog.CommitCompareDialog")
    def test_compare_commits_opens_dialog(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should open commit compare dialog."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_compare_commits("abc123", "def456")

        mock_dialog_class.assert_called_once()
        mock_dialog.view_file_diff_requested.connect.assert_called_once()
        mock_dialog.exec.assert_called_once()

    @patch("pygitmerge.ui.commit_compare_dialog.CommitCompareDialog")
    def test_compare_commits_handles_exception(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should handle exceptions gracefully."""
        mock_dialog_class.side_effect = Exception("Dialog error")

        view_compare_controller.on_compare_commits("abc123", "def456")

        mock_main_window._logger.exception.assert_called_once()


class TestOnViewFileDiffBetweenCommits:
    """Tests for on_view_file_diff_between_commits method."""

    def test_view_diff_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_view_file_diff_between_commits("test.py", "abc123", "def456")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_view_diff_opens_dialog(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should open unified diff dialog."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_view_file_diff_between_commits("test.py", "abc123", "def456")

        mock_dialog_class.assert_called_once()
        mock_dialog.exec.assert_called_once()


class TestOnCompareBranches:
    """Tests for on_compare_branches method."""

    def test_compare_branches_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_compare_branches()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.branch_compare_dialog.BranchCompareDialog")
    def test_compare_branches_opens_dialog(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should open branch compare dialog."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = 0  # Cancelled
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_compare_branches()

        mock_dialog_class.assert_called_once()
        mock_dialog.exec.assert_called_once()

    @patch("pygitmerge.ui.branch_compare_dialog.BranchCompareDialog")
    def test_compare_branches_triggers_merge(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should trigger merge when dialog accepted."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_dialog.DialogCode = QDialog.DialogCode  # Set the dialog's DialogCode attribute
        mock_dialog.get_compare_branch.return_value = "feature"
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_compare_branches()

        mock_main_window._merge_rebase_controller.on_merge_branch.assert_called_once_with("feature")


# =========================================================================
# Commit File Viewing
# =========================================================================


class TestOnViewCommitFile:
    """Tests for on_view_commit_file method."""

    def test_view_commit_file_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_view_commit_file("test.py", "M", "abc123")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_view_commit_file_added(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should show empty left side for added files."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_view_commit_file("test.py", "A", "abc123")

        call_kwargs = mock_dialog_class.call_args[1]
        assert call_kwargs["left_content"] == ""
        assert call_kwargs["left_label"] == "(none)"

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_view_commit_file_deleted(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should show empty right side for deleted files."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_view_commit_file("test.py", "D", "abc123")

        call_kwargs = mock_dialog_class.call_args[1]
        assert call_kwargs["right_content"] == ""
        assert call_kwargs["right_label"] == "(deleted)"

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_view_commit_file_modified(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should show before/after for modified files."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_view_commit_file("test.py", "M", "abc123")

        mock_dialog_class.assert_called_once()
        mock_dialog.exec.assert_called_once()


# =========================================================================
# Working Directory Comparisons
# =========================================================================


class TestOnViewFileComparison:
    """Tests for on_view_file_comparison method."""

    def test_view_file_comparison_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_view_file_comparison(Path("test.py"), "M")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_view_file_comparison_added(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should show empty left for added files."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_view_file_comparison(Path("test.py"), "A")

        call_kwargs = mock_dialog_class.call_args[1]
        assert call_kwargs["left_content"] == ""
        assert call_kwargs["left_label"] == "(not in HEAD)"

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_view_file_comparison_deleted(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should show empty right for deleted files."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_view_file_comparison(Path("test.py"), "D")

        call_kwargs = mock_dialog_class.call_args[1]
        assert call_kwargs["right_content"] == ""
        assert call_kwargs["right_label"] == "(deleted)"


class TestOnCompareFile:
    """Tests for on_compare_file method."""

    def test_compare_file_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_compare_file(Path("test.py"), "HEAD", "WORKDIR")

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_compare_file_head_to_workdir(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should compare HEAD to working directory."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_compare_file(Path("test.py"), "HEAD", "WORKDIR")

        mock_dialog_class.assert_called_once()
        mock_dialog.exec.assert_called_once()


class TestGetFileContentByRef:
    """Tests for _get_file_content_by_ref method."""

    def test_get_content_head(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should get content from HEAD."""
        mock_main_window._git_wrapper.get_file_content_at_head.return_value = "head content"

        content, label = view_compare_controller._get_file_content_by_ref(Path("test.py"), "HEAD")

        assert content == "head content"
        assert label == "HEAD"

    def test_get_content_staged(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should get content from staging area."""
        mock_main_window._git_wrapper.get_file_content_staged.return_value = "staged content"

        content, label = view_compare_controller._get_file_content_by_ref(Path("test.py"), "STAGED")

        assert content == "staged content"
        assert label == "Staged"

    def test_get_content_workdir(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should get content from working directory."""
        mock_main_window._git_wrapper.get_file_content_working.return_value = "working content"

        content, label = view_compare_controller._get_file_content_by_ref(
            Path("test.py"), "WORKDIR"
        )

        assert content == "working content"
        assert label == "Working Directory"


class TestOnCompareFileWithHead:
    """Tests for on_compare_file_with_head method."""

    def test_compare_with_head_delegates(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should delegate to on_compare_file."""
        with patch.object(view_compare_controller, "on_compare_file") as mock_compare:
            view_compare_controller.on_compare_file_with_head(Path("test.py"))
            mock_compare.assert_called_once_with(Path("test.py"), "HEAD", "WORKDIR")


class TestOnViewFileHistory:
    """Tests for on_view_file_history method."""

    def test_view_history_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_view_file_history(Path("test.py"))

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.file_history_dialog.FileHistoryDialog")
    def test_view_history_opens_dialog(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should open file history dialog."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog
        mock_main_window._git_wrapper.repo_path = temp_dir

        view_compare_controller.on_view_file_history(Path("test.py"))

        mock_dialog_class.assert_called_once()
        mock_dialog.file_restored.connect.assert_called_once()
        mock_dialog.exec.assert_called_once()


# =========================================================================
# Tools Menu - Compare/Merge Files
# =========================================================================


class TestOnCompareFiles:
    """Tests for on_compare_files method."""

    def test_compare_files_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_compare_files()

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.file_compare_dialog.FileCompareDialog")
    def test_compare_files_dialog_cancelled(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should not compare if dialog cancelled."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = False
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_compare_files()

        # _show_file_comparison not called
        mock_dialog.get_file_paths.assert_not_called()


class TestOnCompareTwoFiles:
    """Tests for on_compare_two_files method."""

    def test_compare_two_files_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_compare_two_files(Path("file1.py"), Path("file2.py"))

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()

    @patch("pygitmerge.ui.file_compare_dialog.FileCompareDialog")
    def test_compare_two_files_prefills_paths(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should prefill both file paths."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = False
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_compare_two_files(Path("file1.py"), Path("file2.py"))

        call_kwargs = mock_dialog_class.call_args[1]
        assert call_kwargs["left_file"] == Path("file1.py")
        assert call_kwargs["right_file"] == Path("file2.py")


class TestOnCompareWithFile:
    """Tests for on_compare_with_file method."""

    def test_compare_with_file_no_git_wrapper(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should return early if no git wrapper."""
        mock_main_window._git_wrapper = None

        view_compare_controller.on_compare_with_file(Path("test.py"))

        # Guard clause: returns early when _git_wrapper is None
        mock_main_window._logger.exception.assert_not_called()


class TestOnCompareDirectories:
    """Tests for on_compare_directories method."""

    @patch("pygitmerge.ui.directory_compare_dialog.DirectoryCompareDialog")
    def test_compare_directories_opens_dialog(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should open directory compare dialog."""
        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_compare_directories()

        mock_dialog_class.assert_called_once()
        mock_dialog.exec.assert_called_once()


# =========================================================================
# File Merge Operations
# =========================================================================


class TestOnMergeFiles:
    """Tests for on_merge_files method."""

    @patch("pygitmerge.ui.file_merge_dialog.FileMergeDialog")
    def test_merge_files_dialog_cancelled(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should not merge if dialog cancelled."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = 0  # Rejected
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_merge_files()

        # _open_merge_editor not called
        mock_dialog.get_file_paths.assert_not_called()

    @patch("pygitmerge.ui.merge_result_dialog.MergeResultDialog")
    @patch("pygitmerge.ui.merge_editor.MergeEditorDialog")
    @patch("pygitmerge.ui.file_merge_dialog.FileMergeDialog")
    def test_merge_files_success(
        self,
        mock_file_dialog_class: MagicMock,
        mock_editor_class: MagicMock,
        mock_result_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should open merge editor and result dialog."""
        # Setup file dialog
        mock_file_dialog = MagicMock()
        mock_file_dialog.exec.return_value = QDialog.DialogCode.Accepted
        mock_file_dialog.get_file_paths.return_value = (
            temp_dir / "left.py",
            temp_dir / "right.py",
            None,
        )
        mock_file_dialog_class.return_value = mock_file_dialog

        # Setup merge editor
        mock_editor = MagicMock()
        mock_editor.exec.return_value = QDialog.DialogCode.Accepted
        mock_editor.get_result_text.return_value = "merged content"
        mock_editor_class.return_value = mock_editor

        # Setup result dialog
        mock_result = MagicMock()
        mock_result_class.return_value = mock_result

        view_compare_controller.on_merge_files()

        mock_editor.load_from_files.assert_called_once()
        mock_result_class.assert_called_once()
        mock_result.exec.assert_called_once()


class TestOnMergeWithFile:
    """Tests for on_merge_with_file method."""

    @patch("pygitmerge.ui.file_merge_dialog.FileMergeDialog")
    def test_merge_with_file_prefills_path(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
    ):
        """Should prefill left file path."""
        mock_dialog = MagicMock()
        mock_dialog.exec.return_value = 0  # Cancelled
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller.on_merge_with_file(Path("test.py"))

        call_kwargs = mock_dialog_class.call_args[1]
        assert call_kwargs["left_file"] == Path("test.py")


class TestOnMergeTwoFiles:
    """Tests for on_merge_two_files method."""

    def test_merge_two_files_opens_editor(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should open merge editor directly."""
        with patch.object(view_compare_controller, "_open_merge_editor") as mock_open:
            view_compare_controller.on_merge_two_files(Path("file1.py"), Path("file2.py"))
            mock_open.assert_called_once()


class TestShowFileComparison:
    """Tests for _show_file_comparison method."""

    def test_show_comparison_file_not_found(
        self,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should show warning if file not found."""
        view_compare_controller._show_file_comparison(
            temp_dir / "nonexistent.py",
            temp_dir / "also_nonexistent.py",
            {},
        )

        # Files don't exist — QMessageBox.warning shown
        QMessageBox.warning.assert_called()

    @patch("pygitmerge.ui.unified_diff_dialog.UnifiedDiffDialog")
    def test_show_comparison_success(
        self,
        mock_dialog_class: MagicMock,
        view_compare_controller: ViewCompareController,
        mock_main_window: MagicMock,
        temp_dir: Path,
    ):
        """Should open diff dialog with file contents."""
        # Create test files
        left_file = temp_dir / "left.py"
        right_file = temp_dir / "right.py"
        left_file.write_text("left content")
        right_file.write_text("right content")

        mock_dialog = MagicMock()
        mock_dialog_class.return_value = mock_dialog

        view_compare_controller._show_file_comparison(left_file, right_file, {})

        mock_dialog_class.assert_called_once()
        call_kwargs = mock_dialog_class.call_args[1]
        assert call_kwargs["left_content"] == "left content"
        assert call_kwargs["right_content"] == "right content"
