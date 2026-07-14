"""
Tests for BranchView widget.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch, Mock

import pytest
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtWidgets import QApplication, QMenu

from pygitmerge.ui.branch_view import BranchView
from pygitmerge.models.repository import Branch, Commit, Author
from datetime import datetime


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def sample_commit():
    """Create a sample commit for testing."""
    author = Author(
        name="Test User",
        email="test@example.com",
        timestamp=datetime.now(),
    )
    return Commit(
        sha="a" * 40,
        author=author,
        committer=author,
        message="Test commit",
        tree_sha="b" * 40,
    )


@pytest.fixture
def sample_branches(sample_commit):
    """Create sample branches for testing."""
    return [
        Branch(
            name="main",
            full_name="refs/heads/main",
            is_head=True,
            is_remote=False,
            commit=sample_commit,
            ahead=0,
            behind=0,
        ),
        Branch(
            name="feature/new-ui",
            full_name="refs/heads/feature/new-ui",
            is_head=False,
            is_remote=False,
            upstream="origin/feature/new-ui",
            commit=sample_commit,
            ahead=2,
            behind=1,
        ),
        Branch(
            name="bugfix/crash",
            full_name="refs/heads/bugfix/crash",
            is_head=False,
            is_remote=False,
            commit=sample_commit,
            ahead=0,
            behind=0,
        ),
    ]


def test_branch_view_creation(qapp):
    """Test that BranchView can be created."""
    view = BranchView()
    assert view is not None


def test_branch_view_has_list_widget(qapp):
    """Test that BranchView has a list widget."""
    view = BranchView()
    assert view.branch_list is not None


def test_branch_view_initially_empty(qapp):
    """Test that BranchView is initially empty."""
    view = BranchView()
    assert view.branch_list.count() == 0


def test_set_branches(qapp, sample_branches):
    """Test setting branches in the view."""
    view = BranchView()
    view.set_branches(sample_branches)

    assert view.branch_list.count() == 3


def test_current_branch_highlighted(qapp, sample_branches):
    """Test that current branch (HEAD) is highlighted."""
    view = BranchView()
    view.set_branches(sample_branches)

    # First item should be main (current branch)
    item = view.branch_list.item(0)
    assert item is not None

    # Check that it's visually distinct (bold font)
    font = item.font()
    assert font.bold()


def test_branch_with_tracking_shows_status(qapp, sample_branches):
    """Test that branches with tracking show ahead/behind status."""
    view = BranchView()
    view.set_branches(sample_branches)

    # Second item should be feature/new-ui with tracking
    item = view.branch_list.item(1)
    text = item.text()

    # Should contain branch name and tracking status
    assert "feature/new-ui" in text
    assert "↑2 ↓1" in text


def test_double_click_triggers_checkout(qapp, sample_branches):
    """Test that double-clicking a branch triggers checkout."""
    view = BranchView()
    view.set_branches(sample_branches)

    checkout_called = False
    checked_out_branch = None

    def mock_checkout(branch_name):
        nonlocal checkout_called, checked_out_branch
        checkout_called = True
        checked_out_branch = branch_name

    view.branch_checkout_requested.connect(mock_checkout)

    # Simulate double-click on second item
    item = view.branch_list.item(1)
    view._on_branch_double_clicked(item)

    assert checkout_called
    assert checked_out_branch == "feature/new-ui"


def test_context_menu_exists(qapp, sample_branches):
    """Test that right-click shows context menu."""
    view = BranchView()
    view.set_branches(sample_branches)

    # Select first item
    view.branch_list.setCurrentRow(0)

    with patch.object(QMenu, "exec") as mock_exec:
        mock_exec.return_value = None
        view._context_menu_builder.show_branch_context_menu(QPoint(0, 0))
        mock_exec.assert_called_once()


def test_context_menu_checkout_action(qapp, sample_branches):
    """Test context menu checkout action."""
    view = BranchView()
    view.set_branches(sample_branches)

    checkout_called = False

    def mock_checkout(branch_name):
        nonlocal checkout_called
        checkout_called = True

    view.branch_checkout_requested.connect(mock_checkout)

    # Select second item (not current branch)
    view.branch_list.setCurrentRow(1)
    view._on_checkout_branch()

    assert checkout_called


def test_context_menu_create_action(qapp, sample_branches):
    """Test context menu create branch action."""
    view = BranchView()
    view.set_branches(sample_branches)

    create_called = False

    def mock_create():
        nonlocal create_called
        create_called = True

    view.branch_create_requested.connect(mock_create)
    view._on_create_branch()

    assert create_called


def test_context_menu_delete_action(qapp, sample_branches):
    """Test context menu delete branch action."""
    view = BranchView()
    view.set_branches(sample_branches)

    delete_called = False
    deleted_branch = None

    def mock_delete(branch_name):
        nonlocal delete_called, deleted_branch
        delete_called = True
        deleted_branch = branch_name

    view.branch_delete_requested.connect(mock_delete)

    # Select second item (not current branch)
    view.branch_list.setCurrentRow(1)
    view._on_delete_branch()

    assert delete_called
    assert deleted_branch == "feature/new-ui"


def test_context_menu_rename_action(qapp, sample_branches):
    """Test context menu rename branch action."""
    view = BranchView()
    view.set_branches(sample_branches)

    rename_called = False
    renamed_branch = None

    def mock_rename(branch_name):
        nonlocal rename_called, renamed_branch
        rename_called = True
        renamed_branch = branch_name

    view.branch_rename_requested.connect(mock_rename)

    # Select second item
    view.branch_list.setCurrentRow(1)
    view._on_rename_branch()

    assert rename_called
    assert renamed_branch == "feature/new-ui"


def test_cannot_delete_current_branch(qapp, sample_branches):
    """Test that current branch cannot be deleted."""
    view = BranchView()
    view.set_branches(sample_branches)

    delete_called = False

    def mock_delete(branch_name):
        nonlocal delete_called
        delete_called = True

    view.branch_delete_requested.connect(mock_delete)

    # Select first item (current branch)
    view.branch_list.setCurrentRow(0)

    with patch("PyQt6.QtWidgets.QMessageBox.warning") as mock_warning:
        view._on_delete_branch()
        mock_warning.assert_called_once()
        assert not delete_called


def test_cannot_checkout_current_branch(qapp, sample_branches):
    """Test that checking out current branch does nothing."""
    view = BranchView()
    view.set_branches(sample_branches)

    checkout_called = False

    def mock_checkout(branch_name):
        nonlocal checkout_called
        checkout_called = True

    view.branch_checkout_requested.connect(mock_checkout)

    # Select first item (current branch)
    view.branch_list.setCurrentRow(0)
    view._on_checkout_branch()

    # Should not trigger checkout
    assert not checkout_called


def test_refresh_branches(qapp, sample_branches):
    """Test refreshing branch list."""
    view = BranchView()
    view.set_branches(sample_branches)

    assert view.branch_list.count() == 3

    # Update with new list
    new_branches = sample_branches[:2]
    view.set_branches(new_branches)

    assert view.branch_list.count() == 2


def test_clear_branches(qapp, sample_branches):
    """Test clearing branch list."""
    view = BranchView()
    view.set_branches(sample_branches)

    assert view.branch_list.count() == 3

    view.clear()
    assert view.branch_list.count() == 0


def test_get_selected_branch(qapp, sample_branches):
    """Test getting selected branch name."""
    view = BranchView()
    view.set_branches(sample_branches)

    view.branch_list.setCurrentRow(1)
    selected = view.get_selected_branch()

    assert selected == "feature/new-ui"


def test_no_selection_returns_none(qapp, sample_branches):
    """Test that no selection returns None."""
    view = BranchView()
    view.set_branches(sample_branches)

    view.branch_list.setCurrentRow(-1)  # No selection
    selected = view.get_selected_branch()

    assert selected is None
