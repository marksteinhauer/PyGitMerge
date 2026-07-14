"""
Unit tests for GitDiffManager.

All methods are local (pygit2-only), fully testable with mock_repo.
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper


class TestGetFileDiff:
    """Test get_file_diff."""

    def test_unstaged_diff(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("modified content\n")
        diff = gw.get_file_diff(Path("README.md"), staged=False)
        assert "modified content" in diff
        assert "-# Test Repository" in diff

    def test_staged_diff(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("staged content\n")
        gw.stage_file(Path("README.md"))
        diff = gw.get_file_diff(Path("README.md"), staged=True)
        assert "staged content" in diff

    def test_no_changes_returns_empty(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        diff = gw.get_file_diff(Path("README.md"), staged=False)
        assert diff == ""


class TestGetCommitFiles:
    """Test get_commit_files."""

    def test_root_commit_files(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        files = gw.get_commit_files(commits[0].sha)
        assert len(files) == 1
        assert files[0]["path"] == "README.md"
        assert files[0]["status"] == "A"

    def test_commit_with_modification(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("modified\n")
        gw.stage_file(Path("README.md"))
        sha = gw.create_commit("Modify README")

        files = gw.get_commit_files(sha)
        assert any(f["path"] == "README.md" and f["status"] == "M" for f in files)

    def test_commit_with_added_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "new.txt").write_text("new\n")
        gw.stage_file(Path("new.txt"))
        sha = gw.create_commit("Add new file")

        files = gw.get_commit_files(sha)
        assert any(f["path"] == "new.txt" and f["status"] == "A" for f in files)

    def test_nonexistent_commit_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError):
            gw.get_commit_files("0" * 40)


class TestCompareCommits:
    """Test compare_commits."""

    def test_compare_two_commits(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        first_sha = commits[0].sha

        (mock_repo / "file.txt").write_text("new\n")
        gw.stage_file(Path("file.txt"))
        second_sha = gw.create_commit("Add file")

        result = gw.compare_commits(first_sha, second_sha)
        assert len(result["files"]) > 0
        assert result["stats"]["files_changed"] > 0
        assert result["commit1"].sha == first_sha
        assert result["commit2"].sha == second_sha

    def test_compare_identical_commits(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        sha = commits[0].sha

        result = gw.compare_commits(sha, sha)
        assert len(result["files"]) == 0
        assert result["stats"]["files_changed"] == 0


class TestGetFileDiffAtCommit:
    """Test get_file_diff_at_commit."""

    def test_diff_at_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("changed\n")
        gw.stage_file(Path("README.md"))
        sha = gw.create_commit("Change README")

        diff = gw.get_file_diff_at_commit(Path("README.md"), sha)
        assert "changed" in diff

    def test_diff_at_root_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        diff = gw.get_file_diff_at_commit(Path("README.md"), commits[0].sha)
        assert "Test Repository" in diff


class TestGetCommitParentSha:
    """Test get_commit_parent_sha."""

    def test_root_commit_has_no_parent(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        parent = gw.get_commit_parent_sha(commits[0].sha)
        assert parent is None

    def test_non_root_commit_has_parent(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        sha = gw.create_commit("Second commit")

        parent = gw.get_commit_parent_sha(sha)
        assert parent is not None
        assert len(parent) == 40


class TestDiffFileBetweenCommits:
    """Test diff_file_between_commits."""

    def test_diff_file_between_two_commits(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        first_sha = commits[0].sha

        (mock_repo / "README.md").write_text("changed\n")
        gw.stage_file(Path("README.md"))
        second_sha = gw.create_commit("Change README")

        diff = gw.diff_file_between_commits(first_sha, second_sha, Path("README.md"))
        assert "changed" in diff
