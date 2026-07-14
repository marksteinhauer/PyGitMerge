"""Tests for BranchCompareDialog."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtCore import Qt

from pygitmerge.ui.branch_compare_dialog import BranchCompareDialog
from pygitmerge.models.repository import Branch, BranchComparison, Commit, Author
from datetime import datetime


@pytest.fixture
def mock_git_wrapper():
    """Create a mock GitWrapper."""
    wrapper = MagicMock()

    # Create mock branches
    author = Author(
        name="Test User",
        email="test@example.com",
        timestamp=datetime.now(),
    )
    commit = Commit(
        sha="a" * 40,
        author=author,
        committer=author,
        message="Test commit",
        parents=[],
        tree_sha="b" * 40,
    )

    branches = [
        Branch(
            name="main",
            full_name="refs/heads/main",
            is_head=True,
            commit=commit,
        ),
        Branch(
            name="feature",
            full_name="refs/heads/feature",
            is_head=False,
            commit=commit,
        ),
        Branch(
            name="develop",
            full_name="refs/heads/develop",
            is_head=False,
            commit=commit,
        ),
    ]

    wrapper.list_branches.return_value = branches
    # get_head() returns the current branch object (main in this case)
    wrapper.get_head.return_value = branches[0]  # main branch

    return wrapper


class TestBranchCompareDialog:
    """Test BranchCompareDialog functionality."""

    def test_dialog_creation(self, qapp, mock_git_wrapper):
        """Test dialog is created correctly."""
        dialog = BranchCompareDialog(mock_git_wrapper)

        assert dialog.windowTitle() == "Compare Branches"
        assert dialog._base_combo.count() == 3
        assert dialog._compare_combo.count() == 3

    def test_current_branch_selected_as_base(self, qapp, mock_git_wrapper):
        """Test current branch is pre-selected as base."""
        dialog = BranchCompareDialog(mock_git_wrapper)

        assert dialog._base_combo.currentText() == "main"

    def test_different_branch_selected_as_compare(self, qapp, mock_git_wrapper):
        """Test different branch is selected as compare."""
        dialog = BranchCompareDialog(mock_git_wrapper)

        # Compare should be different from base
        assert dialog._compare_combo.currentText() != dialog._base_combo.currentText()

    def test_compare_identical_branches(self, qapp, mock_git_wrapper):
        """Test comparing identical branches shows correct message."""
        comparison = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=0,
            behind=0,
        )
        mock_git_wrapper.compare_branches.return_value = comparison

        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("feature")
        dialog._on_compare()

        assert "identical" in dialog._summary_label.text().lower()

    def test_compare_branches_ahead(self, qapp, mock_git_wrapper):
        """Test comparing branches with commits ahead."""
        author = Author(
            name="Test User",
            email="test@example.com",
            timestamp=datetime.now(),
        )
        commit = Commit(
            sha="c" * 40,
            author=author,
            committer=author,
            message="Feature commit",
            parents=[],
            tree_sha="d" * 40,
        )

        comparison = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=2,
            behind=0,
            commits_ahead=[commit, commit],
        )
        mock_git_wrapper.compare_branches.return_value = comparison

        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("feature")
        dialog._on_compare()

        assert "2 commit" in dialog._summary_label.text().lower()
        assert dialog._ahead_list.count() == 2

    def test_compare_branches_behind(self, qapp, mock_git_wrapper):
        """Test comparing branches with commits behind."""
        author = Author(
            name="Test User",
            email="test@example.com",
            timestamp=datetime.now(),
        )
        commit = Commit(
            sha="e" * 40,
            author=author,
            committer=author,
            message="Main commit",
            parents=[],
            tree_sha="f" * 40,
        )

        comparison = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=0,
            behind=3,
            commits_behind=[commit, commit, commit],
        )
        mock_git_wrapper.compare_branches.return_value = comparison

        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("feature")
        dialog._on_compare()

        assert "3 commit" in dialog._summary_label.text().lower()
        assert dialog._behind_list.count() == 3
        # Merge button should be enabled when behind
        assert dialog._merge_btn.isEnabled()

    def test_compare_same_branch_shows_error(self, qapp, mock_git_wrapper):
        """Test comparing same branch shows error."""
        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("main")
        dialog._on_compare()

        assert "different" in dialog._summary_label.text().lower()

    def test_merge_button_disabled_when_identical(self, qapp, mock_git_wrapper):
        """Test merge button is disabled when branches are identical."""
        comparison = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=0,
            behind=0,
        )
        mock_git_wrapper.compare_branches.return_value = comparison

        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("feature")
        dialog._on_compare()

        assert not dialog._merge_btn.isEnabled()

    def test_get_branches(self, qapp, mock_git_wrapper):
        """Test getting selected branches."""
        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("develop")

        assert dialog.get_base_branch() == "main"
        assert dialog.get_compare_branch() == "develop"

    def test_branch_change_clears_results(self, qapp, mock_git_wrapper):
        """Test changing branch selection clears previous results."""
        comparison = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=2,
            behind=0,
        )
        mock_git_wrapper.compare_branches.return_value = comparison

        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("feature")
        dialog._on_compare()

        # Results should be populated
        assert dialog._ahead_list.count() > 0 or "2 commit" in dialog._summary_label.text().lower()

        # Change branch
        dialog._compare_combo.setCurrentText("develop")

        # Results should be cleared
        assert dialog._ahead_list.count() == 0
        assert dialog._behind_list.count() == 0

    def test_comparison_complete_signal(self, qapp, mock_git_wrapper):
        """Test comparison_complete signal is emitted."""
        comparison = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=1,
            behind=0,
        )
        mock_git_wrapper.compare_branches.return_value = comparison

        dialog = BranchCompareDialog(mock_git_wrapper)

        signal_received = []
        dialog.comparison_complete.connect(lambda c: signal_received.append(c))

        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("feature")
        dialog._on_compare()

        assert len(signal_received) == 1
        assert signal_received[0] == comparison

    def test_commit_tooltip(self, qapp, mock_git_wrapper):
        """Test commit items have tooltips with details."""
        author = Author(
            name="Test User",
            email="test@example.com",
            timestamp=datetime.now(),
        )
        commit = Commit(
            sha="g" * 40,
            author=author,
            committer=author,
            message="Test commit message",
            parents=[],
            tree_sha="h" * 40,
        )

        comparison = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=1,
            behind=0,
            commits_ahead=[commit],
        )
        mock_git_wrapper.compare_branches.return_value = comparison

        dialog = BranchCompareDialog(mock_git_wrapper)
        dialog._base_combo.setCurrentText("main")
        dialog._compare_combo.setCurrentText("feature")
        dialog._on_compare()

        # Check tooltip contains commit info
        item = dialog._ahead_list.item(0)
        tooltip = item.toolTip()
        assert "g" * 40 in tooltip  # Full SHA
        assert "Test User" in tooltip
        assert "Test commit message" in tooltip
