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
PyGitMerge - Professional Git Client

A modern desktop Git client with advanced merge/rebase capabilities.
"""

import os
import subprocess
from pathlib import Path

# Version is set at build time via environment variable, or read from git, or fallback
_FALLBACK_VERSION = "1.8.2"


def _get_version_from_env() -> str | None:
    """Get version from environment variable (set at build time)."""
    version = os.environ.get("PYGITMERGE_VERSION")
    if version:
        # Remove 'v' prefix if present
        if version.startswith("v"):
            version = version[1:]
        return version
    return None


def _get_version_from_git() -> str | None:
    """Try to get version from git tag."""
    try:
        # Get the directory where this file is located
        pkg_dir = Path(__file__).parent

        # Try to get the most recent tag
        from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

        result = subprocess.run(
            ["git", "describe", "--tags", "--abbrev=0"],
            cwd=pkg_dir,
            capture_output=True,
            text=True,
            timeout=5,
            **get_subprocess_kwargs(),
        )

        if result.returncode == 0:
            tag = result.stdout.strip()
            # Remove 'v' prefix if present (v1.0.3 -> 1.0.3)
            if tag.startswith("v"):
                tag = tag[1:]
            return tag
    except Exception:
        pass
    return None


def _get_version_from_file() -> str | None:
    """Try to get version from _version.txt file (created at build time)."""
    try:
        # Check multiple locations for the version file
        possible_paths = [
            Path(__file__).parent / "_version.txt",  # In package
            Path(__file__).parent.parent / "_version.txt",  # In project root
        ]
        for version_file in possible_paths:
            if version_file.exists():
                version = version_file.read_text().strip()
                if version.startswith("v"):
                    version = version[1:]
                return version
    except Exception:
        pass
    return None


def get_version() -> str:
    """Get the application version.

    Priority:
    1. Environment variable PYGITMERGE_VERSION (for frozen apps)
    2. _version.txt file (created at build time)
    3. Git tag
    4. Fallback hardcoded version
    """
    return (
        _get_version_from_env()
        or _get_version_from_file()
        or _get_version_from_git()
        or _FALLBACK_VERSION
    )


__version__ = get_version()
__author__ = "Andreas Freyer"
__all__ = ["__version__", "get_version"]
