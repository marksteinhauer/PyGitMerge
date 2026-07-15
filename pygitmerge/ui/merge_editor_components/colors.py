# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Color definitions and theme support for the Merge Editor."""

from PyQt6.QtGui import QColor


class LightDiffColors:
    """Diff colors for light theme."""

    ADDED_BG = QColor(200, 255, 200)  # Light green for added lines
    DELETED_BG = QColor(255, 200, 200)  # Light red for deleted lines
    CHANGED_BG = QColor(255, 255, 180)  # Light yellow for changed lines
    HEADER_BG = QColor(232, 232, 232)  # Light gray for headers
    FILEPATH_FG = QColor(0, 102, 204)  # Dark blue for file paths
    # Character-level indicators
    CHAR_ADDED = QColor("#006400")  # Dark green for added chars
    CHAR_DELETED = QColor("#8B0000")  # Dark red for deleted chars
    CHAR_CHANGED = QColor("#CC7000")  # Orange for changed chars
    # Editor colors
    CARET_LINE_BG = QColor("#E8E8E8")  # Light gray for current line
    PAPER_BG = QColor("#FFFFFF")  # White background
    MARGIN_BG = QColor("#F0F0F0")  # Light gray margin
    MARGIN_FG = QColor("#808080")  # Gray line numbers
    # Base panel (read-only reference)
    BASE_PAPER_BG = QColor("#F0F0F0")  # Light gray background for base panel
    # Phantom line (padding for alignment)
    PHANTOM_BG = QColor("#E8E8E8")  # Slightly darker gray for phantom lines
    # Origin markers (for result editor - show where content came from)
    ORIGIN_LEFT_BG = QColor(200, 220, 255)  # Light blue - from left/incoming
    ORIGIN_RIGHT_BG = QColor(230, 200, 255)  # Light violet - from right/current
    ORIGIN_MANUAL_BG = QColor(200, 255, 200)  # Light green - manually edited
    # Timeline stats colors
    STATS_ADDED_FG = QColor(46, 125, 50)  # Dark green for +stats
    STATS_DELETED_FG = QColor(198, 40, 40)  # Dark red for -stats
    # Pin button colors
    PIN_ACTIVE_BG = QColor(255, 213, 79)  # Bright yellow for pinned
    PIN_ACTIVE_BORDER = QColor(255, 179, 0)  # Gold border
    # Pinned item background
    PINNED_ITEM_BG = QColor(255, 249, 196)  # Light yellow background
    PINNED_ITEM_BORDER = QColor(251, 192, 45)  # Gold border
    # Commit view colors
    UNPUSHED_BG = QColor(235, 243, 255)  # Very light blue for unpushed commits
    UNPUSHED_FG = QColor(30, 64, 175)  # Dark blue text for unpushed commits
    SEARCH_HIGHLIGHT = QColor(255, 235, 59)  # Yellow for search highlights
    # Conflict markers (for 3-way merge editor)
    CONFLICT_MARKER_FG = QColor("#8B0000")  # Dark red for markers
    CONFLICT_MARKER_BG = QColor("#FFE0E0")  # Light red background
    CONFLICT_OURS_BG = QColor("#E8F5E9")  # Light green for "ours" section
    CONFLICT_THEIRS_BG = QColor("#FFEBEE")  # Light red for "theirs" section
    # Merge resolution status colors
    MERGE_STATUS_PENDING_BG = QColor("#FFF3E0")  # Light orange for pending conflicts
    MERGE_STATUS_RESOLVED_BG = QColor("#E8F5E9")  # Light green for all resolved
    MERGE_COMPLETE_BUTTON_BG = QColor("#4CAF50")  # Green for complete button
    MERGE_COMPLETE_BUTTON_FG = QColor("white")  # White text
    # Conflict list view colors
    CONFLICT_RESOLVED_ITEM_BG = QColor(240, 255, 240)  # Very light green (#f0fff0)
    # Warning/Error colors
    WARNING_FG = QColor("#d73a49")  # Red for warnings


