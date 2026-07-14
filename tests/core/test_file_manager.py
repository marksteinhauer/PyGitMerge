"""
Unit tests for GitFileManager.

All methods are local (pygit2-only), fully testable with mock_repo.
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import BranchNotFoundError, GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper


class TestGetFileContent:
    """Test file content retrieval methods."""

    def test_get_file_content_at_head(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        content = gw.get_file_content(Path("README.md"))
        assert content == "# Test Repository\n"

    def test_get_file_content_at_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Modify file and commit
        (mock_repo / "README.md").write_text("v2 content\n")
        gw.stage_file(Path("README.md"))
        gw.create_commit("Update README")

        # Get old content from first commit
        commits = gw.list_commits(limit=10)
        old_sha = commits[-1].sha
        content = gw.get_file_content(Path("README.md"), ref=old_sha)
        assert content == "# Test Repository\n"

    def test_get_file_content_at_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("feature content\n")
        gw.stage_file(Path("feature.txt"))
        gw.create_commit("Add feature file")

        gw.checkout_branch("main")
        content = gw.get_file_content_at_branch(Path("feature.txt"), "feature")
        assert content == "feature content\n"

    def test_get_file_content_at_branch_nonexistent_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(BranchNotFoundError):
            gw.get_file_content_at_branch(Path("README.md"), "nonexistent")

    def test_get_file_content_working(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("working copy\n")
        content = gw.get_file_content_working(Path("README.md"))
        assert content == "working copy\n"

    def test_get_file_content_staged(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("staged content\n")
        gw.stage_file(Path("README.md"))
        content = gw.get_file_content_staged(Path("README.md"))
        assert content == "staged content\n"

    def test_get_file_content_nonexistent(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises((GitOperationError, FileNotFoundError)):
            gw.get_file_content(Path("nonexistent.txt"))


class TestGetRepositoryFiles:
    """Test repository file listing."""

    def test_list_repository_files(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        files = gw.get_repository_files()
        paths = [str(f) for f in files]
        assert "README.md" in paths

    def test_list_repository_files_with_new_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "new.txt").write_text("content")
        files = gw.get_repository_files()
        paths = [str(f) for f in files]
        assert "new.txt" in paths


class TestIsFileIgnored:
    """Test .gitignore checking."""

    def test_not_ignored(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw.is_file_ignored(Path("README.md"))

    def test_ignored_file(self, mock_repo: Path):
        # Create .gitignore
        (mock_repo / ".gitignore").write_text("*.log\n")
        gw = GitWrapper(mock_repo)
        assert gw.is_file_ignored(Path("debug.log"))

    def test_not_ignored_with_gitignore(self, mock_repo: Path):
        (mock_repo / ".gitignore").write_text("*.log\n")
        gw = GitWrapper(mock_repo)
        assert not gw.is_file_ignored(Path("README.md"))


class TestIsFileStaged:
    """Test staged file detection."""

    def test_not_staged(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw.is_file_staged(Path("README.md"))

    def test_staged(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("modified")
        gw.stage_file(Path("README.md"))
        assert gw.is_file_staged(Path("README.md"))


class TestGetFileHistory:
    """Test file history."""

    def test_file_history(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Modify file and commit
        (mock_repo / "README.md").write_text("v2\n")
        gw.stage_file(Path("README.md"))
        gw.create_commit("Update README")

        history = gw.get_file_history(Path("README.md"))
        assert len(history) >= 2

    def test_file_history_limit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        for i in range(5):
            (mock_repo / "README.md").write_text(f"v{i}\n")
            gw.stage_file(Path("README.md"))
            gw.create_commit(f"Update {i}")

        history = gw.get_file_history(Path("README.md"), limit=3)
        assert len(history) == 3


class TestRestoreFileToCommit:
    """Test file restore from commit."""

    def test_restore_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Get original commit SHA
        commits = gw.list_commits(limit=1)
        original_sha = commits[0].sha

        # Modify and commit
        (mock_repo / "README.md").write_text("modified\n")
        gw.stage_file(Path("README.md"))
        gw.create_commit("Modify README")

        # Restore to original
        gw.restore_file_to_commit(original_sha, Path("README.md"))
        content = (mock_repo / "README.md").read_text()
        assert content == "# Test Repository\n"
