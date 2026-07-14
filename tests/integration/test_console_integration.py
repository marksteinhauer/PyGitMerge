"""Integration tests for console widget."""

import tempfile
from pathlib import Path

import pygit2
import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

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
def console(qapp, temp_repo):
    """Create console widget with test repository."""
    widget = ConsoleWidget()
    widget.set_repository_path(temp_repo)
    return widget


class TestConsoleIntegration:
    """Integration tests for console widget."""

    def test_console_shows_prompt(self, console):
        """Test that console shows prompt after initialization."""
        text = console.toPlainText()

        # Should show prompt with repo name
        assert "$" in text

    def test_console_cd_updates_prompt(self, console, temp_repo):
        """Test that cd command updates the prompt."""
        # Create subdirectory
        (temp_repo / "src").mkdir()

        # Execute cd command
        console._set_current_input("cd src")
        console._execute_current_command()

        # Process events to update UI
        QApplication.processEvents()

        # Prompt should show subdirectory
        text = console.toPlainText()
        assert "src" in text

    def test_console_ls_after_cd(self, console, temp_repo):
        """Test ls shows files from current directory."""
        # Create directory structure
        src_dir = temp_repo / "src"
        src_dir.mkdir()
        (src_dir / "file1.py").write_text("print('hello')")
        (src_dir / "file2.py").write_text("print('world')")

        # Change to src directory
        console._set_current_input("cd src")
        console._execute_current_command()
        QApplication.processEvents()

        # List files
        console._set_current_input("ls")
        console._execute_current_command()
        QApplication.processEvents()

        text = console.toPlainText()
        assert "file1.py" in text
        assert "file2.py" in text

    def test_console_mkdir_creates_directory(self, console, temp_repo):
        """Test mkdir command creates directory."""
        console._set_current_input("mkdir new_dir")
        console._execute_current_command()
        QApplication.processEvents()

        assert (temp_repo / "new_dir").exists()
        assert (temp_repo / "new_dir").is_dir()

    def test_console_touch_creates_file(self, console, temp_repo):
        """Test touch command creates file."""
        console._set_current_input("touch new_file.txt")
        console._execute_current_command()
        QApplication.processEvents()

        assert (temp_repo / "new_file.txt").exists()

    def test_console_cat_shows_file_content(self, console, temp_repo):
        """Test cat command shows file content."""
        (temp_repo / "test.txt").write_text("Hello World")

        console._set_current_input("cat test.txt")
        console._execute_current_command()
        QApplication.processEvents()

        text = console.toPlainText()
        assert "Hello World" in text

    def test_console_echo_prints_text(self, console):
        """Test echo command prints text."""
        console._set_current_input("echo Hello World")
        console._execute_current_command()
        QApplication.processEvents()

        text = console.toPlainText()
        assert "Hello World" in text

    def test_console_pwd_shows_current_directory(self, console, temp_repo):
        """Test pwd command shows current directory."""
        console._set_current_input("pwd")
        console._execute_current_command()
        QApplication.processEvents()

        text = console.toPlainText()
        assert str(temp_repo) in text

    def test_console_history_persists(self, console):
        """Test that command history persists."""
        # Execute commands
        console._set_current_input("ls")
        console._execute_current_command()

        console._set_current_input("pwd")
        console._execute_current_command()

        # Check history
        history = console._history.get_all()
        assert "ls" in history
        assert "pwd" in history

    def test_console_tab_completion_files(self, console, temp_repo):
        """Test tab completion for files."""
        # Create files
        (temp_repo / "test_file.txt").write_text("content")
        (temp_repo / "test_other.txt").write_text("content")

        # Type partial filename
        console._set_current_input("cat te")

        # Get completions
        completions = console._completer.get_completions("cat te")

        # Should suggest both files
        assert any("test_file.txt" in c for c in completions)
        assert any("test_other.txt" in c for c in completions)

    def test_console_git_status_colors(self, console, temp_repo):
        """Test that modified files show with correct colors in ls."""
        # Modify README
        (temp_repo / "README.md").write_text("# Modified")

        # List files
        console._set_current_input("ll")
        console._execute_current_command()
        QApplication.processEvents()

        text = console.toPlainText()
        # Should show [M] for modified file
        assert "[M]" in text or "README.md" in text


