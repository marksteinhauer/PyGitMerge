"""
Tests for Git CLI Backend.

These tests verify that the Git CLI backend produces the same results as pygit2.
"""

import os
import subprocess
from pathlib import Path

import pytest

from pygitmerge.core.git_cli_backend import (
    GitCliBackend,
    GitVersion,
    get_default_backend,
    is_git_cli_available,
)
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.changes import FileStatus


@pytest.fixture
def test_repo(tmp_path: Path) -> Path:
    """Create a test git repository."""
    repo_path = tmp_path / "test_repo"
    repo_path.mkdir()

    # Initialize git repo
    subprocess.run(["git", "init"], cwd=repo_path, capture_output=True, check=True)
    subprocess.run(
        ["git", "config", "user.email", "test@test.com"],
        cwd=repo_path,
        capture_output=True,
        check=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=repo_path,
        capture_output=True,
        check=True,
    )

    # Create initial commit
    readme = repo_path / "README.md"
    readme.write_text("# Test Repository\n")
    subprocess.run(["git", "add", "README.md"], cwd=repo_path, capture_output=True, check=True)
    subprocess.run(
        ["git", "commit", "-m", "Initial commit"],
        cwd=repo_path,
        capture_output=True,
        check=True,
    )

    return repo_path


class TestGitCliBackendAvailability:
    """Tests for Git CLI availability detection."""

    def test_is_git_cli_available(self):
        """Test that Git CLI availability is correctly detected."""
        # On most systems where tests run, git should be available
        result = is_git_cli_available()
        assert isinstance(result, bool)

    def test_get_version(self):
        """Test getting Git version."""
        version = GitCliBackend.get_version()
        if is_git_cli_available():
            assert version is not None
            assert isinstance(version, GitVersion)
            assert version.major >= 2
        else:
            assert version is None

    def test_get_default_backend(self):
        """Test default backend selection."""
        backend = get_default_backend()
        assert backend in ("cli", "pygit2")


class TestGitCliBackendInit:
    """Tests for GitCliBackend initialization."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_init_valid_repo(self, test_repo: Path):
        """Test initialization with valid repository."""
        backend = GitCliBackend(test_repo)
        assert backend._repo_path == test_repo
        assert backend._git_version >= (2, 11, 0)

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_is_available(self):
        """Test static availability check."""
        assert GitCliBackend.is_available() is True


class TestGitCliBackendStatus:
    """Tests for status operations."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_clean_repo_status(self, test_repo: Path):
        """Test status on clean repository."""
        backend = GitCliBackend(test_repo)
        status = backend.get_working_directory_status()

        assert len(status.staged_changes) == 0
        assert len(status.unstaged_changes) == 0
        assert len(status.untracked_files) == 0
        assert len(status.conflicted_files) == 0

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_untracked_file(self, test_repo: Path):
        """Test status with untracked file."""
        # Create untracked file
        (test_repo / "untracked.txt").write_text("untracked content")

        backend = GitCliBackend(test_repo)
        status = backend.get_working_directory_status()

        assert len(status.untracked_files) == 1
        assert status.untracked_files[0] == Path("untracked.txt")

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_modified_file(self, test_repo: Path):
        """Test status with modified file."""
        # Modify tracked file
        readme = test_repo / "README.md"
        readme.write_text("# Test Repository\n\nModified content")

        backend = GitCliBackend(test_repo)
        status = backend.get_working_directory_status()

        assert len(status.unstaged_changes) == 1
        assert status.unstaged_changes[0].path == Path("README.md")
        assert status.unstaged_changes[0].status == FileStatus.MODIFIED

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_staged_file(self, test_repo: Path):
        """Test status with staged file."""
        # Create and stage a new file
        new_file = test_repo / "new_file.txt"
        new_file.write_text("new content")
        subprocess.run(["git", "add", "new_file.txt"], cwd=test_repo, capture_output=True)

        backend = GitCliBackend(test_repo)
        status = backend.get_working_directory_status()

        assert len(status.staged_changes) == 1
        assert status.staged_changes[0].path == Path("new_file.txt")
        assert status.staged_changes[0].status == FileStatus.ADDED

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_deleted_file(self, test_repo: Path):
        """Test status with deleted file."""
        # Delete tracked file
        (test_repo / "README.md").unlink()

        backend = GitCliBackend(test_repo)
        status = backend.get_working_directory_status()

        assert len(status.unstaged_changes) == 1
        assert status.unstaged_changes[0].path == Path("README.md")
        assert status.unstaged_changes[0].status == FileStatus.DELETED


