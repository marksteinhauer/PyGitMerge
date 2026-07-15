# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Tab-Completion für die Git Console."""

import subprocess
from pathlib import Path

from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs


class GitCompleter:
    """
    Kontext-basierte Git-Completion.

    Analysiert den aktuellen Input und liefert passende Vorschläge.
    """

    # Git Subcommands
    GIT_COMMANDS = [
        "add",
        "bisect",
        "branch",
        "checkout",
        "cherry-pick",
        "clean",
        "clone",
        "commit",
        "config",
        "diff",
        "fetch",
        "grep",
        "init",
        "log",
        "merge",
        "mv",
        "pull",
        "push",
        "rebase",
        "reflog",
        "remote",
        "reset",
        "restore",
        "revert",
        "rm",
        "show",
        "stash",
        "status",
        "switch",
        "tag",
        "worktree",
    ]

    # Flags pro Subcommand
    GIT_FLAGS = {
        "checkout": [
            "--force",
            "-f",
            "--merge",
            "-m",
            "--ours",
            "--theirs",
            "--track",
            "-t",
            "--no-track",
            "--detach",
            "-b",
            "-B",
        ],
        "branch": [
            "--delete",
            "-d",
            "-D",
            "--force",
            "-f",
            "--move",
            "-m",
            "--all",
            "-a",
            "--remotes",
            "-r",
            "--list",
            "-l",
            "--merged",
            "--no-merged",
        ],
        "commit": [
            "--message",
            "-m",
            "--amend",
            "--no-edit",
            "--all",
            "-a",
            "--verbose",
            "-v",
            "--fixup",
            "--squash",
        ],
        "log": [
            "--oneline",
            "--graph",
            "--decorate",
            "--all",
            "--author=",
            "--since=",
            "--until=",
            "--grep=",
            "-n",
            "--stat",
            "--patch",
            "-p",
        ],
        "push": [
            "--force",
            "-f",
            "--force-with-lease",
            "--tags",
            "--delete",
            "-d",
            "--set-upstream",
            "-u",
            "--all",
            "--dry-run",
            "-n",
        ],
        "pull": [
            "--rebase",
            "-r",
            "--no-rebase",
            "--ff-only",
            "--no-ff",
            "--autostash",
            "--all",
        ],
        "merge": [
            "--no-ff",
            "--ff-only",
            "--squash",
            "--abort",
            "--continue",
            "--no-commit",
            "--edit",
            "-e",
        ],
        "rebase": [
            "--interactive",
            "-i",
            "--abort",
            "--continue",
            "--skip",
            "--onto",
            "--autostash",
        ],
        "reset": ["--soft", "--mixed", "--hard", "--keep", "--merge"],
        "stash": [
            "push",
            "pop",
            "apply",
            "drop",
            "list",
            "show",
            "clear",
            "--message",
            "-m",
            "--include-untracked",
            "-u",
        ],
        "diff": [
            "--staged",
            "--cached",
            "--stat",
            "--name-only",
            "--name-status",
            "--color",
            "--no-color",
            "--word-diff",
        ],
        "add": [
            "--all",
            "-A",
            "--patch",
            "-p",
            "--interactive",
            "-i",
            "--update",
            "-u",
            "--verbose",
            "-v",
        ],
        "remote": ["add", "remove", "rename", "show", "prune", "-v", "--verbose"],
        "fetch": ["--all", "--prune", "-p", "--tags", "--force", "-f", "--dry-run"],
        "clean": ["-f", "-d", "-n", "--dry-run", "-x", "-X", "-i"],
    }

    def __init__(self, repo_path: Path | None = None):
        self._repo_path = repo_path
        self._current_dir: Path | None = None
        self._branches_cache: list[str] = []
        self._branches_cache_time: float = 0

    def set_repo_path(self, path: Path | None):
        """Set repository path."""
        self._repo_path = path
        self._current_dir = None
        self._branches_cache = []
        self._branches_cache_time = 0

    def set_current_dir(self, path: Path | None):
        """Set current working directory for file completion."""
        self._current_dir = path

    def get_completions(self, text: str) -> list[str]:
        """
        Hole Completions basierend auf aktuellem Input.

        Args:
            text: Aktueller Input-Text

        Returns:
            Liste von möglichen Completions
        """
        text = text.lstrip()
        parts = text.split()

        # Built-in Commands liste
        builtin_commands = [
            "ls",
            "ll",
            "dir",
            "cat",
            "type",
            "pwd",
            "clear",
            "history",
            "cd",
            "vi",
            "vim",
            "nano",
            "aliases",
            "help",
            "mkdir",
            "rmdir",
            "rm",
            "cp",
            "mv",
            "touch",
            "echo",
        ]

        if not parts:
            # Empty input: only show "git" and built-in commands (sorted)
            return sorted(["git"] + builtin_commands)

        # Ersten Teil analysieren
        first = parts[0]

        # Built-in Commands mit File-Completion
        if first in (
            "ls",
            "ll",
            "dir",
            "cat",
            "type",
            "cd",
            "vi",
            "vim",
            "nano",
            "mkdir",
            "rmdir",
            "rm",
            "cp",
            "mv",
            "touch",
        ):
            return self._complete_files(parts)

        # Git Commands
        if first == "git":
            return self._complete_git(parts[1:], text)

        # Könnte ein Git-Subcommand ohne "git" sein
        if first in self.GIT_COMMANDS:
            return self._complete_git(parts, f"git {text}")

        # Erstes Wort noch nicht komplett
        if len(parts) == 1:
            # Git command itself + Built-ins matchen (NO git subcommands!)
            all_commands = ["git"] + builtin_commands
            return sorted([c for c in all_commands if c.startswith(first)])

        return []

    def _complete_git(self, parts: list[str], full_text: str) -> list[str]:
        """Complete git commands."""
        if not parts:
            return self.GIT_COMMANDS

        subcommand = parts[0]

        # Subcommand noch nicht komplett
        if len(parts) == 1 and not full_text.endswith(" "):
            return [c for c in self.GIT_COMMANDS if c.startswith(subcommand)]

        # Nach Subcommand: Kontext-spezifische Completion
        current = parts[-1] if len(parts) > 1 else ""

        # Flag-Completion (startet mit -)
        if current.startswith("-"):
            flags = self.GIT_FLAGS.get(subcommand, [])
            return [f for f in flags if f.startswith(current)]

        # Branch/File Completion basierend auf Subcommand
        if subcommand in ("checkout", "switch", "merge", "rebase", "branch"):
            branches = self._get_branches()
            if current:
                return [b for b in branches if b.startswith(current)]
            return branches

        if subcommand == "push":
            if len(parts) == 1 or (len(parts) == 2 and not full_text.endswith(" ")):
                # Remote completion
                remotes = self._get_remotes()
                if current:
                    return [r for r in remotes if r.startswith(current)]
                return remotes
            else:
                # Branch completion
                branches = self._get_local_branches()
                if current:
                    return [b for b in branches if b.startswith(current)]
                return branches

        if subcommand == "add":
            return self._get_changed_files(current)

        if subcommand == "stash" and len(parts) >= 2:
            stash_cmds = ["push", "pop", "apply", "drop", "list", "show", "clear"]
            if parts[1] in ("apply", "pop", "drop", "show"):
                return self._get_stashes(current)
            if current:
                return [c for c in stash_cmds if c.startswith(current)]
            return stash_cmds

        return []

    def _complete_files(self, parts: list[str]) -> list[str]:
        """Complete file/directory names."""
        if not self._repo_path:
            return []

        current = parts[-1] if len(parts) > 1 else ""

        # Use current directory if set, otherwise repo root
        working_dir = self._current_dir if self._current_dir else self._repo_path

        # Basis-Pfad bestimmen
        if "/" in current:
            base_path = working_dir / current.rsplit("/", 1)[0]
            prefix = current.rsplit("/", 1)[0] + "/"
            pattern = current.rsplit("/", 1)[1]
        else:
            base_path = working_dir
            prefix = ""
            pattern = current

        if not base_path.exists():
            return []

        results = []
        try:
            for item in base_path.iterdir():
                if item.name.startswith("."):
                    continue  # Hidden files überspringen
                name = prefix + item.name
                if item.is_dir():
                    name += "/"
                if not pattern or item.name.startswith(pattern):
                    results.append(name)
        except PermissionError:
            pass

        return sorted(results)

    def _get_branches(self) -> list[str]:
        """Get all branches (cached)."""
        import time

        now = time.time()

        # Cache für 3 Sekunden
        if now - self._branches_cache_time < 3 and self._branches_cache:
            return self._branches_cache

        if not self._repo_path:
            return []

        try:
            result = subprocess.run(
                ["git", "branch", "-a", "--format=%(refname:short)"],
                cwd=self._repo_path,
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )
            branches = [b.strip() for b in result.stdout.strip().split("\n") if b.strip()]

            # Remote-Branches auch ohne origin/ prefix
            cleaned = []
            for b in branches:
                cleaned.append(b)
                if b.startswith("origin/") and b != "origin/HEAD":
                    cleaned.append(b[7:])

            self._branches_cache = sorted(set(cleaned))
            self._branches_cache_time = now
            return self._branches_cache
        except Exception:
            return []

    def _get_local_branches(self) -> list[str]:
        """Get local branches only."""
        if not self._repo_path:
            return []
        try:
            result = subprocess.run(
                ["git", "branch", "--format=%(refname:short)"],
                cwd=self._repo_path,
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )
            return sorted([b.strip() for b in result.stdout.strip().split("\n") if b.strip()])
        except Exception:
            return []

    def _get_remotes(self) -> list[str]:
        """Get remote names."""
        if not self._repo_path:
            return ["origin"]
        try:
            result = subprocess.run(
                ["git", "remote"],
                cwd=self._repo_path,
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )
            remotes = [r.strip() for r in result.stdout.strip().split("\n") if r.strip()]
            return remotes if remotes else ["origin"]
        except Exception:
            return ["origin"]

    def _get_changed_files(self, prefix: str = "") -> list[str]:
        """Get list of changed files."""
        if not self._repo_path:
            return []
        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self._repo_path,
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )
            files = []
            for line in result.stdout.strip().split("\n"):
                if len(line) > 3:
                    f = line[3:].strip()
                    if not prefix or f.startswith(prefix):
                        files.append(f)
            return sorted(files)
        except Exception:
            return []

    def _get_stashes(self, prefix: str = "") -> list[str]:
        """Get stash entries."""
        if not self._repo_path:
            return []
        try:
            result = subprocess.run(
                ["git", "stash", "list", "--format=%gd"],
                cwd=self._repo_path,
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )
            stashes = [s.strip() for s in result.stdout.strip().split("\n") if s.strip()]
            if prefix:
                stashes = [s for s in stashes if s.startswith(prefix)]
            return stashes
        except Exception:
            return []
