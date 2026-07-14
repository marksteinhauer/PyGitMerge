"""Tests for VersionSelectorDialog."""

import pytest
from pathlib import Path
from datetime import datetime
from unittest.mock import MagicMock, patch

from PyQt6.QtWidgets import QComboBox, QRadioButton, QPushButton, QTableWidget
from PyQt6.QtCore import Qt

from pygitmerge.ui.version_selector_dialog import VersionSelectorDialog
from pygitmerge.models.repository import Branch, Commit, Author


@pytest.fixture
def mock_git_wrapper():
    """Create a mock GitWrapper."""
    wrapper = MagicMock()

    # Create author and commits for branches
    author = Author(name="Test", email="test@test.com", timestamp=datetime.now())
    main_commit = Commit(
        sha="abc123def456789012345678901234567890abcd",
        short_sha="abc123d",
        message="Main commit",
        author=author,
        committer=author,
        parent_shas=[],
        tree_sha="0000000000000000000000000000000000000001",
    )
    feature_commit = Commit(
        sha="def456ghi789012345678901234567890abcdefg",
        short_sha="def456g",
        message="Feature commit",
        author=author,
        committer=author,
        parent_shas=["abc123def456789012345678901234567890abcd"],
        tree_sha="0000000000000000000000000000000000000002",
    )
    develop_commit = Commit(
        sha="ghi789jkl012345678901234567890abcdefghij",
        short_sha="ghi789j",
        message="Develop commit",
        author=author,
        committer=author,
        parent_shas=["abc123def456789012345678901234567890abcd"],
        tree_sha="0000000000000000000000000000000000000003",
    )

    # Mock list_branches
    branches = [
        Branch(name="main", full_name="refs/heads/main", is_head=True, commit=main_commit),
        Branch(name="feature", full_name="refs/heads/feature", is_head=False, commit=feature_commit),
        Branch(name="develop", full_name="refs/heads/develop", is_head=False, commit=develop_commit),
    ]
    wrapper.list_branches.return_value = branches
    wrapper.get_current_branch.return_value = "main"

    # Mock get_file_history
    commits = [main_commit, feature_commit]
    wrapper.get_file_history.return_value = commits

    return wrapper


