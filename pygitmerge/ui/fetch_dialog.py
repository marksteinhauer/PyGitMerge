# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Fetch dialog for PyGitMerge.

Allows the user to choose between fetching from origin or all remotes,
and optionally prune stale remote-tracking branches.
"""

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QVBoxLayout,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog


class FetchDialog(BaseDialog):
    """
    Dialog for configuring fetch operation.

    Features:
    - Choice between fetching from origin or all remotes
    - Prune option to remove stale remote-tracking branches
    - Shows number of configured remotes
    """

    def __init__(self, git_wrapper: GitWrapper, parent=None):
        """
        Initialize fetch dialog.

        Args:
            git_wrapper: GitWrapper instance for the repository
            parent: Parent widget
        """
        self._git = git_wrapper
        self._remotes = self._git.list_remotes()
        self._remote_count = len(self._remotes)

        super().__init__(parent, remote_count=self._remote_count)
        self.setModal(True)

        self.setWindowTitle(self.tr("Fetch from Remote"))
        self.setMinimumWidth(400)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)

        remote_names = [r.name for r in self._remotes]
        # Sentinel userData for the "all remotes" combo entry.
        self._ALL_REMOTES = object()

        # Remote selection — a combo box listing each remote individually plus
        # an "all remotes" option. Previously the dialog never returned which
        # remote was chosen, so it always fetched "origin" regardless (BUG-F1).
        if self._remote_count > 1:
            remote_group = QGroupBox(self.tr("Remote"))
            remote_layout = QFormLayout(remote_group)

            self._remote_combo = QComboBox()
            for name in remote_names:
                self._remote_combo.addItem(name, userData=name)
            self._remote_combo.addItem(
                self.tr("All remotes ({count})").format(count=self._remote_count),
                userData=self._ALL_REMOTES,
            )
            # Default to origin when present, else the first remote.
            default_index = remote_names.index("origin") if "origin" in remote_names else 0
            self._remote_combo.setCurrentIndex(default_index)

            remote_layout.addRow(self.tr("Fetch from:"), self._remote_combo)
            layout.addWidget(remote_group)
        else:
            # Single remote — no choice needed, but still fetch THAT remote.
            self._remote_combo = None
            self._single_remote = remote_names[0] if remote_names else "origin"
            info_label = QLabel(
                self.tr("Fetching from {name}").format(name=self._single_remote)
            )
            info_label.setProperty("class", "text-secondary")
            layout.addWidget(info_label)

        # Options
        options_group = QGroupBox(self.tr("Options"))
        options_layout = QVBoxLayout(options_group)

        self._prune_check = QCheckBox(self.tr("Remove stale remote-tracking branches (--prune)"))
        self._prune_check.setToolTip(
            self.tr(
                "Removes local references to remote branches\n"
                "that no longer exist on the remote server."
            )
        )
        options_layout.addWidget(self._prune_check)

        layout.addWidget(options_group)

        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        fetch_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        fetch_button.setText(self.tr("Fetch"))

        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout.addWidget(button_box)

    def get_fetch_settings(self) -> dict:
        """
        Get the selected fetch settings.

        Returns:
            Dictionary with keys:
            - ``fetch_all``: True if all remotes should be fetched.
            - ``remote_name``: the specific remote to fetch (None when
              ``fetch_all`` is True).
            - ``prune``: whether to prune stale remote-tracking branches.
        """
        if self._remote_combo is not None:
            data = self._remote_combo.currentData()
            if data is self._ALL_REMOTES:
                return {"fetch_all": True, "remote_name": None, "prune": self._prune_check.isChecked()}
            return {"fetch_all": False, "remote_name": data, "prune": self._prune_check.isChecked()}

        # Single-remote case.
        return {
            "fetch_all": False,
            "remote_name": self._single_remote,
            "prune": self._prune_check.isChecked(),
        }
