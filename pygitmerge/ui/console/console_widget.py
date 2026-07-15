# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Terminal-like console widget with inline editing.

Provides a QTextEdit-based console that behaves like a real terminal,
with inline input after the prompt, ANSI color support, and command history.
"""

import sys
from pathlib import Path

from PyQt6.QtCore import QEvent, QObject, QProcess, QProcessEnvironment, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QTextCharFormat, QTextCursor
from PyQt6.QtWidgets import QListWidget, QTextEdit

from .ansi_parser import AnsiParser
from .builtin_commands import BuiltinCommands
from .completer import GitCompleter
from .git_aliases import GitAliases
from .history import ConsoleHistory
from .prompt_generator import PromptGenerator


class ConsoleWidget(QTextEdit):
    """
    Terminal-like console with inline editing.

    The user types directly after the prompt. Everything before the prompt
    is read-only (protected).
    """

    # Signal emitted after command execution for UI refresh
    command_executed = pyqtSignal()

    # Signal emitted when editor dialog should be opened
    edit_file_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        # Position where current prompt ends (everything before is read-only)
        self._prompt_end_position = 0

        # Repository path
        self._repo_path: Path | None = None

        # Current working directory (relative to repo root, or repo root itself)
        self._current_dir: Path | None = None

        # Previous directory for cd -
        self._previous_dir: Path | None = None

        # Components
        self._ansi_parser = AnsiParser()
        self._prompt_generator = PromptGenerator()
        self._builtin_commands = BuiltinCommands(self)
        self._completer = GitCompleter()
        self._aliases = GitAliases()

        # Command history (persistent)
        self._history = ConsoleHistory()

        # Completion popup
        self._completion_popup: QListWidget | None = None

        # Current running process
        self._current_process: QProcess | None = None

        self._setup_ui()

    def _setup_ui(self):
        """Setup terminal appearance."""
        # Fixed terminal styling (theme-independent!)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                padding: 8px;
                selection-background-color: #264f78;
                selection-color: #ffffff;
            }
        """)

        # Monospace font
        font = QFont("Consolas, Monaco, 'Courier New', monospace")
        font.setPointSize(10)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.setFont(font)

        # Cursor
        self.setCursorWidth(8)  # Block cursor feeling

        # No word wrap for terminal feeling
        self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)

    def keyPressEvent(self, event):
        """Handle keyboard input."""
        cursor = self.textCursor()

        # Prevent editing BEFORE the prompt
        if cursor.position() < self._prompt_end_position:
            # Move cursor to end
            cursor.movePosition(QTextCursor.MoveOperation.End)
            self.setTextCursor(cursor)

        key = event.key()

        # ENTER: Execute command (only if no process is running)
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # If completion popup is visible, apply the selected completion
            if self._completion_popup and self._completion_popup.isVisible():
                current_item = self._completion_popup.currentItem()
                if current_item:
                    self._on_completion_selected(current_item)
                return

            # Don't allow new commands while one is running
            if (
                self._current_process is not None
                and self._current_process.state() != QProcess.ProcessState.NotRunning
            ):
                return  # Block
            self._execute_current_command()
            return

        # TAB: Show completion
        if key == Qt.Key.Key_Tab:
            self._handle_tab_completion()
            return

        # ESC: Close completion popup
        if key == Qt.Key.Key_Escape:
            if self._completion_popup and self._completion_popup.isVisible():
                self._completion_popup.hide()
                return

        # BACKSPACE: Don't delete across prompt boundary
        if key == Qt.Key.Key_Backspace:
            if cursor.position() <= self._prompt_end_position:
                return  # Block

        # Arrow UP: History back or navigate completion popup
        if key == Qt.Key.Key_Up:
            # If completion popup is visible, navigate it
            if self._completion_popup and self._completion_popup.isVisible():
                current_row = self._completion_popup.currentRow()
                if current_row > 0:
                    self._completion_popup.setCurrentRow(current_row - 1)
                return
            self._navigate_history(-1)
            return

        # Arrow DOWN: History forward or navigate completion popup
        if key == Qt.Key.Key_Down:
            # If completion popup is visible, navigate it
            if self._completion_popup and self._completion_popup.isVisible():
                current_row = self._completion_popup.currentRow()
                if current_row < self._completion_popup.count() - 1:
                    self._completion_popup.setCurrentRow(current_row + 1)
                return
            self._navigate_history(1)
            return

        # HOME: Jump to prompt end (not line start)
        if key == Qt.Key.Key_Home:
            cursor.setPosition(self._prompt_end_position)
            self.setTextCursor(cursor)
            return

        # Ctrl+L: Clear
        if key == Qt.Key.Key_L and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self._clear_and_show_prompt()
            return

        # Ctrl+C: Cancel current input
        if key == Qt.Key.Key_C and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self._cancel_current_input()
            return

        # Normal input
        super().keyPressEvent(event)

    def insertFromMimeData(self, source):
        """Handle paste operations - only paste at the end after prompt."""
        if not source.hasText():
            return

        # Get pasted text
        text = source.text()

        # Remove newlines - we don't want multi-line pastes to execute multiple commands
        # User can paste, edit, then press Enter manually
        text = text.replace("\n", " ").replace("\r", "")

        # Move cursor to end (after prompt) if not already there
        cursor = self.textCursor()
        if cursor.position() < self._prompt_end_position:
            cursor.movePosition(QTextCursor.MoveOperation.End)
            self.setTextCursor(cursor)

        # Insert the cleaned text
        cursor.insertText(text)

    def _get_current_input(self) -> str:
        """Get text after the prompt (user input)."""
        text = self.toPlainText()
        return text[self._prompt_end_position :]

    def _set_current_input(self, text: str):
        """Replace current input with new text."""
        cursor = self.textCursor()
        cursor.setPosition(self._prompt_end_position)
        cursor.movePosition(QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor)
        cursor.removeSelectedText()
        cursor.insertText(text)
        self.setTextCursor(cursor)

    def _execute_current_command(self):
        """Execute the current command and show output."""
        command = self._get_current_input().strip()

        # Newline after command
        self.append("")

        if not command:
            self._show_prompt()
            return

        # Add to history (persistent)
        self._history.add(command)

        # Execute command (async - prompt and signal will be triggered on completion)
        self._run_command(command)

    def _run_command(self, command: str):
        """Run git command and display output asynchronously."""
        # Check if it's a built-in command
        if self._builtin_commands.is_builtin(command):
            if self._builtin_commands.execute(command):
                # Built-in was executed, show new prompt
                self._show_prompt()
                # Only emit for commands that modify files/git state
                if not self._builtin_commands.is_read_only(command):
                    self.command_executed.emit()
                return

        # Check if a process is already running
        if (
            self._current_process is not None
            and self._current_process.state() != QProcess.ProcessState.NotRunning
        ):
            self._append_error("Another command is already running. Use Ctrl+C to cancel it.")
            return

        # Resolve git aliases
        command = self._aliases.resolve(command)

        # Prefix with "git" only if it's a known git subcommand
        if not command.startswith("git "):
            first_word = command.split()[0] if command.split() else ""
            if first_word in self._completer.GIT_COMMANDS:
                command = f"git {command}"
            else:
                # Unknown command - no refresh needed
                self._append_error(f"Unknown command: {first_word}\n")
                self._show_prompt()
                return

        # Create new process
        self._current_process = QProcess(self)
        # Use current_dir as working directory
        work_dir = self._current_dir if self._current_dir else self._repo_path
        self._current_process.setWorkingDirectory(str(work_dir))

        # Setup environment
        env = QProcessEnvironment.systemEnvironment()
        env.insert("GIT_TERMINAL_PROMPT", "0")
        self._current_process.setProcessEnvironment(env)

        # On Windows: Use CREATE_NO_WINDOW to prevent console window flashing
        if sys.platform == "win32" and hasattr(
            self._current_process, "setCreateProcessArgumentsModifier"
        ):
            # Use setCreateProcessArgumentsModifier to set CREATE_NO_WINDOW (0x08000000)
            # Available in PyQt6.2+
            try:

                def modifier(args):
                    # Modify args in-place (QProcess.CreateProcessArguments on Windows)
                    # Set CREATE_NO_WINDOW flag (0x08000000) to prevent console window
                    args.flags |= 0x08000000  # CREATE_NO_WINDOW

                self._current_process.setCreateProcessArgumentsModifier(modifier)
            except Exception:
                # Fallback: If setting modifier fails, continue without it
                # Console window may briefly appear but functionality is preserved
                pass

        # Connect signals
        self._current_process.readyReadStandardOutput.connect(self._on_process_output)
        self._current_process.readyReadStandardError.connect(self._on_process_error)
        self._current_process.finished.connect(self._on_process_finished)

        # Start process with platform-specific shell
        if sys.platform == "win32":
            # Windows: Use cmd.exe
            self._current_process.start("cmd.exe", ["/c", command])
        else:
            # Unix/Linux/macOS: Use /bin/sh
            self._current_process.start("/bin/sh", ["-c", command])

        if not self._current_process.waitForStarted(1000):
            self._append_error("Failed to start command")
            self._current_process = None

    def _on_process_output(self):
        """Handle stdout output from running process."""
        if self._current_process:
            data = self._current_process.readAllStandardOutput()
            text = bytes(data).decode("utf-8", errors="replace")
            if text:
                self._append_ansi_text(text)

    def _on_process_error(self):
        """Handle stderr output from running process."""
        if self._current_process:
            data = self._current_process.readAllStandardError()
            text = bytes(data).decode("utf-8", errors="replace")
            if text:
                # Stderr can contain normal output too (e.g. git push progress)
                # We'll always use ANSI parsing, error coloring is handled by ANSI codes
                self._append_ansi_text(text)

    def _on_process_finished(self, exit_code: int, exit_status):
        """Handle process completion."""
        if exit_code != 0 and exit_status == QProcess.ExitStatus.NormalExit:
            # Process failed with error code
            self._append_error(f"\nProcess exited with code {exit_code}")
        elif exit_status == QProcess.ExitStatus.CrashExit:
            # Process crashed or was killed
            self._append_error("\nProcess was terminated")

        # Clean up
        if self._current_process:
            self._current_process.deleteLater()
            self._current_process = None

        # Show new prompt
        self._show_prompt()

        # Signal for UI refresh
        self.command_executed.emit()

    def _show_prompt(self):
        """Show a new prompt."""
        prompt = self._prompt_generator.generate(self._repo_path, self._current_dir)

        # Update completer with current directory
        self._completer.set_current_dir(self._current_dir)

        # Prompt with colors
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        # Insert prompt (with formatting)
        self._insert_prompt(cursor, prompt)

        # Remember position
        self._prompt_end_position = cursor.position()

        self.setTextCursor(cursor)
        self.ensureCursorVisible()

    def _insert_prompt(self, cursor, prompt_parts):
        """Insert prompt with colors."""
        # prompt_parts is a list of (text, color) tuples
        for text, color in prompt_parts:
            fmt = QTextCharFormat()
            if color:
                fmt.setForeground(QColor(color))
            cursor.insertText(text, fmt)

    def _append_ansi_text(self, text: str):
        """Append text with ANSI color codes parsed."""
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        # Parse ANSI and insert
        segments = self._ansi_parser.parse(text)
        for segment_text, fmt in segments:
            cursor.insertText(segment_text, fmt)

        self.setTextCursor(cursor)
        self.ensureCursorVisible()

    def _append_error(self, text: str):
        """Append error text in red."""
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        fmt = QTextCharFormat()
        fmt.setForeground(QColor("#f44747"))  # Red
        cursor.insertText(text, fmt)

        if not text.endswith("\n"):
            cursor.insertText("\n")

        self.setTextCursor(cursor)

    def _append_text(self, text: str, color: str | None = None):
        """Append plain text with optional color."""
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        fmt = QTextCharFormat()
        if color:
            fmt.setForeground(QColor(color))
        cursor.insertText(text, fmt)

        self.setTextCursor(cursor)

    def _navigate_history(self, direction: int):
        """Navigate through command history."""
        current_input = self._get_current_input()

        if direction < 0:
            # Arrow UP: Older command
            command = self._history.navigate_up(current_input)
        else:
            # Arrow DOWN: Newer command
            command = self._history.navigate_down()

        if command is not None:
            self._set_current_input(command)

    def _cancel_current_input(self):
        """Cancel current input or kill running process (Ctrl+C)."""
        # If a process is running, kill it
        if (
            self._current_process is not None
            and self._current_process.state() != QProcess.ProcessState.NotRunning
        ):
            self._append_text("^C\n", "#f44747")  # Red
            self._current_process.kill()
            # _on_process_finished will be called automatically
            return

        # Otherwise, just cancel the current input line
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText("^C\n")
        self._show_prompt()

    def _clear_and_show_prompt(self):
        """Clear console and show fresh prompt."""
        self.clear()
        self._show_prompt()

    def _handle_tab_completion(self):
        """Handle Tab-Completion."""
        current_input = self._get_current_input()
        completions = self._completer.get_completions(current_input)

        if not completions:
            return

        if len(completions) == 1:
            # Einzige Option: direkt einfügen
            self._apply_completion(completions[0], current_input)
        else:
            # Mehrere Optionen: Popup zeigen
            self._show_completion_popup(completions)

    def _apply_completion(self, completion: str, current_input: str):
        """Apply a completion and add a space after."""
        cursor = self.textCursor()

        # If current input ends with space, no partial word to replace
        if not current_input or current_input.endswith(" "):
            cursor.insertText(completion + " ")
            return

        # Otherwise, replace the last partial word
        parts = current_input.split()

        if parts:
            # Letztes Wort ersetzen
            last_word = parts[-1]
            if completion.startswith(last_word):
                # Nur den Rest einfügen
                to_insert = completion[len(last_word) :]
                cursor.insertText(to_insert + " ")
            else:
                # Ganzes Wort ersetzen
                for _ in range(len(last_word)):
                    cursor.deletePreviousChar()
                cursor.insertText(completion + " ")
        else:
            # Nichts da: Completion einfügen
            cursor.insertText(completion + " ")

    def _show_completion_popup(self, completions: list[str]):
        """Show completion popup."""
        if not self._completion_popup:
            self._completion_popup = QListWidget(self)
            self._completion_popup.setWindowFlags(Qt.WindowType.Popup)
            # Don't use NoFocus - Qt.WindowType.Popup needs focus to auto-close on click-outside
            self._completion_popup.itemClicked.connect(self._on_completion_selected)
            self._completion_popup.itemActivated.connect(self._on_completion_selected)
            # Install event filter to handle ESC key in popup
            self._completion_popup.installEventFilter(self)
            self._completion_popup.setStyleSheet(
                """
                QListWidget {
                    background-color: #2d2d2d;
                    color: #d4d4d4;
                    border: 1px solid #555;
                    font-family: Consolas, Monaco, monospace;
                    font-size: 10pt;
                }
                QListWidget::item:hover {
                    background-color: #094771;
                    color: #ffffff;
                }
                QListWidget::item:selected {
                    background-color: #094771;
                    color: #ffffff;
                }
            """
            )

        self._completion_popup.clear()
        self._completion_popup.addItems(completions)

        # Größe anpassen
        self._completion_popup.setFixedWidth(250)

        # Calculate height based on actual item sizes
        if len(completions) <= 4:
            # Show all items if 4 or fewer
            visible_items = len(completions)
        else:
            # Show max 10 items with scrollbar
            visible_items = min(len(completions), 10)

        # Use actual row heights from QListWidget
        height = 0
        for i in range(visible_items):
            height += self._completion_popup.sizeHintForRow(i)
        height += 4  # Border

        self._completion_popup.setFixedHeight(height)

        # Position: unter dem Cursor
        cursor_rect = self.cursorRect()
        global_pos = self.mapToGlobal(cursor_rect.bottomLeft())
        self._completion_popup.move(global_pos)
        self._completion_popup.show()
        self._completion_popup.setCurrentRow(0)

    def _on_completion_selected(self, item):
        """Handle completion selection."""
        self._apply_completion(item.text(), self._get_current_input())
        self._completion_popup.hide()
        self.setFocus()

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        """Filter events for completion popup to handle ESC key."""
        if obj == self._completion_popup and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Escape:
                self._completion_popup.hide()
                self.setFocus()
                return True
        return super().eventFilter(obj, event)

    def set_repository_path(self, path: Path | str | None):
        """Set the repository path."""
        self._repo_path = Path(path) if path else None
        # Initialize current_dir to repo root, or current working directory if no repo
        if self._repo_path:
            self._current_dir = self._repo_path
        else:
            # Use current working directory as fallback
            self._current_dir = Path.cwd()
        self._previous_dir = None
        self._prompt_generator.set_repo_path(self._repo_path)
        self._completer.set_repo_path(self._repo_path)

        self.clear()
        if self._repo_path:
            self._show_prompt()
        else:
            self._append_text(
                "Kein Repository geöffnet. Shell verwendet aktuelles Verzeichnis.\n", "#888888"
            )
            self._show_prompt()
