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
