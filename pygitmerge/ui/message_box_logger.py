# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Logging wrapper for QMessageBox dialogs."""

import time
from typing import Any

from PyQt6.QtWidgets import QMessageBox

from pygitmerge.utils.logging_config import get_logger

logger = get_logger(__name__)


def show_logged_message_box(
    parent: Any,
    icon: QMessageBox.Icon,
    title: str,
    text: str,
    buttons: QMessageBox.StandardButton = QMessageBox.StandardButton.Ok,
    default_button: QMessageBox.StandardButton | None = None,
    button_texts: dict[QMessageBox.StandardButton, str] | None = None,
) -> QMessageBox.StandardButton:
    """
    Show QMessageBox with automatic logging.

    Logs:
    - Dialog open with title, icon, buttons
    - User's choice and duration

    Args:
        parent: Parent widget
        icon: Message box icon (Warning, Information, Critical, Question)
        title: Dialog title
        text: Dialog message text
        buttons: Standard buttons to show
        default_button: Default button (focused by default)
        button_texts: Optional custom button texts {StandardButton: "Custom Text"}

    Returns:
        The button clicked by the user

    Example:
        >>> result = show_logged_message_box(
        ...     self,
        ...     QMessageBox.Icon.Warning,
        ...     "⚠️ Merge in Progress",
        ...     "Do you want to abort the merge?",
        ...     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        ...     QMessageBox.StandardButton.No,
        ...     {
        ...         QMessageBox.StandardButton.No: "Nein (Empfohlen)",
        ...         QMessageBox.StandardButton.Yes: "Ja, Merge abbrechen"
        ...     }
        ... )
    """
    # Extract icon name for logging
    icon_names = {
        QMessageBox.Icon.NoIcon: "NoIcon",
        QMessageBox.Icon.Information: "Information",
        QMessageBox.Icon.Warning: "Warning",
        QMessageBox.Icon.Critical: "Critical",
        QMessageBox.Icon.Question: "Question",
    }
    icon_name = icon_names.get(icon, "Unknown")

    # Extract button names for logging
    button_list = []
    if buttons & QMessageBox.StandardButton.Ok:
        button_list.append("Ok")
    if buttons & QMessageBox.StandardButton.Cancel:
        button_list.append("Cancel")
    if buttons & QMessageBox.StandardButton.Yes:
        button_list.append("Yes")
    if buttons & QMessageBox.StandardButton.No:
        button_list.append("No")
    if buttons & QMessageBox.StandardButton.Abort:
        button_list.append("Abort")
    if buttons & QMessageBox.StandardButton.Retry:
        button_list.append("Retry")
    if buttons & QMessageBox.StandardButton.Ignore:
        button_list.append("Ignore")

    buttons_str = ", ".join(button_list) if button_list else "None"

    # Log dialog open
    logger.info(
        f"[MSGBOX_OPEN] title='{title}' | icon={icon_name} | buttons=[{buttons_str}] | "
        f"text_preview='{text[:80]}...'"
        if len(text) > 80
        else f"text='{text}'"
    )

    # Create and configure message box
    msg_box = QMessageBox(parent)
    msg_box.setIcon(icon)
    msg_box.setWindowTitle(title)
    msg_box.setText(text)
    msg_box.setStandardButtons(buttons)

    if default_button:
        msg_box.setDefaultButton(default_button)

    # Set custom button texts if provided
    if button_texts:
        for button_type, custom_text in button_texts.items():
            button = msg_box.button(button_type)
            if button:
                button.setText(custom_text)

    # Show dialog and measure time
    start_time = time.time()
    result = msg_box.exec()
    duration = time.time() - start_time

    # Map result to button name
    result_button = QMessageBox.StandardButton(result)
    result_names = {
        QMessageBox.StandardButton.Ok: "Ok",
        QMessageBox.StandardButton.Cancel: "Cancel",
        QMessageBox.StandardButton.Yes: "Yes",
        QMessageBox.StandardButton.No: "No",
        QMessageBox.StandardButton.Abort: "Abort",
        QMessageBox.StandardButton.Retry: "Retry",
        QMessageBox.StandardButton.Ignore: "Ignore",
    }
    result_name = result_names.get(result_button, f"Unknown({result})")

    # Log user's choice
    logger.info(f"[MSGBOX_CLOSE] title='{title}' | result={result_name} | duration={duration:.2f}s")

    return result_button
