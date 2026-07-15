# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""File comparison dialog for comparing two Git-versioned files."""

from pathlib import Path

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog


class FileCompareDialog(BaseDialog):
    """Dialog for comparing two Git-versioned files."""

    def __init__(
        self,
        git_wrapper: GitWrapper,
        left_file: str | Path | None = None,
        right_file: str | Path | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize the file compare dialog.

        Args:
            git_wrapper: GitWrapper instance for the repository
            left_file: Optional pre-filled left file path
            right_file: Optional pre-filled right file path
            parent: Optional parent widget
        """
        self._git_wrapper = git_wrapper
        self._left_file = Path(left_file) if left_file else None
        self._right_file = Path(right_file) if right_file else None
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

        # Load recent comparisons
        self._load_recent_comparisons()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Compare Files"))
        self.setMinimumSize(600, 450)
        self.resize(650, 500)

        layout = QVBoxLayout(self)

        # File selection group
        selection_group = QGroupBox(self.tr("Files to Compare (Git-versioned only)"))
        selection_layout = QVBoxLayout()

        # Left file
        left_layout = QHBoxLayout()
        left_layout.addWidget(QLabel(self.tr("Left File:")))
        self._left_file_edit = QLineEdit()
        self._left_file_edit.setPlaceholderText(self.tr("Select a file..."))
        left_layout.addWidget(self._left_file_edit, 1)
        self._left_browse_btn = QPushButton("📁")
        self._left_browse_btn.setToolTip(self.tr("Browse for file"))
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
        self._right_file_edit.setPlaceholderText(self.tr("Select a file..."))
        right_layout.addWidget(self._right_file_edit, 1)
        self._right_browse_btn = QPushButton("📁")
        self._right_browse_btn.setToolTip(self.tr("Browse for file"))
        self._right_browse_btn.setMaximumWidth(40)
        right_layout.addWidget(self._right_browse_btn)
        selection_layout.addLayout(right_layout)

        selection_group.setLayout(selection_layout)
        layout.addWidget(selection_group)

        # Options group
        options_group = QGroupBox(self.tr("Options"))
        options_layout = QVBoxLayout()

        self._ignore_whitespace_check = QCheckBox(self.tr("Normalize whitespace"))
        self._ignore_whitespace_check.setToolTip(
            self.tr(
                "Remove whitespace differences (strips leading/trailing, collapses multiple spaces)"
            )
        )
        options_layout.addWidget(self._ignore_whitespace_check)

        self._ignore_case_check = QCheckBox(self.tr("Normalize case"))
        self._ignore_case_check.setToolTip(
            self.tr("Remove case differences (converts to lowercase before comparison)")
        )
        options_layout.addWidget(self._ignore_case_check)

        self._ignore_comments_check = QCheckBox(self.tr("Remove comments"))
        self._ignore_comments_check.setToolTip(
            self.tr("Remove comment-only lines before comparison")
        )
        options_layout.addWidget(self._ignore_comments_check)

        # Syntax highlighting dropdown
        syntax_layout = QFormLayout()
        self._syntax_combo = QComboBox()
        self._syntax_combo.addItem(self.tr("Auto-detect"))
        self._syntax_combo.addItems(
            [
                "Python",
                "JavaScript",
                "TypeScript",
                "C++",
                "C",
                "Java",
                "Go",
                "Rust",
                "HTML",
                "CSS",
                "JSON",
                "XML",
                "Markdown",
            ]
        )
        self._syntax_combo.addItem(self.tr("Plain Text"))
        syntax_layout.addRow(self.tr("Syntax highlighting:"), self._syntax_combo)
        options_layout.addLayout(syntax_layout)

        options_group.setLayout(options_layout)
        layout.addWidget(options_group)

        # Recent comparisons group
        recent_group = QGroupBox(self.tr("Recent Comparisons"))
        recent_layout = QVBoxLayout()

        self._recent_list = QListWidget()
        self._recent_list.setMaximumHeight(120)
        self._recent_list.setToolTip(self.tr("Click to load files, double-click to compare"))
        recent_layout.addWidget(self._recent_list)

        clear_layout = QHBoxLayout()
        clear_layout.addStretch()
        self._clear_recent_btn = QPushButton(self.tr("Clear History"))
        self._clear_recent_btn.setMaximumWidth(120)
        clear_layout.addWidget(self._clear_recent_btn)
        recent_layout.addLayout(clear_layout)

        recent_group.setLayout(recent_layout)
        layout.addWidget(recent_group)

        # Dialog buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._cancel_btn = QPushButton(self.tr("Cancel"))
        button_layout.addWidget(self._cancel_btn)

        self._compare_btn = QPushButton(self.tr("Compare"))
        self._compare_btn.setDefault(True)
        self._compare_btn.setEnabled(False)  # Disabled until both files selected
        button_layout.addWidget(self._compare_btn)

        layout.addLayout(button_layout)

    def _connect_signals(self) -> None:
        """Connect signal handlers."""
        self._left_browse_btn.clicked.connect(self._on_browse_left)
        self._right_browse_btn.clicked.connect(self._on_browse_right)
        self._swap_btn.clicked.connect(self._on_swap)
        self._compare_btn.clicked.connect(self._on_compare)
        self._cancel_btn.clicked.connect(self.reject)

        # Recent comparisons signals
        self._recent_list.itemClicked.connect(self._on_recent_clicked)
        self._recent_list.itemDoubleClicked.connect(self._on_recent_double_clicked)
        self._clear_recent_btn.clicked.connect(self._clear_recent_comparisons)

        # Enable compare button when both files are selected
        self._left_file_edit.textChanged.connect(self._update_compare_button)
        self._right_file_edit.textChanged.connect(self._update_compare_button)

    def _on_browse_left(self) -> None:
        """Browse for left file."""
        self._browse_file(self._left_file_edit)

    def _on_browse_right(self) -> None:
        """Browse for right file."""
        self._browse_file(self._right_file_edit)

    def _browse_file(self, line_edit: QLineEdit) -> None:
        """
        Open file dialog and set selected file path.

        Args:
            line_edit: Line edit to set the selected file path
        """
        # Start in repo directory or last selected directory
        start_dir = str(self._repo_path) if self._repo_path else ""
        if line_edit.text():
            current_path = Path(line_edit.text())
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

    def _update_compare_button(self) -> None:
        """Enable/disable compare button based on file selection."""
        left_text = self._left_file_edit.text().strip()
        right_text = self._right_file_edit.text().strip()

        # Enable if both files are selected and they're different
        enabled = bool(left_text and right_text and left_text != right_text)
        self._compare_btn.setEnabled(enabled)

    def _on_compare(self) -> None:
        """Handle compare button click."""
        left_path = Path(self._left_file_edit.text())
        right_path = Path(self._right_file_edit.text())

        # Convert relative paths to absolute paths (relative to repository root)
        if self._repo_path:
            if not left_path.is_absolute():
                left_path = self._repo_path / left_path
            if not right_path.is_absolute():
                right_path = self._repo_path / right_path

        # Validate files exist
        if not left_path.exists():
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("File Not Found"),
                self.tr("Left file not found:\n{path}").format(path=left_path),
            )
            return

        if not right_path.exists():
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("File Not Found"),
                self.tr("Right file not found:\n{path}").format(path=right_path),
            )
            return

        # Update the line edits with absolute paths for consistency
        self._left_file_edit.setText(str(left_path))
        self._right_file_edit.setText(str(right_path))

        # Read file contents
        try:
            with open(left_path, encoding="utf-8") as f:
                left_content = f.read()
        except UnicodeDecodeError:
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Binary File"),
                self.tr(
                    "Cannot compare binary file:\n{path}\n\n"
                    "Text comparison is only supported for text files."
                ).format(path=left_path),
            )
            return
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Error Reading File"),
                self.tr("Could not read {path}:\n{error}").format(path=left_path, error=e),
            )
            return

        try:
            with open(right_path, encoding="utf-8") as f:
                right_content = f.read()
        except UnicodeDecodeError:
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Binary File"),
                self.tr(
                    "Cannot compare binary file:\n{path}\n\n"
                    "Text comparison is only supported for text files."
                ).format(path=right_path),
            )
            return
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Error Reading File"),
                self.tr("Could not read {path}:\n{error}").format(path=right_path, error=e),
            )
            return

        # Get comparison options
        options = self.get_comparison_options()

        # Apply preprocessing based on options
        from pygitmerge.core.diff_preprocessing import (
            detect_language_from_filename,
            preprocess_for_diff,
        )

        # Detect language if needed for comment removal
        language = None
        if options["ignore_comments"]:
            language = detect_language_from_filename(str(right_path))
            if not language and options["syntax_mode"] != "Auto-detect":
                language = options["syntax_mode"].lower()

        # Preprocess both contents with same options
        if any(
            [
                options["ignore_whitespace"],
                options["ignore_case"],
                options["ignore_comments"],
            ]
        ):
            left_content = preprocess_for_diff(
                left_content,
                ignore_whitespace=options["ignore_whitespace"],
                ignore_case=options["ignore_case"],
                ignore_comments=options["ignore_comments"],
                language=language,
            )
            right_content = preprocess_for_diff(
                right_content,
                ignore_whitespace=options["ignore_whitespace"],
                ignore_case=options["ignore_case"],
                ignore_comments=options["ignore_comments"],
                language=language,
            )

        # Open UnifiedDiffDialog
        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog

        diff_dialog = UnifiedDiffDialog(
            left_content=left_content,
            right_content=right_content,
            left_label=str(left_path.name),
            right_label=str(right_path.name),
            parent=self,
        )

        # Save to recent comparisons before opening diff
        self._save_recent_comparison(left_path, right_path)

        diff_dialog.exec()

        # Close the file compare dialog after viewing diff
        self.accept()

    def get_comparison_options(self) -> dict:
        """
        Get the selected comparison options.

        Returns:
            Dictionary with comparison options
        """
        return {
            "ignore_whitespace": self._ignore_whitespace_check.isChecked(),
            "ignore_case": self._ignore_case_check.isChecked(),
            "ignore_comments": self._ignore_comments_check.isChecked(),
            "syntax_mode": self._syntax_combo.currentText(),
        }

    def get_file_paths(self) -> tuple[Path, Path]:
        """
        Get the selected file paths.

        Returns:
            Tuple of (left_path, right_path)
        """
        return (
            Path(self._left_file_edit.text()),
            Path(self._right_file_edit.text()),
        )

    def _load_recent_comparisons(self) -> None:
        """Load recent comparisons from settings."""
        import json

        from PyQt6.QtCore import QSettings

        self._recent_list.clear()
        settings = QSettings()
        recent_json = settings.value("file_compare/recent_comparisons", "[]")

        try:
            recent = json.loads(recent_json)
            for item in recent:
                left = item.get("left", "")
                right = item.get("right", "")
                if left and right:
                    left_name = Path(left).name
                    right_name = Path(right).name
                    display_text = f"{left_name} ↔ {right_name}"
                    self._recent_list.addItem(display_text)
        except (json.JSONDecodeError, TypeError):
            # Invalid JSON or settings, ignore
            pass

    def _save_recent_comparison(self, left_path: Path, right_path: Path) -> None:
        """
        Save comparison to recent list.

        Args:
            left_path: Path to left file
            right_path: Path to right file
        """
        import json
        from datetime import datetime

        from PyQt6.QtCore import QSettings

        settings = QSettings()
        recent_json = settings.value("file_compare/recent_comparisons", "[]")

        try:
            recent = json.loads(recent_json)
        except (json.JSONDecodeError, TypeError):
            recent = []

        # Create new entry
        new_entry = {
            "left": str(left_path),
            "right": str(right_path),
            "timestamp": datetime.now().isoformat(),
        }

        # Remove duplicate if exists (same file pair)
        recent = [
            item
            for item in recent
            if not (item.get("left") == str(left_path) and item.get("right") == str(right_path))
        ]

        # Add to beginning
        recent.insert(0, new_entry)

        # Keep only last 10
        recent = recent[:10]

        # Save back to settings
        settings.setValue("file_compare/recent_comparisons", json.dumps(recent))

        # Refresh UI
        self._load_recent_comparisons()

    def _on_recent_clicked(self, item) -> None:
        """
        Load files from recent comparison when clicked.

        Args:
            item: QListWidgetItem that was clicked
        """
        import json

        from PyQt6.QtCore import QSettings

        # Get index of clicked item
        index = self._recent_list.row(item)

        # Load from settings
        settings = QSettings()
        recent_json = settings.value("file_compare/recent_comparisons", "[]")

        try:
            recent = json.loads(recent_json)
            if 0 <= index < len(recent):
                entry = recent[index]
                left_path = entry.get("left", "")
                right_path = entry.get("right", "")

                if left_path and right_path:
                    # Load into file pickers
                    self._left_file_edit.setText(left_path)
                    self._right_file_edit.setText(right_path)
        except (json.JSONDecodeError, TypeError, IndexError):
            pass

    def _on_recent_double_clicked(self, item) -> None:
        """
        Load files and start comparison when double-clicked.

        Args:
            item: QListWidgetItem that was double-clicked
        """
        # First load the files
        self._on_recent_clicked(item)

        # Then trigger comparison if both files are loaded
        if self._compare_btn.isEnabled():
            self._on_compare()

    def _clear_recent_comparisons(self) -> None:
        """Clear recent comparisons history."""
        from PyQt6.QtCore import QSettings

        settings = QSettings()
        settings.setValue("file_compare/recent_comparisons", "[]")
        self._recent_list.clear()
