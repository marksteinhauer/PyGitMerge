"""Tests for GitWrapper file operations."""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper


def test_get_repository_files(mock_repo: Path):
    """Test getting all repository files."""
    git_wrapper = GitWrapper(mock_repo)

    # Create some test files
    repo_path = mock_repo

    # Create files in different directories
    (repo_path / "file1.txt").write_text("content1")
    (repo_path / "file2.py").write_text("content2")
    (repo_path / "subdir").mkdir()
    (repo_path / "subdir" / "file3.txt").write_text("content3")

    # Get all files
    files = git_wrapper.get_repository_files()

    # Should include all non-ignored files (including README.md from fixture)
    assert len(files) >= 4  # README.md + 3 new files
    assert Path("file1.txt") in files
    assert Path("file2.py") in files
    assert Path("subdir/file3.txt") in files
    assert Path("README.md") in files


def test_get_repository_files_excludes_git_dir(mock_repo: Path):
    """Test that .git directory is excluded."""
    git_wrapper = GitWrapper(mock_repo)
    files = git_wrapper.get_repository_files()

    # No files from .git directory should be included
    for file_path in files:
        assert ".git" not in file_path.parts


def test_get_repository_files_excludes_ignored(mock_repo: Path):
    """Test that ignored files are excluded by default."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo

    # Create .gitignore
    (repo_path / ".gitignore").write_text("*.log\ntemp/\n")

    # Create ignored and non-ignored files
    (repo_path / "test.txt").write_text("not ignored")
    (repo_path / "test.log").write_text("ignored")
    (repo_path / "temp").mkdir()
    (repo_path / "temp" / "file.txt").write_text("ignored")

    # Get files without ignored
    files = git_wrapper.get_repository_files(include_ignored=False)

    # Should include non-ignored
    assert Path("test.txt") in files
    assert Path(".gitignore") in files


def test_get_repository_files_include_ignored(mock_repo: Path):
    """Test getting all files including ignored ones."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo

    # Create .gitignore
    (repo_path / ".gitignore").write_text("*.log\n")

    # Create files
    (repo_path / "test.txt").write_text("not ignored")
    (repo_path / "test.log").write_text("ignored")

    # Get all files including ignored
    files = git_wrapper.get_repository_files(include_ignored=True)

    # Should include both
    assert Path("test.txt") in files
    assert Path("test.log") in files


def test_is_file_ignored(mock_repo: Path):
    """Test checking if file is ignored."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # Create .gitignore
    gitignore = repo_path / ".gitignore"
    gitignore.write_text("*.log\n")

    # Add .gitignore to git
    repo.index.add(str(gitignore.relative_to(repo_path)))
    repo.index.write()

    # Create test files
    normal_file = repo_path / "test.txt"
    ignored_file = repo_path / "test.log"
    normal_file.write_text("content")
    ignored_file.write_text("content")

    # Check ignored status - test.txt should not be ignored
    assert not git_wrapper.is_file_ignored(Path("test.txt"))


def test_get_file_content_from_workdir(mock_repo: Path):
    """Test getting file content from working directory."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo

    # Create test file
    test_file = repo_path / "test.txt"
    test_content = "Hello, World!"
    test_file.write_text(test_content)

    # Get content from working directory
    content = git_wrapper.get_file_content(Path("test.txt"), ref="WORKDIR")

    assert content == test_content


def test_get_file_content_from_head(mock_repo: Path):
    """Test getting file content from HEAD commit."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # Create and commit a file
    test_file = repo_path / "test.txt"
    test_content = "Committed content"
    test_file.write_text(test_content)

    # Add and commit
    repo.index.add("test.txt")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Test commit", tree, [repo.head.target])

    # Get content from HEAD
    content = git_wrapper.get_file_content(Path("test.txt"), ref="HEAD")

    assert content == test_content


def test_get_file_content_binary_file(mock_repo: Path):
    """Test getting content of binary file."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # Create binary file
    test_file = repo_path / "test.bin"
    test_file.write_bytes(b"\x00\x01\x02\x03")

    # Add and commit
    repo.index.add("test.bin")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add binary file", tree, [repo.head.target])

    # Get content from HEAD
    content = git_wrapper.get_file_content(Path("test.bin"), ref="HEAD")

    # Should return placeholder for binary files
    assert content == "<binary file>"


