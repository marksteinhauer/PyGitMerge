# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Clone repository dialog."""

from pathlib import Path

from PyQt6.QtCore import QSettings, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog


def get_default_clone_parent_directory() -> Path:
    """
    Get the default parent directory for cloning/initializing repositories.

    Priority:
    1. User-configured default clone directory from settings
    2. Parent directory of the first recent repository
    3. Home directory

    Returns:
        Path to use as parent directory for clone/init suggestions
    """
    settings = QSettings("PyGitMerge", "PyGitMerge")

    # Priority 1: User-configured default clone directory
    default_clone_dir = settings.value("repository/default_clone_dir")
    if default_clone_dir:
        path = Path(default_clone_dir)
        if path.exists() and path.is_dir():
            return path

    # Priority 2: Parent directory of first recent repository
    recent = settings.value("repository/recent", [])
    if not isinstance(recent, list):
        recent = [recent] if recent else []

    if recent:
        first_repo = Path(recent[0])
        if first_repo.exists():
            return first_repo.parent

    # Priority 3: Home directory
    return Path.home()


class CloneWorker(QThread):
    """Background worker for clone operation."""

    finished = pyqtSignal(object)  # GitWrapper or None
    error = pyqtSignal(str)
    progress = pyqtSignal(int, int)  # received, total

    def __init__(self, url: str, target_path: Path, ssh_env: dict, parent=None):
        super().__init__(parent)
        self.url = url
        self.target_path = target_path
        self._ssh_env = ssh_env  # Resolved in main thread to avoid QSettings threading issues
        self._git_wrapper = None

    def run(self):
        try:
            self._git_wrapper = GitWrapper.clone(self.url, self.target_path, ssh_env=self._ssh_env)
            self.finished.emit(self._git_wrapper)
        except GitOperationError as e:
            self.error.emit(str(e))
            self.finished.emit(None)
        except Exception as e:
            self.error.emit(str(e))
            self.finished.emit(None)


