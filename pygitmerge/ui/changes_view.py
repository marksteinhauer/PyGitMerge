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
Changes view for displaying and managing working directory changes.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QCheckBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.changes import FileChange, FileStatus
from pygitmerge.ui.collapsible_splitter import CollapsibleSplitter
from pygitmerge.ui.diff_view_widget import DiffViewWidget
from pygitmerge.ui.file_list_dialog import FileListDialog
from pygitmerge.ui.file_list_widget import FileListWidget
from pygitmerge.ui.help_button import HelpButtonSmall

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.changes_controller import ChangesController


class ChangesView(QWidget):
    """
    Main view for working directory changes.

    Features:
    - Display unstaged and staged files
    - Show diff for selected file
    - Stage/unstage files
    - Create commits
    - Display and resolve conflicts

    Signals:
        commit_created(str): Emitted when a commit is created (with SHA)
        refresh_requested(): Emitted when refresh is requested
        resolve_conflict_requested(Path): Emitted when user wants to resolve a conflict
        compare_file_requested(Path, str, str): Emitted when user wants to compare file
            (file_path, left_ref, right_ref) - refs can be "HEAD", "STAGED", "WORKDIR"
        compare_with_version_requested(Path): Emitted when user wants to compare with branch/commit
        discard_changes_requested(Path): Emitted when user wants to discard changes to a file
        discard_changes_bulk_requested(list): Emitted when user wants to discard multiple files without per-file confirmation
    """

    commit_created = pyqtSignal(str)
    refresh_requested = pyqtSignal()
    resolve_conflict_requested = pyqtSignal(Path)
    compare_file_requested = pyqtSignal(Path, str, str)  # file_path, left_ref, right_ref
    compare_with_version_requested = pyqtSignal(Path)
    compare_with_file_requested = pyqtSignal(Path)  # Opens file compare dialog
    compare_two_files_requested = pyqtSignal(
        Path, Path
    )  # left_path, right_path - compare 2 selected files
    merge_with_file_requested = pyqtSignal(Path)  # Opens file merge dialog
    merge_two_files_requested = pyqtSignal(
        Path, Path
    )  # left_path, right_path - merge 2 selected files
    view_file_comparison_requested = pyqtSignal(Path, str)  # path, status (M/A/D/R)
    view_file_history_requested = pyqtSignal(Path)  # emitted when user wants to view file history
    discard_changes_requested = pyqtSignal(object)  # FileChange
    discard_changes_bulk_requested = pyqtSignal(list)  # list[FileChange]

    def __init__(self, git_wrapper: GitWrapper | None = None, parent=None):
        """
        Initialize changes view.

        Args:
            git_wrapper: GitWrapper instance
            parent: Parent widget
        """
        super().__init__(parent)
        self.setObjectName("changesView")

        self._git_wrapper = git_wrapper
        self._controller: ChangesController | None = None
        self._status = None
        self._selected_file: Path | None = None
        self._viewing_staged = False
        self._viewing_conflict = False
        self._current_file_list_dialog = None  # Track open FileListDialog for refresh
        self._hide_timestamp_only = False  # Filter state for timestamp-only files
        self._hide_line_ending_only = False  # Filter state for line-ending-only files
        self._timestamp_analysis_worker = None  # Background worker for timestamp analysis

        self._setup_ui()
        self._setup_shortcuts()

    def set_controller(self, controller: ChangesController) -> None:
        """Set the controller for business logic delegation."""
        self._controller = controller

    def _setup_shortcuts(self):
        """Setup keyboard shortcuts."""
        # Ctrl+A: Stage all files
        stage_all_shortcut = QShortcut(QKeySequence("Ctrl+A"), self)
        stage_all_shortcut.activated.connect(self._on_stage_all)

        # Ctrl+Shift+A: Unstage all files
        unstage_all_shortcut = QShortcut(QKeySequence("Ctrl+Shift+A"), self)
        unstage_all_shortcut.activated.connect(self._on_unstage_all)

    def set_git_wrapper(self, git_wrapper: GitWrapper, auto_refresh: bool = True):
        """
        Set the git wrapper.

        Args:
            git_wrapper: GitWrapper instance
            auto_refresh: If True, automatically refresh after setting wrapper
        """
        self._git_wrapper = git_wrapper
        if auto_refresh:
            self.refresh()

    def clear(self) -> None:
        """Clear all changes data and reset view to empty state."""
        self._git_wrapper = None
        self._status = None
        self._selected_file = None
        self._viewing_staged = False
        self._viewing_conflict = False

        self.unstaged_list.clear_files()
        self.staged_list.clear_files()
        self.diff_view.clear_diff()
        self.commit_message.clear()
        self.commit_button.setEnabled(False)
        self.amend_button.setEnabled(False)
        self.unstage_all_button.setEnabled(False)

    def _setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header with refresh button
        layout.addLayout(self._create_header_layout())

        # Main collapsible splitter (top: file lists, bottom: diff + commit)
        main_splitter = CollapsibleSplitter(Qt.Orientation.Vertical)

        # Top section: Conflicts, Unstaged and Staged file lists
        files_widget = self._create_files_section()
        main_splitter.addWidget(files_widget, panel_title=self.tr("Files"), panel_icon="📋")

        # Bottom section: Diff and commit message
        bottom_widget = self._create_diff_commit_section()
        main_splitter.addWidget(bottom_widget, panel_title=self.tr("Diff & Commit"), panel_icon="✏️")

        # Set splitter proportions (70% files, 30% diff+commit)
        main_splitter.setStretchFactor(0, 7)
        main_splitter.setStretchFactor(1, 3)

        layout.addWidget(main_splitter)

    def _create_header_layout(self) -> QHBoxLayout:
        """Create the header layout with title and refresh button."""
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(5, 5, 5, 5)

        title = QLabel(self.tr("Changes"))
        title.setObjectName("viewHeader")
        header_layout.addWidget(title)
        header_layout.addStretch()

        self.refresh_button = QPushButton(self.tr("⟳ Refresh"))
        self.refresh_button.clicked.connect(self.refresh)
        header_layout.addWidget(self.refresh_button)

        header_layout.addSpacing(15)

        help_btn = HelpButtonSmall(
            "features/changes-view", tooltip=self.tr("Help with Changes view")
        )
        header_layout.addWidget(help_btn)

        return header_layout

    def _create_files_section(self) -> QWidget:
        """Create the files section with conflicts, unstaged, and staged lists."""
        files_widget = QWidget()
        files_layout = QVBoxLayout(files_widget)
        files_layout.setContentsMargins(0, 0, 0, 0)
        files_layout.setSpacing(0)

        # Add each file list section
        files_layout.addWidget(self._create_conflicts_group())
        files_layout.addWidget(self._create_unstaged_group())
        files_layout.addWidget(self._create_staged_group())

        return files_widget

    def _create_conflicts_group(self) -> QGroupBox:
        """Create the conflicts section group."""
        self.conflicts_group = QGroupBox()
        self.conflicts_group.setObjectName("conflictsGroup")
        self.conflicts_group.setFlat(True)
        conflicts_layout = QVBoxLayout(self.conflicts_group)
        conflicts_layout.setContentsMargins(5, 0, 5, 5)

        # Header row
        conflicts_header = QHBoxLayout()
        self.conflicts_label = QLabel(self.tr("⚠ Conflicts (0)"))
        self.conflicts_label.setObjectName("conflictsLabel")
        conflicts_header.addWidget(self.conflicts_label)

        self.conflicts_view_all_btn = QPushButton(self.tr("View All..."))
        self.conflicts_view_all_btn.setObjectName("viewAllButton")
        self.conflicts_view_all_btn.clicked.connect(
            lambda: self._show_file_list_dialog("conflicts")
        )
        conflicts_header.addWidget(self.conflicts_view_all_btn)

        conflicts_header.addStretch()

        self.resolve_button = QPushButton(self.tr("Resolve Selected..."))
        self.resolve_button.setToolTip(self.tr("Open 3-way merge editor to resolve conflict"))
        self.resolve_button.clicked.connect(self._on_resolve_conflict)
        self.resolve_button.setEnabled(False)
        conflicts_header.addWidget(self.resolve_button)

        conflicts_layout.addLayout(conflicts_header)

        # File list
        self.conflicts_list = FileListWidget("Conflicts", list_type="conflicts")
        self.conflicts_list.file_selected.connect(self._on_conflict_file_selected)
        self.conflicts_list.file_double_clicked.connect(self._on_conflict_double_clicked)
        self.conflicts_list.open_in_editor_requested.connect(self._on_open_in_editor)
        self.conflicts_list.view_file_history_requested.connect(
            self.view_file_history_requested.emit
        )
        conflicts_layout.addWidget(self.conflicts_list)

        self.conflicts_group.hide()  # Initially hidden
        return self.conflicts_group

    def _create_unstaged_group(self) -> QGroupBox:
        """Create the unstaged changes section group."""
        unstaged_group = QGroupBox()
        unstaged_group.setFlat(True)
        unstaged_layout = QVBoxLayout(unstaged_group)
        unstaged_layout.setContentsMargins(5, 0, 5, 5)

        # Header row
        unstaged_header = QHBoxLayout()
        self.unstaged_label = QLabel(self.tr("Unstaged Changes (0)"))
        unstaged_header.addWidget(self.unstaged_label)

        self.unstaged_view_all_btn = QPushButton(self.tr("View All..."))
        self.unstaged_view_all_btn.setObjectName("viewAllButton")
        self.unstaged_view_all_btn.clicked.connect(lambda: self._show_file_list_dialog("unstaged"))
        unstaged_header.addWidget(self.unstaged_view_all_btn)

        self.hide_timestamp_only_btn = QCheckBox(self.tr("Ign. Time"))
        self.hide_timestamp_only_btn.setToolTip(
            self.tr("Hide files where only the timestamp changed")
        )
        self.hide_timestamp_only_btn.clicked.connect(self._on_toggle_timestamp_filter)
        unstaged_header.addWidget(self.hide_timestamp_only_btn)

        self.hide_line_ending_only_btn = QCheckBox(self.tr("Ign. EOL"))
        self.hide_line_ending_only_btn.setToolTip(
            self.tr("Hide files where only line endings changed (CRLF↔LF)")
        )
        self.hide_line_ending_only_btn.clicked.connect(self._on_toggle_line_ending_filter)
        unstaged_header.addWidget(self.hide_line_ending_only_btn)

        unstaged_header.addStretch()

        self.stage_selected_button = QPushButton(self.tr("Stage Selected"))
        self.stage_selected_button.clicked.connect(self._on_stage_selected)
        self.stage_selected_button.setEnabled(False)
        unstaged_header.addWidget(self.stage_selected_button)

        self.stage_all_button = QPushButton(self.tr("Stage All"))
        self.stage_all_button.clicked.connect(self._on_stage_all)
        unstaged_header.addWidget(self.stage_all_button)

        unstaged_layout.addLayout(unstaged_header)

        # File list with signal connections
        self.unstaged_list = FileListWidget("Unstaged", list_type="unstaged")
        self._connect_unstaged_list_signals()
        unstaged_layout.addWidget(self.unstaged_list)

        return unstaged_group

    def _connect_unstaged_list_signals(self) -> None:
        """Connect all signals for the unstaged file list."""
        self.unstaged_list.file_selected.connect(self._on_unstaged_file_selected)
        self.unstaged_list.files_selected.connect(self._on_unstaged_files_selected)
        self.unstaged_list.file_double_clicked.connect(self._on_stage_file)
        self.unstaged_list.compare_with_head_requested.connect(self._on_compare_with_head)
        self.unstaged_list.compare_with_staged_requested.connect(self._on_compare_with_staged)
        self.unstaged_list.compare_with_version_requested.connect(
            self.compare_with_version_requested.emit
        )
        self.unstaged_list.compare_with_file_requested.connect(
            self.compare_with_file_requested.emit
        )
        self.unstaged_list.compare_two_files_requested.connect(
            self.compare_two_files_requested.emit
        )
        self.unstaged_list.merge_with_file_requested.connect(self.merge_with_file_requested.emit)
        self.unstaged_list.merge_two_files_requested.connect(self.merge_two_files_requested.emit)
        self.unstaged_list.view_file_content_requested.connect(self._on_view_file_content)
        self.unstaged_list.view_file_comparison_requested.connect(
            self.view_file_comparison_requested.emit
        )
        self.unstaged_list.restore_conflict_requested.connect(self._on_restore_conflict)
        self.unstaged_list.set_restore_conflict_callback(self._should_show_restore_conflict)
        self.unstaged_list.open_in_editor_requested.connect(self._on_open_in_editor)
        self.unstaged_list.add_to_gitignore_requested.connect(self._on_add_to_gitignore)
        self.unstaged_list.stash_file_requested.connect(self._on_stash_file)
        self.unstaged_list.discard_changes_requested.connect(self._on_discard_changes)
        self.unstaged_list.discard_changes_bulk_requested.connect(self._on_discard_changes_bulk)
        self.unstaged_list.view_file_history_requested.connect(
            self.view_file_history_requested.emit
        )
        self.unstaged_list.revert_timestamp_requested.connect(self._on_revert_timestamp)
        self.unstaged_list.revert_all_timestamp_requested.connect(self._on_revert_all_timestamp)

    def _create_staged_group(self) -> QGroupBox:
        """Create the staged changes section group."""
        staged_group = QGroupBox()
        staged_group.setFlat(True)
        staged_layout = QVBoxLayout(staged_group)
        staged_layout.setContentsMargins(5, 0, 5, 5)

        # Header row
        staged_header = QHBoxLayout()
        self.staged_label = QLabel(self.tr("Staged Changes (0)"))
        staged_header.addWidget(self.staged_label)

        self.staged_view_all_btn = QPushButton(self.tr("View All..."))
        self.staged_view_all_btn.setObjectName("viewAllButton")
        self.staged_view_all_btn.clicked.connect(lambda: self._show_file_list_dialog("staged"))
        staged_header.addWidget(self.staged_view_all_btn)

        staged_header.addStretch()

        self.unstage_selected_button = QPushButton(self.tr("Unstage Selected"))
        self.unstage_selected_button.clicked.connect(self._on_unstage_selected)
        self.unstage_selected_button.setEnabled(False)
        staged_header.addWidget(self.unstage_selected_button)

        self.unstage_all_button = QPushButton(self.tr("Unstage All"))
        self.unstage_all_button.clicked.connect(self._on_unstage_all)
        staged_header.addWidget(self.unstage_all_button)

        staged_layout.addLayout(staged_header)

        # File list with signal connections
        self.staged_list = FileListWidget("Staged", list_type="staged")
        self._connect_staged_list_signals()
        staged_layout.addWidget(self.staged_list)

        return staged_group

    def _connect_staged_list_signals(self) -> None:
        """Connect all signals for the staged file list."""
        self.staged_list.file_selected.connect(self._on_staged_file_selected)
        self.staged_list.files_selected.connect(self._on_staged_files_selected)
        self.staged_list.file_double_clicked.connect(self._on_unstage_file)
        self.staged_list.compare_with_head_requested.connect(self._on_compare_staged_with_head)
        self.staged_list.compare_with_version_requested.connect(
            self.compare_with_version_requested.emit
        )
        self.staged_list.compare_with_file_requested.connect(self.compare_with_file_requested.emit)
        self.staged_list.compare_two_files_requested.connect(self.compare_two_files_requested.emit)
        self.staged_list.merge_with_file_requested.connect(self.merge_with_file_requested.emit)
        self.staged_list.merge_two_files_requested.connect(self.merge_two_files_requested.emit)
        self.staged_list.view_file_content_requested.connect(self._on_view_file_content)
        self.staged_list.view_file_comparison_requested.connect(
            self.view_file_comparison_requested.emit
        )
        self.staged_list.restore_conflict_requested.connect(self._on_restore_conflict)
        self.staged_list.set_restore_conflict_callback(self._should_show_restore_conflict)
        self.staged_list.open_in_editor_requested.connect(self._on_open_in_editor)
        self.staged_list.stash_file_requested.connect(self._on_stash_file)
        self.staged_list.view_file_history_requested.connect(self.view_file_history_requested.emit)

    def _create_diff_commit_section(self) -> QWidget:
        """Create the bottom section with diff view and commit message."""
        bottom_widget = QWidget()
        bottom_layout = QHBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(0, 0, 0, 0)

        # Left side: Diff view
        diff_container = self._create_diff_container()
        bottom_layout.addWidget(diff_container)

        # Right side: Commit message
        commit_container = self._create_commit_container()
        bottom_layout.addWidget(commit_container)

        # Set proportions: 60% diff, 40% commit message
        bottom_layout.setStretchFactor(diff_container, 6)
        bottom_layout.setStretchFactor(commit_container, 4)

        return bottom_widget

    def _create_diff_container(self) -> QWidget:
        """Create the diff view container."""
        diff_container = QWidget()
        diff_layout = QVBoxLayout(diff_container)
        diff_layout.setContentsMargins(0, 0, 0, 0)

        diff_label = QLabel(self.tr("Diff"))
        diff_label.setStyleSheet("font-weight: bold; padding: 5px;")
        diff_layout.addWidget(diff_label)

        self.diff_view = DiffViewWidget()
        diff_layout.addWidget(self.diff_view)

        return diff_container

    def _create_commit_container(self) -> QWidget:
        """Create the commit message container."""
        commit_container = QWidget()
        commit_layout = QVBoxLayout(commit_container)
        commit_layout.setContentsMargins(0, 0, 0, 0)

        commit_label = QLabel(self.tr("Commit Message"))
        commit_label.setStyleSheet("font-weight: bold; padding: 5px;")
        commit_layout.addWidget(commit_label)

        self.commit_message = QTextEdit()
        self.commit_message.setPlaceholderText(self.tr("Enter commit message..."))
        self.commit_message.textChanged.connect(self._update_commit_button)
        commit_layout.addWidget(self.commit_message)

        # Commit buttons
        commit_buttons = QHBoxLayout()
        commit_buttons.addStretch()

        self.commit_button = QPushButton(self.tr("Commit"))
        self.commit_button.clicked.connect(self._on_commit)
        self.commit_button.setEnabled(False)
        commit_buttons.addWidget(self.commit_button)

        self.amend_button = QPushButton(self.tr("Amend Last Commit"))
        self.amend_button.clicked.connect(self._on_amend)
        self.amend_button.setEnabled(False)
        commit_buttons.addWidget(self.amend_button)

        commit_layout.addLayout(commit_buttons)

        return commit_container

    def refresh(self):
        """Refresh the changes view."""
        if not self._git_wrapper:
            return

        try:
            self._status = self._git_wrapper.get_working_directory_status()
            self._update_file_lists()
            self._update_commit_button()
            self.refresh_requested.emit()

            # Start timestamp analysis in background
            self._start_timestamp_analysis()

        except GitOperationError as e:
            QMessageBox.warning(
                self,
                self.tr("Error"),
                self.tr("Failed to refresh changes:\n{error}").format(error=e),
            )

    def _update_file_lists(self):
        """Update the file list displays."""
        if not self._status:
            return

        # Update conflicts list - include both git conflicts and committed conflict markers
        all_conflicts = list(self._status.conflicted_files)

        # Scan changed files (unstaged + staged) for conflict markers
        # This is fast because we only check changed files, not the entire repo
        if self._git_wrapper:
            changed_files = [change.path for change in self._status.unstaged_changes] + [
                change.path for change in self._status.staged_changes
            ]

            for file_path in changed_files:
                # Skip if already in git conflicts
                if file_path in [fc.path for fc in self._status.conflicted_files]:
                    continue

                # Check for conflict markers
                if self._git_wrapper.file_has_conflict_markers(file_path):
                    # Add as conflict (fake conflict - not from git, but has markers)
                    all_conflicts.append(
                        FileChange(path=file_path, status=FileStatus.CONFLICTED, staged=False)
                    )

        if all_conflicts:
            self.conflicts_group.show()
            self.conflicts_list.set_files(all_conflicts)
            self.conflicts_label.setText(
                self.tr("⚠ Conflicts ({count})").format(count=len(all_conflicts))
            )
            self.resolve_button.setEnabled(False)  # Reset until selection
        else:
            self.conflicts_group.hide()
            self.conflicts_list.clear_files()

        # Update unstaged list
        unstaged = self._status.unstaged_changes + [
            FileChange(path=p, status=FileStatus.UNTRACKED, staged=False)
            for p in self._status.untracked_files
        ]
        self.unstaged_list.set_files(unstaged)
        self.unstaged_label.setText(
            self.tr("Unstaged Changes ({count})").format(count=len(unstaged))
        )
        self.stage_all_button.setEnabled(len(unstaged) > 0)
        self.stage_selected_button.setEnabled(False)  # Reset until selection

        # Update staged list
        self.staged_list.set_files(self._status.staged_changes)
        self.staged_label.setText(
            self.tr("Staged Changes ({count})").format(count=len(self._status.staged_changes))
        )
        self.unstage_all_button.setEnabled(len(self._status.staged_changes) > 0)
        self.unstage_selected_button.setEnabled(False)  # Reset until selection

    def _update_commit_button(self):
        """Update commit button state."""
        if self._status:
            can_commit = (
                self._status.can_commit and len(self.commit_message.toPlainText().strip()) > 0
            )
            self.commit_button.setEnabled(can_commit)
            is_merging = self._git_wrapper.is_merge_in_progress() if self._git_wrapper else False
            self.amend_button.setEnabled(self._status.can_commit and not is_merging)

    def _on_unstaged_file_selected(self, file_path: Path):
        """Handle unstaged file selection."""
        self._selected_file = file_path
        self._viewing_staged = False
        self._load_diff()
        # Enable stage selected if there's at least one selection
        self.stage_selected_button.setEnabled(True)

    def _on_unstaged_files_selected(self, file_paths: list):
        """Handle multiple unstaged file selection."""
        self.stage_selected_button.setEnabled(len(file_paths) > 0)
        # Clear diff if no selection
        if len(file_paths) == 0:
            self._clear_diff_if_unstaged()

    def _on_staged_file_selected(self, file_path: Path):
        """Handle staged file selection."""
        self._selected_file = file_path
        self._viewing_staged = True
        self._load_diff()
        # Enable unstage selected if there's at least one selection
        self.unstage_selected_button.setEnabled(True)

    def _on_staged_files_selected(self, file_paths: list):
        """Handle multiple staged file selection."""
        self.unstage_selected_button.setEnabled(len(file_paths) > 0)
        # Clear diff if no selection
        if len(file_paths) == 0:
            self._clear_diff_if_staged()

    def _load_diff(self):
        """Load and display diff for selected file."""
        if not self._git_wrapper or not self._selected_file:
            return

        try:
            diff = self._git_wrapper.get_file_diff(self._selected_file, staged=self._viewing_staged)
            self.diff_view.set_diff(diff)

        except GitOperationError as e:
            self.diff_view.set_diff(self.tr("Error loading diff:\n{0}").format(e))

    def _clear_diff(self):
        """Clear the diff view and reset selection state."""
        self._selected_file = None
        self.diff_view.set_diff("")

    def _clear_diff_if_unstaged(self):
        """Clear diff if currently viewing an unstaged file."""
        if not self._viewing_staged:
            self._clear_diff()

    def _clear_diff_if_staged(self):
        """Clear diff if currently viewing a staged file."""
        if self._viewing_staged:
            self._clear_diff()

    def _on_stage_file(self, file_path: Path):
        """Stage a single file."""
        if self._controller:
            self._controller.on_stage_file(file_path)

    def _on_unstage_file(self, file_path: Path):
        """Unstage a single file."""
        if self._controller:
            self._controller.on_unstage_file(file_path)

    def _on_stage_selected(self):
        """Stage selected files."""
        if self._controller:
            self._controller.on_stage_selected()

    def _on_stage_all(self):
        """Stage all files."""
        if self._controller:
            self._controller.on_stage_all()

    def _on_unstage_selected(self):
        """Unstage selected files."""
        if self._controller:
            self._controller.on_unstage_selected()

    def _on_unstage_all(self):
        """Unstage all files."""
        if self._controller:
            self._controller.on_unstage_all()

    def _on_commit(self):
        """Create a commit."""
        if self._controller:
            self._controller.on_commit()

    def _on_amend(self):
        """Amend the last commit."""
        if self._controller:
            self._controller.on_amend()

    def _on_conflict_file_selected(self, file_path: Path):
        """Handle conflict file selection."""
        self._selected_file = file_path
        self._viewing_staged = False
        self._viewing_conflict = True
        self._load_conflict_diff()
        self.resolve_button.setEnabled(True)

    def _on_conflict_double_clicked(self, file_path: Path):
        """Handle double-click on conflict file - open merge editor."""
        self.resolve_conflict_requested.emit(file_path)

    def _on_resolve_conflict(self):
        """Handle resolve conflict button click."""
        selected = self.conflicts_list.get_selected_file()
        if selected:
            self.resolve_conflict_requested.emit(selected.path)

    def _load_conflict_diff(self):
        """Load and display info for conflicted file."""
        if not self._git_wrapper or not self._selected_file:
            return

        try:
            # For conflicts, show a helpful message instead of the confusing mode diff
            separator = "=" * 50
            conflict_info = self.tr(
                "File: {file}\n"
                "{separator}\n\n"
                "This file has merge conflicts.\n\n"
                "Double-click on the file or click 'Resolve Selected...'\n"
                "to open the 3-way merge editor and resolve the conflict.\n\n"
                "The 3-way merge editor will show:\n"
                "  - Base (common ancestor)\n"
                "  - Ours (your version)\n"
                "  - Theirs (incoming version)\n"
                "  - Result (where you edit the final version)\n"
            ).format(file=self._selected_file, separator=separator)
            self.diff_view.set_diff(conflict_info)

        except Exception as e:
            self.diff_view.set_diff(
                self.tr("Error loading conflict info:\n{error}").format(error=e)
            )

    def _on_compare_with_head(self, file_path: Path):
        """Handle compare unstaged file with HEAD request."""
        self.compare_file_requested.emit(file_path, "HEAD", "WORKDIR")

    def _on_compare_with_staged(self, file_path: Path):
        """Handle compare unstaged file with staged version request."""
        self.compare_file_requested.emit(file_path, "STAGED", "WORKDIR")

    def _on_compare_staged_with_head(self, file_path: Path):
        """Handle compare staged file with HEAD request."""
        self.compare_file_requested.emit(file_path, "HEAD", "STAGED")

    def _on_view_file_content(self, file_path: Path, version: str):
        """Handle view file content request."""
        if self._controller:
            self._controller.on_view_file_content(file_path, version)

    def _should_show_restore_conflict(self, file_path: Path) -> bool:
        """Check if 'Restore Conflict' should be shown for a file."""
        if self._controller:
            return self._controller.should_show_restore_conflict(file_path)
        return False

    def _on_restore_conflict(self, file_path: Path):
        """Restore a file to its conflict state."""
        if self._controller:
            self._controller.on_restore_conflict(file_path)

    def _on_open_in_editor(self, file_path: Path):
        """Open file in default external editor (delegates to FileOperationsController)."""
        if self._controller:
            self._controller._window._file_ops_controller.on_open_in_editor(file_path)

    def _on_add_to_gitignore(self, file_path: Path):
        """Add file or pattern to .gitignore."""
        if self._controller:
            self._controller.on_add_to_gitignore(file_path)

    def _on_stash_file(self, file_path: Path):
        """Stash changes for a specific file (delegates to FileOperationsController)."""
        if self._controller:
            self._controller._window._file_ops_controller.on_stash_file(file_path)

    def _on_discard_changes(self, file_change):
        """Forward discard changes request to parent (main_window handles the operation)."""
        self.discard_changes_requested.emit(file_change)

    def _on_discard_changes_bulk(self, file_changes: list):
        """Forward bulk discard changes request to parent (no per-file confirmation)."""
        self.discard_changes_bulk_requested.emit(file_changes)

    def _show_file_list_dialog(self, mode: str) -> None:
        """
        Open file list dialog for given mode.

        Args:
            mode: One of "conflicts", "unstaged", "staged"
        """
        if not self._git_wrapper or not self._status:
            return

        files = self._get_files_for_dialog_mode(mode)
        if not files:
            return

        dialog = FileListDialog(mode=mode, files=files, git_wrapper=self._git_wrapper, parent=self)
        self._current_file_list_dialog = dialog

        self._connect_file_list_dialog_signals(dialog, mode)

        dialog.exec()

    def _get_files_for_dialog_mode(self, mode: str) -> list[FileChange]:
        """Get file list based on dialog mode."""
        if mode == "conflicts":
            return self._get_conflict_files_for_dialog()
        elif mode == "unstaged":
            return self._status.unstaged_changes + [
                FileChange(path=p, status=FileStatus.UNTRACKED, staged=False)
                for p in self._status.untracked_files
            ]
        elif mode == "staged":
            return self._status.staged_changes
        return []

    def _get_conflict_files_for_dialog(self) -> list[FileChange]:
        """Get conflict files including those with conflict markers."""
        files = list(self._status.conflicted_files)

        changed_files = [change.path for change in self._status.unstaged_changes] + [
            change.path for change in self._status.staged_changes
        ]

        for file_path in changed_files:
            if file_path in [fc.path for fc in self._status.conflicted_files]:
                continue
            if self._git_wrapper.file_has_conflict_markers(file_path):
                files.append(FileChange(path=file_path, status=FileStatus.CONFLICTED, staged=False))

        return files

    def _connect_file_list_dialog_signals(self, dialog: FileListDialog, mode: str) -> None:
        """Connect signals for file list dialog based on mode."""
        # Mode-specific signals
        if mode == "unstaged":
            dialog.stage_files_requested.connect(self._on_stage_files)
            dialog.compare_with_staged_requested.connect(self._on_compare_with_staged)
            dialog.add_to_gitignore_requested.connect(self._on_add_to_gitignore)
        elif mode == "staged":
            dialog.unstage_files_requested.connect(self._on_unstage_files)
        elif mode == "conflicts":
            dialog.resolve_conflict_requested.connect(self._on_resolve_conflict_from_dialog)

        # Common signals
        dialog.compare_file_requested.connect(self.compare_file_requested.emit)
        dialog.view_file_comparison_requested.connect(self.view_file_comparison_requested.emit)
        dialog.compare_with_version_requested.connect(self.compare_with_version_requested.emit)
        dialog.view_file_content_requested.connect(self._on_view_file_content)
        dialog.view_file_history_requested.connect(self.view_file_history_requested.emit)
        dialog.restore_conflict_requested.connect(self._on_restore_conflict)
        dialog.open_in_editor_requested.connect(self._on_open_in_editor)
        dialog.discard_changes_requested.connect(self._on_discard_changes)
        dialog.discard_changes_bulk_requested.connect(self._on_discard_changes_bulk)
        dialog.stash_file_requested.connect(self._on_stash_file)

        # Callback and lifecycle signals
        dialog.set_restore_conflict_callback(self._should_show_restore_conflict)
        dialog.files_updated.connect(self.refresh)
        dialog.finished.connect(lambda: setattr(self, "_current_file_list_dialog", None))

    def _on_stage_files(self, file_paths: list[Path]) -> None:
        """Stage multiple files."""
        if self._controller:
            self._controller.on_stage_files(file_paths)

    def _on_unstage_files(self, file_paths: list[Path]) -> None:
        """Unstage multiple files."""
        if self._controller:
            self._controller.on_unstage_files(file_paths)

    def _on_resolve_conflict_from_dialog(self, file_path: Path) -> None:
        """
        Handle resolve conflict request from FileListDialog.

        Emits the resolve_conflict_requested signal and schedules a refresh
        of the dialog after the conflict resolution is complete.

        Args:
            file_path: Path to conflicted file
        """
        # Emit the signal to open merge editor (handled by main_window)
        self.resolve_conflict_requested.emit(file_path)

        # Schedule dialog refresh after conflict resolution
        # Use a timer to give the merge editor time to close and save changes
        QTimer.singleShot(500, self._refresh_file_list_dialog)

    def _refresh_file_list_dialog(self) -> None:
        """Refresh the FileListDialog if it's still open."""
        if hasattr(self, "_current_file_list_dialog") and self._current_file_list_dialog:
            try:
                # Call the dialog's internal refresh method
                self._current_file_list_dialog._refresh_after_bulk_operation()
            except Exception:
                # Dialog might be closed, ignore
                pass

    def _on_toggle_timestamp_filter(self):
        """Toggle visibility of timestamp-only files."""
        self._hide_timestamp_only = self.hide_timestamp_only_btn.isChecked()
        self._apply_insignificant_changes_filter()

    def _on_toggle_line_ending_filter(self):
        """Toggle visibility of line-ending-only files."""
        self._hide_line_ending_only = self.hide_line_ending_only_btn.isChecked()
        self._apply_insignificant_changes_filter()

    def _apply_insignificant_changes_filter(self):
        """Apply timestamp-only and line-ending-only filters to file list."""
        if not self._status:
            return

        # Filter unstaged files
        filtered_changes = []
        for f in self._status.unstaged_changes:
            # Skip timestamp-only if filter is active
            if self._hide_timestamp_only and f.timestamp_only:
                continue
            # Skip line-ending-only if filter is active
            if self._hide_line_ending_only and f.line_ending_only:
                continue
            filtered_changes.append(f)

        # Include untracked files (they don't have these flags)
        unstaged = filtered_changes + [
            FileChange(path=p, status=FileStatus.UNTRACKED, staged=False)
            for p in self._status.untracked_files
        ]

        self.unstaged_list.set_files(unstaged)
        self.unstaged_label.setText(
            self.tr("Unstaged Changes ({count})").format(count=len(unstaged))
        )

    def _apply_timestamp_filter(self):
        """Apply timestamp-only filter to file list (legacy, calls new method)."""
        self._apply_insignificant_changes_filter()

    def _on_revert_timestamp(self, file_path: Path):
        """Revert timestamp for a single file (restore from HEAD)."""
        if self._controller:
            self._controller.on_revert_timestamp(file_path)

    def _on_revert_all_timestamp(self, file_paths: list[Path]):
        """Revert timestamp for multiple files (bulk operation)."""
        if self._controller:
            self._controller.on_revert_all_timestamp(file_paths)

    def _start_timestamp_analysis(self):
        """Start background analysis of modified files for timestamp-only changes."""
        if not self._git_wrapper or not self._status:
            return

        # Get modified files (unstaged only)
        modified_files = [
            f for f in self._status.unstaged_changes if f.status == FileStatus.MODIFIED
        ]

        if not modified_files:
            return

        # Stop previous worker if running
        if self._timestamp_analysis_worker and self._timestamp_analysis_worker.isRunning():
            self._timestamp_analysis_worker.stop()
            self._timestamp_analysis_worker.wait()

        # Use Qt wrapper for thread-safe signal-based callbacks
        # This ensures UI updates happen on the main thread
        from pygitmerge.ui.workers import QtTimestampAnalysisWorker

        file_paths = [fc.path for fc in modified_files if fc.status == FileStatus.MODIFIED]
        if not file_paths:
            return

        self._timestamp_analysis_worker = QtTimestampAnalysisWorker(
            repo_path=self._git_wrapper.repo_path,
            file_paths=file_paths,
            git_wrapper=self._git_wrapper,
            parent=self,
        )

        # Connect signal to slot (thread-safe Qt mechanism)
        self._timestamp_analysis_worker.file_analyzed.connect(self._on_file_analyzed)
        self._timestamp_analysis_worker.start()

    def _on_file_analyzed(
        self, file_path: Path, is_timestamp_only: bool, is_line_ending_only: bool = False
    ):
        """
        Callback when a file has been analyzed for insignificant changes.

        Args:
            file_path: Path to analyzed file
            is_timestamp_only: True if file has only timestamp changes
            is_line_ending_only: True if file has only line ending changes (CRLF<->LF)
        """
        if not self._status:
            return

        # Update the file change object
        for file_change in self._status.unstaged_changes:
            if file_change.path == file_path:
                file_change.timestamp_only = is_timestamp_only
                file_change.line_ending_only = is_line_ending_only
                break

        # Refresh the display
        self._apply_insignificant_changes_filter()
