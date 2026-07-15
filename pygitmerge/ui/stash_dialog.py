# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Stash management dialog."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.exceptions import GitOperationError, MergeConflictError
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.repository import Stash
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.dialogs import show_operation_error
from pygitmerge.ui.font_utils import get_monospace_font
from pygitmerge.ui.help_button import HelpButton


class StashDialog(BaseDialog):
    """Dialog for managing stashes."""

    stash_applied = pyqtSignal()  # Emitted when a stash is applied/popped
    stash_created = pyqtSignal()  # Emitted when a new stash is created
    stash_dropped = pyqtSignal()  # Emitted when a stash is dropped

    def __init__(self, git_wrapper: GitWrapper | None = None, parent: QWidget | None = None):
        self._git_wrapper = git_wrapper
        self._stashes: list[Stash] = []

        # Load stashes before super().__init__() so we can log stash_count
        if self._git_wrapper:
            try:
                self._stashes = self._git_wrapper.stash_list()
            except Exception:
                pass  # Will be handled in _refresh_stashes later

        super().__init__(parent, stash_count=len(self._stashes))
        self._setup_ui()
        self._refresh_stashes()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Stash Manager"))
        self.setMinimumSize(700, 500)

        layout = QVBoxLayout(self)

        # Header with title and help button
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel(self.tr("<b>Stash Manager</b>")))
        header_layout.addStretch()
        help_btn = HelpButton("features/stash", tooltip=self.tr("Help with stashing"))
        header_layout.addWidget(help_btn)
        layout.addLayout(header_layout)

        # Create new stash section
        create_group = QGroupBox(self.tr("Create New Stash"))
        create_layout = QHBoxLayout(create_group)

        self._message_edit = QLineEdit()
        self._message_edit.setPlaceholderText(self.tr("Stash message (optional)"))
        create_layout.addWidget(self._message_edit, 1)

        self._include_untracked = QCheckBox(self.tr("Include untracked"))
        self._include_untracked.setToolTip(self.tr("Include untracked files in the stash"))
        create_layout.addWidget(self._include_untracked)

        self._stash_button = QPushButton(self.tr("Stash"))
        self._stash_button.clicked.connect(self._on_create_stash)
        self._stash_button.setToolTip(self.tr("Stash current changes"))
        create_layout.addWidget(self._stash_button)

        layout.addWidget(create_group)

        # Splitter for list and details
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left side: Stash list
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        list_label = QLabel(self.tr("Stashes:"))
        left_layout.addWidget(list_label)

        self._stash_list = QListWidget()
        self._stash_list.currentItemChanged.connect(self._on_selection_changed)
        left_layout.addWidget(self._stash_list)

        # Action buttons
        button_layout = QHBoxLayout()

        self._apply_button = QPushButton(self.tr("Apply"))
        self._apply_button.clicked.connect(self._on_apply_stash)
        self._apply_button.setEnabled(False)
        self._apply_button.setToolTip(self.tr("Apply stash (keep stash)"))
        button_layout.addWidget(self._apply_button)

        self._pop_button = QPushButton(self.tr("Pop"))
        self._pop_button.clicked.connect(self._on_pop_stash)
        self._pop_button.setEnabled(False)
        self._pop_button.setToolTip(self.tr("Apply and remove stash"))
        button_layout.addWidget(self._pop_button)

        self._drop_button = QPushButton(self.tr("Drop"))
        self._drop_button.clicked.connect(self._on_drop_stash)
        self._drop_button.setEnabled(False)
        self._drop_button.setToolTip(self.tr("Delete stash"))
        button_layout.addWidget(self._drop_button)

        left_layout.addLayout(button_layout)

        # Clear all button
        self._clear_button = QPushButton(self.tr("Clear All Stashes"))
        self._clear_button.clicked.connect(self._on_clear_stashes)
        self._clear_button.setEnabled(False)
        left_layout.addWidget(self._clear_button)

        splitter.addWidget(left_widget)

        # Right side: Stash details
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        details_label = QLabel(self.tr("Stash Details:"))
        right_layout.addWidget(details_label)

        # Info section
        info_layout = QFormLayout()

        self._stash_message_label = QLabel("-")
        self._stash_message_label.setWordWrap(True)
        info_layout.addRow(self.tr("Message:"), self._stash_message_label)

        self._stash_date_label = QLabel("-")
        info_layout.addRow(self.tr("Date:"), self._stash_date_label)

        self._stash_files_label = QLabel("-")
        info_layout.addRow(self.tr("Files:"), self._stash_files_label)

        right_layout.addLayout(info_layout)

        # Files list
        files_label = QLabel(self.tr("Changed Files:"))
        right_layout.addWidget(files_label)

        self._files_list = QListWidget()
        right_layout.addWidget(self._files_list)

        # Diff view
        diff_label = QLabel(self.tr("Diff Preview:"))
        right_layout.addWidget(diff_label)

        self._diff_view = QTextEdit()
        self._diff_view.setReadOnly(True)
        # Set platform-appropriate monospace font
        diff_font = get_monospace_font(9)
        self._diff_view.setFont(diff_font)
        right_layout.addWidget(self._diff_view)

        splitter.addWidget(right_widget)

        # Set initial splitter sizes
        splitter.setSizes([250, 450])

        layout.addWidget(splitter)

        # Dialog buttons
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def set_git_wrapper(self, git_wrapper: GitWrapper):
        """Set git wrapper and refresh stash list."""
        self._git_wrapper = git_wrapper
        self._refresh_stashes()

    def _refresh_stashes(self):
        """Refresh the stash list."""
        self._stash_list.clear()
        self._stashes = []

        if not self._git_wrapper:
            self._clear_button.setEnabled(False)
            return

        try:
            self._stashes = self._git_wrapper.stash_list()

            for stash in self._stashes:
                item = QListWidgetItem(f"stash@{{{stash.index}}}: {stash.message}")
                item.setData(Qt.ItemDataRole.UserRole, stash.index)
                self._stash_list.addItem(item)

            self._clear_button.setEnabled(len(self._stashes) > 0)

        except Exception as e:
            QMessageBox.warning(
                self, self.tr("Error"), self.tr("Failed to list stashes: {error}").format(error=e)
            )

        self._clear_details()

    def _clear_details(self):
        """Clear the details panel."""
        self._stash_message_label.setText("-")
        self._stash_date_label.setText("-")
        self._stash_files_label.setText("-")
        self._files_list.clear()
        self._diff_view.clear()

    def _on_selection_changed(self, current: QListWidgetItem, previous: QListWidgetItem):
        """Handle stash selection change."""
        has_selection = current is not None

        self._apply_button.setEnabled(has_selection)
        self._pop_button.setEnabled(has_selection)
        self._drop_button.setEnabled(has_selection)

        if not has_selection:
            self._clear_details()
            return

        # Load stash details
        index = current.data(Qt.ItemDataRole.UserRole)
        self._load_stash_details(index)

    def _load_stash_details(self, index: int):
        """Load details for the selected stash."""
        if not self._git_wrapper or index >= len(self._stashes):
            return

        stash = self._stashes[index]

        # Update info
        self._stash_message_label.setText(stash.message)
        self._stash_date_label.setText(stash.commit.author.timestamp.strftime("%Y-%m-%d %H:%M:%S"))

        # Load changed files
        try:
            files = self._git_wrapper.stash_show(index)
            self._stash_files_label.setText(str(len(files)))

            self._files_list.clear()
            for file in files:
                self._files_list.addItem(file)

        except GitOperationError:
            self._stash_files_label.setText("?")

        # Load diff preview (truncated for performance)
        try:
            diff = self._git_wrapper.stash_diff(index)
            # Limit diff size for display
            if len(diff) > 10000:
                diff = diff[:10000] + self.tr("\n\n... (diff truncated for display)")
            self._diff_view.setPlainText(diff)
        except GitOperationError:
            self._diff_view.setPlainText(self.tr("(Unable to load diff)"))

    def _on_create_stash(self):
        """Create a new stash."""
        if not self._git_wrapper:
            return

        message = self._message_edit.text().strip()
        include_untracked = self._include_untracked.isChecked()

        try:
            success = self._git_wrapper.stash_save(message, include_untracked)

            if success:
                self._message_edit.clear()
                self._refresh_stashes()
                self.stash_created.emit()
                QMessageBox.information(
                    self, self.tr("Success"), self.tr("Changes stashed successfully.")
                )
            else:
                QMessageBox.information(
                    self,
                    self.tr("Nothing to Stash"),
                    self.tr(
                        "No local changes to save.\n\n"
                        "Make sure you have modified files before stashing."
                    ),
                )

        except GitOperationError as e:
            show_operation_error(self, "create stash", e)

    def _on_apply_stash(self):
        """Apply the selected stash (keep it)."""
        self._apply_or_pop_stash(drop=False)

    def _on_pop_stash(self):
        """Pop the selected stash (apply and remove)."""
        self._apply_or_pop_stash(drop=True)

    def _apply_or_pop_stash(self, drop: bool):
        """Apply or pop the selected stash."""
        if not self._git_wrapper:
            return

        current = self._stash_list.currentItem()
        if not current:
            return

        index = current.data(Qt.ItemDataRole.UserRole)
        action = "pop" if drop else "apply"

        try:
            self._git_wrapper.stash_apply(index, drop=drop)
            self._refresh_stashes()
            self.stash_applied.emit()
            QMessageBox.information(
                self,
                self.tr("Success"),
                self.tr(
                    "Stash {action}ed successfully.\n\nThe working directory has been updated."
                ).format(action=action),
            )

        except MergeConflictError as e:
            QMessageBox.warning(
                self,
                self.tr("Conflicts"),
                self.tr(
                    "Conflicts occurred while applying stash:\n\n{error}\n\n"
                    "Please resolve the conflicts manually."
                ).format(error=e),
            )
            self._refresh_stashes()
            self.stash_applied.emit()

        except GitOperationError as e:
            show_operation_error(self, f"{action} stash", e)

    def _on_drop_stash(self):
        """Drop the selected stash."""
        if not self._git_wrapper:
            return

        current = self._stash_list.currentItem()
        if not current:
            return

        index = current.data(Qt.ItemDataRole.UserRole)
        stash = self._stashes[index]

        reply = QMessageBox.question(
            self,
            self.tr("Confirm Drop"),
            self.tr(
                "Are you sure you want to delete this stash?\n\n"
                "stash@{{{index}}}: {message}\n\n"
                "This action cannot be undone."
            ).format(index=index, message=stash.message),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self._git_wrapper.stash_drop(index)
            self._refresh_stashes()
            self.stash_dropped.emit()

        except GitOperationError as e:
            show_operation_error(self, "drop stash", e)

    def _on_clear_stashes(self):
        """Clear all stashes."""
        if not self._git_wrapper or not self._stashes:
            return

        reply = QMessageBox.warning(
            self,
            self.tr("Confirm Clear All"),
            self.tr(
                "Are you sure you want to delete ALL {count} stashes?\n\n"
                "This action cannot be undone!"
            ).format(count=len(self._stashes)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self._git_wrapper.stash_clear()
            self._refresh_stashes()
            self.stash_dropped.emit()
            QMessageBox.information(
                self, self.tr("Success"), self.tr("All stashes have been cleared.")
            )

        except GitOperationError as e:
            show_operation_error(self, "clear stashes", e)
