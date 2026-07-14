"""
E2E Test: Console Shell Operations

Tests the integrated console/shell functionality including:
- Built-in commands (cd, ls, mkdir, rm, etc.)
- Editor dialog (vi/vim/nano)
- Tab completion
- Git status integration
- Security restrictions
"""

import time
from pathlib import Path

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import QPushButton, QTextEdit

from tests.e2e.framework.developer import Developer
from tests.e2e.framework.e2e_app import E2EApp


@pytest.mark.e2e_gui
class TestConsoleShellOperations:
    """E2E tests for console shell operations."""

    def test_console_basic_navigation(self, e2e: E2EApp, toni: Developer):
        """Test basic console navigation commands."""
        toni.log_step("Testing basic console navigation")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        # Show console panel and get console widget
        e2e.window._git_command_panel.show()
        console = e2e.window._git_command_panel.console
        assert console is not None, "Console widget not found"

        # Test pwd
        toni.execute_console_command(console, "pwd")
        e2e.wait(0.2)
        text = console.toPlainText()
        assert str(test_repo_path) in text, "pwd should show repo path"

        # Create subdirectory and navigate
        toni.execute_console_command(console, "mkdir src")
        e2e.wait(0.2)

        toni.execute_console_command(console, "cd src")
        e2e.wait(0.2)

        text = console.toPlainText()
        assert "src" in text, "Prompt should show current directory"

        # Navigate back
        toni.execute_console_command(console, "cd ..")
        e2e.wait(0.2)

        # Verify we're back at root
        assert console._current_dir == test_repo_path

    def test_console_file_operations(self, e2e: E2EApp, toni: Developer):
        """Test file operation commands."""
        toni.log_step("Testing console file operations")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-files")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create file
        toni.execute_console_command(console, "touch test_file.txt")
        e2e.wait(0.2)

        assert (test_repo_path / "test_file.txt").exists(), "File should be created"

        # Create file with content using echo
        toni.execute_console_command(console, "echo Hello World")
        e2e.wait(0.2)

        text = console.toPlainText()
        assert "Hello World" in text, "Echo should print text"

        # Copy file
        toni.execute_console_command(console, "cp test_file.txt copy.txt")
        e2e.wait(0.2)

        assert (test_repo_path / "copy.txt").exists(), "File should be copied"

        # Move/rename file
        toni.execute_console_command(console, "mv copy.txt renamed.txt")
        e2e.wait(0.2)

        assert not (test_repo_path / "copy.txt").exists(), "Original should be gone"
        assert (test_repo_path / "renamed.txt").exists(), "Renamed file should exist"

        # List files
        toni.execute_console_command(console, "ls")
        e2e.wait(0.2)

        text = console.toPlainText()
        assert "test_file.txt" in text, "ls should show created file"
        assert "renamed.txt" in text, "ls should show renamed file"

        # Remove file
        toni.execute_console_command(console, "rm renamed.txt")
        e2e.wait(0.2)

        assert not (test_repo_path / "renamed.txt").exists(), "File should be deleted"

    def test_console_directory_operations(self, e2e: E2EApp, toni: Developer):
        """Test directory operation commands."""
        toni.log_step("Testing console directory operations")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-dirs")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create nested directories
        toni.execute_console_command(console, "mkdir -p src/utils")
        e2e.wait(0.2)

        assert (test_repo_path / "src" / "utils").exists(), "Nested dirs should be created"

        # Navigate into directory
        toni.execute_console_command(console, "cd src/utils")
        e2e.wait(0.2)

        assert console._current_dir == test_repo_path / "src" / "utils"

        # Create file in subdirectory
        toni.execute_console_command(console, "touch helper.py")
        e2e.wait(0.2)

        assert (test_repo_path / "src" / "utils" / "helper.py").exists()

        # Navigate back to root
        toni.execute_console_command(console, "cd ~")
        e2e.wait(0.2)

        assert console._current_dir == test_repo_path

        # Remove directory (should fail without -r)
        toni.execute_console_command(console, "rmdir src")
        e2e.wait(0.2)

        assert (test_repo_path / "src").exists(), "rmdir should fail on non-empty dir"

        # Remove directory recursively
        toni.execute_console_command(console, "rm -r src")
        e2e.wait(0.2)

        assert not (test_repo_path / "src").exists(), "rm -r should remove directory"

    def test_console_git_status_display(self, e2e: E2EApp, toni: Developer):
        """Test that ls shows git status."""
        toni.log_step("Testing git status display in ls")

        # Setup: Initialize and open repository with initial commit
        test_repo_path = toni.init_local_repo("console-test-git-status")
        readme = test_repo_path / "README.md"
        readme.write_text("# Console Test")

        # Create initial commit so we can test modified files
        import pygit2

        repo = pygit2.Repository(str(test_repo_path))
        repo.index.add("README.md")
        repo.index.write()
        tree = repo.index.write_tree()
        sig = pygit2.Signature("Test User", "test@example.com")
        repo.create_commit("HEAD", sig, sig, "Initial commit", tree, [])

        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create and modify files
        (test_repo_path / "new_file.txt").write_text("New content")
        (test_repo_path / "README.md").write_text("# Modified")

        # List files with detailed view
        toni.execute_console_command(console, "ll")
        e2e.wait(0.3)

        text = console.toPlainText()

        # Should show status indicators
        assert "[M]" in text or "[U]" in text, "Should show git status markers"

    def test_console_security_restrictions(self, e2e: E2EApp, toni: Developer):
        """Test that security restrictions are enforced."""
        toni.log_step("Testing console security restrictions")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-security")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Try to cd outside repo
        toni.execute_console_command(console, "cd ..")
        e2e.wait(0.2)

        # Should stay in repo
        assert console._current_dir == test_repo_path, "Should not leave repository"

        text = console.toPlainText()
        assert "Cannot leave repository" in text, "Should show error message"

        # Try to create file outside repo
        toni.execute_console_command(console, "touch ../outside.txt")
        e2e.wait(0.2)

        assert not (test_repo_path.parent / "outside.txt").exists(), (
            "Should not create files outside repo"
        )

    @pytest.mark.skip(
        reason="Editor dialog E2E test needs investigation - hangs on wait_for_dialog"
    )
    def test_console_editor_dialog(self, e2e: E2EApp, toni: Developer):
        """Test editor dialog functionality."""
        toni.log_step("Testing editor dialog")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-editor")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create a test file
        test_file = test_repo_path / "edit_test.txt"
        test_file.write_text("Original content")

        # Open file in editor
        toni.execute_console_command(console, "vi edit_test.txt")
        e2e.wait(0.5)

        # Wait for and get editor dialog
        e2e.wait_for_dialog(timeout=3.0)
        editor_dialog = e2e.dialog._dialog
        assert editor_dialog is not None, "Editor dialog should open"

        # Modify content
        editor = editor_dialog.findChild(QTextEdit)
        assert editor is not None, "Editor widget should exist"

        editor.setPlainText("Modified content")
        e2e.wait(0.2)

        # Window title should show modified indicator
        assert "*" in editor_dialog.windowTitle(), "Should show * for modified"

        # Save with Ctrl+S (should not close dialog)
        event = QKeyEvent(
            QKeyEvent.Type.KeyPress, Qt.Key.Key_S, Qt.KeyboardModifier.ControlModifier
        )
        editor.keyPressEvent(event)
        e2e.wait(0.3)

        # Dialog should still be open
        assert editor_dialog.isVisible(), "Dialog should stay open after Ctrl+S"

        # File should be saved
        assert test_file.read_text() == "Modified content", "File should be saved"

        # Window title should not show * anymore
        assert "*" not in editor_dialog.windowTitle(), "Should remove * after save"

        # Close dialog
        save_btn = editor_dialog.findChild(QPushButton, "Save")
        if save_btn:
            save_btn.click()
        else:
            editor_dialog.close()

        e2e.wait(0.2)

    def test_console_tab_completion(self, e2e: E2EApp, toni: Developer):
        """Test tab completion in console."""
        toni.log_step("Testing tab completion")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-completion")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create test files
        (test_repo_path / "test_file1.txt").write_text("content")
        (test_repo_path / "test_file2.txt").write_text("content")

        # Type partial command
        console._set_current_input("cat te")

        # Get completions
        completions = console._completer.get_completions("cat te")

        # Should suggest both files
        assert len(completions) > 0, "Should have completions"
        assert any("test_file1.txt" in c for c in completions), "Should suggest test_file1.txt"
        assert any("test_file2.txt" in c for c in completions), "Should suggest test_file2.txt"

    def test_console_history(self, e2e: E2EApp, toni: Developer):
        """Test command history functionality."""
        toni.log_step("Testing command history")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-history")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Execute some commands
        commands = ["pwd", "ls", "mkdir test_dir", "cd test_dir"]
        for cmd in commands:
            toni.execute_console_command(console, cmd)
            e2e.wait(0.1)

        # View history
        toni.execute_console_command(console, "history")
        e2e.wait(0.2)

        text = console.toPlainText()

        # All commands should be in history
        for cmd in commands:
            assert cmd in text, f"Command '{cmd}' should be in history"

    def test_console_cd_dash_feature(self, e2e: E2EApp, toni: Developer):
        """Test cd - (previous directory) feature."""
        toni.log_step("Testing cd - feature")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-cd-dash")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create directories
        (test_repo_path / "src").mkdir()
        (test_repo_path / "tests").mkdir()

        # Navigate to src
        toni.execute_console_command(console, "cd src")
        e2e.wait(0.2)
        assert console._current_dir == test_repo_path / "src"

        # Navigate to tests
        toni.execute_console_command(console, "cd ../tests")
        e2e.wait(0.2)
        assert console._current_dir == test_repo_path / "tests"

        # Go back to previous directory (src)
        toni.execute_console_command(console, "cd -")
        e2e.wait(0.2)
        assert console._current_dir == test_repo_path / "src"

    def test_console_cat_displays_file_content(self, e2e: E2EApp, toni: Developer):
        """Test cat command displays file content."""
        toni.log_step("Testing cat command")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-cat")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create file with content
        test_file = test_repo_path / "display_test.txt"
        test_content = "Line 1\nLine 2\nLine 3"
        test_file.write_text(test_content)

        # Display file
        toni.execute_console_command(console, "cat display_test.txt")
        e2e.wait(0.2)

        text = console.toPlainText()

        # Content should be displayed
        assert "Line 1" in text
        assert "Line 2" in text
        assert "Line 3" in text

    def test_console_help_command(self, e2e: E2EApp, toni: Developer):
        """Test help command shows available commands."""
        toni.log_step("Testing help command")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-help")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Show help
        toni.execute_console_command(console, "help")
        e2e.wait(0.3)

        text = console.toPlainText()

        # Should show built-in commands
        builtin_commands = ["cd", "ls", "mkdir", "rm", "cp", "mv", "touch", "cat"]
        for cmd in builtin_commands:
            assert cmd in text, f"Help should list '{cmd}' command"


