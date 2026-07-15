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
Keyboard shortcuts for the Merge Editor Dialog.

This module centralizes all keyboard shortcut definitions for the merge editor,
making it easier to maintain and document available shortcuts.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtGui import QKeySequence, QShortcut

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog


def setup_keyboard_shortcuts(dialog: MergeEditorDialog) -> None:
    """
    Setup comprehensive keyboard shortcuts for power users.

    Args:
        dialog: The MergeEditorDialog instance to attach shortcuts to.

    Shortcuts:
        Navigation:
            Ctrl+]          Next conflict
            Ctrl+[          Previous conflict
            F7/F8           Previous/Next conflict (VS Code style)
            Ctrl+Home       Jump to first conflict
            Ctrl+End        Jump to last conflict
            Alt+Down        Next diff hunk (any change, not just conflicts)
            Alt+Up          Previous diff hunk
            Ctrl+G          Go to line dialog
            Tab             Focus next panel
            Shift+Tab       Focus previous panel
            Ctrl+Shift+Left     Focus left panel directly
            Ctrl+Shift+Right    Focus right panel directly
            Ctrl+Shift+Down     Focus middle (result) panel

        Actions (current conflict):
            Alt+Left    Use Left (incoming) - industry standard
            Alt+Right   Use Right (current) - industry standard
            Alt+B       Use Both (left then right)
            Alt+1/2/3   Use Left/Right/Both (legacy, kept for compatibility)

        Actions (all conflicts):
            Ctrl+Shift+1    Use All from Left
            Ctrl+Shift+2    Use All from Right

        Edit:
            Ctrl+Z          Undo
            Ctrl+Y          Redo
            Ctrl+Shift+Z    Redo (alternative)
            Ctrl+S          Save and close
            Escape          Cancel

        Search:
            Ctrl+F          Open search bar
            F3              Find next match
            Shift+F3        Find previous match
            Enter           Find next (when search bar focused)
            Escape          Close search bar

        Multi-file:
            Ctrl+PgDown     Next file
            Ctrl+PgUp       Previous file
    """
    _setup_navigation_shortcuts(dialog)
    _setup_conflict_action_shortcuts(dialog)
    _setup_all_conflicts_shortcuts(dialog)
    _setup_edit_shortcuts(dialog)
    _setup_extended_navigation_shortcuts(dialog)
    _setup_search_shortcuts(dialog)


def _setup_navigation_shortcuts(dialog: MergeEditorDialog) -> None:
    """Setup basic navigation shortcuts."""
    # Ctrl+] - Next conflict
    next_shortcut = QShortcut(QKeySequence("Ctrl+]"), dialog)
    next_shortcut.activated.connect(dialog._next_conflict)

    # Ctrl+[ - Previous conflict
    prev_shortcut = QShortcut(QKeySequence("Ctrl+["), dialog)
    prev_shortcut.activated.connect(dialog._prev_conflict)

    # Alternative shortcuts (F7/F8 like VS Code)
    next_f8 = QShortcut(QKeySequence("F8"), dialog)
    next_f8.activated.connect(dialog._next_conflict)

    prev_f7 = QShortcut(QKeySequence("F7"), dialog)
    prev_f7.activated.connect(dialog._prev_conflict)

    # Tab / Shift+Tab - Focus next/previous panel
    tab_shortcut = QShortcut(QKeySequence("Tab"), dialog)
    tab_shortcut.activated.connect(dialog._focus_next_panel)

    shift_tab_shortcut = QShortcut(QKeySequence("Shift+Tab"), dialog)
    shift_tab_shortcut.activated.connect(dialog._focus_prev_panel)

    # Multi-file navigation shortcuts
    # Ctrl+PageDown - Next file
    next_file_shortcut = QShortcut(QKeySequence("Ctrl+PgDown"), dialog)
    next_file_shortcut.activated.connect(dialog._next_file)

    # Ctrl+PageUp - Previous file
    prev_file_shortcut = QShortcut(QKeySequence("Ctrl+PgUp"), dialog)
    prev_file_shortcut.activated.connect(dialog._prev_file)


def _setup_conflict_action_shortcuts(dialog: MergeEditorDialog) -> None:
    """Setup shortcuts for current conflict actions."""
    # Alt+Left - Use left (incoming) for current block (industry standard)
    alt_left_shortcut = QShortcut(QKeySequence("Alt+Left"), dialog)
    alt_left_shortcut.activated.connect(dialog._accept_left_for_current_conflict)

    # Alt+Right - Use right (current) for current block (industry standard)
    alt_right_shortcut = QShortcut(QKeySequence("Alt+Right"), dialog)
    alt_right_shortcut.activated.connect(dialog._accept_right_for_current_conflict)

    # Alt+B - Use both (left then right) for current block
    alt_b_shortcut = QShortcut(QKeySequence("Alt+B"), dialog)
    alt_b_shortcut.activated.connect(dialog._accept_both_for_current_conflict)

    # Alt+1 - Use left (legacy, kept for compatibility)
    accept_left_shortcut = QShortcut(QKeySequence("Alt+1"), dialog)
    accept_left_shortcut.activated.connect(dialog._accept_left_for_current_conflict)

    # Alt+2 - Use right (legacy, kept for compatibility)
    accept_right_shortcut = QShortcut(QKeySequence("Alt+2"), dialog)
    accept_right_shortcut.activated.connect(dialog._accept_right_for_current_conflict)

    # Alt+3 - Use both (legacy, kept for compatibility)
    accept_both_shortcut = QShortcut(QKeySequence("Alt+3"), dialog)
    accept_both_shortcut.activated.connect(dialog._accept_both_for_current_conflict)


