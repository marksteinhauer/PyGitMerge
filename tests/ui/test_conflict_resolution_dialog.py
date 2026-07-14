"""
Tests for ConflictResolutionDialog.

Tests cover:
- File saving produces correct content (not diff output)
- Content is read from disk correctly
- Merge editor is opened with correct content
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QApplication, QDialog

# Skip entire module if PyQt6.Qsci is not available (optional dependency)
pytest.importorskip("PyQt6.Qsci", reason="PyQt6.Qsci (QScintilla) not installed")

from pygitmerge.ui.conflict_resolution_dialog import ConflictResolutionDialog  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


class TestConflictResolutionDialogSaveFlow:
    """Tests for the save flow to ensure correct content is written."""

    def test_save_writes_middle_panel_content(self, qapp, tmp_path):
        """Test that save writes the middle panel content, not diff output."""
        # Create a conflict file
        conflict_file = tmp_path / "test.py"
        conflict_content = """def hello():
<<<<<<< HEAD
    print("hello from main")
=======
    print("hello from feature")
>>>>>>> feature
"""
        conflict_file.write_text(conflict_content, encoding="utf-8")

        # Mock GitWrapper
        mock_git_wrapper = MagicMock()
        mock_git_wrapper._repo_path = tmp_path
        mock_git_wrapper.get_conflict_content.return_value = None

        # Create dialog
        dialog = ConflictResolutionDialog(
            git_wrapper=mock_git_wrapper, file_path=Path("test.py"), parent=None
        )

        # Patch MergeEditorDialog to simulate user accepting with resolved content
        with patch("pygitmerge.ui.conflict_resolution_dialog.MergeEditorDialog") as MockDialog:
            mock_editor = MagicMock()
            mock_editor.exec.return_value = QDialog.DialogCode.Accepted
            mock_editor.get_result_text.return_value = (
                'def hello():\n    print("resolved content")\n'
            )
            mock_editor.should_stage_after_save.return_value = False
            MockDialog.return_value = mock_editor

            # Execute dialog
            dialog.exec()

        # Verify file was written with resolved content
        saved_content = conflict_file.read_text(encoding="utf-8")
        assert saved_content == 'def hello():\n    print("resolved content")\n'
        assert "diff --git" not in saved_content
        assert "<<<<<<" not in saved_content

    def test_save_does_not_write_diff_format(self, qapp, tmp_path):
        """Test that save never writes diff format to file."""
        # Create a conflict file
        conflict_file = tmp_path / "app.py"
        conflict_content = """<<<<<<< HEAD
line1
=======
line2
>>>>>>> branch
"""
        conflict_file.write_text(conflict_content, encoding="utf-8")

        # Mock GitWrapper
        mock_git_wrapper = MagicMock()
        mock_git_wrapper._repo_path = tmp_path
        mock_git_wrapper.get_conflict_content.return_value = None

        dialog = ConflictResolutionDialog(
            git_wrapper=mock_git_wrapper, file_path=Path("app.py"), parent=None
        )

        # Simulate editor returning clean content (what user resolved to)
        with patch("pygitmerge.ui.conflict_resolution_dialog.MergeEditorDialog") as MockDialog:
            mock_editor = MagicMock()
            mock_editor.exec.return_value = QDialog.DialogCode.Accepted
            mock_editor.get_result_text.return_value = "line1\nline2\n"
            mock_editor.should_stage_after_save.return_value = False
            MockDialog.return_value = mock_editor

            dialog.exec()

        saved_content = conflict_file.read_text(encoding="utf-8")

        # Verify no diff format markers
        assert "diff --git" not in saved_content
        assert "+++ " not in saved_content
        assert "--- " not in saved_content
        assert "@@ " not in saved_content

        # Verify actual content
        assert saved_content == "line1\nline2\n"

    def test_cancelled_dialog_does_not_modify_file(self, qapp, tmp_path):
        """Test that cancelling the dialog leaves file unchanged."""
        # Create a conflict file
        conflict_file = tmp_path / "test.py"
        original_content = "<<<<<<< HEAD\nfoo\n=======\nbar\n>>>>>>> branch\n"
        conflict_file.write_text(original_content, encoding="utf-8")

        # Mock GitWrapper
        mock_git_wrapper = MagicMock()
        mock_git_wrapper._repo_path = tmp_path
        mock_git_wrapper.get_conflict_content.return_value = None

        dialog = ConflictResolutionDialog(
            git_wrapper=mock_git_wrapper, file_path=Path("test.py"), parent=None
        )

        # Simulate user cancelling
        with patch("pygitmerge.ui.conflict_resolution_dialog.MergeEditorDialog") as MockDialog:
            mock_editor = MagicMock()
            mock_editor.exec.return_value = QDialog.DialogCode.Rejected
            MockDialog.return_value = mock_editor

            dialog.exec()

        # File should be unchanged
        saved_content = conflict_file.read_text(encoding="utf-8")
        assert saved_content == original_content

    def test_reads_file_content_not_diff(self, qapp, tmp_path):
        """Test that dialog reads actual file content, not diff output."""
        # Create a simple conflict file
        conflict_file = tmp_path / "test.py"
        conflict_content = "<<<<<<< HEAD\ncurrent\n=======\nincoming\n>>>>>>> branch\n"
        conflict_file.write_text(conflict_content, encoding="utf-8")

        # Mock GitWrapper
        mock_git_wrapper = MagicMock()
        mock_git_wrapper._repo_path = tmp_path
        mock_git_wrapper.get_conflict_content.return_value = None

        dialog = ConflictResolutionDialog(
            git_wrapper=mock_git_wrapper, file_path=Path("test.py"), parent=None
        )

        # Capture what content is passed to MergeEditorDialog
        with patch("pygitmerge.ui.conflict_resolution_dialog.MergeEditorDialog") as MockDialog:
            mock_editor = MagicMock()
            mock_editor.exec.return_value = QDialog.DialogCode.Rejected
            MockDialog.return_value = mock_editor

            dialog.exec()

            # Verify load_conflict_file was called with actual content
            mock_editor.load_conflict_file.assert_called_once()
            call_args = mock_editor.load_conflict_file.call_args
            loaded_content = call_args[0][0]  # First positional argument

            # Should be the conflict content from the file
            assert "<<<<<<< HEAD" in loaded_content
            assert "current" in loaded_content
            assert "incoming" in loaded_content

            # Should NOT be diff format
            assert "diff --git" not in loaded_content
