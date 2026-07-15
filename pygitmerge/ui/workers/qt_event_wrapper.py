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
Qt wrapper for Git events.

Provides Qt signal-based interface to the pure Python GitEventEmitter.
This allows UI components to connect to Git events using Qt's signal/slot mechanism.
"""

from __future__ import annotations

from PyQt6.QtCore import QObject, pyqtSignal

from pygitmerge.core.git_events import GitCommandEvent, get_git_events


class QtGitEventEmitter(QObject):
    """
    Qt wrapper for GitEventEmitter.

    Provides a pyqtSignal that emits when Git commands are executed.
    Automatically connects to the core GitEventEmitter and converts
    callback events to Qt signals.
    """

    # Signal: command_name, args_dict, duration_ms, success, backend, stdout, stderr, source
    command_executed = pyqtSignal(str, dict, float, bool, str, str, str, str)

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._connected = False
        self._connect_to_core()

    def _connect_to_core(self) -> None:
        """Connect to the core event emitter."""
        if not self._connected:
            get_git_events().add_listener(self._on_core_event)
            self._connected = True

    def _disconnect_from_core(self) -> None:
        """Disconnect from the core event emitter."""
        if self._connected:
            get_git_events().remove_listener(self._on_core_event)
            self._connected = False

    def _on_core_event(self, event: GitCommandEvent) -> None:
        """Handle event from core emitter and emit Qt signal."""
        self.command_executed.emit(
            event.command,
            event.args,
            event.duration_ms,
            event.success,
            event.backend,
            event.stdout,
            event.stderr,
            event.source,
        )

    def __del__(self):
        """Clean up when object is deleted."""
        try:
            self._disconnect_from_core()
        except Exception:
            pass  # Ignore errors during cleanup


# Global singleton instance
_qt_git_events: QtGitEventEmitter | None = None


def get_qt_git_events() -> QtGitEventEmitter:
    """
    Get the global QtGitEventEmitter instance.

    Returns:
        The singleton QtGitEventEmitter
    """
    global _qt_git_events
    if _qt_git_events is None:
        _qt_git_events = QtGitEventEmitter()
    return _qt_git_events
