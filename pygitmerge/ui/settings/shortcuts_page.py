# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Shortcuts settings page: keyboard shortcut editing with conflict detection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QKeySequenceEdit,
    QLabel,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
)

from pygitmerge.ui.settings.settings_page import SettingsPage

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QWidget


class ShortcutsSettingsPage(SettingsPage):
    """Keyboard shortcut editing with conflict detection."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        self.shortcuts_tree = QTreeWidget()
        self.shortcuts_tree.setHeaderLabels(
            [self.tr("Action"), self.tr("Shortcut"), self.tr("Default")]
        )
        self.shortcuts_tree.setRootIsDecorated(True)
        self.shortcuts_tree.setAlternatingRowColors(True)
        self.shortcuts_tree.currentItemChanged.connect(self._on_shortcut_selected)

        header = self.shortcuts_tree.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.shortcuts_tree)

        # Edit area
        edit_layout = QHBoxLayout()
        edit_layout.addWidget(QLabel(self.tr("New shortcut:")))

        self.key_sequence_edit = QKeySequenceEdit()
        self.key_sequence_edit.setToolTip(
            self.tr("Click here and press the desired key combination")
        )
        edit_layout.addWidget(self.key_sequence_edit)

        self.assign_shortcut_btn = QPushButton(self.tr("Assign"))
        self.assign_shortcut_btn.clicked.connect(self._on_assign_shortcut)
        self.assign_shortcut_btn.setEnabled(False)
        edit_layout.addWidget(self.assign_shortcut_btn)

        self.reset_shortcut_btn = QPushButton(self.tr("Reset"))
        self.reset_shortcut_btn.clicked.connect(self._on_reset_shortcut)
        self.reset_shortcut_btn.setEnabled(False)
        self.reset_shortcut_btn.setToolTip(self.tr("Reset selected shortcut to default"))
        edit_layout.addWidget(self.reset_shortcut_btn)

        layout.addLayout(edit_layout)

        self.shortcut_conflict_label = QLabel()
        self.shortcut_conflict_label.setObjectName("settingsHint")
        self.shortcut_conflict_label.setWordWrap(True)
        self.shortcut_conflict_label.setVisible(False)
        layout.addWidget(self.shortcut_conflict_label)

    def _populate_shortcuts_tree(self) -> None:
        from pygitmerge.utils.shortcut_manager import ShortcutCategory, get_shortcut_manager

        manager = get_shortcut_manager()
        self.shortcuts_tree.clear()

        category_names = {
            ShortcutCategory.FILE: self.tr("File"),
            ShortcutCategory.EDIT: self.tr("Edit"),
            ShortcutCategory.VIEW: self.tr("View"),
            ShortcutCategory.GIT: self.tr("Git"),
            ShortcutCategory.BRANCH: self.tr("Branch"),
            ShortcutCategory.MERGE: self.tr("Merge"),
            ShortcutCategory.NAVIGATION: self.tr("Navigation"),
            ShortcutCategory.HELP: self.tr("Help"),
        }

        by_category = manager.get_shortcuts_by_category()
        for category, shortcuts in by_category.items():
            cat_item = QTreeWidgetItem([category_names.get(category, str(category))])
            cat_item.setFlags(cat_item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            font = cat_item.font(0)
            font.setBold(True)
            cat_item.setFont(0, font)

            for defn, current_key in shortcuts:
                child = QTreeWidgetItem([defn.name, current_key, defn.default_key])
                child.setData(0, Qt.ItemDataRole.UserRole, defn.id)
                if current_key != defn.default_key:
                    bold = child.font(1)
                    bold.setBold(True)
                    child.setFont(1, bold)
                cat_item.addChild(child)

            self.shortcuts_tree.addTopLevelItem(cat_item)
            cat_item.setExpanded(True)

    def _on_shortcut_selected(self, current: QTreeWidgetItem | None, _previous) -> None:
        has_action = current is not None and current.data(0, Qt.ItemDataRole.UserRole) is not None
        self.assign_shortcut_btn.setEnabled(has_action)
        self.reset_shortcut_btn.setEnabled(has_action)
        self.shortcut_conflict_label.setVisible(False)
        if has_action:
            self.key_sequence_edit.clear()

    def _on_assign_shortcut(self) -> None:
        current = self.shortcuts_tree.currentItem()
        if not current:
            return
        action_id = current.data(0, Qt.ItemDataRole.UserRole)
        if not action_id:
            return

        new_shortcut = self.key_sequence_edit.keySequence().toString()
        if not new_shortcut:
            return

        from pygitmerge.utils.shortcut_manager import DEFAULT_SHORTCUTS, get_shortcut_manager

        manager = get_shortcut_manager()

        conflict = manager.is_key_used(new_shortcut, exclude_id=action_id)
        if conflict:
            conflict_def = DEFAULT_SHORTCUTS.get(conflict)
            name = conflict_def.name if conflict_def else conflict
            self.shortcut_conflict_label.setText(
                self.tr("Conflict: '{shortcut}' is already used by '{action}'.").format(
                    shortcut=new_shortcut, action=name
                )
            )
            self.shortcut_conflict_label.setVisible(True)
            return

        manager.set_shortcut(action_id, new_shortcut)
        current.setText(1, new_shortcut)

        defn = DEFAULT_SHORTCUTS.get(action_id)
        bold = current.font(1)
        bold.setBold(new_shortcut != defn.default_key if defn else False)
        current.setFont(1, bold)

        self.shortcut_conflict_label.setVisible(False)
        self.key_sequence_edit.clear()

    def _on_reset_shortcut(self) -> None:
        current = self.shortcuts_tree.currentItem()
        if not current:
            return
        action_id = current.data(0, Qt.ItemDataRole.UserRole)
        if not action_id:
            return

        from pygitmerge.utils.shortcut_manager import get_shortcut_manager

        manager = get_shortcut_manager()
        default_key = manager.reset_shortcut(action_id)
        current.setText(1, default_key)

        bold = current.font(1)
        bold.setBold(False)
        current.setFont(1, bold)
        self.shortcut_conflict_label.setVisible(False)

    def load_settings(self, settings: QSettings) -> None:
        self._populate_shortcuts_tree()

    def save_settings(self, settings: QSettings) -> None:
        pass  # Shortcuts are saved immediately on assign/reset

    def restore_defaults(self) -> None:
        from pygitmerge.utils.shortcut_manager import get_shortcut_manager

        get_shortcut_manager().reset_all_shortcuts()
        self._populate_shortcuts_tree()

    def update_changed_markers(self) -> None:
        pass  # Shortcuts use inline bold markers in the tree

    def retranslate_ui(self) -> None:
        self.shortcuts_tree.setHeaderLabels(
            [self.tr("Action"), self.tr("Shortcut"), self.tr("Default")]
        )
        self._populate_shortcuts_tree()
        self.assign_shortcut_btn.setText(self.tr("Assign"))
        self.reset_shortcut_btn.setText(self.tr("Reset"))
        self.reset_shortcut_btn.setToolTip(self.tr("Reset selected shortcut to default"))
        self.key_sequence_edit.setToolTip(
            self.tr("Click here and press the desired key combination")
        )
