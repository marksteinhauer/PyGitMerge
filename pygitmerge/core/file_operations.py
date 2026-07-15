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
File operations utilities for PyGitMerge.

Provides utilities for file backup, safe file operations, and file manipulation.
"""

import shutil
from datetime import datetime
from pathlib import Path


def create_backup(file_path: Path | str) -> Path:
    """
    Create a backup of a file before overwriting.

    Args:
        file_path: Path to the file to backup

    Returns:
        Path to the created backup file

    Raises:
        FileNotFoundError: If the source file does not exist
        PermissionError: If backup cannot be created due to permissions

    Example:
        >>> backup_path = create_backup("/path/to/config.json")
        >>> # Creates: /path/to/config.json.backup-20260203-143052
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Cannot backup non-existent file: {file_path}")

    # Generate timestamp in YYYYMMDD-HHMMSS format
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    # Create backup filename: {filename}.backup-{timestamp}
    backup_path = file_path.with_suffix(f"{file_path.suffix}.backup-{timestamp}")

    # Copy file with metadata preservation
    shutil.copy2(file_path, backup_path)

    return backup_path
