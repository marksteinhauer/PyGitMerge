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
Repository selection dialog for PyGitMerge.
"""

from pathlib import Path

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import (
    QDialogButtonBox,
    QFileDialog,
    QGroupBox,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from pygitmerge.core.exceptions import InvalidRepositoryError, RepositoryNotFoundError
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.clone_dialog import get_default_clone_parent_directory


class RepositoryDialog(BaseDialog):
    """
    Dialog for selecting a Git repository.

    Features:
    - Browse for directory button
    - Recent repositories list (configurable in settings)
    - Validates if directory is Git repo
    - Remembers last opened repo in QSettings
    """

    def __init__(self, parent=None):
        """
        Initialize repository dialog.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)

        self._selected_path: Path | None = None

        self._setup_ui()
        self._load_recent_repositories()

    def _setup_ui(self) -> None:
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Open Git Repository"))
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)

        layout = QVBoxLayout(self)

        # Browse section
        browse_group = QGroupBox(self.tr("Select Repository"))
        browse_layout = QVBoxLayout(browse_group)

        browse_label = QLabel(self.tr("Browse for a Git repository:"))
        browse_layout.addWidget(browse_label)

        self.browse_button = QPushButton(self.tr("Browse..."))
        self.browse_button.clicked.connect(self._on_browse)
        browse_layout.addWidget(self.browse_button)

        # Selected path label
        self._selected_label = QLabel("")
        self._selected_label.setStyleSheet("color: palette(highlight); font-weight: bold;")
        self._selected_label.setWordWrap(True)
        browse_layout.addWidget(self._selected_label)

        layout.addWidget(browse_group)

        # Recent repositories section
        recent_group = QGroupBox(self.tr("Recent Repositories"))
        recent_layout = QVBoxLayout(recent_group)

        recent_label = QLabel(self.tr("Double-click to open:"))
        recent_layout.addWidget(recent_label)

        self.recent_list = QListWidget()
        self.recent_list.itemDoubleClicked.connect(self._on_recent_double_clicked)
        recent_layout.addWidget(self.recent_list)

        layout.addWidget(recent_group)

        # Button box
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)

        # Disable OK button initially
        ok_button = self.button_box.button(QDialogButtonBox.StandardButton.Ok)
        ok_button.setEnabled(False)

        layout.addWidget(self.button_box)

    def _load_recent_repositories(self) -> None:
        """Load recent repositories from QSettings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")
        recent = settings.value("repository/recent", [])

        if not isinstance(recent, list):
            recent = [recent] if recent else []

        # Limit to max_recent_repos from settings
        max_recent = settings.value("repository/max_recent_repos", 20, type=int)
        recent = recent[:max_recent]

        # Add to list widget
        self.recent_list.clear()
        for repo_path in recent:
            path = Path(repo_path)
            # Only show if path exists
            if path.exists():
                item = QListWidgetItem(str(path))
                item.setData(Qt.ItemDataRole.UserRole, path)
                self.recent_list.addItem(item)

    def _save_recent_repository(self, repo_path: Path) -> None:
        """
        Save repository to recent list.

        Args:
            repo_path: Path to repository
        """
        settings = QSettings("PyGitMerge", "PyGitMerge")
        recent = settings.value("repository/recent", [])

        if not isinstance(recent, list):
            recent = [recent] if recent else []

        repo_str = str(repo_path)

        # Remove if already exists
        if repo_str in recent:
            recent.remove(repo_str)

        # Add to front
        recent.insert(0, repo_str)

        # Limit to max_recent_repos from settings
        max_recent = settings.value("repository/max_recent_repos", 20, type=int)
        recent = recent[:max_recent]

        # Save
        settings.setValue("repository/recent", recent)

    def _validate_repository(self, repo_path: Path) -> bool:
        """
        Validate that path is a Git repository.

        Args:
            repo_path: Path to validate

        Returns:
            True if valid Git repository, False otherwise
        """
        try:
            # Try to open with GitWrapper
            wrapper = GitWrapper(repo_path)
            wrapper.get_repository_info()
            return True
        except (RepositoryNotFoundError, InvalidRepositoryError):
            return False

    def _get_repository_root(self, repo_path: Path) -> Path | None:
        """
        Get the root directory of a Git repository.

        If repo_path is a subdirectory within a Git repository,
        this returns the actual repository root.

        Args:
            repo_path: Path to repository or subdirectory

        Returns:
            Repository root path, or None if not a valid repository
        """
        try:
            wrapper = GitWrapper(repo_path)
            info = wrapper.get_repository_info()
            # work_dir gives us the actual repository root
            if info.work_dir:
                return info.work_dir
            # Fallback to repo_path for bare repositories
            return repo_path
        except (RepositoryNotFoundError, InvalidRepositoryError):
            return None

    def _on_browse(self) -> None:
        """Handle browse button click."""
        # Get smart default directory (same logic as Clone/Init)
        default_dir = get_default_clone_parent_directory()

        directory = QFileDialog.getExistingDirectory(
            self,
            self.tr("Select Git Repository"),
            str(default_dir),
            QFileDialog.Option.ShowDirsOnly,
        )

        if directory:
            selected_path = Path(directory)

            # Get repository root (handles subdirectory selection)
            repo_root = self._get_repository_root(selected_path)
            if repo_root is None:
                QMessageBox.warning(
                    self,
                    self.tr("Invalid Repository"),
                    self.tr("The selected directory is not a valid Git repository:\n{path}").format(
                        path=selected_path
                    ),
                )
                return

            # Set repository root path and show it
            self._selected_path = repo_root
            self._selected_label.setText(self.tr("Selected: {path}").format(path=repo_root))

            # Enable OK button
            ok_button = self.button_box.button(QDialogButtonBox.StandardButton.Ok)
            ok_button.setEnabled(True)

    def _on_recent_double_clicked(self, item: QListWidgetItem) -> None:
        """
        Handle double-click on recent repository.

        Args:
            item: List widget item
        """
        stored_path = Path(item.data(Qt.ItemDataRole.UserRole))

        # Get repository root (in case stored path was a subdirectory)
        repo_root = self._get_repository_root(stored_path)
        if repo_root is None:
            QMessageBox.warning(
                self,
                self.tr("Invalid Repository"),
                self.tr("The repository is no longer valid:\n{path}").format(path=stored_path),
            )
            return

        # Set repository root path and accept dialog
        self._selected_path = repo_root
        self.accept()

    def _on_accept(self) -> None:
        """Handle OK button click."""
        if self._selected_path:
            # Save to recent repositories
            self._save_recent_repository(self._selected_path)
            self.accept()

    def get_selected_path(self) -> Path | None:
        """
        Get selected repository path.

        Returns:
            Selected path or None
        """
        return self._selected_path
