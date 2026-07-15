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
Conflict list view showing all conflicts in a merge.
"""

from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.models.conflict import Conflict, ConflictType
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors


class ConflictListView(QWidget):
    """
    View displaying list of merge conflicts.

    Features:
    - Table showing all conflicted files
    - Conflict type and status
    - Select conflict to view in editor
    - Quick resolution actions
    - Progress tracking
    """

    # Signal emitted when user wants to view/edit a conflict
    conflict_selected = pyqtSignal(Path)  # file_path

    def __init__(self, parent=None):
        """Initialize conflict list view."""
        super().__init__(parent)

        self._conflicts: list[Conflict] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header with conflict count
        header_layout = QHBoxLayout()

        self.header_label = QLabel(self.tr("Conflicts"))
        self.header_label.setObjectName("viewHeader")
        header_layout.addWidget(self.header_label)

        self.count_label = QLabel()
        header_layout.addWidget(self.count_label)

        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Conflict table
        self.conflict_table = QTableWidget()
        self.conflict_table.setColumnCount(3)
        self.conflict_table.setHorizontalHeaderLabels(
            [self.tr("File"), self.tr("Type"), self.tr("Status")]
        )

        # Configure table
        self.conflict_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.conflict_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.conflict_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.conflict_table.setAlternatingRowColors(True)

        # Stretch columns
        header = self.conflict_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

        # Connect selection
        self.conflict_table.itemDoubleClicked.connect(self._on_conflict_double_clicked)
        self.conflict_table.itemSelectionChanged.connect(self._on_selection_changed)

        layout.addWidget(self.conflict_table)

        # Action button - full width below table
        self.view_button = QPushButton(self.tr("View / Resolve – Open Merge Editor"))
        self.view_button.setEnabled(False)
        self.view_button.clicked.connect(self._on_view_clicked)
        layout.addWidget(self.view_button)

    def set_conflicts(self, conflicts: list[Conflict]) -> None:
        """
        Set conflicts to display.

        Args:
            conflicts: List of conflicts
        """
        self._conflicts = conflicts
        self._update_table()
        self._update_header()

    def get_selected_conflict(self) -> Conflict | None:
        """
        Get currently selected conflict.

        Returns:
            Selected conflict or None
        """
        selected_rows = self.conflict_table.selectedIndexes()
        if not selected_rows:
            return None

        row = selected_rows[0].row()
        if 0 <= row < len(self._conflicts):
            return self._conflicts[row]

        return None

    def refresh(self, conflicts: list[Conflict]) -> None:
        """
        Refresh conflict list.

        Args:
            conflicts: Updated list of conflicts
        """
        self.set_conflicts(conflicts)

    def _update_table(self) -> None:
        """Update table with current conflicts."""
        self.conflict_table.setRowCount(len(self._conflicts))

        for row, conflict in enumerate(self._conflicts):
            # File path
            file_item = QTableWidgetItem(str(conflict.file_path))
            self.conflict_table.setItem(row, 0, file_item)

            # Conflict type
            type_text = self._format_conflict_type(conflict.conflict_type)
            type_item = QTableWidgetItem(type_text)
            self.conflict_table.setItem(row, 1, type_item)

            # Status
            if conflict.resolved:
                status_text = "✓ " + self.tr("Resolved")
            else:
                status_text = "⚠ " + self.tr("Unresolved")
            status_item = QTableWidgetItem(status_text)

            if conflict.resolved:
                status_item.setForeground(QColor(0, 150, 0))  # Green text
                # Add subtle green background for resolved rows using centralized colors
                colors = get_diff_colors()
                resolved_bg = colors.CONFLICT_RESOLVED_ITEM_BG
                file_item.setBackground(resolved_bg)
                type_item.setBackground(resolved_bg)
                status_item.setBackground(resolved_bg)
            else:
                status_item.setForeground(QColor(200, 0, 0))  # Red text

            self.conflict_table.setItem(row, 2, status_item)

    def _update_header(self) -> None:
        """Update header with conflict counts."""
        total = len(self._conflicts)
        resolved = sum(1 for c in self._conflicts if c.resolved)
        remaining = total - resolved

        count_text = self.tr("{resolved}/{total} resolved ({remaining} remaining)").format(
            resolved=resolved, total=total, remaining=remaining
        )
        self.count_label.setText(f"<span style='color: gray;'>{count_text}</span>")

    def _format_conflict_type(self, conflict_type: ConflictType) -> str:
        """Format conflict type for display."""
        type_map = {
            ConflictType.CONTENT: self.tr("Content"),
            ConflictType.RENAME: self.tr("Rename"),
            ConflictType.DELETE_MODIFY: self.tr("Delete/Modify"),
            ConflictType.MODIFY_DELETE: self.tr("Modify/Delete"),
            ConflictType.MODE: self.tr("Mode"),
            ConflictType.BOTH_ADDED: self.tr("Both Added"),
        }
        return type_map.get(conflict_type, str(conflict_type))

    def _on_conflict_double_clicked(self, item: QTableWidgetItem) -> None:
        """Handle double click on conflict."""
        conflict = self.get_selected_conflict()
        if conflict:
            self.conflict_selected.emit(conflict.file_path)

    def _on_selection_changed(self) -> None:
        """Handle selection change."""
        has_selection = self.get_selected_conflict() is not None
        self.view_button.setEnabled(has_selection)

    def _on_view_clicked(self) -> None:
        """Handle view button click."""
        conflict = self.get_selected_conflict()
        if conflict:
            self.conflict_selected.emit(conflict.file_path)

    def clear(self) -> None:
        """Clear all conflicts."""
        self._conflicts = []
        self.conflict_table.setRowCount(0)
        self._update_header()
