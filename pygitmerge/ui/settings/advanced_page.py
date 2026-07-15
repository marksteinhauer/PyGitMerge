# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Advanced settings page: logging configuration."""

from __future__ import annotations

import logging
import subprocess
import sys
from typing import TYPE_CHECKING

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from pygitmerge.ui.settings.settings_page import SettingsPage

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QWidget

LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}


class AdvancedSettingsPage(SettingsPage):
    """Logging level and log directory settings."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        logging_group = QGroupBox(self.tr("Logging"))
        logging_layout = QFormLayout(logging_group)

        self.log_level_combo = QComboBox()
        for level in LOG_LEVELS:
            self.log_level_combo.addItem(level)
        self.log_level_combo.currentTextChanged.connect(self._on_log_level_changed)
        logging_layout.addRow(self.tr("Log Level:"), self.log_level_combo)

        self.log_level_description = QLabel()
        self.log_level_description.setObjectName("settingsHint")
        self.log_level_description.setWordWrap(True)
        logging_layout.addRow("", self.log_level_description)

        from pygitmerge.utils.logging_config import get_logs_dir

        logs_dir = get_logs_dir()
        log_dir_label = QLabel(self.tr("Log directory: {logs_dir}").format(logs_dir=logs_dir))
        log_dir_label.setObjectName("settingsHint")
        logging_layout.addRow("", log_dir_label)

        open_logs_btn = QPushButton(self.tr("Open Logs Folder"))
        open_logs_btn.clicked.connect(self._open_logs_folder)
        logging_layout.addRow("", open_logs_btn)
        layout.addWidget(logging_group)

        layout.addStretch()

    def _on_log_level_changed(self, level: str) -> None:
        descriptions = {
            "DEBUG": self.tr("All messages including detailed debug info"),
            "INFO": self.tr("Normal operation messages (recommended)"),
            "WARNING": self.tr("Warnings and errors only"),
            "ERROR": self.tr("Errors only"),
        }
        self.log_level_description.setText(descriptions.get(level, ""))

    def _open_logs_folder(self) -> None:
        from pygitmerge.utils.logging_config import get_logs_dir

        logs_dir = get_logs_dir()
        try:
            if sys.platform == "linux":
                subprocess.Popen(["xdg-open", str(logs_dir)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(logs_dir)])
            elif sys.platform == "win32":
                subprocess.Popen(["explorer", str(logs_dir)])
        except Exception as e:
            QMessageBox.warning(
                self,
                self.tr("Error"),
                self.tr("Could not open logs folder:\n{error}").format(error=e),
            )

    def _apply_log_level(self, level_name: str) -> None:
        level = LOG_LEVELS.get(level_name, logging.INFO)
        root_logger = logging.getLogger("pygitmerge")
        root_logger.setLevel(level)
        for handler in root_logger.handlers:
            if isinstance(handler, logging.FileHandler):
                if "_error" not in str(handler.baseFilename):
                    handler.setLevel(level)

    def load_settings(self, settings: QSettings) -> None:
        log_level = settings.value("advanced/log_level", "INFO")
        idx = self.log_level_combo.findText(log_level)
        if idx >= 0:
            self.log_level_combo.setCurrentIndex(idx)
        self._on_log_level_changed(self.log_level_combo.currentText())

    def save_settings(self, settings: QSettings) -> None:
        log_level = self.log_level_combo.currentText()
        settings.setValue("advanced/log_level", log_level)
        self._apply_log_level(log_level)

    def restore_defaults(self) -> None:
        self.log_level_combo.setCurrentText("INFO")

    def update_changed_markers(self) -> None:
        groups = self.findChildren(QGroupBox)
        if groups:
            logging_layout = groups[0].layout()
            self._mark_label_for_field(
                logging_layout,
                self.log_level_combo,
                self.log_level_combo.currentText() != "INFO",
            )

    def retranslate_ui(self) -> None:
        groups = self.findChildren(QGroupBox)
        if groups:
            groups[0].setTitle(self.tr("Logging"))
            logging_layout = groups[0].layout()
            self._set_form_label(logging_layout, self.log_level_combo, self.tr("Log Level:"))
            self._on_log_level_changed(self.log_level_combo.currentText())
