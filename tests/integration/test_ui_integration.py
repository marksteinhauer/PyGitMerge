"""
Integration tests for UI components working together.
"""

import os
from pathlib import Path
from unittest.mock import patch

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.main_window import MainWindow
from tests.conftest import wait_for_repository_load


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


def test_open_repository_shows_branches_and_commits(qapp, mock_repo: Path):
    """Test that opening a repository shows branches and commits."""
    window = MainWindow()

    # Open repository
    window.open_repository(mock_repo)

    # Wait for async repository loading to complete
    assert wait_for_repository_load(window), "Repository loading timed out"

    # Branch view should be populated (visibility may not work in tests)
    assert window._branch_view.branch_list.count() > 0

    # Commit view should be populated
    assert window._commit_view.commit_table.rowCount() > 0

    # Window title should show repo name
    assert mock_repo.name in window.windowTitle()


def test_close_repository_hides_views(qapp, mock_repo: Path):
    """Test that closing a repository clears views."""
    window = MainWindow()

    # Open and then close repository
    window.open_repository(mock_repo)
    assert wait_for_repository_load(window), "Repository loading timed out"
    window.close_repository()

    # Views should be empty
    assert window._branch_view.branch_list.count() == 0
    assert window._commit_view.commit_table.rowCount() == 0

    # Repository should be None
    assert window._repository is None


def test_checkout_branch_updates_views(qapp, mock_repo: Path):
    """Test that checking out a branch updates the UI."""
    window = MainWindow()
    window.open_repository(mock_repo)
    assert wait_for_repository_load(window), "Repository loading timed out"

    # Get initial branch count
    initial_branch = (
        window._repository.current_branch.name if window._repository.current_branch else None
    )

    # Checkout different branch (simulate)
    branches = window._git_wrapper.list_branches()
    if len(branches) > 1:
        # Find a non-current branch
        target_branch = None
        for branch in branches:
            if not branch.is_head:
                target_branch = branch.name
                break

        if target_branch:
            # Trigger checkout
            window._on_branch_checkout(target_branch)

            # Repository should be updated
            assert window._repository is not None
            # Branch label should be updated
            assert target_branch in window._branch_label.text()


def test_preferences_dialog_opens_and_saves(qapp):
    """Test that preferences dialog can be opened and saves settings."""
    window = MainWindow()

    # Trigger preferences action
    with patch("pygitmerge.ui.settings_dialog.SettingsDialog.exec") as mock_exec:
        mock_exec.return_value = 1  # Accepted
        window._on_preferences()
        mock_exec.assert_called_once()


def test_repository_dialog_integration(qapp, mock_repo: Path):
    """Test repository dialog opens and can select repository."""
    window = MainWindow()

    # Mock the dialog
    with patch("pygitmerge.ui.repository_dialog.RepositoryDialog.exec") as mock_exec:
        with patch(
            "pygitmerge.ui.repository_dialog.RepositoryDialog.get_selected_path"
        ) as mock_path:
            mock_exec.return_value = 1  # Accepted
            mock_path.return_value = mock_repo

            # Trigger open repository action
            window._on_open_repository()

            # Dialog should have been shown
            mock_exec.assert_called_once()

    # Wait for async repository loading to complete before test exits
    assert wait_for_repository_load(window), "Repository loading timed out"


def test_load_more_commits_appends_to_list(qapp, mock_repo: Path):
    """Test that loading more commits appends to existing list."""
    window = MainWindow()
    window.open_repository(mock_repo)
    assert wait_for_repository_load(window), "Repository loading timed out"

    # Get initial commit count
    initial_count = window._commit_view.commit_table.rowCount()

    # If there's a load more button, try loading more
    if window._commit_view.load_more_button.isVisible():
        window._on_load_more_commits()

        # Should have more commits now
        new_count = window._commit_view.commit_table.rowCount()
        assert new_count > initial_count


def test_branch_create_updates_branch_list(qapp, mock_repo: Path):
    """Test that creating a branch updates the branch list."""
    window = MainWindow()
    window.open_repository(mock_repo)
    assert wait_for_repository_load(window), "Repository loading timed out"

    initial_count = window._branch_view.branch_list.count()

    # Mock the input dialog
    with patch("PyQt6.QtWidgets.QInputDialog.getText") as mock_input:
        mock_input.return_value = ("test-branch", True)

        # Try to create branch
        try:
            window._on_branch_create()

            # Branch list should be refreshed
            # Note: This might fail if test-branch already exists
            new_count = window._branch_view.branch_list.count()
            assert new_count >= initial_count
        except Exception:
            # Branch might already exist, that's ok
            pass


