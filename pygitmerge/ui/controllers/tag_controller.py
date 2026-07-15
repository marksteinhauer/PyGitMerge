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
Tag operations controller.

Handles tag checkout, create, delete, push, and fetch operations.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
)

from pygitmerge.core.exceptions import GitOperationError

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class TagController:
    """
    Controller for tag operations.

    Handles:
    - Tag checkout
    - Tag creation (lightweight and annotated)
    - Tag deletion (local and remote)
    - Tag push
    - Tag fetch
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_tag_checkout(self, tag_name: str) -> None:
        """
        Handle tag checkout request.

        Args:
            tag_name: Name of the tag to checkout
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._git_wrapper.checkout_tag(tag_name)
            w._repository = w._git_wrapper.get_repository_info()
            w._update_repository_info()
            w._load_branches()
            w._selected_branch = None
            w._load_commits()
            w._status_label.setText(
                w.tr("Checked out tag: {name} (detached HEAD)").format(name=tag_name)
            )
            w._logger.info(f"Checked out tag: {tag_name}")
        except Exception as e:
            w._logger.exception(f"Failed to checkout tag: {tag_name}")
            QMessageBox.critical(
                w, w.tr("Error"), w.tr("Failed to checkout tag:\n{error}").format(error=e)
            )

    def on_tag_create(self) -> None:
        """Handle tag creation request."""
        w = self._window
        if not w._git_wrapper:
            return

        dialog = QDialog(w)
        dialog.setWindowTitle(w.tr("Create Tag"))
        dialog.setMinimumWidth(400)

        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()

        name_edit = QLineEdit()
        name_edit.setPlaceholderText(w.tr("e.g., v1.0.0"))
        form_layout.addRow(w.tr("Tag name:"), name_edit)

        target_edit = QLineEdit()
        target_edit.setText("HEAD")
        target_edit.setPlaceholderText(w.tr("HEAD, branch name, or commit SHA"))
        form_layout.addRow(w.tr("Target:"), target_edit)

        annotated_checkbox = QCheckBox(w.tr("Create annotated tag (with message)"))
        annotated_checkbox.setChecked(True)
        form_layout.addRow(annotated_checkbox)

        message_edit = QTextEdit()
        message_edit.setPlaceholderText(w.tr("Tag message (for annotated tags)"))
        message_edit.setMaximumHeight(100)
        form_layout.addRow(w.tr("Message:"), message_edit)

        layout.addLayout(form_layout)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(dialog.accept)
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(button_box)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            tag_name = name_edit.text().strip()
            target = target_edit.text().strip() or "HEAD"
            annotated = annotated_checkbox.isChecked()
            message = message_edit.toPlainText().strip() if annotated else None

            if not tag_name:
                QMessageBox.warning(w, w.tr("Invalid Input"), w.tr("Please enter a tag name."))
                return

            try:
                w._git_wrapper.create_tag(
                    name=tag_name, target=target, message=message, annotated=annotated
                )
                w._load_branches()
                w._status_label.setText(w.tr("Created tag: {name}").format(name=tag_name))
                w._logger.info(f"Created tag: {tag_name}")
            except Exception as e:
                w._logger.exception(f"Failed to create tag: {tag_name}")
                QMessageBox.critical(
                    w, w.tr("Error"), w.tr("Failed to create tag:\n{error}").format(error=e)
                )

    def on_tag_delete(self, tag_name: str) -> None:
        """
        Handle tag deletion request.

        Args:
            tag_name: Name of the tag to delete
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._git_wrapper.delete_tag(tag_name)
            w._load_branches()
            w._status_label.setText(w.tr("Deleted tag: {name}").format(name=tag_name))
            w._logger.info(f"Deleted tag: {tag_name}")
        except Exception as e:
            w._logger.exception(f"Failed to delete tag: {tag_name}")
            QMessageBox.critical(
                w, w.tr("Error"), w.tr("Failed to delete tag:\n{error}").format(error=e)
            )

    def on_tag_push(self, tag_name: str) -> None:
        """
        Handle push tag request.

        Args:
            tag_name: Name of the tag to push
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._status_label.setText(w.tr("Pushing tag {name}...").format(name=tag_name))
            w.repaint()

            w._git_wrapper.push_tag(tag_name)
            w._status_label.setText(w.tr("Pushed tag: {name}").format(name=tag_name))
            w._logger.info(f"Pushed tag: {tag_name}")
            w._load_branches()
        except GitOperationError as e:
            w._logger.exception(f"Failed to push tag: {tag_name}")
            QMessageBox.warning(w, w.tr("Push Failed"), str(e))
            w._status_label.setText(w.tr("Push failed"))

    def on_tag_delete_from_remote(self, tag_name: str) -> None:
        """
        Handle delete tag from remote request.

        Args:
            tag_name: Name of the tag to delete from remote
        """
        w = self._window
        if not w._git_wrapper:
            return

        reply = QMessageBox.question(
            w,
            w.tr("Delete Tag from Remote"),
            w.tr(
                "Are you sure you want to delete tag '{name}' from the remote?\n\n"
                "This will remove the tag from origin. The local tag will remain."
            ).format(name=tag_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            w._status_label.setText(
                w.tr("Deleting tag {name} from remote...").format(name=tag_name)
            )
            w.repaint()

            w._git_wrapper.delete_tag_from_remote(tag_name)
            w._status_label.setText(w.tr("Deleted tag from remote: {name}").format(name=tag_name))
            w._logger.info(f"Deleted tag from remote: {tag_name}")
            w._load_branches()
        except GitOperationError as e:
            w._logger.exception(f"Failed to delete tag from remote: {tag_name}")
            QMessageBox.warning(w, w.tr("Delete Failed"), str(e))
            w._status_label.setText(w.tr("Delete from remote failed"))

    def on_tag_fetch(self, tag_name: str) -> None:
        """
        Handle fetch tag request (for remote-only tags).

        Args:
            tag_name: Name of the tag to fetch from remote
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._status_label.setText(
                w.tr("Fetching tag {name} from remote...").format(name=tag_name)
            )
            w.repaint()

            w._git_wrapper.fetch_tag(tag_name)
            w._status_label.setText(w.tr("Fetched tag: {name}").format(name=tag_name))
            w._logger.info(f"Fetched tag from remote: {tag_name}")
            w._load_branches()
        except GitOperationError as e:
            w._logger.exception(f"Failed to fetch tag: {tag_name}")
            QMessageBox.warning(w, w.tr("Fetch Failed"), str(e))
            w._status_label.setText(w.tr("Fetch tag failed"))

    def on_push_all_tags(self) -> None:
        """Handle push all tags request from menu."""
        w = self._window
        if not w._git_wrapper:
            return

        try:
            w._status_label.setText(w.tr("Pushing all tags to remote..."))
            w.repaint()

            pushed_count = w._git_wrapper.push_all_tags()
            if pushed_count > 0:
                w._status_label.setText(
                    w.tr("Pushed {count} tag(s) to remote").format(count=pushed_count)
                )
                w._logger.info(f"Pushed {pushed_count} tag(s) to remote")
            else:
                w._status_label.setText(w.tr("All tags already up to date"))
                w._logger.info("All tags already up to date")
            w._load_branches()
        except GitOperationError as e:
            w._logger.exception("Failed to push all tags")
            QMessageBox.warning(w, w.tr("Push Failed"), str(e))
            w._status_label.setText(w.tr("Push all tags failed"))