class TestVersionSelectorDialog:
    """Tests for VersionSelectorDialog."""

    def test_dialog_creation(self, qapp, mock_git_wrapper):
        """Test dialog can be created."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        assert dialog is not None
        assert "Select Version" in dialog.windowTitle()

    def test_dialog_shows_file_path(self, qapp, mock_git_wrapper):
        """Test dialog shows file path."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("src/main.py"),
        )

        assert "src/main.py" in dialog._file_path.as_posix()

    def test_branch_combo_populated(self, qapp, mock_git_wrapper):
        """Test branch combo is populated (excluding current branch)."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        combo = dialog._branch_combo
        # Current branch is "main", so only 2 branches should be shown
        assert combo.count() == 2

        # Get all items
        items = [combo.itemText(i) for i in range(combo.count())]
        assert "main" not in items  # Current branch excluded
        assert "feature" in items
        assert "develop" in items

    def test_commits_table_populated(self, qapp, mock_git_wrapper):
        """Test commits table is populated."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        table = dialog._commits_table
        assert table.rowCount() == 2

    def test_radio_buttons_exist(self, qapp, mock_git_wrapper):
        """Test radio buttons for branch/commit selection exist."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Find radio buttons
        radios = dialog.findChildren(QRadioButton)
        assert len(radios) == 2

        # Branch should be selected by default
        assert dialog._branch_radio.isChecked()
        assert not dialog._commit_radio.isChecked()

    def test_compare_button_exists(self, qapp, mock_git_wrapper):
        """Test compare button exists."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        buttons = dialog.findChildren(QPushButton)
        button_texts = [b.text() for b in buttons]
        assert "Compare" in button_texts

    def test_branch_selection_returns_correct_type(self, qapp, mock_git_wrapper):
        """Test selecting branch returns correct version type."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Select branch mode (default)
        dialog._branch_radio.setChecked(True)
        dialog._branch_combo.setCurrentText("feature")

        # Simulate compare button click
        dialog._on_compare()

        version = dialog.get_selected_version()
        assert version is not None
        assert version[0] == "branch"
        assert version[1] == "feature"

    def test_commit_selection_returns_correct_type(self, qapp, mock_git_wrapper):
        """Test selecting commit returns correct version type."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Select commit mode
        dialog._commit_radio.setChecked(True)
        dialog._commit_input.setText("abc123")

        # Simulate compare button click
        dialog._on_compare()

        version = dialog.get_selected_version()
        assert version is not None
        assert version[0] == "commit"
        assert version[1] == "abc123"

    def test_selecting_commit_from_table(self, qapp, mock_git_wrapper):
        """Test selecting commit from table updates input."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Select first row in table
        dialog._commits_table.selectRow(0)

        # Should switch to commit mode and populate input
        assert dialog._commit_radio.isChecked()
        assert "abc123d" in dialog._commit_input.text()

    def test_cancel_returns_none(self, qapp, mock_git_wrapper):
        """Test canceling returns None for selected version."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Without clicking compare, version should be None
        version = dialog.get_selected_version()
        assert version is None

    def test_empty_commit_input_not_accepted(self, qapp, mock_git_wrapper):
        """Test empty commit input is not accepted."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Select commit mode but leave input empty
        dialog._commit_radio.setChecked(True)
        dialog._commit_input.setText("")

        # Simulate compare button click
        dialog._on_compare()

        # Should not accept empty input
        version = dialog.get_selected_version()
        assert version is None

    def test_version_selected_signal_emitted(self, qapp, mock_git_wrapper):
        """Test version_selected signal is emitted on compare."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Set up signal spy
        signal_received = []
        dialog.version_selected.connect(lambda t, v: signal_received.append((t, v)))

        # Select and compare
        dialog._branch_radio.setChecked(True)
        dialog._branch_combo.setCurrentText("develop")
        dialog._on_compare()

        assert len(signal_received) == 1
        assert signal_received[0] == ("branch", "develop")

    def test_switching_from_commit_to_branch(self, qapp, mock_git_wrapper):
        """Test switching from commit mode back to branch mode."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # First select a commit
        dialog._commits_table.selectRow(0)
        assert dialog._commit_radio.isChecked()

        # Now switch back to branch mode
        dialog._branch_radio.setChecked(True)
        dialog._branch_combo.setCurrentText("feature")

        # Simulate compare button click
        dialog._on_compare()

        # Should return branch selection, not the commit
        version = dialog.get_selected_version()
        assert version is not None
        assert version[0] == "branch"
        assert version[1] == "feature"

    def test_branch_combo_change_switches_to_branch_mode(self, qapp, mock_git_wrapper):
        """Test that interacting with branch combo switches from branch mode back to it after commit selection."""
        dialog = VersionSelectorDialog(
            git_wrapper=mock_git_wrapper,
            file_path=Path("test.py"),
        )

        # Initially branch mode is active and combo is enabled
        assert dialog._branch_radio.isChecked()
        assert dialog._branch_combo.isEnabled()

        # Remember initial index
        initial_index = dialog._branch_combo.currentIndex()

        # Select a commit (switches to commit mode)
        dialog._commits_table.selectRow(0)
        assert dialog._commit_radio.isChecked()

        # The combo is now disabled in commit mode
        assert not dialog._branch_combo.isEnabled()

        # User clicks branch radio to go back to branch mode
        dialog._branch_radio.setChecked(True)
        assert dialog._branch_combo.isEnabled()

        # Now change the branch selection (simulating user clicking dropdown)
        new_index = 1 if initial_index != 1 else 0
        dialog._branch_combo.setCurrentIndex(new_index)

        # Should still be in branch mode
        assert dialog._branch_radio.isChecked()

        # Compare should return branch
        dialog._on_compare()
        version = dialog.get_selected_version()
        assert version is not None
        assert version[0] == "branch"
