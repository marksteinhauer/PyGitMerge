"""Integration tests for Changes View."""

from pathlib import Path
from unittest.mock import MagicMock

import pygit2
import pytest

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.changes_view import ChangesView
from pygitmerge.ui.controllers.changes_controller import ChangesController


def _make_changes_view_with_controller(git_wrapper, qtbot):
    """Create a ChangesView with a mock-backed ChangesController."""
    changes_view = ChangesView(git_wrapper)
    qtbot.addWidget(changes_view)

    # Create a mock window that provides the protocol interface
    mock_window = MagicMock()
    mock_window._git_wrapper = git_wrapper
    mock_window._changes_view = changes_view

    controller = ChangesController(mock_window)
    changes_view.set_controller(controller)
    return changes_view


def test_changes_view_shows_unstaged_changes(qtbot, mock_repo: Path):
    """Test that changes view shows unstaged changes."""
    git_wrapper = GitWrapper(mock_repo)
    changes_view = _make_changes_view_with_controller(git_wrapper, qtbot)

    # Create an unstaged change
    test_file = mock_repo / "test.txt"
    test_file.write_text("modified content")

    # Refresh view
    changes_view.refresh()

    # Check that unstaged list has the file
    assert changes_view.unstaged_list.count() > 0


def test_changes_view_stage_all(qtbot, mock_repo: Path):
    """Test staging all files."""
    git_wrapper = GitWrapper(mock_repo)
    changes_view = _make_changes_view_with_controller(git_wrapper, qtbot)

    # Create multiple unstaged changes
    (mock_repo / "file1.txt").write_text("content1")
    (mock_repo / "file2.txt").write_text("content2")
    changes_view.refresh()

    # Stage all
    changes_view._on_stage_all()

    # All files should be staged
    assert changes_view.unstaged_list.count() == 0
    assert changes_view.staged_list.count() >= 2


def test_changes_view_commit_button_disabled_without_staged(qtbot, mock_repo: Path):
    """Test that commit button is disabled when no staged changes."""
    git_wrapper = GitWrapper(mock_repo)
    changes_view = _make_changes_view_with_controller(git_wrapper, qtbot)

    changes_view.refresh()

    # Commit button should be disabled
    assert not changes_view.commit_button.isEnabled()


def test_changes_view_file_counts(qtbot, mock_repo: Path):
    """Test that file counts are displayed correctly."""
    git_wrapper = GitWrapper(mock_repo)
    changes_view = _make_changes_view_with_controller(git_wrapper, qtbot)

    # Create multiple changes
    (mock_repo / "file1.txt").write_text("content1")
    (mock_repo / "file2.txt").write_text("content2")

    changes_view.refresh()

    # Headers should show counts
    assert (
        "2" in changes_view.unstaged_label.text()
        or "file" in changes_view.unstaged_label.text().lower()
    )
