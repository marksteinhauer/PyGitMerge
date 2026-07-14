"""
Tests for PushDialog.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.push_dialog import PushDialog


def test_push_dialog_creation(qapp, mock_repo: Path):
    """Test that PushDialog can be created."""
    wrapper = GitWrapper(mock_repo)
    dialog = PushDialog(wrapper)

    assert dialog is not None
    assert dialog.windowTitle() == "Push to Remote"


def test_push_dialog_shows_no_commits_message(qapp, mock_repo: Path):
    """Test that dialog shows message when no commits to push."""
    wrapper = GitWrapper(mock_repo)
    dialog = PushDialog(wrapper)

    # No remote tracking, so no unpushed commits
    assert "No commits to push" in dialog._commits_label.text()


def test_push_dialog_with_commits(qapp, mock_repo: Path):
    """Test dialog with commits to push."""
    wrapper = GitWrapper(mock_repo)

    # Create commits to display
    from pygitmerge.models.repository import Commit, Author
    from datetime import datetime

    # Use full 40-character SHA and include required tree_sha
    test_commits = [
        Commit(
            sha="abc123def456789012345678901234567890abcd",
            short_sha="abc123d",
            message="Test commit 1",
            author=Author(name="Test", email="test@test.com", timestamp=datetime.now()),
            committer=Author(name="Test", email="test@test.com", timestamp=datetime.now()),
            parent_shas=[],
            tree_sha="0000000000000000000000000000000000000001",
        ),
        Commit(
            sha="def456ghi789012345678901234567890abcdefg",
            short_sha="def456g",
            message="Test commit 2",
            author=Author(name="Test", email="test@test.com", timestamp=datetime.now()),
            committer=Author(name="Test", email="test@test.com", timestamp=datetime.now()),
            parent_shas=["abc123def456789012345678901234567890abcd"],
            tree_sha="0000000000000000000000000000000000000002",
        ),
    ]

    dialog = PushDialog(wrapper, commits_to_push=test_commits)

    # Should show commits in table
    assert dialog._commits_table.rowCount() == 2
    assert "2 commits" in dialog._commits_label.text()


def test_push_dialog_force_push_option(qapp, mock_repo: Path):
    """Test that force push checkbox exists."""
    wrapper = GitWrapper(mock_repo)
    dialog = PushDialog(wrapper)

    assert dialog._force_check is not None
    assert dialog._force_check.isChecked() is False


def test_push_dialog_set_upstream_option(qapp, mock_repo: Path):
    """Test that set upstream checkbox exists."""
    wrapper = GitWrapper(mock_repo)
    dialog = PushDialog(wrapper)

    assert dialog._set_upstream_check is not None
    assert dialog._set_upstream_check.isChecked() is False


def test_push_dialog_get_settings(qapp, mock_repo: Path):
    """Test get_push_settings returns correct values."""
    wrapper = GitWrapper(mock_repo)
    dialog = PushDialog(wrapper)

    # Simulate settings
    dialog._selected_remote = "origin"
    dialog._force_push = True
    dialog._set_upstream = True

    settings = dialog.get_push_settings()

    assert settings["remote"] == "origin"
    assert settings["force"] is True
    assert settings["set_upstream"] is True


def test_push_dialog_up_to_sha(qapp, mock_repo: Path):
    """Test dialog with up_to_sha parameter."""
    wrapper = GitWrapper(mock_repo)
    dialog = PushDialog(wrapper, up_to_sha="abc123")

    assert dialog._up_to_sha == "abc123"
    settings = dialog.get_push_settings()
    assert settings["up_to_sha"] == "abc123"
