"""
Unit tests for GitRebaseManager.

Tests methods NOT already covered by test_git_wrapper_rebase.py.
Already tested there: rebase (up-to-date), is_rebase_in_progress, abort/continue/skip
(no-rebase errors), interactive rebase prepare/execute, conflicts, state management.
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper


class TestRebaseBasic:
    """Test basic rebase edge cases.

    Note: pygit2's rebase_init is not available in all versions, so basic rebase()
    may fail. Interactive rebase (via executor + cherry-pick) is tested separately
    in test_git_wrapper_rebase.py.
    """

    def test_rebase_already_up_to_date(self, mock_repo: Path):
        """Rebase onto same commit returns up-to-date."""
        gw = GitWrapper(mock_repo)
        result = gw.rebase("main")
        assert result.success
        assert result.completed

    def test_rebase_detached_head_raises(self, mock_repo: Path):
        """Rebase with detached HEAD raises error."""
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        gw.checkout_commit(commits[0].sha)

        with pytest.raises(GitOperationError, match="detached HEAD"):
            gw.rebase("main")


class TestRewordCommitMessage:
    """Test commit message rewording."""

    def test_reword_head_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Make a commit to reword
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        gw.create_commit("Original message")

        head_sha = gw.get_head_sha()
        gw.reword_commit_message(head_sha, "New message")

        # Verify the message changed
        commits = gw.list_commits(limit=1)
        assert commits[0].message.startswith("New message")

    def test_reword_head_commit_short_sha(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        gw.create_commit("Original message")

        head_sha = gw.get_head_sha()[:7]
        gw.reword_commit_message(head_sha, "Reworded via short SHA")

        commits = gw.list_commits(limit=1)
        assert commits[0].message.startswith("Reworded via short SHA")

    def test_reword_non_head_commit_raises(self, mock_repo: Path):
        """Rewording an older commit raises ValueError."""
        gw = GitWrapper(mock_repo)

        # Make two commits
        (mock_repo / "file1.txt").write_text("content1")
        gw.stage_file(Path("file1.txt"))
        gw.create_commit("First commit")

        first_sha = gw.get_head_sha()

        (mock_repo / "file2.txt").write_text("content2")
        gw.stage_file(Path("file2.txt"))
        gw.create_commit("Second commit")

        with pytest.raises(ValueError, match="interactive rebase"):
            gw.reword_commit_message(first_sha, "Can't reword this")


class TestGetRebaseConflicts:
    """Test _get_rebase_conflicts internal method."""

    def test_no_conflicts(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        conflicts = gw._rebase_manager._get_rebase_conflicts()
        assert conflicts == []


class TestRebaseAbort:
    """Test rebase_abort edge cases."""

    def test_abort_no_rebase_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No rebase in progress"):
            gw.rebase_abort()


class TestRebaseContinue:
    """Test rebase_continue edge cases."""

    def test_continue_no_rebase_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No rebase in progress"):
            gw.rebase_continue()


class TestRebaseSkip:
    """Test rebase_skip edge cases."""

    def test_skip_no_rebase_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No rebase in progress"):
            gw.rebase_skip()
