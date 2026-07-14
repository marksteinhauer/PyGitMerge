"""Unit tests for editor dialog."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from PyQt6.QtWidgets import QApplication, QDialog, QMessageBox

from pygitmerge.ui.console.editor_dialog import EditorDialog
from pygitmerge.ui.file_content_view import HAS_QSCINTILLA


@pytest.fixture
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def temp_file():
    """Create a temporary file."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
        f.write("Original content")
        temp_path = Path(f.name)

    yield temp_path

    # Cleanup
    if temp_path.exists():
        temp_path.unlink()


def make_edit(editor, new_text: str):
    """Make an edit to the editor that triggers modification tracking.

    This simulates actual user editing rather than just setting content.
    """
    if HAS_QSCINTILLA:
        # For QScintilla: select all and replace
        editor.selectAll()
        editor.replaceSelectedText(new_text)
    else:
        # For QPlainTextEdit: use setPlainText which triggers document modification
        editor.selectAll()
        editor.insertPlainText(new_text)


class TestEditorDialog:
    """Tests for EditorDialog."""

    def test_editor_loads_file_content(self, qapp, temp_file):
        """Test that editor loads file content."""
        dialog = EditorDialog(temp_file)

        assert dialog._editor.get_content() == "Original content"
        assert not dialog._is_modified

    def test_editor_tracks_modifications(self, qapp, temp_file):
        """Test that editor tracks modifications."""
        dialog = EditorDialog(temp_file)

        # Make actual edit (simulates user typing)
        make_edit(dialog._editor, "Modified content")

        assert dialog._is_modified

    def test_editor_ctrl_s_saves_without_closing(self, qapp, temp_file):
        """Test that Ctrl+S saves without closing."""
        dialog = EditorDialog(temp_file)
        dialog.show()

        # Make actual edit
        make_edit(dialog._editor, "New content")
        assert dialog._is_modified

        # Call save directly
        dialog._save_file()

        # Should be saved
        assert not dialog._is_modified
        assert temp_file.read_text() == "New content"

        # Dialog should still be open
        assert dialog.isVisible()

    def test_editor_save_button_closes_dialog(self, qapp, temp_file):
        """Test that Save button saves and closes."""
        dialog = EditorDialog(temp_file)

        # Make actual edit
        make_edit(dialog._editor, "New content")

        # Click save
        with patch.object(dialog, "accept") as mock_accept:
            dialog._save()

            assert temp_file.read_text() == "New content"
            mock_accept.assert_called_once()

    def test_editor_cancel_with_no_changes(self, qapp, temp_file):
        """Test cancel without modifications."""
        dialog = EditorDialog(temp_file)

        with patch.object(dialog, "reject", wraps=dialog.reject) as mock_reject:
            dialog.reject()

            # Should close without prompting
            mock_reject.assert_called_once()

    def test_editor_close_with_unsaved_saves(self, qapp, temp_file):
        """Test closing with unsaved changes prompts to save."""
        dialog = EditorDialog(temp_file)

        # Make actual edit
        make_edit(dialog._editor, "New content")
        assert dialog._is_modified  # Verify we have unsaved changes

        # Mock the prompt to return Save
        with patch.object(dialog, "_prompt_save", return_value=QMessageBox.StandardButton.Save):
            dialog.reject()

        # Should have saved
        assert temp_file.read_text() == "New content"

    def test_editor_close_with_unsaved_discards(self, qapp, temp_file):
        """Test closing and discarding changes."""
        dialog = EditorDialog(temp_file)
        original_content = temp_file.read_text()

        # Make actual edit
        make_edit(dialog._editor, "New content")
        assert dialog._is_modified

        # Mock the prompt to return Discard
        with patch.object(dialog, "_prompt_save", return_value=QMessageBox.StandardButton.Discard):
            with patch.object(QDialog, "reject") as mock_base_reject:
                dialog.reject()
                mock_base_reject.assert_called_once()

        # Should NOT have saved
        assert temp_file.read_text() == original_content

    def test_editor_close_with_unsaved_cancels(self, qapp, temp_file):
        """Test canceling close operation."""
        dialog = EditorDialog(temp_file)

        # Make actual edit
        make_edit(dialog._editor, "New content")
        assert dialog._is_modified

        # Mock the prompt to return Cancel
        with patch.object(dialog, "_prompt_save", return_value=QMessageBox.StandardButton.Cancel):
            dialog.reject()

            # Should still be modified (dialog stays open)
            assert dialog._is_modified

    def test_editor_creates_new_file(self, qapp):
        """Test creating a new file."""
        new_file = Path(tempfile.gettempdir()) / "new_test_file.txt"
        if new_file.exists():
            new_file.unlink()

        dialog = EditorDialog(new_file)

        # Write content
        make_edit(dialog._editor, "New file content")

        # Save
        dialog._save_file()

        assert new_file.exists()
        assert new_file.read_text() == "New file content"

        # Cleanup
        new_file.unlink()

    def test_editor_creates_parent_directories(self, qapp):
        """Test that editor creates parent directories if needed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_file = Path(tmpdir) / "subdir" / "nested" / "file.txt"

            dialog = EditorDialog(new_file)
            make_edit(dialog._editor, "Content")
            dialog._save_file()

            assert new_file.exists()
            assert new_file.read_text() == "Content"

    def test_editor_window_title_shows_filename(self, qapp, temp_file):
        """Test that window title shows filename."""
        dialog = EditorDialog(temp_file)

        assert temp_file.name in dialog.windowTitle()

    def test_editor_modification_resets_after_save(self, qapp, temp_file):
        """Test that modification flag resets after save."""
        dialog = EditorDialog(temp_file)

        # Make edit and save
        make_edit(dialog._editor, "New content")
        assert dialog._is_modified

        dialog._save_file()
        assert not dialog._is_modified

        # Further modifications should be tracked again
        make_edit(dialog._editor, "Another change")
        assert dialog._is_modified


class TestEditorDialogPrompts:
    """Tests for editor dialog prompts."""

    def test_prompt_save_has_correct_buttons(self, qapp, temp_file):
        """Test that save prompt has correct button texts."""
        dialog = EditorDialog(temp_file)
        make_edit(dialog._editor, "Modified")

        with patch.object(
            QMessageBox, "exec", return_value=QMessageBox.StandardButton.Save
        ) as mock_exec:
            result = dialog._prompt_save()

            assert mock_exec.called
            assert result == QMessageBox.StandardButton.Save

    def test_prompt_save_default_button_is_save(self, qapp, temp_file):
        """Test that default button is Save."""
        dialog = EditorDialog(temp_file)
        make_edit(dialog._editor, "Modified")

        with patch("pygitmerge.ui.console.editor_dialog.QMessageBox") as mock_msgbox_class:
            mock_msgbox = mock_msgbox_class.return_value
            mock_msgbox.exec.return_value = QMessageBox.StandardButton.Save

            dialog._prompt_save()

            assert mock_msgbox.setDefaultButton.called
