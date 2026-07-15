# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Built-in Commands für die Console."""

import shutil
import stat
import subprocess
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QCoreApplication

from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs


def _tr(source: str) -> str:
    """Translate a string in the BuiltinCommands context."""
    return QCoreApplication.translate("BuiltinCommands", source)


class BuiltinCommands:
    """
    Handler für Built-in Commands.

    Commands die nicht an git/shell weitergeleitet werden,
    sondern intern verarbeitet werden.
    """

    # Commands die intern verarbeitet werden
    BUILTIN_COMMANDS = {
        "history",
        "ls",
        "ll",
        "dir",
        "cat",
        "type",
        "pwd",
        "clear",
        "vi",
        "vim",
        "nano",
        "aliases",
        "help",
        "cd",
        "mkdir",
        "rmdir",
        "rm",
        "cp",
        "mv",
        "touch",
        "echo",
    }

    # Read-only commands that don't modify files/git state
    # These should NOT trigger a UI refresh
    # Note: vi/vim/nano are here because the command itself doesn't modify anything -
    # the refresh happens separately when the file is actually saved (in _on_console_edit_file)
    READ_ONLY_COMMANDS = {
        "history",
        "ls",
        "ll",
        "dir",
        "cat",
        "type",
        "pwd",
        "clear",
        "aliases",
        "help",
        "cd",
        "echo",
        "vi",
        "vim",
        "nano",
    }

    def __init__(self, console_widget):
        self._console = console_widget

    def is_builtin(self, command: str) -> bool:
        """Check if command is a built-in."""
        parts = command.strip().split()
        if not parts:
            return False
        return parts[0] in self.BUILTIN_COMMANDS

    def is_read_only(self, command: str) -> bool:
        """Check if command is read-only (doesn't modify files/git state)."""
        parts = command.strip().split()
        if not parts:
            return True
        return parts[0] in self.READ_ONLY_COMMANDS

    def execute(self, command: str) -> bool:
        """
        Execute a built-in command.

        Returns:
            True if command was handled, False otherwise
        """
        parts = command.strip().split()
        if not parts:
            return False

        cmd = parts[0]
        args = parts[1:]

        if cmd == "history":
            self._cmd_history(args)
            return True

        if cmd == "ls":
            # If any options are provided (starting with -), use detailed mode
            detailed = any(arg.startswith("-") for arg in args)
            # Filter out option flags from args for path determination
            path_args = [arg for arg in args if not arg.startswith("-")]
            self._cmd_ls(path_args, detailed=detailed)
            return True

        if cmd == "ll":
            self._cmd_ls(args, detailed=True)
            return True

        if cmd == "dir":
            self._cmd_ls(args, detailed=True)
            return True

        if cmd == "cat":
            self._cmd_cat(args)
            return True

        if cmd == "type":
            self._cmd_cat(args)
            return True

        if cmd == "clear":
            self._console.clear()
            return True

        if cmd == "pwd":
            self._cmd_pwd()
            return True

        if cmd in ("vi", "vim", "nano"):
            self._cmd_edit(args)
            return True

        if cmd == "aliases":
            self._cmd_aliases()
            return True

        if cmd == "help":
            self._cmd_help()
            return True

        if cmd == "cd":
            self._cmd_cd(args)
            return True

        if cmd == "mkdir":
            self._cmd_mkdir(args)
            return True

        if cmd == "rmdir":
            self._cmd_rmdir(args)
            return True

        if cmd == "rm":
            self._cmd_rm(args)
            return True

        if cmd == "cp":
            self._cmd_cp(args)
            return True

        if cmd == "mv":
            self._cmd_mv(args)
            return True

        if cmd == "touch":
            self._cmd_touch(args)
            return True

        if cmd == "echo":
            self._cmd_echo(args)
            return True

        return False

    def _cmd_history(self, args: list[str]):
        """Show or clear history."""
        if "-c" in args or "--clear" in args:
            self._console._history.clear()
            self._console._append_text("History cleared.\n", "#888888")
            return

        history = self._console._history.get_all()
        if not history:
            self._console._append_text("No history.\n", "#888888")
            return

        # History mit Nummern anzeigen
        for i, cmd in enumerate(history, 1):
            self._console._append_text(f"  {i:4d}  ", "#888888")
            self._console._append_text(f"{cmd}\n", "#d4d4d4")

    def _cmd_ls(self, args: list[str], detailed: bool = False):
        """List directory contents."""
        from pygitmerge.utils.logging_config import PerfTimer

        with PerfTimer(f"shell_{'ll' if detailed else 'ls'}") as timer:
            if not self._console._repo_path:
                self._console._append_error(_tr("No repository is currently open") + "\n")
                return

            # Pfad bestimmen - use current_dir as base
            base_dir = self._console._current_dir or self._console._repo_path
            path_arg = args[0] if args else "."
            target = base_dir / path_arg

            if not target.exists():
                self._console._append_error(f"ls: {path_arg}: No such file or directory\n")
                return

            # Get git status for all files
            git_status = self._get_git_status()

            if target.is_file():
                self._show_file_entry(target, detailed, git_status)
                timer.add_detail("files", 1)
                return

            # Directory listen
            try:
                entries = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))

                for entry in entries:
                    self._show_file_entry(entry, detailed, git_status)

                timer.add_detail("files", len(entries))

            except PermissionError:
                self._console._append_error(f"ls: {path_arg}: Permission denied\n")

    def _show_file_entry(self, path: Path, detailed: bool, git_status: dict[Path, tuple[str, str]]):
        """Show a single file/directory entry with git status."""
        name = path.name

        if detailed:
            # ll: Detaillierte Ausgabe wie ls -la
            try:
                st = path.stat()

                # Permissions
                mode = st.st_mode
                perms = self._format_permissions(mode)

                # Size
                size = st.st_size

                # Modification time
                mtime = datetime.fromtimestamp(st.st_mtime)
                time_str = mtime.strftime("%b %d %H:%M")

                # Format: drwxr-xr-x  4096 Jan 15 10:30 dirname
                self._console._append_text(f"{perms} ", "#888888")
                self._console._append_text(f"{size:>8} ", "#888888")
                self._console._append_text(f"{time_str} ", "#888888")

            except Exception:
                self._console._append_text("?????????? ", "#888888")

        # Get git status for this file
        status_char, status_symbol = git_status.get(path, ("", ""))

        # Status colors matching file_tree_widget.py
        status_colors = {
            "M": "#e65100",  # Orange for modified
            "A": "#2e7d32",  # Green for added
            "D": "#c62828",  # Red for deleted
            "?": "#1565c0",  # Blue for untracked
            "R": "#6a1b9a",  # Purple for renamed
        }

        # Determine color and display name
        if path.is_dir():
            display_name = f"{name}/"
            color = "#569cd6"  # Blue for folders
        elif status_char:
            # File has git status
            display_name = f"{name}{status_symbol}"
            color = status_colors.get(status_char, "#d4d4d4")
        else:
            # Normal file, no git changes
            display_name = name
            color = "#d4d4d4"

        self._console._append_text(f"{display_name}\n", color)

    def _format_permissions(self, mode: int) -> str:
        """Format file permissions like ls -l."""
        chars = []

        # File type
        if stat.S_ISDIR(mode):
            chars.append("d")
        elif stat.S_ISLNK(mode):
            chars.append("l")
        else:
            chars.append("-")

        # Owner permissions
        chars.append("r" if mode & stat.S_IRUSR else "-")
        chars.append("w" if mode & stat.S_IWUSR else "-")
        chars.append("x" if mode & stat.S_IXUSR else "-")

        # Group permissions
        chars.append("r" if mode & stat.S_IRGRP else "-")
        chars.append("w" if mode & stat.S_IWGRP else "-")
        chars.append("x" if mode & stat.S_IXGRP else "-")

        # Other permissions
        chars.append("r" if mode & stat.S_IROTH else "-")
        chars.append("w" if mode & stat.S_IWOTH else "-")
        chars.append("x" if mode & stat.S_IXOTH else "-")

        return "".join(chars)

    def _get_git_status(self) -> dict[Path, tuple[str, str]]:
        """
        Get git status for all files in repository.

        Returns:
            Dictionary mapping file paths to (status_char, status_symbol) tuples
            where status_char is M/A/D/?/R and status_symbol is " [M]"/" [A]"/etc.
        """
        if not self._console._repo_path:
            return {}

        from pygitmerge.utils.logging_config import PerfTimer

        try:
            with PerfTimer("git_status_shell") as timer:
                result = subprocess.run(
                    ["git", "status", "--porcelain"],
                    cwd=self._console._repo_path,
                    capture_output=True,
                    text=True,
                    timeout=2,
                    **get_subprocess_kwargs(),
                )
                timer.add_detail("context", "shell_ll")

            status_map = {}
            status_symbols = {
                "M": " [M]",
                "A": " [A]",
                "D": " [D]",
                "?": " [U]",  # Untracked
                "R": " [R]",
            }

            for line in result.stdout.splitlines():
                if len(line) < 3:
                    continue

                index_status = line[0]
                worktree_status = line[1]
                file_path = line[3:]

                # Determine the status character to use
                # Priority: worktree status > index status
                if worktree_status != " ":
                    status_char = worktree_status
                elif index_status != " ":
                    status_char = index_status
                else:
                    continue

                full_path = self._console._repo_path / file_path
                status_symbol = status_symbols.get(status_char, "")
                status_map[full_path] = (status_char, status_symbol)

            return status_map

        except Exception:
            return {}

    def _cmd_cat(self, args: list[str]):
        """Show file contents."""
        if not args:
            self._console._append_error("cat: missing file operand\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        # Use current_dir as base
        base_dir = self._console._current_dir or self._console._repo_path
        filepath = base_dir / args[0]

        if not filepath.exists():
            self._console._append_error(f"cat: {args[0]}: No such file or directory\n")
            return

        if filepath.is_dir():
            self._console._append_error(f"cat: {args[0]}: Is a directory\n")
            return

        try:
            content = filepath.read_text(encoding="utf-8", errors="replace")
            self._console._append_text(content, "#d4d4d4")
            if not content.endswith("\n"):
                self._console._append_text("\n")
        except Exception as e:
            self._console._append_error(f"cat: {args[0]}: {e}\n")

    def _cmd_pwd(self):
        """Print working directory."""
        if self._console._current_dir:
            self._console._append_text(f"{self._console._current_dir}\n", "#d4d4d4")
        elif self._console._repo_path:
            self._console._append_text(f"{self._console._repo_path}\n", "#d4d4d4")
        else:
            self._console._append_error(_tr("No repository is currently open") + "\n")

    def _cmd_edit(self, args: list[str]):
        """Open file in editor (vi/vim/nano)."""
        if not args:
            self._console._append_error("usage: vi <file>\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        # Use current_dir as base
        base_dir = self._console._current_dir or self._console._repo_path
        filepath = base_dir / args[0]

        # Emit signal to open editor dialog
        self._console.edit_file_requested.emit(str(filepath))

    def _cmd_aliases(self):
        """Show git aliases."""
        aliases = self._console._aliases.get_all()

        if not aliases:
            self._console._append_text("No git aliases configured.\n", "#888888")
            self._console._append_text("Add aliases to ~/.gitconfig:\n", "#888888")
            self._console._append_text("  [alias]\n", "#888888")
            self._console._append_text("    co = checkout\n", "#888888")
            return

        self._console._append_text("Git Aliases:\n", "#d4d4d4")

        max_len = max(len(a) for a in aliases)
        for alias, cmd in sorted(aliases.items()):
            self._console._append_text(f"  {alias:<{max_len}}  ", "#4ec9b0")  # Cyan
            self._console._append_text("→ ", "#888888")
            self._console._append_text(f"{cmd}\n", "#d4d4d4")

    def _cmd_help(self):
        """Show help information."""
        self._console._append_text("PyGitMerge Git Shell\n\n", "#d4d4d4")

        # Git Commands section
        self._console._append_text("Git Commands:\n", "#4ec9b0")  # Cyan
        self._console._append_text(
            "  "
            + _tr("All git commands are supported (git status, git log, git add, etc.)")
            + "\n\n",
            "#888888",
        )

        # Built-in Commands section
        self._console._append_text("Built-in Commands:\n", "#4ec9b0")  # Cyan
        commands = [
            ("help", _tr("Show this help")),
            ("history", _tr("Show command history")),
            ("history -c", _tr("Clear history")),
            ("cd [path]", _tr("Change directory (within repo)")),
            ("ls/dir [path]", _tr("List files")),
            ("ll [path]", _tr("List files with details")),
            ("cat/type <file>", _tr("Show file contents")),
            ("vi/vim/nano <file>", _tr("Open file in editor")),
            ("pwd", _tr("Show current directory")),
            ("mkdir <dir>", _tr("Create directory")),
            ("rmdir <dir>", _tr("Remove empty directory")),
            ("rm [-r] <file>", _tr("Delete file/directory")),
            ("cp <src> <dst>", _tr("Copy file/directory")),
            ("mv <src> <dst>", _tr("Move file/directory")),
            ("touch <file>", _tr("Create file/update timestamp")),
            ("echo <text>", _tr("Print text")),
            ("clear", _tr("Clear console")),
            ("aliases", _tr("Show git aliases")),
        ]

        max_len = max(len(cmd) for cmd, _ in commands)
        for cmd, desc in commands:
            self._console._append_text(f"  {cmd:<{max_len}}  ", "#d4d4d4")
            self._console._append_text(f"{desc}\n", "#888888")

        # Keyboard Shortcuts section
        self._console._append_text("\nKeyboard Shortcuts:\n", "#4ec9b0")  # Cyan
        shortcuts = [
            ("Tab", _tr("Auto-completion")),
            ("↑ / ↓", _tr("Navigate history")),
            ("Ctrl+C", _tr("Cancel input")),
            ("Ctrl+L", _tr("Clear console")),
        ]

        max_len = max(len(key) for key, _ in shortcuts)
        for key, desc in shortcuts:
            self._console._append_text(f"  {key:<{max_len}}  ", "#d4d4d4")
            self._console._append_text(f"{desc}\n", "#888888")

        self._console._append_text("\n")  # Extra newline at end

    def _cmd_cd(self, args: list[str]):
        """Change directory within repository."""
        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        # Get target directory
        if not args or args[0] in ("", "~"):
            # cd or cd ~ -> go to repo root
            target = self._console._repo_path
        elif args[0] == "-":
            # cd - -> go to previous directory
            if self._console._previous_dir:
                target = self._console._previous_dir
            else:
                self._console._append_error("cd: No previous directory\n")
                return
        else:
            # cd <path> -> resolve path
            path_arg = args[0]

            # Start from current directory
            if self._console._current_dir:
                base = self._console._current_dir
            else:
                base = self._console._repo_path

            # Resolve the path
            if Path(path_arg).is_absolute():
                target = Path(path_arg)
            else:
                target = base / path_arg

            # Normalize the path (resolve .. and .)
            try:
                target = target.resolve()
            except Exception:
                self._console._append_error(f"cd: {path_arg}: Invalid path\n")
                return

        # Verify target exists
        if not target.exists():
            self._console._append_error(f"cd: {args[0] if args else '~'}: No such directory\n")
            return

        # Verify it's a directory
        if not target.is_dir():
            self._console._append_error(f"cd: {args[0] if args else '~'}: Not a directory\n")
            return

        # SECURITY CHECK: Ensure target is within repository
        try:
            # Check if target is within repo_path
            target.relative_to(self._console._repo_path)
        except ValueError:
            # Target is outside repository
            self._console._append_error("cd: Cannot leave repository directory\n")
            return

        # All checks passed - change directory
        self._console._previous_dir = self._console._current_dir
        self._console._current_dir = target

    def _validate_path(self, path: Path) -> tuple[bool, str | None]:
        """
        Validate that path is within repository and not in .git.

        Args:
            path: Path to validate

        Returns:
            (is_valid, error_message)
        """
        try:
            # Resolve to absolute path
            resolved = path.resolve()

            # Check if within repo
            resolved.relative_to(self._console._repo_path)

            # Check if in .git directory
            git_dir = self._console._repo_path / ".git"
            try:
                resolved.relative_to(git_dir)
                return False, "Cannot modify .git directory"
            except ValueError:
                # Not in .git, that's good
                pass

            return True, None
        except ValueError:
            return False, "Cannot operate outside repository"
        except Exception as e:
            return False, str(e)

    def _resolve_path(self, path_arg: str) -> Path:
        """Resolve a path argument relative to current directory."""
        base_dir = self._console._current_dir or self._console._repo_path
        if Path(path_arg).is_absolute():
            return Path(path_arg)
        return base_dir / path_arg

    def _cmd_mkdir(self, args: list[str]):
        """Create directory."""
        if not args:
            self._console._append_error("mkdir: missing operand\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        # Skip -p flag if present (parents=True is always used)
        path_arg = args[1] if args[0] == "-p" and len(args) > 1 else args[0]

        target = self._resolve_path(path_arg)

        # Security check
        is_valid, error = self._validate_path(target)
        if not is_valid:
            self._console._append_error(f"mkdir: {error}\n")
            return

        if target.exists():
            self._console._append_error(f"mkdir: {path_arg}: File exists\n")
            return

        try:
            target.mkdir(parents=True, exist_ok=False)
            self._console._append_text(f"Created directory: {path_arg}\n", "#888888")
        except Exception as e:
            self._console._append_error(f"mkdir: {path_arg}: {e}\n")

    def _cmd_rmdir(self, args: list[str]):
        """Remove empty directory."""
        if not args:
            self._console._append_error("rmdir: missing operand\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        target = self._resolve_path(args[0])

        # Security check
        is_valid, error = self._validate_path(target)
        if not is_valid:
            self._console._append_error(f"rmdir: {error}\n")
            return

        if not target.exists():
            self._console._append_error(f"rmdir: {args[0]}: No such file or directory\n")
            return

        if not target.is_dir():
            self._console._append_error(f"rmdir: {args[0]}: Not a directory\n")
            return

        try:
            target.rmdir()  # Only removes empty directories
            self._console._append_text(f"Removed directory: {args[0]}\n", "#888888")
        except OSError:
            self._console._append_error(f"rmdir: {args[0]}: Directory not empty\n")
        except Exception as e:
            self._console._append_error(f"rmdir: {args[0]}: {e}\n")

    def _cmd_rm(self, args: list[str]):
        """Remove file or directory."""
        if not args:
            self._console._append_error("rm: missing operand\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        # Check for -r flag
        recursive = "-r" in args or "-rf" in args or "-fr" in args
        # Filter out flags
        file_args = [arg for arg in args if not arg.startswith("-")]

        if not file_args:
            self._console._append_error("rm: missing operand\n")
            return

        target = self._resolve_path(file_args[0])

        # Security check
        is_valid, error = self._validate_path(target)
        if not is_valid:
            self._console._append_error(f"rm: {error}\n")
            return

        if not target.exists():
            self._console._append_error(f"rm: {file_args[0]}: No such file or directory\n")
            return

        try:
            if target.is_dir():
                if not recursive:
                    self._console._append_error(f"rm: {file_args[0]}: Is a directory (use -r)\n")
                    return
                shutil.rmtree(target)
                self._console._append_text(f"Removed directory: {file_args[0]}\n", "#888888")
            else:
                target.unlink()
                self._console._append_text(f"Removed file: {file_args[0]}\n", "#888888")
        except Exception as e:
            self._console._append_error(f"rm: {file_args[0]}: {e}\n")

    def _cmd_cp(self, args: list[str]):
        """Copy file or directory."""
        if len(args) < 2:
            self._console._append_error("cp: missing file operand\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        src = self._resolve_path(args[0])
        dst = self._resolve_path(args[1])

        # Security check for both paths
        is_valid, error = self._validate_path(src)
        if not is_valid:
            self._console._append_error(f"cp: {error}\n")
            return

        is_valid, error = self._validate_path(dst)
        if not is_valid:
            self._console._append_error(f"cp: {error}\n")
            return

        if not src.exists():
            self._console._append_error(f"cp: {args[0]}: No such file or directory\n")
            return

        try:
            if src.is_dir():
                shutil.copytree(src, dst, dirs_exist_ok=False)
                self._console._append_text(f"Copied directory: {args[0]} -> {args[1]}\n", "#888888")
            else:
                shutil.copy2(src, dst)
                self._console._append_text(f"Copied file: {args[0]} -> {args[1]}\n", "#888888")
        except Exception as e:
            self._console._append_error(f"cp: {e}\n")

    def _cmd_mv(self, args: list[str]):
        """Move/rename file or directory."""
        if len(args) < 2:
            self._console._append_error("mv: missing file operand\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        src = self._resolve_path(args[0])
        dst = self._resolve_path(args[1])

        # Security check for both paths
        is_valid, error = self._validate_path(src)
        if not is_valid:
            self._console._append_error(f"mv: {error}\n")
            return

        is_valid, error = self._validate_path(dst)
        if not is_valid:
            self._console._append_error(f"mv: {error}\n")
            return

        if not src.exists():
            self._console._append_error(f"mv: {args[0]}: No such file or directory\n")
            return

        try:
            src.rename(dst)
            self._console._append_text(f"Moved: {args[0]} -> {args[1]}\n", "#888888")
        except Exception as e:
            self._console._append_error(f"mv: {e}\n")

    def _cmd_touch(self, args: list[str]):
        """Create file or update timestamp."""
        if not args:
            self._console._append_error("touch: missing file operand\n")
            return

        if not self._console._repo_path:
            self._console._append_error(_tr("No repository is currently open") + "\n")
            return

        target = self._resolve_path(args[0])

        # Security check
        is_valid, error = self._validate_path(target)
        if not is_valid:
            self._console._append_error(f"touch: {error}\n")
            return

        try:
            target.touch()
            if target.stat().st_size == 0:
                self._console._append_text(f"Created file: {args[0]}\n", "#888888")
            else:
                self._console._append_text(f"Updated timestamp: {args[0]}\n", "#888888")
        except Exception as e:
            self._console._append_error(f"touch: {args[0]}: {e}\n")

    def _cmd_echo(self, args: list[str]):
        """Print text to console."""
        if not args:
            self._console._append_text("\n")
            return

        # Join all args with space
        text = " ".join(args)
        self._console._append_text(f"{text}\n", "#d4d4d4")
