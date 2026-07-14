"""Tests for GitWrapper commit operations (create, amend, reword)."""

import pytest
import pygit2
from pathlib import Path

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.core.exceptions import GitOperationError


class TestCommitReword:
    """Tests for reword_commit_message functionality."""

    def test_reword_head_commit_success(self, tmp_path):
        """Test successfully rewording the HEAD commit."""
        # Initialize repo
        repo_path = tmp_path / "test_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test User"
        repo.config["user.email"] = "test@example.com"
        git = GitWrapper(repo_path)

        # Create initial commit
        test_file = repo_path / "test.txt"
        test_file.write_text("Hello World\n")
        git.stage_file(Path("test.txt"))
        sha1 = git.create_commit("Initial commit message")

        # Verify original message
        commit_before = git.get_commit(sha1)
        assert commit_before.message == "Initial commit message"

        # Reword the HEAD commit
        new_message = "Updated commit message"
        git.reword_commit_message(sha1, new_message)

        # Get current HEAD and verify new message
        repo = pygit2.Repository(str(repo_path))
        new_head_sha = str(repo.head.target)
        head_commit = git.get_commit(new_head_sha)

        # Git adds a newline, so strip for comparison
        assert head_commit.message.strip() == new_message

        # SHA should have changed (new commit)
        assert new_head_sha != sha1

    def test_reword_head_commit_with_short_sha(self, tmp_path):
        """Test rewording HEAD commit using short SHA."""
        repo_path = tmp_path / "test_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test User"
        repo.config["user.email"] = "test@example.com"
        git = GitWrapper(repo_path)

        # Create commit
        test_file = repo_path / "test.txt"
        test_file.write_text("Content\n")
        git.stage_file(Path("test.txt"))
        full_sha = git.create_commit("Original message")
        short_sha = full_sha[:7]

        # Reword using short SHA
        git.reword_commit_message(short_sha, "New message")

        # Verify it worked
        repo = pygit2.Repository(str(repo_path))
        head_commit = git.get_commit(str(repo.head.target))
        assert head_commit.message.strip() == "New message"

    def test_reword_non_head_commit_raises_error(self, tmp_path):
        """Test that rewording non-HEAD commits raises ValueError."""
        repo_path = tmp_path / "test_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test User"
        repo.config["user.email"] = "test@example.com"
        git = GitWrapper(repo_path)

        # Create two commits
        test_file = repo_path / "test.txt"
        test_file.write_text("First\n")
        git.stage_file(Path("test.txt"))
        first_sha = git.create_commit("First commit")

        test_file.write_text("Second\n")
        git.stage_file(Path("test.txt"))
        git.create_commit("Second commit")

        # Try to reword the first (non-HEAD) commit
        with pytest.raises(ValueError) as exc_info:
            git.reword_commit_message(first_sha, "Updated first commit")

        assert "interactive rebase" in str(exc_info.value).lower()

    def test_reword_preserves_file_content(self, tmp_path):
        """Test that rewording only changes message, not file content."""
        repo_path = tmp_path / "test_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test User"
        repo.config["user.email"] = "test@example.com"
        git = GitWrapper(repo_path)

        # Create commit with specific content
        test_file = repo_path / "test.txt"
        original_content = "Important content\nDo not change\n"
        test_file.write_text(original_content)
        git.stage_file(Path("test.txt"))
        sha = git.create_commit("Original message")

        # Reword the commit
        git.reword_commit_message(sha, "New message")

        # Verify file content is unchanged
        assert test_file.read_text() == original_content

    def test_reword_multiline_message(self, tmp_path):
        """Test rewording with multiline commit message."""
        repo_path = tmp_path / "test_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test User"
        repo.config["user.email"] = "test@example.com"
        git = GitWrapper(repo_path)

        # Create commit
        test_file = repo_path / "test.txt"
        test_file.write_text("Content\n")
        git.stage_file(Path("test.txt"))
        sha = git.create_commit("Single line")

        # Reword with multiline message
        multiline_msg = "Feature: Add new capability\n\nThis commit adds:\n- Feature A\n- Feature B"
        git.reword_commit_message(sha, multiline_msg)

        # Verify multiline message
        repo = pygit2.Repository(str(repo_path))
        head_commit = git.get_commit(str(repo.head.target))
        assert head_commit.message.strip() == multiline_msg


class TestCommitRewordEdgeCases:
    """Edge case tests for reword functionality."""

    def test_reword_empty_message_fails(self, tmp_path):
        """Test that empty message raises error."""
        repo_path = tmp_path / "test_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test User"
        repo.config["user.email"] = "test@example.com"
        git = GitWrapper(repo_path)

        # Create commit
        test_file = repo_path / "test.txt"
        test_file.write_text("Content\n")
        git.stage_file(Path("test.txt"))
        sha = git.create_commit("Original")

        # Empty message should fail (git requires a message)
        with pytest.raises(GitOperationError):
            git.reword_commit_message(sha, "")

    def test_reword_special_characters_in_message(self, tmp_path):
        """Test rewording with special characters."""
        repo_path = tmp_path / "test_repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))
        repo.config["user.name"] = "Test User"
        repo.config["user.email"] = "test@example.com"
        git = GitWrapper(repo_path)

        # Create commit
        test_file = repo_path / "test.txt"
        test_file.write_text("Content\n")
        git.stage_file(Path("test.txt"))
        sha = git.create_commit("Original")

        # Message with special characters
        special_msg = "Fix: Handle 'quotes' and \"double quotes\" & symbols <>"
        git.reword_commit_message(sha, special_msg)

        # Verify it worked
        repo = pygit2.Repository(str(repo_path))
        head_commit = git.get_commit(str(repo.head.target))
        assert head_commit.message.strip() == special_msg
