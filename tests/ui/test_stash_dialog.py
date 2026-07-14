"""Tests for stash dialog."""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime

from PyQt6.QtCore import Qt


@pytest.fixture
def qapp():
    """Create QApplication for tests."""
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


class TestStashDialog:
    """Tests for the StashDialog class."""

    def test_dialog_creation(self, qapp):
        """Test that dialog can be created without git wrapper."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()
        assert dialog is not None
        assert dialog.windowTitle() == "Stash Manager"

    def test_dialog_has_create_section(self, qapp):
        """Test that dialog has stash creation section."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()

        # Should have message input
        assert dialog._message_edit is not None
        # Should have include untracked checkbox
        assert dialog._include_untracked is not None
        # Should have stash button
        assert dialog._stash_button is not None

    def test_dialog_has_stash_list(self, qapp):
        """Test that dialog has stash list."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()

        assert dialog._stash_list is not None

    def test_dialog_has_action_buttons(self, qapp):
        """Test that dialog has apply, pop, and drop buttons."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()

        assert dialog._apply_button is not None
        assert dialog._pop_button is not None
        assert dialog._drop_button is not None
        assert dialog._clear_button is not None

    def test_buttons_disabled_without_selection(self, qapp):
        """Test that action buttons are disabled without selection."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()

        assert dialog._apply_button.isEnabled() is False
        assert dialog._pop_button.isEnabled() is False
        assert dialog._drop_button.isEnabled() is False

    def test_dialog_has_details_section(self, qapp):
        """Test that dialog has details section."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()

        assert dialog._stash_message_label is not None
        assert dialog._stash_date_label is not None
        assert dialog._stash_files_label is not None
        assert dialog._files_list is not None
        assert dialog._diff_view is not None

    def test_set_git_wrapper(self, qapp):
        """Test setting git wrapper."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()
        mock_wrapper = Mock()
        mock_wrapper.stash_list.return_value = []

        dialog.set_git_wrapper(mock_wrapper)

        assert dialog._git_wrapper == mock_wrapper
        mock_wrapper.stash_list.assert_called_once()

    def test_refresh_stashes_with_data(self, qapp):
        """Test refreshing stashes with actual data."""
        from pygitmerge.ui.stash_dialog import StashDialog
        from pygitmerge.models.repository import Stash, Commit, Author

        dialog = StashDialog()

        # Create mock stash data with proper field requirements
        now = datetime.now()
        full_sha = "abc123def456789012345678901234567890abcd"  # 40 chars
        mock_commit = Commit(
            sha=full_sha,
            message="WIP: test changes",
            author=Author(name="Test User", email="test@example.com", timestamp=now),
            committer=Author(name="Test User", email="test@example.com", timestamp=now),
            tree_sha=full_sha,
            parents=[],
        )
        mock_stash = Stash(index=0, message="WIP: test changes", commit=mock_commit)

        mock_wrapper = Mock()
        mock_wrapper.stash_list.return_value = [mock_stash]

        dialog.set_git_wrapper(mock_wrapper)

        # Should have one item in list
        assert dialog._stash_list.count() == 1
        # Clear button should be enabled
        assert dialog._clear_button.isEnabled() is True

    def test_stash_signals_exist(self, qapp):
        """Test that stash signals are defined."""
        from pygitmerge.ui.stash_dialog import StashDialog

        dialog = StashDialog()

        # Check signals exist
        assert hasattr(dialog, "stash_applied")
        assert hasattr(dialog, "stash_created")
        assert hasattr(dialog, "stash_dropped")


class TestStashGitWrapperMethods:
    """Tests for GitWrapper stash methods."""

    def test_stash_list_returns_list(self):
        """Test that stash_list returns a list."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        # Mock subprocess to avoid actual git calls
        with patch("pygitmerge.core.git.stash_manager.subprocess.run") as mock_run:
            mock_run.return_value = Mock(
                returncode=0, stdout="abc123|WIP: test\ndef456|Another stash", stderr=""
            )

            # Create a mock wrapper and stash manager
            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"
            wrapper._repo.get.return_value = None

            stash_manager = GitStashManager(wrapper)
            result = stash_manager.stash_list()

            # Should be called with correct args
            mock_run.assert_called()

    def test_stash_save_with_message(self):
        """Test stash_save with message."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        with patch.object(GitStashManager, "_run_stash_command") as mock_stash_cmd:
            mock_stash_cmd.return_value = Mock(returncode=0, stdout="", stderr="")

            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"

            stash_manager = GitStashManager(wrapper)
            stash_manager.stash_save(message="Test stash", include_untracked=True)

            # Verify _run_stash_command was called with correct args
            call_args = mock_stash_cmd.call_args[0][0]  # First positional arg is the args list
            assert "push" in call_args
            assert "-m" in call_args
            assert "Test stash" in call_args
            assert "-u" in call_args

    def test_stash_apply(self):
        """Test stash_apply."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        with patch.object(GitStashManager, "_run_stash_command") as mock_stash_cmd:
            mock_stash_cmd.return_value = Mock(returncode=0, stdout="", stderr="")

            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"

            stash_manager = GitStashManager(wrapper)
            stash_manager.stash_apply(index=0, drop=False)

            call_args = mock_stash_cmd.call_args[0][0]
            assert "apply" in call_args
            assert "stash@{0}" in call_args

    def test_stash_pop(self):
        """Test stash pop (apply with drop=True)."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        with patch.object(GitStashManager, "_run_stash_command") as mock_stash_cmd:
            mock_stash_cmd.return_value = Mock(returncode=0, stdout="", stderr="")

            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"

            stash_manager = GitStashManager(wrapper)
            stash_manager.stash_apply(index=0, drop=True)

            call_args = mock_stash_cmd.call_args[0][0]
            assert "pop" in call_args

    def test_stash_drop(self):
        """Test stash_drop."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        with patch.object(GitStashManager, "_run_stash_command") as mock_stash_cmd:
            mock_stash_cmd.return_value = Mock(returncode=0, stdout="", stderr="")

            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"

            stash_manager = GitStashManager(wrapper)
            stash_manager.stash_drop(index=1)

            call_args = mock_stash_cmd.call_args[0][0]
            assert "drop" in call_args
            assert "stash@{1}" in call_args

    def test_stash_clear(self):
        """Test stash_clear."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        with patch.object(GitStashManager, "_run_stash_command") as mock_stash_cmd:
            mock_stash_cmd.return_value = Mock(returncode=0, stdout="", stderr="")

            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"

            stash_manager = GitStashManager(wrapper)
            stash_manager.stash_clear()

            call_args = mock_stash_cmd.call_args[0][0]
            assert "clear" in call_args

    def test_stash_show(self):
        """Test stash_show returns file list."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        with patch.object(GitStashManager, "_run_stash_command") as mock_stash_cmd:
            mock_stash_cmd.return_value = Mock(
                returncode=0, stdout="file1.py\nfile2.py\ndir/file3.py", stderr=""
            )

            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"

            stash_manager = GitStashManager(wrapper)
            result = stash_manager.stash_show(index=0)

            assert result == ["file1.py", "file2.py", "dir/file3.py"]

    def test_stash_diff(self):
        """Test stash_diff returns diff string."""
        from pygitmerge.core.git.stash_manager import GitStashManager

        diff_output = """diff --git a/file.py b/file.py
--- a/file.py
+++ b/file.py
@@ -1 +1 @@
-old
+new"""
        with patch.object(GitStashManager, "_run_stash_command") as mock_stash_cmd:
            mock_stash_cmd.return_value = Mock(returncode=0, stdout=diff_output, stderr="")

            wrapper = Mock()
            wrapper._repo = Mock()
            wrapper._repo.workdir = "/tmp/test"

            stash_manager = GitStashManager(wrapper)
            result = stash_manager.stash_diff(index=0)

            assert "diff --git" in result
            assert "-old" in result
            assert "+new" in result
