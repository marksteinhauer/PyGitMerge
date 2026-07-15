# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Settings dialog for PyGitMerge with sidebar navigation."""

import os

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QApplication,
    QDialogButtonBox,
    QHBoxLayout,
    QListWidget,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.settings.advanced_page import AdvancedSettingsPage
from pygitmerge.ui.settings.appearance_page import AppearanceSettingsPage
from pygitmerge.ui.settings.editor_page import EditorSettingsPage
from pygitmerge.ui.settings.external_tools_page import ExternalToolsSettingsPage
from pygitmerge.ui.settings.shortcuts_page import ShortcutsSettingsPage
from pygitmerge.utils.i18n import get_current_language, set_language


class SettingsDialog(BaseDialog):
    """Settings/Preferences dialog with sidebar navigation.

    Features:
    - Sidebar navigation with 5 categories
    - Theme live-preview with Cancel undo
    - Keyboard shortcut editing with conflict detection

    Git-related settings (identity, aliases, behavior) live in the
    separate GitSettingsDialog to avoid slow subprocess calls on open.
    """

    PAGE_APPEARANCE = 0
    PAGE_EDITOR = 1
    PAGE_SHORTCUTS = 2
    PAGE_EXTERNAL_TOOLS = 3
    PAGE_ADVANCED = 4

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setModal(True)
        self.setObjectName("settingsDialog")
        self.setWindowTitle(self.tr("Preferences"))
        self.resize(750, 550)

        self._loading_settings = False

        self._setup_ui()
        self._load_settings()
        self._update_changed_markers()

    def _setup_ui(self) -> None:
        """Setup sidebar + stacked pages + button box."""
        layout = QVBoxLayout(self)

        content_layout = QHBoxLayout()

        # Sidebar
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(180)
        self.sidebar.setObjectName("settingsSidebar")
        self.sidebar.setSpacing(2)
        self.sidebar.currentRowChanged.connect(self._on_sidebar_changed)

        for label in [
            self.tr("Appearance"),
            self.tr("Editor"),
            self.tr("Shortcuts"),
            self.tr("External Tools"),
            self.tr("Advanced"),
        ]:
            self.sidebar.addItem(label)

        content_layout.addWidget(self.sidebar)

        # Create page instances
        self._appearance_page = AppearanceSettingsPage(lambda: self._loading_settings, parent=self)
        self._editor_page = EditorSettingsPage(parent=self)
        self._shortcuts_page = ShortcutsSettingsPage(parent=self)
        self._external_tools_page = ExternalToolsSettingsPage(parent=self)
        self._advanced_page = AdvancedSettingsPage(parent=self)

        self._settings_pages = [
            self._appearance_page,
            self._editor_page,
            self._shortcuts_page,
            self._external_tools_page,
            self._advanced_page,
        ]

        # Connect appearance page signals for live preview
        self._appearance_page.theme_preview_requested.connect(self._on_theme_preview)
        self._appearance_page.language_change_requested.connect(self._on_language_change)

        # Pages (each wrapped in QScrollArea so tall pages scroll)
        self.pages = QStackedWidget()
        for page_widget in self._settings_pages:
            scroll = QScrollArea()
            scroll.setWidget(page_widget)
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QScrollArea.Shape.NoFrame)
            self.pages.addWidget(scroll)
        content_layout.addWidget(self.pages, 1)

        layout.addLayout(content_layout)

        # Button box
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.RestoreDefaults
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        restore_btn = self.button_box.button(QDialogButtonBox.StandardButton.RestoreDefaults)
        restore_btn.setText(self.tr("Restore Defaults"))
        restore_btn.setToolTip(self.tr("Restore default settings for the current page"))
        restore_btn.clicked.connect(self._restore_page_defaults)
        layout.addWidget(self.button_box)

        self.sidebar.setCurrentRow(0)

    def _on_sidebar_changed(self, row: int) -> None:
        if row >= 0:
            self.pages.setCurrentIndex(row)
            self._update_changed_markers()

    # ===================================================================
    # Theme / Language live preview
    # ===================================================================

    def _on_theme_preview(self, theme: str) -> None:
        if os.environ.get("PYTEST_CURRENT_TEST") is not None:
            return
        from pygitmerge.main import apply_theme_to_app

        app = QApplication.instance()
        if app:
            apply_theme_to_app(app, theme)

    def _on_language_change(self, lang_code: str) -> None:
        set_language(lang_code)
        self._retranslate_ui()

    # ===================================================================
    # Load / Save
    # ===================================================================

    def _load_settings(self) -> None:
        self._loading_settings = True
        settings = QSettings("PyGitMerge", "PyGitMerge")
        for page in self._settings_pages:
            page.load_settings(settings)
        self._loading_settings = False

    def _save_settings(self) -> None:
        settings = QSettings("PyGitMerge", "PyGitMerge")
        for page in self._settings_pages:
            page.save_settings(settings)
        # Clean up legacy QSettings keys
        settings.remove("git/user_name")
        settings.remove("git/user_email")

    # ===================================================================
    # Accept / Reject
    # ===================================================================

    def _on_accept(self) -> None:
        self._save_settings()
        self.accept()

    def reject(self) -> None:
        """Override reject to restore original theme and language on Cancel."""
        original_theme = self._appearance_page.original_theme
        current_theme = self._appearance_page.theme_combo.currentText()
        if original_theme and original_theme != current_theme:
            if os.environ.get("PYTEST_CURRENT_TEST") is None:
                from pygitmerge.main import apply_theme_to_app

                app = QApplication.instance()
                if app:
                    apply_theme_to_app(app, original_theme)

        current_lang = get_current_language()
        original_lang = self._appearance_page.original_language
        if original_lang and current_lang != original_lang:
            set_language(original_lang)

        super().reject()

    # ===================================================================
    # Restore Defaults / Changed Markers
    # ===================================================================

    def _restore_page_defaults(self) -> None:
        idx = self.pages.currentIndex()
        self._settings_pages[idx].restore_defaults()
        self._update_changed_markers()

    def _update_changed_markers(self) -> None:
        for page in self._settings_pages:
            page.update_changed_markers()

    # ===================================================================
    # Retranslate UI (live language switching)
    # ===================================================================

    def _retranslate_ui(self) -> None:
        self.setWindowTitle(self.tr("Preferences"))

        sidebar_labels = [
            self.tr("Appearance"),
            self.tr("Editor"),
            self.tr("Shortcuts"),
            self.tr("External Tools"),
            self.tr("Advanced"),
        ]
        for i, label in enumerate(sidebar_labels):
            item = self.sidebar.item(i)
            if item:
                item.setText(label)

        restore_btn = self.button_box.button(QDialogButtonBox.StandardButton.RestoreDefaults)
        if restore_btn:
            restore_btn.setText(self.tr("Restore Defaults"))
            restore_btn.setToolTip(self.tr("Restore default settings for the current page"))

        for page in self._settings_pages:
            page.retranslate_ui()
