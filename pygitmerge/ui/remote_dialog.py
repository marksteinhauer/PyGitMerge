# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Remote management dialog."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.repository import Remote
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.dialogs import show_operation_error


class RemoteDialog(BaseDialog):
    """Dialog for managing repository remotes."""

    remote_added = pyqtSignal(str, str)  # name, url
    remote_removed = pyqtSignal(str)  # name
    remote_renamed = pyqtSignal(str, str)  # old_name, new_name

    def __init__(self, git_wrapper: GitWrapper | None = None, parent: QWidget | None = None):
        self._git_wrapper = git_wrapper

        super().__init__(parent)
        self.setModal(True)  # Prevent interaction with parent while dialog is open
        self._setup_ui()
        self._refresh_remotes()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Manage Remotes"))
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)

        # Remote list
        list_label = QLabel(self.tr("Configured Remotes:"))
        layout.addWidget(list_label)

        self._remote_list = QListWidget()
        self._remote_list.currentItemChanged.connect(self._on_selection_changed)
        layout.addWidget(self._remote_list)

        # Remote details
        details_layout = QFormLayout()

        self._name_edit = QLineEdit()
        self._name_edit.setReadOnly(True)
        details_layout.addRow(self.tr("Name:"), self._name_edit)

        self._url_edit = QLineEdit()
        self._url_edit.setReadOnly(True)
        details_layout.addRow(self.tr("URL:"), self._url_edit)

        self._push_url_edit = QLineEdit()
        self._push_url_edit.setReadOnly(True)
        details_layout.addRow(self.tr("Push URL:"), self._push_url_edit)

        layout.addLayout(details_layout)

        # Action buttons
        button_layout = QHBoxLayout()

        self._add_button = QPushButton(self.tr("Add Remote..."))
        self._add_button.clicked.connect(self._on_add_remote)
        button_layout.addWidget(self._add_button)

        self._remove_button = QPushButton(self.tr("Remove"))
        self._remove_button.clicked.connect(self._on_remove_remote)
        self._remove_button.setEnabled(False)
        button_layout.addWidget(self._remove_button)

        self._rename_button = QPushButton(self.tr("Rename..."))
        self._rename_button.clicked.connect(self._on_rename_remote)
        self._rename_button.setEnabled(False)
        button_layout.addWidget(self._rename_button)

        button_layout.addStretch()
        layout.addLayout(button_layout)

        # Dialog buttons
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def set_git_wrapper(self, git_wrapper: GitWrapper):
        """Set git wrapper and refresh remote list."""
        self._git_wrapper = git_wrapper
        self._refresh_remotes()

    def _refresh_remotes(self):
        """Refresh the list of remotes."""
        self._remote_list.clear()
        self._clear_details()

        if not self._git_wrapper:
            return

        try:
            remotes = self._git_wrapper.list_remotes()
            for remote in remotes:
                item = QListWidgetItem(f"{remote.name} ({remote.url})")
                item.setData(Qt.ItemDataRole.UserRole, remote)
                self._remote_list.addItem(item)
        except Exception as e:
            QMessageBox.warning(
                self, self.tr("Error"), self.tr("Failed to list remotes: {error}").format(error=e)
            )

    def _clear_details(self):
        """Clear the detail fields."""
        self._name_edit.clear()
        self._url_edit.clear()
        self._push_url_edit.clear()

    def _on_selection_changed(
        self, current: QListWidgetItem | None, previous: QListWidgetItem | None
    ):
        """Handle remote selection change."""
        has_selection = current is not None
        self._remove_button.setEnabled(has_selection)
        self._rename_button.setEnabled(has_selection)

        if current:
            remote: Remote = current.data(Qt.ItemDataRole.UserRole)
            self._name_edit.setText(remote.name)
            self._url_edit.setText(remote.url)
            self._push_url_edit.setText(remote.effective_push_url)
        else:
            self._clear_details()

    def _on_add_remote(self):
        """Add a new remote."""
        dialog = AddRemoteDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = dialog.remote_name
            url = dialog.remote_url

            if not name or not url:
                QMessageBox.warning(self, self.tr("Error"), self.tr("Name and URL are required"))
                return

            try:
                self._git_wrapper.add_remote(name, url)
                self._refresh_remotes()
                self.remote_added.emit(name, url)
            except Exception as e:
                show_operation_error(self, "add remote", e)

    def _on_remove_remote(self):
        """Remove selected remote."""
        current = self._remote_list.currentItem()
        if not current:
            return

        remote: Remote = current.data(Qt.ItemDataRole.UserRole)

        reply = QMessageBox.question(
            self,
            self.tr("Confirm Remove"),
            self.tr("Remove remote '{name}'?").format(name=remote.name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self._git_wrapper.remove_remote(remote.name)
                self._refresh_remotes()
                self.remote_removed.emit(remote.name)
            except Exception as e:
                show_operation_error(self, "remove remote", e)

    def _on_rename_remote(self):
        """Rename selected remote."""
        current = self._remote_list.currentItem()
        if not current:
            return

        remote: Remote = current.data(Qt.ItemDataRole.UserRole)

        dialog = RenameRemoteDialog(remote.name, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_name = dialog.new_name

            if not new_name or new_name == remote.name:
                return

            try:
                self._git_wrapper.rename_remote(remote.name, new_name)
                self._refresh_remotes()
                self.remote_renamed.emit(remote.name, new_name)
            except Exception as e:
                show_operation_error(self, "rename remote", e)


class AddRemoteDialog(BaseDialog):
    """Dialog for adding a new remote."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setModal(True)
        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Add Remote"))
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)

        form = QFormLayout()

        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText(self.tr("e.g., origin, upstream"))
        form.addRow(self.tr("Name:"), self._name_edit)

        self._url_edit = QLineEdit()
        self._url_edit.setPlaceholderText(self.tr("e.g., https://github.com/user/repo.git"))
        form.addRow(self.tr("URL:"), self._url_edit)

        layout.addLayout(form)

        # Dialog buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    @property
    def remote_name(self) -> str:
        """Get the entered remote name."""
        return self._name_edit.text().strip()

    @property
    def remote_url(self) -> str:
        """Get the entered remote URL."""
        return self._url_edit.text().strip()


class RenameRemoteDialog(BaseDialog):
    """Dialog for renaming a remote."""

    def __init__(self, current_name: str, parent: QWidget | None = None):
        self._current_name = current_name

        super().__init__(parent, current_name=current_name)
        self.setModal(True)
        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Rename Remote"))
        self.setMinimumWidth(300)

        layout = QVBoxLayout(self)

        form = QFormLayout()

        current_label = QLabel(self._current_name)
        form.addRow(self.tr("Current name:"), current_label)

        self._new_name_edit = QLineEdit()
        self._new_name_edit.setText(self._current_name)
        self._new_name_edit.selectAll()
        form.addRow(self.tr("New name:"), self._new_name_edit)

        layout.addLayout(form)

        # Dialog buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    @property
    def new_name(self) -> str:
        """Get the entered new name."""
        return self._new_name_edit.text().strip()
