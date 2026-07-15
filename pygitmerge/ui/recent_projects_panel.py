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
Recent Projects Panel widget for quick repository switching.

Shows recently opened Git repositories in a panel integrated
with QSplitter, allowing users to quickly switch between projects.
"""

import platform
import subprocess
from pathlib import Path

from PyQt6.QtCore import QSettings, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QStackedWidget,
    QStyledItemDelegate,
    QVBoxLayout,
    QWidget,
)

# Custom role for marking current repository
CURRENT_REPO_ROLE = Qt.ItemDataRole.UserRole + 1


class RepoItemDelegate(QStyledItemDelegate):
    """Custom delegate to render repository items with name and path."""

    def paint(self, painter, option, index):
        """Paint the item with two-line layout (name + path)."""
        try:
            from PyQt6.QtGui import QColor, QFont, QFontMetrics
            from PyQt6.QtWidgets import QStyle

            text = index.data(Qt.ItemDataRole.DisplayRole)
            if not text:
                return

            painter.save()

            is_selected = option.state & QStyle.StateFlag.State_Selected
            is_current = index.data(CURRENT_REPO_ROLE) is True

            # Background
            if is_selected:
                painter.fillRect(option.rect, option.palette.highlight())

            # Split into name and path
            lines = text.split("\n")
            name = lines[0] if lines else ""
            path = lines[1] if len(lines) > 1 else ""

            # Parse branch from name (format: "RepoName (branch)")
            branch = None
            repo_name = name
            if " (" in name and name.endswith(")"):
                parts = name.rsplit(" (", 1)
                repo_name = parts[0]
                branch = parts[1][:-1]  # Remove trailing ')'

            # Detect dark mode from background
            bg_color = option.palette.window().color()
            is_dark = bg_color.lightness() < 128

            # Color scheme
            if is_selected:
                name_color = QColor(option.palette.highlightedText().color())
                path_color = QColor(option.palette.highlightedText().color())
                branch_color = QColor(option.palette.highlightedText().color())
            else:
                if is_dark:
                    name_color = QColor("#e0e0e0")
                    path_color = QColor("#6a6a6a")
                    branch_color = QColor("#5fafff")  # Light blue for dark theme
                else:
                    name_color = QColor("#1a1a1a")
                    path_color = QColor("#888888")
                    branch_color = QColor("#0066cc")  # Blue for light theme

            # Calculate positions
            rect = option.rect
            padding = 6
            icon_width = 0

            # Draw pin icon for current repo
            if is_current:
                icon_text = "📌"
                icon_font = QFont(option.font)
                icon_font.setPointSize(10)
                painter.setFont(icon_font)
                painter.setPen(name_color)

                icon_rect = rect.adjusted(padding, 4, 0, 0)
                painter.drawText(
                    icon_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, icon_text
                )
                icon_width = 20  # Space for icon

            available_width = rect.width() - (padding * 2) - icon_width

            # Draw name (bold for current repo)
            name_font = QFont(option.font)
            name_font.setBold(True)
            # Make current repo name slightly larger
            name_font.setPointSize(11 if is_current else 10)
            painter.setFont(name_font)
            painter.setPen(name_color)

            name_metrics = QFontMetrics(name_font)

            # If we have a branch, draw repo name and branch separately
            if branch:
                # Draw repo name
                name_rect = rect.adjusted(padding + icon_width, 4, -padding, 0)
                painter.drawText(
                    name_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, repo_name
                )

                # Calculate position for branch (after repo name with space)
                repo_width = name_metrics.horizontalAdvance(repo_name)

                # Draw branch in different color
                branch_font = QFont(option.font)
                branch_font.setBold(False)  # Branch not bold
                branch_font.setPointSize(10 if is_current else 9)
                painter.setFont(branch_font)
                painter.setPen(branch_color)

                branch_text = f" ({branch})"
                branch_rect = rect.adjusted(padding + icon_width + repo_width, 4, -padding, 0)

                # Elide branch if necessary
                branch_metrics = QFontMetrics(branch_font)
                remaining_width = available_width - repo_width
                if remaining_width > 0:
                    elided_branch = branch_metrics.elidedText(
                        branch_text, Qt.TextElideMode.ElideRight, remaining_width
                    )
                    painter.drawText(
                        branch_rect,
                        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                        elided_branch,
                    )
            else:
                # No branch - draw name as before
                elided_name = name_metrics.elidedText(
                    name, Qt.TextElideMode.ElideRight, available_width
                )
                name_rect = rect.adjusted(padding + icon_width, 4, -padding, 0)
                painter.drawText(
                    name_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, elided_name
                )

            # Draw path (smaller, elided)
            path_font = QFont(option.font)
            path_font.setPointSize(8)
            painter.setFont(path_font)
            painter.setPen(path_color)

            path_metrics = QFontMetrics(path_font)
            elided_path = path_metrics.elidedText(
                path, Qt.TextElideMode.ElideMiddle, available_width
            )
            path_rect = rect.adjusted(padding + icon_width, 22, -padding, -4)
            painter.drawText(
                path_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, elided_path
            )

            painter.restore()
        except Exception:
            if painter.isActive():
                painter.restore()
            super().paint(painter, option, index)

    def sizeHint(self, option, index):
        """Return size hint for two-line layout."""
        return QSize(0, 42)


class RecentProjectsPanel(QWidget):
    """
    Panel widget showing recent repositories for quick switching.

    This is a fixed panel (not a dock widget) that integrates with
    QSplitter for resizing. Uses IDE-style architecture.

    Features:
    - List of recently opened repositories
    - Double-click or Enter to open
    - Context menu with additional actions
    - Remove repositories from list
    - Highlights current repository
    """

    # Signal emitted when user wants to open a repository
    repository_selected = pyqtSignal(Path)
    # Signal emitted when user wants to close the current repository
    repository_close_requested = pyqtSignal()
    # Signal emitted when panel visibility changes
    visibility_changed = pyqtSignal(bool)

    MAX_RECENT_REPOS = 20  # Default, can be configured in settings

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self.setObjectName("recentProjectsPanel")
        self.setMinimumWidth(180)

        self._current_repo: Path | None = None
        self._max_repos = self._load_max_repos_setting()

        self._setup_ui()
        self._setup_context_menu()
        self._setup_shortcuts()
        self._apply_styles()
        self._load_sort_preference()
        self._load_recent_repositories()

    def _setup_ui(self) -> None:
        """Setup the UI components."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header with count
        header = QFrame()
        header.setObjectName("recentPanelHeader")
        header.setFixedHeight(28)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 0, 8, 0)
        header_layout.setSpacing(8)

        header_label = QLabel(self.tr("Repositories"))
        header_label.setObjectName("headerLabel")
        header_layout.addWidget(header_label)

        # Count label
        self._count_label = QLabel("0")
        self._count_label.setObjectName("countLabel")
        header_layout.addWidget(self._count_label)

        header_layout.addStretch()

        main_layout.addWidget(header)

        # Search box
        self._search_box = QLineEdit()
        self._search_box.setObjectName("searchBox")
        self._search_box.setPlaceholderText(self.tr("Filter by name..."))
        self._search_box.setClearButtonEnabled(True)
        self._search_box.textChanged.connect(self._on_search_changed)
        main_layout.addWidget(self._search_box)

        # Sort dropdown
        sort_layout = QHBoxLayout()
        sort_layout.setContentsMargins(8, 4, 8, 4)
        sort_layout.setSpacing(8)

        sort_label = QLabel(self.tr("Sort by:"))
        sort_layout.addWidget(sort_label)

        self._sort_combo = QComboBox()
        self._sort_combo.setObjectName("sortCombo")
        self._sort_combo.addItem(self.tr("Recently Used"), "recently_used")
        self._sort_combo.addItem(self.tr("Name (A-Z)"), "name_az")
        self._sort_combo.addItem(self.tr("Name (Z-A)"), "name_za")
        self._sort_combo.addItem(self.tr("Path (A-Z)"), "path_az")
        self._sort_combo.currentIndexChanged.connect(self._on_sort_changed)
        sort_layout.addWidget(self._sort_combo, 1)

        sort_container = QWidget()
        sort_container.setLayout(sort_layout)
        main_layout.addWidget(sort_container)

        # Container for list and empty state (stacked layout)
        self._content_stack = QStackedWidget()
        self._content_stack.setObjectName("contentStack")

        # Repository list (page 0)
        self._repo_list = QListWidget()
        self._repo_list.setObjectName("repoList")
        self._repo_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._repo_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._repo_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._repo_list.setSpacing(2)
        self._repo_list.itemDoubleClicked.connect(self._on_item_double_clicked)
        self._repo_list.setItemDelegate(RepoItemDelegate(self._repo_list))
        # Prevent selection change on single click - only on actual repository open
        self._repo_list.itemSelectionChanged.connect(self._on_selection_changed)

        self._content_stack.addWidget(self._repo_list)

        # Empty state label (page 1)
        self._empty_label = QLabel(self.tr("No repositories"))
        self._empty_label.setObjectName("emptyLabel")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._content_stack.addWidget(self._empty_label)

        # Add stacked widget to main layout (takes remaining space)
        main_layout.addWidget(self._content_stack, 1)

    def _setup_context_menu(self) -> None:
        """Setup context menu for repository items."""
        self._repo_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._repo_list.customContextMenuRequested.connect(self._show_context_menu)

    def _setup_shortcuts(self) -> None:
        """Setup keyboard shortcuts."""
        # Enter to open selected
        enter_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Return), self._repo_list)
        enter_shortcut.activated.connect(self._open_selected)

        # Delete to remove from list
        delete_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Delete), self._repo_list)
        delete_shortcut.activated.connect(self._remove_selected)

    def _load_max_repos_setting(self) -> int:
        """Load max recent repos setting from QSettings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")
        return settings.value("repository/max_recent_repos", self.MAX_RECENT_REPOS, type=int)

    def _get_branch_name(self, repo_path: Path) -> str | None:
        """
        Get current branch name for a repository.

        Args:
            repo_path: Path to the repository

        Returns:
            Branch name or None if not available
        """
        try:
            from pygitmerge.core.git_wrapper import GitWrapper

            git = GitWrapper(str(repo_path))
            return git.get_current_branch()
        except Exception:
            return None

    def _show_context_menu(self, position) -> None:
        """Show context menu at position."""
        item = self._repo_list.itemAt(position)
        if not item:
            return

        path = item.data(Qt.ItemDataRole.UserRole)
        is_current = self._current_repo and path == str(self._current_repo)
        repo_name = self.get_display_name(Path(path))

        # Visually highlight the right-clicked item, remember previous by path
        self._repo_list.blockSignals(True)
        prev_item = self._repo_list.currentItem()
        prev_path = prev_item.data(Qt.ItemDataRole.UserRole) if prev_item else None
        self._repo_list.setCurrentItem(item)
        self._repo_list.blockSignals(False)

        menu = QMenu(self)

        if is_current:
            close_action = QAction(self.tr('Close "{name}"').format(name=repo_name), self)
            close_action.triggered.connect(self._close_current_repository)
            menu.addAction(close_action)
        else:
            open_action = QAction(self.tr('Open "{name}"').format(name=repo_name), self)
            open_action.triggered.connect(self._open_selected)
            menu.addAction(open_action)

        menu.addSeparator()

        open_folder_action = QAction(self.tr("Open in File Manager"), self)
        open_folder_action.triggered.connect(lambda: self._open_in_file_manager(item))
        menu.addAction(open_folder_action)

        copy_path_action = QAction(self.tr("Copy Path"), self)
        copy_path_action.triggered.connect(lambda: self._copy_path(item))
        menu.addAction(copy_path_action)

        menu.addSeparator()

        display_name_action = QAction(self.tr("Set Display Name..."), self)
        display_name_action.triggered.connect(lambda: self._set_display_name(item))
        menu.addAction(display_name_action)

        if not is_current:
            menu.addSeparator()

            remove_action = QAction(
                self.tr('Remove "{name}" from List').format(name=repo_name), self
            )
            remove_action.triggered.connect(self._remove_selected)
            menu.addAction(remove_action)

        menu.exec(self._repo_list.mapToGlobal(position))

        # Restore previous selection after menu closes
        # Find item by path since the original QListWidgetItem may have been deleted
        self._repo_list.blockSignals(True)
        restored = False
        if prev_path:
            for i in range(self._repo_list.count()):
                candidate = self._repo_list.item(i)
                if candidate and candidate.data(Qt.ItemDataRole.UserRole) == prev_path:
                    self._repo_list.setCurrentItem(candidate)
                    restored = True
                    break
        if not restored:
            self._repo_list.clearSelection()
        self._repo_list.blockSignals(False)

    def _open_selected(self) -> None:
        """Open the selected repository."""
        item = self._repo_list.currentItem()
        if item:
            path = item.data(Qt.ItemDataRole.UserRole)
            if path:
                self.repository_selected.emit(Path(path))

    def _close_current_repository(self) -> None:
        """Close the currently active repository."""
        self.repository_close_requested.emit()

    def remove_repository(self, repo_path: Path) -> None:
        """Remove a repository from the list and settings by path.

        Args:
            repo_path: Path to the repository to remove
        """
        path_str = str(repo_path)

        # Remove from settings
        settings = QSettings("PyGitMerge", "PyGitMerge")
        recent = settings.value("repository/recent", [])
        if not isinstance(recent, list):
            recent = [recent] if recent else []

        if path_str in recent:
            recent.remove(path_str)
            settings.setValue("repository/recent", recent)

        # Remove from UI list
        for i in range(self._repo_list.count()):
            item = self._repo_list.item(i)
            if item and item.data(Qt.ItemDataRole.UserRole) == path_str:
                self._repo_list.takeItem(i)
                break

        self._update_count_label()
        self._update_empty_state()

    def _remove_selected(self) -> None:
        """Remove selected repository from list.

        If the removed repository is the currently active one,
        it will be closed first.
        """
        item = self._repo_list.currentItem()
        if not item:
            return

        path = item.data(Qt.ItemDataRole.UserRole)
        if not path:
            return

        # Close repo if it's the currently active one
        if self._current_repo and path == str(self._current_repo):
            self.repository_close_requested.emit()
            return  # close_repository() handles list removal

        # Remove non-active repo from settings and list
        self.remove_repository(Path(path))

    def _open_in_file_manager(self, item: QListWidgetItem) -> None:
        """Open repository folder in system file manager."""
        path = item.data(Qt.ItemDataRole.UserRole)
        if not path:
            return

        system = platform.system()
        try:
            if system == "Linux":
                subprocess.Popen(["xdg-open", path])
            elif system == "Darwin":
                subprocess.Popen(["open", path])
            elif system == "Windows":
                subprocess.Popen(["explorer", path])
        except Exception:
            pass

    def _copy_path(self, item: QListWidgetItem) -> None:
        """Copy repository path to clipboard."""
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            clipboard = QApplication.clipboard()
            clipboard.setText(path)

    def _set_display_name(self, item: QListWidgetItem) -> None:
        """Set a custom display name for a repository via input dialog."""
        path = item.data(Qt.ItemDataRole.UserRole)
        if not path:
            return

        repo_path = Path(path)
        current_name = self.get_display_name(repo_path)

        new_name, ok = QInputDialog.getText(
            self,
            self.tr("Set Display Name"),
            self.tr("Display name for {path}:").format(path=repo_path.name),
            text=current_name,
        )

        if ok:
            # Empty string or same as folder name → clear custom name
            if not new_name.strip() or new_name.strip() == repo_path.name:
                self.set_display_name(repo_path, "")
            else:
                self.set_display_name(repo_path, new_name.strip())

            # Refresh list to show new name
            self._load_recent_repositories()
            if self._current_repo:
                self._update_selection()
            if self._search_box.text():
                self._on_search_changed(self._search_box.text())

    def _on_selection_changed(self) -> None:
        """
        Handle selection change.

        Reset selection to current repository if user clicks on a different item
        without actually opening it. This ensures the visual selection only changes
        when a repository is actually opened (via double-click or Enter).
        """
        selected_items = self._repo_list.selectedItems()
        if not selected_items:
            # No selection - restore current repo selection
            self._restore_current_selection()
            return

        selected_item = selected_items[0]
        selected_path = selected_item.data(Qt.ItemDataRole.UserRole)

        # If selection doesn't match current repo, restore current selection
        if self._current_repo and selected_path != str(self._current_repo):
            self._restore_current_selection()
        elif not self._current_repo:
            # No current repo - clear selection
            self._repo_list.clearSelection()

    def _restore_current_selection(self) -> None:
        """Restore selection to the current repository."""
        if not self._current_repo:
            self._repo_list.clearSelection()
            return

        # Find and select the current repo item
        for i in range(self._repo_list.count()):
            item = self._repo_list.item(i)
            if item and item.data(Qt.ItemDataRole.UserRole) == str(self._current_repo):
                # Block signals to avoid recursion
                self._repo_list.blockSignals(True)
                self._repo_list.setCurrentItem(item)
                self._repo_list.blockSignals(False)
                return

        # Current repo not in list - clear selection
        self._repo_list.clearSelection()

    def _on_item_double_clicked(self, item: QListWidgetItem) -> None:
        """Handle double-click on repository item."""
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            self.repository_selected.emit(Path(path))

    def _load_recent_repositories(self) -> None:
        """Load recent repositories from QSettings and apply current sort."""
        self._repo_list.clear()

        settings = QSettings("PyGitMerge", "PyGitMerge")
        recent = settings.value("repository/recent", [])

        if not isinstance(recent, list):
            recent = [recent] if recent else []

        for repo_path in recent:
            path = Path(repo_path)
            if path.exists():
                self._add_repo_item(path)

        self._update_count_label()
        self._update_empty_state()

        # Re-apply current sort mode after loading
        self._apply_current_sort()

    @staticmethod
    def get_display_name(path: Path) -> str:
        """Get display name for a repository, falling back to folder name.

        Args:
            path: Path to the repository

        Returns:
            Custom display name or path.name as fallback
        """
        settings = QSettings("PyGitMerge", "PyGitMerge")
        display_names = settings.value("repository/display_names", {})
        if isinstance(display_names, dict):
            return display_names.get(str(path), path.name)
        return path.name

    @staticmethod
    def set_display_name(path: Path, display_name: str) -> None:
        """Set or clear a custom display name for a repository.

        Args:
            path: Path to the repository
            display_name: Custom name, or empty string to clear
        """
        settings = QSettings("PyGitMerge", "PyGitMerge")
        display_names = settings.value("repository/display_names", {})
        if not isinstance(display_names, dict):
            display_names = {}
        if display_name:
            display_names[str(path)] = display_name
        else:
            display_names.pop(str(path), None)
        settings.setValue("repository/display_names", display_names)

    def _add_repo_item(self, path: Path) -> None:
        """Add a repository item to the list."""
        name = self.get_display_name(path)

        # Get current branch
        branch = self._get_branch_name(path)
        if branch:
            name_with_branch = f"{name} ({branch})"
        else:
            name_with_branch = name

        display_text = f"{name_with_branch}\n{str(path)}"

        item = QListWidgetItem(display_text)
        item.setData(Qt.ItemDataRole.UserRole, str(path))
        item.setSizeHint(QSize(0, 42))

        # Mark as current repo
        is_current = self._current_repo and path == self._current_repo
        item.setData(CURRENT_REPO_ROLE, is_current)

        self._repo_list.addItem(item)

        # Select and highlight current repo (block signals to avoid triggering selection changed)
        if is_current:
            self._repo_list.blockSignals(True)
            self._repo_list.setCurrentItem(item)
            self._repo_list.blockSignals(False)

    def _update_count_label(self) -> None:
        """Update the repository count label with visible/total format."""
        total_count = self._repo_list.count()
        visible_count = sum(1 for i in range(total_count) if not self._repo_list.item(i).isHidden())

        # Show "X/Y" if filtered, otherwise just "Y"
        if visible_count < total_count:
            self._count_label.setText(f"{visible_count}/{total_count}")
        else:
            self._count_label.setText(str(total_count))

    def _update_empty_state(self) -> None:
        """Show/hide empty state label by switching stacked widget pages."""
        is_empty = self._repo_list.count() == 0
        # Switch to empty label (page 1) if empty, otherwise show list (page 0)
        self._content_stack.setCurrentIndex(1 if is_empty else 0)

    def showEvent(self, event) -> None:
        """Handle show event."""
        super().showEvent(event)
        self.visibility_changed.emit(True)

    def hideEvent(self, event) -> None:
        """Handle hide event."""
        super().hideEvent(event)
        self.visibility_changed.emit(False)

    def refresh(self) -> None:
        """Refresh the repository list."""
        self._load_recent_repositories()

    def update_current_repository_branch(self) -> None:
        """
        Update only the branch display for the current repository.

        This is called after branch operations (checkout, merge, rebase)
        to immediately reflect the new branch without refreshing the entire list.
        """
        if not self._current_repo:
            return

        # Find the item for the current repository
        for i in range(self._repo_list.count()):
            item = self._repo_list.item(i)
            if item and item.data(Qt.ItemDataRole.UserRole) == str(self._current_repo):
                # Get updated branch name
                branch = self._get_branch_name(self._current_repo)
                name = self._current_repo.name

                if branch:
                    name_with_branch = f"{name} ({branch})"
                else:
                    name_with_branch = name

                # Update display text
                display_text = f"{name_with_branch}\n{str(self._current_repo)}"
                item.setText(display_text)

                # Force repaint
                self._repo_list.update()
                return

    def set_current_repository(self, path: Path | None, update_selection: bool = True) -> None:
        """
        Set the current repository for highlighting.

        Args:
            path: Path to the current repository
            update_selection: If True, immediately update the selection.
                             If False, only set the internal state
                             (useful when followed by refresh()).
        """
        self._current_repo = path
        # Update selection to match current repository
        if update_selection:
            self._update_selection()

    def _update_selection(self) -> None:
        """Update the list selection to match the current repository."""
        if not self._current_repo:
            self._repo_list.blockSignals(True)
            self._repo_list.clearSelection()
            self._repo_list.blockSignals(False)
            return

        # Find and select the current repo item
        for i in range(self._repo_list.count()):
            item = self._repo_list.item(i)
            if item and item.data(Qt.ItemDataRole.UserRole) == str(self._current_repo):
                # Block signals to avoid triggering selection changed handler
                self._repo_list.blockSignals(True)
                self._repo_list.setCurrentItem(item)
                self._repo_list.blockSignals(False)
                return

        # Current repo not in list - clear selection
        self._repo_list.blockSignals(True)
        self._repo_list.clearSelection()
        self._repo_list.blockSignals(False)

    def _load_sort_preference(self) -> None:
        """Load sort preference from QSettings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")
        sort_mode = settings.value("repository/sort_mode", "recently_used")

        # Find and select the sort mode in combo box
        for i in range(self._sort_combo.count()):
            if self._sort_combo.itemData(i) == sort_mode:
                self._sort_combo.blockSignals(True)
                self._sort_combo.setCurrentIndex(i)
                self._sort_combo.blockSignals(False)
                break

    def _apply_current_sort(self) -> None:
        """Apply the current sort mode without triggering signals."""
        current_index = self._sort_combo.currentIndex()
        if current_index < 0:
            return

        sort_mode = self._sort_combo.itemData(current_index)
        if not sort_mode or sort_mode == "recently_used":
            # No sorting needed - already in "recently used" order
            return

        # Apply sort without saving preference or triggering signals
        self._sort_repositories(sort_mode)

    def _on_sort_changed(self, index: int) -> None:
        """
        Handle sort mode change - resort repository list.

        IMPORTANT: Current repository ALWAYS stays at position 1!
        """
        sort_mode = self._sort_combo.itemData(index)
        if not sort_mode:
            return

        # Save preference
        settings = QSettings("PyGitMerge", "PyGitMerge")
        settings.setValue("repository/sort_mode", sort_mode)

        # Apply sort
        self._sort_repositories(sort_mode)

    def _sort_repositories(self, sort_mode: str) -> None:
        """Sort repositories according to the given mode.

        IMPORTANT: Current repository ALWAYS stays at position 1!
        """
        if sort_mode == "recently_used":
            # Reload original order from QSettings (not "keep current order",
            # because the current order may be sorted by name/path)
            self._load_recent_repositories()
            # Re-highlight current repo
            if self._current_repo:
                self._update_selection()
            # Re-apply search filter if active
            if self._search_box.text():
                self._on_search_changed(self._search_box.text())
            return

        # Get all repositories (except current)
        repos = []
        current_repo_item = None

        for i in range(self._repo_list.count()):
            item = self._repo_list.item(i)
            if not item:
                continue

            repo_path = item.data(Qt.ItemDataRole.UserRole)
            if not repo_path:
                continue

            # Check if this is the current repo
            if self._current_repo and repo_path == str(self._current_repo):
                current_repo_item = (Path(repo_path), item.isHidden())
            else:
                repos.append((Path(repo_path), item.isHidden()))

        # Sort repositories (NOT including current repo)
        # Use display names for name-based sorting
        if sort_mode == "name_az":
            repos.sort(key=lambda r: self.get_display_name(r[0]).lower())
        elif sort_mode == "name_za":
            repos.sort(key=lambda r: self.get_display_name(r[0]).lower(), reverse=True)
        elif sort_mode == "path_az":
            repos.sort(key=lambda r: str(r[0]).lower())

        # Rebuild list
        self._repo_list.blockSignals(True)
        self._repo_list.clear()

        # Add current repo first (if exists)
        if current_repo_item:
            self._add_repo_item(current_repo_item[0])
            # Restore hidden state
            if current_repo_item[1]:
                self._repo_list.item(0).setHidden(True)

        # Add other repos
        for repo_path, was_hidden in repos:
            self._add_repo_item(repo_path)
            # Restore hidden state (from filter)
            if was_hidden:
                self._repo_list.item(self._repo_list.count() - 1).setHidden(True)

        self._repo_list.blockSignals(False)

        # Update count
        self._update_count_label()
        self._update_empty_state()

    def _on_search_changed(self, search_text: str) -> None:
        """
        Handle search text change - filter repository list by name only.

        IMPORTANT: Current repository is ALWAYS visible, even if it doesn't match the filter!
        """
        search_text = search_text.lower().strip()

        for i in range(self._repo_list.count()):
            item = self._repo_list.item(i)
            if not item:
                continue

            repo_path = item.data(Qt.ItemDataRole.UserRole)
            if not repo_path:
                continue

            # Current repo is ALWAYS visible (even if filter doesn't match)
            if self._current_repo and repo_path == str(self._current_repo):
                item.setHidden(False)
                continue

            # Filter by display name and folder name
            path_obj = Path(repo_path)
            display_name = self.get_display_name(path_obj)
            matches = search_text in display_name.lower() or search_text in path_obj.name.lower()
            item.setHidden(not matches)

        # Update count label to show "X/Y" (visible/total)
        self._update_count_label()

    def _apply_styles(self) -> None:
        """Apply styles based on current palette.

        Styles are now defined in the central QSS files (theme_dark.qss / theme_light.qss).
        """
        pass


# Backwards compatibility alias
RecentProjectsDockWidget = RecentProjectsPanel
