#!/usr/bin/env python3
"""
PyGitMerge Update Tool

Standalone updater for applying delta packages to PyGitMerge installations.
Can be bundled with Windows builds or run separately.

Features:
- GUI file dialog for selecting update package directory
- Automatically detects current version
- Applies all pending delta updates in sequence
- Remembers last update directory
- Cleans up __pycache__ automatically
- Asks to delete installed packages on exit
"""

import json
import shutil
import sys
import zipfile
from pathlib import Path

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class UpdateTool(QMainWindow):
    """Main update tool window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyGitMerge Update Tool")
        self.setMinimumSize(600, 500)

        # Config file stores last directory and installed updates
        self.config_file = Path.home() / ".pygitmerge_updater.json"
        self.config = self._load_config()

        # Track installed updates in this session
        self.installed_packages: list[Path] = []

        self._setup_ui()
        self._detect_installation()

    def _setup_ui(self):
        """Setup the UI components."""
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title = QLabel("PyGitMerge Update Tool")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Current version
        self.version_label = QLabel("Detecting installation...")
        layout.addWidget(self.version_label)

        # Select button
        self.select_btn = QPushButton("Select Update Package Directory...")
        self.select_btn.clicked.connect(self._select_directory)
        self.select_btn.setMinimumHeight(40)
        layout.addWidget(self.select_btn)

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        # Log output
        log_label = QLabel("Update Log:")
        layout.addWidget(log_label)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Consolas", 9))
        layout.addWidget(self.log)

        # Status label
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

    def _load_config(self) -> dict:
        """Load config from file."""
        if self.config_file.exists():
            try:
                return json.loads(self.config_file.read_text())
            except Exception:
                pass
        return {"last_directory": "", "installed_updates": []}

    def _save_config(self):
        """Save config to file."""
        try:
            self.config_file.write_text(json.dumps(self.config, indent=2))
        except Exception as e:
            self._log(f"Warning: Could not save config: {e}")

    def _detect_installation(self):
        """Detect PyGitMerge installation and current version."""
        # Try to find PyGitMerge installation
        # 1. Same directory as this script
        script_dir = Path(__file__).parent
        install_dir = script_dir.parent

        # Check if this looks like a PyGitMerge installation
        version_file = install_dir / "pygitmerge" / "_version.txt"

        if not version_file.exists():
            # Maybe we're in the scripts/ directory
            version_file = install_dir.parent / "pygitmerge" / "_version.txt"
            if version_file.exists():
                install_dir = install_dir.parent

        if version_file.exists():
            try:
                version = version_file.read_text().strip()
                self.install_dir = install_dir
                self.current_version = version
                self.version_label.setText(
                    f"Installation: {install_dir}\nCurrent Version: v{version}"
                )
                self._log(f"Detected PyGitMerge v{version} at {install_dir}")
            except Exception as e:
                self._show_error(f"Could not read version file: {e}")
                self.install_dir = None
                self.current_version = None
        else:
            self._show_error(
                "PyGitMerge installation not found.\n\n"
                "Please run this tool from your PyGitMerge directory."
            )
            self.install_dir = None
            self.current_version = None
            self.select_btn.setEnabled(False)

    def _log(self, message: str):
        """Add message to log."""
        self.log.append(message)
        QApplication.processEvents()

    def _show_error(self, message: str):
        """Show error dialog."""
        QMessageBox.critical(self, "Error", message)

    def _show_info(self, message: str):
        """Show info dialog."""
        QMessageBox.information(self, "Information", message)

    def _select_directory(self):
        """Select directory containing update packages."""
        start_dir = self.config.get("last_directory", "")

        directory = QFileDialog.getExistingDirectory(
            self, "Select Update Package Directory", start_dir
        )

        if not directory:
            return

        update_dir = Path(directory)
        self.config["last_directory"] = str(update_dir)
        self._save_config()

        self._log(f"\nSelected directory: {update_dir}")
        self._scan_and_apply_updates(update_dir)

    def _scan_and_apply_updates(self, update_dir: Path):
        """Scan directory for delta packages and apply them."""
        if not self.install_dir or not self.current_version:
            self._show_error("Installation not detected")
            return

        # Find all delta packages
        delta_packages = list(update_dir.glob("PyGitMerge-delta-*.zip"))

        if not delta_packages:
            self._show_info(f"No delta packages found in {update_dir}")
            return

        self._log(f"Found {len(delta_packages)} delta package(s)")

        # Read manifests and build update chain
        updates = []
        for pkg in delta_packages:
            try:
                with zipfile.ZipFile(pkg) as zf:
                    manifest = json.loads(zf.read("manifest.json"))
                    updates.append({"package": pkg, "manifest": manifest})
            except Exception as e:
                self._log(f"Warning: Could not read {pkg.name}: {e}")

        # Filter already installed updates
        installed = set(self.config.get("installed_updates", []))
        updates = [u for u in updates if u["package"].name not in installed]

        if not updates:
            self._show_info("All updates already installed. You're up to date!")
            return

        # Sort by from_version to apply in correct order
        updates.sort(key=lambda u: u["manifest"]["from_version"])

        # Find applicable updates starting from current version
        applicable = []
        current = self.current_version

        for update in updates:
            if update["manifest"]["from_version"] == current:
                applicable.append(update)
                current = update["manifest"]["to_version"]

        if not applicable:
            self._log(f"\nNo applicable updates found for v{self.current_version}")
            self._log("Available updates:")
            for u in updates:
                m = u["manifest"]
                self._log(f"  - v{m['from_version']} → v{m['to_version']}")
            return

        # Show update plan
        self._log(f"\nUpdate plan (v{self.current_version} → v{current}):")
        for u in applicable:
            m = u["manifest"]
            self._log(f"  - {u['package'].name}: v{m['from_version']} → v{m['to_version']}")

        # Confirm
        reply = QMessageBox.question(
            self,
            "Confirm Update",
            f"Apply {len(applicable)} update(s)?\n\n"
            f"Current version: v{self.current_version}\n"
            f"New version: v{current}\n\n"
            f"Make sure PyGitMerge is closed before proceeding.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        # Apply updates
        self.progress.setVisible(True)
        self.progress.setMaximum(len(applicable))
        self.select_btn.setEnabled(False)

        for i, update in enumerate(applicable):
            self.progress.setValue(i)
            self.status_label.setText(f"Applying {update['package'].name}...")
            QApplication.processEvents()

            success = self._apply_update(update["package"], update["manifest"])

            if success:
                # Mark as installed
                self.config.setdefault("installed_updates", []).append(update["package"].name)
                self._save_config()
                self.installed_packages.append(update["package"])
            else:
                self._show_error(f"Update failed: {update['package'].name}")
                break

        self.progress.setValue(len(applicable))
        self.progress.setVisible(False)
        self.select_btn.setEnabled(True)
        self.status_label.setText("Update complete!")

        # Update version display
        self.current_version = current
        self.version_label.setText(f"Installation: {self.install_dir}\nCurrent Version: v{current}")

        self._show_info(
            f"Update successful!\n\nNew version: v{current}\n\n"
            "Please restart PyGitMerge to use the updated version."
        )

    def _apply_update(self, package: Path, manifest: dict) -> bool:
        """Apply a single delta update."""
        self._log(f"\n=== Applying {package.name} ===")

        try:
            # Step 1: Clean __pycache__
            self._log("Cleaning Python bytecode cache...")
            self._clean_pycache()

            # Step 2: Extract and copy files
            self._log(f"Extracting {manifest['total_files']} files...")

            with zipfile.ZipFile(package) as zf:
                # Get list of files to extract (skip manifest and instructions)
                files_to_extract = [
                    name
                    for name in zf.namelist()
                    if name not in ("manifest.json", "UPDATE_INSTRUCTIONS.txt")
                ]

                for file_name in files_to_extract:
                    target = self.install_dir / file_name

                    # Create parent directory
                    target.parent.mkdir(parents=True, exist_ok=True)

                    # Extract file
                    with zf.open(file_name) as src:
                        target.write_bytes(src.read())

                    self._log(f"  Updated: {file_name}")

            # Step 3: Update version file
            if "to_version" in manifest:
                version_file = self.install_dir / "pygitmerge" / "_version.txt"
                version_file.write_text(manifest["to_version"])
                self._log(f"Version updated to {manifest['to_version']}")

            self._log(f"✓ Successfully applied {package.name}")
            return True

        except Exception as e:
            self._log(f"✗ Error applying update: {e}")
            import traceback

            self._log(traceback.format_exc())
            return False

    def _clean_pycache(self):
        """Delete all __pycache__ directories in installation."""
        pygitmerge_dir = self.install_dir / "pygitmerge"

        if not pygitmerge_dir.exists():
            return

        removed = 0
        for pycache in pygitmerge_dir.rglob("__pycache__"):
            try:
                shutil.rmtree(pycache)
                removed += 1
            except Exception as e:
                self._log(f"  Warning: Could not delete {pycache}: {e}")

        if removed > 0:
            self._log(f"  Deleted {removed} __pycache__ directory(ies)")

    def closeEvent(self, event):
        """Handle window close event."""
        # Ask if installed packages should be deleted
        if self.installed_packages:
            reply = QMessageBox.question(
                self,
                "Delete Update Packages?",
                f"Delete {len(self.installed_packages)} installed update package(s)?\n\n"
                + "\n".join(p.name for p in self.installed_packages),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )

            if reply == QMessageBox.StandardButton.Yes:
                for package in self.installed_packages:
                    try:
                        package.unlink()
                        self._log(f"Deleted: {package.name}")
                    except Exception as e:
                        self._log(f"Could not delete {package.name}: {e}")

        event.accept()


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = UpdateTool()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
