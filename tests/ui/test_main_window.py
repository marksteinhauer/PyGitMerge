"""
Tests for MainWindow.
"""

from pathlib import Path

import pytest
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.main_window import MainWindow


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


def test_main_window_creation(qapp):
    """Test that MainWindow can be created."""
    window = MainWindow()
    assert window is not None
    assert window.windowTitle() == "PyGitMerge"


def test_main_window_size(qapp):
    """Test window default size."""
    window = MainWindow()
    assert window.width() == 1400
    assert window.height() == 900
    assert window.minimumWidth() == 800
    assert window.minimumHeight() == 600


def test_main_window_has_menubar(qapp):
    """Test that MainWindow has a menu bar."""
    window = MainWindow()
    menubar = window.menuBar()
    assert menubar is not None

    # Check for expected menus
    actions = menubar.actions()
    menu_titles = [action.text() for action in actions]

    assert "&File" in menu_titles
    assert "&Edit" in menu_titles
    assert "&View" in menu_titles
    assert "&Git" in menu_titles
    assert "&Help" in menu_titles


def test_main_window_has_toolbar(qapp):
    """Test that MainWindow has a toolbar."""
    window = MainWindow()
    toolbars = window.findChildren(type(window.addToolBar("test")))
    assert len(toolbars) > 0


def test_main_window_has_statusbar(qapp):
    """Test that MainWindow has a status bar."""
    window = MainWindow()
    statusbar = window.statusBar()
    assert statusbar is not None


def test_main_window_no_repository(qapp):
    """Test MainWindow with no repository."""
    window = MainWindow()

    # Actions should be disabled without repository
    assert not window.action_close.isEnabled()
    assert not window.action_refresh.isEnabled()
    assert not window.action_merge.isEnabled()
    assert not window.action_rebase.isEnabled()


def test_main_window_open_repository(qapp, mock_repo_with_branches: Path):
    """Test opening a repository."""
    window = MainWindow()
    window.open_repository(mock_repo_with_branches)

    # Wait for async repository loading to complete
    # Repository loading happens in a background thread
    import time

    for _ in range(50):  # Wait up to 5 seconds
        qapp.processEvents()
        if "test_repo" in window.windowTitle():
            break
        time.sleep(0.1)

    # Window title should update
    assert "test_repo" in window.windowTitle()

    # Actions should be enabled
    assert window.action_close.isEnabled()
    assert window.action_refresh.isEnabled()
    # Merge/Rebase require multiple branches (provided by mock_repo_with_branches)
    assert window.action_merge.isEnabled()
    assert window.action_rebase.isEnabled()


def test_main_window_close_repository(qapp, mock_repo: Path):
    """Test closing a repository."""
    window = MainWindow()
    window.open_repository(mock_repo)
    window.close_repository()

    # Window title should reset
    assert window.windowTitle() == "PyGitMerge"

    # Actions should be disabled
    assert not window.action_close.isEnabled()
    assert not window.action_refresh.isEnabled()
    assert not window.action_merge.isEnabled()
    assert not window.action_rebase.isEnabled()


def test_main_window_with_repo_path(qapp, mock_repo: Path):
    """Test MainWindow with repository path at init."""
    window = MainWindow(repo_path=mock_repo)

    # With deferred init, we need to call initialize_deferred() to load the repo
    window.initialize_deferred()

    # Wait for async repository loading to complete
    import time

    for _ in range(50):  # Wait up to 5 seconds
        qapp.processEvents()
        if "test_repo" in window.windowTitle():
            break
        time.sleep(0.1)

    # Repository should be loaded
    assert "test_repo" in window.windowTitle()
    assert window.action_close.isEnabled()


def test_main_window_actions_exist(qapp):
    """Test that all expected actions exist."""
    window = MainWindow()

    # File actions
    assert hasattr(window, "action_open")
    assert hasattr(window, "action_close")
    assert hasattr(window, "action_exit")

    # Edit actions
    assert hasattr(window, "action_preferences")

    # View actions
    assert hasattr(window, "action_refresh")

    # Git actions
    assert hasattr(window, "action_merge")
    assert hasattr(window, "action_rebase")

    # Help actions
    assert hasattr(window, "action_about")


def test_main_window_shortcuts(qapp):
    """Test keyboard shortcuts."""
    window = MainWindow()

    assert window.action_open.shortcut().toString() == "Ctrl+O"
    assert window.action_close.shortcut().toString() == "Ctrl+W"
    assert window.action_exit.shortcut().toString() == "Ctrl+Q"
    assert window.action_preferences.shortcut().toString() == "Ctrl+,"
    assert window.action_refresh.shortcut().toString() == "F5"


# Tests for Graph Dialog integration


def test_main_window_has_graph_dialog_attribute(qapp):
    """Test that MainWindow has the graph dialog attribute."""
    window = MainWindow()
    # Graph dialog is created lazily, attribute should exist but be None initially
    assert hasattr(window, "_graph_dialog")


def test_main_window_has_commit_view(qapp):
    """Test that MainWindow has the commit view widget."""
    window = MainWindow()
    assert hasattr(window, "_commit_view")
    assert window._commit_view is not None


def test_main_window_tab_widget_has_standard_tabs(qapp):
    """Test that tab widget contains standard tabs (History, Changes, Files)."""
    window = MainWindow()

    # Get tab names
    tab_widget = window._tab_widget
    tab_texts = [tab_widget.tabText(i) for i in range(tab_widget.count())]

    assert "History" in tab_texts
    assert "Changes" in tab_texts
    assert "Files" in tab_texts
    # Graph is now a dialog, not a tab
    assert "Graph" not in tab_texts


def test_main_window_has_show_graph_handler(qapp):
    """Test that MainWindow has show graph handler."""
    window = MainWindow()

    # Verify handler exists
    assert hasattr(window, "_on_show_graph")
    assert callable(window._on_show_graph)


def test_main_window_graph_handlers_exist(qapp):
    """Test that graph signal handlers exist."""
    window = MainWindow()

    assert hasattr(window, "_on_graph_commit_selected")
    assert callable(window._on_graph_commit_selected)
    assert hasattr(window, "_on_graph_commit_double_clicked")
    assert callable(window._on_graph_commit_double_clicked)


def test_main_window_commit_view_has_select_commit(qapp):
    """Test that commit view has select_commit method for graph sync."""
    window = MainWindow()

    assert hasattr(window._commit_view, "select_commit")
    assert callable(window._commit_view.select_commit)
