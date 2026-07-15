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
UI dialog utility functions.

Provides consistent error, warning, and information dialogs across the application.
"""

from PyQt6.QtWidgets import QMessageBox, QWidget

from pygitmerge.utils.i18n import tr
from pygitmerge.utils.logging_config import get_logger

logger = get_logger(__name__)


def show_error(
    parent: QWidget | None,
    message: str,
    title: str | None = None,
    details: str | None = None,
) -> None:
    """
    Show an error message dialog.

    Args:
        parent: Parent widget (can be None)
        message: The error message to display
        title: Dialog title (default: "Error")
        details: Optional detailed text (shown in expandable section)
    """
    if title is None:
        title = tr("Error")
    logger.error(f"{title}: {message}")
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Critical)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    if details:
        dialog.setDetailedText(details)
    dialog.exec()


def show_warning(
    parent: QWidget | None,
    message: str,
    title: str | None = None,
    details: str | None = None,
) -> None:
    """
    Show a warning message dialog.

    Args:
        parent: Parent widget (can be None)
        message: The warning message to display
        title: Dialog title (default: "Warning")
        details: Optional detailed text
    """
    if title is None:
        title = tr("Warning")
    logger.warning(f"{title}: {message}")
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Warning)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    if details:
        dialog.setDetailedText(details)
    dialog.exec()


def show_info(
    parent: QWidget | None,
    message: str,
    title: str | None = None,
) -> None:
    """
    Show an information message dialog.

    Args:
        parent: Parent widget (can be None)
        message: The information message to display
        title: Dialog title (default: "Information")
    """
    if title is None:
        title = tr("Information")
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Information)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    dialog.exec()


def show_operation_error(
    parent: QWidget | None,
    operation: str,
    error: Exception,
) -> None:
    """
    Show an error dialog for a failed operation.

    Args:
        parent: Parent widget
        operation: Name of the operation that failed (e.g., "create stash", "checkout tag")
        error: The exception that occurred
    """
    message = tr("Failed to {operation}: {error}").format(operation=operation, error=error)
    show_error(parent, message, title=tr("Operation Failed"))


def ask_confirmation(
    parent: QWidget | None,
    message: str,
    title: str | None = None,
    yes_text: str | None = None,
    no_text: str | None = None,
) -> bool:
    """
    Show a confirmation dialog with Yes/No buttons.

    Args:
        parent: Parent widget
        message: The question to ask
        title: Dialog title
        yes_text: Text for the Yes button
        no_text: Text for the No button

    Returns:
        True if user clicked Yes, False otherwise
    """
    if title is None:
        title = tr("Confirm")
    if yes_text is None:
        yes_text = tr("Yes")
    if no_text is None:
        no_text = tr("No")
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Question)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    yes_button = dialog.addButton(yes_text, QMessageBox.ButtonRole.YesRole)
    dialog.addButton(no_text, QMessageBox.ButtonRole.NoRole)
    dialog.exec()
    return dialog.clickedButton() == yes_button


def ask_destructive_confirmation(
    parent: QWidget | None,
    message: str,
    title: str | None = None,
    confirm_text: str | None = None,
    cancel_text: str | None = None,
) -> bool:
    """
    Show a confirmation dialog for destructive operations.

    The confirm button is styled as destructive/warning.

    Args:
        parent: Parent widget
        message: The question to ask
        title: Dialog title
        confirm_text: Text for the confirm button
        cancel_text: Text for the cancel button

    Returns:
        True if user confirmed, False otherwise
    """
    if title is None:
        title = tr("Confirm")
    if confirm_text is None:
        confirm_text = tr("Delete")
    if cancel_text is None:
        cancel_text = tr("Cancel")
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Warning)
    dialog.setWindowTitle(title)
    dialog.setText(message)
    confirm_button = dialog.addButton(confirm_text, QMessageBox.ButtonRole.DestructiveRole)
    dialog.addButton(cancel_text, QMessageBox.ButtonRole.RejectRole)
    dialog.exec()
    return dialog.clickedButton() == confirm_button
