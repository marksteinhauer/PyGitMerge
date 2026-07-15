# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Appearance settings page: theme, language, repositories panel."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from PyQt6.QtCore import QSettings, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QSpinBox,
    QVBoxLayout,
)

from pygitmerge.ui.settings.settings_page import SettingsPage
from pygitmerge.utils.i18n import get_available_languages, get_current_language

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QWidget


class AppearanceSettingsPage(SettingsPage):
    """Theme, language, and repositories panel settings."""

    theme_preview_requested = pyqtSignal(str)
    language_change_requested = pyqtSignal(str)

    def __init__(self, is_loading_fn: Callable[[], bool], parent: QWidget | None = None):
        super().__init__(parent)
        self._is_loading = is_loading_fn
        self.original_theme = ""
        self.original_language = ""
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # Theme
        theme_group = QGroupBox(self.tr("Theme"))
        theme_layout = QFormLayout(theme_group)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["System", "Light", "Warm Light", "Dark", "Midnight"])
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        theme_layout.addRow(self.tr("Theme:"), self.theme_combo)
        layout.addWidget(theme_group)

        # Language
        language_group = QGroupBox(self.tr("Language"))
        language_layout = QFormLayout(language_group)

        self.language_combo = QComboBox()
        languages = get_available_languages()
        for code, name in languages.items():
            self.language_combo.addItem(name, code)

        language_layout.addRow(self.tr("Language:"), self.language_combo)
        self.language_combo.currentIndexChanged.connect(self._on_language_changed)
        layout.addWidget(language_group)

        # Repositories Panel
        repos_group = QGroupBox(self.tr("Repositories Panel"))
        repos_layout = QFormLayout(repos_group)

        self.max_recent_repos_spinbox = QSpinBox()
        self.max_recent_repos_spinbox.setRange(5, 200)
        self.max_recent_repos_spinbox.setValue(20)
        self.max_recent_repos_spinbox.setToolTip(
            self.tr("Maximum number of repositories to remember")
        )
        repos_layout.addRow(self.tr("Max Recent Repositories:"), self.max_recent_repos_spinbox)
        layout.addWidget(repos_group)

        layout.addStretch()

    def _on_theme_changed(self, theme: str) -> None:
        if not self._is_loading():
            self.theme_preview_requested.emit(theme)

    def _on_language_changed(self, _index: int) -> None:
        if not self._is_loading():
            lang_code = self.language_combo.currentData()
            if lang_code:
                self.language_change_requested.emit(lang_code)

    def load_settings(self, settings: QSettings) -> None:
        theme = settings.value("appearance/theme", "Warm Light")
        self.original_theme = theme
        self.theme_combo.setCurrentText(theme)

        max_recent = settings.value("repository/max_recent_repos", 20, type=int)
        self.max_recent_repos_spinbox.setValue(max_recent)

        current_lang = get_current_language()
        self.original_language = current_lang
        for i in range(self.language_combo.count()):
            if self.language_combo.itemData(i) == current_lang:
                self.language_combo.setCurrentIndex(i)
                break

    def save_settings(self, settings: QSettings) -> None:
        settings.setValue("appearance/theme", self.theme_combo.currentText())
        settings.setValue("repository/max_recent_repos", self.max_recent_repos_spinbox.value())

    def restore_defaults(self) -> None:
        self.theme_combo.setCurrentText("Warm Light")
        self.max_recent_repos_spinbox.setValue(20)

    def update_changed_markers(self) -> None:
        groups = self.findChildren(QGroupBox)
        theme_layout = groups[0].layout()
        self._mark_label_for_field(
            theme_layout,
            self.theme_combo,
            self.theme_combo.currentText() != "Warm Light",
        )
        repos_layout = groups[2].layout()
        self._mark_label_for_field(
            repos_layout,
            self.max_recent_repos_spinbox,
            self.max_recent_repos_spinbox.value() != 20,
        )

    def retranslate_ui(self) -> None:
        groups = self.findChildren(QGroupBox)
        group_titles = [
            self.tr("Theme"),
            self.tr("Language"),
            self.tr("Repositories Panel"),
        ]
        for group, title in zip(groups, group_titles, strict=True):
            group.setTitle(title)

        theme_layout = groups[0].layout()
        self._set_form_label(theme_layout, self.theme_combo, self.tr("Theme:"))

        lang_layout = groups[1].layout()
        self._set_form_label(lang_layout, self.language_combo, self.tr("Language:"))

        repos_layout = groups[2].layout()
        self._set_form_label(
            repos_layout, self.max_recent_repos_spinbox, self.tr("Max Recent Repositories:")
        )
        self.max_recent_repos_spinbox.setToolTip(
            self.tr("Maximum number of repositories to remember")
        )
