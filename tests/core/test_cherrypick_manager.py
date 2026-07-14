"""
Unit tests for GitCherryPickManager.

Cherry-pick operations are already partially tested in
test_git_wrapper_branch_extended.py. This file covers additional edge cases
and revert operations.
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper


class TestCherryPickSuccess:
    """Test cherry-pick success cases (complement to existing tests)."""

    def test_cherry_pick_preserves_message(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("content")
        gw.stage_file(Path("feature.txt"))
        gw.create_commit("Feature commit message")

        feature_sha = gw.list_commits(limit=1)[0].sha
        gw.checkout_branch("main")
        result = gw.cherry_pick(feature_sha)

        assert result.success
        # New commit should have same message
        commits = gw.list_commits(limit=1)
        assert commits[0].message.startswith("Feature commit message")


class TestCherryPickAbort:
    """Test cherry_pick_abort."""

    def test_abort_no_cherrypick_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No cherry-pick"):
            gw.cherry_pick_abort()


class TestCherryPickContinue:
    """Test cherry_pick_continue."""

    def test_continue_no_cherrypick_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No cherry-pick"):
            gw.cherry_pick_continue()


class TestIsCherryPickInProgress:
    """Test is_cherry_pick_in_progress."""

    def test_not_in_progress(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw.is_cherry_pick_in_progress()

    def test_in_progress_after_conflict(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Create conflicting cherry-pick
        (mock_repo / "conflict.txt").write_text("main content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Main adds conflict")

        gw.create_branch("feature", "HEAD~1")
        gw.checkout_branch("feature")
        (mock_repo / "conflict.txt").write_text("feature content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Feature adds conflict")

        feature_sha = gw.list_commits(limit=1)[0].sha
        gw.checkout_branch("main")
        result = gw.cherry_pick(feature_sha)

        assert result.has_conflicts
        assert gw.is_cherry_pick_in_progress()

        # Cleanup
        gw.cherry_pick_abort()
        assert not gw.is_cherry_pick_in_progress()


class TestRevertCommit:
    """Test revert_commit."""

    def test_revert_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        (mock_repo / "file.txt").write_text("added content")
        gw.stage_file(Path("file.txt"))
        sha = gw.create_commit("Add file")

        result = gw.revert_commit(sha)
        assert result.success
        assert result.new_commit_sha is not None
        # Revert commit message should reference original
        revert_commit = gw.get_commit(result.new_commit_sha)
        assert "Revert" in revert_commit.message

    def test_revert_nonexistent_commit_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError):
            gw.revert_commit("0" * 40)


class TestIsRevertInProgress:
    """Test is_revert_in_progress."""

    def test_not_in_progress(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw.is_revert_in_progress()
