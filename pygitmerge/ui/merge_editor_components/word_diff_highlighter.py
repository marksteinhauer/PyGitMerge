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
Word Diff Highlighter - Handles word-level diff highlighting.

This module provides word-level diff highlighting for both the MergeEditorDialog
(3-way) and the UnifiedDiffDialog (2-way). Core methods are static so they can
be reused without a MergeEditorDialog instance.
"""

from __future__ import annotations

import difflib
import re
from typing import TYPE_CHECKING

from pygitmerge.ui.merge_editor_components.constants import (
    INDICATOR_CHAR_ADDED,
    INDICATOR_CHAR_CHANGED,
)

if TYPE_CHECKING:
    from pygitmerge.core.diff_alignment import AlignedView
    from pygitmerge.ui.merge_editor import MergeEditorDialog
    from pygitmerge.ui.merge_editor_components.scintilla_editor import ScintillaEditor


class WordDiffHighlighter:
    """
    Handles word-level diff highlighting for the merge editor.

    This class highlights specific words/characters that differ between
    panels when word-level diff is enabled. Core highlighting methods are
    static and can be used independently of a MergeEditorDialog instance.
    """

    def __init__(self, dialog: MergeEditorDialog):
        """
        Initialize the word diff highlighter.

        Args:
            dialog: The parent MergeEditorDialog instance
        """
        self._dialog = dialog

    def apply_word_diff_for_aligned_views(self) -> None:
        """Apply word-level diff highlighting for aligned views (3-way).

        For "changed" lines, this highlights the specific words/characters
        that differ between the panels.
        """
        # Check if we have aligned views
        if not hasattr(self._dialog, "_incoming_view") or self._dialog._incoming_view is None:
            return
        if not hasattr(self._dialog, "_result_view") or self._dialog._result_view is None:
            return
        if not hasattr(self._dialog, "_current_view") or self._dialog._current_view is None:
            return

        # Get the aligned lines from each view
        incoming_lines = self._dialog._incoming_view.lines
        result_lines = self._dialog._result_view.lines
        current_lines = self._dialog._current_view.lines

        # All views should have the same number of display rows
        num_rows = len(incoming_lines)

        # Clear existing indicators first
        self._dialog.left_panel.editor.clear_indicators()
        self._dialog.right_panel.editor.clear_indicators()
        self._dialog.middle_panel.editor.clear_indicators()

        # Process each row - apply word diff for "changed" lines
        for row in range(num_rows):
            incoming_line = incoming_lines[row] if row < len(incoming_lines) else None
            result_line = result_lines[row] if row < len(result_lines) else None
            current_line = current_lines[row] if row < len(current_lines) else None

            # Left panel (incoming): compare with result
            if (
                incoming_line
                and result_line
                and incoming_line.diff_type == "changed"
                and not incoming_line.is_phantom
                and not result_line.is_phantom
            ):
                WordDiffHighlighter.apply_word_diff_to_line(
                    self._dialog.left_panel.editor,
                    row,
                    incoming_line.content,
                    result_line.content,
                )

            # Right panel (current): compare with result
            if (
                current_line
                and result_line
                and current_line.diff_type == "changed"
                and not current_line.is_phantom
                and not result_line.is_phantom
            ):
                WordDiffHighlighter.apply_word_diff_to_line(
                    self._dialog.right_panel.editor,
                    row,
                    current_line.content,
                    result_line.content,
                )

            # Middle panel (result): compare with incoming (or current if no incoming diff)
            if result_line and not result_line.is_phantom:
                if (
                    incoming_line
                    and incoming_line.diff_type == "changed"
                    and not incoming_line.is_phantom
                ):
                    WordDiffHighlighter.apply_word_diff_to_line(
                        self._dialog.middle_panel.editor,
                        row,
                        result_line.content,
                        incoming_line.content,
                    )
                elif (
                    current_line
                    and current_line.diff_type == "changed"
                    and not current_line.is_phantom
                ):
                    WordDiffHighlighter.apply_word_diff_to_line(
                        self._dialog.middle_panel.editor,
                        row,
                        result_line.content,
                        current_line.content,
                    )

    @staticmethod
    def apply_word_diff_for_two_way_views(
        left_editor: ScintillaEditor,
        right_editor: ScintillaEditor,
        left_view: AlignedView,
        right_view: AlignedView,
    ) -> None:
        """Apply word-level diff highlighting for two-way aligned views.

        Used by UnifiedDiffDialog and similar 2-panel diff viewers.

        Args:
            left_editor: The left ScintillaEditor
            right_editor: The right ScintillaEditor
            left_view: The left AlignedView from create_two_way_alignment
            right_view: The right AlignedView from create_two_way_alignment
        """
        left_lines = left_view.lines
        right_lines = right_view.lines
        num_rows = len(left_lines)

        # Clear existing indicators first
        left_editor.clear_indicators()
        right_editor.clear_indicators()

        for row in range(num_rows):
            left_line = left_lines[row] if row < len(left_lines) else None
            right_line = right_lines[row] if row < len(right_lines) else None

            if (
                left_line
                and right_line
                and left_line.diff_type == "changed"
                and not left_line.is_phantom
                and not right_line.is_phantom
            ):
                # Left editor: highlight what differs from right
                WordDiffHighlighter.apply_word_diff_to_line(
                    left_editor, row, left_line.content, right_line.content
                )
                # Right editor: highlight what differs from left
                WordDiffHighlighter.apply_word_diff_to_line(
                    right_editor, row, right_line.content, left_line.content
                )

    @staticmethod
    def apply_word_diff_to_line(
        editor: ScintillaEditor, display_row: int, my_line: str, other_line: str
    ) -> None:
        """Apply word-level diff highlighting to a single line.

        Args:
            editor: The ScintillaEditor to apply highlighting to
            display_row: The display row number (0-indexed)
            my_line: The line content in this editor
            other_line: The line content from the comparison editor
        """
        if not my_line or not other_line:
            return

        # Calculate byte offset for the start of this line
        text = editor.text()
        lines = text.split("\n")

        base_offset = 0
        for i in range(display_row):
            if i < len(lines):
                base_offset += len(lines[i]) + 1  # +1 for newline

        # Tokenize into words while preserving positions
        other_tokens = WordDiffHighlighter._tokenize_with_positions(other_line)
        my_tokens = WordDiffHighlighter._tokenize_with_positions(my_line)

        # Extract just the token strings for comparison
        other_words = [t[0] for t in other_tokens]
        my_words = [t[0] for t in my_tokens]

        # Compare at word level
        word_matcher = difflib.SequenceMatcher(None, other_words, my_words)

        # Collect change regions and merge adjacent ones
        change_regions: list[tuple[int, int, str]] = []

        for tag, _i1, _i2, j1, j2 in word_matcher.get_opcodes():
            if tag == "equal":
                continue

            # Get the character range for the affected tokens in my_line
            if j1 < len(my_tokens) and j2 > j1:
                start_char = my_tokens[j1][1]
                end_char = my_tokens[j2 - 1][2]
                change_regions.append((start_char, end_char, tag))

        # Merge adjacent change regions (separated only by whitespace)
        merged_regions = WordDiffHighlighter._merge_adjacent_regions(change_regions, my_line)

        # Apply indicators for merged regions
        for start_char, end_char, tag in merged_regions:
            length = end_char - start_char
            start_pos = base_offset + start_char

            if tag == "insert":
                editor.apply_indicator(INDICATOR_CHAR_ADDED, start_pos, length)
            elif tag == "replace":
                editor.apply_indicator(INDICATOR_CHAR_CHANGED, start_pos, length)

    @staticmethod
    def _tokenize_with_positions(line: str) -> list[tuple[str, int, int]]:
        """Split line into tokens (words/operators/whitespace) with positions."""
        tokens = []
        for match in re.finditer(r"\S+|\s+", line):
            tokens.append((match.group(), match.start(), match.end()))
        return tokens

    @staticmethod
    def _merge_adjacent_regions(
        change_regions: list[tuple[int, int, str]], my_line: str
    ) -> list[tuple[int, int, str]]:
        """Merge adjacent change regions that are separated only by whitespace."""
        merged_regions: list[tuple[int, int, str]] = []
        for start_char, end_char, tag in change_regions:
            if merged_regions:
                prev_start, prev_end, prev_tag = merged_regions[-1]
                # Check if current region is adjacent
                between = my_line[prev_end:start_char]
                if between.strip() == "" and len(between) <= 3:
                    merged_tag = "replace" if prev_tag == "replace" or tag == "replace" else tag
                    merged_regions[-1] = (prev_start, end_char, merged_tag)
                    continue
            merged_regions.append((start_char, end_char, tag))
        return merged_regions
