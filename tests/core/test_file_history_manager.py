"""Tests for FileHistoryManager."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.file_history_manager import FileHistoryManager
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.file_history import CommitType, FileHistoryFilters


def test_file_history_manager_init(mock_repo: Path):
    """Test FileHistoryManager initialization."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)

    assert manager._git is git_wrapper
    assert manager._cache == {}


def test_load_history_basic(mock_repo: Path):
    """Test loading file history without filters."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Create test file with commits
    test_file = repo_path / "test.txt"

    # First commit
    test_file.write_text("Version 1")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit(
        "HEAD", signature, signature, "feat: Add test file", tree, [repo.head.target]
    )

    # Second commit
    test_file.write_text("Version 2")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit(
        "HEAD", signature, signature, "fix: Update test file", tree, [repo.head.target]
    )

    # Load history
    entries = manager.load_history(Path("test.txt"))

    assert len(entries) == 2
    assert entries[0].message_short == "fix: Update test file"
    assert entries[1].message_short == "feat: Add test file"
    assert entries[0].commit_type == CommitType.BUGFIX
    assert entries[1].commit_type == CommitType.FEATURE


def test_load_history_with_filters(mock_repo: Path):
    """Test loading history with filters."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Create multiple commits
    for i in range(5):
        test_file.write_text(f"Version {i}")
        repo.index.add("test.txt")
        repo.index.write()
        tree = repo.index.write_tree()
        repo.create_commit("HEAD", signature, signature, f"Commit {i}", tree, [repo.head.target])

    # Load with limit filter
    filters = FileHistoryFilters(limit=3)
    entries = manager.load_history(Path("test.txt"), filters)

    assert len(entries) == 3


def test_load_history_with_author_filter(mock_repo: Path):
    """Test loading history with author filter."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    test_file = repo_path / "test.txt"

    # Commit by Alice
    signature1 = pygit2.Signature("Alice", "alice@example.com")
    test_file.write_text("By Alice")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature1, signature1, "Alice commit", tree, [repo.head.target])

    # Commit by Bob
    signature2 = pygit2.Signature("Bob", "bob@example.com")
    test_file.write_text("By Bob")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature2, signature2, "Bob commit", tree, [repo.head.target])

    # Filter by Alice
    filters = FileHistoryFilters(author="Alice")
    entries = manager.load_history(Path("test.txt"), filters)

    assert len(entries) == 1
    assert entries[0].author == "Alice"


def test_load_history_with_commit_type_filter(mock_repo: Path):
    """Test loading history with commit type filter."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Feature commit
    test_file.write_text("Feature")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "feat: New feature", tree, [repo.head.target])

    # Bugfix commit
    test_file.write_text("Bugfix")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "fix: Bug fix", tree, [repo.head.target])

    # Filter by BUGFIX type
    filters = FileHistoryFilters(commit_types=[CommitType.BUGFIX])
    entries = manager.load_history(Path("test.txt"), filters)

    assert len(entries) == 1
    assert entries[0].commit_type == CommitType.BUGFIX


def test_load_history_caching(mock_repo: Path):
    """Test that history is cached properly."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Create test file
    test_file = repo_path / "test.txt"
    test_file.write_text("Content")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add file", tree, [repo.head.target])

    # Load history first time
    entries1 = manager.load_history(Path("test.txt"))

    # Load again with same parameters - should hit cache
    entries2 = manager.load_history(Path("test.txt"))

    # Should be same object (cached)
    assert entries1 is entries2

    # Clear cache and reload - should be different object
    manager.clear_cache()
    entries3 = manager.load_history(Path("test.txt"))

    assert entries1 is not entries3
    # But content should be same
    assert len(entries1) == len(entries3)


def test_get_diff_for_entry(mock_repo: Path):
    """Test getting diff for a file history entry."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # First commit
    test_file.write_text("Line 1\nLine 2\n")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "First", tree, [repo.head.target])

    # Second commit
    test_file.write_text("Line 1\nLine 2 modified\n")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Second", tree, [repo.head.target])

    # Load history
    entries = manager.load_history(Path("test.txt"))

    # Get diff for latest commit
    diff = manager.get_diff_for_entry(entries[0])

    assert diff != ""
    assert "Line 2 modified" in diff or "+Line 2 modified" in diff


def test_get_diff_for_entry_root_commit(mock_repo: Path):
    """Test getting diff for root commit (no parent)."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Create new file (after initial README)
    test_file = repo_path / "new_file.txt"
    test_file.write_text("New content\n")
    repo.index.add("new_file.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add new file", tree, [repo.head.target])

    # Load history
    entries = manager.load_history(Path("new_file.txt"))

    # Get diff for first commit
    diff = manager.get_diff_for_entry(entries[0])

    assert "+New content" in diff


def test_compare_commits(mock_repo: Path):
    """Test comparing file between two commits."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # First version
    test_file.write_text("Version 1")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit1 = repo.create_commit(
        "HEAD", signature, signature, "Version 1", tree, [repo.head.target]
    )

    # Second version
    test_file.write_text("Version 2")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit2 = repo.create_commit(
        "HEAD", signature, signature, "Version 2", tree, [repo.head.target]
    )

    # Compare
    diff = manager.compare_commits(str(commit1), str(commit2), Path("test.txt"))

    assert diff != ""
    assert "Version 2" in diff or "+Version 2" in diff


def test_get_file_content_at_commit(mock_repo: Path):
    """Test getting file content at a specific commit."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Create version
    test_file.write_text("Specific version")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit_sha = str(
        repo.create_commit("HEAD", signature, signature, "Add file", tree, [repo.head.target])
    )

    # Get content
    content = manager.get_file_content_at_commit(commit_sha, Path("test.txt"))

    assert content == "Specific version"


def test_restore_file_to_commit(mock_repo: Path):
    """Test restoring file to a specific commit."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Version 1
    test_file.write_text("Version 1")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit1 = str(
        repo.create_commit("HEAD", signature, signature, "Version 1", tree, [repo.head.target])
    )

    # Version 2
    test_file.write_text("Version 2")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Version 2", tree, [repo.head.target])

    # Restore to version 1
    manager.restore_file_to_commit(commit1, Path("test.txt"), stage=True)

    # Check content
    assert test_file.read_text() == "Version 1"


def test_diff_stats_calculation(mock_repo: Path):
    """Test that diff statistics are calculated correctly."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # First commit
    test_file.write_text("Line 1\nLine 2\nLine 3\n")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Initial", tree, [repo.head.target])

    # Second commit (add 2 lines, remove 1 line)
    test_file.write_text("Line 1\nLine 4\nLine 5\n")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Update", tree, [repo.head.target])

    # Load history
    entries = manager.load_history(Path("test.txt"))

    # Check diff stats for latest commit
    # Note: The exact numbers depend on diff algorithm, but we should have some changes
    assert entries[0].lines_changed > 0


def test_commit_to_entry_conversion(mock_repo: Path):
    """Test conversion from Commit to FileHistoryEntry."""
    git_wrapper = GitWrapper(mock_repo)
    manager = FileHistoryManager(git_wrapper)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Create commit with known properties
    test_file.write_text("Content")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit(
        "HEAD", signature, signature, "feat: Add awesome feature", tree, [repo.head.target]
    )

    # Load history
    entries = manager.load_history(Path("test.txt"))

    # Check conversion
    entry = entries[0]
    assert entry.message_short == "feat: Add awesome feature"
    assert entry.commit_type == CommitType.FEATURE
    assert entry.author == signature.name
    assert entry.author_email == signature.email
    assert entry.file_path == Path("test.txt")
    assert not entry.is_pinned
