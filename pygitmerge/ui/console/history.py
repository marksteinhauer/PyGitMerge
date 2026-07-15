# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Persistente Command History für die Console."""

from pathlib import Path


class ConsoleHistory:
    """
    Persistente History für die Console.

    Speichert Commands in ~/.pygitmerge/console_history
    """

    MAX_ENTRIES = 500

    def __init__(self):
        self._history: list[str] = []
        self._index: int = -1
        self._current_input: str = ""
        self._history_file = self._get_history_file()
        self._load()

    def _get_history_file(self) -> Path:
        """Get path to history file."""
        config_dir = Path.home() / ".pygitmerge"
        config_dir.mkdir(exist_ok=True)
        return config_dir / "console_history"

    def _load(self):
        """Load history from file."""
        if self._history_file.exists():
            try:
                with open(self._history_file, encoding="utf-8") as f:
                    self._history = [line.strip() for line in f.readlines() if line.strip()][
                        -self.MAX_ENTRIES :
                    ]
            except Exception:
                self._history = []

    def _save(self):
        """Save history to file."""
        try:
            with open(self._history_file, "w", encoding="utf-8") as f:
                for cmd in self._history[-self.MAX_ENTRIES :]:
                    f.write(cmd + "\n")
        except Exception:
            pass

    def add(self, command: str):
        """Add command to history."""
        command = command.strip()
        if not command:
            return

        # Keine Duplikate hintereinander
        if self._history and self._history[-1] == command:
            return

        self._history.append(command)

        if len(self._history) > self.MAX_ENTRIES:
            self._history = self._history[-self.MAX_ENTRIES :]

        self._save()
        self._reset_navigation()

    def navigate_up(self, current_input: str) -> str | None:
        """Navigate to older command (↑)."""
        if not self._history:
            return None

        if self._index == -1:
            self._current_input = current_input
            self._index = len(self._history) - 1
        elif self._index > 0:
            self._index -= 1

        return self._history[self._index]

    def navigate_down(self) -> str | None:
        """Navigate to newer command (↓)."""
        if self._index == -1:
            return None

        self._index += 1

        if self._index >= len(self._history):
            self._index = -1
            return self._current_input

        return self._history[self._index]

    def _reset_navigation(self):
        """Reset navigation state."""
        self._index = -1
        self._current_input = ""

    def get_all(self) -> list[str]:
        """Get all history entries."""
        return list(self._history)

    def search(self, prefix: str) -> list[str]:
        """Search history for commands starting with prefix."""
        if not prefix:
            return []
        return [cmd for cmd in self._history if cmd.startswith(prefix)]

    def clear(self):
        """Clear all history."""
        self._history = []
        self._save()
        self._reset_navigation()