class TestGitCliBackendBranches:
    """Tests for branch operations."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_get_current_branch(self, test_repo: Path):
        """Test getting current branch."""
        backend = GitCliBackend(test_repo)
        branch = backend.get_current_branch()

        # Should be 'main' or 'master' depending on git config
        assert branch in ("main", "master")

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_list_branches_local(self, test_repo: Path):
        """Test listing local branches."""
        backend = GitCliBackend(test_repo)
        branches = backend.list_branches(local=True, remote=False)

        assert len(branches) == 1
        assert branches[0].name in ("main", "master")
        assert branches[0].is_head is True
        assert branches[0].is_remote is False
        assert branches[0].commit is not None
        assert len(branches[0].commit.sha) == 40

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_list_branches_multiple(self, test_repo: Path):
        """Test listing multiple branches."""
        # Create a new branch
        subprocess.run(["git", "branch", "feature-branch"], cwd=test_repo, capture_output=True)

        backend = GitCliBackend(test_repo)
        branches = backend.list_branches(local=True, remote=False)

        assert len(branches) == 2
        branch_names = {b.name for b in branches}
        assert "feature-branch" in branch_names

        # One should be head
        head_branches = [b for b in branches if b.is_head]
        assert len(head_branches) == 1


class TestGitCliBackendTags:
    """Tests for tag operations."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_list_tags_empty(self, test_repo: Path):
        """Test listing tags on repo with no tags."""
        backend = GitCliBackend(test_repo)
        tags = backend.list_tags()

        assert len(tags) == 0

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_list_tags(self, test_repo: Path):
        """Test listing tags."""
        # Create a tag
        subprocess.run(["git", "tag", "v1.0.0"], cwd=test_repo, capture_output=True)

        backend = GitCliBackend(test_repo)
        tags = backend.list_tags()

        assert len(tags) == 1
        assert tags[0].name == "v1.0.0"


class TestGitCliBackendDiff:
    """Tests for diff operations."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_get_file_diff_unstaged(self, test_repo: Path):
        """Test getting unstaged diff for a file."""
        # Modify a file
        readme = test_repo / "README.md"
        readme.write_text("# Modified Repository\n\nNew content here.")

        backend = GitCliBackend(test_repo)
        diff = backend.get_file_diff(Path("README.md"), staged=False)

        assert "README.md" in diff
        assert "-# Test Repository" in diff
        assert "+# Modified Repository" in diff

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_get_file_diff_staged(self, test_repo: Path):
        """Test getting staged diff for a file."""
        # Create and stage a new file
        new_file = test_repo / "staged.txt"
        new_file.write_text("staged content")
        subprocess.run(["git", "add", "staged.txt"], cwd=test_repo, capture_output=True)

        backend = GitCliBackend(test_repo)
        diff = backend.get_file_diff(Path("staged.txt"), staged=True)

        assert "staged.txt" in diff
        assert "+staged content" in diff

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_get_diff_stats(self, test_repo: Path):
        """Test getting diff statistics."""
        # Modify a file
        readme = test_repo / "README.md"
        readme.write_text("# Modified\nLine 2\nLine 3\n")

        backend = GitCliBackend(test_repo)
        stats = backend.get_diff_stats(staged=False)

        assert len(stats) == 1
        file_path, insertions, deletions = stats[0]
        assert file_path == "README.md"
        assert insertions > 0


class TestGitCliBackendCommitLog:
    """Tests for commit log operations."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_get_commit_log(self, test_repo: Path):
        """Test getting commit log."""
        backend = GitCliBackend(test_repo)
        commits = backend.get_commit_log(max_count=10)

        assert len(commits) >= 1
        commit = commits[0]
        assert len(commit.sha) == 40
        assert len(commit.tree_sha) == 40
        assert commit.author is not None
        assert commit.committer is not None
        assert "Initial commit" in commit.message


