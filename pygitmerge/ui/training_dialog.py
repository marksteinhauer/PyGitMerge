# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Dialog for creating training repositories on first start."""

from pathlib import Path

from PyQt6.QtCore import QSettings, Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.utils.logging_config import get_logger

logger = get_logger(__name__)


class _RepoCreationWorker(QThread):
    """Background worker for creating training repositories."""

    progress = pyqtSignal(int, int, str)  # step, total, message
    finished_ok = pyqtSignal(dict)  # {name: path}
    error = pyqtSignal(str)

    def __init__(self, base_dir: Path, parent=None):
        super().__init__(parent)
        self._base_dir = base_dir

    def run(self):
        try:
            from pygitmerge.training.repo_creator import create_training_repos

            repos = create_training_repos(
                self._base_dir,
                progress_callback=lambda step, total, msg: self.progress.emit(step, total, msg),
            )
            self.finished_ok.emit({name: str(path) for name, path in repos.items()})
        except Exception as e:
            self.error.emit(str(e))


class TrainingDialog(BaseDialog):
    """Dialog offering to create training repositories for new users.

    Shown on first application start. Asks the user whether they want
    to create training repos, lets them pick a directory, shows progress,
    and returns the path to the first repo to open.
    """

    def __init__(self, parent=None, *, first_start: bool = True):
        super().__init__(parent, use_overlay=True)
        self._first_start = first_start
        if first_start:
            self.setWindowTitle(self.tr("Welcome to PyGitMerge"))
        else:
            self.setWindowTitle(self.tr("Create Training Repos"))
        self.setMinimumWidth(520)
        self._result_path: Path | None = None
        self._worker: _RepoCreationWorker | None = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        # Title and description depend on context
        if self._first_start:
            title_text = self.tr("Welcome to PyGitMerge!")
            desc_text = self.tr(
                "Would you like to create training repos to get to know PyGitMerge?\n\n"
                "Part 1 – Getting Started:\n"
                "  1. Basics – View, edit and commit files\n"
                "  2. Branches – Switch branches, merge and resolve conflicts\n"
                "  3. Teamwork – Pull and Push with a simulated team\n\n"
                "Part 2 – Intermediate:\n"
                "  4. Rebase – Update branches without merge commits\n"
                "  5. Cherry-Pick – Pick individual commits from other branches\n\n"
                "You can start right away – no prior knowledge needed!"
            )
        else:
            title_text = self.tr("Create Training Repos")
            desc_text = self.tr(
                "Create practice repositories for training with PyGitMerge:\n\n"
                "Part 1 – Getting Started:\n"
                "  1. Basics – View, edit and commit files\n"
                "  2. Branches – Switch branches, merge and resolve conflicts\n"
                "  3. Teamwork – Pull and Push with a simulated team\n\n"
                "Part 2 – Intermediate:\n"
                "  4. Rebase – Update branches without merge commits\n"
                "  5. Cherry-Pick – Pick individual commits from other branches\n\n"
                "Existing training repos can be recreated."
            )

        title = QLabel(title_text)
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        desc = QLabel(desc_text)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Progress bar (hidden initially)
        self._progress_bar = QProgressBar()
        self._progress_bar.setVisible(False)
        self._progress_bar.setMinimum(0)
        self._progress_bar.setMaximum(3)
        layout.addWidget(self._progress_bar)

        self._status_label = QLabel()
        self._status_label.setVisible(False)
        layout.addWidget(self._status_label)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._later_btn = QPushButton(self.tr("Later") if self._first_start else self.tr("Cancel"))
        self._later_btn.clicked.connect(self.reject)
        button_layout.addWidget(self._later_btn)

        self._create_btn = QPushButton(self.tr("Create Training Repos"))
        self._create_btn.setDefault(True)
        self._create_btn.clicked.connect(self._on_create_clicked)
        button_layout.addWidget(self._create_btn)

        layout.addLayout(button_layout)

    def _on_create_clicked(self) -> None:
        """Handle 'Create' button click - show directory chooser."""
        directory = QFileDialog.getExistingDirectory(
            self,
            self.tr("Choose location for training repos"),
            str(Path.home()),
        )

        if not directory:
            return

        base_dir = Path(directory)

        # Check if training dir already exists
        training_dir = base_dir / "PyGitMerge-Training"
        if training_dir.exists():
            reply = QMessageBox.question(
                self,
                self.tr("Directory exists"),
                self.tr(
                    "The directory '{path}' already exists.\n\n"
                    "Do you want to delete and recreate it?"
                ).format(path=training_dir),
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
            import shutil

            shutil.rmtree(training_dir)

        # Disable buttons, show progress
        self._create_btn.setEnabled(False)
        self._later_btn.setEnabled(False)
        self._progress_bar.setVisible(True)
        self._status_label.setVisible(True)
        self._status_label.setText(self.tr("Creating training repos..."))

        # Run creation in background thread
        self._worker = _RepoCreationWorker(base_dir, self)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished_ok.connect(self._on_creation_done)
        self._worker.error.connect(self._on_creation_error)
        self._worker.start()

    def _on_progress(self, step: int, total: int, message: str) -> None:
        self._progress_bar.setMaximum(total)
        self._progress_bar.setValue(step)
        self._status_label.setText(message)

    def _on_creation_done(self, repos: dict[str, str]) -> None:
        """Training repos created successfully."""
        self._progress_bar.setValue(self._progress_bar.maximum())
        self._status_label.setText(self.tr("Done!"))

        # Store path to first repo
        first_repo = repos.get("01-Grundlagen")
        if first_repo:
            self._result_path = Path(first_repo)

        logger.info(f"Training repos created: {repos}")
        self.accept()

    def _on_creation_error(self, error_msg: str) -> None:
        """Handle creation error."""
        self._progress_bar.setVisible(False)
        self._status_label.setVisible(False)
        self._create_btn.setEnabled(True)
        self._later_btn.setEnabled(True)

        QMessageBox.critical(
            self,
            self.tr("Error"),
            self.tr("Error creating training repos:\n\n{error}").format(error=error_msg),
        )

    def get_first_repo_path(self) -> Path | None:
        """Return the path to the first training repo (01-Grundlagen), or None."""
        return self._result_path


def should_offer_training() -> bool:
    """Check if the training dialog should be shown."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    return not settings.value("training/repos_offered", False, type=bool)


def mark_training_offered() -> None:
    """Mark that the training dialog has been shown (don't show again)."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("training/repos_offered", True)
