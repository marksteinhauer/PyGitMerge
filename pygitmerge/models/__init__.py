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
Data models and structures for repository, commits, conflicts, etc.
"""

from pygitmerge.models.diff import DiffBlock
from pygitmerge.models.file_history import (
    CommitType,
    FileHistoryEntry,
    FileHistoryFilters,
)

__all__ = [
    "CommitType",
    "DiffBlock",
    "FileHistoryEntry",
    "FileHistoryFilters",
]
