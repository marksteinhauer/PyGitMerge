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
Font utilities for consistent font handling across platforms.

This module provides helper functions for getting platform-appropriate fonts,
particularly for monospace fonts which are critical for code editors.

Windows Font Issue:
- Windows does not have font aliases like "monospace" (Linux/macOS concept)
- setFamily("monospace") fails silently and falls back to system default (Arial)
- Solution: Explicitly specify platform-appropriate monospace fonts
"""

import platform

from PyQt6.QtGui import QFont, QFontInfo


def get_monospace_font(point_size: int = 10) -> QFont:
    """
    Get a platform-appropriate monospace font.

    This function returns a QFont configured with the best available monospace
    font for the current platform. It uses a fallback chain to ensure a
    monospace font is always available.

    Platform-specific fonts:
    - Windows: Consolas (Vista+), Courier New (95+), Lucida Console (2000+)
    - macOS: SF Mono, Monaco, Menlo, Courier
    - Linux: DejaVu Sans Mono, Liberation Mono, Courier

    Args:
        point_size: Font size in points (default: 10)

    Returns:
        QFont: Configured monospace font

    Example:
        >>> font = get_monospace_font(10)
        >>> editor.setFont(font)
    """
    font = QFont()
    font.setStyleHint(QFont.StyleHint.Monospace)

    # Determine platform-specific font families
    system = platform.system()

    if system == "Windows":
        # Windows-specific monospace fonts (in preference order)
        # Consolas: Modern, clear, available since Vista
        # Courier New: Classic, available since Windows 95
        # Lucida Console: Fallback, available since Windows 2000
        families = ["Consolas", "Courier New", "Lucida Console"]
    elif system == "Darwin":  # macOS
        # macOS-specific monospace fonts
        # SF Mono: Modern, macOS 10.12+
        # Monaco: Classic macOS font
        # Menlo: Modern alternative
        # Courier: Universal fallback
        families = ["SF Mono", "Monaco", "Menlo", "Courier"]
    else:  # Linux and other Unix-like systems
        # Linux-specific monospace fonts
        # DejaVu Sans Mono: Default on many distros
        # Liberation Mono: Alternative, Red Hat-based systems
        # Courier: Universal fallback
        families = ["DejaVu Sans Mono", "Liberation Mono", "Courier"]

    # Try each font family in order until we find one that exists
    # QFontInfo tells us which font Qt actually resolved to
    for family in families:
        font.setFamily(family)
        # Verify the font actually exists using QFontInfo
        # (QFont.family() lies - it returns what you set, not what Qt uses!)
        actual_family = QFontInfo(font).family()
        if actual_family == family:
            # Font found and loaded successfully
            break
        # If not found, try next in list

    # Configure font properties
    font.setFixedPitch(True)  # Ensure fixed-width characters
    font.setPointSize(point_size)

    return font


def get_editor_font() -> QFont:
    """Get the editor font as configured in EditorSettings.

    Returns a QFont using the user-configured family and size,
    falling back to platform-appropriate monospace defaults.
    """
    from pygitmerge.utils.editor_settings import get_editor_settings

    es = get_editor_settings()
    family = es.get_font_family()
    size = es.get_font_size()

    # If stored family is the generic "Monospace" default, resolve to a real font
    if family in ("Monospace", "monospace", ""):
        font = get_monospace_font(size)
    else:
        font = QFont(family, size)
        font.setStyleHint(QFont.StyleHint.Monospace)
        font.setFixedPitch(True)
    return font


def get_monospace_font_family() -> str:
    """
    Get the name of the preferred monospace font family for this platform.

    Returns the first available monospace font from the platform-specific
    preference list.

    Returns:
        str: Font family name (e.g., "Consolas" on Windows)

    Example:
        >>> family = get_monospace_font_family()
        >>> print(f"Using font: {family}")
        Using font: Consolas
    """
    font = get_monospace_font()
    return QFontInfo(font).family()
