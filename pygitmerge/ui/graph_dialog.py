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
Graph visualization dialog for PyGitMerge.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.graph_view_native import CommitGraphWidget


class GraphDialog(BaseDialog):
    """
    Dialog for displaying Git commit graph visualization.

    Signals:
        commit_selected(str): Emitted when a commit is selected (SHA)
        commit_double_clicked(str): Emitted when a commit is double-clicked (SHA)
        commit_right_clicked(str): Emitted when a commit is right-clicked (SHA)
    """

    commit_selected = pyqtSignal(str)
    commit_double_clicked = pyqtSignal(str)
    commit_right_clicked = pyqtSignal(str)

    def __init__(self, parent=None):
        """
        Initialize graph dialog.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.setWindowTitle(self.tr("Commit Graph"))
        self.setMinimumSize(900, 600)
        self.resize(1100, 700)

        # Make it a normal window (not modal by default)
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowCloseButtonHint
            | Qt.WindowType.WindowMinMaxButtonsHint
        )

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(10, 5, 10, 5)

        title = QLabel(self.tr("Commit Graph Visualization"))
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Close button
        close_btn = QPushButton(self.tr("Close"))
        close_btn.setDefault(False)
        close_btn.setAutoDefault(False)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)

        layout.addLayout(header_layout)

        # Native Graph Widget (includes filters, export, zoom, pan - all built-in)
        self._graph_widget = CommitGraphWidget()
        self._graph_widget.commitSelected.connect(self._on_commit_selected)
        self._graph_widget.commitDoubleClicked.connect(self._on_commit_double_clicked)
        self._graph_widget.commitRightClicked.connect(self._on_commit_right_clicked)
        layout.addWidget(self._graph_widget)

    def _on_commit_selected(self, sha: str) -> None:
        """Handle commit selection in graph."""
        self.commit_selected.emit(sha)

    def _on_commit_double_clicked(self, sha: str) -> None:
        """Handle commit double-click in graph."""
        self.commit_double_clicked.emit(sha)

    def _on_commit_right_clicked(self, sha: str) -> None:
        """Handle commit right-click in graph."""
        self.commit_right_clicked.emit(sha)

    def set_commits(self, commits, branch_heads=None) -> None:
        """
        Set commits to display in the graph.

        Args:
            commits: List of Commit objects
            branch_heads: Optional dict mapping commit SHA to list of branch names
        """
        if branch_heads:
            self._graph_widget.set_branches(branch_heads)
        self._graph_widget.set_commits(commits)

    def clear(self) -> None:
        """Clear the graph display."""
        self._graph_widget.clear()

    def select_commit(self, sha: str) -> None:
        """
        Select a commit in the graph.

        Args:
            sha: Commit SHA to select
        """
        self._graph_widget.select_commit(sha)
