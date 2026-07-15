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
View Alignment Manager - Handles aligned view operations.

This module extracts view alignment functionality from MergeEditorDialog.
"""

from __future__ import annotations

import difflib
import logging
from typing import TYPE_CHECKING

from pygitmerge.ui.merge_editor_components.models import DiffBlock

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog

_log = logging.getLogger(__name__)


class ViewAlignmentManager:
    """
    Manages view alignment operations for the merge editor.

    This class handles:
    - Re-aligning views after content changes
    - Extracting lines from views
    - Getting real result lines (excluding phantoms)
    - Computing diff mappings
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the view alignment manager.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def realign_views(self) -> None:
        """Re-create aligned views after changes to the result panel."""
        from pygitmerge.core.diff_alignment import create_three_way_alignment

        _log.info("realign_views() called")

        # Check if we have pending result lines from apply operations
        if (
            hasattr(self._dialog, "_pending_result_lines")
            and self._dialog._pending_result_lines is not None
        ):
            result_lines = self._dialog._pending_result_lines
            self._dialog._pending_result_lines = None  # Clear pending
            _log.info(f"  Using pending_result_lines: {len(result_lines)} lines")
            _log.debug(f"  pending first 3: {result_lines[:3] if result_lines else 'EMPTY'}")
        else:
            # Get the current result text (actual content, not display text with phantoms)
            result_lines = self.get_real_result_lines()
            _log.info(f"  Using get_real_result_lines: {len(result_lines)} lines")

        _log.info(
            f"  incoming: {len(self._dialog._incoming_lines)} lines, "
            f"current: {len(self._dialog._current_lines)} lines"
        )
        _log.debug(f"  result_lines first 3: {result_lines[:3] if result_lines else 'EMPTY'}")

        # Re-create aligned views
        _log.debug("  Calling create_three_way_alignment()")
        incoming_view, result_view, current_view = create_three_way_alignment(
            self._dialog._incoming_lines,
            result_lines,
            self._dialog._current_lines,
            algorithm=self._dialog._diff_algorithm,
        )

        _log.info(
            f"  Alignment result: incoming={len(incoming_view.lines)}, "
            f"result={len(result_view.lines)}, current={len(current_view.lines)}"
        )
        _log.debug(f"  result_view phantoms: {result_view.get_phantom_rows()}")

        # Store updated aligned views
        self._dialog._incoming_view = incoming_view
        self._dialog._result_view = result_view
        self._dialog._current_view = current_view

        # Set aligned content in all panels
        _log.debug("  Setting aligned content in panels")
        self._dialog.left_panel.set_aligned_content(incoming_view)
        self._dialog.middle_panel.set_aligned_content(result_view)
        self._dialog.right_panel.set_aligned_content(current_view)

        # Apply diff highlighting
        _log.debug("  Applying aligned highlighting")
        self._dialog._apply_aligned_highlighting()

        # Update the diff mappings for block restoration
        _log.debug("  Updating diff mappings")
        self.update_diff_mappings_aligned(result_lines)
        _log.info("realign_views() completed")

    def extract_lines_from_view(
        self,
        display_start: int,
        display_end: int,
        phantom_rows: set[int],
        line_map: dict[int, int],
        source_lines: list[str],
    ) -> list[str]:
        """
        Extract real lines from a display range, skipping phantom rows.

        Args:
            display_start: Start display line (inclusive)
            display_end: End display line (exclusive)
            phantom_rows: Set of phantom row indices
            line_map: Map from display line to real line number
            source_lines: Source lines to extract from

        Returns:
            List of extracted real lines
        """
        lines = []
        for row in range(display_start, display_end):
            if row not in phantom_rows:
                real_line = line_map.get(row)
                if real_line is not None and real_line >= 0 and real_line < len(source_lines):
                    lines.append(source_lines[real_line])
        return lines

    def get_real_result_lines(self) -> list[str]:
        """Get the actual result lines, excluding phantom lines."""
        _log.debug("get_real_result_lines() called")

        # Check if we have pending result lines from apply operations
        if (
            hasattr(self._dialog, "_pending_result_lines")
            and self._dialog._pending_result_lines is not None
        ):
            _log.debug(f"  Returning pending: {len(self._dialog._pending_result_lines)} lines")
            return self._dialog._pending_result_lines

        # If the middle panel has an aligned view, we need to extract real content
        if (
            hasattr(self._dialog.middle_panel, "_aligned_view")
            and self._dialog.middle_panel._aligned_view is not None
        ):
            aligned_view = self._dialog.middle_panel._aligned_view
            phantom_rows = set(aligned_view.get_phantom_rows())
            display_lines = self._dialog.middle_panel.editor.text().splitlines()

            _log.debug(f"  display_lines: {len(display_lines)}, phantom_rows: {len(phantom_rows)}")

            real_lines = []
            for i, line in enumerate(display_lines):
                if i not in phantom_rows:
                    real_lines.append(line)

            _log.debug(
                f"  Returning {len(real_lines)} real lines "
                f"(filtered out {len(phantom_rows)} phantoms)"
            )
            return real_lines
        else:
            # No aligned view, just return the text as-is
            lines = self._dialog.middle_panel.get_text().splitlines()
            _log.debug(f"  No aligned view, returning {len(lines)} lines directly")
            return lines

    def update_diff_mappings(self) -> None:
        """Update the diff mappings between panels (legacy mode without aligned views)."""
        result_lines = self._dialog.middle_panel.get_text().splitlines()
        self.update_diff_mappings_aligned(result_lines)

    def update_diff_mappings_aligned(self, result_lines: list[str]) -> None:
        """Update the diff mappings using the actual result lines (excludes phantoms)."""
        # Incoming to Result mapping
        matcher = difflib.SequenceMatcher(None, result_lines, self._dialog._incoming_lines)
        self._dialog._incoming_to_result_map = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag != "equal":
                self._dialog._incoming_to_result_map.append(
                    DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
                )

        # Current to Result mapping
        matcher = difflib.SequenceMatcher(None, result_lines, self._dialog._current_lines)
        self._dialog._current_to_result_map = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag != "equal":
                self._dialog._current_to_result_map.append(
                    DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
                )

    def compute_original_diff_mappings(self) -> None:
        """
        Compute and store the ORIGINAL diff mappings between incoming/current.

        These mappings define the original conflict blocks and should NOT change
        after the initial load. They are used for "Restore Block" functionality
        to maintain consistent block boundaries regardless of user edits.
        """
        logger = logging.getLogger(__name__)

        # Incoming vs Current - this defines the original conflicts
        # We compare incoming to current (the starting point for result)
        matcher = difflib.SequenceMatcher(
            None, self._dialog._current_lines, self._dialog._incoming_lines
        )
        self._dialog._original_incoming_blocks = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag != "equal":
                # i1:i2 = range in current (which is the initial result)
                # j1:j2 = range in incoming
                self._dialog._original_incoming_blocks.append(
                    DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
                )

        logger.info(
            f"compute_original_diff_mappings: "
            f"original_incoming_blocks={self._dialog._original_incoming_blocks}"
        )

        # Current vs Incoming (inverse) - for restore from current
        matcher = difflib.SequenceMatcher(
            None, self._dialog._incoming_lines, self._dialog._current_lines
        )
        self._dialog._original_current_blocks = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag != "equal":
                # i1:i2 = range in incoming
                # j1:j2 = range in current
                self._dialog._original_current_blocks.append(
                    DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
                )

        logger.info(
            f"compute_original_diff_mappings: "
            f"original_current_blocks={self._dialog._original_current_blocks}"
        )
