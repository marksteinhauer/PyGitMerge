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
Line Origin Manager - Handles line origin tracking and tooltips.

This module extracts line origin functionality from MergeEditorDialog.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pygitmerge.ui.merge_editor_components.constants import (
    MARKER_FROM_LEFT,
    MARKER_FROM_RIGHT,
    MARKER_MANUAL,
    ORIGIN_BOTH,
    ORIGIN_LEFT,
    ORIGIN_MANUAL,
    ORIGIN_RIGHT,
)

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog


class LineOriginManager:
    """
    Manages line origin tracking for the merge editor.

    This class handles:
    - Tracking which lines came from which source
    - Providing tooltips for line origins
    - Clearing line origins
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the line origin manager.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def track_line_origins(self, start_line: int, line_count: int, origin: str) -> None:
        """
        Track the origin of lines in the result editor.

        Args:
            start_line: The starting line number (0-based) in the result
            line_count: Number of lines to track
            origin: Origin type (ORIGIN_LEFT, ORIGIN_RIGHT, ORIGIN_MANUAL, ORIGIN_BOTH)
        """
        # Shift existing origins after the insertion point
        new_origins: dict[int, str] = {}
        for line_num, orig in self._dialog._line_origins.items():
            if line_num >= start_line:
                # This line will be shifted by the new lines
                new_origins[line_num] = orig
            else:
                new_origins[line_num] = orig

        # Update with new positions and add new origins
        self._dialog._line_origins = {}
        for line_num, orig in new_origins.items():
            if line_num < start_line:
                self._dialog._line_origins[line_num] = orig
            # Lines at/after start_line will be replaced by new content

        # Add origins for the new lines
        for i in range(line_count):
            self._dialog._line_origins[start_line + i] = origin

    def apply_origin_markers(self) -> None:
        """
        Origin tracking is kept for data purposes but no longer shows visual markers.
        Origin information is now shown via tooltips on hover instead.
        """
        # No visual markers - origin info is shown in tooltips
        pass

    def clear_line_origins(self) -> None:
        """Clear all tracked line origins."""
        self._dialog._line_origins.clear()
        # Also clear visual markers
        editor = self._dialog.middle_panel.editor
        editor.markerDeleteAll(MARKER_FROM_LEFT)
        editor.markerDeleteAll(MARKER_FROM_RIGHT)
        editor.markerDeleteAll(MARKER_MANUAL)

    def get_line_origin(self, line: int) -> str | None:
        """
        Get the origin of a specific line.

        Args:
            line: Line number (0-based)

        Returns:
            Origin type or None if not tracked
        """
        return self._dialog._line_origins.get(line)

    def get_line_origins(self) -> dict[int, str]:
        """Get all tracked line origins."""
        return self._dialog._line_origins.copy()

    def get_line_origin_tooltip(self, display_line: int) -> str | None:
        """Get tooltip text for a line showing its origin.

        Args:
            display_line: Display line number (0-based, includes phantoms)

        Returns:
            Tooltip text or None if no origin info available
        """
        # Convert display line to real line
        if not hasattr(self._dialog, "_result_view") or self._dialog._result_view is None:
            return None

        line_map = self._dialog._result_view.get_line_number_map()
        real_line = line_map.get(display_line)

        if real_line is None or real_line < 0:
            return None  # Phantom line, no origin

        origin = self._dialog._line_origins.get(real_line)
        if origin is None:
            return None

        # Return human-readable tooltip
        # ↵ points left (from left), ↳ points right (from right)
        if origin == ORIGIN_LEFT:
            return "↵ Accepted from Left (Incoming)"
        elif origin == ORIGIN_RIGHT:
            return "↳ Accepted from Right (Current)"
        elif origin == ORIGIN_MANUAL:
            return "✎ Manually edited"
        elif origin == ORIGIN_BOTH:
            return "Both sides identical"

        return None
