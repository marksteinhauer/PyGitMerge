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
Conflict controller.

Handles conflict resolution operations.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class ConflictController:
    """
    Controller for conflict resolution operations.

    Handles:
    - Resolving individual file conflicts
    - Conflict resolved callback
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_resolve_conflict(self, file_path) -> None:
        """
        Handle resolve conflict request from changes view.

        Args:
            file_path: Path to conflicted file
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.conflict_resolution_dialog import ConflictResolutionDialog

        # Ensure file_path is a Path object
        if not isinstance(file_path, Path):
            file_path = Path(file_path)

        dialog = ConflictResolutionDialog(w._git_wrapper, file_path, w)
        dialog.conflict_resolved.connect(self.on_conflict_resolved)
        dialog.exec()

    def on_conflict_resolved(self, file_path) -> None:
        """
        Handle conflict resolved signal.

        Args:
            file_path: Path to resolved file
        """
        w = self._window
        w._status_label.setText(w.tr("Conflict resolved: {path}").format(path=file_path))
        w._on_refresh()
        # Also refresh the current file view to update the conflict banner
        w._files_view.refresh_current_file()
        w._update_operation_menu_visibility()
