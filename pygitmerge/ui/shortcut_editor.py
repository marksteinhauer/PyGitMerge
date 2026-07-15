# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Keyboard shortcut editor widget for PyGitMerge."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QKeySequenceEdit,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.utils.shortcut_manager import (
    DEFAULT_SHORTCUTS,
    get_shortcut_manager,
)


class ShortcutEditorWidget(QWidget):
    """
    Widget for editing keyboard shortcuts.

    Displays a table of all shortcuts and allows editing them.
    """

    shortcuts_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._manager = get_shortcut_manager()
        self._setup_ui()
        self._load_shortcuts()

    def _get_category_names(self) -> dict[str, str]:
        """Get translatable category names."""
        return {
            "file": self.tr("File"),
            "edit": self.tr("Edit"),
            "view": self.tr("View"),
            "git": self.tr("Git"),
            "branch": self.tr("Branch"),
            "merge": self.tr("Merge Editor"),
            "nav": self.tr("Navigation"),
            "help": self.tr("Help"),
        }

    def _get_action_names(self) -> dict[str, str]:
        """Get translatable action names."""
        return {
            "file.open": self.tr("Open Repository"),
            "file.close": self.tr("Close Repository"),
            "file.save": self.tr("Save"),
            "file.quit": self.tr("Quit"),
            "edit.undo": self.tr("Undo"),
            "edit.redo": self.tr("Redo"),
            "edit.copy": self.tr("Copy"),
            "edit.paste": self.tr("Paste"),
            "edit.cut": self.tr("Cut"),
            "edit.select_all": self.tr("Select All"),
            "edit.find": self.tr("Find"),
            "view.refresh": self.tr("Refresh"),
            "view.toggle_sidebar": self.tr("Toggle Sidebar"),
            "view.zoom_in": self.tr("Zoom In"),
            "view.zoom_out": self.tr("Zoom Out"),
            "view.zoom_reset": self.tr("Reset Zoom"),
            "git.commit": self.tr("Commit"),
            "git.push": self.tr("Push"),
            "git.pull": self.tr("Pull"),
            "git.fetch": self.tr("Fetch"),
            "git.stage": self.tr("Stage"),
            "git.unstage": self.tr("Unstage"),
            "git.discard": self.tr("Discard Changes"),
            "branch.new": self.tr("New Branch"),
            "branch.checkout": self.tr("Checkout Branch"),
            "branch.merge": self.tr("Merge Branch"),
            "merge.accept_left": self.tr("Accept Left"),
            "merge.accept_right": self.tr("Accept Right"),
            "merge.accept_both": self.tr("Accept Both"),
            "merge.next_conflict": self.tr("Next Conflict"),
            "merge.prev_conflict": self.tr("Previous Conflict"),
            "merge.save": self.tr("Save Merge"),
            "nav.next_tab": self.tr("Next Tab"),
            "nav.prev_tab": self.tr("Previous Tab"),
            "nav.go_to_line": self.tr("Go to Line"),
            "help.show": self.tr("Show Help"),
        }

    def _setup_ui(self):
        """Set up the UI."""
        layout = QVBoxLayout(self)

        # Search box
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel(self.tr("Search:")))
        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText(self.tr("Filter shortcuts..."))
        self._search_edit.textChanged.connect(self._filter_shortcuts)
        search_layout.addWidget(self._search_edit)
        layout.addLayout(search_layout)

        # Shortcuts table
        self._table = QTableWidget()
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(
            [self.tr("Category"), self.tr("Action"), self.tr("Shortcut"), self.tr("Default")]
        )
        self._table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self._table.cellDoubleClicked.connect(self._edit_shortcut)
        layout.addWidget(self._table)

        # Buttons
        button_layout = QHBoxLayout()

        self._edit_btn = QPushButton(self.tr("Edit"))
        self._edit_btn.clicked.connect(self._edit_selected)
        button_layout.addWidget(self._edit_btn)

        self._reset_btn = QPushButton(self.tr("Reset to Default"))
        self._reset_btn.clicked.connect(self._reset_selected)
        button_layout.addWidget(self._reset_btn)

        button_layout.addStretch()

        self._reset_all_btn = QPushButton(self.tr("Reset All"))
        self._reset_all_btn.clicked.connect(self._reset_all)
        button_layout.addWidget(self._reset_all_btn)

        layout.addLayout(button_layout)

    def _load_shortcuts(self):
        """Load shortcuts into the table."""
        shortcuts = self._manager.get_all_shortcuts()
        category_names = self._get_category_names()
        action_names = self._get_action_names()

        # Group by category
        categories = {}
        for action_id in sorted(shortcuts.keys()):
            category = action_id.split(".")[0]
            if category not in categories:
                categories[category] = []
            categories[category].append(action_id)

        # Populate table
        self._table.setRowCount(len(shortcuts))
        row = 0

        for category in sorted(categories.keys()):
            for action_id in categories[category]:
                shortcut = shortcuts[action_id]
                default = DEFAULT_SHORTCUTS.get(action_id, "")

                # Category
                category_item = QTableWidgetItem(category_names.get(category, category.title()))
                category_item.setFlags(category_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                category_item.setData(Qt.ItemDataRole.UserRole, action_id)
                self._table.setItem(row, 0, category_item)

                # Action name
                action_item = QTableWidgetItem(action_names.get(action_id, action_id))
                action_item.setFlags(action_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self._table.setItem(row, 1, action_item)

                # Current shortcut
                shortcut_item = QTableWidgetItem(shortcut)
                shortcut_item.setFlags(shortcut_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self._table.setItem(row, 2, shortcut_item)

                # Default shortcut
                default_item = QTableWidgetItem(default)
                default_item.setFlags(default_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self._table.setItem(row, 3, default_item)

                row += 1

    def _filter_shortcuts(self, text: str):
        """Filter shortcuts by search text."""
        text = text.lower()
        for row in range(self._table.rowCount()):
            show = False
            for col in range(self._table.columnCount()):
                item = self._table.item(row, col)
                if item and text in item.text().lower():
                    show = True
                    break
            self._table.setRowHidden(row, not show)

    def _get_selected_action_id(self) -> str | None:
        """Get the action ID of the selected row."""
        row = self._table.currentRow()
        if row < 0:
            return None
        item = self._table.item(row, 0)
        if item:
            return item.data(Qt.ItemDataRole.UserRole)
        return None

    def _edit_shortcut(self, row: int, col: int):
        """Edit shortcut on double-click."""
        self._edit_selected()

    def _edit_selected(self):
        """Edit the selected shortcut."""
        action_id = self._get_selected_action_id()
        if not action_id:
            return

        action_names = self._get_action_names()
        current = self._manager.get_shortcut(action_id)
        action_name = action_names.get(action_id, action_id)

        dialog = ShortcutEditDialog(action_name, current, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_shortcut = dialog.get_shortcut()

            # Check for conflicts
            conflict = self._manager.is_shortcut_in_use(new_shortcut, action_id)
            if conflict:
                conflict_name = action_names.get(conflict, conflict)
                reply = QMessageBox.question(
                    self,
                    self.tr("Shortcut Conflict"),
                    self.tr(
                        "This shortcut is already used by '{conflict}'.\n\n"
                        "Do you want to assign it to '{action}' instead?"
                    ).format(conflict=conflict_name, action=action_name),
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return
                # Clear the conflicting shortcut
                self._manager.set_shortcut(conflict, "")

            self._manager.set_shortcut(action_id, new_shortcut)
            self._load_shortcuts()
            self.shortcuts_changed.emit()

    def _reset_selected(self):
        """Reset the selected shortcut to default."""
        action_id = self._get_selected_action_id()
        if not action_id:
            return

        self._manager.reset_shortcut(action_id)
        self._load_shortcuts()
        self.shortcuts_changed.emit()

    def _reset_all(self):
        """Reset all shortcuts to defaults."""
        reply = QMessageBox.question(
            self,
            self.tr("Reset All Shortcuts"),
            self.tr("Are you sure you want to reset all shortcuts to their defaults?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._manager.reset_all_shortcuts()
            self._load_shortcuts()
            self.shortcuts_changed.emit()


class ShortcutEditDialog(BaseDialog):
    """Dialog for editing a single shortcut."""

    def __init__(self, action_name: str, current_shortcut: str, parent=None):
        super().__init__(parent, action=action_name, shortcut=current_shortcut)
        self.setWindowTitle(self.tr("Edit Shortcut"))
        self.setMinimumWidth(300)

        layout = QVBoxLayout(self)

        # Action name
        layout.addWidget(QLabel(self.tr("Action: {name}").format(name=action_name)))

        # Shortcut editor
        layout.addWidget(QLabel(self.tr("Press the new shortcut:")))
        self._shortcut_edit = QKeySequenceEdit()
        if current_shortcut:
            self._shortcut_edit.setKeySequence(QKeySequence(current_shortcut))
        layout.addWidget(self._shortcut_edit)

        # Clear button
        clear_btn = QPushButton(self.tr("Clear"))
        clear_btn.clicked.connect(self._clear_shortcut)
        layout.addWidget(clear_btn)

        # Dialog buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _clear_shortcut(self):
        """Clear the shortcut."""
        self._shortcut_edit.clear()

    def get_shortcut(self) -> str:
        """Get the edited shortcut string."""
        return self._shortcut_edit.keySequence().toString()
