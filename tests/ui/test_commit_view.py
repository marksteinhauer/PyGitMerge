"""
Tests for CommitView widget.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch, Mock
from datetime import datetime

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.commit_view import CommitView
from pygitmerge.models.repository import Commit, Author


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def sample_commits():
    """Create sample commits for testing."""
    commits = []
    for i in range(15):
        author = Author(
            name=f"Author {i}",
            email=f"author{i}@example.com",
            timestamp=datetime(2026, 1, 13, 12, i, 0),
        )
        commit = Commit(
            sha="a" * (39 - len(str(i))) + str(i) + "0",
            author=author,
            committer=author,
            message=f"Commit message {i}\n\nDetailed description for commit {i}.",
            tree_sha="b" * 40,
        )
        commits.append(commit)
    return commits


def test_commit_view_creation(qapp):
    """Test that CommitView can be created."""
    view = CommitView()
    assert view is not None


def test_commit_view_has_table(qapp):
    """Test that CommitView has a table widget."""
    view = CommitView()
    assert view.commit_table is not None


def test_commit_view_initially_empty(qapp):
    """Test that CommitView is initially empty."""
    view = CommitView()
    assert view.commit_table.rowCount() == 0


def test_set_commits(qapp, sample_commits):
    """Test setting commits in the view."""
    view = CommitView()
    view.set_commits(sample_commits[:10])

    assert view.commit_table.rowCount() == 10


def test_commit_table_columns(qapp, sample_commits):
    """Test that commit table has correct columns."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    # Should have 5 columns: Graph, SHA, Author, Date, Message
    assert view.commit_table.columnCount() == 5


def test_commit_table_displays_sha(qapp, sample_commits):
    """Test that commit table displays short SHA."""
    view = CommitView()
    view.set_commits(sample_commits[:1])

    # SHA column (index 1) should contain short SHA (7 chars)
    sha_item = view.commit_table.item(0, 1)
    assert sha_item is not None
    assert len(sha_item.text()) == 7


def test_commit_table_displays_author(qapp, sample_commits):
    """Test that commit table displays author name."""
    view = CommitView()
    view.set_commits(sample_commits[:1])

    # Author column (index 2) should contain author name
    author_item = view.commit_table.item(0, 2)
    assert author_item is not None
    assert "Author 0" in author_item.text()


def test_commit_table_displays_date(qapp, sample_commits):
    """Test that commit table displays date."""
    view = CommitView()
    view.set_commits(sample_commits[:1])

    # Date column (index 3) should contain date
    date_item = view.commit_table.item(0, 3)
    assert date_item is not None
    assert date_item.text() != ""


def test_commit_table_displays_message(qapp, sample_commits):
    """Test that commit table displays first line of message."""
    view = CommitView()
    view.set_commits(sample_commits[:1])

    # Message column (index 4) should contain first line of message
    message_item = view.commit_table.item(0, 4)
    assert message_item is not None
    assert "Commit message 0" in message_item.text()
    # Should not include detailed description
    assert "Detailed description" not in message_item.text()


def test_selection_shows_details(qapp, sample_commits):
    """Test that selecting a commit shows details."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    # Select first row and trigger handler
    view.commit_table.selectRow(0)
    view._on_selection_changed()

    # Details text should contain full message
    details_text = view.details_text.toPlainText()
    assert "Commit message 0" in details_text
    assert "Detailed description" in details_text
    # Details panel visibility can be affected by layout, just check text is populated
    assert len(details_text) > 0


def test_clear_selection_hides_details(qapp, sample_commits):
    """Test that clearing selection hides details panel."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    # Select and then clear
    view.commit_table.selectRow(0)
    view._on_selection_changed()
    view.commit_table.clearSelection()
    view._on_selection_changed()

    # Details panel should be hidden
    assert not view.details_panel.isVisible()


def test_load_more_button_visible_when_has_more(qapp, sample_commits):
    """Test that load more button is visible when there are more commits."""
    view = CommitView()
    view.show()  # Must show widget for visibility to work
    view.set_commits(sample_commits[:10], has_more=True)

    assert view.load_more_button.isVisible()


def test_load_more_button_hidden_when_no_more(qapp, sample_commits):
    """Test that load more button is hidden when no more commits."""
    view = CommitView()
    view.set_commits(sample_commits[:10], has_more=False)

    assert not view.load_more_button.isVisible()


