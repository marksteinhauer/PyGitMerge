"""Tests for GitWrapper remote operations."""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.core.exceptions import GitOperationError, BranchNotFoundError


@pytest.fixture
def bare_remote(tmp_path):
    """Create a bare repository to act as remote."""
    bare_path = tmp_path / "remote.git"
    pygit2.init_repository(str(bare_path), bare=True)
    return bare_path


@pytest.fixture
def repo_with_remote(tmp_path, bare_remote):
    """Create a repository with a remote configured."""
    repo_path = tmp_path / "local"
    repo_path.mkdir()

    # Clone the bare repo (or init and add remote)
    repo = pygit2.init_repository(str(repo_path))

    # Configure user
    config = repo.config
    config["user.name"] = "Test User"
    config["user.email"] = "test@example.com"

    # Add remote
    repo.remotes.create("origin", str(bare_remote))

    # Create initial commit
    (repo_path / "README.md").write_text("# Test Repository")
    repo.index.add("README.md")
    repo.index.write()
    tree = repo.index.write_tree()
    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit("HEAD", sig, sig, "Initial commit", tree, [])

    # Create main branch reference (may already exist if init.defaultBranch=main)
    if repo.branches.get("main") is None:
        repo.branches.create("main", repo.head.peel())

    return repo_path


class TestRemoteManagement:
    """Test remote add/remove/rename operations."""

    def test_add_remote(self, mock_repo: Path):
        """Test adding a new remote."""
        git_wrapper = GitWrapper(mock_repo)

        remote = git_wrapper.add_remote("upstream", "https://github.com/example/repo.git")

        assert remote.name == "upstream"
        assert remote.url == "https://github.com/example/repo.git"
        assert "upstream" in [r.name for r in git_wrapper.list_remotes()]

    def test_add_remote_duplicate_fails(self, mock_repo: Path):
        """Test that adding duplicate remote fails."""
        git_wrapper = GitWrapper(mock_repo)
        git_wrapper.add_remote("upstream", "https://example.com/repo.git")

        with pytest.raises(GitOperationError):
            git_wrapper.add_remote("upstream", "https://example.com/other.git")

    def test_remove_remote(self, mock_repo: Path):
        """Test removing a remote."""
        git_wrapper = GitWrapper(mock_repo)
        git_wrapper.add_remote("upstream", "https://example.com/repo.git")

        git_wrapper.remove_remote("upstream")

        assert "upstream" not in [r.name for r in git_wrapper.list_remotes()]

    def test_remove_nonexistent_remote_fails(self, mock_repo: Path):
        """Test that removing nonexistent remote fails."""
        git_wrapper = GitWrapper(mock_repo)

        with pytest.raises(GitOperationError):
            git_wrapper.remove_remote("nonexistent")

    def test_rename_remote(self, mock_repo: Path):
        """Test renaming a remote."""
        git_wrapper = GitWrapper(mock_repo)
        git_wrapper.add_remote("upstream", "https://example.com/repo.git")

        git_wrapper.rename_remote("upstream", "fork")

        remote_names = [r.name for r in git_wrapper.list_remotes()]
        assert "fork" in remote_names
        assert "upstream" not in remote_names


class TestFetch:
    """Test fetch operations."""

    def test_fetch_from_remote(self, repo_with_remote: Path, bare_remote: Path):
        """Test basic fetch operation."""
        git_wrapper = GitWrapper(repo_with_remote)

        # First push to create remote refs
        git_wrapper.push("origin", "main")

        result = git_wrapper.fetch("origin")

        assert result.remote == "origin"
        assert isinstance(result.new_refs, list)
        assert isinstance(result.deleted_refs, list)

    def test_fetch_nonexistent_remote_fails(self, mock_repo: Path):
        """Test that fetch from nonexistent remote fails."""
        git_wrapper = GitWrapper(mock_repo)

        with pytest.raises(GitOperationError):
            git_wrapper.fetch("nonexistent")

    def test_fetch_all(self, repo_with_remote: Path, bare_remote: Path):
        """Test fetching from all remotes."""
        git_wrapper = GitWrapper(repo_with_remote)

        # Push first
        git_wrapper.push("origin", "main")

        results = git_wrapper.fetch_all()

        assert len(results) >= 1
        assert results[0].remote == "origin"


class TestPush:
    """Test push operations."""

    def test_push_to_remote(self, repo_with_remote: Path, bare_remote: Path):
        """Test pushing to remote."""
        git_wrapper = GitWrapper(repo_with_remote)

        result = git_wrapper.push("origin", "main")

        assert result.remote == "origin"
        assert result.branch == "main"
        assert result.success
        assert not result.rejected

    def test_push_up_to_date(self, repo_with_remote: Path, bare_remote: Path):
        """Test push when already up to date."""
        git_wrapper = GitWrapper(repo_with_remote)

        # Push twice
        git_wrapper.push("origin", "main")
        result = git_wrapper.push("origin", "main")

        assert result.up_to_date
        assert result.success

    def test_push_to_nonexistent_remote_fails(self, mock_repo: Path):
        """Test that push to nonexistent remote fails."""
        git_wrapper = GitWrapper(mock_repo)

        with pytest.raises(GitOperationError):
            git_wrapper.push("nonexistent")

    def test_push_nonexistent_branch_fails(self, repo_with_remote: Path):
        """Test that push of nonexistent branch fails."""
        git_wrapper = GitWrapper(repo_with_remote)

        with pytest.raises(GitOperationError):
            git_wrapper.push("origin", "nonexistent-branch")


