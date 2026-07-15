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
Virtual Line Merger - Create virtual files from split lines for word-level merging.

This module provides the VirtualLineMerger class that manages the splitting,
merging, and joining of lines for word-level merge operations.
"""

from dataclasses import dataclass
from pathlib import Path

from pygitmerge.core.delimiter_detector import DelimiterDetector
from pygitmerge.core.fixed_width_detector import detect_padding_direction
from pygitmerge.core.word_splitter import FixedWidthSplitter, QuoteAwareSplitter, WordSplitter


@dataclass
class WordMergeStats:
    """
    Statistics about word-level merge.

    Attributes:
        ours_count: Number of words in "ours" version
        base_count: Number of words in "base" version (0 if no base)
        theirs_count: Number of words in "theirs" version
        result_count: Number of words in merged result (set after merge)
        added_count: Estimated number of added words
        deleted_count: Estimated number of deleted words
        changed_count: Estimated number of changed words
    """

    ours_count: int
    base_count: int
    theirs_count: int
    result_count: int = 0
    added_count: int = 0
    deleted_count: int = 0
    changed_count: int = 0


class VirtualLineMerger:
    """
    Creates virtual files from split lines for word-level merging.

    This class handles the complete workflow:
    1. Split lines by delimiter
    2. Create virtual files (one word per line)
    3. After merge, join words back to single line

    Example:
        >>> merger = VirtualLineMerger(
        ...     ours_line="a,b,c,d",
        ...     base_line="a,b,c",
        ...     theirs_line="a,c,d,e",
        ...     delimiter=","
        ... )
        >>> ours, base, theirs = merger.get_virtual_files()
        >>> # User merges in editor...
        >>> merged_line = merger.join(["a", "c", "d", "e"])
        >>> print(merged_line)
        a,c,d,e
    """

    def __init__(
        self,
        ours_line: str,
        theirs_line: str,
        base_line: str | None = None,
        delimiter: str = ",",
        preserve_whitespace: bool = True,
        treat_consecutive_as_one: bool = False,
        quote_aware: bool = False,
        quote_char: str = '"',
        file_path: Path | None = None,
    ):
        """
        Initialize virtual line merger.

        Args:
            ours_line: Line from "ours" panel
            theirs_line: Line from "theirs" panel
            base_line: Line from "base" (common ancestor), can be None for 2-way merge
            delimiter: Delimiter to split by (can be 'regex:...' for regex patterns,
                      or 'fixed:12,4,13,5' for Fixed-Width format with column widths)
            preserve_whitespace: Keep whitespace around delimiter (ignored for Fixed-Width)
            treat_consecutive_as_one: Treat "a,,b" as 2 items not 3 (ignored for Fixed-Width)
            quote_aware: Use quote-aware splitting (CSV-style, ignored for Fixed-Width)
            quote_char: Quote character for quote-aware mode
            file_path: Optional file path (for context, logging)
        """
        self.ours_line = ours_line
        self.base_line = base_line
        self.theirs_line = theirs_line
        self.delimiter = delimiter
        self.preserve_whitespace = preserve_whitespace
        self.treat_consecutive_as_one = treat_consecutive_as_one
        self.quote_aware = quote_aware
        self.quote_char = quote_char
        self.file_path = file_path

        # Extract and store leading whitespace from ours_line (for preservation)
        self._leading_whitespace = self._extract_leading_whitespace(ours_line)

        # Create splitter
        self._splitter = self._create_splitter()

        # Split lines and strip leading whitespace from the content
        # (we'll add it back when joining)
        ours_stripped = ours_line[len(self._leading_whitespace) :]
        self.ours_words: list[str] = self._splitter.split(ours_stripped)
        self.base_words: list[str] = self._splitter.split(base_line) if base_line else []
        self.theirs_words: list[str] = self._splitter.split(theirs_line)

        # Result words (set after merge)
        self.result_words: list[str] | None = None

    def _extract_leading_whitespace(self, line: str) -> str:
        """
        Extract leading whitespace from a line.

        Args:
            line: Line to extract from

        Returns:
            Leading whitespace string (empty if none)
        """
        if not line:
            return ""

        # Count leading whitespace characters
        count = 0
        for char in line:
            if char in " \t":
                count += 1
            else:
                break

        return line[:count]

    def _create_splitter(self) -> WordSplitter | FixedWidthSplitter:
        """Create appropriate splitter based on settings."""
        # Check if delimiter spec is for Fixed-Width format
        if self.delimiter.startswith("fixed:"):
            # Parse column widths from spec: "fixed:12,4,13,5"
            widths_str = self.delimiter[6:]  # Remove "fixed:" prefix
            try:
                column_widths = [int(w.strip()) for w in widths_str.split(",")]

                # Auto-detect padding directions for better round-trip
                padding_directions = detect_padding_direction(self.ours_line, column_widths)

                return FixedWidthSplitter(
                    column_widths=column_widths,
                    trim_whitespace=True,  # For easier editing
                    padding_directions=padding_directions,
                    truncate_overflow=False,  # Don't truncate by default
                )
            except (ValueError, IndexError) as e:
                # Fallback to delimiter mode if parsing fails
                raise ValueError(f"Invalid Fixed-Width column spec '{self.delimiter}': {e}")

        elif self.quote_aware:
            return QuoteAwareSplitter(
                delimiter=self.delimiter,
                quote_char=self.quote_char,
                preserve_whitespace=self.preserve_whitespace,
                treat_consecutive_as_one=self.treat_consecutive_as_one,
            )
        else:
            return WordSplitter(
                delimiter=self.delimiter,
                preserve_whitespace=self.preserve_whitespace,
                treat_consecutive_as_one=self.treat_consecutive_as_one,
            )

    def get_virtual_files(self) -> tuple[str, str, str]:
        """
        Get virtual file contents (one word per line).

        Returns:
            Tuple of (ours_content, base_content, theirs_content)
            Each content is a string with one word per line.

        Example:
            >>> merger = VirtualLineMerger("a,b,c", "a,b", "a,b,d", delimiter=",")
            >>> ours, base, theirs = merger.get_virtual_files()
            >>> print(ours)
            a
            b
            c
        """
        ours_content = "\n".join(self.ours_words)
        base_content = "\n".join(self.base_words) if self.base_words else ""
        theirs_content = "\n".join(self.theirs_words)

        return (ours_content, base_content, theirs_content)

    def get_virtual_file_labels(self) -> tuple[str, str, str]:
        """
        Get suggested labels for virtual files.

        Returns:
            Tuple of (ours_label, base_label, theirs_label)

        Example:
            >>> merger = VirtualLineMerger("a,b", "a", "a,c", delimiter=",")
            >>> ours, base, theirs = merger.get_virtual_file_labels()
            >>> print(ours)
            Ours (2 words)
        """
        # Use "columns" for Fixed-Width format, "words" otherwise
        unit = "columns" if self.delimiter.startswith("fixed:") else "words"

        ours_label = f"Ours ({len(self.ours_words)} {unit})"
        base_label = f"Base ({len(self.base_words)} {unit})" if self.base_words else "Base"
        theirs_label = f"Theirs ({len(self.theirs_words)} {unit})"

        return (ours_label, base_label, theirs_label)

    def join(self, words: list[str], delimiter: str | None = None) -> str:
        """
        Join words back into a single line.

        Note: Leading whitespace is NOT automatically prepended here.
        The caller should preserve it separately if needed.

        Args:
            words: List of merged words (one word per line from editor)
            delimiter: Optional delimiter override (useful for regex splits)
                      If None, uses the original delimiter
                      Note: Ignored for Fixed-Width format

        Returns:
            Single line with delimiter (without leading whitespace)

        Example:
            >>> merger = VirtualLineMerger("a,b,c", "a,b", "a,c,d", delimiter=",")
            >>> merged = merger.join(["a", "c", "d"])
            >>> print(merged)
            a,c,d
        """
        # Store result for stats
        self.result_words = words

        # Use splitter's join method
        # FixedWidthSplitter.join() doesn't accept delimiter parameter
        if isinstance(self._splitter, FixedWidthSplitter):
            return self._splitter.join(words)
        else:
            return self._splitter.join(words, delimiter=delimiter)

    def join_from_content(self, content: str, delimiter: str | None = None) -> str:
        """
        Join from multiline content (one word per line).

        This is a convenience method for joining content directly from
        the editor without splitting first.

        Args:
            content: Multiline content (one word per line)
            delimiter: Optional delimiter override

        Returns:
            Single line with delimiter

        Example:
            >>> merger = VirtualLineMerger("a,b", "a", "a,c", delimiter=",")
            >>> content = "a\\nc\\nd"
            >>> merged = merger.join_from_content(content)
            >>> print(merged)
            a,c,d
        """
        words = content.strip().split("\n") if content else []
        return self.join(words, delimiter=delimiter)

    def get_stats(self) -> WordMergeStats:
        """
        Get statistics about the word-level merge.

        Returns:
            WordMergeStats object with counts

        Example:
            >>> merger = VirtualLineMerger("a,b,c", "a,b", "a,c,d", delimiter=",")
            >>> stats = merger.get_stats()
            >>> print(f"Ours: {stats.ours_count}, Theirs: {stats.theirs_count}")
            Ours: 3, Theirs: 3
        """
        # Basic counts
        ours_count = len(self.ours_words)
        base_count = len(self.base_words)
        theirs_count = len(self.theirs_words)
        result_count = len(self.result_words) if self.result_words else 0

        # Calculate changes (simplified set-based calculation)
        ours_set = set(self.ours_words)
        theirs_set = set(self.theirs_words)

        # Added: in theirs but not in ours
        added = len(theirs_set - ours_set)

        # Deleted: in ours but not in theirs
        deleted = len(ours_set - theirs_set)

        # Changed: symmetric difference
        changed = len(ours_set ^ theirs_set)

        return WordMergeStats(
            ours_count=ours_count,
            base_count=base_count,
            theirs_count=theirs_count,
            result_count=result_count,
            added_count=added,
            deleted_count=deleted,
            changed_count=changed,
        )

    def get_preview(self, max_items: int = 10) -> tuple[list[str], bool]:
        """
        Get preview of words for UI display.

        Args:
            max_items: Maximum number of items to return

        Returns:
            Tuple of (preview_items, has_more)
            preview_items: List of strings for display
            has_more: True if there are more items than max_items

        Example:
            >>> merger = VirtualLineMerger("a,b,c,d,e", delimiter=",")
            >>> preview, has_more = merger.get_preview(max_items=3)
            >>> print(preview)
            ['a', 'b', 'c']
            >>> print(has_more)
            True
        """
        # Use ours_words as the reference for preview
        words = self.ours_words

        if len(words) <= max_items:
            return words, False
        else:
            return words[:max_items], True

    def estimate_performance_impact(self) -> tuple[str, str]:
        """
        Estimate performance impact based on line/word counts.

        Returns:
            Tuple of (severity, message)
            severity: 'ok', 'warning', 'critical'
            message: Human-readable message

        Example:
            >>> merger = VirtualLineMerger("a," * 10000 + "b", delimiter=",")
            >>> severity, message = merger.estimate_performance_impact()
            >>> print(severity)
            critical
        """
        line_length = max(
            len(self.ours_line), len(self.theirs_line), len(self.base_line) if self.base_line else 0
        )
        word_count = max(len(self.ours_words), len(self.theirs_words), len(self.base_words))

        # Check line length
        if line_length > 100_000:
            return (
                "critical",
                f"Line is very long ({line_length:,} characters). Word-merge may be slow.",
            )
        elif line_length > 50_000:
            return (
                "warning",
                f"Line is long ({line_length:,} characters). Word-merge might take a moment.",
            )

        # Check word count
        if word_count > 10_000:
            return (
                "critical",
                f"Too many words ({word_count:,} items). Consider splitting manually first.",
            )
        elif word_count > 5_000:
            return "warning", f"Many words ({word_count:,} items). Word-merge might take a moment."
        elif word_count > 1_000:
            return (
                "warning",
                f"Large number of words ({word_count:,} items). Performance may be impacted.",
            )

        return "ok", f"Ready to merge {word_count} words."

    @classmethod
    def create_with_auto_detect(
        cls,
        ours_line: str,
        theirs_line: str,
        base_line: str | None = None,
        file_path: Path | None = None,
        **kwargs,
    ) -> "VirtualLineMerger":
        """
        Create VirtualLineMerger with auto-detected delimiter.

        Args:
            ours_line: Line from "ours" panel
            theirs_line: Line from "theirs" panel
            base_line: Line from "base" (optional)
            file_path: Optional file path for better detection
            **kwargs: Additional arguments passed to __init__

        Returns:
            VirtualLineMerger instance with auto-detected delimiter

        Example:
            >>> merger = VirtualLineMerger.create_with_auto_detect(
            ...     "a,b,c",
            ...     "a,c,d"
            ... )
            >>> print(merger.delimiter)
            ,
        """
        # Auto-detect delimiter from ours_line
        detector = DelimiterDetector(file_path=file_path)
        delimiter, confidence = detector.detect(ours_line)

        return cls(
            ours_line=ours_line,
            theirs_line=theirs_line,
            base_line=base_line,
            delimiter=delimiter,
            file_path=file_path,
            **kwargs,
        )

    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"VirtualLineMerger("
            f"delimiter={self.delimiter!r}, "
            f"ours={len(self.ours_words)} words, "
            f"base={len(self.base_words)} words, "
            f"theirs={len(self.theirs_words)} words"
            f")"
        )