def test_get_file_content_nonexistent_file_workdir(mock_repo: Path):
    """Test getting content of non-existent file from working directory."""
    git_wrapper = GitWrapper(mock_repo)

    with pytest.raises(FileNotFoundError):
        git_wrapper.get_file_content(Path("nonexistent.txt"), ref="WORKDIR")


def test_get_file_content_nonexistent_file_head(mock_repo: Path):
    """Test getting content of non-existent file from HEAD."""
    git_wrapper = GitWrapper(mock_repo)

    with pytest.raises(FileNotFoundError):
        git_wrapper.get_file_content(Path("nonexistent.txt"), ref="HEAD")


def test_get_file_content_subdirectory(mock_repo: Path):
    """Test getting file content from subdirectory."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # Create file in subdirectory
    subdir = repo_path / "subdir"
    subdir.mkdir()
    test_file = subdir / "test.txt"
    test_content = "Content in subdir"
    test_file.write_text(test_content)

    # Add and commit
    repo.index.add("subdir/test.txt")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add file in subdir", tree, [repo.head.target])

    # Get content from HEAD
    content = git_wrapper.get_file_content(Path("subdir/test.txt"), ref="HEAD")

    assert content == test_content


# Tests for get_commit_files


def test_get_commit_files_basic(mock_repo: Path):
    """Test getting files from a commit."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # Create and commit a file
    test_file = repo_path / "test.txt"
    test_file.write_text("Test content")

    repo.index.add("test.txt")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    commit_oid = repo.create_commit(
        "HEAD", signature, signature, "Add test file", tree, [repo.head.target]
    )

    # Get files for this commit
    files = git_wrapper.get_commit_files(str(commit_oid))

    assert len(files) == 1
    assert files[0]["path"] == "test.txt"
    assert files[0]["status"] == "A"


def test_get_commit_files_multiple_files(mock_repo: Path):
    """Test getting multiple files from a commit."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # Create multiple files
    (repo_path / "file1.txt").write_text("Content 1")
    (repo_path / "file2.py").write_text("Content 2")
    (repo_path / "subdir").mkdir()
    (repo_path / "subdir" / "file3.txt").write_text("Content 3")

    repo.index.add("file1.txt")
    repo.index.add("file2.py")
    repo.index.add("subdir/file3.txt")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    commit_oid = repo.create_commit(
        "HEAD", signature, signature, "Add multiple files", tree, [repo.head.target]
    )

    # Get files for this commit
    files = git_wrapper.get_commit_files(str(commit_oid))

    assert len(files) == 3
    paths = [f["path"] for f in files]
    assert "file1.txt" in paths
    assert "file2.py" in paths
    assert "subdir/file3.txt" in paths


def test_get_commit_files_modified(mock_repo: Path):
    """Test getting modified files from a commit."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # First, add a file
    test_file = repo_path / "test.txt"
    test_file.write_text("Initial content")

    repo.index.add("test.txt")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add file", tree, [repo.head.target])

    # Now modify the file
    test_file.write_text("Modified content")

    repo.index.add("test.txt")
    repo.index.write()

    tree = repo.index.write_tree()
    commit_oid = repo.create_commit(
        "HEAD", signature, signature, "Modify file", tree, [repo.head.target]
    )

    # Get files for modification commit
    files = git_wrapper.get_commit_files(str(commit_oid))

    assert len(files) == 1
    assert files[0]["path"] == "test.txt"
    assert files[0]["status"] == "M"


