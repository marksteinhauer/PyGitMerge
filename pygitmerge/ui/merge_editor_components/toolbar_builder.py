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
Toolbar Builder for the Merge Editor.

This module creates the main toolbar for the three-way merge editor,
including conflict navigation, accept buttons, undo/redo, and various toggles.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QLabel,
    QMenu,
    QPushButton,
    QSizePolicy,
    QToolBar,
    QToolButton,
    QWidget,
)

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor import MergeEditorDialog


def create_toolbar(dialog: MergeEditorDialog) -> QToolBar:
    """
    Create and configure the main toolbar for the merge editor.

    Args:
        dialog: The parent MergeEditorDialog instance.

    Returns:
        The configured QToolBar widget.
    """
    toolbar = QToolBar()
    toolbar.setStyleSheet("QToolBar { border: none; }")

    # Conflict navigation buttons
    _add_conflict_navigation(toolbar, dialog)
    toolbar.addSeparator()

    # Accept Left/Right buttons
    _add_accept_buttons(toolbar, dialog)
    toolbar.addSeparator()

    # Undo/Redo buttons
    _add_undo_redo_buttons(toolbar, dialog)
    toolbar.addSeparator()

    # Apply All dropdown
    _add_apply_all_dropdown(toolbar, dialog)

    # Spacer to push toggle buttons to the right
    spacer = QWidget()
    spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
    toolbar.addWidget(spacer)

    # Diff algorithm dropdown
    _add_diff_algorithm_dropdown(toolbar, dialog)
    toolbar.addSeparator()

    # Toggle actions (Word Diff, Show Base)
    _add_toggle_actions(toolbar, dialog)

    # Legend and Help buttons
    _add_legend_button(toolbar, dialog)
    _add_help_button(toolbar, dialog)

    return toolbar


