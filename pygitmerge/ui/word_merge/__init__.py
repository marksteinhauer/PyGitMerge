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
Word-Level Merge UI Components.

This package contains UI components for word-level merge functionality,
allowing users to split long lines by delimiters and merge them word-by-word.
"""

from pygitmerge.ui.word_merge.delimiter_dialog import DelimiterDialog
from pygitmerge.ui.word_merge.word_merge_editor import WordMergeEditor

__all__ = [
    "DelimiterDialog",
    "WordMergeEditor",
]