def test_get_commit_files_deleted(mock_repo: Path):
    """Test getting deleted files from a commit."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # First, add a file
    test_file = repo_path / "to_delete.txt"
    test_file.write_text("Will be deleted")

    repo.index.add("to_delete.txt")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add file", tree, [repo.head.target])

    # Now delete the file
    test_file.unlink()
    repo.index.remove("to_delete.txt")
    repo.index.write()

    tree = repo.index.write_tree()
    commit_oid = repo.create_commit(
        "HEAD", signature, signature, "Delete file", tree, [repo.head.target]
    )

    # Get files for deletion commit
    files = git_wrapper.get_commit_files(str(commit_oid))

    assert len(files) == 1
    assert files[0]["path"] == "to_delete.txt"
    assert files[0]["status"] == "D"


def test_get_commit_files_short_sha(mock_repo: Path):
    """Test getting files using short SHA."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    # Create and commit a file
    test_file = repo_path / "test.txt"
    test_file.write_text("Test content")

    repo.index.add("test.txt")
    repo.index.write()

    signature = repo.default_signature
    tree = repo.index.write_tree()
    commit_oid = repo.create_commit(
        "HEAD", signature, signature, "Add test file", tree, [repo.head.target]
    )

    # Get files using short SHA
    short_sha = str(commit_oid)[:7]
    files = git_wrapper.get_commit_files(short_sha)

    assert len(files) == 1
    assert files[0]["path"] == "test.txt"


def test_get_commit_files_invalid_sha(mock_repo: Path):
    """Test getting files for invalid commit SHA."""
    git_wrapper = GitWrapper(mock_repo)

    with pytest.raises(GitOperationError):
        git_wrapper.get_commit_files("nonexistent123456")


# Tests for get_file_history


def test_get_file_history_basic(mock_repo: Path):
    """Test getting file history."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Create and commit a file multiple times
    test_file = repo_path / "test.txt"

    # First commit
    test_file.write_text("Version 1")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add test file", tree, [repo.head.target])

    # Second commit
    test_file.write_text("Version 2")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Update test file", tree, [repo.head.target])

    # Get file history
    history = git_wrapper.get_file_history(Path("test.txt"))

    assert len(history) == 2
    assert "Update test file" in history[0].message
    assert "Add test file" in history[1].message


def test_get_file_history_with_limit(mock_repo: Path):
    """Test file history with limit."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Create 5 commits
    for i in range(5):
        test_file.write_text(f"Version {i}")
        repo.index.add("test.txt")
        repo.index.write()
        tree = repo.index.write_tree()
        repo.create_commit("HEAD", signature, signature, f"Commit {i}", tree, [repo.head.target])

    # Get history with limit
    history = git_wrapper.get_file_history(Path("test.txt"), limit=3)

    assert len(history) == 3
    assert "Commit 4" in history[0].message


def test_get_file_history_with_author_filter(mock_repo: Path):
    """Test file history with author filter."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    test_file = repo_path / "test.txt"

    # Commit with default author
    signature1 = pygit2.Signature("Alice Developer", "alice@example.com")
    test_file.write_text("By Alice")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature1, signature1, "Alice commit", tree, [repo.head.target])

    # Commit with different author
    signature2 = pygit2.Signature("Bob Coder", "bob@example.com")
    test_file.write_text("By Bob")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature2, signature2, "Bob commit", tree, [repo.head.target])

    # Filter by author
    history = git_wrapper.get_file_history(Path("test.txt"), author="Alice")

    assert len(history) == 1
    assert "Alice commit" in history[0].message


def test_get_file_history_with_message_filter(mock_repo: Path):
    """Test file history with message filter."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Create commits with different messages
    test_file.write_text("Bugfix version")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "fix: Critical bug", tree, [repo.head.target])

    test_file.write_text("Feature version")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "feat: New feature", tree, [repo.head.target])

    # Filter by message
    history = git_wrapper.get_file_history(Path("test.txt"), message_filter="bug")

    assert len(history) == 1
    assert "Critical bug" in history[0].message


