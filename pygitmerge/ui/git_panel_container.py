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
Git Panel Container with tabs for Git Commands and Git Shell.

Provides a tabbed interface containing:
- Tab 1: Git Commands Panel (existing command log)
- Tab 2: Git Shell (new integrated shell)
"""

from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from pygitmerge.ui.console.console_widget import ConsoleWidget
from pygitmerge.ui.git_command_panel import CommandData, GitCommandPanel


class GitPanelContainer(QWidget):
    """
    Container with tabs for Git Commands Panel and Git Shell.

    This widget acts as a drop-in replacement for GitCommandPanel,
    but internally provides tabs for switching between command log
    and interactive shell.
    """

    # Signal emitted when panel visibility changes
    visibility_changed = pyqtSignal(bool)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self.setObjectName("gitPanelContainer")
        self.setMinimumHeight(80)

        # Create components
        self.command_panel = GitCommandPanel(self)
        self.console = ConsoleWidget(self)

        # Forward visibility signal from command panel
        self.command_panel.visibility_changed.connect(self.visibility_changed)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup the UI with tabs."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Tab widget
        self._tabs = QTabWidget()
        self._tabs.setObjectName("gitPanelTabs")
        self._tabs.setDocumentMode(True)

        # Add tabs
        self._tabs.addTab(self.command_panel, self.tr("Git Commands"))
        self._tabs.addTab(self.console, self.tr("Shell"))

        layout.addWidget(self._tabs)

    def set_repository(self, repo_path: Path | None) -> None:
        """
        Set the current repository path.

        Updates the console widget with the new repository.
        """
        self.console.set_repository_path(repo_path)

    def add_command(self, data: CommandData) -> None:
        """Add a command to the Git Commands Panel."""
        self.command_panel.add_command(data)

    def clear_commands(self) -> None:
        """Clear all commands from the command panel."""
        self.command_panel.clear_commands()

    def set_max_entries(self, max_entries: int) -> None:
        """Set the maximum number of command entries to keep."""
        self.command_panel.set_max_entries(max_entries)

    def showEvent(self, event) -> None:
        """Handle show event."""
        super().showEvent(event)
        self.visibility_changed.emit(True)

    def hideEvent(self, event) -> None:
        """Handle hide event."""
        super().hideEvent(event)
        self.visibility_changed.emit(False)
