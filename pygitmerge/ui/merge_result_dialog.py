# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Merge result dialog for saving merge results."""

from pathlib import Path

from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog


class MergeResultDialog(BaseDialog):
    """Dialog for saving merge result with destination options."""

    def __init__(
        self,
        result_content: str,
        left_path: Path,
        right_path: Path,
        parent: QWidget | None = None,
    ):
        """
        Initialize the merge result dialog.

        Args:
            result_content: The merged result content
            left_path: Path to left file
            right_path: Path to right file
            parent: Optional parent widget
        """
        self._result_content = result_content
        self._left_path = left_path
        self._right_path = right_path
        self._destination = None
        self._new_file_path = None
        self._create_backup = False

        # Initialize base dialog with logging
        super().__init__(parent)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Save Merge Result"))
        self.setMinimumSize(700, 600)
        self.resize(750, 650)

        layout = QVBoxLayout(self)

        # Destination group
        dest_group = QGroupBox(self.tr("Save Destination"))
        dest_layout = QVBoxLayout()

        # Overwrite left radio
        self._overwrite_left_radio = QRadioButton(
            self.tr("Overwrite Left: {name}").format(name=self._left_path.name)
        )
        self._overwrite_left_radio.setToolTip(
            self.tr("Replace left file:\n{path}").format(path=self._left_path)
        )
        dest_layout.addWidget(self._overwrite_left_radio)

        # Overwrite right radio
        self._overwrite_right_radio = QRadioButton(
            self.tr("Overwrite Right: {name}").format(name=self._right_path.name)
        )
        self._overwrite_right_radio.setToolTip(
            self.tr("Replace right file:\n{path}").format(path=self._right_path)
        )
        dest_layout.addWidget(self._overwrite_right_radio)

        # Save to new file radio
        self._new_file_radio = QRadioButton(self.tr("Save to New File"))
        self._new_file_radio.setToolTip(self.tr("Save merged result to a new file"))
        self._new_file_radio.setChecked(True)  # Default to new file
        dest_layout.addWidget(self._new_file_radio)

        # New file path (only enabled when "new file" selected)
        new_file_layout = QHBoxLayout()
        new_file_layout.addSpacing(30)  # Indent
        self._new_file_edit = QLineEdit()
        self._new_file_edit.setPlaceholderText(self.tr("Select destination file..."))
        self._new_file_edit.setEnabled(False)
        new_file_layout.addWidget(self._new_file_edit, 1)
        self._new_file_browse_btn = QPushButton("📁")
        self._new_file_browse_btn.setToolTip(self.tr("Browse for destination file"))
        self._new_file_browse_btn.setMaximumWidth(40)
        self._new_file_browse_btn.setEnabled(False)
        new_file_layout.addWidget(self._new_file_browse_btn)
        dest_layout.addLayout(new_file_layout)

        # Copy to clipboard radio
        self._clipboard_radio = QRadioButton(self.tr("Copy to Clipboard"))
        self._clipboard_radio.setToolTip(self.tr("Copy merged result to clipboard (no file saved)"))
        dest_layout.addWidget(self._clipboard_radio)

        # Group radio buttons
        self._destination_group = QButtonGroup()
        self._destination_group.addButton(self._overwrite_left_radio)
        self._destination_group.addButton(self._overwrite_right_radio)
        self._destination_group.addButton(self._new_file_radio)
        self._destination_group.addButton(self._clipboard_radio)

        dest_group.setLayout(dest_layout)
        layout.addWidget(dest_group)

        # Backup checkbox
        self._backup_checkbox = QCheckBox(self.tr("Create backup before overwriting"))
        self._backup_checkbox.setToolTip(
            self.tr("Creates a .backup-YYYYMMDD-HHMMSS file before overwriting")
        )
        self._backup_checkbox.setChecked(True)  # Default to creating backup
        layout.addWidget(self._backup_checkbox)

        # Preview group
        preview_group = QGroupBox(self.tr("Preview (first 20 lines)"))
        preview_layout = QVBoxLayout()

        self._preview_edit = QPlainTextEdit()
        self._preview_edit.setReadOnly(True)
        self._preview_edit.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        # Show first 20 lines
        lines = self._result_content.splitlines()
        preview_lines = lines[:20]
        remaining = len(lines) - 20
        preview_text = "\n".join(preview_lines)
        if remaining > 0:
            preview_text += self.tr("\n\n... ({count} more lines)").format(count=remaining)

        self._preview_edit.setPlainText(preview_text)

        # Add statistics
        stats_label = QLabel(
            self.tr("Total lines: {lines} | Total characters: {chars}").format(
                lines=len(lines), chars=len(self._result_content)
            )
        )
        preview_layout.addWidget(stats_label)
        preview_layout.addWidget(self._preview_edit)

        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group, 1)  # Give preview more space

        # Dialog buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._cancel_btn = QPushButton(self.tr("Cancel"))
        button_layout.addWidget(self._cancel_btn)

        self._save_btn = QPushButton(self.tr("Save"))
        self._save_btn.setDefault(True)
        button_layout.addWidget(self._save_btn)

        layout.addLayout(button_layout)

    def _connect_signals(self) -> None:
        """Connect signals to slots."""
        self._new_file_radio.toggled.connect(self._on_destination_changed)
        self._new_file_browse_btn.clicked.connect(self._browse_new_file)

        self._cancel_btn.clicked.connect(self.reject)
        self._save_btn.clicked.connect(self._on_save)

    def _on_destination_changed(self) -> None:
        """Handle destination radio button change."""
        is_new_file = self._new_file_radio.isChecked()
        self._new_file_edit.setEnabled(is_new_file)
        self._new_file_browse_btn.setEnabled(is_new_file)

        # Disable backup checkbox for clipboard and new file
        is_overwrite = (
            self._overwrite_left_radio.isChecked() or self._overwrite_right_radio.isChecked()
        )
        self._backup_checkbox.setEnabled(is_overwrite)

    def _browse_new_file(self) -> None:
        """Open file browser for new file destination."""
        # Suggest name based on left file
        suggested_name = self._left_path.stem + "_merged" + self._left_path.suffix
        start_dir = str(self._left_path.parent / suggested_name)

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr("Save Merged File"),
            start_dir,
            self.tr("All Files (*)"),
        )

        if file_path:
            self._new_file_edit.setText(file_path)

    def _on_save(self) -> None:
        """Handle save button click."""
        from PyQt6.QtWidgets import QApplication, QMessageBox

        from pygitmerge.core.file_operations import create_backup

        try:
            # Determine destination
            if self._overwrite_left_radio.isChecked():
                self._destination = "overwrite_left"
                target_path = self._left_path

                # Create backup if requested
                if self._backup_checkbox.isChecked():
                    backup_path = create_backup(target_path)
                    # Notify user
                    QMessageBox.information(
                        self,
                        self.tr("Backup Created"),
                        self.tr("Backup created:\n{path}").format(path=backup_path),
                        QMessageBox.StandardButton.Ok,
                    )

                # Write merged content
                target_path.write_text(self._result_content, encoding="utf-8")

            elif self._overwrite_right_radio.isChecked():
                self._destination = "overwrite_right"
                target_path = self._right_path

                # Create backup if requested
                if self._backup_checkbox.isChecked():
                    backup_path = create_backup(target_path)
                    # Notify user
                    QMessageBox.information(
                        self,
                        self.tr("Backup Created"),
                        self.tr("Backup created:\n{path}").format(path=backup_path),
                        QMessageBox.StandardButton.Ok,
                    )

                # Write merged content
                target_path.write_text(self._result_content, encoding="utf-8")

            elif self._new_file_radio.isChecked():
                self._destination = "new_file"
                new_file_text = self._new_file_edit.text().strip()

                if not new_file_text:
                    QMessageBox.warning(
                        self,
                        self.tr("No File Selected"),
                        self.tr("Please select a destination file."),
                    )
                    return

                self._new_file_path = Path(new_file_text)

                # Confirm overwrite if file exists
                if self._new_file_path.exists():
                    reply = QMessageBox.question(
                        self,
                        self.tr("Overwrite File"),
                        self.tr("File already exists:\n{path}\n\nOverwrite?").format(
                            path=self._new_file_path
                        ),
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No,
                    )
                    if reply == QMessageBox.StandardButton.No:
                        return

                # Write merged content
                self._new_file_path.write_text(self._result_content, encoding="utf-8")

            elif self._clipboard_radio.isChecked():
                self._destination = "clipboard"

                # Copy to clipboard
                clipboard = QApplication.clipboard()
                clipboard.setText(self._result_content)

                # Notify user
                QMessageBox.information(
                    self,
                    self.tr("Copied to Clipboard"),
                    self.tr("Merged result copied to clipboard ({count} characters)").format(
                        count=len(self._result_content)
                    ),
                    QMessageBox.StandardButton.Ok,
                )

            # Success - accept dialog
            self.accept()

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Save Error"),
                self.tr("Failed to save merge result:\n\n{error}").format(error=e),
            )

    def get_destination(self) -> str:
        """
        Get the selected destination type.

        Returns:
            One of: "overwrite_left", "overwrite_right", "new_file", "clipboard"
        """
        return self._destination

    def get_new_file_path(self) -> Path | None:
        """
        Get the new file path if "new_file" destination was selected.

        Returns:
            Path to new file, or None if different destination
        """
        return self._new_file_path
