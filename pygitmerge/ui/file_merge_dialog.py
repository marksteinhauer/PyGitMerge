# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""File merge dialog for merging two arbitrary files."""

from pathlib import Path

from PyQt6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog


class FileMergeDialog(BaseDialog):
    """Dialog for selecting two files to merge."""

    def __init__(
        self,
        git_wrapper: GitWrapper | None = None,
        left_file: str | Path | None = None,
        right_file: str | Path | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize the file merge dialog.

        Args:
            git_wrapper: Optional GitWrapper instance for repository context
            left_file: Optional pre-filled left file path
            right_file: Optional pre-filled right file path
            parent: Optional parent widget
        """
        self._git_wrapper = git_wrapper
        self._left_file = Path(left_file) if left_file else None
        self._right_file = Path(right_file) if right_file else None
        self._base_file = None
        self._repo_path = Path(git_wrapper.repo_path) if git_wrapper else None

        # Initialize base dialog with logging
        super().__init__(
            parent,
            left_file=str(left_file) if left_file else None,
            right_file=str(right_file) if right_file else None,
        )

        self._setup_ui()
        self._connect_signals()

        # Pre-fill left file if provided
        if self._left_file:
            self._left_file_edit.setText(str(self._left_file))

        # Pre-fill right file if provided
        if self._right_file:
            self._right_file_edit.setText(str(self._right_file))

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Merge Files"))
        self.setMinimumSize(600, 400)
        self.resize(650, 450)

        layout = QVBoxLayout(self)

        # File selection group
        selection_group = QGroupBox(self.tr("Files to Merge"))
        selection_layout = QVBoxLayout()

        # Left file
        left_layout = QHBoxLayout()
        left_layout.addWidget(QLabel(self.tr("Left File:")))
        self._left_file_edit = QLineEdit()
        self._left_file_edit.setPlaceholderText(self.tr("Select left file..."))
        left_layout.addWidget(self._left_file_edit, 1)
        self._left_browse_btn = QPushButton("📁")
        self._left_browse_btn.setToolTip(self.tr("Browse for left file"))
        self._left_browse_btn.setMaximumWidth(40)
        left_layout.addWidget(self._left_browse_btn)
        selection_layout.addLayout(left_layout)

        # Swap button
        swap_layout = QHBoxLayout()
        swap_layout.addStretch()
        self._swap_btn = QPushButton(self.tr("⇄ Swap"))
        self._swap_btn.setToolTip(self.tr("Swap left and right files"))
        swap_layout.addWidget(self._swap_btn)
        swap_layout.addStretch()
        selection_layout.addLayout(swap_layout)

        # Right file
        right_layout = QHBoxLayout()
        right_layout.addWidget(QLabel(self.tr("Right File:")))
        self._right_file_edit = QLineEdit()
        self._right_file_edit.setPlaceholderText(self.tr("Select right file..."))
        right_layout.addWidget(self._right_file_edit, 1)
        self._right_browse_btn = QPushButton("📁")
        self._right_browse_btn.setToolTip(self.tr("Browse for right file"))
        self._right_browse_btn.setMaximumWidth(40)
        right_layout.addWidget(self._right_browse_btn)
        selection_layout.addLayout(right_layout)

        selection_group.setLayout(selection_layout)
        layout.addWidget(selection_group)

        # Merge strategy group
        strategy_group = QGroupBox(self.tr("Merge Strategy"))
        strategy_layout = QVBoxLayout()

        self._two_way_radio = QRadioButton(self.tr("2-Way Merge"))
        self._two_way_radio.setToolTip(
            self.tr("Merge two files without base (common for config files)")
        )
        self._two_way_radio.setChecked(True)  # Default to 2-way
        strategy_layout.addWidget(self._two_way_radio)

        self._three_way_radio = QRadioButton(self.tr("3-Way Merge (with base file)"))
        self._three_way_radio.setToolTip(
            self.tr("Merge using a common ancestor/base file (better conflict resolution)")
        )
        strategy_layout.addWidget(self._three_way_radio)

        # Group radio buttons
        self._strategy_group = QButtonGroup()
        self._strategy_group.addButton(self._two_way_radio)
        self._strategy_group.addButton(self._three_way_radio)

        # Base file (only enabled for 3-way merge)
        base_layout = QHBoxLayout()
        base_layout.addWidget(QLabel(self.tr("Base File:")))
        self._base_file_edit = QLineEdit()
        self._base_file_edit.setPlaceholderText(self.tr("Select base file (optional)..."))
        self._base_file_edit.setEnabled(False)
        base_layout.addWidget(self._base_file_edit, 1)
        self._base_browse_btn = QPushButton("📁")
        self._base_browse_btn.setToolTip(self.tr("Browse for base file"))
        self._base_browse_btn.setMaximumWidth(40)
        self._base_browse_btn.setEnabled(False)
        base_layout.addWidget(self._base_browse_btn)
        strategy_layout.addLayout(base_layout)

        strategy_group.setLayout(strategy_layout)
        layout.addWidget(strategy_group)

        # Dialog buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._cancel_btn = QPushButton(self.tr("Cancel"))
        button_layout.addWidget(self._cancel_btn)

        self._merge_btn = QPushButton(self.tr("Start Merge"))
        self._merge_btn.setDefault(True)
        self._merge_btn.setEnabled(False)  # Disabled until files selected
        button_layout.addWidget(self._merge_btn)

        layout.addLayout(button_layout)

    def _connect_signals(self) -> None:
        """Connect signals to slots."""
        self._left_browse_btn.clicked.connect(lambda: self._browse_file(self._left_file_edit))
        self._right_browse_btn.clicked.connect(lambda: self._browse_file(self._right_file_edit))
        self._base_browse_btn.clicked.connect(lambda: self._browse_file(self._base_file_edit))

        self._swap_btn.clicked.connect(self._on_swap)

        self._left_file_edit.textChanged.connect(self._update_merge_button)
        self._right_file_edit.textChanged.connect(self._update_merge_button)

        self._two_way_radio.toggled.connect(self._on_strategy_changed)
        self._three_way_radio.toggled.connect(self._on_strategy_changed)

        self._cancel_btn.clicked.connect(self.reject)
        self._merge_btn.clicked.connect(self._on_merge)

    def _browse_file(self, line_edit: QLineEdit) -> None:
        """
        Open file browser and set selected file path.

        Args:
            line_edit: Line edit to update with selected path
        """
        # Start in repo directory or current working directory
        start_dir = str(self._repo_path) if self._repo_path else str(Path.cwd())

        current_text = line_edit.text().strip()
        if current_text:
            current_path = Path(current_text)
            # If it's a relative path and we have a repo, resolve it
            if not current_path.is_absolute() and self._repo_path:
                current_path = self._repo_path / current_path
            if current_path.exists():
                start_dir = str(current_path.parent)

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("Select File"),
            start_dir,
            self.tr("All Files (*)"),
        )

        if file_path:
            file_path_obj = Path(file_path)

            # If file is inside repo, show relative path
            if self._repo_path:
                try:
                    relative_path = file_path_obj.relative_to(self._repo_path)
                    line_edit.setText(str(relative_path))
                except ValueError:
                    # File is outside repo, use absolute path
                    line_edit.setText(file_path)
            else:
                line_edit.setText(file_path)

    def _on_swap(self) -> None:
        """Swap left and right file paths."""
        left_text = self._left_file_edit.text()
        right_text = self._right_file_edit.text()
        self._left_file_edit.setText(right_text)
        self._right_file_edit.setText(left_text)

    def _on_strategy_changed(self) -> None:
        """Handle merge strategy change (2-Way vs 3-Way)."""
        is_three_way = self._three_way_radio.isChecked()
        self._base_file_edit.setEnabled(is_three_way)
        self._base_browse_btn.setEnabled(is_three_way)

    def _update_merge_button(self) -> None:
        """Update merge button enabled state based on file selection."""
        left_text = self._left_file_edit.text().strip()
        right_text = self._right_file_edit.text().strip()

        # Enable button if both files selected and different
        enabled = bool(left_text and right_text and left_text != right_text)
        self._merge_btn.setEnabled(enabled)

    def _on_merge(self) -> None:
        """Handle merge button click."""
        from PyQt6.QtWidgets import QMessageBox

        left_path = Path(self._left_file_edit.text())
        right_path = Path(self._right_file_edit.text())

        # Convert relative paths to absolute paths (relative to repository root)
        if self._repo_path:
            if not left_path.is_absolute():
                left_path = self._repo_path / left_path
            if not right_path.is_absolute():
                right_path = self._repo_path / right_path

        # Validate left file exists
        if not left_path.exists():
            QMessageBox.warning(
                self,
                self.tr("File Not Found"),
                self.tr("Left file not found:\n{}").format(left_path),
            )
            return

        # Validate right file exists
        if not right_path.exists():
            QMessageBox.warning(
                self,
                self.tr("File Not Found"),
                self.tr("Right file not found:\n{}").format(right_path),
            )
            return

        # Validate base file if 3-way merge
        base_path = None
        if self._three_way_radio.isChecked():
            base_text = self._base_file_edit.text().strip()
            if base_text:
                base_path = Path(base_text)
                # Convert relative path to absolute
                if self._repo_path and not base_path.is_absolute():
                    base_path = self._repo_path / base_path

                if not base_path.exists():
                    reply = QMessageBox.question(
                        self,
                        self.tr("Base File Not Found"),
                        self.tr("Base file not found:\n{}\n\nContinue with 2-way merge?").format(
                            base_path
                        ),
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No,
                    )
                    if reply == QMessageBox.StandardButton.No:
                        return
                    base_path = None

        # Store selected paths (absolute)
        self._left_file = left_path
        self._right_file = right_path
        self._base_file = base_path

        # Accept dialog
        self.accept()

    def get_file_paths(self) -> tuple[Path, Path, Path | None]:
        """
        Get the selected file paths.

        Returns:
            Tuple of (left_path, right_path, base_path)
        """
        return self._left_file, self._right_file, self._base_file
