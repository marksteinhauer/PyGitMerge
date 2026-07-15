# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Data models for the Merge Editor."""

import logging
from dataclasses import dataclass

# Re-export DiffBlock from core models for backwards compatibility
from pygitmerge.models.diff import DiffBlock

__all__ = ["DiffBlock", "EditCommand", "UndoStack", "ConflictRegion", "parse_conflict_file"]

# Module-level logger
_log = logging.getLogger("pygitmerge.merge_editor.models")


@dataclass
class EditCommand:
    """Represents an undoable edit operation."""

    old_text: str
    new_text: str
    description: str


class UndoStack:
    """Undo/Redo stack for the merge editor."""

    def __init__(self, max_size: int = 50):
        self._undo_stack: list[EditCommand] = []
        self._redo_stack: list[EditCommand] = []
        self._max_size = max_size

    def push(self, command: EditCommand):
        """Push a new edit command onto the undo stack."""
        self._undo_stack.append(command)
        self._redo_stack.clear()  # Clear redo on new action
        if len(self._undo_stack) > self._max_size:
            self._undo_stack.pop(0)

    def undo(self) -> EditCommand | None:
        """Pop and return the last edit command for undoing."""
        if self._undo_stack:
            cmd = self._undo_stack.pop()
            self._redo_stack.append(cmd)
            return cmd
        return None

    def redo(self) -> EditCommand | None:
        """Pop and return the last undone command for redoing."""
        if self._redo_stack:
            cmd = self._redo_stack.pop()
            self._undo_stack.append(cmd)
            return cmd
        return None

    def can_undo(self) -> bool:
        """Check if undo is available."""
        return len(self._undo_stack) > 0

    def can_redo(self) -> bool:
        """Check if redo is available."""
        return len(self._redo_stack) > 0

    def clear(self):
        """Clear both stacks."""
        self._undo_stack.clear()
        self._redo_stack.clear()


@dataclass
class ConflictRegion:
    """A single conflict region in a file."""

    current_label: str
    incoming_label: str
    current_lines: list[str]
    incoming_lines: list[str]
    start_line: int
    end_line: int


def parse_conflict_file(content: str) -> tuple[str, str, str, str, str, list[ConflictRegion]]:
    """
    Parse a file with Git conflict markers.

    Returns:
        Tuple of (current_text, incoming_text, result_text, current_label, incoming_label, conflict_regions)
    """
    _log.info("parse_conflict_file() called")
    _log.info(f"  content length={len(content)} chars")

    lines = content.splitlines(keepends=True)
    _log.info(f"  total lines={len(lines)}")

    current_lines = []
    incoming_lines = []
    current_label = "HEAD"
    incoming_label = "INCOMING"
    conflict_regions: list[ConflictRegion] = []

    in_conflict = False
    in_current = False
    in_base = False  # diff3: inside the "|||||||" base section
    conflict_start_line = 0
    conflict_current_lines: list[str] = []
    conflict_incoming_lines: list[str] = []
    temp_current_label = ""
    temp_incoming_label = ""

    # Track line number in the cleaned current version (for navigation)
    current_line_num = 0

    for _line_idx, line in enumerate(lines):
        stripped = line.rstrip("\n\r")

        if stripped.startswith("<<<<<<<"):
            in_conflict = True
            in_current = True
            in_base = False
            conflict_start_line = current_line_num
            conflict_current_lines = []
            conflict_incoming_lines = []
            parts = stripped.split(" ", 1)
            if len(parts) > 1:
                temp_current_label = parts[1].strip()
                if not current_label or current_label == "HEAD":
                    current_label = temp_current_label
            continue

        # diff3/zdiff3 conflict style: "|||||||" introduces the common-ancestor
        # (base) section between ours and theirs. Without handling it the base
        # block and this marker line were collected as "current"/ours content
        # and ended up in the saved file (BUG-M5). Skip the base section.
        if stripped.startswith("|||||||") and in_conflict:
            in_current = False
            in_base = True
            continue

        if stripped == "=======" and in_conflict:
            in_current = False
            in_base = False
            continue

        if stripped.startswith(">>>>>>>") and in_conflict:
            in_conflict = False
            parts = stripped.split(" ", 1)
            if len(parts) > 1:
                temp_incoming_label = parts[1].strip()
                if not incoming_label or incoming_label == "INCOMING":
                    incoming_label = temp_incoming_label

            # Record the conflict region (line numbers in the cleaned current version)
            conflict_regions.append(
                ConflictRegion(
                    current_label=temp_current_label or current_label,
                    incoming_label=temp_incoming_label or incoming_label,
                    current_lines=conflict_current_lines.copy(),
                    incoming_lines=conflict_incoming_lines.copy(),
                    start_line=conflict_start_line,
                    end_line=current_line_num + len(conflict_current_lines) - 1,
                )
            )
            continue

        if in_conflict:
            if in_base:
                # Base (ancestor) lines belong to neither side — drop them.
                continue
            if in_current:
                current_lines.append(line)
                conflict_current_lines.append(line.rstrip("\n\r"))
                current_line_num += 1
            else:
                incoming_lines.append(line)
                conflict_incoming_lines.append(line.rstrip("\n\r"))
        else:
            current_lines.append(line)
            incoming_lines.append(line)
            current_line_num += 1

    current_text = "".join(current_lines)
    incoming_text = "".join(incoming_lines)

    _log.info("  parse_conflict_file() result:")
    _log.info(f"    current_text: {len(current_text)} chars, {len(current_lines)} lines")
    _log.info(f"    incoming_text: {len(incoming_text)} chars, {len(incoming_lines)} lines")
    _log.info(f"    current_label={current_label!r}")
    _log.info(f"    incoming_label={incoming_label!r}")
    _log.info(f"    conflict_regions: {len(conflict_regions)}")
    for i, cr in enumerate(conflict_regions):
        _log.debug(
            f"      region[{i}]: lines {cr.start_line}-{cr.end_line}, "
            f"current={len(cr.current_lines)} lines, incoming={len(cr.incoming_lines)} lines"
        )

    return current_text, incoming_text, content, current_label, incoming_label, conflict_regions