class TestPull:
    """Test pull operations."""

    def test_pull_up_to_date(self, repo_with_remote: Path, bare_remote: Path):
        """Test pull when already up to date."""
        git_wrapper = GitWrapper(repo_with_remote)

        # Push first to create remote branch
        git_wrapper.push("origin", "main")

        result = git_wrapper.pull("origin", "main")

        assert result.up_to_date
        assert result.success

    def test_pull_fast_forward(self, repo_with_remote: Path, bare_remote: Path):
        """Test pull when fast-forward is possible.

        Since we push and immediately pull from the same repo,
        we just verify the pull operation works without errors.
        """
        git_wrapper = GitWrapper(repo_with_remote)

        # Push to create remote branch
        git_wrapper.push("origin", "main")

        # Pull should show up-to-date since we just pushed
        result = git_wrapper.pull("origin", "main")

        # Either fast-forward (if new commits) or up-to-date (if same)
        assert result.success
        assert result.fast_forward or result.up_to_date


class TestAheadBehind:
    """Test ahead/behind calculation."""

    def test_get_ahead_behind_no_upstream(self, mock_repo: Path):
        """Test ahead/behind when no upstream is set."""
        git_wrapper = GitWrapper(mock_repo)

        ahead, behind = git_wrapper.get_ahead_behind()

        assert ahead == 0
        assert behind == 0

    def test_get_ahead_behind_with_upstream(self, tmp_path: Path):
        """Test ahead/behind with upstream."""
        bare_path = tmp_path / "remote.git"
        repo_path = tmp_path / "local"
        repo_path.mkdir()

        # Create bare remote
        pygit2.init_repository(str(bare_path), bare=True)

        # Init local repo
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test"
        repo.config["user.email"] = "test@test.com"
        repo.remotes.create("origin", str(bare_path))

        # Create initial commit
        (repo_path / "README.md").write_text("# Test")
        repo.index.add("README.md")
        repo.index.write()
        tree = repo.index.write_tree()
        sig = pygit2.Signature("Test", "test@test.com")
        repo.create_commit("HEAD", sig, sig, "Initial", tree, [])

        # Get current branch name and push
        current_branch = repo.head.shorthand
        remote = repo.remotes["origin"]
        remote.push([f"refs/heads/{current_branch}:refs/heads/{current_branch}"])
        remote.fetch()

        # Set upstream
        branch = repo.branches.get(current_branch)
        remote_branch = repo.branches.remote.get(f"origin/{current_branch}")
        branch.upstream = remote_branch

        # Create new commit locally
        (repo_path / "new.txt").write_text("new content")
        repo.index.add("new.txt")
        repo.index.write()
        tree = repo.index.write_tree()
        parent = repo.head.peel()
        repo.create_commit("HEAD", sig, sig, "Add new file", tree, [parent.id])

        # Check ahead/behind using GitWrapper
        git_wrapper = GitWrapper(repo_path)
        ahead, behind = git_wrapper.get_ahead_behind(current_branch)

        assert ahead == 1
        assert behind == 0


class TestSetUpstream:
    """Test upstream setting."""

    def test_set_upstream(self, repo_with_remote: Path, bare_remote: Path):
        """Test setting upstream branch."""
        git_wrapper = GitWrapper(repo_with_remote)

        # Push first to create remote branch
        git_wrapper.push("origin", "main")

        # Fetch to get remote refs
        git_wrapper.fetch("origin")

        git_wrapper.set_upstream("main", "origin/main")

        # Verify upstream is set
        repo = pygit2.Repository(str(repo_with_remote))
        branch = repo.branches.get("main")
        assert branch.upstream is not None

    def test_set_upstream_nonexistent_branch_fails(self, mock_repo: Path):
        """Test that setting upstream for nonexistent branch fails."""
        git_wrapper = GitWrapper(mock_repo)

        with pytest.raises(BranchNotFoundError):
            git_wrapper.set_upstream("nonexistent", "origin/main")


class TestRemoteModels:
    """Test remote result models."""

    def test_fetch_result_summary(self):
        """Test FetchResult summary property."""
        from pygitmerge.models.remote import FetchResult

        result = FetchResult(
            remote="origin",
            new_refs=["refs/remotes/origin/feature"],
            updated_refs=["refs/remotes/origin/main"],
        )

        assert "1 new" in result.summary
        assert "1 updated" in result.summary
        assert result.has_updates

    def test_fetch_result_up_to_date(self):
        """Test FetchResult when up to date."""
        from pygitmerge.models.remote import FetchResult

        result = FetchResult(remote="origin")

        assert result.summary == "Already up to date"
        assert not result.has_updates

    def test_push_result_success(self):
        """Test PushResult success property."""
        from pygitmerge.models.remote import PushResult

        result = PushResult(
            remote="origin",
            branch="main",
            old_sha="abc1234" * 5,
            new_sha="def5678" * 5,
        )

        assert result.success
        assert "abc1234" in result.summary
        assert "def5678" in result.summary

    def test_push_result_rejected(self):
        """Test PushResult when rejected."""
        from pygitmerge.models.remote import PushResult

        result = PushResult(
            remote="origin",
            branch="main",
            rejected=True,
            message="non-fast-forward",
        )

        assert not result.success
        assert "Rejected" in result.summary

    def test_pull_result_conflicts(self):
        """Test PullResult with conflicts."""
        from pygitmerge.models.remote import FetchResult, PullResult

        result = PullResult(
            fetch_result=FetchResult(remote="origin"),
            conflicts=["file1.txt", "file2.txt"],
        )

        assert result.has_conflicts
        assert not result.success
        assert "2 file" in result.summary

    def test_transfer_progress(self):
        """Test TransferProgress model."""
        from pygitmerge.models.remote import TransferProgress

        progress = TransferProgress(
            total_objects=100,
            received_objects=50,
            received_bytes=1024 * 1024,  # 1MB
        )

        assert progress.percent_complete == 50
        assert progress.received_kb == 1024
        assert progress.received_mb == 1.0
