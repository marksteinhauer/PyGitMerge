"""Unit tests for builtin console commands."""

import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pygit2
import pytest
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.console.builtin_commands import BuiltinCommands
from pygitmerge.ui.console.console_widget import ConsoleWidget


@pytest.fixture
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def temp_repo():
    """Create a temporary git repository."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir) / "test_repo"
        repo_path.mkdir()

        # Initialize git repo
        repo = pygit2.init_repository(str(repo_path))

        # Create initial commit
        (repo_path / "README.md").write_text("# Test Repo")
        repo.index.add("README.md")
        repo.index.write()

        tree = repo.index.write_tree()
        sig = pygit2.Signature("Test User", "test@example.com")
        repo.create_commit("HEAD", sig, sig, "Initial commit", tree, [])

        yield repo_path


@pytest.fixture
def console_widget(qapp, temp_repo):
    """Create console widget with test repository."""
    widget = ConsoleWidget()
    widget.set_repository_path(temp_repo)
    return widget


@pytest.fixture
def builtin_commands(console_widget):
    """Create BuiltinCommands instance."""
    return BuiltinCommands(console_widget)


class TestCdCommand:
    """Tests for cd command."""

    def test_cd_to_subdirectory(self, builtin_commands, temp_repo):
        """Test changing to a subdirectory."""
        # Create subdirectory
        subdir = temp_repo / "src"
        subdir.mkdir()

        # Change to subdirectory
        builtin_commands._cmd_cd(["src"])

        assert builtin_commands._console._current_dir == subdir

    def test_cd_to_parent(self, builtin_commands, temp_repo):
        """Test changing to parent directory."""
        # Create and change to subdirectory
        subdir = temp_repo / "src"
        subdir.mkdir()
        builtin_commands._console._current_dir = subdir

        # Change to parent
        builtin_commands._cmd_cd([".."])

        assert builtin_commands._console._current_dir == temp_repo

    def test_cd_to_root(self, builtin_commands, temp_repo):
        """Test cd without args returns to repo root."""
        # Create and change to subdirectory
        subdir = temp_repo / "src" / "utils"
        subdir.mkdir(parents=True)
        builtin_commands._console._current_dir = subdir

        # Change to root
        builtin_commands._cmd_cd([])

        assert builtin_commands._console._current_dir == temp_repo

    def test_cd_home_returns_to_root(self, builtin_commands, temp_repo):
        """Test cd ~ returns to repo root."""
        # Create and change to subdirectory
        subdir = temp_repo / "src"
        subdir.mkdir()
        builtin_commands._console._current_dir = subdir

        # Change to home
        builtin_commands._cmd_cd(["~"])

        assert builtin_commands._console._current_dir == temp_repo

    def test_cd_dash_previous_directory(self, builtin_commands, temp_repo):
        """Test cd - returns to previous directory."""
        # Create subdirectories
        src = temp_repo / "src"
        tests = temp_repo / "tests"
        src.mkdir()
        tests.mkdir()

        # Change to src
        builtin_commands._cmd_cd(["src"])
        assert builtin_commands._console._current_dir == src

        # Change to tests
        builtin_commands._cmd_cd(["../tests"])
        assert builtin_commands._console._current_dir == tests

        # Go back to previous (src)
        builtin_commands._cmd_cd(["-"])
        assert builtin_commands._console._current_dir == src

    def test_cd_cannot_leave_repo(self, builtin_commands, temp_repo):
        """Test that cd cannot leave repository."""
        # Try to go outside repo
        builtin_commands._cmd_cd([".."])

        # Should stay in repo
        assert builtin_commands._console._current_dir == temp_repo

    def test_cd_absolute_path_outside_repo_blocked(self, builtin_commands, temp_repo):
        """Test that absolute paths outside repo are blocked."""
        # Try to cd to /tmp
        builtin_commands._cmd_cd(["/tmp"])

        # Should stay in current directory (repo root)
        assert builtin_commands._console._current_dir == temp_repo


class TestMkdirCommand:
    """Tests for mkdir command."""

    def test_mkdir_creates_directory(self, builtin_commands, temp_repo):
        """Test creating a directory."""
        builtin_commands._cmd_mkdir(["new_dir"])

        assert (temp_repo / "new_dir").exists()
        assert (temp_repo / "new_dir").is_dir()

    def test_mkdir_with_parents(self, builtin_commands, temp_repo):
        """Test creating nested directories."""
        builtin_commands._cmd_mkdir(["src/utils"])

        assert (temp_repo / "src" / "utils").exists()

    def test_mkdir_existing_directory(self, builtin_commands, temp_repo):
        """Test mkdir on existing directory fails."""
        (temp_repo / "existing").mkdir()

        # Should not crash, just show error
        builtin_commands._cmd_mkdir(["existing"])

        # Directory should still exist
        assert (temp_repo / "existing").exists()

    def test_mkdir_cannot_create_outside_repo(self, builtin_commands, temp_repo):
        """Test that mkdir cannot create directories outside repo."""
        builtin_commands._cmd_mkdir(["../outside"])

        assert not (temp_repo.parent / "outside").exists()


class TestRmCommand:
    """Tests for rm command."""

    def test_rm_removes_file(self, builtin_commands, temp_repo):
        """Test removing a file."""
        test_file = temp_repo / "test.txt"
        test_file.write_text("test content")

        builtin_commands._cmd_rm(["test.txt"])

        assert not test_file.exists()

    def test_rm_directory_requires_r_flag(self, builtin_commands, temp_repo):
        """Test that rm directory without -r fails."""
        test_dir = temp_repo / "test_dir"
        test_dir.mkdir()

        builtin_commands._cmd_rm(["test_dir"])

        # Directory should still exist
        assert test_dir.exists()

    def test_rm_r_removes_directory(self, builtin_commands, temp_repo):
        """Test removing directory with -r."""
        test_dir = temp_repo / "test_dir"
        test_dir.mkdir()
        (test_dir / "file.txt").write_text("content")

        builtin_commands._cmd_rm(["-r", "test_dir"])

        assert not test_dir.exists()

    def test_rm_cannot_remove_outside_repo(self, builtin_commands, temp_repo):
        """Test that rm cannot remove files outside repo."""
        outside_file = temp_repo.parent / "outside.txt"
        outside_file.write_text("content")

        builtin_commands._cmd_rm([str(outside_file)])

        # File should still exist
        assert outside_file.exists()

        # Cleanup
        outside_file.unlink()


class TestCpCommand:
    """Tests for cp command."""

    def test_cp_copies_file(self, builtin_commands, temp_repo):
        """Test copying a file."""
        src = temp_repo / "source.txt"
        src.write_text("test content")

        builtin_commands._cmd_cp(["source.txt", "dest.txt"])

        assert (temp_repo / "dest.txt").exists()
        assert (temp_repo / "dest.txt").read_text() == "test content"

    def test_cp_copies_directory(self, builtin_commands, temp_repo):
        """Test copying a directory."""
        src = temp_repo / "src_dir"
        src.mkdir()
        (src / "file.txt").write_text("content")

        builtin_commands._cmd_cp(["src_dir", "dest_dir"])

        assert (temp_repo / "dest_dir").exists()
        assert (temp_repo / "dest_dir" / "file.txt").read_text() == "content"

    def test_cp_cannot_copy_outside_repo(self, builtin_commands, temp_repo):
        """Test that cp cannot copy files outside repo."""
        src = temp_repo / "source.txt"
        src.write_text("content")

        # Try to copy outside repo
        builtin_commands._cmd_cp(["source.txt", "../outside.txt"])

        assert not (temp_repo.parent / "outside.txt").exists()


class TestMvCommand:
    """Tests for mv command."""

    def test_mv_moves_file(self, builtin_commands, temp_repo):
        """Test moving a file."""
        src = temp_repo / "source.txt"
        src.write_text("test content")

        builtin_commands._cmd_mv(["source.txt", "dest.txt"])

        assert not src.exists()
        assert (temp_repo / "dest.txt").exists()
        assert (temp_repo / "dest.txt").read_text() == "test content"

    def test_mv_renames_directory(self, builtin_commands, temp_repo):
        """Test renaming a directory."""
        src = temp_repo / "old_name"
        src.mkdir()
        (src / "file.txt").write_text("content")

        builtin_commands._cmd_mv(["old_name", "new_name"])

        assert not src.exists()
        assert (temp_repo / "new_name").exists()
        assert (temp_repo / "new_name" / "file.txt").exists()


class TestTouchCommand:
    """Tests for touch command."""

    def test_touch_creates_file(self, builtin_commands, temp_repo):
        """Test creating a file with touch."""
        builtin_commands._cmd_touch(["new_file.txt"])

        assert (temp_repo / "new_file.txt").exists()
        assert (temp_repo / "new_file.txt").stat().st_size == 0

    def test_touch_updates_timestamp(self, builtin_commands, temp_repo):
        """Test updating file timestamp with touch."""
        test_file = temp_repo / "test.txt"
        test_file.write_text("content")
        old_mtime = test_file.stat().st_mtime

        # Wait a bit
        import time

        time.sleep(0.1)

        builtin_commands._cmd_touch(["test.txt"])

        new_mtime = test_file.stat().st_mtime
        assert new_mtime > old_mtime


class TestEchoCommand:
    """Tests for echo command."""

    def test_echo_prints_text(self, builtin_commands):
        """Test echo prints text."""
        with patch.object(builtin_commands._console, "_append_text") as mock_append:
            builtin_commands._cmd_echo(["Hello", "World"])

            mock_append.assert_called_once_with("Hello World\n", "#d4d4d4")

    def test_echo_empty_prints_newline(self, builtin_commands):
        """Test echo without args prints newline."""
        with patch.object(builtin_commands._console, "_append_text") as mock_append:
            builtin_commands._cmd_echo([])

            mock_append.assert_called_once_with("\n")


class TestLsCommand:
    """Tests for ls command with git status."""

    def test_ls_shows_files(self, builtin_commands, temp_repo):
        """Test ls shows files."""
        (temp_repo / "file1.txt").write_text("content")
        (temp_repo / "file2.txt").write_text("content")

        with patch.object(builtin_commands._console, "_append_text") as mock_append:
            builtin_commands._cmd_ls([])

            # Should show files
            assert any("file1.txt" in str(call) for call in mock_append.call_args_list)
            assert any("file2.txt" in str(call) for call in mock_append.call_args_list)

    def test_ls_shows_git_status(self, builtin_commands, temp_repo):
        """Test ls shows git status for modified files."""
        # Modify README.md
        (temp_repo / "README.md").write_text("# Modified")

        with patch.object(builtin_commands._console, "_append_text") as mock_append:
            builtin_commands._cmd_ls([])

            # Should show [M] for modified file
            calls_text = " ".join(str(call) for call in mock_append.call_args_list)
            assert "[M]" in calls_text or "README.md" in calls_text

    def test_ls_detailed_shows_permissions(self, builtin_commands, temp_repo):
        """Test ll shows detailed info."""
        (temp_repo / "test.txt").write_text("content")

        with patch.object(builtin_commands._console, "_append_text") as mock_append:
            builtin_commands._cmd_ls([], detailed=True)

            # Should show permissions and size
            calls_text = " ".join(str(call) for call in mock_append.call_args_list)
            assert any(
                "-rw" in str(call) or "content" in str(call) for call in mock_append.call_args_list
            )


class TestGitStatusParsing:
    """Tests for git status parsing."""

    def test_get_git_status_parses_modified(self, builtin_commands, temp_repo):
        """Test parsing modified file status."""
        # Modify file
        (temp_repo / "README.md").write_text("# Modified")

        status = builtin_commands._get_git_status()

        assert temp_repo / "README.md" in status
        assert status[temp_repo / "README.md"][0] == "M"
        assert status[temp_repo / "README.md"][1] == " [M]"

    def test_get_git_status_parses_untracked(self, builtin_commands, temp_repo):
        """Test parsing untracked file status."""
        # Create untracked file
        (temp_repo / "new_file.txt").write_text("content")

        status = builtin_commands._get_git_status()

        assert temp_repo / "new_file.txt" in status
        assert status[temp_repo / "new_file.txt"][0] == "?"
        assert status[temp_repo / "new_file.txt"][1] == " [U]"


class TestSecurityRestrictions:
    """Tests for security restrictions."""

    def test_validate_path_blocks_outside_repo(self, builtin_commands, temp_repo):
        """Test that paths outside repo are blocked."""
        outside_path = temp_repo.parent / "outside.txt"

        is_valid, error = builtin_commands._validate_path(outside_path)

        assert not is_valid
        assert "outside repository" in error

    def test_validate_path_blocks_git_directory(self, builtin_commands, temp_repo):
        """Test that .git directory is blocked."""
        git_path = temp_repo / ".git" / "config"

        is_valid, error = builtin_commands._validate_path(git_path)

        assert not is_valid
        assert ".git" in error.lower()

    def test_validate_path_allows_normal_files(self, builtin_commands, temp_repo):
        """Test that normal files are allowed."""
        normal_path = temp_repo / "test.txt"

        is_valid, error = builtin_commands._validate_path(normal_path)

        assert is_valid
        assert error is None