class CloneDialog(BaseDialog):
    """Dialog for cloning a repository."""

    clone_completed = pyqtSignal(Path)  # Emits path of cloned repo

    def __init__(self, parent: QWidget | None = None):
        self._worker = None
        self._cloned_path = None

        super().__init__(parent)
        self.setModal(True)  # Prevent interaction with parent while dialog is open
        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Clone Repository"))
        self.setMinimumSize(500, 200)

        layout = QVBoxLayout(self)

        # Form layout for inputs
        form = QFormLayout()

        # URL input
        self._url_edit = QLineEdit()
        self._url_edit.setPlaceholderText("https://github.com/user/repo.git")
        self._url_edit.textChanged.connect(self._on_url_changed)
        form.addRow(self.tr("Repository URL:"), self._url_edit)

        # Target path with browse button
        path_layout = QHBoxLayout()
        self._path_edit = QLineEdit()
        self._path_edit.setPlaceholderText(self.tr("Select target directory..."))
        self._path_edit.textChanged.connect(self._update_clone_button)
        path_layout.addWidget(self._path_edit)

        self._browse_button = QPushButton(self.tr("Browse..."))
        self._browse_button.clicked.connect(self._on_browse)
        path_layout.addWidget(self._browse_button)

        form.addRow(self.tr("Clone to:"), path_layout)

        # Path validation status label
        self._path_status_label = QLabel()
        self._path_status_label.setProperty("class", "warning-text")
        self._path_status_label.setWordWrap(True)
        self._path_status_label.hide()
        form.addRow("", self._path_status_label)

        layout.addLayout(form)

        # Progress section (hidden initially)
        self._progress_widget = QWidget()
        progress_layout = QVBoxLayout(self._progress_widget)
        progress_layout.setContentsMargins(0, 10, 0, 0)

        self._progress_label = QLabel(self.tr("Cloning..."))
        progress_layout.addWidget(self._progress_label)

        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 0)  # Indeterminate
        progress_layout.addWidget(self._progress_bar)

        self._progress_widget.hide()
        layout.addWidget(self._progress_widget)

        # Dialog buttons
        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self._clone_button = self._button_box.button(QDialogButtonBox.StandardButton.Ok)
        self._clone_button.setText(self.tr("Clone"))
        self._clone_button.setEnabled(False)
        self._button_box.accepted.connect(self._on_clone)
        self._button_box.rejected.connect(self.reject)
        layout.addWidget(self._button_box)

    def _on_url_changed(self, text: str):
        """Handle URL text change - auto-suggest target folder name."""
        self._update_clone_button()

        # Auto-suggest folder name from URL
        if text and not self._path_edit.text():
            # Extract repo name from URL
            name = text.rstrip("/").split("/")[-1]
            if name.endswith(".git"):
                name = name[:-4]
            if name:
                # Get default clone parent directory (from settings, recent repos, or home)
                parent_dir = get_default_clone_parent_directory()
                suggested = parent_dir / name
                # Only suggest if this path doesn't exist
                if not suggested.exists():
                    self._path_edit.setText(str(suggested))

    def _on_browse(self):
        """Open directory browser."""
        current = self._path_edit.text() or str(get_default_clone_parent_directory())

        directory = QFileDialog.getExistingDirectory(
            self,
            self.tr("Select Target Directory"),
            current,
            QFileDialog.Option.ShowDirsOnly,
        )

        if directory:
            self._path_edit.setText(directory)
            self._update_clone_button()

    def _update_clone_button(self):
        """Enable/disable clone button based on URL and path validation."""
        url = self._url_edit.text().strip()
        path = self._path_edit.text().strip()
        status_text = ""
        valid = bool(url) and bool(path)

        # URL should look like a git URL
        if valid:
            valid = (
                url.startswith("https://")
                or url.startswith("http://")
                or url.startswith("git@")
                or url.startswith("ssh://")
                or url.startswith("git://")
            )

        # Path validation
        if valid:
            target = Path(path)
            if target.exists():
                if target.is_file():
                    valid = False
                    status_text = self.tr("Path points to a file, not a directory.")
                elif target.is_dir():
                    try:
                        contents = list(target.iterdir())
                    except PermissionError:
                        valid = False
                        status_text = self.tr("No permission to access this directory.")
                    else:
                        if contents:
                            # Check specifically for .git to give a better message
                            if (target / ".git").exists():
                                status_text = self.tr("Directory is already a Git repository.")
                            else:
                                status_text = self.tr("Directory is not empty.")
                            valid = False

        # Update status label
        if status_text:
            self._path_status_label.setText(status_text)
            self._path_status_label.show()
        else:
            self._path_status_label.hide()

        self._clone_button.setEnabled(valid)

    def _on_clone(self):
        """Start clone operation."""
        url = self._url_edit.text().strip()
        target_path = Path(self._path_edit.text().strip())

        # Validate target path
        if target_path.exists():
            if target_path.is_file():
                QMessageBox.warning(
                    self,
                    self.tr("Invalid Target Path"),
                    self.tr(
                        "The target path is a file, not a directory:\n{path}\n\n"
                        "Please choose a directory path."
                    ).format(path=target_path),
                )
                return
            # Check if directory is not empty
            if target_path.is_dir() and any(target_path.iterdir()):
                QMessageBox.warning(
                    self,
                    self.tr("Directory Not Empty"),
                    self.tr(
                        "The target directory is not empty:\n{path}\n\n"
                        "Please choose an empty directory or a new folder name."
                    ).format(path=target_path),
                )
                return

        # Create parent directory if needed
        target_path.parent.mkdir(parents=True, exist_ok=True)

        # Show progress
        self._progress_widget.show()
        self._progress_label.setText(self.tr("Cloning {url}...").format(url=url))
        self._clone_button.setEnabled(False)
        self._url_edit.setEnabled(False)
        self._path_edit.setEnabled(False)
        self._browse_button.setEnabled(False)

        # Resolve SSH env in main thread (QSettings is not thread-safe)
        import os

        from pygitmerge.utils.ssh_config import get_env_with_ssh

        ssh_env = get_env_with_ssh({**os.environ, "GIT_TERMINAL_PROMPT": "0"})

        # Start clone in background
        self._worker = CloneWorker(url, target_path, ssh_env, self)
        self._worker.finished.connect(self._on_clone_finished)
        self._worker.error.connect(self._on_clone_error)
        self._worker.start()

    def _on_clone_finished(self, git_wrapper):
        """Handle clone completion."""
        self._progress_widget.hide()

        if git_wrapper:
            self._cloned_path = git_wrapper.repo_path
            self.clone_completed.emit(self._cloned_path)
            self.accept()
        else:
            # Error already shown, re-enable inputs
            self._clone_button.setEnabled(True)
            self._url_edit.setEnabled(True)
            self._path_edit.setEnabled(True)
            self._browse_button.setEnabled(True)

    def _on_clone_error(self, error_msg: str):
        """Handle clone error."""
        QMessageBox.critical(
            self,
            self.tr("Clone Failed"),
            self.tr("Failed to clone repository:\n\n{error}").format(error=error_msg),
        )

    def get_cloned_path(self) -> Path | None:
        """Get path of cloned repository (after successful clone)."""
        return self._cloned_path
