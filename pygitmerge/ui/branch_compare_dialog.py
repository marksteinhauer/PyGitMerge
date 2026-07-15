# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Branch comparison dialog for comparing two branches."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.repository import BranchComparison
from pygitmerge.ui.base_dialog import BaseDialog


class BranchCompareDialog(BaseDialog):
    """Dialog for comparing two branches."""

    comparison_complete = pyqtSignal(object)  # Emits BranchComparison

    def __init__(self, git_wrapper: GitWrapper, parent: QWidget | None = None):
        """
        Initialize the branch compare dialog.

        Args:
            git_wrapper: GitWrapper instance for the repository
            parent: Optional parent widget
        """
        self._git_wrapper = git_wrapper
        self._comparison: BranchComparison | None = None

        # Initialize base dialog with logging
        super().__init__(parent)

        self._setup_ui()
        self._connect_signals()
        self._load_branches()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Compare Branches"))
        self.setMinimumSize(600, 500)
        self.resize(700, 550)

        layout = QVBoxLayout(self)

        # Branch selection
        selection_group = QGroupBox(self.tr("Select Branches"))
        selection_layout = QFormLayout()

        self._base_combo = QComboBox()
        self._base_combo.setMinimumWidth(200)
        selection_layout.addRow(self.tr("Base branch:"), self._base_combo)

        self._compare_combo = QComboBox()
        self._compare_combo.setMinimumWidth(200)
        selection_layout.addRow(self.tr("Compare branch:"), self._compare_combo)

        selection_group.setLayout(selection_layout)
        layout.addWidget(selection_group)

        # Compare button
        compare_btn_layout = QHBoxLayout()
        compare_btn_layout.addStretch()
        self._compare_btn = QPushButton(self.tr("Compare"))
        self._compare_btn.setDefault(True)
        compare_btn_layout.addWidget(self._compare_btn)
        compare_btn_layout.addStretch()
        layout.addLayout(compare_btn_layout)

        # Results section
        results_group = QGroupBox(self.tr("Comparison Results"))
        results_layout = QVBoxLayout()

        # Summary label
        self._summary_label = QLabel(self.tr("Select branches and click Compare"))
        self._summary_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        results_layout.addWidget(self._summary_label)

        # Status indicators
        self._status_label = QLabel("")
        results_layout.addWidget(self._status_label)

        # Splitter for commit lists
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Commits ahead panel
        ahead_widget = QWidget()
        ahead_layout = QVBoxLayout(ahead_widget)
        ahead_layout.setContentsMargins(0, 0, 0, 0)
        self._ahead_label = QLabel(self.tr("Commits ahead (in compare, not in base):"))
        ahead_layout.addWidget(self._ahead_label)
        self._ahead_list = QListWidget()
        ahead_layout.addWidget(self._ahead_list)
        splitter.addWidget(ahead_widget)

        # Commits behind panel
        behind_widget = QWidget()
        behind_layout = QVBoxLayout(behind_widget)
        behind_layout.setContentsMargins(0, 0, 0, 0)
        self._behind_label = QLabel(self.tr("Commits behind (in base, not in compare):"))
        behind_layout.addWidget(self._behind_label)
        self._behind_list = QListWidget()
        behind_layout.addWidget(self._behind_list)
        splitter.addWidget(behind_widget)

        results_layout.addWidget(splitter, 1)
        results_group.setLayout(results_layout)
        layout.addWidget(results_group, 1)

        # Dialog buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._merge_btn = QPushButton(self.tr("Merge..."))
        self._merge_btn.setEnabled(False)
        button_layout.addWidget(self._merge_btn)

        self._close_btn = QPushButton(self.tr("Close"))
        button_layout.addWidget(self._close_btn)

        layout.addLayout(button_layout)

    def _connect_signals(self) -> None:
        """Connect signal handlers."""
        self._compare_btn.clicked.connect(self._on_compare)
        self._close_btn.clicked.connect(self.close)
        self._merge_btn.clicked.connect(self._on_merge)
        self._base_combo.currentTextChanged.connect(self._on_branch_changed)
        self._compare_combo.currentTextChanged.connect(self._on_branch_changed)

    def _load_branches(self) -> None:
        """Load branches into combo boxes."""
        branches = self._git_wrapper.list_branches(local=True, remote=True)
        head_branch = self._git_wrapper.get_head()
        current_branch = head_branch.name if head_branch else None

        branch_names = [b.name for b in branches]

        self._base_combo.addItems(branch_names)
        self._compare_combo.addItems(branch_names)

        # Set current branch as base by default
        if current_branch and current_branch in branch_names:
            idx = branch_names.index(current_branch)
            self._base_combo.setCurrentIndex(idx)

            # Set a different branch as compare if available
            if len(branch_names) > 1:
                compare_idx = 1 if idx == 0 else 0
                self._compare_combo.setCurrentIndex(compare_idx)

    def _on_branch_changed(self) -> None:
        """Handle branch selection change."""
        # Clear previous results when branches change
        self._summary_label.setText(self.tr("Select branches and click Compare"))
        self._status_label.setText("")
        self._ahead_list.clear()
        self._behind_list.clear()
        self._merge_btn.setEnabled(False)
        self._comparison = None

    def _on_compare(self) -> None:
        """Perform branch comparison."""
        base = self._base_combo.currentText()
        compare = self._compare_combo.currentText()

        if not base or not compare:
            self._summary_label.setText(self.tr("Please select both branches"))
            return

        if base == compare:
            self._summary_label.setText(self.tr("Please select different branches"))
            return

        try:
            self._comparison = self._git_wrapper.compare_branches(base, compare)
            self._display_comparison()
            self.comparison_complete.emit(self._comparison)
        except Exception as e:
            self._summary_label.setText(self.tr("Error: {}").format(e))

    def _display_comparison(self) -> None:
        """Display comparison results."""
        if not self._comparison:
            return

        # Update summary
        self._summary_label.setText(self._comparison.summary)

        # Update status
        status_parts = []
        if self._comparison.is_identical:
            status_parts.append(self.tr("Branches point to the same commit"))
        else:
            if self._comparison.can_fast_forward:
                status_parts.append(self.tr("Can fast-forward merge"))
            else:
                status_parts.append(self.tr("Merge will create a merge commit"))

        self._status_label.setText(" | ".join(status_parts))

        # Update commit lists
        self._ahead_list.clear()
        self._ahead_label.setText(
            self.tr("Commits ahead ({count}):").format(count=self._comparison.ahead)
        )
        for commit in self._comparison.commits_ahead:
            item = QListWidgetItem(f"{commit.short_sha} - {commit.message_short}")
            item.setToolTip(
                self.tr("SHA: {sha}\nAuthor: {author}\nDate: {date}").format(
                    sha=commit.sha,
                    author=f"{commit.author.name} <{commit.author.email}>",
                    date=commit.author.timestamp,
                )
                + f"\n\n{commit.message}"
            )
            self._ahead_list.addItem(item)

        self._behind_list.clear()
        self._behind_label.setText(
            self.tr("Commits behind ({count}):").format(count=self._comparison.behind)
        )
        for commit in self._comparison.commits_behind:
            item = QListWidgetItem(f"{commit.short_sha} - {commit.message_short}")
            item.setToolTip(
                self.tr("SHA: {sha}\nAuthor: {author}\nDate: {date}").format(
                    sha=commit.sha,
                    author=f"{commit.author.name} <{commit.author.email}>",
                    date=commit.author.timestamp,
                )
                + f"\n\n{commit.message}"
            )
            self._behind_list.addItem(item)

        # Enable merge button if there's something to merge
        self._merge_btn.setEnabled(
            not self._comparison.is_identical and self._comparison.behind > 0
        )

    def _on_merge(self) -> None:
        """Handle merge button click."""
        if not self._comparison:
            return

        # Close this dialog and let the main window handle the merge
        self.accept()

    def get_comparison(self) -> BranchComparison | None:
        """Get the current comparison result."""
        return self._comparison

    def get_base_branch(self) -> str:
        """Get the selected base branch."""
        return self._base_combo.currentText()

    def get_compare_branch(self) -> str:
        """Get the selected compare branch."""
        return self._compare_combo.currentText()