def _add_conflict_navigation(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add conflict navigation buttons to toolbar."""
    dialog.prev_conflict_btn = QPushButton("◀")
    dialog.prev_conflict_btn.setToolTip(dialog.tr("Go to previous conflict (Ctrl+[)"))
    dialog.prev_conflict_btn.clicked.connect(dialog._prev_conflict)
    toolbar.addWidget(dialog.prev_conflict_btn)

    dialog.conflict_label = QLabel(dialog.tr("No conflicts"))
    dialog.conflict_label.setStyleSheet("padding: 0 8px; font-weight: bold;")
    toolbar.addWidget(dialog.conflict_label)

    dialog.next_conflict_btn = QPushButton("▶")
    dialog.next_conflict_btn.setToolTip(dialog.tr("Go to next conflict (Ctrl+])"))
    dialog.next_conflict_btn.clicked.connect(dialog._next_conflict)
    toolbar.addWidget(dialog.next_conflict_btn)


def _add_accept_buttons(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add Accept Left/Both/Right buttons to toolbar."""
    dialog.accept_left_btn = QPushButton(dialog.tr("⬅ Use Left"))
    dialog.accept_left_btn.setToolTip(
        dialog.tr("Use incoming version for current conflict (Alt+Left or Alt+1)")
    )
    dialog.accept_left_btn.clicked.connect(dialog._accept_left_for_current_conflict)
    dialog.accept_left_btn.setEnabled(False)
    toolbar.addWidget(dialog.accept_left_btn)

    dialog.accept_both_btn = QPushButton(dialog.tr("⟷ Use Both"))
    dialog.accept_both_btn.setToolTip(
        dialog.tr("Combine both versions for current conflict (Alt+B or Alt+3)")
    )
    dialog.accept_both_btn.clicked.connect(dialog._accept_both_for_current_conflict)
    dialog.accept_both_btn.setEnabled(False)
    toolbar.addWidget(dialog.accept_both_btn)

    dialog.accept_right_btn = QPushButton(dialog.tr("Use Right ➡"))
    dialog.accept_right_btn.setToolTip(
        dialog.tr("Use current version for current conflict (Alt+Right or Alt+2)")
    )
    dialog.accept_right_btn.clicked.connect(dialog._accept_right_for_current_conflict)
    dialog.accept_right_btn.setEnabled(False)
    toolbar.addWidget(dialog.accept_right_btn)


def _add_undo_redo_buttons(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add Undo/Redo buttons to toolbar."""
    dialog.undo_btn = QPushButton("↩")
    dialog.undo_btn.setToolTip(dialog.tr("Undo last action (Ctrl+Z)"))
    dialog.undo_btn.clicked.connect(dialog._undo)
    dialog.undo_btn.setEnabled(False)
    toolbar.addWidget(dialog.undo_btn)

    dialog.redo_btn = QPushButton("↪")
    dialog.redo_btn.setToolTip(dialog.tr("Redo last undone action (Ctrl+Y)"))
    dialog.redo_btn.clicked.connect(dialog._redo)
    dialog.redo_btn.setEnabled(False)
    toolbar.addWidget(dialog.redo_btn)


def _add_apply_all_dropdown(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add Apply All dropdown button to toolbar."""
    dialog.apply_all_btn = QToolButton()
    dialog.apply_all_btn.setText(dialog.tr("Apply All ▼"))
    dialog.apply_all_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    dialog.apply_all_btn.setToolTip(dialog.tr("Apply all conflicts at once"))

    apply_all_menu = QMenu(dialog.apply_all_btn)

    dialog.apply_all_left_action = apply_all_menu.addAction(dialog.tr("Use All Left (Incoming)"))
    dialog.apply_all_left_action.setToolTip(
        dialog.tr("Replace entire result with incoming version")
    )
    dialog.apply_all_left_action.triggered.connect(dialog._apply_all_left)

    dialog.apply_all_right_action = apply_all_menu.addAction(dialog.tr("Use All Right (Current)"))
    dialog.apply_all_right_action.setToolTip(
        dialog.tr("Replace entire result with current version")
    )
    dialog.apply_all_right_action.triggered.connect(dialog._apply_all_right)

    apply_all_menu.addSeparator()

    dialog.apply_all_left_conflicts_action = apply_all_menu.addAction(
        dialog.tr("Use Left for All Conflicts")
    )
    dialog.apply_all_left_conflicts_action.setToolTip(
        dialog.tr("Resolve all conflicts using incoming version")
    )
    dialog.apply_all_left_conflicts_action.triggered.connect(dialog._apply_left_for_all_conflicts)

    dialog.apply_all_right_conflicts_action = apply_all_menu.addAction(
        dialog.tr("Use Right for All Conflicts")
    )
    dialog.apply_all_right_conflicts_action.setToolTip(
        dialog.tr("Resolve all conflicts using current version")
    )
    dialog.apply_all_right_conflicts_action.triggered.connect(dialog._apply_right_for_all_conflicts)

    dialog.apply_all_btn.setMenu(apply_all_menu)
    toolbar.addWidget(dialog.apply_all_btn)


def _add_diff_algorithm_dropdown(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add Diff Algorithm selection dropdown to toolbar."""
    algo_names = {"myers": "Myers", "patience": "Patience", "histogram": "Histogram"}
    current_algo_name = algo_names.get(dialog._diff_algorithm, "Myers")

    dialog.diff_algo_btn = QToolButton()
    dialog.diff_algo_btn.setText(dialog.tr("Algorithm: {name} ▼").format(name=current_algo_name))
    dialog.diff_algo_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)

    # Tooltip with Myers as default
    dialog.diff_algo_btn.setToolTip(
        dialog.tr(
            "Select diff algorithm:\n"
            "• Myers: Fast, optimal edit distance (Default)\n"
            "• Patience: Better for code with moved blocks\n"
            "• Histogram: Good for files with repeated patterns\n\n"
            "Note: Selection is not saved between sessions"
        )
    )

    diff_algo_menu = QMenu(dialog.diff_algo_btn)
    dialog._diff_algo_actions = {}

    # Add menu items - Myers is always the default
    dialog._diff_algo_actions["myers"] = diff_algo_menu.addAction(dialog.tr("Myers (Default)"))
    dialog._diff_algo_actions["myers"].setCheckable(True)
    dialog._diff_algo_actions["myers"].setChecked(dialog._diff_algorithm == "myers")
    dialog._diff_algo_actions["myers"].triggered.connect(
        lambda: dialog._set_diff_algorithm("myers")
    )

    dialog._diff_algo_actions["patience"] = diff_algo_menu.addAction(dialog.tr("Patience"))
    dialog._diff_algo_actions["patience"].setCheckable(True)
    dialog._diff_algo_actions["patience"].setChecked(dialog._diff_algorithm == "patience")
    dialog._diff_algo_actions["patience"].triggered.connect(
        lambda: dialog._set_diff_algorithm("patience")
    )

    dialog._diff_algo_actions["histogram"] = diff_algo_menu.addAction(dialog.tr("Histogram"))
    dialog._diff_algo_actions["histogram"].setCheckable(True)
    dialog._diff_algo_actions["histogram"].setChecked(dialog._diff_algorithm == "histogram")
    dialog._diff_algo_actions["histogram"].triggered.connect(
        lambda: dialog._set_diff_algorithm("histogram")
    )

    dialog.diff_algo_btn.setMenu(diff_algo_menu)
    toolbar.addWidget(dialog.diff_algo_btn)


def _add_toggle_actions(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add Word Diff and Show Base toggle actions to toolbar."""
    # Show word diff toggle button
    dialog.word_diff_action = QAction(dialog.tr("Word Diff"), dialog)
    dialog.word_diff_action.setCheckable(True)
    dialog.word_diff_action.setChecked(dialog._show_word_diff)
    dialog.word_diff_action.setToolTip(
        dialog.tr("Show inline word-level differences within changed lines")
    )
    dialog.word_diff_action.triggered.connect(dialog._toggle_show_word_diff)
    toolbar.addAction(dialog.word_diff_action)

    # Show Base panel toggle (4-way merge view)
    dialog.show_base_action = QAction(dialog.tr("Show Base"), dialog)
    dialog.show_base_action.setCheckable(True)
    dialog.show_base_action.setChecked(False)
    dialog.show_base_action.setToolTip(
        dialog.tr(
            "Show the common ancestor (base) version\nHelps understand what changed in each branch"
        )
    )
    dialog.show_base_action.triggered.connect(dialog._toggle_base_panel)
    dialog.show_base_action.setEnabled(False)  # Disabled until base content is available
    toolbar.addAction(dialog.show_base_action)


def _add_legend_button(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add color legend button to toolbar."""
    dialog._legend_btn = QToolButton()
    dialog._legend_btn.setText(dialog.tr("Legend"))
    dialog._legend_btn.setToolTip(dialog._get_color_legend_tooltip())
    dialog._legend_btn.clicked.connect(dialog._show_color_legend)
    dialog._legend_btn.setStyleSheet("""
        QToolButton {
            border: none;
            background: transparent;
            color: #0066cc;
            text-decoration: underline;
        }
        QToolButton:hover {
            color: #004499;
        }
    """)
    toolbar.addWidget(dialog._legend_btn)


def _add_help_button(toolbar: QToolBar, dialog: MergeEditorDialog) -> None:
    """Add help button to toolbar."""
    from pygitmerge.ui.help_button import HelpButton

    help_btn = HelpButton("features/merge-editor", tooltip=dialog.tr("Help with Merge Editor"))
    toolbar.addWidget(help_btn)