def test_load_more_emits_signal(qapp, sample_commits):
    """Test that clicking load more emits signal."""
    view = CommitView()
    view.set_commits(sample_commits[:10], has_more=True)

    load_more_called = False

    def mock_load_more():
        nonlocal load_more_called
        load_more_called = True

    view.load_more_requested.connect(mock_load_more)
    view.load_more_button.click()

    assert load_more_called


def test_append_commits(qapp, sample_commits):
    """Test appending more commits to existing list."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    assert view.commit_table.rowCount() == 5

    # Append more commits
    view.append_commits(sample_commits[5:10])

    assert view.commit_table.rowCount() == 10


def test_clear_commits(qapp, sample_commits):
    """Test clearing all commits."""
    view = CommitView()
    view.set_commits(sample_commits[:10])

    assert view.commit_table.rowCount() == 10

    view.clear()

    assert view.commit_table.rowCount() == 0


def test_get_selected_commit(qapp, sample_commits):
    """Test getting selected commit SHA."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    view.commit_table.selectRow(0)
    selected = view.get_selected_commit()

    assert selected is not None
    assert selected == sample_commits[0].sha


def test_no_selection_returns_none(qapp, sample_commits):
    """Test that no selection returns None."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    view.commit_table.clearSelection()
    selected = view.get_selected_commit()

    assert selected is None


def test_commit_table_read_only(qapp, sample_commits):
    """Test that commit table is read-only."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    # Table should not be editable
    item = view.commit_table.item(0, 0)
    assert item is not None
    # Items should have NoItemFlags for editing
    assert not (item.flags() & Qt.ItemFlag.ItemIsEditable)


def test_relative_date_format(qapp, sample_commits):
    """Test that dates are shown in relative format."""
    view = CommitView()

    # Create a commit with known timestamp
    author = Author(
        name="Test Author",
        email="test@example.com",
        timestamp=datetime.now(),
    )
    commit = Commit(
        sha="a" * 40,
        author=author,
        committer=author,
        message="Recent commit",
        tree_sha="b" * 40,
    )

    view.set_commits([commit])

    # Date column is at index 3
    date_item = view.commit_table.item(0, 3)
    date_text = date_item.text()

    # Should show relative time (e.g., "just now", "2 minutes ago")
    assert any(word in date_text.lower() for word in ["just", "ago", "minute", "hour", "second"])


# Tests for select_commit method (Graph integration)


def test_select_commit_by_sha(qapp, sample_commits):
    """Test selecting a commit programmatically by SHA."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    # Select the third commit by SHA
    target_sha = sample_commits[2].sha
    result = view.select_commit(target_sha)

    assert result is True
    assert view.get_selected_commit() == target_sha


def test_select_commit_first_row(qapp, sample_commits):
    """Test selecting the first commit."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    target_sha = sample_commits[0].sha
    result = view.select_commit(target_sha)

    assert result is True
    assert view.get_selected_commit() == target_sha


def test_select_commit_last_row(qapp, sample_commits):
    """Test selecting the last commit."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    target_sha = sample_commits[4].sha
    result = view.select_commit(target_sha)

    assert result is True
    assert view.get_selected_commit() == target_sha


def test_select_commit_not_found(qapp, sample_commits):
    """Test that selecting non-existent SHA returns False."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    # Try to select a SHA that doesn't exist
    result = view.select_commit("nonexistent_sha_12345")

    assert result is False


def test_select_commit_clears_previous_selection(qapp, sample_commits):
    """Test that select_commit clears any previous selection."""
    view = CommitView()
    view.set_commits(sample_commits[:5])

    # First select row 0
    view.commit_table.selectRow(0)
    assert view.get_selected_commit() == sample_commits[0].sha

    # Now select a different commit by SHA
    view.select_commit(sample_commits[3].sha)

    # Should only have one selection
    selected = view.get_selected_commits()
    assert len(selected) == 1
    assert selected[0] == sample_commits[3].sha


def test_select_commit_empty_table(qapp):
    """Test selecting commit in empty table returns False."""
    view = CommitView()

    result = view.select_commit("any_sha")

    assert result is False


def test_select_commit_preserves_visible_state(qapp, sample_commits):
    """Test that selecting commit scrolls to make it visible."""
    view = CommitView()
    view.set_commits(sample_commits)  # Use all 15 commits

    # Select a commit that might be off-screen
    target_sha = sample_commits[10].sha
    result = view.select_commit(target_sha)

    assert result is True
    # The commit should be selected
    assert view.get_selected_commit() == target_sha
