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
Merge Editor Components - Extracted modules from merge_editor.py.

This package contains reusable components for the merge editor.
"""

# Manager classes (extracted from MergeEditorDialog)
from pygitmerge.ui.merge_editor_components.apply_handler import ApplyHandler
from pygitmerge.ui.merge_editor_components.block_restore_manager import BlockRestoreManager
from pygitmerge.ui.merge_editor_components.colors import (
    DarkDiffColors,
    DiffColors,
    LightDiffColors,
    get_diff_colors,
    is_dark_theme,
)
from pygitmerge.ui.merge_editor_components.conflict_navigator import ConflictNavigator
from pygitmerge.ui.merge_editor_components.conflict_resolution_manager import (
    ConflictResolutionManager,
)
from pygitmerge.ui.merge_editor_components.constants import (
    INDICATOR_CHAR_ADDED,
    INDICATOR_CHAR_CHANGED,
    INDICATOR_CHAR_DELETED,
    LEXER_MAP,
    MARKER_ADDED,
    MARKER_CHANGED,
    MARKER_DELETED,
    MARKER_FROM_LEFT,
    MARKER_FROM_RIGHT,
    MARKER_MANUAL,
    MARKER_PHANTOM,
    ORIGIN_BOTH,
    ORIGIN_LEFT,
    ORIGIN_MANUAL,
    ORIGIN_RIGHT,
    SETTINGS_SHOW_WORD_DIFF,
    SETTINGS_STAGE_AFTER_SAVE,
)
from pygitmerge.ui.merge_editor_components.context_menu_handler import ContextMenuHandler
from pygitmerge.ui.merge_editor_components.diff_block_finder import DiffBlockFinder
from pygitmerge.ui.merge_editor_components.keyboard_shortcuts import (
    setup_keyboard_shortcuts,
)
from pygitmerge.ui.merge_editor_components.line_origin_manager import LineOriginManager
from pygitmerge.ui.merge_editor_components.models import (
    ConflictRegion,
    DiffBlock,
    EditCommand,
    UndoStack,
    parse_conflict_file,
)
from pygitmerge.ui.merge_editor_components.multi_file_manager import MultiFileManager
from pygitmerge.ui.merge_editor_components.scintilla_editor import ScintillaEditor
from pygitmerge.ui.merge_editor_components.scroll_sync import ScrollSyncManager
from pygitmerge.ui.merge_editor_components.search_manager import SearchManager
from pygitmerge.ui.merge_editor_components.toolbar_builder import create_toolbar
from pygitmerge.ui.merge_editor_components.view_alignment_manager import ViewAlignmentManager
from pygitmerge.ui.merge_editor_components.widgets import (
    ConflictMinimap,
    EditorPanel,
    InlineActionOverlay,
    LoadingOverlay,
)
from pygitmerge.ui.merge_editor_components.word_diff_highlighter import WordDiffHighlighter
from pygitmerge.ui.merge_editor_components.word_merge_manager import WordMergeManager

__all__ = [
    # Models
    "DiffBlock",
    "EditCommand",
    "UndoStack",
    "ConflictRegion",
    "parse_conflict_file",
    # Colors
    "LightDiffColors",
    "DarkDiffColors",
    "DiffColors",
    "is_dark_theme",
    "get_diff_colors",
    # Constants
    "LEXER_MAP",
    "MARKER_ADDED",
    "MARKER_DELETED",
    "MARKER_CHANGED",
    "MARKER_PHANTOM",
    "MARKER_FROM_LEFT",
    "MARKER_FROM_RIGHT",
    "MARKER_MANUAL",
    "ORIGIN_LEFT",
    "ORIGIN_RIGHT",
    "ORIGIN_BOTH",
    "ORIGIN_MANUAL",
    "INDICATOR_CHAR_ADDED",
    "INDICATOR_CHAR_DELETED",
    "INDICATOR_CHAR_CHANGED",
    "SETTINGS_SHOW_WORD_DIFF",
    "SETTINGS_STAGE_AFTER_SAVE",
    # Editor
    "ScintillaEditor",
    # Widgets
    "InlineActionOverlay",
    "EditorPanel",
    "ConflictMinimap",
    "LoadingOverlay",
    # Keyboard Shortcuts
    "setup_keyboard_shortcuts",
    # Search
    "SearchManager",
    # Toolbar
    "create_toolbar",
    # Scroll Sync
    "ScrollSyncManager",
    # Manager classes
    "ApplyHandler",
    "BlockRestoreManager",
    "ConflictNavigator",
    "ConflictResolutionManager",
    "ContextMenuHandler",
    "DiffBlockFinder",
    "LineOriginManager",
    "MultiFileManager",
    "ViewAlignmentManager",
    "WordDiffHighlighter",
    "WordMergeManager",
]
