#!/usr/bin/env python3
"""Standalone script to create PyGitMerge training repositories.

Can be run directly or via PyGitMerge-Training.cmd.
Shows a GUI directory chooser and creates training repos.
"""

import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QMessageBox,
    QProgressDialog,
)

from pygitmerge.training.repo_creator import create_training_repos


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Directory chooser
    directory = QFileDialog.getExistingDirectory(
        None,
        "Speicherort für Training-Repos wählen",
        str(Path.home()),
    )

    if not directory:
        return 0

    base_dir = Path(directory)
    training_dir = base_dir / "PyGitMerge-Training"

    # Check if already exists
    if training_dir.exists():
        reply = QMessageBox.question(
            None,
            "Verzeichnis existiert",
            f"Das Verzeichnis '{training_dir}' existiert bereits.\n\n"
            "Soll es gelöscht und neu erstellt werden?",
        )
        if reply != QMessageBox.StandardButton.Yes:
            return 0
        import shutil

        shutil.rmtree(training_dir)

    # Progress dialog
    progress = QProgressDialog("Erstelle Training-Repos...", None, 0, 3)
    progress.setWindowTitle("PyGitMerge Training")
    progress.setMinimumDuration(0)
    progress.show()
    QApplication.processEvents()

    def on_progress(step: int, total: int, message: str) -> None:
        progress.setMaximum(total)
        progress.setValue(step)
        progress.setLabelText(message)
        QApplication.processEvents()

    try:
        repos = create_training_repos(base_dir, progress_callback=on_progress)
        progress.close()

        repo_list = "\n".join(f"  - {name}: {path}" for name, path in repos.items())
        QMessageBox.information(
            None,
            "Training-Repos erstellt",
            f"Drei Übungs-Repositories wurden erfolgreich erstellt:\n\n"
            f"{repo_list}\n\n"
            f"Öffnen Sie jetzt PyGitMerge und laden Sie das Repo\n"
            f"'01-Grundlagen' über Datei → Repository öffnen.",
        )
    except Exception as e:
        progress.close()
        QMessageBox.critical(
            None,
            "Fehler",
            f"Fehler beim Erstellen der Training-Repos:\n\n{e}",
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
