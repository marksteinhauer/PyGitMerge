"""
Unit tests for GitCommitManager.

Tests methods NOT already covered by existing tests.
Already tested elsewhere: create_commit (basic), list_commits (basic),
get_commit, is_commit_reachable_from_head, is_commit_already_applied,
get_branch_graph (test_git_wrapper_branch_extended.py).
"""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.exceptions import (
    BranchNotFoundError,
    GitOperationError,
    NothingToCommitError,
)
from pygitmerge.core.git_wrapper import GitWrapper


class TestCreateCommit:
    """Test create_commit edge cases."""

    def test_create_commit_basic(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        sha = gw.create_commit("Test commit")
        assert len(sha) == 40

    def test_create_commit_nothing_to_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(NothingToCommitError):
            gw.create_commit("Empty commit")

    def test_create_commit_allow_empty(self, temp_dir: Path):
        """allow_empty=True works for empty repos."""
        repo_path = temp_dir / "empty_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path), bare=False)
        config = repo.config
        config["user.name"] = "Test User"
        config["user.email"] = "test@example.com"

        gw = GitWrapper(repo_path)
        sha = gw.create_commit("Initial commit", allow_empty=True)
        assert len(sha) == 40


class TestGetCommit:
    """Test get_commit."""

    def test_get_commit_by_sha(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        commit = gw.get_commit(commits[0].sha)
        assert commit.sha == commits[0].sha
        assert commit.message == commits[0].message

    def test_get_commit_by_short_sha(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        commit = gw.get_commit(commits[0].sha[:7])
        assert commit.sha == commits[0].sha

    def test_get_commit_nonexistent(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError):
            gw.get_commit("0" * 40)


class TestListCommits:
    """Test list_commits edge cases."""

    def test_list_commits_specific_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        gw.create_commit("Feature commit")

        feature_commits = gw.list_commits("feature")
        assert len(feature_commits) == 2  # initial + feature commit

    def test_list_commits_nonexistent_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(BranchNotFoundError):
            gw.list_commits("nonexistent")

    def test_list_commits_with_limit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        for i in range(5):
            (mock_repo / f"file{i}.txt").write_text(f"content {i}")
            gw.stage_file(Path(f"file{i}.txt"))
            gw.create_commit(f"Commit {i}")

        commits = gw.list_commits(limit=3)
        assert len(commits) == 3

    def test_list_commits_with_skip(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        for i in range(5):
            (mock_repo / f"file{i}.txt").write_text(f"content {i}")
            gw.stage_file(Path(f"file{i}.txt"))
            gw.create_commit(f"Commit {i}")

        all_commits = gw.list_commits(limit=100)
        skipped = gw.list_commits(skip=2, limit=100)
        assert len(skipped) == len(all_commits) - 2

    def test_list_commits_exclusive(self, mock_repo: Path):
        """Exclusive mode returns only commits unique to the branch."""
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("content")
        gw.stage_file(Path("feature.txt"))
        gw.create_commit("Feature only commit")

        exclusive = gw.list_commits("feature", exclusive=True)
        assert len(exclusive) == 1
        assert exclusive[0].message.startswith("Feature only commit")

    def test_list_commits_unborn_head(self, temp_dir: Path):
        repo_path = temp_dir / "empty_repo"
        repo_path.mkdir()
        pygit2.init_repository(str(repo_path), bare=False)
        gw = GitWrapper(repo_path)
        assert gw.list_commits() == []


class TestResetToCommit:
    """Test reset_to_commit."""

    def test_reset_soft(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        gw.create_commit("To be soft-reset")

        commits = gw.list_commits(limit=2)
        first_sha = commits[-1].sha

        gw.reset_to_commit(first_sha, mode="soft")
        assert gw.get_head_sha() == first_sha
        # File should still exist (soft reset keeps working tree)
        assert (mock_repo / "file.txt").exists()

    def test_reset_mixed(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        gw.create_commit("To be mixed-reset")

        commits = gw.list_commits(limit=2)
        first_sha = commits[-1].sha

        gw.reset_to_commit(first_sha, mode="mixed")
        assert gw.get_head_sha() == first_sha

    def test_reset_hard(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        gw.create_commit("To be hard-reset")

        commits = gw.list_commits(limit=2)
        first_sha = commits[-1].sha

        gw.reset_to_commit(first_sha, mode="hard")
        assert gw.get_head_sha() == first_sha
        # Hard reset removes the file
        assert not (mock_repo / "file.txt").exists()

    def test_reset_invalid_mode(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        with pytest.raises(GitOperationError, match="Invalid reset mode"):
            gw.reset_to_commit(commits[0].sha, mode="invalid")

    def test_reset_nonexistent_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError):
            gw.reset_to_commit("0" * 40)


class TestListAllCommits:
    """Test list_all_commits."""

    def test_list_all_from_multiple_branches(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Add commit on main
        (mock_repo / "main.txt").write_text("main")
        gw.stage_file(Path("main.txt"))
        gw.create_commit("Main commit")

        # Add commit on feature
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("feature")
        gw.stage_file(Path("feature.txt"))
        gw.create_commit("Feature commit")

        all_commits = gw.list_all_commits()
        messages = [c.message.split("\n")[0] for c in all_commits]
        assert "Main commit" in messages
        assert "Feature commit" in messages
