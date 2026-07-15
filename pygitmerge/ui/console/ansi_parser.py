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
ANSI escape code parser for terminal color support.

Converts ANSI escape sequences to Qt text formatting for display
in the console widget.
"""

import re

from PyQt6.QtGui import QColor, QTextCharFormat


class AnsiParser:
    """
    Parse ANSI escape codes and convert to Qt text formatting.

    Supports standard ANSI color codes (30-37, 90-97) and text
    attributes (bold, reset).
    """

    # ANSI color codes → Qt colors (optimized for dark background)
    COLORS = {
        "30": "#1e1e1e",  # Black
        "31": "#f44747",  # Red
        "32": "#89d185",  # Green
        "33": "#cca700",  # Yellow
        "34": "#569cd6",  # Blue
        "35": "#c586c0",  # Magenta
        "36": "#4ec9b0",  # Cyan
        "37": "#d4d4d4",  # White
        # Bright variants
        "90": "#808080",  # Bright Black (Gray)
        "91": "#f44747",  # Bright Red
        "92": "#89d185",  # Bright Green
        "93": "#cca700",  # Bright Yellow
        "94": "#569cd6",  # Bright Blue
        "95": "#c586c0",  # Bright Magenta
        "96": "#4ec9b0",  # Bright Cyan
        "97": "#ffffff",  # Bright White
    }

    # Regex for ANSI Escape Sequences
    ANSI_PATTERN = re.compile(r"\x1b\[([0-9;]*)m")

    def parse(self, text: str) -> list[tuple[str, QTextCharFormat]]:
        """
        Parse text with ANSI codes.

        Args:
            text: Text containing ANSI escape sequences

        Returns:
            List of (text, format) tuples where each segment has
            the appropriate Qt formatting applied
        """
        result = []
        current_format = QTextCharFormat()
        current_format.setForeground(QColor("#d4d4d4"))  # Default: light gray

        last_end = 0

        for match in self.ANSI_PATTERN.finditer(text):
            # Text before the match
            if match.start() > last_end:
                segment = text[last_end : match.start()]
                if segment:
                    result.append((segment, QTextCharFormat(current_format)))

            # Process ANSI code
            codes = match.group(1).split(";") if match.group(1) else ["0"]
            current_format = self._apply_codes(current_format, codes)

            last_end = match.end()

        # Rest of text
        if last_end < len(text):
            result.append((text[last_end:], QTextCharFormat(current_format)))

        return result

    def _apply_codes(self, fmt: QTextCharFormat, codes: list[str]) -> QTextCharFormat:
        """
        Apply ANSI codes to format.

        Args:
            fmt: Current text format
            codes: List of ANSI code strings

        Returns:
            New format with codes applied
        """
        new_fmt = QTextCharFormat(fmt)

        for code in codes:
            if code == "0":
                # Reset
                new_fmt = QTextCharFormat()
                new_fmt.setForeground(QColor("#d4d4d4"))
            elif code == "1":
                # Bold
                font = new_fmt.font()
                font.setBold(True)
                new_fmt.setFont(font)
            elif code == "22":
                # Normal (not bold)
                font = new_fmt.font()
                font.setBold(False)
                new_fmt.setFont(font)
            elif code in self.COLORS:
                # Foreground color
                new_fmt.setForeground(QColor(self.COLORS[code]))

        return new_fmt