class DarkDiffColors:
    """Diff colors for dark theme."""

    # More visible diff backgrounds that work with syntax highlighting
    ADDED_BG = QColor(35, 61, 41)  # Subtle dark green for added lines
    DELETED_BG = QColor(72, 36, 36)  # Subtle dark red for deleted lines
    CHANGED_BG = QColor(50, 40, 55)  # Subtle dark violet for changed lines
    HEADER_BG = QColor(50, 55, 60)  # Dark blue-grey for headers
    FILEPATH_FG = QColor(120, 180, 255)  # Light blue for file paths
    # Character-level indicators - softer colors for dark mode
    CHAR_ADDED = QColor("#89D185")  # VS Code-like green for added chars
    CHAR_DELETED = QColor("#F14C4C")  # VS Code-like red for deleted chars
    CHAR_CHANGED = QColor("#569CD6")  # Blue box for changed chars (matches keyword color)
    # Editor colors
    CARET_LINE_BG = QColor("#2D2D2D")  # Dark gray for current line
    PAPER_BG = QColor("#1E1E1E")  # Dark background
    MARGIN_BG = QColor("#252526")  # Dark margin
    MARGIN_FG = QColor("#858585")  # Light gray line numbers
    # Base panel (read-only reference)
    BASE_PAPER_BG = QColor("#2A2A2A")  # Slightly lighter dark for base panel
    # Phantom line (padding for alignment)
    PHANTOM_BG = QColor("#2D2D2D")  # Slightly lighter for phantom lines
    # Origin markers (for result editor - show where content came from)
    ORIGIN_LEFT_BG = QColor(40, 60, 90)  # Dark blue - from left/incoming
    ORIGIN_RIGHT_BG = QColor(70, 40, 90)  # Dark violet - from right/current
    ORIGIN_MANUAL_BG = QColor(40, 70, 40)  # Dark green - manually edited
    # Timeline stats colors
    STATS_ADDED_FG = QColor(129, 199, 132)  # Light green for +stats
    STATS_DELETED_FG = QColor(229, 115, 115)  # Light red for -stats
    # Pin button colors
    PIN_ACTIVE_BG = QColor(109, 93, 26)  # Dark gold for pinned
    PIN_ACTIVE_BORDER = QColor(157, 133, 38)  # Gold border
    # Pinned item background
    PINNED_ITEM_BG = QColor(61, 52, 24)  # Dark yellow/gold background
    PINNED_ITEM_BORDER = QColor(139, 117, 34)  # Gold border
    # Commit view colors
    UNPUSHED_BG = QColor(38, 48, 62)  # Subtle blue-gray for unpushed commits
    UNPUSHED_FG = QColor(147, 197, 253)  # Light blue text for unpushed commits
    SEARCH_HIGHLIGHT = QColor(255, 235, 59)  # Yellow for search highlights (same as light)
    # Conflict markers (for 3-way merge editor)
    CONFLICT_MARKER_FG = QColor("#cc6666")  # Red-ish for markers
    CONFLICT_MARKER_BG = QColor("#3d2020")  # Dark red background
    CONFLICT_OURS_BG = QColor("#1e3a1e")  # Dark green for "ours" section
    CONFLICT_THEIRS_BG = QColor("#3a1e1e")  # Dark red for "theirs" section
    # Merge resolution status colors
    MERGE_STATUS_PENDING_BG = QColor("#3d3020")  # Dark orange for pending conflicts
    MERGE_STATUS_RESOLVED_BG = QColor("#1e3a1e")  # Dark green for all resolved
    MERGE_COMPLETE_BUTTON_BG = QColor("#2E7D32")  # Darker green for complete button
    MERGE_COMPLETE_BUTTON_FG = QColor("white")  # White text
    # Conflict list view colors
    CONFLICT_RESOLVED_ITEM_BG = QColor(30, 50, 30)  # Dark green for resolved items
    # Warning/Error colors
    WARNING_FG = QColor("#f14c4c")  # Lighter red for warnings in dark theme


def is_dark_theme() -> bool:
    """Detect if the system is using a dark theme."""
    from PyQt6.QtGui import QPalette
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance()
    if app:
        palette = app.palette()
        # Compare window background lightness - dark themes have low values
        bg_color = palette.color(QPalette.ColorRole.Window)
        # If background is darker than midpoint (127), it's a dark theme
        return bg_color.lightness() < 127
    return False


def get_diff_colors():
    """Get the appropriate diff colors based on the current theme."""
    if is_dark_theme():
        return DarkDiffColors
    return LightDiffColors


# Legacy alias for backward compatibility
DiffColors = LightDiffColors


class LightGraphColors:
    """Graph branch colors for light theme."""

    # Vibrant colors with good contrast on light backgrounds
    COLORS = [
        QColor("#2E7D32"),  # Dark Green (main branch)
        QColor("#1976D2"),  # Dark Blue
        QColor("#F57C00"),  # Dark Orange
        QColor("#C2185B"),  # Dark Pink
        QColor("#7B1FA2"),  # Dark Purple
        QColor("#0097A7"),  # Dark Cyan
        QColor("#5D4037"),  # Brown
        QColor("#455A64"),  # Blue Grey
    ]


class DarkGraphColors:
    """Graph branch colors for dark theme."""

    # Lighter, more saturated colors with good contrast on dark backgrounds
    COLORS = [
        QColor("#66BB6A"),  # Light Green (main branch)
        QColor("#42A5F5"),  # Light Blue
        QColor("#FFA726"),  # Light Orange
        QColor("#EC407A"),  # Light Pink
        QColor("#AB47BC"),  # Light Purple
        QColor("#26C6DA"),  # Light Cyan
        QColor("#A1887F"),  # Light Brown
        QColor("#78909C"),  # Light Blue Grey
    ]


def get_graph_colors():
    """Get the appropriate graph colors based on the current theme."""
    if is_dark_theme():
        return DarkGraphColors
    return LightGraphColors