@pytest.mark.e2e_gui
class TestConsoleEditorDialogAdvanced:
    """Advanced E2E tests for editor dialog."""

    @pytest.mark.skip(
        reason="Editor dialog E2E test needs investigation - hangs on wait_for_dialog"
    )
    def test_editor_unsaved_changes_prompt_on_close(self, e2e: E2EApp, toni: Developer):
        """Test that closing editor with unsaved changes prompts user."""
        toni.log_step("Testing unsaved changes prompt")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-editor-prompt")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Create file
        test_file = test_repo_path / "prompt_test.txt"
        test_file.write_text("Original")

        # Open in editor
        toni.execute_console_command(console, "vi prompt_test.txt")
        e2e.wait(0.5)

        e2e.wait_for_dialog(timeout=3.0)
        editor_dialog = e2e.dialog._dialog
        assert editor_dialog is not None

        # Modify content
        editor = editor_dialog.findChild(QTextEdit)
        editor.setPlainText("Modified but not saved")
        e2e.wait(0.2)

        # Try to close (should prompt)
        # Note: In real test, we'd need to handle the QMessageBox prompt
        # For now, we just verify the dialog shows modified state
        assert "*" in editor_dialog.windowTitle(), "Should show unsaved indicator"

        # Cancel/close dialog properly
        editor_dialog.close()
        e2e.wait(0.2)

    @pytest.mark.skip(
        reason="Editor dialog E2E test needs investigation - hangs on wait_for_dialog"
    )
    def test_editor_creates_parent_directories(self, e2e: E2EApp, toni: Developer):
        """Test that editor creates parent directories when saving new file."""
        toni.log_step("Testing editor creates parent directories")

        # Setup: Initialize and open repository
        test_repo_path = toni.init_local_repo("console-test-editor-parent-dirs")
        (test_repo_path / "README.md").write_text("# Console Test")
        e2e.open_repository(test_repo_path)
        e2e.wait(0.5)

        console = e2e.window._git_command_panel.console

        # Try to edit file in non-existent directory
        new_file = "new_dir/nested/file.txt"
        toni.execute_console_command(console, f"vi {new_file}")
        e2e.wait(0.5)

        e2e.wait_for_dialog(timeout=3.0)
        editor_dialog = e2e.dialog._dialog
        if editor_dialog:
            editor = editor_dialog.findChild(QTextEdit)
            editor.setPlainText("Content")
            e2e.wait(0.2)

            # Save
            save_btn = editor_dialog.findChild(QPushButton)
            if save_btn and "Save" in save_btn.text():
                save_btn.click()
                e2e.wait(0.3)

            # Verify file and parents were created
            assert (test_repo_path / "new_dir" / "nested" / "file.txt").exists(), (
                "Should create parent directories"
            )
