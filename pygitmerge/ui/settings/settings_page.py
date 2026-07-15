# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Base class for settings pages."""

from PyQt6.QtCore import QCoreApplication, QSettings
from PyQt6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QWidget


class SettingsPage(QWidget):
    """Base class for all settings pages.

    Subclasses implement load_settings, save_settings, restore_defaults,
    retranslate_ui, and update_changed_markers.
    """

    def tr(self, text, disambiguation=None, n=-1):
        """Use SettingsDialog as translation context to preserve existing .ts files."""
        return QCoreApplication.translate("SettingsDialog", text, disambiguation, n)

    def load_settings(self, settings: QSettings) -> None:
        """Load page settings from QSettings."""

    def save_settings(self, settings: QSettings) -> None:
        """Save page settings to QSettings."""

    def restore_defaults(self) -> None:
        """Restore default values for all widgets on this page."""

    def retranslate_ui(self) -> None:
        """Re-apply all translatable strings after a language change."""

    def update_changed_markers(self) -> None:
        """Update bold markers for fields that differ from defaults."""

    @staticmethod
    def _mark_label_for_field(layout: QFormLayout, field: QWidget, changed: bool) -> None:
        """Bold/unbold the label for a field in a QFormLayout."""
        label = layout.labelForField(field)
        if label and hasattr(label, "font"):
            font = label.font()
            font.setBold(changed)
            label.setFont(font)

    @staticmethod
    def _mark_checkbox_changed(checkbox: QCheckBox, changed: bool) -> None:
        """Bold/unbold a checkbox (which is its own label)."""
        font = checkbox.font()
        font.setBold(changed)
        checkbox.setFont(font)

    @staticmethod
    def _select_combo_by_data(combo: QComboBox, value: str) -> None:
        """Select a combo box item by its itemData value."""
        for i in range(combo.count()):
            if combo.itemData(i) == value:
                combo.setCurrentIndex(i)
                return
        combo.setCurrentIndex(0)

    @staticmethod
    def _set_form_label(layout: QFormLayout, field: QWidget, text: str) -> None:
        """Update the label for a field in a QFormLayout."""
        label = layout.labelForField(field)
        if label and hasattr(label, "setText"):
            label.setText(text)