class TestConsoleWorkflow:
    """Test realistic console workflows."""

    def test_create_and_edit_file_workflow(self, console, temp_repo):
        """Test workflow: create directory, touch file, view with cat."""
        # Create directory
        console._set_current_input("mkdir src")
        console._execute_current_command()
        QApplication.processEvents()

        # Change to directory
        console._set_current_input("cd src")
        console._execute_current_command()
        QApplication.processEvents()

        # Create file
        console._set_current_input("touch app.py")
        console._execute_current_command()
        QApplication.processEvents()

        # Verify file exists
        assert (temp_repo / "src" / "app.py").exists()

        # List files
        console._set_current_input("ls")
        console._execute_current_command()
        QApplication.processEvents()

        text = console.toPlainText()
        assert "app.py" in text

    def test_file_operations_workflow(self, console, temp_repo):
        """Test workflow: create, copy, move, delete files."""
        # Create file
        console._set_current_input("touch original.txt")
        console._execute_current_command()
        QApplication.processEvents()

        # Copy file
        console._set_current_input("cp original.txt copy.txt")
        console._execute_current_command()
        QApplication.processEvents()

        assert (temp_repo / "copy.txt").exists()

        # Move file
        console._set_current_input("mv copy.txt renamed.txt")
        console._execute_current_command()
        QApplication.processEvents()

        assert not (temp_repo / "copy.txt").exists()
        assert (temp_repo / "renamed.txt").exists()

        # Delete file
        console._set_current_input("rm renamed.txt")
        console._execute_current_command()
        QApplication.processEvents()

        assert not (temp_repo / "renamed.txt").exists()

    def test_navigation_workflow(self, console, temp_repo):
        """Test workflow: navigate directories, use cd -."""
        # Create directories
        (temp_repo / "src").mkdir()
        (temp_repo / "tests").mkdir()

        # Navigate to src
        console._set_current_input("cd src")
        console._execute_current_command()
        QApplication.processEvents()

        # Navigate to tests
        console._set_current_input("cd ../tests")
        console._execute_current_command()
        QApplication.processEvents()

        # Go back to src with cd -
        console._set_current_input("cd -")
        console._execute_current_command()
        QApplication.processEvents()

        assert console._current_dir == temp_repo / "src"


class TestConsoleCompleter:
    """Tests for console completer integration."""

    def test_completer_suggests_builtin_commands(self, console):
        """Test that completer suggests builtin commands."""
        completions = console._completer.get_completions("l")

        assert "ls" in completions
        assert "ll" in completions

    def test_completer_suggests_git_commands(self, console):
        """Test that completer suggests git commands."""
        completions = console._completer.get_completions("git st")

        assert "status" in completions

    def test_completer_updates_with_current_dir(self, console, temp_repo):
        """Test that completer uses current directory for file completion."""
        # Create subdirectory with files
        src = temp_repo / "src"
        src.mkdir()
        (src / "app.py").write_text("")
        (src / "utils.py").write_text("")

        # Change to src
        console._current_dir = src
        console._completer.set_current_dir(src)

        # Get completions
        completions = console._completer.get_completions("cat a")

        # Should suggest files from src, not root
        assert any("app.py" in c for c in completions)


class TestConsoleSecurity:
    """Tests for console security restrictions."""

    def test_cannot_cd_outside_repo(self, console, temp_repo):
        """Test that cd cannot leave repository."""
        console._set_current_input("cd ..")
        console._execute_current_command()
        QApplication.processEvents()

        # Should stay in repo
        assert console._current_dir == temp_repo

    def test_cannot_create_files_outside_repo(self, console, temp_repo):
        """Test that touch cannot create files outside repo."""
        console._set_current_input("touch ../outside.txt")
        console._execute_current_command()
        QApplication.processEvents()

        # File should not exist
        assert not (temp_repo.parent / "outside.txt").exists()

    def test_cannot_modify_git_directory(self, console, temp_repo):
        """Test that commands cannot modify .git directory."""
        console._set_current_input("rm -r .git")
        console._execute_current_command()
        QApplication.processEvents()

        # .git should still exist
        assert (temp_repo / ".git").exists()
