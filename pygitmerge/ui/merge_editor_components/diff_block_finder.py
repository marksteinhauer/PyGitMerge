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
Diff Block Finder - Handles finding and analyzing diff blocks.

This module extracts diff block finding functionality from MergeEditorDialog.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from pygitmerge.ui.merge_editor_components.models import DiffBlock

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class DiffBlockFinder:
    """
    Finds and analyzes diff blocks in the merge editor.

    This class handles:
    - Finding diff blocks at specific lines
    - Finding contiguous blocks of specific types
    - Finding restorable blocks from source panels
    - Getting original content from source panels
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the diff block finder.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def find_diff_block_at_line(self, display_line: int) -> DiffBlock | None:
        """Find a diff block in the result panel at the given display line."""
        # Use the result view's diff type map to find diff regions
        if not hasattr(self._dialog, "_result_view") or self._dialog._result_view is None:
            return None

        diff_type_map = self._dialog._result_view.get_diff_type_map()
        diff_type = diff_type_map.get(display_line)

        # Only consider actual diff lines (not equal or phantom)
        if diff_type not in ("added", "deleted", "changed"):
            return None

        # Find the extent of this diff block
        start = display_line
        end = display_line + 1

        # Extend backwards
        while start > 0:
            prev_type = diff_type_map.get(start - 1)
            if prev_type in ("added", "deleted", "changed"):
                start -= 1
            else:
                break

        # Extend forwards
        max_line = max(diff_type_map.keys()) if diff_type_map else 0
        while end <= max_line:
            next_type = diff_type_map.get(end)
            if next_type in ("added", "deleted", "changed"):
                end += 1
            else:
                break

        return DiffBlock(
            tag=diff_type, other_start=start, other_end=end, this_start=start, this_end=end
        )

    def find_contiguous_added_block(self, display_line: int) -> tuple[int, int]:
        """
        Find contiguous block of 'added' lines at the given display line.

        Args:
            display_line: The display line to start from.

        Returns:
            Tuple of (start, end) display lines, where end is exclusive.
        """
        if not hasattr(self._dialog, "_result_view") or self._dialog._result_view is None:
            return (display_line, display_line + 1)

        diff_type_map = self._dialog._result_view.get_diff_type_map()

        # Find the extent of contiguous "added" lines
        start = display_line
        end = display_line + 1

        # Extend backwards (only "added" type)
        while start > 0:
            prev_type = diff_type_map.get(start - 1)
            if prev_type == "added":
                start -= 1
            else:
                break

        # Extend forwards (only "added" type)
        max_line = max(diff_type_map.keys()) if diff_type_map else 0
        while end <= max_line:
            next_type = diff_type_map.get(end)
            if next_type == "added":
                end += 1
            else:
                break

        return (start, end)

    def find_restorable_diff_block_at_line(
        self, display_line: int, source: str = "left"
    ) -> DiffBlock | None:
        """
        Find a diff block that can be restored from the specified source.

        Uses the VISUAL block boundaries (consecutive changed/added lines in the current
        diff_type_map) rather than SequenceMatcher blocks. This ensures the user gets
        exactly what they see highlighted, not potentially larger logical diff blocks.

        For each visual block, we compute the corresponding source line range using
        the CURRENT source view's line mapping (not original, since alignment changes).

        Args:
            display_line: The display line number (may include phantom lines)
            source: "left" to find block for restore from incoming, "right" for current

        Returns:
            DiffBlock with display line coordinates, or None if no restorable block
        """
        _log.info(
            f"find_restorable_diff_block_at_line(display_line={display_line}, source={source})"
        )

        if not hasattr(self._dialog, "_result_view") or self._dialog._result_view is None:
            _log.info("  No _result_view, returning None")
            return None

        diff_type_map = self._dialog._result_view.get_diff_type_map()
        diff_type = diff_type_map.get(display_line)
        _log.info(f"  diff_type at line {display_line} = {diff_type}")

        # Only diff blocks can be restored (changed, added, or phantom)
        if diff_type not in ("changed", "added", "phantom"):
            return None

        # Find the VISUAL block extent - consecutive lines of the SAME diff type
        display_start = display_line
        display_end = display_line + 1

        # Extend backwards to find start of visual block (same diff type only)
        while display_start > 0:
            prev_type = diff_type_map.get(display_start - 1)
            if prev_type == diff_type:
                display_start -= 1
            else:
                break

        # Extend forwards to find end of visual block (same diff type only)
        max_line = max(diff_type_map.keys()) if diff_type_map else 0
        while display_end <= max_line:
            next_type = diff_type_map.get(display_end)
            if next_type == diff_type:
                display_end += 1
            else:
                break

        # Special case: if the clicked line was a phantom, the block might be just phantoms
        if (
            diff_type == "phantom"
            and display_start == display_line
            and display_end == display_line + 1
        ):
            # Re-extend for phantom-only blocks
            while display_start > 0:
                prev_type = diff_type_map.get(display_start - 1)
                if prev_type == "phantom":
                    display_start -= 1
                else:
                    break
            while display_end <= max_line:
                next_type = diff_type_map.get(display_end)
                if next_type == "phantom":
                    display_end += 1
                else:
                    break

        _log.info(f"  Visual block: display_start={display_start}, display_end={display_end}")

        # Get the CURRENT source panel's view and line map
        if source == "left":
            source_view = self._dialog._incoming_view
        else:
            source_view = self._dialog._current_view

        source_line_map = source_view.get_line_number_map()
        source_phantoms = set(source_view.get_phantom_rows())
        _log.debug(f"  source_line_map has {len(source_line_map)} entries")
        _log.debug(f"  source has {len(source_phantoms)} phantom rows")

        # Find the source line range for this visual block
        source_start = None
        source_end = None

        for disp_line in range(display_start, display_end):
            real_source = source_line_map.get(disp_line)
            _log.debug(f"    disp_line={disp_line} -> real_source={real_source}")
            if real_source is not None and real_source >= 0:
                if source_start is None:
                    source_start = real_source
                source_end = real_source + 1

        _log.info(f"  Source lines: source_start={source_start}, source_end={source_end}")

        if source_start is not None and source_end is not None:
            return DiffBlock(
                tag="replace",
                other_start=display_start,
                other_end=display_end,
                this_start=source_start,  # Real source line range
                this_end=source_end,
            )

        # If no source lines found (all phantoms in source), return the display block
        # with 0-range source (will result in deletion)
        if source_start is None:
            _log.info("  No source lines found, returning DiffBlock with empty source range")
            return DiffBlock(
                tag="delete",
                other_start=display_start,
                other_end=display_end,
                this_start=0,
                this_end=0,
            )

        _log.info("  Returning None (fallthrough)")
        return None

    def get_original_content_for_line(self, source: str, display_line: int) -> str | None:
        """Get the original content from left or right panel for a display line."""
        if source == "left":
            source_view = self._dialog._incoming_view
            source_lines = self._dialog._incoming_lines
        else:
            source_view = self._dialog._current_view
            source_lines = self._dialog._current_lines

        # Check if this display line has content in the source view
        phantom_rows = set(source_view.get_phantom_rows())
        if display_line in phantom_rows:
            return None  # Source has phantom here, nothing to restore

        line_map = source_view.get_line_number_map()
        real_line = line_map.get(display_line)
        if real_line is None or real_line < 0:
            return None

        if 0 <= real_line < len(source_lines):
            return source_lines[real_line]
        return None

    def get_original_block_content(self, source: str, start: int, end: int) -> list[str]:
        """Get the original content from left or right panel for a display line range."""
        if source == "left":
            source_view = self._dialog._incoming_view
            source_lines = self._dialog._incoming_lines
        else:
            source_view = self._dialog._current_view
            source_lines = self._dialog._current_lines

        phantom_rows = set(source_view.get_phantom_rows())
        line_map = source_view.get_line_number_map()

        content = []
        for display_line in range(start, end):
            if display_line not in phantom_rows:
                real_line = line_map.get(display_line)
                if real_line is not None and 0 <= real_line < len(source_lines):
                    content.append(source_lines[real_line])

        return content

    def get_block_content_by_real_lines(
        self, source: str, real_start: int, real_end: int
    ) -> list[str]:
        """Get content from source using real (not display) line numbers."""
        if source == "left":
            source_lines = self._dialog._incoming_lines
        else:
            source_lines = self._dialog._current_lines

        content = []
        for real_line in range(real_start, real_end):
            if 0 <= real_line < len(source_lines):
                content.append(source_lines[real_line])

        return content
