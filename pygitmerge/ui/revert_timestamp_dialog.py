# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Dialog for confirming bulk revert of timestamp-only changes."""

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

from pygitmerge.ui.base_dialog import BaseDialog


class RevertTimestampDialog(BaseDialog):
    """
    Confirmation dialog for bulk-reverting timestamp-only changes.

    Shows list of files that will be reverted and asks for confirmation.
    """

    def __init__(self, file_paths: list[Path], parent=None):
        """
        Initialize dialog.

        Args:
            file_paths: List of file paths with timestamp-only changes
            parent: Parent widget
        """
        self._file_paths = file_paths
        self._selected_files = list(file_paths)  # All selected by default

        super().__init__(parent, file_count=len(file_paths))

        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Revert Timestamp Changes?"))
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)

        layout = QVBoxLayout(self)

        # Header text
        header = QLabel(
            "<b>{}</b>".format(
                self.tr("Revert timestamp changes for {} files?").format(len(self._file_paths))
            )
        )
        layout.addWidget(header)

        # Explanation
        explanation = QLabel(
            self.tr(
                "This will run: <code>git checkout -- &lt;files&gt;</code><br>"
                "Files will be restored to their HEAD version (only timestamp will be reverted)."
            )
        )
        explanation.setWordWrap(True)
        layout.addWidget(explanation)

        # File list
        list_label = QLabel(self.tr("Files to revert:"))
        layout.addWidget(list_label)

        self._file_list = QListWidget()
        self._file_list.setSelectionMode(QListWidget.SelectionMode.NoSelection)

        for file_path in self._file_paths:
            item = QListWidgetItem(f"  ☑ {file_path}")
            item.setCheckState(Qt.CheckState.Checked)
            item.setData(Qt.ItemDataRole.UserRole, file_path)
            self._file_list.addItem(item)

        self._file_list.itemChanged.connect(self._on_item_changed)

        layout.addWidget(self._file_list)

        # "Don't ask again" checkbox
        self._dont_ask_checkbox = QCheckBox(self.tr("Don't ask again for less than 10 files"))
        self._dont_ask_checkbox.setToolTip(
            self.tr("If checked, bulk revert for fewer than 10 files will not show this dialog")
        )
        layout.addWidget(self._dont_ask_checkbox)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._cancel_button = QPushButton(self.tr("Cancel"))
        self._cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self._cancel_button)

        self._revert_button = QPushButton(self.tr("Revert Timestamps"))
        self._revert_button.setDefault(True)
        self._revert_button.clicked.connect(self.accept)
        button_layout.addWidget(self._revert_button)

        layout.addLayout(button_layout)

    def _on_item_changed(self, item: QListWidgetItem):
        """Handle item check state change."""
        file_path = item.data(Qt.ItemDataRole.UserRole)

        if item.checkState() == Qt.CheckState.Checked:
            if file_path not in self._selected_files:
                self._selected_files.append(file_path)
            # Update text to show checked
            item.setText(f"  ☑ {file_path}")
        else:
            if file_path in self._selected_files:
                self._selected_files.remove(file_path)
            # Update text to show unchecked
            item.setText(f"  ☐ {file_path}")

        # Update button text
        self._revert_button.setText(
            self.tr("Revert Timestamps ({} files)").format(len(self._selected_files))
            if len(self._selected_files) != len(self._file_paths)
            else self.tr("Revert Timestamps")
        )

    def get_selected_files(self) -> list[Path]:
        """
        Get list of files selected for revert.

        Returns:
            List of selected file paths
        """
        return self._selected_files

    def get_dont_ask_again(self) -> bool:
        """
        Check if "don't ask again" checkbox was checked.

        Returns:
            True if user doesn't want to be asked again for small lists
        """
        return self._dont_ask_checkbox.isChecked()
