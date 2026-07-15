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
Word Splitter - Line splitting and joining for word-level merge.

This module provides functionality to split lines by delimiters and join them back.
Supports custom delimiters, regex patterns, and various options for handling
whitespace and consecutive delimiters.
"""

import re

from pygitmerge.core.exceptions import InvalidDelimiterError


class WordSplitter:
    """
    Handles splitting and joining of lines by delimiters.

    Supports:
    - Simple character delimiters (e.g., ',', ';', '/')
    - Multi-character delimiters (e.g., ', ', ' :: ')
    - Regex patterns (prefix with 'regex:')
    - Whitespace preservation
    - Consecutive delimiter handling

    Example:
        >>> splitter = WordSplitter(delimiter=',', preserve_whitespace=True)
        >>> words = splitter.split('a, b, c')
        >>> print(words)
        ['a', ' b', ' c']
        >>> line = splitter.join(words)
        >>> print(line)
        'a, b, c'
    """

    def __init__(
        self,
        delimiter: str,
        preserve_whitespace: bool = True,
        treat_consecutive_as_one: bool = False,
    ):
        """
        Initialize word splitter.

        Args:
            delimiter: Delimiter to split by. Use 'regex:' prefix for regex patterns.
            preserve_whitespace: If True, keep whitespace around delimiter
            treat_consecutive_as_one: If True, treat consecutive delimiters as single
                                     (e.g., 'a,,b' becomes ['a', 'b'] not ['a', '', 'b'])

        Raises:
            InvalidDelimiterError: If delimiter is empty or invalid
        """
        if not delimiter:
            raise InvalidDelimiterError("Delimiter cannot be empty")

        self.delimiter = delimiter
        self.preserve_whitespace = preserve_whitespace
        self.treat_consecutive_as_one = treat_consecutive_as_one
        self.is_regex = delimiter.startswith("regex:")

        # Validate regex if applicable
        if self.is_regex:
            pattern = delimiter[6:]  # Remove 'regex:' prefix
            try:
                re.compile(pattern)
            except re.error as e:
                raise InvalidDelimiterError(f"Invalid regex pattern: {e}")

    def split(self, line: str) -> list[str]:
        """
        Split line by delimiter.

        Args:
            line: Line to split

        Returns:
            List of words/parts

        Example:
            >>> splitter = WordSplitter(',')
            >>> splitter.split('a,b,c')
            ['a', 'b', 'c']
        """
        if not line:
            return []

        # Split by delimiter
        if self.is_regex:
            pattern = self.delimiter[6:]  # Remove 'regex:' prefix
            parts = re.split(pattern, line)
        else:
            parts = line.split(self.delimiter)

        # Handle consecutive delimiters
        if self.treat_consecutive_as_one:
            parts = [p for p in parts if p]  # Remove empty strings

        # Handle whitespace
        if not self.preserve_whitespace:
            parts = [p.strip() for p in parts]

        return parts

    def join(self, words: list[str], delimiter: str | None = None) -> str:
        """
        Join words back into a line.

        Args:
            words: List of words to join
            delimiter: Optional delimiter override (useful for regex splits)
                      If None, uses the original delimiter

        Returns:
            Joined line

        Example:
            >>> splitter = WordSplitter(',')
            >>> splitter.join(['a', 'b', 'c'])
            'a,b,c'
        """
        if not words:
            return ""

        # Use override delimiter if provided
        join_delimiter = delimiter if delimiter is not None else self.delimiter

        # For regex, we can't use the pattern to join
        # Use the provided delimiter or try to guess
        if self.is_regex and delimiter is None:
            join_delimiter = self._guess_join_delimiter(words)

        return join_delimiter.join(words)

    def _guess_join_delimiter(self, words: list[str]) -> str:
        """
        Guess appropriate delimiter for joining when regex was used.

        This is a heuristic fallback. For regex patterns, it's better to
        provide an explicit join delimiter.

        Args:
            words: List of words that were split

        Returns:
            Best-guess delimiter character
        """
        # Common delimiters in order of preference
        # TODO: Implement smart delimiter detection based on word patterns
        _candidates = [",", ";", "/", " ", "|", "\t", ":", ".", "\\"]  # noqa: F841

        # If we have at least 2 words, we can look for the original delimiter
        # by checking what characters might have been between them
        # This is a simplification - in practice, user should provide join delimiter

        return ","  # Safe default fallback


class QuoteAwareSplitter(WordSplitter):
    """
    Word splitter that respects quoted strings (CSV-style).

    This splitter will not split on delimiters inside quoted strings.

    Example:
        >>> splitter = QuoteAwareSplitter(delimiter=',')
        >>> words = splitter.split('a,"b,c",d')
        >>> print(words)
        ['a', '"b,c"', 'd']
    """

    def __init__(
        self,
        delimiter: str,
        quote_char: str = '"',
        preserve_whitespace: bool = True,
        treat_consecutive_as_one: bool = False,
    ):
        """
        Initialize quote-aware splitter.

        Args:
            delimiter: Delimiter to split by
            quote_char: Quote character to respect (default: ")
            preserve_whitespace: If True, keep whitespace
            treat_consecutive_as_one: If True, treat consecutive delimiters as one
        """
        super().__init__(delimiter, preserve_whitespace, treat_consecutive_as_one)
        self.quote_char = quote_char

        if self.is_regex:
            raise InvalidDelimiterError("QuoteAwareSplitter does not support regex delimiters")

    def split(self, line: str) -> list[str]:
        """
        Split line by delimiter, respecting quoted strings.

        Args:
            line: Line to split

        Returns:
            List of parts, with quoted strings kept intact
        """
        if not line:
            return []

        parts = []
        current_part = []
        in_quote = False
        i = 0

        while i < len(line):
            char = line[i]

            # Check for quote character
            if char == self.quote_char:
                in_quote = not in_quote
                current_part.append(char)
                i += 1
                continue

            # Check for delimiter (only if not in quotes)
            if not in_quote and line[i : i + len(self.delimiter)] == self.delimiter:
                # Found delimiter - save current part
                part = "".join(current_part)

                # Handle empty parts based on settings
                if part or not self.treat_consecutive_as_one:
                    if not self.preserve_whitespace:
                        part = part.strip()
                    parts.append(part)

                current_part = []
                i += len(self.delimiter)
                continue

            # Regular character
            current_part.append(char)
            i += 1

        # Add last part
        if current_part or not self.treat_consecutive_as_one:
            part = "".join(current_part)
            if not self.preserve_whitespace:
                part = part.strip()
            parts.append(part)

        return parts


def split_line(
    line: str,
    delimiter: str,
    preserve_whitespace: bool = True,
    treat_consecutive_as_one: bool = False,
    quote_aware: bool = False,
    quote_char: str = '"',
) -> list[str]:
    """
    Convenience function to split a line.

    Args:
        line: Line to split
        delimiter: Delimiter to split by
        preserve_whitespace: If True, keep whitespace
        treat_consecutive_as_one: If True, treat consecutive delimiters as one
        quote_aware: If True, respect quoted strings
        quote_char: Quote character (default: ")

    Returns:
        List of words/parts

    Example:
        >>> split_line('a,b,c', ',')
        ['a', 'b', 'c']
        >>> split_line('a, b, c', ',', preserve_whitespace=False)
        ['a', 'b', 'c']
        >>> split_line('a,"b,c",d', ',', quote_aware=True)
        ['a', '"b,c"', 'd']
    """
    if quote_aware:
        splitter = QuoteAwareSplitter(
            delimiter=delimiter,
            quote_char=quote_char,
            preserve_whitespace=preserve_whitespace,
            treat_consecutive_as_one=treat_consecutive_as_one,
        )
    else:
        splitter = WordSplitter(
            delimiter=delimiter,
            preserve_whitespace=preserve_whitespace,
            treat_consecutive_as_one=treat_consecutive_as_one,
        )

    return splitter.split(line)


def join_words(words: list[str], delimiter: str) -> str:
    """
    Convenience function to join words.

    Args:
        words: List of words to join
        delimiter: Delimiter to join with

    Returns:
        Joined line

    Example:
        >>> join_words(['a', 'b', 'c'], ',')
        'a,b,c'
    """
    splitter = WordSplitter(delimiter=delimiter)
    return splitter.join(words)


class FixedWidthSplitter:
    """
    Handles splitting and joining of fixed-width formatted lines.

    Fixed-width format means each column has a predefined width, with no
    delimiters between columns. Whitespace is used for padding.

    Example:
        >>> splitter = FixedWidthSplitter(column_widths=[12, 4, 13, 5])
        >>> columns = splitter.split("John Doe    25  New York     50000")
        >>> print(columns)
        ['John Doe', '25', 'New York', '50000']
        >>> line = splitter.join(columns)
        >>> print(line)
        'John Doe    25  New York     50000'
    """

    def __init__(
        self,
        column_widths: list[int],
        trim_whitespace: bool = True,
        padding_directions: list[str] | None = None,
        truncate_overflow: bool = False,
    ):
        """
        Initialize fixed-width splitter.

        Args:
            column_widths: List of column widths (in characters)
            trim_whitespace: If True, trim whitespace from columns when splitting
            padding_directions: Optional list of 'left' or 'right' per column
                               (for preserving alignment when joining)
            truncate_overflow: If True, truncate columns that exceed width on join

        Raises:
            InvalidDelimiterError: If column_widths is invalid
        """
        if not column_widths:
            raise InvalidDelimiterError("Column widths cannot be empty")
        if any(w <= 0 for w in column_widths):
            raise InvalidDelimiterError("Column widths must be positive integers")

        self.column_widths = column_widths
        self.trim_whitespace = trim_whitespace
        self.padding_directions = padding_directions or ["right"] * len(column_widths)
        self.truncate_overflow = truncate_overflow

        # Validate padding directions
        if len(self.padding_directions) != len(column_widths):
            raise InvalidDelimiterError(
                f"Padding directions count ({len(self.padding_directions)}) "
                f"must match column widths count ({len(column_widths)})"
            )

    def split(self, line: str) -> list[str]:
        """
        Split line by fixed column widths.

        Args:
            line: Line to split

        Returns:
            List of columns

        Example:
            >>> splitter = FixedWidthSplitter([12, 4, 13, 5])
            >>> splitter.split("John Doe    25  New York     50000")
            ['John Doe', '25', 'New York', '50000']
        """
        if not line:
            return []

        columns = []
        pos = 0

        for width in self.column_widths:
            # Extract column
            if pos + width <= len(line):
                column = line[pos : pos + width]
            else:
                # Not enough characters left - take what's available
                column = line[pos:] if pos < len(line) else ""

            # Trim whitespace if requested
            if self.trim_whitespace:
                column = column.strip()

            columns.append(column)
            pos += width

        return columns

    def join(self, columns: list[str]) -> str:
        """
        Join columns back into fixed-width format.

        Args:
            columns: List of column values

        Returns:
            Fixed-width formatted line

        Raises:
            InvalidDelimiterError: If column count mismatches or column exceeds width

        Example:
            >>> splitter = FixedWidthSplitter([12, 4, 13, 5])
            >>> splitter.join(['John Doe', '25', 'New York', '50000'])
            'John Doe    25  New York     50000'
        """
        if len(columns) != len(self.column_widths):
            raise InvalidDelimiterError(
                f"Column count mismatch: got {len(columns)} columns, "
                f"expected {len(self.column_widths)}"
            )

        result = []

        for col, width, direction in zip(
            columns, self.column_widths, self.padding_directions, strict=True
        ):
            # Check if column exceeds width
            if len(col) > width:
                if self.truncate_overflow:
                    # Truncate to fit
                    result.append(col[:width])
                else:
                    raise InvalidDelimiterError(
                        f"Column '{col}' ({len(col)} chars) exceeds width {width}. "
                        f"Enable truncate_overflow or adjust column widths."
                    )
            else:
                # Pad to width based on direction
                if direction == "left":
                    # Right-align (pad on left)
                    padded = col.rjust(width)
                else:
                    # Left-align (pad on right) - default
                    padded = col.ljust(width)

                result.append(padded)

        return "".join(result)


def split_fixed_width(
    line: str,
    column_widths: list[int],
    trim_whitespace: bool = True,
) -> list[str]:
    """
    Convenience function to split a fixed-width line.

    Args:
        line: Line to split
        column_widths: List of column widths
        trim_whitespace: If True, trim whitespace from columns

    Returns:
        List of columns

    Example:
        >>> split_fixed_width("John Doe    25  New York     50000", [12, 4, 13, 5])
        ['John Doe', '25', 'New York', '50000']
    """
    splitter = FixedWidthSplitter(
        column_widths=column_widths,
        trim_whitespace=trim_whitespace,
    )
    return splitter.split(line)


def join_fixed_width(
    columns: list[str],
    column_widths: list[int],
    padding_directions: list[str] | None = None,
    truncate_overflow: bool = False,
) -> str:
    """
    Convenience function to join columns into fixed-width format.

    Args:
        columns: List of column values
        column_widths: List of column widths
        padding_directions: Optional list of 'left' or 'right' per column
        truncate_overflow: If True, truncate columns that exceed width

    Returns:
        Fixed-width formatted line

    Raises:
        InvalidDelimiterError: If column count mismatches or column exceeds width

    Example:
        >>> join_fixed_width(['John Doe', '25', 'New York', '50000'], [12, 4, 13, 5])
        'John Doe    25  New York     50000'
    """
    splitter = FixedWidthSplitter(
        column_widths=column_widths,
        padding_directions=padding_directions,
        truncate_overflow=truncate_overflow,
    )
    return splitter.join(columns)