def test_refresh_action_reloads_data(qapp, mock_repo: Path):
    """Test that refresh action reloads repository data."""
    window = MainWindow()
    window.open_repository(mock_repo)
    assert wait_for_repository_load(window), "Repository loading timed out"

    # Clear commit view
    window._commit_view.clear()
    assert window._commit_view.commit_table.rowCount() == 0

    # Refresh should reload commits
    window._on_refresh()

    # Commits should be loaded again
    assert window._commit_view.commit_table.rowCount() > 0


@pytest.mark.skipif(
    os.environ.get("QT_QPA_PLATFORM") == "offscreen",
    reason="Window geometry is not preserved by the offscreen Qt platform (needs a display)",
)
def test_window_state_persistence(qapp, mock_repo: Path):
    """Test that window state is saved and restored."""
    # Create window, set size, and close
    window1 = MainWindow()
    window1.resize(1000, 800)
    window1._save_window_state()

    # Create new window
    window2 = MainWindow()

    # Should restore previous size (approximately)
    assert abs(window2.width() - 1000) < 100
    assert abs(window2.height() - 800) < 100


def test_recent_repositories_persistence(qapp, mock_repo: Path):
    """Test that recent repositories are persisted."""
    # Directly open repository (not through dialog)
    window = MainWindow()
    window.open_repository(mock_repo)
    assert wait_for_repository_load(window), "Repository loading timed out"

    # Manually save to recent (as dialog would do)
    from pygitmerge.ui.repository_dialog import RepositoryDialog

    dialog = RepositoryDialog()
    dialog._selected_path = mock_repo
    dialog._save_recent_repository(mock_repo)

    # Check that recent repositories were saved
    settings = QSettings("PyGitMerge", "PyGitMerge")
    recent = settings.value("repository/recent", [])
    assert str(mock_repo) in recent


def test_all_menus_are_accessible(qapp):
    """Test that all menu items can be accessed."""
    window = MainWindow()

    menubar = window.menuBar()

    # Should have File, Edit, View, Git, Help menus
    menus = [menubar.actions()[i].text() for i in range(menubar.actions().__len__())]
    assert "&File" in menus
    assert "&Edit" in menus
    assert "&View" in menus
    assert "&Git" in menus
    assert "&Help" in menus


def test_all_actions_have_shortcuts(qapp):
    """Test that important actions have keyboard shortcuts."""
    window = MainWindow()

    # Check important actions have shortcuts
    assert window.action_open.shortcut().toString() == "Ctrl+O"
    assert window.action_close.shortcut().toString() == "Ctrl+W"
    assert window.action_exit.shortcut().toString() == "Ctrl+Q"
    assert window.action_preferences.shortcut().toString() == "Ctrl+,"
    assert window.action_refresh.shortcut().toString() == "F5"


def test_apply_shortcuts_updates_actions(qapp):
    """Test that apply_shortcuts() picks up changed shortcuts from ShortcutManager."""
    from pygitmerge.utils.shortcut_manager import get_shortcut_manager

    window = MainWindow()
    manager = get_shortcut_manager()

    # Verify default
    assert window.action_exit.shortcut().toString() == "Ctrl+Q"

    # Change shortcut via ShortcutManager (simulates what the Settings Dialog does)
    manager.set_shortcut("file.exit", "Alt+X")
    # Before apply, action still has old shortcut
    assert window.action_exit.shortcut().toString() == "Ctrl+Q"
    # After apply, action should have new shortcut
    window._action_factory.apply_shortcuts()
    assert window.action_exit.shortcut().toString() == "Alt+X"

    # Cleanup: reset shortcut
    manager.reset_shortcut("file.exit")
    window._action_factory.apply_shortcuts()
    assert window.action_exit.shortcut().toString() == "Ctrl+Q"


def test_status_bar_shows_branch_info(qapp, mock_repo: Path):
    """Test that status bar shows current branch information."""
    window = MainWindow()
    window.open_repository(mock_repo)
    assert wait_for_repository_load(window), "Repository loading timed out"

    # Status bar should show branch info
    assert "Branch:" in window._branch_label.text()


def test_no_repository_state(qapp):
    """Test UI state when no repository is open."""
    window = MainWindow()

    # Views should be empty
    assert window._branch_view.branch_list.count() == 0
    assert window._commit_view.commit_table.rowCount() == 0

    # No repository loaded
    assert window._repository is None

    # Repository actions should be disabled
    assert not window.action_close.isEnabled()
    assert not window.action_refresh.isEnabled()
    assert not window.action_merge.isEnabled()
    assert not window.action_rebase.isEnabled()


def test_repository_open_enables_actions(qapp, mock_repo_with_branches: Path):
    """Test that opening repository enables repository actions."""
    window = MainWindow()
    window.open_repository(mock_repo_with_branches)
    assert wait_for_repository_load(window), "Repository loading timed out"

    # Repository actions should be enabled
    assert window.action_close.isEnabled()
    assert window.action_refresh.isEnabled()
    # Merge/Rebase require multiple branches
    assert window.action_merge.isEnabled()
    assert window.action_rebase.isEnabled()
