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
