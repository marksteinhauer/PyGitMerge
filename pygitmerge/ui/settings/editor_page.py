# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Editor settings page: font, code editor, merge editor, performance."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QCheckBox,
    QFontComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)

from pygitmerge.ui.settings.settings_page import SettingsPage

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QWidget


class EditorSettingsPage(SettingsPage):
    """Code editor, merge editor, and performance settings."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # Code Editor
        editor_group = QGroupBox(self.tr("Code Editor"))
        editor_layout = QFormLayout(editor_group)

        self.font_combo = QFontComboBox()
        self.font_combo.setFontFilters(QFontComboBox.FontFilter.MonospacedFonts)
        editor_layout.addRow(self.tr("Font:"), self.font_combo)

        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(6, 72)
        self.font_size_spin.setValue(10)
        self.font_size_spin.setSuffix(" pt")
        editor_layout.addRow(self.tr("Font Size:"), self.font_size_spin)

        self.tab_width_spin = QSpinBox()
        self.tab_width_spin.setRange(2, 8)
        self.tab_width_spin.setValue(4)
        self.tab_width_spin.setSuffix(self.tr(" spaces"))
        editor_layout.addRow(self.tr("Tab Width:"), self.tab_width_spin)

        self.show_line_numbers_check = QCheckBox(self.tr("Show line numbers"))
        self.show_line_numbers_check.setChecked(True)
        editor_layout.addRow("", self.show_line_numbers_check)

        self.syntax_highlighting_check = QCheckBox(self.tr("Syntax highlighting"))
        self.syntax_highlighting_check.setChecked(True)
        editor_layout.addRow("", self.syntax_highlighting_check)

        self.show_whitespace_check = QCheckBox(self.tr("Show whitespace characters"))
        editor_layout.addRow("", self.show_whitespace_check)

        self.auto_indent_check = QCheckBox(self.tr("Auto-indent"))
        self.auto_indent_check.setChecked(True)
        editor_layout.addRow("", self.auto_indent_check)

        layout.addWidget(editor_group)

        # Merge Editor
        merge_group = QGroupBox(self.tr("Merge Editor"))
        merge_layout = QVBoxLayout(merge_group)

        self.word_diff_check = QCheckBox(self.tr("Show word-level differences"))
        self.word_diff_check.setToolTip(
            self.tr("Highlight changes at the word level within modified lines")
        )
        merge_layout.addWidget(self.word_diff_check)

        self.auto_stage_check = QCheckBox(self.tr("Automatically stage files after saving"))
        self.auto_stage_check.setChecked(True)
        self.auto_stage_check.setToolTip(
            self.tr("Stage resolved files automatically when saving in the merge editor")
        )
        merge_layout.addWidget(self.auto_stage_check)

        layout.addWidget(merge_group)

        # Performance
        perf_group = QGroupBox(self.tr("Performance"))
        perf_layout = QFormLayout(perf_group)

        self.diff_cache_spinbox = QSpinBox()
        self.diff_cache_spinbox.setRange(10, 1000)
        self.diff_cache_spinbox.setValue(100)
        self.diff_cache_spinbox.setSuffix(self.tr(" entries"))
        self.diff_cache_spinbox.setToolTip(
            self.tr(
                "Maximum number of diff results to cache.\n"
                "Higher values use more memory but improve performance\n"
                "when viewing the same files repeatedly."
            )
        )
        perf_layout.addRow(self.tr("Diff Cache Size:"), self.diff_cache_spinbox)

        perf_hint = QLabel(
            self.tr("Increase for large projects. Default: 100. Changes apply after restart.")
        )
        perf_hint.setObjectName("settingsHint")
        perf_hint.setWordWrap(True)
        perf_layout.addRow("", perf_hint)
        layout.addWidget(perf_group)

        layout.addStretch()

    def load_settings(self, settings: QSettings) -> None:
        from pygitmerge.utils.editor_settings import get_editor_settings

        es = get_editor_settings()
        self.font_combo.setCurrentFont(QFont(es.get_font_family()))
        self.font_size_spin.setValue(es.get_font_size())
        self.tab_width_spin.setValue(es.get_tab_width())
        self.show_line_numbers_check.setChecked(es.get_show_line_numbers())
        self.syntax_highlighting_check.setChecked(es.get_syntax_highlighting())
        self.show_whitespace_check.setChecked(es.get_show_whitespace())
        self.auto_indent_check.setChecked(es.get_auto_indent())

        self.word_diff_check.setChecked(
            settings.value("MergeEditor/ShowWordDiff", False, type=bool)
        )
        self.auto_stage_check.setChecked(
            settings.value("MergeEditor/StageAfterSave", True, type=bool)
        )

        self.diff_cache_spinbox.setValue(settings.value("cache/diff_max_items", 100, type=int))

    def save_settings(self, settings: QSettings) -> None:
        from pygitmerge.utils.editor_settings import get_editor_settings

        es = get_editor_settings()
        es.set_font_family(self.font_combo.currentFont().family())
        es.set_font_size(self.font_size_spin.value())
        es.set_tab_width(self.tab_width_spin.value())
        es.set_show_line_numbers(self.show_line_numbers_check.isChecked())
        es.set_syntax_highlighting(self.syntax_highlighting_check.isChecked())
        es.set_show_whitespace(self.show_whitespace_check.isChecked())
        es.set_auto_indent(self.auto_indent_check.isChecked())

        settings.setValue("MergeEditor/ShowWordDiff", self.word_diff_check.isChecked())
        settings.setValue("MergeEditor/StageAfterSave", self.auto_stage_check.isChecked())

        settings.setValue("cache/diff_max_items", self.diff_cache_spinbox.value())

    def restore_defaults(self) -> None:
        from pygitmerge.utils.editor_settings import (
            DEFAULT_AUTO_INDENT,
            DEFAULT_FONT_FAMILY,
            DEFAULT_FONT_SIZE,
            DEFAULT_SHOW_LINE_NUMBERS,
            DEFAULT_SHOW_WHITESPACE,
            DEFAULT_SYNTAX_HIGHLIGHTING,
            DEFAULT_TAB_WIDTH,
        )

        self.font_combo.setCurrentFont(QFont(DEFAULT_FONT_FAMILY))
        self.font_size_spin.setValue(DEFAULT_FONT_SIZE)
        self.tab_width_spin.setValue(DEFAULT_TAB_WIDTH)
        self.show_line_numbers_check.setChecked(DEFAULT_SHOW_LINE_NUMBERS)
        self.syntax_highlighting_check.setChecked(DEFAULT_SYNTAX_HIGHLIGHTING)
        self.show_whitespace_check.setChecked(DEFAULT_SHOW_WHITESPACE)
        self.auto_indent_check.setChecked(DEFAULT_AUTO_INDENT)
        self.word_diff_check.setChecked(False)
        self.auto_stage_check.setChecked(True)
        self.diff_cache_spinbox.setValue(100)

    def update_changed_markers(self) -> None:
        from pygitmerge.utils.editor_settings import (
            DEFAULT_AUTO_INDENT,
            DEFAULT_FONT_FAMILY,
            DEFAULT_FONT_SIZE,
            DEFAULT_SHOW_LINE_NUMBERS,
            DEFAULT_SHOW_WHITESPACE,
            DEFAULT_SYNTAX_HIGHLIGHTING,
            DEFAULT_TAB_WIDTH,
        )

        groups = self.findChildren(QGroupBox)
        editor_layout = groups[0].layout()
        self._mark_label_for_field(
            editor_layout,
            self.font_combo,
            self.font_combo.currentFont().family() != DEFAULT_FONT_FAMILY,
        )
        self._mark_label_for_field(
            editor_layout,
            self.font_size_spin,
            self.font_size_spin.value() != DEFAULT_FONT_SIZE,
        )
        self._mark_label_for_field(
            editor_layout,
            self.tab_width_spin,
            self.tab_width_spin.value() != DEFAULT_TAB_WIDTH,
        )
        self._mark_checkbox_changed(
            self.show_line_numbers_check,
            self.show_line_numbers_check.isChecked() != DEFAULT_SHOW_LINE_NUMBERS,
        )
        self._mark_checkbox_changed(
            self.syntax_highlighting_check,
            self.syntax_highlighting_check.isChecked() != DEFAULT_SYNTAX_HIGHLIGHTING,
        )
        self._mark_checkbox_changed(
            self.show_whitespace_check,
            self.show_whitespace_check.isChecked() != DEFAULT_SHOW_WHITESPACE,
        )
        self._mark_checkbox_changed(
            self.auto_indent_check,
            self.auto_indent_check.isChecked() != DEFAULT_AUTO_INDENT,
        )
        self._mark_checkbox_changed(self.word_diff_check, self.word_diff_check.isChecked())
        self._mark_checkbox_changed(self.auto_stage_check, not self.auto_stage_check.isChecked())
        perf_layout = groups[2].layout()
        self._mark_label_for_field(
            perf_layout,
            self.diff_cache_spinbox,
            self.diff_cache_spinbox.value() != 100,
        )

    def retranslate_ui(self) -> None:
        groups = self.findChildren(QGroupBox)
        groups[0].setTitle(self.tr("Code Editor"))
        groups[1].setTitle(self.tr("Merge Editor"))
        groups[2].setTitle(self.tr("Performance"))

        editor_layout = groups[0].layout()
        self._set_form_label(editor_layout, self.font_combo, self.tr("Font:"))
        self._set_form_label(editor_layout, self.font_size_spin, self.tr("Font Size:"))
        self._set_form_label(editor_layout, self.tab_width_spin, self.tr("Tab Width:"))
        self.tab_width_spin.setSuffix(self.tr(" spaces"))

        self.show_line_numbers_check.setText(self.tr("Show line numbers"))
        self.syntax_highlighting_check.setText(self.tr("Syntax highlighting"))
        self.show_whitespace_check.setText(self.tr("Show whitespace characters"))
        self.auto_indent_check.setText(self.tr("Auto-indent"))

        self.word_diff_check.setText(self.tr("Show word-level differences"))
        self.word_diff_check.setToolTip(
            self.tr("Highlight changes at the word level within modified lines")
        )
        self.auto_stage_check.setText(self.tr("Automatically stage files after saving"))
        self.auto_stage_check.setToolTip(
            self.tr("Stage resolved files automatically when saving in the merge editor")
        )

        perf_layout = groups[2].layout()
        self._set_form_label(perf_layout, self.diff_cache_spinbox, self.tr("Diff Cache Size:"))
        self.diff_cache_spinbox.setSuffix(self.tr(" entries"))
