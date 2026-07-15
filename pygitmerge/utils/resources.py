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
Resource path utilities for PyGitMerge.

Provides cross-platform path resolution that works both in development
and when packaged with PyInstaller.
"""

import sys
from pathlib import Path


def get_resource_path(relative_path: str) -> Path:
    """
    Get absolute path to a resource, works for dev and PyInstaller.

    PyInstaller creates a temp folder and stores path in _MEIPASS.
    In development, we use the normal file path relative to the package.

    Args:
        relative_path: Path relative to the pygitmerge package directory
                       (e.g., "styles/theme_dark.qss" or "ui/icons/folder-open.svg")

    Returns:
        Absolute path to the resource
    """
    if getattr(sys, "frozen", False):
        # Running as PyInstaller bundle
        base_path = Path(sys._MEIPASS)  # type: ignore[attr-defined]
        return base_path / "pygitmerge" / relative_path
    else:
        # Running in development
        # Go up from utils/ to pygitmerge/
        package_dir = Path(__file__).parent.parent
        return package_dir / relative_path


def get_styles_path() -> Path:
    """Get the path to the styles directory."""
    return get_resource_path("styles")


def get_ui_icons_path() -> Path:
    """Get the path to the UI icons directory."""
    return get_resource_path("ui/icons")


def get_app_icon_path() -> Path:
    """Get the path to the application icon (PNG for window icon).

    Returns:
        Path to icon_256.png for use as window icon
    """
    if getattr(sys, "frozen", False):
        # Running as PyInstaller bundle - assets are bundled under pygitmerge/assets
        base_path = Path(sys._MEIPASS)  # type: ignore[attr-defined]
        return base_path / "pygitmerge" / "assets" / "icon_256.png"
    else:
        # Running in development - assets are in project root
        project_root = Path(__file__).parent.parent.parent
        return project_root / "assets" / "icon_256.png"


def get_splash_path() -> Path:
    """Get the path to the splash screen image.

    Returns:
        Path to splash.png for use as splash screen
    """
    if getattr(sys, "frozen", False):
        # Running as PyInstaller bundle - assets are bundled under pygitmerge/assets
        base_path = Path(sys._MEIPASS)  # type: ignore[attr-defined]
        return base_path / "pygitmerge" / "assets" / "splash.png"
    else:
        # Running in development - assets are in project root
        project_root = Path(__file__).parent.parent.parent
        return project_root / "assets" / "splash.png"
