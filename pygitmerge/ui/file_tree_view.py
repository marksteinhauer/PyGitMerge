# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""File tree view - complete file browser tab."""

import logging
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.collapsible_splitter import CollapsibleSplitter
from pygitmerge.ui.file_content_view import FileContentView
from pygitmerge.ui.file_tree_components import SearchController, TreeRefreshManager
from pygitmerge.ui.file_tree_widget import FileTreeWidget
from pygitmerge.ui.help_button import HelpButtonSmall
from pygitmerge.ui.lazy_tree_manager import LazyFileTreeManager

logger = logging.getLogger(__name__)


class FileTreeView(QWidget):
    """Complete file tree view for browsing repository files.

    Shows all files in repository with status indicators and file content/diff viewer.
    Search and refresh logic delegated to SearchController and TreeRefreshManager.
    """

    refresh_requested = pyqtSignal()
    compare_with_head_requested = pyqtSignal(Path)
    compare_with_version_requested = pyqtSignal(Path)
    compare_with_file_requested = pyqtSignal(Path)
    compare_two_files_requested = pyqtSignal(Path, Path)
    merge_with_file_requested = pyqtSignal(Path)
    merge_two_files_requested = pyqtSignal(Path, Path)
    resolve_conflict_requested = pyqtSignal(Path)
    view_file_comparison_requested = pyqtSignal(Path, str)  # path, status (M/A/D/R)
    file_created = pyqtSignal(Path)
    folder_created = pyqtSignal(Path)
    stash_file_requested = pyqtSignal(Path)
    file_saved = pyqtSignal(Path)
    open_in_editor_requested = pyqtSignal(Path)
    discard_changes_requested = pyqtSignal(object)  # FileChange
    discard_changes_bulk_requested = pyqtSignal(list)  # list[FileChange]
    delete_file_requested = pyqtSignal(Path)
    rename_file_requested = pyqtSignal(Path)
    reveal_in_file_manager_requested = pyqtSignal(Path)
    view_file_history_requested = pyqtSignal(Path)
    files_dropped = pyqtSignal(list, object)  # list[Path], target_dir (Path)

    def __init__(self, git_wrapper: GitWrapper | None = None, parent=None):
        """Initialize file tree view.

        Args:
            git_wrapper: Optional GitWrapper instance
            parent: Parent widget
        """
        super().__init__(parent)

        self._git_wrapper = git_wrapper
        self._respect_gitignore = True  # Default: respect .gitignore
        self._current_filter = "all"  # all, changed, conflicts
        self._lazy_manager: LazyFileTreeManager | None = None

        # Create managers (before _setup_ui so signal connections work)
        self._search_controller = SearchController(self)
        self._refresh_manager = TreeRefreshManager(self)

        self._setup_ui()

        if self._git_wrapper:
            self.refresh()

    def _setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Search row
        search_widget = QWidget()
        search_widget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        search_layout = QHBoxLayout(search_widget)
        search_layout.setContentsMargins(5, 5, 5, 5)

        # Search input with clear button
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText(
            self.tr("Search files... (e.g., app, *.py, src/**/*.json)")
        )
        self._search_input.setClearButtonEnabled(True)
        self._search_input.setToolTip(
            self.tr(
                "Search for files by name:\n\n"
                "Simple text (substring match):\n"
                "- app → files containing 'app' (app.js, myapp.py)\n"
                "- test → files containing 'test'\n\n"
                "Glob patterns (with *, ?, [, {):\n"
                "- *.py → all Python files\n"
                "- *test*.py → files with 'test' in the name\n"
                "- src/**/*.json → JSON files in src and subdirs\n"
                "- config.* → files named config with any extension"
            )
        )
        self._search_input.textChanged.connect(self._search_controller.on_search_text_changed)
        self._search_input.returnPressed.connect(self._search_controller.on_search_return_pressed)
        search_layout.addWidget(self._search_input, stretch=1)

        # Search history dropdown button
        self._history_btn = QPushButton("🕒 " + self.tr("Recent") + " ▼")
        self._history_btn.setToolTip(self.tr("Recent searches"))
        self._history_btn.clicked.connect(self._search_controller.show_search_history)
        search_layout.addWidget(self._history_btn)

        # Search mode combo box
        mode_label = QLabel(self.tr("Mode:"))
        search_layout.addWidget(mode_label)

        self._search_mode_combo = QComboBox()
        self._search_mode_combo.setMinimumWidth(138)
        self._search_mode_combo.addItem("📄 " + self.tr("Filename"), "filename")
        self._search_mode_combo.addItem("🔍 " + self.tr("Content"), "content")
        self._search_mode_combo.setToolTip(
            self.tr(
                "Search mode:\n"
                "- Filename: Match file names with glob patterns\n"
                "- Content: Search for text inside files"
            )
        )
        self._search_mode_combo.currentIndexChanged.connect(
            self._search_controller.on_search_mode_changed
        )
        search_layout.addWidget(self._search_mode_combo)

        # Advanced search button
        self._advanced_search_btn = QPushButton("⚙ " + self.tr("Advanced"))
        self._advanced_search_btn.setToolTip(self.tr("Advanced search options"))
        self._advanced_search_btn.clicked.connect(self._search_controller.show_advanced_search)
        search_layout.addWidget(self._advanced_search_btn)

        # Search help button
        search_help_btn = HelpButtonSmall(
            "features/files-view",
            anchor="file-search",
            tooltip=self.tr("Help with file search"),
        )
        search_layout.addWidget(search_help_btn)

        layout.addWidget(search_widget)

        # Search options row (visible only in content mode)
        self._search_options_widget = QWidget()
        self._search_options_widget.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        options_layout = QHBoxLayout(self._search_options_widget)
        options_layout.setContentsMargins(5, 0, 5, 5)

        self._regex_checkbox = QCheckBox(self.tr("Regex"))
        self._regex_checkbox.setToolTip(self.tr("Treat search pattern as regular expression"))
        self._regex_checkbox.stateChanged.connect(self._search_controller.on_regex_changed)
        options_layout.addWidget(self._regex_checkbox)

        self._case_sensitive_checkbox = QCheckBox(self.tr("Case sensitive"))
        self._case_sensitive_checkbox.setToolTip(self.tr("Match exact case (Aa ≠ aa)"))
        self._case_sensitive_checkbox.stateChanged.connect(
            self._search_controller.on_case_sensitive_changed
        )
        options_layout.addWidget(self._case_sensitive_checkbox)

        options_layout.addStretch()
        self._search_options_widget.hide()  # Hidden by default (filename mode)
        layout.addWidget(self._search_options_widget)

        # Content search progress row (hidden by default)
        self._search_progress_widget = QWidget()
        self._search_progress_widget.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        progress_layout = QHBoxLayout(self._search_progress_widget)
        progress_layout.setContentsMargins(5, 0, 5, 5)

        self._search_progress_label = QLabel(self.tr("Searching..."))
        progress_layout.addWidget(self._search_progress_label)

        self._search_progress_bar = QProgressBar()
        self._search_progress_bar.setMaximumHeight(16)
        self._search_progress_bar.setTextVisible(True)
        progress_layout.addWidget(self._search_progress_bar, stretch=1)

        self._search_cancel_btn = QPushButton(self.tr("Cancel"))
        self._search_cancel_btn.setMaximumWidth(80)
        self._search_cancel_btn.clicked.connect(self._search_controller.cancel_content_search)
        progress_layout.addWidget(self._search_cancel_btn)

        self._search_progress_widget.hide()
        layout.addWidget(self._search_progress_widget)

        # Filter row with gitignore toggle and filter combo
        filter_widget = QWidget()
        filter_widget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        filter_layout = QHBoxLayout(filter_widget)
        filter_layout.setContentsMargins(5, 0, 5, 5)

        # Gitignore toggle checkbox
        self._gitignore_checkbox = QCheckBox(self.tr("Respect .gitignore"))
        self._gitignore_checkbox.setChecked(True)
        self._gitignore_checkbox.setToolTip(self.tr("Hide files matching .gitignore patterns"))
        self._gitignore_checkbox.stateChanged.connect(self._refresh_manager.on_gitignore_changed)
        filter_layout.addWidget(self._gitignore_checkbox)

        filter_layout.addStretch()

        # Filter combo box
        filter_label = QLabel(self.tr("Show:"))
        filter_layout.addWidget(filter_label)

        self._filter_combo = QComboBox()
        self._filter_combo.addItem(self.tr("All Files"), "all")
        self._filter_combo.addItem(self.tr("Changed Only"), "changed")
        self._filter_combo.addItem(self.tr("Changed (ign. Timestamps)"), "changed_no_timestamp")
        self._filter_combo.addItem(self.tr("Changed (ign. Line Endings)"), "changed_no_line_ending")
        self._filter_combo.addItem(
            self.tr("Changed (ign. Timestamps + Line Endings)"), "changed_no_insignificant"
        )
        self._filter_combo.addItem(self.tr("Conflicts Only"), "conflicts")
        self._filter_combo.setToolTip(
            self.tr(
                "Filter which files to show:\n"
                "- All Files: All files in the repository\n"
                "- Changed Only: Modified, added, deleted, or untracked files\n"
                "- Changed (ign. Timestamps): Exclude timestamp-only changes\n"
                "- Changed (ign. Line Endings): Exclude line-ending-only changes\n"
                "- Changed (ign. Timestamps + Line Endings): Exclude both types\n"
                "- Conflicts Only: Files with merge conflicts"
            )
        )
        self._filter_combo.currentIndexChanged.connect(self._refresh_manager.on_filter_changed)
        filter_layout.addWidget(self._filter_combo)

        filter_layout.addSpacing(10)

        # Help button
        help_btn = HelpButtonSmall("features/files-view", tooltip=self.tr("Help with Files view"))
        filter_layout.addWidget(help_btn)

        layout.addWidget(filter_widget)

        # Main collapsible splitter (tree on left, content on right)
        splitter = CollapsibleSplitter(Qt.Orientation.Horizontal)

        # File tree
        self._tree_widget = FileTreeWidget()
        self._tree_widget.file_selected.connect(self._on_file_selected)
        self._tree_widget.file_double_clicked.connect(self._on_file_double_clicked)
        self._tree_widget.compare_with_head_requested.connect(self.compare_with_head_requested.emit)
        self._tree_widget.compare_with_version_requested.connect(
            self.compare_with_version_requested.emit
        )
        self._tree_widget.compare_with_file_requested.connect(self.compare_with_file_requested.emit)
        self._tree_widget.compare_two_files_requested.connect(self.compare_two_files_requested.emit)
        self._tree_widget.merge_with_file_requested.connect(self.merge_with_file_requested.emit)
        self._tree_widget.merge_two_files_requested.connect(self.merge_two_files_requested.emit)
        self._tree_widget.view_file_comparison_requested.connect(
            self.view_file_comparison_requested.emit
        )
        self._tree_widget.file_created.connect(self._on_file_created)
        self._tree_widget.folder_created.connect(self._on_folder_created)
        self._tree_widget.files_dropped.connect(self.files_dropped.emit)
        self._tree_widget.folder_selected.connect(self._on_folder_selected)
        self._tree_widget.stash_file_requested.connect(self.stash_file_requested.emit)
        self._tree_widget.open_in_editor_requested.connect(self.open_in_editor_requested.emit)
        self._tree_widget.discard_changes_requested.connect(self.discard_changes_requested.emit)
        self._tree_widget.discard_changes_bulk_requested.connect(
            self.discard_changes_bulk_requested.emit
        )
        self._tree_widget.delete_file_requested.connect(self.delete_file_requested.emit)
        self._tree_widget.rename_file_requested.connect(self.rename_file_requested.emit)
        self._tree_widget.reveal_in_file_manager_requested.connect(
            self.reveal_in_file_manager_requested.emit
        )
        self._tree_widget.view_file_history_requested.connect(self.view_file_history_requested.emit)

        # Content view
        self._content_view = FileContentView()
        self._content_view.resolve_conflict_requested.connect(self.resolve_conflict_requested.emit)
        self._content_view.file_saved.connect(self.file_saved.emit)

        splitter.addWidget(self._tree_widget, panel_title=self.tr("File Tree"), panel_icon="📁")
        splitter.addWidget(self._content_view, panel_title=self.tr("Content"), panel_icon="📄")

        # Set initial sizes (40% tree, 60% content)
        splitter.setSizes([400, 600])

        layout.addWidget(splitter)

        # Keyboard shortcuts
        # Ctrl+F: Focus search field
        find_shortcut = QShortcut(QKeySequence.StandardKey.Find, self)
        find_shortcut.activated.connect(self._focus_search)

        # Escape: Clear search
        escape_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        escape_shortcut.activated.connect(self._clear_search)

    # --- Property passthroughs for test compatibility ---

    @property
    def _search_text(self):
        return self._search_controller._search_text

    @_search_text.setter
    def _search_text(self, value):
        self._search_controller._search_text = value

    @property
    def _search_mode(self):
        return self._search_controller._search_mode

    @_search_mode.setter
    def _search_mode(self, value):
        self._search_controller._search_mode = value

    @property
    def _content_search_results(self):
        return self._search_controller._content_search_results

    @_content_search_results.setter
    def _content_search_results(self, value):
        self._search_controller._content_search_results = value

    @property
    def _content_search_worker(self):
        return self._search_controller._content_search_worker

    @property
    def _is_regex(self):
        return self._search_controller._is_regex

    @_is_regex.setter
    def _is_regex(self, value):
        self._search_controller._is_regex = value

    @property
    def _case_sensitive(self):
        return self._search_controller._case_sensitive

    @_case_sensitive.setter
    def _case_sensitive(self, value):
        self._search_controller._case_sensitive = value

    @property
    def _search_history(self):
        return self._search_controller._search_history

    @property
    def _advanced_search_options(self):
        return self._search_controller._advanced_search_options

    @property
    def _search_debounce_timer(self):
        return self._search_controller._search_debounce_timer

    # --- Method passthroughs for test compatibility ---

    def _matches_glob_pattern(self, file_path):
        return self._search_controller.matches_glob_pattern(file_path)

    def _add_to_search_history(self, term):
        self._search_controller.add_to_search_history(term)

    def _clear_search_history(self):
        self._search_controller.clear_search_history()

    def _on_history_item_selected(self, term):
        self._search_controller.on_history_item_selected(term)

    def _cancel_content_search(self):
        self._search_controller.cancel_content_search()

    # --- Public API ---

    def set_git_wrapper(self, git_wrapper: GitWrapper):
        """Set git wrapper.

        Args:
            git_wrapper: GitWrapper instance
        """
        self._git_wrapper = git_wrapper
        self._content_view.set_git_wrapper(git_wrapper)

        # Clean up old lazy manager
        if self._lazy_manager:
            self._lazy_manager.clear()
            self._lazy_manager = None

        # Set repo root for file tree (needed for file creation)
        if git_wrapper:
            info = git_wrapper.get_repository_info()
            if info.work_dir:
                self._tree_widget.set_repo_root(info.work_dir)
                # Create lazy manager for this repo
                self._lazy_manager = LazyFileTreeManager(info.work_dir, self)
                self._tree_widget.set_lazy_manager(self._lazy_manager)

    def clear(self) -> None:
        """Clear all file tree data and reset view to empty state."""
        self._git_wrapper = None

        # Clean up lazy manager
        if self._lazy_manager:
            self._lazy_manager.clear()
            self._lazy_manager = None

        self._tree_widget.clear()
        self._content_view.clear()
        self._search_input.clear()
        self._content_search_results = {}

    def refresh(self):
        """Refresh file tree."""
        self._refresh_manager.refresh()

    def refresh_current_file(self):
        """Reload the currently displayed file in the content view."""
        self._content_view.refresh_current_file()

    # --- UI focus helpers ---

    def _focus_search(self):
        """Focus the search input field."""
        self._search_input.setFocus()
        self._search_input.selectAll()

    def _clear_search(self):
        """Clear search and reset to show all files."""
        if self._search_input.text():
            self._search_input.clear()
        elif self._search_input.hasFocus():
            # If already empty and focused, remove focus
            self._tree_widget.setFocus()

    # --- File event handlers ---

    def _on_file_selected(self, file_path: Path, is_changed: bool):
        """Handle file selection."""
        # Pass search results if available for this file
        search_results = self._content_search_results.get(file_path)
        self._content_view.show_file(file_path, is_changed, search_results)

    def _on_file_double_clicked(self, file_path: Path, is_changed: bool):
        """Handle file double-click."""
        search_results = self._content_search_results.get(file_path)
        self._content_view.show_file(file_path, is_changed, search_results)

    def _on_folder_selected(self, folder_path: Path):
        """Handle folder selection - clear content view."""
        self._content_view.clear_content()

    def _on_file_created(self, file_path: Path):
        """Handle file creation."""
        self.refresh()
        self._content_view.show_file(file_path, is_changed=False)
        self.file_created.emit(file_path)

    def _on_folder_created(self, folder_path: Path):
        """Handle folder creation."""
        self.refresh()
        self.folder_created.emit(folder_path)