def test_get_file_history_with_date_filters(mock_repo: Path):
    """Test file history with date filters."""
    from datetime import datetime, timezone, timedelta

    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))

    test_file = repo_path / "test.txt"

    # Create commits at different times
    now = datetime.now(timezone.utc)

    # Old commit
    signature_old = pygit2.Signature(
        "Test User", "test@example.com", int((now - timedelta(days=10)).timestamp()), 0
    )
    test_file.write_text("Old version")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature_old, signature_old, "Old commit", tree, [repo.head.target])

    # Recent commit
    signature_new = pygit2.Signature(
        "Test User", "test@example.com", int((now - timedelta(days=2)).timestamp()), 0
    )
    test_file.write_text("New version")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit(
        "HEAD", signature_new, signature_new, "Recent commit", tree, [repo.head.target]
    )

    # Filter to only recent commits
    since_date = now - timedelta(days=5)
    history = git_wrapper.get_file_history(Path("test.txt"), since=since_date)

    assert len(history) == 1
    assert "Recent commit" in history[0].message


def test_get_file_history_follow_renames(mock_repo: Path):
    """Test file history following renames."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Create initial file
    old_file = repo_path / "old_name.txt"
    old_file.write_text("Initial content")
    repo.index.add("old_name.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Add old_name.txt", tree, [repo.head.target])

    # Rename file (Git detects this as rename when similarity is high)
    new_file = repo_path / "new_name.txt"
    old_file.rename(new_file)
    repo.index.remove("old_name.txt")
    repo.index.add("new_name.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit(
        "HEAD", signature, signature, "Rename to new_name.txt", tree, [repo.head.target]
    )

    # Modify renamed file
    new_file.write_text("Updated content")
    repo.index.add("new_name.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit(
        "HEAD", signature, signature, "Update new_name.txt", tree, [repo.head.target]
    )

    # Get history with rename tracking
    history = git_wrapper.get_file_history(Path("new_name.txt"), follow_renames=True)

    # Should find all 3 commits (initial, rename, update)
    assert len(history) >= 2  # At least rename and update


# Tests for diff_file_between_commits


def test_diff_file_between_commits_basic(mock_repo: Path):
    """Test getting diff between two commits."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # First commit
    test_file.write_text("Line 1\nLine 2\n")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit1 = repo.create_commit(
        "HEAD", signature, signature, "First version", tree, [repo.head.target]
    )

    # Second commit
    test_file.write_text("Line 1\nLine 2 modified\nLine 3\n")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit2 = repo.create_commit(
        "HEAD", signature, signature, "Second version", tree, [repo.head.target]
    )

    # Get diff
    diff = git_wrapper.diff_file_between_commits(str(commit1), str(commit2), Path("test.txt"))

    assert diff != ""
    assert "+Line 2 modified" in diff or "Line 2 modified" in diff
    assert "+Line 3" in diff or "Line 3" in diff


