# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Advanced search dialog for combined file and content search."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from PyQt6.QtCore import QDate, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QDateEdit,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog


@dataclass
class AdvancedSearchOptions:
    """Options for advanced search."""

    # Filename filter
    filename_pattern: str = ""
    filename_enabled: bool = False

    # Content search
    content_query: str = ""
    content_enabled: bool = False
    content_is_regex: bool = False
    content_case_sensitive: bool = False

    # Include/Exclude patterns
    include_patterns: list[str] | None = None
    exclude_patterns: list[str] | None = None

    # Date filters
    modified_after: date | None = None
    modified_before: date | None = None

    # Size limit
    max_file_size_mb: int = 1  # Default 1 MB


class AdvancedSearchDialog(BaseDialog):
    """
    Dialog for advanced file search options.

    Features:
    - Combined filename and content search
    - Include/Exclude patterns
    - Date range filters
    - Configurable file size limit
    """

    search_requested = pyqtSignal(AdvancedSearchOptions)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Advanced Search"))
        self.setMinimumWidth(500)
        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        layout = QVBoxLayout(self)

        # Filename section
        filename_group = QGroupBox(self.tr("Filename Filter"))
        filename_layout = QFormLayout(filename_group)

        self._filename_enabled = QCheckBox(self.tr("Filter by filename"))
        self._filename_enabled.stateChanged.connect(self._on_filename_enabled_changed)
        filename_layout.addRow(self._filename_enabled)

        self._filename_pattern = QLineEdit()
        self._filename_pattern.setPlaceholderText(self.tr("e.g., *.py, *test*.py, src/**/*.json"))
        self._filename_pattern.setEnabled(False)
        filename_layout.addRow(self.tr("Pattern:"), self._filename_pattern)

        layout.addWidget(filename_group)

        # Content section
        content_group = QGroupBox(self.tr("Content Search"))
        content_layout = QFormLayout(content_group)

        self._content_enabled = QCheckBox(self.tr("Search in file contents"))
        self._content_enabled.stateChanged.connect(self._on_content_enabled_changed)
        content_layout.addRow(self._content_enabled)

        self._content_query = QLineEdit()
        self._content_query.setPlaceholderText(self.tr("e.g., TODO, class Foo, _BW_"))
        self._content_query.setEnabled(False)
        content_layout.addRow(self.tr("Search text:"), self._content_query)

        options_widget = QWidget()
        options_layout = QHBoxLayout(options_widget)
        options_layout.setContentsMargins(0, 0, 0, 0)

        self._content_regex = QCheckBox(self.tr("Regex"))
        self._content_regex.setEnabled(False)
        options_layout.addWidget(self._content_regex)

        self._content_case_sensitive = QCheckBox(self.tr("Case sensitive"))
        self._content_case_sensitive.setEnabled(False)
        options_layout.addWidget(self._content_case_sensitive)

        options_layout.addStretch()
        content_layout.addRow(self.tr("Options:"), options_widget)

        layout.addWidget(content_group)

        # Include/Exclude patterns
        patterns_group = QGroupBox(self.tr("Include/Exclude"))
        patterns_layout = QFormLayout(patterns_group)

        self._include_patterns = QLineEdit()
        self._include_patterns.setPlaceholderText(self.tr("e.g., *.py, *.js (comma separated)"))
        patterns_layout.addRow(self.tr("Include only:"), self._include_patterns)

        self._exclude_patterns = QLineEdit()
        self._exclude_patterns.setPlaceholderText(
            self.tr("e.g., *test*, node_modules/** (comma separated)")
        )
        patterns_layout.addRow(self.tr("Exclude:"), self._exclude_patterns)

        layout.addWidget(patterns_group)

        # Date filters
        date_group = QGroupBox(self.tr("Date Filters"))
        date_layout = QFormLayout(date_group)

        date_row = QWidget()
        date_row_layout = QHBoxLayout(date_row)
        date_row_layout.setContentsMargins(0, 0, 0, 0)

        self._modified_after_enabled = QCheckBox(self.tr("Modified after:"))
        self._modified_after_enabled.stateChanged.connect(self._on_modified_after_enabled_changed)
        date_row_layout.addWidget(self._modified_after_enabled)

        self._modified_after = QDateEdit()
        self._modified_after.setCalendarPopup(True)
        self._modified_after.setDate(QDate.currentDate().addMonths(-1))
        self._modified_after.setEnabled(False)
        date_row_layout.addWidget(self._modified_after)

        date_row_layout.addSpacing(20)

        self._modified_before_enabled = QCheckBox(self.tr("Modified before:"))
        self._modified_before_enabled.stateChanged.connect(self._on_modified_before_enabled_changed)
        date_row_layout.addWidget(self._modified_before_enabled)

        self._modified_before = QDateEdit()
        self._modified_before.setCalendarPopup(True)
        self._modified_before.setDate(QDate.currentDate())
        self._modified_before.setEnabled(False)
        date_row_layout.addWidget(self._modified_before)

        date_row_layout.addStretch()
        date_layout.addRow(date_row)

        layout.addWidget(date_group)

        # Size limit
        size_group = QGroupBox(self.tr("File Size"))
        size_layout = QFormLayout(size_group)

        size_row = QWidget()
        size_row_layout = QHBoxLayout(size_row)
        size_row_layout.setContentsMargins(0, 0, 0, 0)

        self._max_file_size = QSpinBox()
        self._max_file_size.setRange(1, 100)
        self._max_file_size.setValue(1)
        self._max_file_size.setSuffix(" MB")
        size_row_layout.addWidget(self._max_file_size)

        size_row_layout.addWidget(QLabel(self.tr("(Files larger than this will be skipped)")))
        size_row_layout.addStretch()

        size_layout.addRow(self.tr("Maximum file size:"), size_row)
        layout.addWidget(size_group)

        layout.addStretch()

        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._on_search)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def _on_filename_enabled_changed(self, state: int):
        """Handle filename filter checkbox change."""
        enabled = bool(state)
        self._filename_pattern.setEnabled(enabled)

    def _on_content_enabled_changed(self, state: int):
        """Handle content search checkbox change."""
        enabled = bool(state)
        self._content_query.setEnabled(enabled)
        self._content_regex.setEnabled(enabled)
        self._content_case_sensitive.setEnabled(enabled)

    def _on_modified_after_enabled_changed(self, state: int):
        """Handle modified after checkbox change."""
        self._modified_after.setEnabled(bool(state))

    def _on_modified_before_enabled_changed(self, state: int):
        """Handle modified before checkbox change."""
        self._modified_before.setEnabled(bool(state))

    def _on_search(self):
        """Emit search options and accept dialog."""
        options = self.get_options()
        self.search_requested.emit(options)
        self.accept()

    def get_options(self) -> AdvancedSearchOptions:
        """Get current search options."""
        # Parse include patterns
        include_text = self._include_patterns.text().strip()
        include_patterns = (
            [p.strip() for p in include_text.split(",") if p.strip()] if include_text else None
        )

        # Parse exclude patterns
        exclude_text = self._exclude_patterns.text().strip()
        exclude_patterns = (
            [p.strip() for p in exclude_text.split(",") if p.strip()] if exclude_text else None
        )

        # Parse dates
        modified_after = None
        if self._modified_after_enabled.isChecked():
            qdate = self._modified_after.date()
            modified_after = date(qdate.year(), qdate.month(), qdate.day())

        modified_before = None
        if self._modified_before_enabled.isChecked():
            qdate = self._modified_before.date()
            modified_before = date(qdate.year(), qdate.month(), qdate.day())

        return AdvancedSearchOptions(
            filename_pattern=self._filename_pattern.text().strip(),
            filename_enabled=self._filename_enabled.isChecked(),
            content_query=self._content_query.text().strip(),
            content_enabled=self._content_enabled.isChecked(),
            content_is_regex=self._content_regex.isChecked(),
            content_case_sensitive=self._content_case_sensitive.isChecked(),
            include_patterns=include_patterns,
            exclude_patterns=exclude_patterns,
            modified_after=modified_after,
            modified_before=modified_before,
            max_file_size_mb=self._max_file_size.value(),
        )

    def set_options(self, options: AdvancedSearchOptions):
        """Set dialog options from existing options."""
        self._filename_enabled.setChecked(options.filename_enabled)
        self._filename_pattern.setText(options.filename_pattern)

        self._content_enabled.setChecked(options.content_enabled)
        self._content_query.setText(options.content_query)
        self._content_regex.setChecked(options.content_is_regex)
        self._content_case_sensitive.setChecked(options.content_case_sensitive)

        if options.include_patterns:
            self._include_patterns.setText(", ".join(options.include_patterns))
        if options.exclude_patterns:
            self._exclude_patterns.setText(", ".join(options.exclude_patterns))

        if options.modified_after:
            self._modified_after_enabled.setChecked(True)
            self._modified_after.setDate(
                QDate(
                    options.modified_after.year,
                    options.modified_after.month,
                    options.modified_after.day,
                )
            )

        if options.modified_before:
            self._modified_before_enabled.setChecked(True)
            self._modified_before.setDate(
                QDate(
                    options.modified_before.year,
                    options.modified_before.month,
                    options.modified_before.day,
                )
            )

        self._max_file_size.setValue(options.max_file_size_mb)
