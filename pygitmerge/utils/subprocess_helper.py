# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Helper functions for subprocess operations with Windows support."""

import subprocess
import sys
from typing import Any


def get_subprocess_kwargs() -> dict[str, Any]:
    """
    Get platform-specific subprocess kwargs.

    On Windows, adds CREATE_NO_WINDOW flag to prevent CMD window flashing.

    Returns:
        Dictionary of kwargs to pass to subprocess.run/Popen
    """
    kwargs: dict[str, Any] = {}

    if sys.platform == "win32":
        # CREATE_NO_WINDOW = 0x08000000
        # Prevents console window from appearing on Windows
        kwargs["creationflags"] = 0x08000000

    return kwargs


def run_subprocess(*args, **kwargs) -> subprocess.CompletedProcess:
    """
    Run subprocess with platform-specific settings.

    Automatically applies CREATE_NO_WINDOW on Windows to prevent
    CMD window flashing.

    Args:
        *args: Positional arguments for subprocess.run
        **kwargs: Keyword arguments for subprocess.run

    Returns:
        CompletedProcess instance
    """
    # Merge platform-specific kwargs
    platform_kwargs = get_subprocess_kwargs()

    # User-provided creationflags take precedence
    if "creationflags" not in kwargs:
        kwargs.update(platform_kwargs)

    return subprocess.run(*args, **kwargs)