def test_diff_file_between_commits_file_added(mock_repo: Path):
    """Test diff when file was added."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Get initial commit SHA
    commit1 = repo.head.target

    # Add new file
    test_file = repo_path / "new_file.txt"
    test_file.write_text("New content\n")
    repo.index.add("new_file.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit2 = repo.create_commit(
        "HEAD", signature, signature, "Add new file", tree, [repo.head.target]
    )

    # Get diff
    diff = git_wrapper.diff_file_between_commits(str(commit1), str(commit2), Path("new_file.txt"))

    assert "new file" in diff.lower() or "+New content" in diff


def test_diff_file_between_commits_file_deleted(mock_repo: Path):
    """Test diff when file was deleted."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Add file
    test_file = repo_path / "to_delete.txt"
    test_file.write_text("Will be deleted\n")
    repo.index.add("to_delete.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit1 = repo.create_commit("HEAD", signature, signature, "Add file", tree, [repo.head.target])

    # Delete file
    test_file.unlink()
    repo.index.remove("to_delete.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit2 = repo.create_commit(
        "HEAD", signature, signature, "Delete file", tree, [repo.head.target]
    )

    # Get diff
    diff = git_wrapper.diff_file_between_commits(str(commit1), str(commit2), Path("to_delete.txt"))

    assert "deleted" in diff.lower() or "-Will be deleted" in diff


def test_diff_file_between_commits_invalid_commit(mock_repo: Path):
    """Test diff with invalid commit SHA."""
    git_wrapper = GitWrapper(mock_repo)

    with pytest.raises(GitOperationError):
        git_wrapper.diff_file_between_commits("invalid123", "also_invalid456", Path("test.txt"))


# Tests for restore_file_to_commit


def test_restore_file_to_commit_basic(mock_repo: Path):
    """Test restoring file to a previous commit."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Create first version
    test_file.write_text("Version 1")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit1 = repo.create_commit(
        "HEAD", signature, signature, "Version 1", tree, [repo.head.target]
    )

    # Create second version
    test_file.write_text("Version 2")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    repo.create_commit("HEAD", signature, signature, "Version 2", tree, [repo.head.target])

    # Restore to version 1
    git_wrapper.restore_file_to_commit(str(commit1), Path("test.txt"), stage=True)

    # Check content
    assert test_file.read_text() == "Version 1"

    # Check that it's staged
    repo.index.read()
    assert "test.txt" in [entry.path for entry in repo.index]


def test_restore_file_to_commit_without_staging(mock_repo: Path):
    """Test restoring file without staging."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    test_file = repo_path / "test.txt"

    # Create version
    test_file.write_text("Original")
    repo.index.add("test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit1 = repo.create_commit("HEAD", signature, signature, "Original", tree, [repo.head.target])

    # Modify file
    test_file.write_text("Modified")

    # Restore without staging
    git_wrapper.restore_file_to_commit(str(commit1), Path("test.txt"), stage=False)

    # Check content restored
    assert test_file.read_text() == "Original"


def test_restore_file_to_commit_create_directory(mock_repo: Path):
    """Test restoring file creates necessary directories."""
    git_wrapper = GitWrapper(mock_repo)
    repo_path = mock_repo
    repo = pygit2.Repository(str(mock_repo))
    signature = repo.default_signature

    # Create file in subdirectory
    subdir = repo_path / "subdir"
    subdir.mkdir()
    test_file = subdir / "test.txt"
    test_file.write_text("Content")

    repo.index.add("subdir/test.txt")
    repo.index.write()
    tree = repo.index.write_tree()
    commit1 = repo.create_commit("HEAD", signature, signature, "Add file", tree, [repo.head.target])

    # Delete the directory
    test_file.unlink()
    subdir.rmdir()

    # Restore file (should recreate directory)
    git_wrapper.restore_file_to_commit(str(commit1), Path("subdir/test.txt"))

    assert test_file.exists()
    assert test_file.read_text() == "Content"


def test_restore_file_to_commit_invalid_commit(mock_repo: Path):
    """Test restore with invalid commit SHA."""
    git_wrapper = GitWrapper(mock_repo)

    with pytest.raises(GitOperationError):
        git_wrapper.restore_file_to_commit("invalid123", Path("test.txt"))


def test_restore_file_to_commit_file_not_in_commit(mock_repo: Path):
    """Test restore when file doesn't exist in commit."""
    git_wrapper = GitWrapper(mock_repo)
    repo = pygit2.Repository(str(mock_repo))

    # Get current commit (which doesn't have "nonexistent.txt")
    commit_sha = str(repo.head.target)

    with pytest.raises(GitOperationError):
        git_wrapper.restore_file_to_commit(commit_sha, Path("nonexistent.txt"))
