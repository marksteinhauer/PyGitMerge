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
Conflict resolver for parsing and resolving merge conflicts.
"""

import re

from pygitmerge.models.conflict import (
    ConflictMarker,
    ResolutionStrategy,
)


class ConflictResolver:
    """
    Parse and resolve merge conflicts.

    Handles:
    - Parsing conflict markers from files
    - Auto-resolving trivial conflicts
    - Applying resolution strategies
    """

    # Conflict marker patterns
    OURS_START = re.compile(r"^<{7} (.+)$")
    BASE_START = re.compile(r"^\|{7} (.+)$")
    SEPARATOR = re.compile(r"^={7}$")
    THEIRS_END = re.compile(r"^>{7} (.+)$")

    def __init__(self):
        """Initialize conflict resolver."""
        pass

    def parse_file_conflicts(self, content: str) -> list[ConflictMarker]:
        """
        Parse conflict markers from file content.

        Args:
            content: File content with conflict markers

        Returns:
            List of ConflictMarker objects
        """
        lines = content.splitlines(keepends=True)
        markers = []
        i = 0

        while i < len(lines):
            line = lines[i].rstrip("\n")

            # Check for start of conflict
            if self.OURS_START.match(line):
                marker = self._parse_conflict_block(lines, i)
                if marker:
                    markers.append(marker)
                    i = marker.end_line
                else:
                    i += 1
            else:
                i += 1

        return markers

    def _parse_conflict_block(self, lines: list[str], start_idx: int) -> ConflictMarker | None:
        """
        Parse a single conflict block starting at given index.

        Args:
            lines: All lines in file
            start_idx: Index of <<<<<<< line

        Returns:
            ConflictMarker or None if invalid
        """
        ours_content = []
        base_content = []
        theirs_content = []

        i = start_idx + 1
        state = "ours"  # ours, base, theirs

        while i < len(lines):
            line = lines[i].rstrip("\n")

            # Check for base marker
            if self.BASE_START.match(line):
                state = "base"
                i += 1
                continue

            # Check for separator
            if self.SEPARATOR.match(line):
                state = "theirs"
                i += 1
                continue

            # Check for end marker
            if self.THEIRS_END.match(line):
                # Found complete conflict
                return ConflictMarker(
                    start_line=start_idx + 1,
                    end_line=i + 1,
                    base_content=base_content,
                    ours_content=ours_content,
                    theirs_content=theirs_content,
                )

            # Add line to appropriate section
            if state == "ours":
                ours_content.append(line)
            elif state == "base":
                base_content.append(line)
            elif state == "theirs":
                theirs_content.append(line)

            i += 1

        # Incomplete conflict block
        return None

    def resolve_trivial(
        self, marker: ConflictMarker
    ) -> tuple[ResolutionStrategy, list[str]] | None:
        """
        Attempt to resolve a trivial conflict automatically.

        Returns (strategy, content) if trivial, None otherwise.

        Args:
            marker: Conflict marker to resolve

        Returns:
            Tuple of (strategy, resolved_content) or None
        """
        if not marker.is_trivial():
            return None

        # Ours equals base -> take theirs
        if marker.ours_content == marker.base_content:
            return (ResolutionStrategy.TAKE_THEIRS, marker.theirs_content)

        # Theirs equals base -> take ours
        if marker.theirs_content == marker.base_content:
            return (ResolutionStrategy.TAKE_OURS, marker.ours_content)

        # Both sides identical -> take either
        if marker.ours_content == marker.theirs_content:
            return (ResolutionStrategy.TAKE_OURS, marker.ours_content)

        return None

    def apply_resolution(
        self,
        content: str,
        marker: ConflictMarker,
        strategy: ResolutionStrategy,
    ) -> str:
        """
        Apply a resolution strategy to file content.

        Args:
            content: Original file content with markers
            marker: Conflict marker to resolve
            strategy: Resolution strategy to apply

        Returns:
            Resolved file content
        """
        lines = content.splitlines(keepends=True)

        # Determine which content to use
        if strategy == ResolutionStrategy.TAKE_OURS:
            replacement = marker.ours_content
        elif strategy == ResolutionStrategy.TAKE_THEIRS:
            replacement = marker.theirs_content
        elif strategy == ResolutionStrategy.TAKE_BOTH:
            replacement = marker.ours_content + marker.theirs_content
        else:
            # For MANUAL or AUTO, use marker.resolution if available
            replacement = marker.resolution or marker.ours_content

        # Build result
        result_lines = []

        # Lines before conflict
        result_lines.extend(lines[: marker.start_line - 1])

        # Resolved content (add newlines)
        for line in replacement:
            result_lines.append(line + "\n" if not line.endswith("\n") else line)

        # Lines after conflict
        if marker.end_line < len(lines):
            result_lines.extend(lines[marker.end_line :])

        return "".join(result_lines)

    def apply_custom_resolution(self, content: str, marker: ConflictMarker) -> str:
        """
        Apply custom resolution content from marker.

        Args:
            content: Original file content
            marker: Conflict marker with resolution set

        Returns:
            Resolved file content
        """
        if not marker.resolution:
            raise ValueError("Marker must have resolution content set")

        return self.apply_resolution(content, marker, ResolutionStrategy.MANUAL)

    def auto_resolve(self, content: str) -> tuple[str, list[ConflictMarker]]:
        """
        Auto-resolve all trivial conflicts in content.

        Args:
            content: File content with conflicts

        Returns:
            Tuple of (resolved_content, markers_with_status)
        """
        markers = self.parse_file_conflicts(content)
        resolved_content = content

        # Apply resolutions bottom-up. apply_resolution() indexes by the
        # marker's absolute line numbers (parsed once from the original
        # content); resolving a conflict changes the line count, so processing
        # top-down invalidated every later marker's line numbers and corrupted
        # files with 2+ trivial conflicts (BUG-M1). Going bottom-up keeps the
        # not-yet-applied markers' line numbers valid.
        for marker in sorted(markers, key=lambda m: m.start_line, reverse=True):
            result = self.resolve_trivial(marker)

            if result:
                strategy, resolved = result
                marker.resolved = True
                marker.resolution = resolved
                marker.strategy = ResolutionStrategy.AUTO

                # Apply resolution
                resolved_content = self.apply_resolution(
                    resolved_content,
                    marker,
                    strategy,
                )

        # Re-parse to update line numbers after resolutions
        remaining_markers = self.parse_file_conflicts(resolved_content)

        # Combine resolved and remaining markers
        all_markers = []

        # Add resolved markers
        for marker in markers:
            if marker.resolved:
                all_markers.append(marker)

        # Add remaining markers (unresolved)
        for marker in remaining_markers:
            marker.resolved = False
            all_markers.append(marker)

        return (resolved_content, all_markers)

    def has_conflicts(self, content: str) -> bool:
        """
        Check if content has any conflict markers.

        Args:
            content: File content to check

        Returns:
            True if conflicts found
        """
        markers = self.parse_file_conflicts(content)
        return len(markers) > 0

    def count_conflicts(self, content: str) -> int:
        """
        Count number of conflict regions in content.

        Args:
            content: File content

        Returns:
            Number of conflicts
        """
        markers = self.parse_file_conflicts(content)
        return len(markers)

    def extract_sides(self, content: str) -> tuple[str | None, str | None, str | None]:
        """
        Extract the three sides of a conflict (base, ours, theirs).

        For files with a single conflict, returns full file content
        for each side.

        Args:
            content: File content with conflict

        Returns:
            Tuple of (base_content, ours_content, theirs_content)
            Each may be None if not available
        """
        markers = self.parse_file_conflicts(content)

        if not markers:
            return (None, None, None)

        # Use first marker
        marker = markers[0]

        # Build full file content for each side
        lines = content.splitlines(keepends=True)

        def build_side(replacement: list[str]) -> str:
            result = []
            result.extend(lines[: marker.start_line - 1])
            for line in replacement:
                result.append(line + "\n" if not line.endswith("\n") else line)
            if marker.end_line < len(lines):
                result.extend(lines[marker.end_line :])
            return "".join(result)

        base_content = build_side(marker.base_content) if marker.has_base else None
        ours_content = build_side(marker.ours_content)
        theirs_content = build_side(marker.theirs_content)

        return (base_content, ours_content, theirs_content)
