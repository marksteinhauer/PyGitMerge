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
Git Events system for broadcasting Git command executions.

This module provides a global event emitter that broadcasts
Git operations to listeners (like the Git Command Panel).

Note: This module is UI-framework agnostic. It uses a pure Python
callback pattern. For Qt integration, use the Qt wrapper in
pygitmerge/ui/workers/qt_event_wrapper.py.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class GitCommandEvent:
    """Data class representing a Git command execution event."""

    command: str
    args: dict
    duration_ms: float
    success: bool
    backend: str
    stdout: str
    stderr: str
    source: str


# Type alias for event listeners
GitEventListener = Callable[[GitCommandEvent], None]


class GitEventEmitter:
    """
    Event emitter for Git command executions.

    Calls registered listeners when Git commands are executed,
    allowing components to react and display the commands.

    This is a pure Python implementation using callbacks.
    For Qt signal integration, wrap this with QtGitEventEmitter.
    """

    def __init__(self):
        self._listeners: list[GitEventListener] = []

    def add_listener(self, listener: GitEventListener) -> None:
        """
        Add a listener for command events.

        Args:
            listener: Callback function that receives GitCommandEvent
        """
        if listener not in self._listeners:
            self._listeners.append(listener)

    def remove_listener(self, listener: GitEventListener) -> None:
        """
        Remove a listener.

        Args:
            listener: The listener to remove
        """
        if listener in self._listeners:
            self._listeners.remove(listener)

    def clear_listeners(self) -> None:
        """Remove all listeners."""
        self._listeners.clear()

    def emit_command(
        self,
        command: str,
        args: dict | None = None,
        duration_ms: float = 0,
        success: bool = True,
        backend: str = "pygit2",
        stdout: str = "",
        stderr: str = "",
        source: str = "user",
    ) -> None:
        """
        Emit a command execution event to all listeners.

        Args:
            command: The git command name (e.g., "checkout", "commit")
            args: Dictionary of arguments
            duration_ms: Duration of the command in milliseconds
            success: Whether the command succeeded
            backend: Backend used ("pygit2" or "cli")
            stdout: Standard output from the command
            stderr: Standard error from the command
            source: Source of command ("user" or "internal")
        """
        event = GitCommandEvent(
            command=command,
            args=args or {},
            duration_ms=duration_ms,
            success=success,
            backend=backend,
            stdout=stdout,
            stderr=stderr,
            source=source,
        )

        for listener in self._listeners:
            try:
                listener(event)
            except Exception as e:
                logger.warning(f"Error in git event listener: {e}")


# Global singleton instance
_git_events: GitEventEmitter | None = None


def get_git_events() -> GitEventEmitter:
    """
    Get the global GitEventEmitter instance.

    Returns:
        The singleton GitEventEmitter
    """
    global _git_events
    if _git_events is None:
        _git_events = GitEventEmitter()
    return _git_events


def reset_git_events() -> None:
    """
    Reset the global GitEventEmitter instance.

    Useful for tests or when reinitializing the application.
    """
    global _git_events
    if _git_events is not None:
        _git_events.clear_listeners()
    _git_events = None


def emit_git_command(
    command: str,
    args: dict | None = None,
    duration_ms: float = 0,
    success: bool = True,
    backend: str = "pygit2",
    stdout: str = "",
    stderr: str = "",
    source: str = "user",
) -> None:
    """
    Convenience function to emit a git command event.

    Args:
        command: The git command name (e.g., "checkout", "commit")
        args: Dictionary of arguments
        duration_ms: Duration of the command in milliseconds
        success: Whether the command succeeded
        backend: Backend used ("pygit2" or "cli")
        stdout: Standard output from the command
        stderr: Standard error from the command
        source: Source of command ("user" or "internal")
    """
    get_git_events().emit_command(
        command, args, duration_ms, success, backend, stdout, stderr, source
    )
