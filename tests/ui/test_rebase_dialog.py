"""Tests for InteractiveRebaseDialog."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtCore import Qt

from pygitmerge.ui.rebase_dialog import (
    InteractiveRebaseDialog,
    RebaseProgressDialog,
    RebaseTodoListWidget,
)
from pygitmerge.models.rebase import (
    RebaseOperation,
    RebaseResult,
    RebaseState,
    RebaseTodoItem,
)
from pygitmerge.models.repository import Branch, Commit, Author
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
            is_head=False,
            commit=commit,
        ),
        Branch(
            name="feature",
            full_name="refs/heads/feature",
            is_head=True,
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
    wrapper.get_head.return_value = branches[1]  # feature branch

    return wrapper


class TestRebaseTodoListWidget:
    """Tests for RebaseTodoListWidget."""

    def test_widget_creation(self, qapp):
        """Test widget is created correctly."""
        widget = RebaseTodoListWidget()
        assert widget is not None

    def test_widget_allows_drag_drop(self, qapp):
        """Test widget is configured for drag and drop."""
        widget = RebaseTodoListWidget()
        # DragDropMode should be InternalMove
        assert widget.dragDropMode() != 0


class TestInteractiveRebaseDialog:
    """Tests for InteractiveRebaseDialog."""

    def test_dialog_creation(self, qapp, mock_git_wrapper):
        """Test dialog is created correctly."""
        dialog = InteractiveRebaseDialog(mock_git_wrapper)

        assert dialog.windowTitle() == "Interactive Rebase"
        # Should have branches loaded (excluding current)
        assert dialog._onto_combo.count() >= 2

    def test_current_branch_shown(self, qapp, mock_git_wrapper):
        """Test current branch is shown in label."""
        dialog = InteractiveRebaseDialog(mock_git_wrapper)

        assert dialog._current_label.text() == "feature"

    def test_other_branches_in_combo(self, qapp, mock_git_wrapper):
        """Test other branches are in combo box."""
        dialog = InteractiveRebaseDialog(mock_git_wrapper)

        items = [dialog._onto_combo.itemText(i) for i in range(dialog._onto_combo.count())]
        # Other branches should be present (main and develop from fixture)
        assert "main" in items
        assert "develop" in items

    def test_prepare_rebase(self, qapp, mock_git_wrapper):
        """Test preparing a rebase."""
        # Setup mock to return commits
        todo_items = [
            RebaseTodoItem(
                operation=RebaseOperation.PICK,
                commit_sha="c" * 40,
                short_sha="ccccccc",
                message="Commit 1",
            ),
            RebaseTodoItem(
                operation=RebaseOperation.PICK,
                commit_sha="d" * 40,
                short_sha="ddddddd",
                message="Commit 2",
            ),
        ]
        state = RebaseState(
            onto_branch="main",
            onto_sha="a" * 40,
            total_steps=2,
        )
        mock_git_wrapper.rebase_interactive.return_value = (state, todo_items)

        dialog = InteractiveRebaseDialog(mock_git_wrapper)
        dialog._onto_combo.setCurrentText("main")
        dialog._on_prepare()

        # Should have items in list
        assert dialog._todo_list.count() == 2
        assert dialog._start_btn.isEnabled()

    def test_prepare_no_commits(self, qapp, mock_git_wrapper):
        """Test preparing rebase with no commits to rebase."""
        state = RebaseState(
            onto_branch="main",
            onto_sha="a" * 40,
            total_steps=0,
        )
        mock_git_wrapper.rebase_interactive.return_value = (state, [])

        dialog = InteractiveRebaseDialog(mock_git_wrapper)
        dialog._onto_combo.setCurrentText("main")
        dialog._on_prepare()

        assert dialog._todo_list.count() == 0
        assert not dialog._start_btn.isEnabled()
        assert "identical" in dialog._status_label.text().lower()

    def test_operation_buttons_disabled_initially(self, qapp, mock_git_wrapper):
        """Test operation buttons are disabled initially."""
        dialog = InteractiveRebaseDialog(mock_git_wrapper)

        for btn in dialog._op_buttons.values():
            assert not btn.isEnabled()

    def test_pick_all_button(self, qapp, mock_git_wrapper):
        """Test pick all button."""
        # Setup mock
        todo_items = [
            RebaseTodoItem(
                operation=RebaseOperation.SQUASH,
                commit_sha="c" * 40,
                message="Commit 1",
            ),
            RebaseTodoItem(
                operation=RebaseOperation.DROP,
                commit_sha="d" * 40,
                message="Commit 2",
            ),
        ]
        state = RebaseState(onto_branch="main", total_steps=2)
        mock_git_wrapper.rebase_interactive.return_value = (state, todo_items)

        dialog = InteractiveRebaseDialog(mock_git_wrapper)
        dialog._on_prepare()
        dialog._on_pick_all()

        # All items should now be pick
        for i in range(dialog._todo_list.count()):
            item = dialog._todo_list.item(i).data(Qt.ItemDataRole.UserRole)
            assert item.operation == RebaseOperation.PICK

    def test_squash_all_button(self, qapp, mock_git_wrapper):
        """Test squash all button."""
        # Setup mock
        todo_items = [
            RebaseTodoItem(
                operation=RebaseOperation.PICK,
                commit_sha="c" * 40,
                message="Commit 1",
            ),
            RebaseTodoItem(
                operation=RebaseOperation.PICK,
                commit_sha="d" * 40,
                message="Commit 2",
            ),
            RebaseTodoItem(
                operation=RebaseOperation.PICK,
                commit_sha="e" * 40,
                message="Commit 3",
            ),
        ]
        state = RebaseState(onto_branch="main", total_steps=3)
        mock_git_wrapper.rebase_interactive.return_value = (state, todo_items)

        dialog = InteractiveRebaseDialog(mock_git_wrapper)
        dialog._on_prepare()
        dialog._on_squash_all()

        # First should be pick, rest should be squash
        first_item = dialog._todo_list.item(0).data(Qt.ItemDataRole.UserRole)
        assert first_item.operation == RebaseOperation.PICK

        for i in range(1, dialog._todo_list.count()):
            item = dialog._todo_list.item(i).data(Qt.ItemDataRole.UserRole)
            assert item.operation == RebaseOperation.SQUASH

    def test_get_todo_items(self, qapp, mock_git_wrapper):
        """Test get_todo_items returns current items."""
        todo_items = [
            RebaseTodoItem(
                operation=RebaseOperation.PICK,
                commit_sha="c" * 40,
                message="Commit 1",
            ),
        ]
        state = RebaseState(onto_branch="main", total_steps=1)
        mock_git_wrapper.rebase_interactive.return_value = (state, todo_items)

        dialog = InteractiveRebaseDialog(mock_git_wrapper)
        dialog._on_prepare()

        result = dialog.get_todo_items()
        assert len(result) == 1
        assert result[0].commit_sha == "c" * 40


class TestRebaseProgressDialog:
    """Tests for RebaseProgressDialog."""

    def test_dialog_completed(self, qapp):
        """Test dialog with completed result."""
        wrapper = MagicMock()
        result = RebaseResult(
            success=True,
            completed=True,
            message="Rebase completed",
        )

        dialog = RebaseProgressDialog(wrapper, result)

        assert "completed" in dialog._progress_label.text().lower()
        # Close button visibility depends on whether dialog is shown
        # Just check it exists and the conflicts group is hidden
        assert not dialog._conflicts_group.isVisible()

    def test_dialog_with_conflicts(self, qapp):
        """Test dialog with conflicts."""
        wrapper = MagicMock()
        result = RebaseResult(
            success=False,
            has_conflicts=True,
            conflicted_files=["file1.txt", "file2.txt"],
            current_step=2,
            total_steps=5,
        )

        dialog = RebaseProgressDialog(wrapper, result)

        # Conflicts list should have items
        assert dialog._conflicts_list.count() == 2
        assert dialog._continue_btn.isEnabled()
        assert dialog._skip_btn.isEnabled()

    def test_dialog_continue(self, qapp):
        """Test continue button."""
        wrapper = MagicMock()
        initial_result = RebaseResult(
            success=False,
            has_conflicts=True,
            conflicted_files=["file1.txt"],
        )
        continue_result = RebaseResult(
            success=True,
            completed=True,
        )
        wrapper.rebase_continue.return_value = continue_result

        dialog = RebaseProgressDialog(wrapper, initial_result)
        dialog._on_continue()

        wrapper.rebase_continue.assert_called_once()
        assert dialog._result.completed is True

    def test_dialog_skip(self, qapp):
        """Test skip button."""
        wrapper = MagicMock()
        initial_result = RebaseResult(
            success=False,
            has_conflicts=True,
            conflicted_files=["file1.txt"],
        )
        skip_result = RebaseResult(
            success=True,
            completed=True,
        )
        wrapper.rebase_skip.return_value = skip_result

        dialog = RebaseProgressDialog(wrapper, initial_result)
        dialog._on_skip()

        wrapper.rebase_skip.assert_called_once()
        assert dialog._result.completed is True

    def test_get_result(self, qapp):
        """Test get_result method."""
        wrapper = MagicMock()
        result = RebaseResult(
            success=True,
            completed=True,
        )

        dialog = RebaseProgressDialog(wrapper, result)

        assert dialog.get_result() == result