def _setup_all_conflicts_shortcuts(dialog: MergeEditorDialog) -> None:
    """Setup shortcuts for all conflicts actions."""
    # Ctrl+Shift+1 - Take all left
    take_all_left_shortcut = QShortcut(QKeySequence("Ctrl+Shift+1"), dialog)
    take_all_left_shortcut.activated.connect(dialog._apply_all_left)

    # Ctrl+Shift+2 - Take all right
    take_all_right_shortcut = QShortcut(QKeySequence("Ctrl+Shift+2"), dialog)
    take_all_right_shortcut.activated.connect(dialog._apply_all_right)


def _setup_edit_shortcuts(dialog: MergeEditorDialog) -> None:
    """Setup edit shortcuts (undo, redo, save, cancel)."""
    # Undo/Redo shortcuts
    undo_shortcut = QShortcut(QKeySequence("Ctrl+Z"), dialog)
    undo_shortcut.activated.connect(dialog._undo)

    redo_shortcut = QShortcut(QKeySequence("Ctrl+Y"), dialog)
    redo_shortcut.activated.connect(dialog._redo)

    redo_alt_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Z"), dialog)
    redo_alt_shortcut.activated.connect(dialog._redo)

    # Ctrl+S - Save and close
    save_shortcut = QShortcut(QKeySequence("Ctrl+S"), dialog)
    save_shortcut.activated.connect(dialog.accept)

    # Escape - Cancel
    escape_shortcut = QShortcut(QKeySequence("Escape"), dialog)
    escape_shortcut.activated.connect(dialog.reject)


def _setup_extended_navigation_shortcuts(dialog: MergeEditorDialog) -> None:
    """Setup extended navigation shortcuts."""
    # Ctrl+G - Go to line
    goto_line_shortcut = QShortcut(QKeySequence("Ctrl+G"), dialog)
    goto_line_shortcut.activated.connect(dialog._goto_line)

    # Ctrl+Home - Jump to first conflict
    first_conflict_shortcut = QShortcut(QKeySequence("Ctrl+Home"), dialog)
    first_conflict_shortcut.activated.connect(dialog._first_conflict)

    # Ctrl+End - Jump to last conflict
    last_conflict_shortcut = QShortcut(QKeySequence("Ctrl+End"), dialog)
    last_conflict_shortcut.activated.connect(dialog._last_conflict)

    # Alt+Down - Next diff hunk (not just conflict)
    next_hunk_shortcut = QShortcut(QKeySequence("Alt+Down"), dialog)
    next_hunk_shortcut.activated.connect(dialog._next_diff_hunk)

    # Alt+Up - Previous diff hunk
    prev_hunk_shortcut = QShortcut(QKeySequence("Alt+Up"), dialog)
    prev_hunk_shortcut.activated.connect(dialog._prev_diff_hunk)

    # Ctrl+Shift+Left - Focus left panel directly
    focus_left_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Left"), dialog)
    focus_left_shortcut.activated.connect(lambda: dialog.left_panel.editor.setFocus())

    # Ctrl+Shift+Right - Focus right panel directly
    focus_right_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Right"), dialog)
    focus_right_shortcut.activated.connect(lambda: dialog.right_panel.editor.setFocus())

    # Ctrl+Shift+Down - Focus middle (result) panel directly
    focus_middle_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Down"), dialog)
    focus_middle_shortcut.activated.connect(lambda: dialog.middle_panel.editor.setFocus())


def _setup_search_shortcuts(dialog: MergeEditorDialog) -> None:
    """Setup search-related shortcuts."""
    # Ctrl+F - Show search bar
    search_shortcut = QShortcut(QKeySequence("Ctrl+F"), dialog)
    search_shortcut.activated.connect(dialog._show_search_bar)

    # F3 - Find next
    find_next_shortcut = QShortcut(QKeySequence("F3"), dialog)
    find_next_shortcut.activated.connect(dialog._find_next)

    # Shift+F3 - Find previous
    find_prev_shortcut = QShortcut(QKeySequence("Shift+F3"), dialog)
    find_prev_shortcut.activated.connect(dialog._find_prev)
