"""Tests for GitWrapper clone operation."""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.core.exceptions import GitOperationError


@pytest.fixture
def source_repo(tmp_path):
    """Create a source repository to clone from."""
    source_path = tmp_path / "source"
    source_path.mkdir()

    repo = pygit2.init_repository(str(source_path))
    repo.config["user.name"] = "Test User"
    repo.config["user.email"] = "test@example.com"

    # Create initial commit
    (source_path / "README.md").write_text("# Test Repository")
    repo.index.add("README.md")
    repo.index.write()
    tree = repo.index.write_tree()
    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit("HEAD", sig, sig, "Initial commit", tree, [])

    return source_path


class TestClone:
    """Test clone operations."""

    def test_clone_local_repository(self, source_repo: Path, tmp_path: Path):
        """Test cloning a local repository."""
        target_path = tmp_path / "cloned"

        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        assert target_path.exists()
        assert (target_path / ".git").exists()
        assert (target_path / "README.md").exists()
        assert git_wrapper.repo_path == target_path

    def test_clone_creates_target_directory(self, source_repo: Path, tmp_path: Path):
        """Test that clone creates target directory if it doesn't exist."""
        target_path = tmp_path / "new_folder" / "cloned"

        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        assert target_path.exists()
        assert git_wrapper is not None

    def test_clone_non_empty_directory_fails(self, source_repo: Path, tmp_path: Path):
        """Test that clone fails if target directory is not empty."""
        target_path = tmp_path / "non_empty"
        target_path.mkdir()
        (target_path / "existing_file.txt").write_text("existing content")

        with pytest.raises(GitOperationError) as exc_info:
            GitWrapper.clone(str(source_repo), target_path)

        assert "not empty" in str(exc_info.value).lower()

    def test_clone_empty_directory_succeeds(self, source_repo: Path, tmp_path: Path):
        """Test that clone succeeds if target directory exists but is empty."""
        target_path = tmp_path / "empty_dir"
        target_path.mkdir()

        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        assert git_wrapper is not None
        assert (target_path / "README.md").exists()

    def test_clone_invalid_url_fails(self, tmp_path: Path):
        """Test that clone fails with invalid URL."""
        target_path = tmp_path / "cloned"

        with pytest.raises(GitOperationError):
            GitWrapper.clone("not_a_valid_url", target_path)

    def test_clone_nonexistent_repository_fails(self, tmp_path: Path):
        """Test that clone fails for non-existent local repository."""
        target_path = tmp_path / "cloned"
        nonexistent = tmp_path / "nonexistent_repo"

        with pytest.raises(GitOperationError):
            GitWrapper.clone(str(nonexistent), target_path)

    def test_clone_preserves_history(self, source_repo: Path, tmp_path: Path):
        """Test that clone preserves commit history."""
        # Add more commits to source
        repo = pygit2.Repository(str(source_repo))
        sig = pygit2.Signature("Test User", "test@example.com")

        (source_repo / "file1.txt").write_text("content1")
        repo.index.add("file1.txt")
        repo.index.write()
        tree = repo.index.write_tree()
        repo.create_commit("HEAD", sig, sig, "Second commit", tree, [repo.head.peel().id])

        (source_repo / "file2.txt").write_text("content2")
        repo.index.add("file2.txt")
        repo.index.write()
        tree = repo.index.write_tree()
        repo.create_commit("HEAD", sig, sig, "Third commit", tree, [repo.head.peel().id])

        # Clone
        target_path = tmp_path / "cloned"
        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        # Verify history - commits are in reverse chronological order
        commits = git_wrapper.list_commits()
        assert len(commits) >= 3
        # Check that all three commits exist (order may vary depending on branch)
        messages = [c.message_short for c in commits]
        assert "Initial commit" in messages
        assert "Second commit" in messages
        assert "Third commit" in messages

    def test_clone_sets_origin_remote(self, source_repo: Path, tmp_path: Path):
        """Test that clone sets up origin remote."""
        target_path = tmp_path / "cloned"

        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        remotes = git_wrapper.list_remotes()
        assert len(remotes) == 1
        assert remotes[0].name == "origin"
        assert str(source_repo) in remotes[0].url

    def test_clone_with_branches(self, source_repo: Path, tmp_path: Path):
        """Test cloning repository with multiple branches."""
        # Create branches in source
        repo = pygit2.Repository(str(source_repo))
        sig = pygit2.Signature("Test User", "test@example.com")

        # Create feature branch
        repo.branches.create("feature", repo.head.peel())

        # Add commit to feature branch
        repo.checkout(repo.branches.get("feature"))
        (source_repo / "feature.txt").write_text("feature content")
        repo.index.add("feature.txt")
        repo.index.write()
        tree = repo.index.write_tree()
        repo.create_commit("HEAD", sig, sig, "Feature commit", tree, [repo.head.peel().id])

        # Clone
        target_path = tmp_path / "cloned"
        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        # Check that we can access remote branches
        branches = git_wrapper.list_branches(local=True, remote=True)
        branch_names = [b.name for b in branches]

        # Should have local master/main and remote tracking branches
        assert any("origin" in b.full_name for b in branches if b.is_remote)


class TestCloneIntegration:
    """Integration tests for clone with real-world scenarios."""

    def test_clone_and_modify(self, source_repo: Path, tmp_path: Path):
        """Test cloning, modifying, and committing."""
        target_path = tmp_path / "cloned"

        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        # Modify a file
        (target_path / "README.md").write_text("# Modified Repository")
        git_wrapper.stage_file(Path("README.md"))
        git_wrapper.create_commit("Modify README")

        # Verify
        commits = git_wrapper.list_commits()
        assert len(commits) == 2
        assert commits[0].message_short == "Modify README"

    def test_clone_and_create_branch(self, source_repo: Path, tmp_path: Path):
        """Test cloning and creating a new branch."""
        target_path = tmp_path / "cloned"

        git_wrapper = GitWrapper.clone(str(source_repo), target_path)

        # Create new branch
        git_wrapper.create_branch("new-feature")
        git_wrapper.checkout_branch("new-feature")

        # Verify
        branches = git_wrapper.list_branches()
        assert any(b.name == "new-feature" and b.is_head for b in branches)
