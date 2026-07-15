# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Base dialog class with automatic logging."""

import time

from PyQt6.QtWidgets import QDialog

from pygitmerge.ui.dialog_overlay import DialogOverlay
from pygitmerge.utils.logging_config import get_logger

logger = get_logger(__name__)


class BaseDialog(QDialog):
    """
    Base class for all dialogs with automatic logging.

    Logs:
    - Dialog open with parameters
    - Dialog close with result (ACCEPTED/REJECTED/CLOSED) and duration
    """

    def __init__(self, parent=None, use_overlay: bool = True, **kwargs):
        """
        Initialize base dialog with logging.

        Args:
            parent: Parent widget
            use_overlay: Whether to show background overlay (default: True)
            **kwargs: Additional parameters to log
        """
        super().__init__(parent)

        self._dialog_name = self.__class__.__name__
        self._open_time = time.time()
        self._log_params = kwargs
        self._overlay = None

        # Create overlay if requested and parent exists
        if use_overlay and parent:
            self._overlay = DialogOverlay(parent)

        # Log dialog open
        self._log_open()

        # Connect to finished signal to log close
        self.finished.connect(self._on_finished)

    def _log_open(self) -> None:
        """Log dialog open event."""
        params_str = " | ".join(f"{k}={v}" for k, v in self._log_params.items())
        if params_str:
            logger.info(f"[DIALOG_OPEN] {self._dialog_name} | {params_str}")
        else:
            logger.info(f"[DIALOG_OPEN] {self._dialog_name}")

    def _on_finished(self, result: int) -> None:
        """
        Log dialog close event.

        Args:
            result: Dialog result code (Accepted=1, Rejected=0)
        """
        duration = time.time() - self._open_time

        # Determine close reason
        if result == QDialog.DialogCode.Accepted:
            reason = "ACCEPTED"
        elif result == QDialog.DialogCode.Rejected:
            reason = "REJECTED"
        else:
            reason = "CLOSED"

        logger.info(
            f"[DIALOG_CLOSE] {self._dialog_name} | result={reason} | duration={duration:.2f}s"
        )

    def update_log_params(self, **kwargs) -> None:
        """
        Update log parameters after initialization.

        Useful when parameters are determined after __init__.

        Args:
            **kwargs: Parameters to add/update
        """
        self._log_params.update(kwargs)

    def showEvent(self, event):
        """Show dialog and overlay."""
        super().showEvent(event)
        if self._overlay:
            self._overlay.show()
            self._overlay.lower()  # Overlay behind dialog

    def closeEvent(self, event):
        """Close dialog and hide overlay."""
        if self._overlay:
            self._overlay.hide()
        super().closeEvent(event)

    def hideEvent(self, event):
        """Hide dialog and overlay."""
        if self._overlay:
            self._overlay.hide()
        super().hideEvent(event)
