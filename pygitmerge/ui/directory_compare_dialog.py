# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Directory comparison dialog for comparing two directories."""

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QTreeWidgetItemIterator,
    QVBoxLayout,
)

from pygitmerge.core.directory_compare import (
    DirectoryComparisonResult,
    FileStatus,
    compare_directories,
    get_directory_tree_structure,
)
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog


class DirectoryCompareDialog(BaseDialog):
    """Dialog for comparing two directories recursively."""

    def __init__(
        self,
        git_wrapper: GitWrapper | None = None,
        left_dir: str | Path | None = None,
        right_dir: str | Path | None = None,
        parent=None,
    ):
        """
        Initialize the directory compare dialog.

        Args:
            git_wrapper: Optional GitWrapper instance for repository context
            left_dir: Optional pre-filled left directory path
            right_dir: Optional pre-filled right directory path
            parent: Optional parent widget
        """
        self._git_wrapper = git_wrapper
        self._left_dir = Path(left_dir) if left_dir else None
        self._right_dir = Path(right_dir) if right_dir else None
        self._comparison_result: DirectoryComparisonResult | None = None
        self._repo_path = Path(git_wrapper.repo_path) if git_wrapper else None

        # Initialize base dialog with logging
        super().__init__(
            parent,
            left_dir=str(left_dir) if left_dir else None,
            right_dir=str(right_dir) if right_dir else None,
        )

        self._setup_ui()
        self._connect_signals()

        # Pre-fill directories if provided
        if self._left_dir:
            self._left_dir_edit.setText(str(self._left_dir))
        if self._right_dir:
            self._right_dir_edit.setText(str(self._right_dir))

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Compare Directories"))
        self.setMinimumSize(800, 600)
        self.resize(1000, 700)

        layout = QVBoxLayout(self)

        # Directory selection group
        selection_group = QGroupBox(self.tr("Directories to Compare"))
        selection_layout = QVBoxLayout()

        # Left directory
        left_layout = QHBoxLayout()
        left_layout.addWidget(QLabel(self.tr("Left Directory:")))
        self._left_dir_edit = QLineEdit()
        self._left_dir_edit.setPlaceholderText(self.tr("Select a directory..."))
        left_layout.addWidget(self._left_dir_edit, 1)
        self._left_browse_btn = QPushButton("📁")
        self._left_browse_btn.setToolTip(self.tr("Browse for directory"))
        self._left_browse_btn.setMaximumWidth(40)
        left_layout.addWidget(self._left_browse_btn)
        selection_layout.addLayout(left_layout)

        # Swap button
        swap_layout = QHBoxLayout()
        swap_layout.addStretch()
        self._swap_btn = QPushButton(self.tr("⇄ Swap"))
        self._swap_btn.setToolTip(self.tr("Swap left and right directories"))
        swap_layout.addWidget(self._swap_btn)
        swap_layout.addStretch()
        selection_layout.addLayout(swap_layout)

        # Right directory
        right_layout = QHBoxLayout()
        right_layout.addWidget(QLabel(self.tr("Right Directory:")))
        self._right_dir_edit = QLineEdit()
        self._right_dir_edit.setPlaceholderText(self.tr("Select a directory..."))
        right_layout.addWidget(self._right_dir_edit, 1)
        self._right_browse_btn = QPushButton("📁")
        self._right_browse_btn.setToolTip(self.tr("Browse for directory"))
        self._right_browse_btn.setMaximumWidth(40)
        right_layout.addWidget(self._right_browse_btn)
        selection_layout.addLayout(right_layout)

        selection_group.setLayout(selection_layout)
        layout.addWidget(selection_group)

        # Filter panel
        filter_group = QGroupBox(self.tr("Show Files"))
        filter_layout = QHBoxLayout()

        self._show_identical = QCheckBox(self.tr("✓ Identical"))
        self._show_identical.setChecked(True)
        self._show_identical.setToolTip(
            self.tr("Show files that are identical in both directories")
        )
        filter_layout.addWidget(self._show_identical)

        self._show_modified = QCheckBox(self.tr("≠ Modified"))
        self._show_modified.setChecked(True)
        self._show_modified.setToolTip(self.tr("Show files that are different"))
        filter_layout.addWidget(self._show_modified)

        self._show_timestamp_only = QCheckBox(self.tr("⊗ Timestamp-Only"))
        self._show_timestamp_only.setChecked(True)
        self._show_timestamp_only.setToolTip(self.tr("Show files with only timestamp changes"))
        filter_layout.addWidget(self._show_timestamp_only)

        self._show_only_left = QCheckBox(self.tr("← Only in Left"))
        self._show_only_left.setChecked(True)
        self._show_only_left.setToolTip(self.tr("Show files that only exist in left directory"))
        filter_layout.addWidget(self._show_only_left)

        self._show_only_right = QCheckBox(self.tr("→ Only in Right"))
        self._show_only_right.setChecked(True)
        self._show_only_right.setToolTip(self.tr("Show files that only exist in right directory"))
        filter_layout.addWidget(self._show_only_right)

        filter_layout.addStretch()
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)

        # Tree view
        self._tree_widget = QTreeWidget()
        self._tree_widget.setHeaderLabels(
            [self.tr("Name"), self.tr("Status"), self.tr("Size (Left)"), self.tr("Size (Right)")]
        )
        self._tree_widget.setAlternatingRowColors(True)
        self._tree_widget.setSortingEnabled(True)
        self._tree_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        layout.addWidget(self._tree_widget, 1)

        # Statistics footer
        stats_layout = QHBoxLayout()
        self._stats_label = QLabel(self.tr("Ready to compare"))
        stats_layout.addWidget(self._stats_label)
        stats_layout.addStretch()
        layout.addLayout(stats_layout)

        # Dialog buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._close_btn = QPushButton(self.tr("Close"))
        button_layout.addWidget(self._close_btn)

        self._compare_btn = QPushButton(self.tr("Compare"))
        self._compare_btn.setDefault(True)
        self._compare_btn.setEnabled(False)
        button_layout.addWidget(self._compare_btn)

        layout.addLayout(button_layout)

    def _connect_signals(self) -> None:
        """Connect signal handlers."""
        self._left_browse_btn.clicked.connect(self._on_browse_left)
        self._right_browse_btn.clicked.connect(self._on_browse_right)
        self._swap_btn.clicked.connect(self._on_swap)
        self._compare_btn.clicked.connect(self._on_compare)
        self._close_btn.clicked.connect(self.reject)

        # Enable compare button when both directories are selected
        self._left_dir_edit.textChanged.connect(self._update_compare_button)
        self._right_dir_edit.textChanged.connect(self._update_compare_button)

        # Filter checkboxes
        self._show_identical.stateChanged.connect(self._apply_filters)
        self._show_modified.stateChanged.connect(self._apply_filters)
        self._show_timestamp_only.stateChanged.connect(self._apply_filters)
        self._show_only_left.stateChanged.connect(self._apply_filters)
        self._show_only_right.stateChanged.connect(self._apply_filters)

        # Context menu for tree items
        self._tree_widget.customContextMenuRequested.connect(self._on_tree_context_menu)

    def _on_browse_left(self) -> None:
        """Browse for left directory."""
        self._browse_directory(self._left_dir_edit)

    def _on_browse_right(self) -> None:
        """Browse for right directory."""
        self._browse_directory(self._right_dir_edit)

    def _browse_directory(self, line_edit: QLineEdit) -> None:
        """
        Open directory dialog and set selected directory path.

        Args:
            line_edit: Line edit to set the selected directory path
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
                start_dir = str(current_path)

        dir_path = QFileDialog.getExistingDirectory(
            self,
            self.tr("Select Directory"),
            start_dir,
            QFileDialog.Option.ShowDirsOnly,
        )

        if dir_path:
            dir_path_obj = Path(dir_path)

            # If directory is inside repo, show relative path
            if self._repo_path:
                try:
                    relative_path = dir_path_obj.relative_to(self._repo_path)
                    line_edit.setText(str(relative_path))
                except ValueError:
                    # Directory is outside repo, use absolute path
                    line_edit.setText(dir_path)
            else:
                line_edit.setText(dir_path)

    def _on_swap(self) -> None:
        """Swap left and right directory paths."""
        left_text = self._left_dir_edit.text()
        right_text = self._right_dir_edit.text()
        self._left_dir_edit.setText(right_text)
        self._right_dir_edit.setText(left_text)

    def _update_compare_button(self) -> None:
        """Enable/disable compare button based on directory selection."""
        left_text = self._left_dir_edit.text().strip()
        right_text = self._right_dir_edit.text().strip()

        # Enable if both directories are selected and they're different
        enabled = bool(left_text and right_text and left_text != right_text)
        self._compare_btn.setEnabled(enabled)

    def _on_compare(self) -> None:
        """Handle compare button click."""
        left_path = Path(self._left_dir_edit.text())
        right_path = Path(self._right_dir_edit.text())

        # Convert relative paths to absolute paths (relative to repository root)
        if self._repo_path:
            if not left_path.is_absolute():
                left_path = self._repo_path / left_path
            if not right_path.is_absolute():
                right_path = self._repo_path / right_path

        # Validate directories exist
        if not left_path.exists():
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Directory Not Found"),
                self.tr("Left directory not found:\n{path}").format(path=left_path),
            )
            return

        if not right_path.exists():
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Directory Not Found"),
                self.tr("Right directory not found:\n{path}").format(path=right_path),
            )
            return

        if not left_path.is_dir():
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Invalid Path"),
                self.tr("Left path is not a directory:\n{path}").format(path=left_path),
            )
            return

        if not right_path.is_dir():
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Invalid Path"),
                self.tr("Right path is not a directory:\n{path}").format(path=right_path),
            )
            return

        # Perform comparison
        try:
            self._comparison_result = compare_directories(left_path, right_path)
            self._populate_tree()
            self._update_statistics()
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.critical(
                self,
                self.tr("Comparison Error"),
                self.tr("Error comparing directories:\n{error}").format(error=e),
            )

    def _populate_tree(self) -> None:
        """Populate tree widget with comparison results."""
        if not self._comparison_result:
            return

        self._tree_widget.clear()

        # Get tree structure
        tree = get_directory_tree_structure(self._comparison_result)

        # Build tree widget
        self._build_tree_items(tree, None)

        # Expand all items
        self._tree_widget.expandAll()

        # Resize columns to content
        for i in range(self._tree_widget.columnCount()):
            self._tree_widget.resizeColumnToContents(i)

    def _build_tree_items(self, tree: dict, parent: QTreeWidgetItem | None) -> None:
        """
        Recursively build tree widget items.

        Args:
            tree: Tree structure dict
            parent: Parent tree widget item (None for root)
        """
        for name, content in sorted(tree.items()):
            if name.startswith("_"):
                continue

            node_type = content.get("_type")

            if node_type == "file":
                # File node
                result = content["_result"]
                item = QTreeWidgetItem(parent or self._tree_widget)
                item.setText(0, name)
                item.setData(0, Qt.ItemDataRole.UserRole, result)

                # Set status
                status_text, color = self._get_status_display(result.status)
                item.setText(1, status_text)
                item.setForeground(1, QBrush(color))

                # Set sizes
                if result.left_size is not None:
                    item.setText(2, self._format_size(result.left_size))
                if result.right_size is not None:
                    item.setText(3, self._format_size(result.right_size))

            elif node_type == "directory":
                # Directory node
                item = QTreeWidgetItem(parent or self._tree_widget)
                item.setText(0, f"📁 {name}")
                item.setData(0, Qt.ItemDataRole.UserRole, None)  # No file result for directories

                # Recursively add children
                self._build_tree_items(content, item)

    def _get_status_display(self, status: FileStatus) -> tuple[str, QColor]:
        """
        Get display text and color for status.

        Args:
            status: File status

        Returns:
            Tuple of (status_text, color)
        """
        if status == FileStatus.IDENTICAL:
            return self.tr("✓ Identical"), QColor(0, 150, 0)  # Green
        elif status == FileStatus.MODIFIED:
            return self.tr("≠ Modified"), QColor(200, 150, 0)  # Yellow/Orange
        elif status == FileStatus.ONLY_LEFT:
            return self.tr("← Only in Left"), QColor(0, 100, 200)  # Blue
        elif status == FileStatus.ONLY_RIGHT:
            return self.tr("→ Only in Right"), QColor(200, 100, 0)  # Orange
        else:
            return self.tr("Unknown"), QColor(128, 128, 128)  # Gray

    def _format_size(self, size: int) -> str:
        """
        Format file size in human-readable format.

        Args:
            size: Size in bytes

        Returns:
            Formatted size string
        """
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        else:
            return f"{size / (1024 * 1024 * 1024):.1f} GB"

    def _update_statistics(self) -> None:
        """Update statistics label."""
        if not self._comparison_result:
            self._stats_label.setText(self.tr("Ready to compare"))
            return

        stats_text = self.tr(
            "Total: {total} files  |  "
            "✓ {identical} identical  |  "
            "≠ {modified} modified  |  "
            "← {only_left} only left  |  "
            "→ {only_right} only right"
        ).format(
            total=len(self._comparison_result.files),
            identical=self._comparison_result.identical_count,
            modified=self._comparison_result.modified_count,
            only_left=self._comparison_result.only_left_count,
            only_right=self._comparison_result.only_right_count,
        )
        self._stats_label.setText(stats_text)

    def _apply_filters(self) -> None:
        """Apply filter checkboxes to tree view."""
        if not self._comparison_result:
            return

        # Get filter states
        show_identical = self._show_identical.isChecked()
        show_modified = self._show_modified.isChecked()
        show_timestamp_only = self._show_timestamp_only.isChecked()
        show_only_left = self._show_only_left.isChecked()
        show_only_right = self._show_only_right.isChecked()

        # Iterate through all items
        iterator = QTreeWidgetItemIterator(
            self._tree_widget, QTreeWidgetItemIterator.IteratorFlag.All
        )
        while iterator.value():
            item = iterator.value()
            result = item.data(0, Qt.ItemDataRole.UserRole)

            if result:  # File item
                # Determine if item should be visible
                visible = False
                if (
                    result.status == FileStatus.IDENTICAL
                    and show_identical
                    or result.status == FileStatus.MODIFIED
                    and show_modified
                    or result.status == FileStatus.TIMESTAMP_ONLY_CHANGE
                    and show_timestamp_only
                    or result.status == FileStatus.ONLY_LEFT
                    and show_only_left
                    or result.status == FileStatus.ONLY_RIGHT
                    and show_only_right
                ):
                    visible = True

                item.setHidden(not visible)

            iterator += 1

    def _on_tree_context_menu(self, position) -> None:
        """
        Handle context menu on tree widget.

        Args:
            position: Position of context menu request
        """
        item = self._tree_widget.itemAt(position)
        if not item:
            return

        result = item.data(0, Qt.ItemDataRole.UserRole)
        if not result:
            # Directory item, no context menu
            return

        from PyQt6.QtWidgets import QMenu

        menu = QMenu(self)

        # View Diff action (for modified files or files in both dirs)
        if result.status in [FileStatus.MODIFIED, FileStatus.IDENTICAL]:
            view_diff_action = menu.addAction(self.tr("View Diff"))
            view_diff_action.triggered.connect(lambda: self._view_diff(result))

        # Copy actions
        if result.left_path and result.right_path:
            menu.addSeparator()
            copy_to_right = menu.addAction(self.tr("Copy to Right →"))
            copy_to_right.triggered.connect(
                lambda: self._copy_file(result.left_path, result.right_path)
            )
            copy_to_left = menu.addAction(self.tr("Copy to Left ←"))
            copy_to_left.triggered.connect(
                lambda: self._copy_file(result.right_path, result.left_path)
            )
        elif result.left_path:
            menu.addSeparator()
            copy_to_right = menu.addAction(self.tr("Copy to Right →"))
            # Determine target path
            target = self._comparison_result.right_dir / result.relative_path
            copy_to_right.triggered.connect(lambda: self._copy_file(result.left_path, target))
        elif result.right_path:
            menu.addSeparator()
            copy_to_left = menu.addAction(self.tr("Copy to Left ←"))
            # Determine target path
            target = self._comparison_result.left_dir / result.relative_path
            copy_to_left.triggered.connect(lambda: self._copy_file(result.right_path, target))

        menu.exec(self._tree_widget.viewport().mapToGlobal(position))

    def _view_diff(self, result) -> None:
        """
        Open file comparison dialog for this file.

        Args:
            result: FileComparisonResult
        """
        if not result.left_path or not result.right_path:
            return

        from PyQt6.QtWidgets import QDialog, QMessageBox

        from pygitmerge.ui.file_compare_dialog import FileCompareDialog

        # Open FileCompareDialog with these files
        # Note: We don't have git_wrapper here, so pass None
        dialog = FileCompareDialog(
            git_wrapper=None,
            left_file=result.left_path,
            right_file=result.right_path,
            parent=self,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        # User clicked Compare - get file paths and options
        left_path, right_path = dialog.get_file_paths()
        options = dialog.get_comparison_options()

        # Read file contents
        try:
            with open(left_path, encoding="utf-8") as f:
                left_content = f.read()
        except UnicodeDecodeError:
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
            QMessageBox.warning(
                self,
                self.tr("Error Reading File"),
                self.tr("Could not read {path}:\n{error}").format(path=right_path, error=e),
            )
            return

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
        diff_dialog.exec()

    def _copy_file(self, source: Path, target: Path) -> None:
        """
        Copy file from source to target.

        Args:
            source: Source file path
            target: Target file path
        """
        import shutil

        from PyQt6.QtWidgets import QMessageBox

        # Confirm with user
        reply = QMessageBox.question(
            self,
            self.tr("Confirm Copy"),
            self.tr("Copy file:\n\nFrom: {source}\nTo: {target}\n\nContinue?").format(
                source=source, target=target
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Create target directory if needed
                target.parent.mkdir(parents=True, exist_ok=True)

                # Copy file
                shutil.copy2(source, target)

                QMessageBox.information(
                    self,
                    self.tr("Success"),
                    self.tr("File copied successfully to:\n{path}").format(path=target),
                )

                # Re-run comparison
                self._on_compare()

            except Exception as e:
                QMessageBox.critical(
                    self,
                    self.tr("Copy Error"),
                    self.tr("Error copying file:\n{error}").format(error=e),
                )

    def get_comparison_result(self) -> DirectoryComparisonResult | None:
        """
        Get the comparison result.

        Returns:
            DirectoryComparisonResult or None if no comparison was done
        """
        return self._comparison_result
