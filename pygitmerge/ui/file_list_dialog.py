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
Dialog for viewing and managing large file lists.

Provides search, filter, and sort capabilities for large file lists
in the Changes tab (conflicts, unstaged, staged).
"""

from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMenu,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.changes import FileChange, FileStatus
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors


class DiscardConfirmationDialog(BaseDialog):
    """
    Dialog for confirming discard operation on multiple files.

    Features:
    - Scrollable list of files to be discarded
    - Shows which files will be reverted to HEAD vs deleted (untracked)
    - File count display
    - Checkbox for "Discard all without further confirmation"
    - Yes/No buttons
    """

    def __init__(
        self,
        file_changes: list[FileChange] | None = None,
        file_paths: list[Path] | None = None,
        parent=None,
    ):
        """
        Initialize discard confirmation dialog.

        Args:
            file_changes: List of FileChange objects to discard (preferred)
            file_paths: List of file paths to discard (legacy, treated as modified)
            parent: Parent widget
        """
        super().__init__(parent)

        # Support both old (file_paths) and new (file_changes) API
        if file_changes is not None:
            self._file_changes = file_changes
        elif file_paths is not None:
            # Legacy: create FileChange objects assuming modified status
            self._file_changes = [
                FileChange(path=p, status=FileStatus.MODIFIED) for p in file_paths
            ]
        else:
            self._file_changes = []

        self._skip_individual_confirmation = False

        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Discard Changes"))
        self.resize(600, 450)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Separate files by type
        revert_files = [fc for fc in self._file_changes if fc.status != FileStatus.UNTRACKED]
        delete_files = [fc for fc in self._file_changes if fc.status == FileStatus.UNTRACKED]

        total_count = len(self._file_changes)

        # Header with warning message using centralized colors
        colors = get_diff_colors()
        warning_color = colors.WARNING_FG.name()
        header_label = QLabel(
            self.tr(
                "Are you sure you want to discard changes to {count} file(s)?\n\n"
                "This action cannot be undone."
            ).format(count=total_count)
        )
        header_label.setWordWrap(True)
        header_label.setStyleSheet(
            f"font-weight: bold; color: {warning_color}; background: transparent;"
        )
        layout.addWidget(header_label)

        # Scrollable file list
        self._file_list = QListWidget()
        self._file_list.setSelectionMode(QListWidget.SelectionMode.NoSelection)

        # Add revert files section
        if revert_files:
            self._file_list.addItem(
                self.tr("Revert to HEAD ({count}):").format(count=len(revert_files))
            )
            for fc in revert_files:
                self._file_list.addItem(f"  • {fc.path}")

        # Add delete files section
        if delete_files:
            if revert_files:
                self._file_list.addItem("")  # Spacer
            self._file_list.addItem(
                self.tr("Delete (untracked files) ({count}):").format(count=len(delete_files))
            )
            for fc in delete_files:
                self._file_list.addItem(f"  • {fc.path}")

        layout.addWidget(self._file_list)

        # Checkbox for skipping individual confirmation (only for multiple files)
        if total_count > 1:
            self._checkbox = QCheckBox(self.tr("Discard all without further confirmation"))
            self._checkbox.setChecked(False)
            self._checkbox.setToolTip(
                self.tr(
                    "If checked, all files will be discarded without asking for confirmation for each file"
                )
            )
            layout.addWidget(self._checkbox)
        else:
            self._checkbox = None

        # Button layout
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._no_button = QPushButton(self.tr("No"))
        self._no_button.clicked.connect(self.reject)
        button_layout.addWidget(self._no_button)

        self._yes_button = QPushButton(self.tr("Yes"))
        self._yes_button.triggered = self._on_yes
        self._yes_button.clicked.connect(self._on_yes)
        self._yes_button.setDefault(False)  # No is the safe default
        button_layout.addWidget(self._yes_button)

        layout.addLayout(button_layout)

    def _on_yes(self):
        """Handle Yes button click."""
        if self._checkbox:
            self._skip_individual_confirmation = self._checkbox.isChecked()
        self.accept()

    def skip_individual_confirmation(self) -> bool:
        """Return whether to skip individual file confirmation."""
        return self._skip_individual_confirmation

    def get_file_changes(self) -> list[FileChange]:
        """Return the list of FileChange objects to discard."""
        return self._file_changes


class FileListDialog(BaseDialog):
    """
    Dialog for viewing and managing large file lists.

    Supports three modes:
    - conflicts: Show conflict files with resolve option
    - unstaged: Show unstaged files with stage options
    - staged: Show staged files with unstage options

    Features:
    - Search/filter files by name or path
    - Sort files by different criteria
    - Detailed file information (size, modified date)
    - Bulk operations (stage/unstage multiple files)
    - Context menu for file operations
    - Keyboard shortcuts for power users
    """

    # Signals
    stage_files_requested = pyqtSignal(list)  # list[Path]
    unstage_files_requested = pyqtSignal(list)  # list[Path]
    resolve_conflict_requested = pyqtSignal(Path)
    compare_file_requested = pyqtSignal(Path, str, str)  # file, left_ref, right_ref
    view_file_comparison_requested = pyqtSignal(Path, str)  # path, status
    compare_with_version_requested = pyqtSignal(Path)
    compare_with_staged_requested = pyqtSignal(Path)
    view_file_content_requested = pyqtSignal(
        Path, str
    )  # path, version ("HEAD", "STAGED", "WORKDIR")
    restore_conflict_requested = pyqtSignal(Path)
    open_in_editor_requested = pyqtSignal(Path)
    add_to_gitignore_requested = pyqtSignal(Path)
    discard_changes_requested = pyqtSignal(object)  # FileChange
    discard_changes_bulk_requested = pyqtSignal(list)  # list[FileChange] - no per-file confirmation
    stash_file_requested = pyqtSignal(Path)
    view_file_history_requested = pyqtSignal(Path)  # emitted when user wants to view file history
    files_updated = pyqtSignal()  # Emitted after operations

    # Status colors (matching FileListWidget)
    STATUS_COLORS = {
        FileStatus.MODIFIED: QColor("#f9826c"),  # Orange
        FileStatus.ADDED: QColor("#34d058"),  # Green
        FileStatus.DELETED: QColor("#d73a49"),  # Red
        FileStatus.RENAMED: QColor("#0366d6"),  # Blue
        FileStatus.UNTRACKED: QColor("#6a737d"),  # Gray
        FileStatus.CONFLICTED: QColor("#d73a49"),  # Red
    }

    def __init__(
        self,
        mode: str,
        files: list[FileChange],
        git_wrapper: GitWrapper,
        parent=None,
    ):
        """
        Initialize file list dialog.

        Args:
            mode: One of "conflicts", "unstaged", "staged"
            files: List of FileChange objects to display
            git_wrapper: GitWrapper instance
            parent: Parent widget
        """
        self._mode = mode
        self._all_files = files
        self._filtered_files = files.copy()
        self._git_wrapper = git_wrapper
        self._current_search = ""
        self._show_restore_conflict_callback = None
        self._hide_timestamp_only = False  # Filter state for timestamp-only files
        self._hide_line_ending_only = False  # Filter state for line-ending-only files

        super().__init__(parent, mode=mode, file_count=len(files))

        # Debounce timer for search
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(300)  # 300ms debounce
        self._search_timer.timeout.connect(self._apply_search_filter)

        self._setup_ui()
        self._setup_shortcuts()
        self._load_file_info()
        self._update_table()
        self._update_statistics()

    def _setup_ui(self):
        """Setup dialog UI."""
        # Window configuration
        mode_titles = {
            "conflicts": self.tr("Conflicts"),
            "unstaged": self.tr("Unstaged Changes"),
            "staged": self.tr("Staged Changes"),
        }
        title = mode_titles.get(self._mode, self.tr("Files"))
        file_count = len(self._all_files)
        self.setWindowTitle(
            self.tr("{title} ({count} files)").format(title=title, count=file_count)
        )
        self.resize(1000, 600)
        self.setModal(True)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Header section with search
        self._create_header_section(layout)

        # File table
        self._create_table(layout)

        # Footer with action buttons
        self._create_footer_section(layout)

    def _create_header_section(self, layout: QVBoxLayout):
        """Create header section with search control."""
        header_widget = QHBoxLayout()
        header_widget.setSpacing(8)

        # Search field
        search_label = QLabel("🔍")
        header_widget.addWidget(search_label)

        self._search_field = QLineEdit()
        self._search_field.setPlaceholderText(self.tr("Search files..."))
        self._search_field.textChanged.connect(self._on_search_changed)
        header_widget.addWidget(self._search_field)

        # Filter toggles for insignificant changes (only in unstaged mode)
        if self._mode == "unstaged":
            self._hide_timestamp_only_btn = QPushButton(self.tr("Ignore Timestamps"))
            self._hide_timestamp_only_btn.setCheckable(True)
            self._hide_timestamp_only_btn.setMaximumWidth(170)
            self._hide_timestamp_only_btn.setToolTip(
                self.tr("Hide files where only the timestamp changed")
            )
            self._hide_timestamp_only_btn.clicked.connect(self._on_toggle_timestamp_filter)
            header_widget.addWidget(self._hide_timestamp_only_btn)

            self._hide_line_ending_only_btn = QPushButton(self.tr("Ignore Line Endings"))
            self._hide_line_ending_only_btn.setCheckable(True)
            self._hide_line_ending_only_btn.setMaximumWidth(170)
            self._hide_line_ending_only_btn.setToolTip(
                self.tr("Hide files where only line endings changed (CRLF↔LF)")
            )
            self._hide_line_ending_only_btn.clicked.connect(self._on_toggle_line_ending_filter)
            header_widget.addWidget(self._hide_line_ending_only_btn)

        header_widget.addStretch()

        # Statistics label
        self._stats_label = QLabel("")
        self._stats_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        header_widget.addWidget(self._stats_label)

        layout.addLayout(header_widget)

    def _create_table(self, layout: QVBoxLayout):
        """Create file table with detailed columns."""
        self._table = QTableWidget()
        self._table.setColumnCount(5)
        self._table.setHorizontalHeaderLabels(
            [
                self.tr("Status"),
                self.tr("Name"),
                self.tr("Path"),
                self.tr("Size"),
                self.tr("Modified"),
            ]
        )

        # Table configuration
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._table.setAlternatingRowColors(True)
        self._table.setSortingEnabled(True)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        # Column widths
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # Status
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)  # Name
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Path
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Size
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Modified

        # Set initial column widths
        self._table.setColumnWidth(1, 200)

        # Context menu
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._show_context_menu)

        # Double-click
        self._table.itemDoubleClicked.connect(self._on_item_double_clicked)

        layout.addWidget(self._table)

    def _create_footer_section(self, layout: QVBoxLayout):
        """Create footer section with action buttons."""
        footer_layout = QHBoxLayout()
        footer_layout.addStretch()

        # Mode-specific action buttons
        if self._mode == "conflicts":
            resolve_btn = QPushButton(self.tr("Resolve Selected"))
            resolve_btn.clicked.connect(self._on_resolve_selected)
            footer_layout.addWidget(resolve_btn)
        elif self._mode == "unstaged":
            stage_selected_btn = QPushButton(self.tr("Stage Selected"))
            stage_selected_btn.clicked.connect(self._on_stage_selected)
            footer_layout.addWidget(stage_selected_btn)

            stage_all_btn = QPushButton(self.tr("Stage All"))
            stage_all_btn.clicked.connect(self._on_stage_all)
            footer_layout.addWidget(stage_all_btn)
        elif self._mode == "staged":
            unstage_selected_btn = QPushButton(self.tr("Unstage Selected"))
            unstage_selected_btn.clicked.connect(self._on_unstage_selected)
            footer_layout.addWidget(unstage_selected_btn)

            unstage_all_btn = QPushButton(self.tr("Unstage All"))
            unstage_all_btn.clicked.connect(self._on_unstage_all)
            footer_layout.addWidget(unstage_all_btn)

        # Close button
        close_btn = QPushButton(self.tr("Close"))
        close_btn.clicked.connect(self.accept)
        close_btn.setDefault(True)
        footer_layout.addWidget(close_btn)

        layout.addLayout(footer_layout)

    def _setup_shortcuts(self):
        """Setup keyboard shortcuts."""
        # Ctrl+F: Focus on search field
        search_shortcut = QShortcut(QKeySequence("Ctrl+F"), self)
        search_shortcut.activated.connect(self._focus_search)

        # Ctrl+A: Select all files
        select_all_shortcut = QShortcut(QKeySequence("Ctrl+A"), self)
        select_all_shortcut.activated.connect(self._select_all_files)

        # Enter: Show diff for selected file
        enter_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Return), self)
        enter_shortcut.activated.connect(self._on_enter_pressed)

        # Esc: Close dialog
        esc_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc_shortcut.activated.connect(self.accept)

    def _load_file_info(self):
        """Load file size and modification time for all files."""
        repo_path = self._git_wrapper.repo_path

        for file_change in self._all_files:
            file_path = repo_path / file_change.path

            # Initialize with defaults
            file_change._size = 0
            file_change._modified = None

            if file_path.exists() and file_path.is_file():
                try:
                    stat = file_path.stat()
                    file_change._size = stat.st_size
                    file_change._modified = datetime.fromtimestamp(stat.st_mtime)
                except OSError:
                    pass

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        if size_bytes == 0:
            return "-"

        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    def _format_date(self, dt: datetime | None) -> str:
        """Format datetime for display."""
        if dt is None:
            return "-"
        return dt.strftime("%Y-%m-%d %H:%M")

    def _update_table(self):
        """Update table with filtered files."""
        # Disable sorting while updating
        self._table.setSortingEnabled(False)
        self._table.setRowCount(0)

        for file_change in self._filtered_files:
            row = self._table.rowCount()
            self._table.insertRow(row)

            # Status column
            status_icon = file_change.status.value
            status_item = QTableWidgetItem(f"[{status_icon}]")
            color = self.STATUS_COLORS.get(file_change.status, QColor("#24292e"))
            status_item.setForeground(QBrush(color))
            self._table.setItem(row, 0, status_item)

            # Name column
            name_item = QTableWidgetItem(file_change.path.name)
            name_item.setForeground(QBrush(color))
            name_item.setData(Qt.ItemDataRole.UserRole, file_change.path)  # Store path
            self._table.setItem(row, 1, name_item)

            # Path column
            if file_change.path.parent != Path(".") and str(file_change.path.parent) != ".":
                path_str = str(file_change.path.parent)
            else:
                path_str = self.tr("(root)")
            path_item = QTableWidgetItem(path_str)
            self._table.setItem(row, 2, path_item)

            # Size column
            size = getattr(file_change, "_size", 0)
            size_item = QTableWidgetItem(self._format_size(size))
            size_item.setData(Qt.ItemDataRole.UserRole, size)  # Store for sorting
            size_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._table.setItem(row, 3, size_item)

            # Modified column
            modified = getattr(file_change, "_modified", None)
            modified_item = QTableWidgetItem(self._format_date(modified))
            if modified:
                modified_item.setData(Qt.ItemDataRole.UserRole, modified.timestamp())
            modified_item.setTextAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
            self._table.setItem(row, 4, modified_item)

        # Re-enable sorting
        self._table.setSortingEnabled(True)

    def _on_search_changed(self, text: str):
        """Handle search text change with debounce."""
        self._current_search = text
        # Restart debounce timer
        self._search_timer.stop()
        self._search_timer.start()

    def _apply_search_filter(self):
        """Apply search filter to file list."""
        self._apply_all_filters()

    def _apply_all_filters(self):
        """Apply search and insignificant change filters."""
        # Start with all files
        filtered = self._all_files.copy()

        # Apply search filter
        search_text = self._current_search.lower().strip()
        if search_text:
            filtered = [f for f in filtered if search_text in str(f.path).lower()]

        # Apply timestamp filter (only in unstaged mode)
        if self._mode == "unstaged" and self._hide_timestamp_only:
            filtered = [f for f in filtered if not f.timestamp_only]

        # Apply line-ending filter (only in unstaged mode)
        if self._mode == "unstaged" and self._hide_line_ending_only:
            filtered = [f for f in filtered if not f.line_ending_only]

        self._filtered_files = filtered
        self._update_table()
        self._update_statistics()

    def _on_toggle_timestamp_filter(self):
        """Handle timestamp-only filter toggle."""
        self._hide_timestamp_only = self._hide_timestamp_only_btn.isChecked()
        self._apply_all_filters()

    def _on_toggle_line_ending_filter(self):
        """Handle line-ending-only filter toggle."""
        self._hide_line_ending_only = self._hide_line_ending_only_btn.isChecked()
        self._apply_all_filters()

    def _update_statistics(self):
        """Update statistics label."""
        filtered_count = len(self._filtered_files)
        total_count = len(self._all_files)

        if filtered_count == total_count:
            self._stats_label.setText(self.tr("Showing {count} files").format(count=total_count))
        else:
            self._stats_label.setText(
                self.tr("Showing {filtered} of {total} files").format(
                    filtered=filtered_count, total=total_count
                )
            )

    def _focus_search(self):
        """Focus on search field (Ctrl+F)."""
        self._search_field.setFocus()
        self._search_field.selectAll()

    def _select_all_files(self):
        """Select all files in table (Ctrl+A)."""
        self._table.selectAll()

    def _get_selected_paths(self) -> list[Path]:
        """Get paths of selected files."""
        paths = []
        for item in self._table.selectedItems():
            if item.column() == 1:  # Name column has the path data
                path = item.data(Qt.ItemDataRole.UserRole)
                if path:
                    paths.append(Path(path))
        return paths

    def _on_enter_pressed(self):
        """Handle Enter key - show diff for selected file."""
        paths = self._get_selected_paths()
        if paths:
            # Get the file status from filtered files
            for file_change in self._filtered_files:
                if file_change.path == paths[0]:
                    self.view_file_comparison_requested.emit(
                        file_change.path, file_change.status.value
                    )
                    break

    def _on_item_double_clicked(self, item: QTableWidgetItem):
        """Handle double-click on table item."""
        # Get the name column item from the same row (column 1 always has the path data)
        # This allows double-click on any column to work
        row = item.row()
        name_item = self._table.item(row, 1)
        if not name_item:
            return

        path = name_item.data(Qt.ItemDataRole.UserRole)
        if path:
            # Find file change to get status
            for file_change in self._filtered_files:
                if file_change.path == Path(path):
                    # Conflicts mode: open merge editor
                    if self._mode == "conflicts":
                        self.resolve_conflict_requested.emit(file_change.path)
                    else:
                        # Other modes: open comparison dialog
                        self.view_file_comparison_requested.emit(
                            file_change.path, file_change.status.value
                        )
                    break

    def _show_context_menu(self, position):
        """Show context menu at position."""
        item = self._table.itemAt(position)
        if not item:
            return

        # Get path from the name column of this row
        name_item = self._table.item(item.row(), 1)
        if not name_item:
            return

        path = name_item.data(Qt.ItemDataRole.UserRole)
        if not path:
            return

        path = Path(path)

        # Find the file change
        file_change = None
        for fc in self._filtered_files:
            if fc.path == path:
                file_change = fc
                break

        if not file_change:
            return

        menu = QMenu(self)

        # View File Comparison (side-by-side dialog) - FIRST for modified/added/deleted/renamed files
        if self._mode in ("unstaged", "staged") and file_change.status != FileStatus.UNTRACKED:
            status_char = file_change.status.value  # M, A, D, R, etc.
            view_comparison_action = menu.addAction(self.tr("View File Comparison..."))
            view_comparison_action.setToolTip(self.tr("Open side-by-side comparison dialog"))
            view_comparison_action.triggered.connect(
                lambda: self.view_file_comparison_requested.emit(path, status_char)
            )
            menu.addAction(view_comparison_action)
            menu.addSeparator()

        # Compare with HEAD (available for both staged and unstaged)
        if self._mode in ("unstaged", "staged"):
            compare_head_action = menu.addAction(self.tr("Compare with HEAD"))
            compare_head_action.triggered.connect(
                lambda: self.compare_file_requested.emit(path, "HEAD", "WORKDIR")
            )
            menu.addAction(compare_head_action)

        # Compare with Staged (only for unstaged files that are not untracked)
        if self._mode == "unstaged" and file_change.status != FileStatus.UNTRACKED:
            compare_staged_action = menu.addAction(self.tr("Compare with Staged"))
            compare_staged_action.triggered.connect(
                lambda: self.compare_with_staged_requested.emit(path)
            )
            menu.addAction(compare_staged_action)

        # Compare with Branch/Commit (available for both staged and unstaged)
        if self._mode in ("unstaged", "staged"):
            compare_version_action = menu.addAction(self.tr("Compare with Branch/Commit..."))
            compare_version_action.triggered.connect(
                lambda: self.compare_with_version_requested.emit(path)
            )
            menu.addAction(compare_version_action)

        # View file content submenu (plain file without diff)
        if self._mode in ("unstaged", "staged"):
            menu.addSeparator()
            view_menu = menu.addMenu(self.tr("View File Content"))

            # View HEAD version
            view_head_action = view_menu.addAction(self.tr("HEAD Version"))
            view_head_action.setToolTip(self.tr("View the file as it is in HEAD (last commit)"))
            view_head_action.triggered.connect(
                lambda: self.view_file_content_requested.emit(path, "HEAD")
            )

            # View Staged version (only if file can be staged)
            if file_change.status != FileStatus.UNTRACKED:
                view_staged_action = view_menu.addAction(self.tr("Staged Version"))
                view_staged_action.setToolTip(self.tr("View the file as it is in the staging area"))
                view_staged_action.triggered.connect(
                    lambda: self.view_file_content_requested.emit(path, "STAGED")
                )

            # View Working Directory version
            view_workdir_action = view_menu.addAction(self.tr("Working Directory Version"))
            view_workdir_action.setToolTip(
                self.tr("View the current file in the working directory")
            )
            view_workdir_action.triggered.connect(
                lambda: self.view_file_content_requested.emit(path, "WORKDIR")
            )

        # Restore Conflict action (for files during merge - staged or unstaged)
        # Don't show for files that are already in conflicts mode
        if self._mode != "conflicts" and self._show_restore_conflict_callback:
            if self._show_restore_conflict_callback(path):
                menu.addSeparator()
                restore_conflict_action = menu.addAction(self.tr("Restore Conflict State"))
                restore_conflict_action.setToolTip(
                    self.tr(
                        "Restore the conflict markers in this file.\n"
                        "Use this to re-resolve a merge conflict."
                    )
                )
                restore_conflict_action.triggered.connect(
                    lambda: self.restore_conflict_requested.emit(path)
                )
                menu.addAction(restore_conflict_action)

        # View File History
        menu.addSeparator()
        history_action = menu.addAction(self.tr("📜 View File History..."))
        history_action.setToolTip(self.tr("View complete commit history for this file"))
        history_action.triggered.connect(lambda: self.view_file_history_requested.emit(path))
        menu.addAction(history_action)

        # Merge Editor or Open in Editor
        menu.addSeparator()

        if self._mode == "conflicts":
            # For conflicts, show "Merge Editor" as primary action
            merge_editor_action = menu.addAction(self.tr("Merge Editor"))
            merge_editor_action.setToolTip(self.tr("Open merge editor to resolve conflict"))
            merge_editor_action.triggered.connect(
                lambda: self.resolve_conflict_requested.emit(path)
            )
            menu.addAction(merge_editor_action)

            # Also provide option to open in external editor
            open_editor_action = menu.addAction(self.tr("Open in External Editor"))
            open_editor_action.setToolTip(self.tr("Open file in default external editor"))
            open_editor_action.triggered.connect(lambda: self.open_in_editor_requested.emit(path))
            menu.addAction(open_editor_action)
        else:
            # For other modes, just show "Open in Editor"
            open_editor_action = menu.addAction(self.tr("Open in Editor"))
            open_editor_action.setToolTip(self.tr("Open file in default external editor"))
            open_editor_action.triggered.connect(lambda: self.open_in_editor_requested.emit(path))
            menu.addAction(open_editor_action)

        # Add to .gitignore (only for untracked files)
        if file_change.status == FileStatus.UNTRACKED:
            gitignore_action = menu.addAction(self.tr("Add to .gitignore"))
            gitignore_action.setToolTip(self.tr("Add this file/pattern to .gitignore"))
            gitignore_action.triggered.connect(lambda: self.add_to_gitignore_requested.emit(path))
            menu.addAction(gitignore_action)

        # Stash option (for modified files in unstaged/staged)
        if self._mode in ("unstaged", "staged") and file_change.status in (
            FileStatus.MODIFIED,
            FileStatus.ADDED,
            FileStatus.DELETED,
        ):
            menu.addSeparator()
            stash_action = menu.addAction(self.tr("Stash This File..."))
            stash_action.setToolTip(self.tr("Stash changes for this file only"))
            stash_action.triggered.connect(lambda: self.stash_file_requested.emit(path))
            menu.addAction(stash_action)

        # Discard changes option (for modified and untracked unstaged files)
        if self._mode == "unstaged":
            # Check if we have a multi-selection with discardable files
            selected_paths = self._get_selected_paths()
            discardable_files = []

            # Filter to only include modified and untracked files from selection
            for sel_path in selected_paths:
                for fc in self._filtered_files:
                    if fc.path == sel_path and fc.status in (
                        FileStatus.MODIFIED,
                        FileStatus.UNTRACKED,
                    ):
                        discardable_files.append(fc)
                        break

            # Only show discard option if we have discardable files
            if discardable_files:
                if len(discardable_files) > 1:
                    discard_action = menu.addAction(
                        self.tr("Discard Changes ({count} files)").format(
                            count=len(discardable_files)
                        )
                    )
                    discard_action.setToolTip(
                        self.tr(
                            "Discard local changes for {count} selected files "
                            "(reverts modified, deletes untracked)"
                        ).format(count=len(discardable_files))
                    )
                else:
                    fc = discardable_files[0]
                    if fc.status == FileStatus.UNTRACKED:
                        discard_action = menu.addAction(self.tr("Delete File"))
                        discard_action.setToolTip(
                            self.tr("Delete this untracked file from the working directory")
                        )
                    else:
                        discard_action = menu.addAction(self.tr("Discard Changes"))
                        discard_action.setToolTip(
                            self.tr("Discard local changes and restore file to HEAD")
                        )

                discard_action.triggered.connect(
                    lambda checked=False, files=discardable_files: self._on_discard_files(files)
                )
                menu.addAction(discard_action)

        if menu.actions():
            menu.exec(self._table.viewport().mapToGlobal(position))

    def _on_resolve_selected(self):
        """Handle Resolve Selected button (Conflicts mode)."""
        paths = self._get_selected_paths()
        if paths:
            self.resolve_conflict_requested.emit(paths[0])

    def _on_stage_selected(self):
        """Handle Stage Selected button (Unstaged mode)."""
        paths = self._get_selected_paths()
        if paths:
            self._disable_during_operation()
            self.stage_files_requested.emit(paths)
            self.files_updated.emit()
            QTimer.singleShot(150, self._refresh_after_bulk_operation)

    def _on_stage_all(self):
        """Handle Stage All button (Unstaged mode)."""
        if self._filtered_files:
            # Show progress feedback
            self._disable_during_operation()

            file_paths = [f.path for f in self._filtered_files]
            self.stage_files_requested.emit(file_paths)
            self.files_updated.emit()

            # Schedule refresh after operation (gives git time to complete)
            QTimer.singleShot(150, self._refresh_after_bulk_operation)

    def _on_unstage_selected(self):
        """Handle Unstage Selected button (Staged mode)."""
        paths = self._get_selected_paths()
        if paths:
            self._disable_during_operation()
            self.unstage_files_requested.emit(paths)
            self.files_updated.emit()
            QTimer.singleShot(150, self._refresh_after_bulk_operation)

    def _on_unstage_all(self):
        """Handle Unstage All button (Staged mode)."""
        if self._filtered_files:
            # Show progress feedback
            self._disable_during_operation()

            file_paths = [f.path for f in self._filtered_files]
            self.unstage_files_requested.emit(file_paths)
            self.files_updated.emit()

            # Schedule refresh after operation (gives git time to complete)
            QTimer.singleShot(150, self._refresh_after_bulk_operation)

    def _on_discard_files(self, file_changes: list[FileChange]):
        """Handle discard changes for one or more files."""
        from PyQt6.QtWidgets import QMessageBox

        if not file_changes:
            return

        # Show custom confirmation dialog
        if len(file_changes) == 1:
            # Single file - use simple QMessageBox with type-aware message
            fc = file_changes[0]
            if fc.status == FileStatus.UNTRACKED:
                msg = self.tr(
                    "Are you sure you want to delete the untracked file '{name}'?\n\n"
                    "This action cannot be undone."
                ).format(name=fc.path.name)
            else:
                msg = self.tr(
                    "Are you sure you want to discard all changes to '{name}'?\n\n"
                    "This action cannot be undone."
                ).format(name=fc.path.name)
            reply = QMessageBox.question(
                self,
                self.tr("Discard Changes"),
                msg,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            skip_individual_confirmation = False
        else:
            # Multiple files - use custom scrollable dialog with FileChange objects
            dialog = DiscardConfirmationDialog(file_changes=file_changes, parent=self)
            reply = dialog.exec()
            skip_individual_confirmation = dialog.skip_individual_confirmation()

        # Check if user confirmed
        if reply not in (QMessageBox.StandardButton.Yes, QDialog.DialogCode.Accepted):
            return

        # Show progress feedback for bulk operations
        if len(file_changes) > 1:
            self._disable_during_operation()

        # Discard files based on checkbox state
        if skip_individual_confirmation and len(file_changes) > 1:
            # Use bulk signal - no per-file confirmation
            self.discard_changes_bulk_requested.emit(file_changes)
        else:
            # Use individual signals - allows per-file confirmation
            for fc in file_changes:
                self.discard_changes_requested.emit(fc)

        # Notify parent that files were updated
        self.files_updated.emit()

        # Schedule refresh after operation (gives git time to complete)
        QTimer.singleShot(150, self._refresh_after_bulk_operation)

    def set_restore_conflict_callback(self, callback):
        """
        Set a callback to determine if 'Restore Conflict' should be shown.

        Args:
            callback: Function that takes a Path and returns bool
        """
        self._show_restore_conflict_callback = callback

    def _disable_during_operation(self):
        """Disable dialog and show wait cursor during bulk operation."""
        # Disable the entire dialog to prevent user interaction
        self.setEnabled(False)

        # Show wait cursor
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

    def _refresh_after_bulk_operation(self):
        """Refresh file list after bulk stage/unstage operation."""
        try:
            # Get fresh status from git
            status = self._git_wrapper.get_working_directory_status()

            # Update file list based on mode
            if self._mode == "staged":
                new_files = status.staged_changes
            elif self._mode == "unstaged":
                # Combine unstaged changes with untracked files
                new_files = status.unstaged_changes + [
                    FileChange(path=p, status=FileStatus.UNTRACKED, staged=False)
                    for p in status.untracked_files
                ]
            elif self._mode == "conflicts":
                new_files = list(status.conflicted_files)
            else:
                new_files = []

            # Update internal file list
            self._all_files = new_files

            # Load file info (size, modified date)
            self._load_file_info()

            # Re-apply search filter (this updates filtered_files and table)
            self._apply_search_filter()

            # Update window title with new count
            mode_titles = {
                "conflicts": self.tr("Conflicts"),
                "unstaged": self.tr("Unstaged Changes"),
                "staged": self.tr("Staged Changes"),
            }
            title = mode_titles.get(self._mode, self.tr("Files"))
            file_count = len(self._all_files)
            self.setWindowTitle(
                self.tr("{title} ({count} files)").format(title=title, count=file_count)
            )

        except Exception as e:
            # If refresh fails, just log it - don't crash the dialog
            import logging

            logging.getLogger(__name__).error(f"Failed to refresh file list: {e}")

        finally:
            # Always restore cursor and re-enable dialog
            QApplication.restoreOverrideCursor()
            self.setEnabled(True)
