# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Dialog for confirming file import with conflict resolution.

Shows a categorized list of files that will be copied and lets the user
decide how to handle conflicts (existing and identical files).
"""

from __future__ import annotations

import logging
from enum import Enum, auto
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

from pygitmerge.core.file_import import ImportFileEntry
from pygitmerge.ui.base_dialog import BaseDialog

logger = logging.getLogger(__name__)


class ConflictResolution(Enum):
    """How to resolve file conflicts during import."""

    OVERWRITE_ALL = auto()
    SKIP_ALL = auto()
    SKIP_IDENTICAL = auto()
    CANCELLED = auto()


class DropImportConfirmationDialog(BaseDialog):
    """Dialog for confirming a drag-and-drop file import.

    Categorizes files into:
    - New files (no conflict)
    - Files that differ (real conflicts)
    - Identical files (only timestamp/line-ending differences)
    """

    def __init__(
        self,
        files: list[ImportFileEntry],
        target_dir: Path,
        parent=None,
    ):
        self._files = files
        self._target_dir = target_dir
        self._resolution = ConflictResolution.CANCELLED

        self._new_files = [f for f in files if not f.exists_at_dest and not f.is_dir]
        self._identical_files = [f for f in files if f.exists_at_dest and f.is_identical]
        self._conflict_files = [
            f for f in files if f.exists_at_dest and not f.is_identical and not f.is_dir
        ]

        super().__init__(
            parent,
            file_count=len(self._new_files)
            + len(self._conflict_files)
            + len(self._identical_files),
            conflicts=len(self._conflict_files),
            identical=len(self._identical_files),
        )
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Build the dialog UI."""
        self.setWindowTitle(self.tr("Import Files"))
        self.resize(650, 500)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self._add_header(layout)
        self._add_file_list(layout)
        self._add_buttons(layout)

    def _add_header(self, layout: QVBoxLayout) -> None:
        """Add summary header label."""
        file_count = len(self._new_files) + len(self._conflict_files) + len(self._identical_files)
        target_text = (
            str(self._target_dir) if str(self._target_dir) != "." else self.tr("repository root")
        )
        header = QLabel(
            self.tr("Importing {count} file(s) into '{target}'").format(
                count=file_count,
                target=target_text,
            )
        )
        header.setWordWrap(True)
        header.setStyleSheet("font-weight: bold;")
        layout.addWidget(header)

    def _add_file_list(self, layout: QVBoxLayout) -> None:
        """Add categorized file list widget."""
        self._file_list = QListWidget()
        self._file_list.setSelectionMode(QListWidget.SelectionMode.NoSelection)

        if self._new_files:
            self._add_section(
                self.tr("New files ({count}):").format(count=len(self._new_files)),
                self._new_files,
                QColor("#2e7d32"),
                "+",
            )

        if self._conflict_files:
            if self._new_files:
                self._file_list.addItem("")
            self._add_section(
                self.tr("Files that differ ({count}):").format(count=len(self._conflict_files)),
                self._conflict_files,
                QColor("#e65100"),
                "!",
            )

        if self._identical_files:
            if self._new_files or self._conflict_files:
                self._file_list.addItem("")
            self._add_section(
                self.tr("Identical files ({count}):").format(count=len(self._identical_files)),
                self._identical_files,
                QColor("#1565c0"),
                "=",
            )

        layout.addWidget(self._file_list)

    def _add_section(
        self,
        header_text: str,
        files: list[ImportFileEntry],
        color: QColor,
        prefix: str,
    ) -> None:
        """Add a section header and file entries to the list."""
        header_item = QListWidgetItem(header_text)
        header_item.setForeground(color)
        header_item.setFlags(header_item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
        self._file_list.addItem(header_item)
        for f in files:
            self._file_list.addItem(f"  {prefix} {f.relative_dest}")

    def _add_buttons(self, layout: QVBoxLayout) -> None:
        """Add action buttons based on conflict situation."""
        has_conflicts = bool(self._conflict_files or self._identical_files)
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_btn = QPushButton(self.tr("Cancel"))
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        if not has_conflicts:
            copy_btn = QPushButton(self.tr("Copy"))
            copy_btn.clicked.connect(self._on_overwrite_all)
            copy_btn.setDefault(True)
            button_layout.addWidget(copy_btn)
        else:
            skip_btn = QPushButton(self.tr("Skip Existing"))
            skip_btn.setToolTip(self.tr("Copy only new files, skip all existing files"))
            skip_btn.clicked.connect(self._on_skip_all)
            button_layout.addWidget(skip_btn)

            if self._identical_files and self._conflict_files:
                skip_identical_btn = QPushButton(self.tr("Skip Identical"))
                skip_identical_btn.setToolTip(
                    self.tr(
                        "Copy new files and overwrite files that differ, but skip identical files"
                    )
                )
                skip_identical_btn.clicked.connect(self._on_skip_identical)
                button_layout.addWidget(skip_identical_btn)

            overwrite_btn = QPushButton(self.tr("Overwrite All"))
            overwrite_btn.setToolTip(self.tr("Copy all files, overwriting any existing files"))
            overwrite_btn.clicked.connect(self._on_overwrite_all)
            button_layout.addWidget(overwrite_btn)

        layout.addLayout(button_layout)

    def _on_overwrite_all(self) -> None:
        self._resolution = ConflictResolution.OVERWRITE_ALL
        self.accept()

    def _on_skip_all(self) -> None:
        self._resolution = ConflictResolution.SKIP_ALL
        self.accept()

    def _on_skip_identical(self) -> None:
        self._resolution = ConflictResolution.SKIP_IDENTICAL
        self.accept()

    @property
    def resolution(self) -> ConflictResolution:
        """The user's chosen conflict resolution."""
        return self._resolution

    def get_files_to_copy(self) -> list[ImportFileEntry]:
        """Get list of files that should be copied based on the resolution."""
        if self._resolution == ConflictResolution.CANCELLED:
            return []
        if self._resolution == ConflictResolution.OVERWRITE_ALL:
            return [f for f in self._files if not f.is_dir]
        if self._resolution == ConflictResolution.SKIP_ALL:
            return list(self._new_files)
        if self._resolution == ConflictResolution.SKIP_IDENTICAL:
            return self._new_files + self._conflict_files
        return []