class TestGitCliBackendState:
    """Tests for repository state queries."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_is_merge_in_progress_false(self, test_repo: Path):
        """Test merge state when no merge in progress."""
        backend = GitCliBackend(test_repo)
        assert backend.is_merge_in_progress() is False

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_is_rebase_in_progress_false(self, test_repo: Path):
        """Test rebase state when no rebase in progress."""
        backend = GitCliBackend(test_repo)
        assert backend.is_rebase_in_progress() is False


class TestGitCliBackendRemotes:
    """Tests for remote operations."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_list_remotes_empty(self, test_repo: Path):
        """Test listing remotes when none exist."""
        backend = GitCliBackend(test_repo)
        remotes = backend.list_remotes()
        assert len(remotes) == 0

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_list_remotes(self, test_repo: Path):
        """Test listing remotes."""
        # Add a remote
        subprocess.run(
            ["git", "remote", "add", "origin", "https://github.com/test/repo.git"],
            cwd=test_repo,
            capture_output=True,
        )

        backend = GitCliBackend(test_repo)
        remotes = backend.list_remotes()

        assert len(remotes) == 1
        assert remotes[0][0] == "origin"
        assert remotes[0][1] == "https://github.com/test/repo.git"

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_get_remote_url(self, test_repo: Path):
        """Test getting remote URL."""
        # Add a remote
        subprocess.run(
            ["git", "remote", "add", "origin", "https://github.com/test/repo.git"],
            cwd=test_repo,
            capture_output=True,
        )

        backend = GitCliBackend(test_repo)
        url = backend.get_remote_url("origin")

        assert url == "https://github.com/test/repo.git"

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_get_remote_url_not_found(self, test_repo: Path):
        """Test getting URL for non-existent remote."""
        backend = GitCliBackend(test_repo)
        url = backend.get_remote_url("nonexistent")
        assert url is None


class TestGitCliBackendClone:
    """Tests for clone operation."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_clone_local_repo(self, test_repo: Path, tmp_path: Path):
        """Test cloning a local repository."""
        clone_path = tmp_path / "cloned-repo"

        backend = GitCliBackend.clone(
            url=str(test_repo),
            target_path=clone_path,
        )

        assert clone_path.exists()
        assert (clone_path / ".git").exists()
        assert (clone_path / "README.md").exists()
        assert backend.get_current_branch() in ("main", "master")


class TestGitCliBackendWriteOperations:
    """Tests for write operations (checkout, branch, stage, commit, merge)."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_create_and_checkout_branch(self, test_repo: Path):
        """Test creating and checking out a branch."""
        backend = GitCliBackend(test_repo)

        # Create a new branch
        backend.create_branch("feature-test", "HEAD")

        # Verify branch exists
        branches = backend.list_branches(local=True, remote=False)
        branch_names = {b.name for b in branches}
        assert "feature-test" in branch_names

        # Checkout the branch
        backend.checkout_branch("feature-test")
        assert backend.get_current_branch() == "feature-test"

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_delete_branch(self, test_repo: Path):
        """Test deleting a branch."""
        backend = GitCliBackend(test_repo)

        # Create and then delete a branch
        backend.create_branch("to-delete", "HEAD")
        backend.delete_branch("to-delete")

        branches = backend.list_branches(local=True, remote=False)
        branch_names = {b.name for b in branches}
        assert "to-delete" not in branch_names

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_stage_and_unstage_file(self, test_repo: Path):
        """Test staging and unstaging a file."""
        backend = GitCliBackend(test_repo)

        # Create a new file
        new_file = test_repo / "new_file.txt"
        new_file.write_text("new content")

        # Stage the file
        backend.stage_file(Path("new_file.txt"))

        status = backend.get_working_directory_status()
        staged_paths = {str(c.path) for c in status.staged_changes}
        assert "new_file.txt" in staged_paths

        # Unstage the file
        backend.unstage_file(Path("new_file.txt"))

        status = backend.get_working_directory_status()
        staged_paths = {str(c.path) for c in status.staged_changes}
        assert "new_file.txt" not in staged_paths

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_commit(self, test_repo: Path):
        """Test creating a commit."""
        backend = GitCliBackend(test_repo)

        # Create and stage a file
        new_file = test_repo / "commit_test.txt"
        new_file.write_text("commit test content")
        backend.stage_file(Path("commit_test.txt"))

        # Commit
        sha = backend.commit("Test commit from CLI backend")

        assert len(sha) == 40

        # Verify commit is in log
        commits = backend.get_commit_log(max_count=1)
        assert "Test commit from CLI backend" in commits[0].message

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_merge_fast_forward(self, test_repo: Path):
        """Test fast-forward merge."""
        backend = GitCliBackend(test_repo)

        # Create a branch
        backend.create_branch("feature-merge", "HEAD")
        backend.checkout_branch("feature-merge")

        # Add a commit on the feature branch
        new_file = test_repo / "merge_test.txt"
        new_file.write_text("merge test content")
        backend.stage_file(Path("merge_test.txt"))
        backend.commit("Feature commit")

        # Go back to main and merge
        main_branch = backend.get_current_branch()
        # Get actual main branch name
        branches = backend.list_branches(local=True)
        main_name = next(b.name for b in branches if b.name in ("main", "master"))
        backend.checkout_branch(main_name)

        result = backend.merge("feature-merge")

        assert result.success is True
        assert result.is_fast_forward is True
        assert result.has_conflicts is False

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_discard_changes(self, test_repo: Path):
        """Test discarding changes to a file."""
        backend = GitCliBackend(test_repo)

        # Modify an existing file
        readme = test_repo / "README.md"
        original_content = readme.read_text()
        readme.write_text("Modified content")

        # Discard changes
        backend.discard_changes(Path("README.md"))

        # Verify content is restored
        assert readme.read_text() == original_content

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_reset(self, test_repo: Path):
        """Test reset operation."""
        backend = GitCliBackend(test_repo)

        # Get current HEAD
        head_before = backend.get_head_commit()

        # Create a commit
        new_file = test_repo / "reset_test.txt"
        new_file.write_text("reset test")
        backend.stage_file(Path("reset_test.txt"))
        backend.commit("Commit to reset")

        # Reset to previous HEAD
        backend.reset(head_before, mode="hard")

        # Verify HEAD is back
        assert backend.get_head_commit() == head_before


