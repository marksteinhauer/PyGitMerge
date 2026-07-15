# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""External tools settings page: diff tool, merge tool, external editor."""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QVBoxLayout,
)

from pygitmerge.ui.settings.settings_page import SettingsPage

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QWidget


class ExternalToolsSettingsPage(SettingsPage):
    """Diff tool, merge tool, and external editor settings."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        from pygitmerge.utils.external_tools import (
            KNOWN_DIFF_TOOLS,
            KNOWN_MERGE_TOOLS,
            detect_available_diff_tools,
            detect_available_merge_tools,
        )

        layout = QVBoxLayout(self)

        available_diff = detect_available_diff_tools()
        available_merge = detect_available_merge_tools()

        # Diff Tool
        diff_group = QGroupBox(self.tr("Diff Tool"))
        diff_layout = QFormLayout(diff_group)

        self.diff_tool_combo = QComboBox()
        self.diff_tool_combo.addItem(self.tr("(None)"), "")
        for name in KNOWN_DIFF_TOOLS:
            suffix = " \u2713" if name in available_diff else ""
            self.diff_tool_combo.addItem(f"{name}{suffix}", name)
        self.diff_tool_combo.currentIndexChanged.connect(self._on_diff_tool_changed)
        diff_layout.addRow(self.tr("Tool:"), self.diff_tool_combo)

        self.diff_tool_status = QLabel()
        self.diff_tool_status.setObjectName("settingsHint")
        self.diff_tool_status.setWordWrap(True)
        diff_layout.addRow("", self.diff_tool_status)
        diff_group.setEnabled(False)
        diff_group.setToolTip(self.tr("Not yet integrated — planned for a future release"))
        layout.addWidget(diff_group)

        # Merge Tool
        merge_group = QGroupBox(self.tr("Merge Tool"))
        merge_layout = QFormLayout(merge_group)

        self.merge_tool_combo = QComboBox()
        self.merge_tool_combo.addItem(self.tr("(None)"), "")
        for name in KNOWN_MERGE_TOOLS:
            suffix = " \u2713" if name in available_merge else ""
            self.merge_tool_combo.addItem(f"{name}{suffix}", name)
        self.merge_tool_combo.currentIndexChanged.connect(self._on_merge_tool_changed)
        merge_layout.addRow(self.tr("Tool:"), self.merge_tool_combo)

        self.merge_tool_status = QLabel()
        self.merge_tool_status.setObjectName("settingsHint")
        self.merge_tool_status.setWordWrap(True)
        merge_layout.addRow("", self.merge_tool_status)
        merge_group.setEnabled(False)
        merge_group.setToolTip(self.tr("Not yet integrated — planned for a future release"))
        layout.addWidget(merge_group)

        # External Editor
        editor_group = QGroupBox(self.tr("External Editor"))
        editor_layout = QFormLayout(editor_group)

        self.external_editor_edit = QLineEdit()
        self.external_editor_edit.setPlaceholderText(self.tr("e.g. code, vim, nano, gedit"))
        self.external_editor_edit.setToolTip(
            self.tr("Command to launch your preferred text editor")
        )
        editor_layout.addRow(self.tr("Editor Command:"), self.external_editor_edit)

        editor_hint = QLabel(
            self.tr("Used for opening files in an external editor. Leave empty to disable.")
        )
        editor_hint.setObjectName("settingsHint")
        editor_hint.setWordWrap(True)
        editor_layout.addRow("", editor_hint)
        layout.addWidget(editor_group)

        layout.addStretch()

    def _on_diff_tool_changed(self, _index: int) -> None:
        tool = self.diff_tool_combo.currentData()
        if tool:
            path = shutil.which(tool)
            if path:
                self.diff_tool_status.setText(self.tr("Available: {path}").format(path=path))
            else:
                self.diff_tool_status.setText(
                    self.tr("Not found on system. Install {tool} or check your PATH.").format(
                        tool=tool
                    )
                )
        else:
            self.diff_tool_status.setText("")

    def _on_merge_tool_changed(self, _index: int) -> None:
        tool = self.merge_tool_combo.currentData()
        if tool:
            path = shutil.which(tool)
            if path:
                self.merge_tool_status.setText(self.tr("Available: {path}").format(path=path))
            else:
                self.merge_tool_status.setText(
                    self.tr("Not found on system. Install {tool} or check your PATH.").format(
                        tool=tool
                    )
                )
        else:
            self.merge_tool_status.setText("")

    def load_settings(self, settings: QSettings) -> None:
        from pygitmerge.utils.external_tools import (
            get_external_diff_tool,
            get_external_editor,
            get_external_merge_tool,
        )

        self._select_combo_by_data(self.diff_tool_combo, get_external_diff_tool() or "")
        self._on_diff_tool_changed(self.diff_tool_combo.currentIndex())

        self._select_combo_by_data(self.merge_tool_combo, get_external_merge_tool() or "")
        self._on_merge_tool_changed(self.merge_tool_combo.currentIndex())

        self.external_editor_edit.setText(get_external_editor() or "")

    def save_settings(self, settings: QSettings) -> None:
        from pygitmerge.utils.external_tools import (
            set_external_diff_tool,
            set_external_editor,
            set_external_merge_tool,
        )

        diff_tool = self.diff_tool_combo.currentData()
        set_external_diff_tool(diff_tool if diff_tool else None)

        merge_tool = self.merge_tool_combo.currentData()
        set_external_merge_tool(merge_tool if merge_tool else None)

        editor = self.external_editor_edit.text().strip()
        set_external_editor(editor if editor else None)

    def restore_defaults(self) -> None:
        self.diff_tool_combo.setCurrentIndex(0)
        self.merge_tool_combo.setCurrentIndex(0)
        self.external_editor_edit.clear()

    def update_changed_markers(self) -> None:
        groups = self.findChildren(QGroupBox)
        if len(groups) >= 3:
            diff_layout = groups[0].layout()
            self._mark_label_for_field(
                diff_layout,
                self.diff_tool_combo,
                self.diff_tool_combo.currentIndex() != 0,
            )
            merge_layout = groups[1].layout()
            self._mark_label_for_field(
                merge_layout,
                self.merge_tool_combo,
                self.merge_tool_combo.currentIndex() != 0,
            )

    def retranslate_ui(self) -> None:
        groups = self.findChildren(QGroupBox)
        group_titles = [
            self.tr("Diff Tool"),
            self.tr("Merge Tool"),
            self.tr("External Editor"),
        ]
        for group, title in zip(groups, group_titles, strict=True):
            group.setTitle(title)

        if self.diff_tool_combo.itemData(0) == "":
            self.diff_tool_combo.setItemText(0, self.tr("(None)"))
        if self.merge_tool_combo.itemData(0) == "":
            self.merge_tool_combo.setItemText(0, self.tr("(None)"))

        diff_layout = groups[0].layout()
        self._set_form_label(diff_layout, self.diff_tool_combo, self.tr("Tool:"))
        merge_layout = groups[1].layout()
        self._set_form_label(merge_layout, self.merge_tool_combo, self.tr("Tool:"))

        self.external_editor_edit.setPlaceholderText(self.tr("e.g. code, vim, nano, gedit"))
        self.external_editor_edit.setToolTip(
            self.tr("Command to launch your preferred text editor")
        )
        editor_layout = groups[2].layout()
        self._set_form_label(editor_layout, self.external_editor_edit, self.tr("Editor Command:"))

        self._on_diff_tool_changed(self.diff_tool_combo.currentIndex())
        self._on_merge_tool_changed(self.merge_tool_combo.currentIndex())
