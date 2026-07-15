# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Data models for diff operations."""

from dataclasses import dataclass


@dataclass
class DiffBlock:
    """Represents a block of differences between two versions.

    Used by the diff engine and merge editor to track which lines
    have changed between versions.

    Attributes:
        tag: The type of change ('replace', 'insert', 'delete', 'equal')
        other_start: Start line in the "other" version (for comparison)
        other_end: End line in the "other" version
        this_start: Start line in "this" version
        this_end: End line in "this" version
    """

    tag: str  # 'replace', 'insert', 'delete', 'equal'
    other_start: int
    other_end: int
    this_start: int
    this_end: int