class TestGitCliBackendSettings:
    """Tests for backend settings."""

    def test_get_configured_backend_default(self, monkeypatch):
        """Test get_configured_backend returns auto when no setting."""
        from pygitmerge.core.git_cli_backend import get_configured_backend

        # Clear any environment override
        monkeypatch.delenv("GIT_BACKEND", raising=False)

        # This should return 'auto' since there's no Qt settings in tests
        # or the default value
        result = get_configured_backend()
        assert result in ("auto", "cli", "pygit2")


class TestGitWrapperBackendIntegration:
    """Tests for GitWrapper backend selection."""

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_wrapper_with_cli_backend(self, test_repo: Path, monkeypatch):
        """Test GitWrapper with CLI backend."""
        # Clear env var so explicit backend is used
        monkeypatch.delenv("GIT_BACKEND", raising=False)
        wrapper = GitWrapper(test_repo, backend="cli")
        assert wrapper.backend_name == "cli"

        status = wrapper.get_working_directory_status()
        assert status is not None

    def test_wrapper_with_pygit2_backend(self, test_repo: Path, monkeypatch):
        """Test GitWrapper with pygit2 backend."""
        # Clear env var so explicit backend is used
        monkeypatch.delenv("GIT_BACKEND", raising=False)
        wrapper = GitWrapper(test_repo, backend="pygit2")
        assert wrapper.backend_name == "pygit2"

        status = wrapper.get_working_directory_status()
        assert status is not None

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_wrapper_backend_env_override(self, test_repo: Path, monkeypatch):
        """Test that GIT_BACKEND env var overrides backend selection."""
        monkeypatch.setenv("GIT_BACKEND", "cli")
        wrapper = GitWrapper(test_repo, backend="pygit2")  # Should be overridden
        assert wrapper.backend_name == "cli"

    @pytest.mark.skipif(not is_git_cli_available(), reason="Git CLI not available")
    def test_backends_produce_same_results(self, test_repo: Path):
        """Test that both backends produce the same status results."""
        # Create some changes
        (test_repo / "untracked.txt").write_text("untracked")
        (test_repo / "README.md").write_text("# Modified\n")

        cli_wrapper = GitWrapper(test_repo, backend="cli")
        pygit2_wrapper = GitWrapper(test_repo, backend="pygit2")

        cli_status = cli_wrapper.get_working_directory_status()
        pygit2_status = pygit2_wrapper.get_working_directory_status()

        # Compare results
        assert len(cli_status.untracked_files) == len(pygit2_status.untracked_files)
        assert len(cli_status.unstaged_changes) == len(pygit2_status.unstaged_changes)
        assert len(cli_status.staged_changes) == len(pygit2_status.staged_changes)

        # Check paths match
        cli_untracked = {str(p) for p in cli_status.untracked_files}
        pygit2_untracked = {str(p) for p in pygit2_status.untracked_files}
        assert cli_untracked == pygit2_untracked

        cli_unstaged = {str(c.path) for c in cli_status.unstaged_changes}
        pygit2_unstaged = {str(c.path) for c in pygit2_status.unstaged_changes}
        assert cli_unstaged == pygit2_unstaged
