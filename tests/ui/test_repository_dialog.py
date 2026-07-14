"""
Tests for RepositoryDialog.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.repository_dialog import RepositoryDialog


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture(autouse=True)
def clear_settings():
    """Clear QSettings before each test."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.clear()
    yield
    settings.clear()


def test_repository_dialog_creation(qapp):
    """Test that RepositoryDialog can be created."""
    dialog = RepositoryDialog()
    assert dialog is not None
    assert dialog.windowTitle() == "Open Git Repository"


def test_dialog_has_browse_button(qapp):
    """Test that dialog has browse button."""
    dialog = RepositoryDialog()
    assert dialog.browse_button is not None
    assert "Browse" in dialog.browse_button.text()


def test_dialog_has_recent_list(qapp):
    """Test that dialog has recent repositories list."""
    dialog = RepositoryDialog()
    assert dialog.recent_list is not None


def test_dialog_has_ok_cancel_buttons(qapp):
    """Test that dialog has OK/Cancel buttons."""
    dialog = RepositoryDialog()
    assert dialog.button_box is not None


def test_browse_opens_file_dialog(qapp):
    """Test that browse button opens file dialog."""
    dialog = RepositoryDialog()

    with patch('PyQt6.QtWidgets.QFileDialog.getExistingDirectory') as mock_dialog:
        # Return empty string to simulate user cancelling dialog
        mock_dialog.return_value = ""
        dialog._on_browse()
        mock_dialog.assert_called_once()


def test_selected_path_validation(qapp, mock_repo: Path):
    """Test that selected path is validated as Git repo."""
    dialog = RepositoryDialog()

    # Valid repo
    result = dialog._validate_repository(mock_repo)
    assert result is True

    # Invalid repo
    result = dialog._validate_repository(Path("/nonexistent"))
    assert result is False


def test_get_selected_path(qapp, mock_repo: Path):
    """Test getting selected repository path."""
    dialog = RepositoryDialog()

    with patch('PyQt6.QtWidgets.QFileDialog.getExistingDirectory') as mock_dialog:
        mock_dialog.return_value = str(mock_repo)
        dialog._on_browse()

        path = dialog.get_selected_path()
        assert path == mock_repo


def test_recent_repositories_saved(qapp, mock_repo: Path):
    """Test that recent repositories are saved to QSettings."""
    dialog = RepositoryDialog()

    with patch('PyQt6.QtWidgets.QFileDialog.getExistingDirectory') as mock_dialog:
        mock_dialog.return_value = str(mock_repo)
        dialog._on_browse()
        dialog._on_accept()  # Call _on_accept instead of accept

    settings = QSettings("PyGitMerge", "PyGitMerge")
    recent = settings.value("repository/recent", [])
    assert str(mock_repo) in recent


def test_recent_repositories_loaded(qapp, mock_repo: Path):
    """Test that recent repositories are loaded from QSettings."""
    # Save a recent repo
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("repository/recent", [str(mock_repo)])

    # Create dialog
    dialog = RepositoryDialog()

    # Recent list should show the repo
    assert dialog.recent_list.count() > 0


def test_recent_repositories_limit(qapp, tmp_path: Path):
    """Test that recent repositories list is limited to 10 items."""
    # Create 15 fake repos
    repos = [str(tmp_path / f"repo{i}") for i in range(15)]

    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("repository/recent", repos)

    # Create dialog
    dialog = RepositoryDialog()

    # Should only show 10 items
    assert dialog.recent_list.count() <= 10


def test_double_click_recent_repo(qapp, mock_repo: Path):
    """Test that double-clicking recent repo selects it."""
    # Save a recent repo
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("repository/recent", [str(mock_repo)])

    # Create dialog
    dialog = RepositoryDialog()

    # Simulate double-click on first item
    item = dialog.recent_list.item(0)
    dialog._on_recent_double_clicked(item)

    # Dialog should accept
    assert dialog.result() == dialog.DialogCode.Accepted
    assert dialog.get_selected_path() == mock_repo


def test_invalid_repository_shows_error(qapp, tmp_path: Path):
    """Test that selecting invalid repository shows error."""
    dialog = RepositoryDialog()

    invalid_path = tmp_path / "not_a_repo"
    invalid_path.mkdir()

    with patch('PyQt6.QtWidgets.QFileDialog.getExistingDirectory') as mock_dialog:
        mock_dialog.return_value = str(invalid_path)
        with patch('PyQt6.QtWidgets.QMessageBox.warning') as mock_warning:
            dialog._on_browse()
            mock_warning.assert_called_once()


def test_ok_button_disabled_without_selection(qapp):
    """Test that OK button is disabled without valid selection."""
    dialog = RepositoryDialog()

    ok_button = dialog.button_box.button(dialog.button_box.StandardButton.Ok)
    assert not ok_button.isEnabled()


def test_ok_button_enabled_with_selection(qapp, mock_repo: Path):
    """Test that OK button is enabled with valid selection."""
    dialog = RepositoryDialog()

    with patch('PyQt6.QtWidgets.QFileDialog.getExistingDirectory') as mock_dialog:
        mock_dialog.return_value = str(mock_repo)
        dialog._on_browse()

    ok_button = dialog.button_box.button(dialog.button_box.StandardButton.Ok)
    assert ok_button.isEnabled()
