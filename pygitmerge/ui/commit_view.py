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
Commit history view widget for PyGitMerge.
"""

import logging
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QEvent, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QBrush
from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.graph_layout import build_commit_graph
from pygitmerge.models.graph import CommitGraph
from pygitmerge.models.repository import Commit
from pygitmerge.ui.collapsible_splitter import CollapsibleSplitter
from pygitmerge.ui.commit_files_widget import CommitFilesWidget
from pygitmerge.ui.graph_delegate import GraphColumnDelegate
from pygitmerge.ui.help_button import HelpButtonSmall
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors

logger = logging.getLogger(__name__)


class CommitView(QWidget):
    """
    Widget for displaying Git commit history.

    Features:
    - Table view with SHA, Author, Date, Message columns
    - Commit details panel (shown on selection)
    - Changed files tree (shown on selection)
    - Load more functionality for pagination
    - Relative date formatting
    - Branch filter (current branch / all branches)
    - Commit search (by message, author, SHA)
    - Cherry-pick context menu

    Signals:
        load_more_requested: Emitted when user wants to load more commits
        branch_filter_changed(bool): Emitted when branch filter changes (True = all branches)
        cherry_pick_requested(str): Emitted when user wants to cherry-pick a commit
        push_up_to_requested(str): Emitted when user wants to push up to a specific commit
        commit_files_requested(str): Emitted when files for a commit are needed
        view_commit_file_requested(str, str, str): Emitted to view file at commit (path, status, sha)
    """

    # Signals
    load_more_requested = pyqtSignal()
    branch_filter_changed = pyqtSignal(bool)  # True = show all branches
    cherry_pick_requested = pyqtSignal(str)  # commit SHA
    push_up_to_requested = pyqtSignal(str)  # commit SHA to push up to
    commit_files_requested = pyqtSignal(str)  # commit SHA - request files from MainWindow
    view_commit_file_requested = pyqtSignal(str, str, str)  # path, status, commit_sha
    compare_file_requested = pyqtSignal(str, str, str)  # path, status, commit_sha
    compare_commits_requested = pyqtSignal(str, str)  # two commit SHAs to compare
    revert_commit_requested = pyqtSignal(str)  # commit SHA to revert
    commit_reset_requested = pyqtSignal(str, str)  # commit SHA, mode ("soft"|"mixed"|"hard")
    commit_checkout_requested = pyqtSignal(str)  # commit SHA to checkout (detached HEAD)
    edit_commit_message_requested = pyqtSignal(str, str)  # commit SHA, current message
    show_graph_requested = pyqtSignal()  # request to show graph dialog
    open_in_editor_requested = pyqtSignal(str)  # file path - open file in external editor
    view_file_history_requested = pyqtSignal(Path)  # file path

    def __init__(self, parent: QWidget | None = None):
        """
        Initialize commit view.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.setObjectName("commitView")

        self._commits: list[Commit] = []
        self._filtered_commits: list[Commit] = []  # After search filter
        self._unpushed_shas: set[str] = set()
        self._search_text: str = ""
        self._show_all_branches: bool = False

        # Branch tracking for cherry-pick
        self._current_branch: str | None = None  # Currently checked out branch (HEAD)
        self._viewing_branch: str | None = None  # Branch whose commits are displayed
        self._head_sha: str | None = None  # SHA of HEAD commit (for edit message restrictions)

        # Colors from centralized theme-aware definitions
        diff_colors = get_diff_colors()
        self._unpushed_bg_color = diff_colors.UNPUSHED_BG
        self._unpushed_fg_color = diff_colors.UNPUSHED_FG
        self._highlight_color = diff_colors.SEARCH_HIGHLIGHT

        # Commit graph for visualization
        self._graph: CommitGraph | None = None
        self._graph_delegate: GraphColumnDelegate | None = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header with controls
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(5, 5, 5, 5)

        # Title
        header = QLabel(self.tr("Commit History"))
        header.setObjectName("viewHeader")
        header_layout.addWidget(header)

        header_layout.addStretch()

        # Search field
        self.search_field = QLineEdit()
        self.search_field.setObjectName("filterField")
        self.search_field.setPlaceholderText(self.tr("Search commits (message, author, SHA)..."))
        self.search_field.setClearButtonEnabled(True)
        self.search_field.setMaximumWidth(250)
        self.search_field.textChanged.connect(self._on_search_changed)
        header_layout.addWidget(self.search_field)

        # Graph button
        self.graph_button = QPushButton(self.tr("Graph"))
        self.graph_button.setToolTip(
            self.tr("Show interactive commit graph visualization (coming soon: native Qt version)")
        )
        self.graph_button.clicked.connect(self._on_show_graph)
        header_layout.addWidget(self.graph_button)

        # Branch filter dropdown
        self.branch_filter = QComboBox()
        self.branch_filter.addItem(self.tr("This Branch Only"), False)
        self.branch_filter.addItem(self.tr("Full History"), True)
        self.branch_filter.setToolTip(
            self.tr(
                "This Branch Only: Show commits exclusive to current branch\n"
                "Full History: Show all commits including inherited ones"
            )
        )
        self.branch_filter.currentIndexChanged.connect(self._on_branch_filter_changed)
        header_layout.addWidget(self.branch_filter)

        header_layout.addSpacing(10)

        # Help button
        help_btn = HelpButtonSmall("features/history", tooltip=self.tr("Help with commit history"))
        header_layout.addWidget(help_btn)

        layout.addLayout(header_layout)

        # Warning label for viewing non-current branch (hidden by default)
        self._branch_warning_label = QLabel()
        self._branch_warning_label.setObjectName("branchWarningLabel")
        self._branch_warning_label.setMaximumHeight(28)  # Prevent stretching
        self._branch_warning_label.hide()
        layout.addWidget(self._branch_warning_label)

        # Main horizontal collapsible splitter (left: commits, right: files)
        self._main_splitter = CollapsibleSplitter(Qt.Orientation.Horizontal)

        # Left side: commits and details
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        # Vertical splitter for table and details
        left_splitter = QSplitter(Qt.Orientation.Vertical)

        # Commit table
        self.commit_table = QTableWidget()
        self.commit_table.setColumnCount(5)
        self.commit_table.setHorizontalHeaderLabels(
            ["", "SHA", self.tr("Author"), self.tr("Date"), self.tr("Message")]
        )
        self.commit_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.commit_table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.commit_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.commit_table.verticalHeader().setVisible(False)
        self.commit_table.setAlternatingRowColors(True)
        self.commit_table.setShowGrid(False)  # Disable grid lines for cleaner graph rendering

        # Set up graph delegate for first column
        self._graph_delegate = GraphColumnDelegate(self.commit_table)
        self.commit_table.setItemDelegateForColumn(0, self._graph_delegate)

        # Set column widths
        header_view = self.commit_table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # Graph
        header_view.resizeSection(0, 80)  # Initial width for graph column
        header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)  # SHA
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Author
        header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Date
        header_view.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)  # Message

        # Connect selection signal
        self.commit_table.itemSelectionChanged.connect(self._on_selection_changed)

        # Enable context menu
        self.commit_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.commit_table.customContextMenuRequested.connect(self._on_context_menu)

        left_splitter.addWidget(self.commit_table)

        # Details panel
        self.details_panel = QWidget()
        details_layout = QVBoxLayout(self.details_panel)
        details_layout.setContentsMargins(5, 5, 5, 5)

        details_header = QLabel(self.tr("Commit Details"))
        details_header.setObjectName("sectionHeader")
        details_layout.addWidget(details_header)

        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setMinimumHeight(100)
        details_layout.addWidget(self.details_text)

        self.details_panel.setVisible(False)
        left_splitter.addWidget(self.details_panel)

        # Set initial splitter sizes: 70% table, 30% details
        left_splitter.setStretchFactor(0, 7)
        left_splitter.setStretchFactor(1, 3)

        left_layout.addWidget(left_splitter)
        self._main_splitter.addWidget(left_widget, panel_title=self.tr("History"), panel_icon="📜")

        # Right side: commit files widget
        self._commit_files_widget = CommitFilesWidget()
        self._commit_files_widget.view_file_requested.connect(self.view_commit_file_requested.emit)
        self._commit_files_widget.compare_file_requested.connect(self.compare_file_requested.emit)
        self._commit_files_widget.open_in_editor_requested.connect(
            self.open_in_editor_requested.emit
        )
        self._commit_files_widget.view_file_history_requested.connect(
            self.view_file_history_requested.emit
        )
        self._main_splitter.addWidget(
            self._commit_files_widget, panel_title=self.tr("Changed Files"), panel_icon="📄"
        )

        # Set initial sizes: 60% left (commits), 40% right (files)
        self._main_splitter.setSizes([600, 400])

        layout.addWidget(self._main_splitter)

        # Load more button
        self.load_more_button = QPushButton(self.tr("Load More Commits"))
        self.load_more_button.clicked.connect(self._on_load_more)
        self.load_more_button.setVisible(False)
        layout.addWidget(self.load_more_button)

    def set_unpushed_commits(self, shas: set[str]) -> None:
        """
        Set the list of unpushed commit SHAs.

        Args:
            shas: Set of commit SHAs that haven't been pushed
        """
        self._unpushed_shas = shas
        # Refresh display to show unpushed status, respecting an active search
        # so the marker update doesn't drop the filter (BUG-U12).
        if self._commits:
            if self._search_text:
                self._apply_search_filter()
            else:
                self.commit_table.setRowCount(0)
                self._populate_table(self._commits)

    def set_head_sha(self, head_sha: str | None) -> None:
        """
        Set the SHA of the HEAD commit.

        This is used to restrict certain operations (like editing commit messages)
        to only the HEAD commit.

        Args:
            head_sha: The SHA of the HEAD commit, or None if not available
        """
        self._head_sha = head_sha

    def set_commits(self, commits: list[Commit], has_more: bool = False) -> None:
        """
        Set commits to display (replaces existing).

        Args:
            commits: List of Commit objects
            has_more: Whether there are more commits to load
        """
        self._commits = commits

        # Build graph for visualization
        self._build_graph(commits)

        # Clear and repopulate table
        self.commit_table.setRowCount(0)
        self._populate_table(commits)

        # Show/hide load more button
        self.load_more_button.setVisible(has_more)

        # Preserve an active search across refreshes (commit/checkout/etc.),
        # otherwise the list snapped back to all commits while the search box
        # still showed the query (BUG-U12).
        if self._search_text:
            self._apply_search_filter()

    def _build_graph(self, commits: list[Commit]) -> None:
        """
        Build commit graph for visualization.

        Args:
            commits: List of Commit objects
        """
        if not commits:
            self._graph = None
            if self._graph_delegate:
                self._graph_delegate.set_graph(None)
            return

        # Convert commits to dict format for graph builder
        commit_dicts = []
        for commit in commits:
            commit_dicts.append(
                {
                    "sha": commit.sha,
                    "parents": list(commit.parents) if commit.parents else [],
                }
            )

        # Build the graph
        self._graph = build_commit_graph(commit_dicts, max_lanes=10)

        # Pass graph to delegate
        if self._graph_delegate:
            self._graph_delegate.set_graph(self._graph)

        # Adjust graph column width based on max lanes
        if self._graph and self._graph.max_lanes > 0:
            from pygitmerge.ui.graph_delegate import LANE_WIDTH, PADDING

            width = PADDING + (self._graph.max_lanes + 1) * LANE_WIDTH
            self.commit_table.horizontalHeader().resizeSection(0, max(80, width))

    def append_commits(self, commits: list[Commit], has_more: bool = False) -> None:
        """
        Append commits to existing list.

        Args:
            commits: List of Commit objects to append
            has_more: Whether there are more commits to load
        """
        self._commits.extend(commits)

        # Re-filter the whole set when a search is active so appended commits
        # respect the query instead of being added unfiltered (BUG-U12).
        if self._search_text:
            self._apply_search_filter()
        else:
            self._populate_table(commits)

        # Show/hide load more button
        self.load_more_button.setVisible(has_more)

    def _populate_table(self, commits: list[Commit]) -> None:
        """
        Populate table with commits.

        Args:
            commits: List of Commit objects
        """
        for commit in commits:
            row = self.commit_table.rowCount()
            self.commit_table.insertRow(row)

            # Check if commit is unpushed
            is_unpushed = commit.sha in self._unpushed_shas
            unpushed_bg_brush = QBrush(self._unpushed_bg_color) if is_unpushed else None
            unpushed_text_brush = QBrush(self._unpushed_fg_color) if is_unpushed else None

            # Graph column (empty item - rendered by delegate)
            graph_item = QTableWidgetItem()
            graph_item.setFlags(graph_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            if is_unpushed:
                graph_item.setBackground(unpushed_bg_brush)
            self.commit_table.setItem(row, 0, graph_item)

            # SHA (short) - add indicator for unpushed
            sha_text = f"↑ {commit.short_sha}" if is_unpushed else commit.short_sha
            sha_item = QTableWidgetItem(sha_text)
            sha_item.setData(Qt.ItemDataRole.UserRole, commit.sha)  # Store full SHA
            sha_item.setFlags(sha_item.flags() & ~Qt.ItemFlag.ItemIsEditable)  # Make read-only
            if is_unpushed:
                sha_item.setBackground(unpushed_bg_brush)
                sha_item.setForeground(unpushed_text_brush)
            self.commit_table.setItem(row, 1, sha_item)

            # Author
            author_item = QTableWidgetItem(commit.author.name)
            author_item.setFlags(
                author_item.flags() & ~Qt.ItemFlag.ItemIsEditable
            )  # Make read-only
            if is_unpushed:
                author_item.setBackground(unpushed_bg_brush)
                author_item.setForeground(unpushed_text_brush)
            self.commit_table.setItem(row, 2, author_item)

            # Date (relative label, absolute date on hover — BUG-U18)
            date_str = self._format_relative_date(commit.author.timestamp)
            absolute_str = self._format_absolute_date(commit.author.timestamp)
            date_item = QTableWidgetItem(date_str)
            date_item.setToolTip(absolute_str)
            # Store the absolute string so the details panel can show the exact
            # date instead of re-reading the relative column text.
            date_item.setData(Qt.ItemDataRole.UserRole, absolute_str)
            date_item.setFlags(date_item.flags() & ~Qt.ItemFlag.ItemIsEditable)  # Make read-only
            if is_unpushed:
                date_item.setBackground(unpushed_bg_brush)
                date_item.setForeground(unpushed_text_brush)
            self.commit_table.setItem(row, 3, date_item)

            # Message (first line only)
            message_first_line = commit.message.split("\n")[0]
            message_item = QTableWidgetItem(message_first_line)
            message_item.setData(Qt.ItemDataRole.UserRole, commit.message)  # Store full message
            if is_unpushed:
                message_item.setBackground(unpushed_bg_brush)
                message_item.setForeground(unpushed_text_brush)
            message_item.setFlags(
                message_item.flags() & ~Qt.ItemFlag.ItemIsEditable
            )  # Make read-only
            self.commit_table.setItem(row, 4, message_item)

    def _format_relative_date(self, timestamp: datetime) -> str:
        """Format timestamp as relative date (e.g., '2 hours ago')."""
        from pygitmerge.utils.date_utils import format_relative_date

        return format_relative_date(timestamp, tr=self.tr)

    def _format_absolute_date(self, timestamp: datetime) -> str:
        """Format timestamp as an exact local date/time (e.g. '2026-06-29 14:32')."""
        from pygitmerge.utils.date_utils import format_absolute_date

        return format_absolute_date(timestamp)

    def _on_selection_changed(self) -> None:
        """Handle commit selection change."""
        selected_rows = self._get_selected_rows()

        if not selected_rows:
            # No selection - hide details and clear files
            self.details_panel.setVisible(False)
            self._commit_files_widget.clear()
            return

        if len(selected_rows) == 1:
            # Single selection - show details
            row = selected_rows[0]

            # Get commit details (column indices: 0=graph, 1=SHA, 2=author, 3=date, 4=message)
            sha = self.commit_table.item(row, 1).data(Qt.ItemDataRole.UserRole)
            author = self.commit_table.item(row, 2).text()
            # Prefer the exact absolute date (stored on the item) over the
            # relative column label so the details panel answers "when exactly?"
            # (BUG-U18).
            date_item = self.commit_table.item(row, 3)
            date = date_item.data(Qt.ItemDataRole.UserRole) or date_item.text()
            full_message = self.commit_table.item(row, 4).data(Qt.ItemDataRole.UserRole)

            # Show details
            details = f"Commit: {sha}\n"
            details += f"Author: {author}\n"
            details += f"Date: {date}\n\n"
            details += f"{full_message}"

            self.details_text.setPlainText(details)
            self.details_panel.setVisible(True)

            # Request files for this commit (MainWindow will call set_commit_files)
            self.commit_files_requested.emit(sha)
        else:
            # Multi-selection - show summary
            self.details_text.setPlainText(
                self.tr(
                    "{count} commits selected.\n\nRight-click to compare the selected commits."
                ).format(count=len(selected_rows))
            )
            self.details_panel.setVisible(True)
            self._commit_files_widget.clear()

    def _get_selected_rows(self) -> list[int]:
        """Get list of selected row indices."""
        selected_items = self.commit_table.selectedItems()
        if not selected_items:
            return []

        # Get unique rows
        rows = set()
        for item in selected_items:
            rows.add(item.row())
        return sorted(rows)

    def _on_load_more(self) -> None:
        """Handle load more button click."""
        self.load_more_requested.emit()

    def get_selected_commit(self) -> str | None:
        """
        Get selected commit SHA (first selected if multiple).

        Returns:
            Selected commit SHA or None if no selection
        """
        selected_rows = self._get_selected_rows()
        if not selected_rows:
            return None
        return self.commit_table.item(selected_rows[0], 1).data(Qt.ItemDataRole.UserRole)

    def get_selected_commits(self) -> list[str]:
        """
        Get all selected commit SHAs.

        Returns:
            List of selected commit SHAs in display order
        """
        selected_rows = self._get_selected_rows()
        return [
            self.commit_table.item(row, 1).data(Qt.ItemDataRole.UserRole) for row in selected_rows
        ]

    def select_commit(self, sha: str) -> bool:
        """
        Programmatically select a commit by SHA.

        Args:
            sha: The commit SHA to select

        Returns:
            True if commit was found and selected, False otherwise
        """
        # Find the row with this SHA
        for row in range(self.commit_table.rowCount()):
            item = self.commit_table.item(row, 1)
            if item and item.data(Qt.ItemDataRole.UserRole) == sha:
                # Clear current selection and select this row
                self.commit_table.clearSelection()
                self.commit_table.selectRow(row)
                # Scroll to make visible
                self.commit_table.scrollToItem(item)
                return True
        return False

    def clear(self) -> None:
        """Clear all commits from view."""
        self._commits = []
        self._filtered_commits = []
        self._search_text = ""
        self.search_field.clear()
        self.commit_table.setRowCount(0)
        self.details_panel.setVisible(False)
        self.load_more_button.setVisible(False)
        self._commit_files_widget.clear()

    def set_commit_files(self, commit_sha: str, files: list[dict[str, str]]) -> None:
        """
        Set the files for a commit (called by MainWindow after fetching files).

        Args:
            commit_sha: The commit SHA
            files: List of file dicts with 'path', 'status', and optionally 'old_path'
        """
        self._commit_files_widget.set_commit(commit_sha, files)

    def _on_search_changed(self, text: str) -> None:
        """Handle search text change."""
        self._search_text = text.strip().lower()
        self._apply_search_filter()

    def _on_branch_filter_changed(self, index: int) -> None:
        """Handle branch filter change."""
        show_all = self.branch_filter.itemData(index)
        if show_all != self._show_all_branches:
            self._show_all_branches = show_all
            self.branch_filter_changed.emit(show_all)

    def _on_show_graph(self) -> None:
        """Handle graph button click."""
        self.show_graph_requested.emit()

    def _apply_search_filter(self) -> None:
        """Apply search filter to commits."""
        if not self._search_text:
            # No search - show all commits
            self._filtered_commits = self._commits
        else:
            # Filter commits
            self._filtered_commits = []
            for commit in self._commits:
                if self._commit_matches_search(commit):
                    self._filtered_commits.append(commit)

        # Refresh table
        self.commit_table.setRowCount(0)
        self._populate_table(self._filtered_commits)

        # Update load more button visibility
        self.load_more_button.setVisible(
            len(self._filtered_commits) == len(self._commits) and self.load_more_button.isEnabled()
        )

    def _commit_matches_search(self, commit: Commit) -> bool:
        """Check if commit matches search text."""
        search = self._search_text

        # Search in SHA
        if search in commit.sha.lower():
            return True
        if search in commit.short_sha.lower():
            return True

        # Search in author name
        if search in commit.author.name.lower():
            return True

        # Search in author email
        if search in commit.author.email.lower():
            return True

        # Search in message
        return search in commit.message.lower()

    def set_branch_context(self, current_branch: str | None, viewing_branch: str | None) -> None:
        """
        Set branch context for cherry-pick operations.

        Args:
            current_branch: The currently checked out branch (HEAD)
            viewing_branch: The branch whose commits are being displayed
        """
        self._current_branch = current_branch
        self._viewing_branch = viewing_branch

        # Show/hide warning label when viewing a different branch
        if viewing_branch and current_branch and viewing_branch != current_branch:
            self._branch_warning_label.setText(
                self.tr("Viewing history of: {viewing}  (current branch: {current})").format(
                    viewing=viewing_branch, current=current_branch
                )
            )
            self._branch_warning_label.show()
        else:
            self._branch_warning_label.hide()

    def _on_context_menu(self, position) -> None:
        """Handle context menu request."""
        item = self.commit_table.itemAt(position)
        if not item:
            return

        selected_commits = self.get_selected_commits()
        menu = QMenu(self)

        # Compare commits — only if exactly 2 commits selected
        if len(selected_commits) == 2:
            sha1, sha2 = selected_commits
            compare_action = QAction(
                self.tr("Compare {sha1} ↔ {sha2}").format(sha1=sha1[:7], sha2=sha2[:7]),
                self,
            )
            compare_action.setStatusTip(
                self.tr("Compare the differences between these two commits")
            )
            compare_action.triggered.connect(
                lambda: self.compare_commits_requested.emit(sha1, sha2)
            )
            menu.addAction(compare_action)
            menu.addSeparator()

        row = item.row()
        sha = self.commit_table.item(row, 1).data(Qt.ItemDataRole.UserRole)
        short_sha = self.commit_table.item(row, 1).text()
        if short_sha.startswith("↑ "):
            short_sha = short_sha[2:]

        full_message = self.commit_table.item(row, 4).data(Qt.ItemDataRole.UserRole)

        self._add_cherry_pick_action(menu, sha, short_sha, full_message)
        self._add_push_action(menu, sha, short_sha)

        is_current_branch = (
            self._current_branch is not None
            and self._viewing_branch is not None
            and self._current_branch == self._viewing_branch
        )
        if len(selected_commits) == 1 and is_current_branch:
            self._add_current_branch_actions(menu, sha, short_sha, full_message)

        # Copy SHA action
        copy_sha_action = QAction(self.tr("Copy SHA ({sha})").format(sha=short_sha), self)
        copy_sha_action.triggered.connect(lambda checked=False, s=sha: self._copy_to_clipboard(s))
        menu.addAction(copy_sha_action)

        menu.exec(self.commit_table.mapToGlobal(position))

    def _add_cherry_pick_action(
        self, menu: QMenu, sha: str, short_sha: str, full_message: str
    ) -> None:
        """Add cherry-pick action if viewing a different branch than current."""
        can_cherry_pick = (
            self._current_branch is not None
            and self._viewing_branch is not None
            and self._current_branch != self._viewing_branch
        )
        if not can_cherry_pick:
            return

        first_line = full_message.split("\n")[0] if full_message else ""
        if len(first_line) > 40:
            first_line = first_line[:37] + "..."

        action = QAction(
            self.tr("Cherry-Pick to {branch}: {message}").format(
                branch=self._current_branch, message=first_line
            ),
            self,
        )
        action.setStatusTip(
            self.tr("Copy commit {sha} from {source} to {target}").format(
                sha=short_sha, source=self._viewing_branch, target=self._current_branch
            )
        )
        action.triggered.connect(lambda checked=False, s=sha: self.cherry_pick_requested.emit(s))
        menu.addAction(action)
        menu.addSeparator()

    def _add_push_action(self, menu: QMenu, sha: str, short_sha: str) -> None:
        """Add push action for unpushed commits on current branch."""
        is_unpushed = sha in self._unpushed_shas
        is_current_branch = (
            self._current_branch is not None
            and self._viewing_branch is not None
            and self._current_branch == self._viewing_branch
        )
        if not (is_unpushed and is_current_branch):
            return

        action = QAction(self.tr("Push up to {sha}...").format(sha=short_sha), self)
        action.setStatusTip(self.tr("Push this commit and all commits before it to remote"))
        action.triggered.connect(lambda checked=False, s=sha: self.push_up_to_requested.emit(s))
        menu.addAction(action)
        menu.addSeparator()

    def _add_current_branch_actions(
        self, menu: QMenu, sha: str, short_sha: str, full_message: str
    ) -> None:
        """Add revert, reset, edit-message, and checkout actions for current branch."""
        # Revert
        revert_action = QAction(self.tr("Revert {sha}...").format(sha=short_sha), self)
        revert_action.setStatusTip(
            self.tr("Create a new commit that undoes the changes from {sha}").format(sha=short_sha)
        )
        revert_action.triggered.connect(
            lambda checked=False, s=sha: self.revert_commit_requested.emit(s)
        )
        menu.addAction(revert_action)

        # Reset submenu — not for HEAD commit
        if sha != self._head_sha:
            menu.addMenu(self._build_reset_submenu(sha, short_sha))

        # Edit commit message
        edit_action = QAction(self.tr("Edit Commit Message..."), self)
        edit_action.setStatusTip(self.tr("Edit the commit message for {sha}").format(sha=short_sha))
        edit_action.triggered.connect(
            lambda checked=False, s=sha, m=full_message: (
                self.edit_commit_message_requested.emit(s, m)
            )
        )
        menu.addAction(edit_action)

        # Checkout (detached HEAD)
        checkout_action = QAction(
            self.tr("Checkout {sha} (Detached HEAD)...").format(sha=short_sha), self
        )
        checkout_action.setStatusTip(
            self.tr("Checkout commit {sha} to view old state (detached HEAD)").format(sha=short_sha)
        )
        checkout_action.triggered.connect(
            lambda checked=False, s=sha: self.commit_checkout_requested.emit(s)
        )
        menu.addAction(checkout_action)
        menu.addSeparator()

    def _build_reset_submenu(self, sha: str, short_sha: str) -> QMenu:
        """Build the soft/mixed/hard reset submenu."""
        reset_menu = QMenu(self.tr("Reset to {sha}").format(sha=short_sha), self)
        reset_menu.setStatusTip(
            self.tr("Reset current branch to commit {sha}").format(sha=short_sha)
        )

        modes = [
            (
                "soft",
                self.tr("⏮ Soft Reset (keep changes staged)"),
                self.tr("Move branch pointer to {sha}, keep changes staged in index"),
            ),
            (
                "mixed",
                self.tr("⏮ Mixed Reset (keep changes unstaged)"),
                self.tr(
                    "Move branch pointer to {sha}, unstage changes but keep in working directory"
                ),
            ),
            (
                "hard",
                self.tr("❌ Hard Reset (⚠️ discard all changes)"),
                self.tr("⚠️ DANGER: Reset everything to {sha}, discarding ALL uncommitted changes"),
            ),
        ]
        for mode, label, tip in modes:
            action = QAction(label, self)
            action.setStatusTip(tip.format(sha=short_sha))
            action.triggered.connect(
                lambda checked=False, s=sha, m=mode: self._emit_reset_signal(s, m)
            )
            reset_menu.addAction(action)

        return reset_menu

    def _emit_reset_signal(self, commit_sha: str, mode: str) -> None:
        """Emit reset signal with logging for debugging."""
        logger.info(
            f"[RESET DEBUG] CommitView emitting commit_reset_requested: sha={commit_sha}, mode={mode}"
        )
        self.commit_reset_requested.emit(commit_sha, mode)
        logger.debug("[RESET DEBUG] Signal emitted successfully")

    def _copy_to_clipboard(self, text: str) -> None:
        """Copy text to clipboard."""
        from PyQt6.QtWidgets import QApplication

        clipboard = QApplication.clipboard()
        if clipboard:
            clipboard.setText(text)

    def is_showing_all_branches(self) -> bool:
        """Check if showing all branches."""
        return self._show_all_branches

    def changeEvent(self, event: QEvent) -> None:
        """Handle change events, including palette changes for theme switching."""
        if event.type() == QEvent.Type.PaletteChange:
            # Update theme-dependent colors
            diff_colors = get_diff_colors()
            self._unpushed_bg_color = diff_colors.UNPUSHED_BG
            self._unpushed_fg_color = diff_colors.UNPUSHED_FG
            self._highlight_color = diff_colors.SEARCH_HIGHLIGHT
            # Refresh the table to apply new colors
            if self._commits:
                self._refresh_unpushed_highlighting()
        super().changeEvent(event)

    def _refresh_unpushed_highlighting(self) -> None:
        """Refresh the highlighting of unpushed commits after theme change."""
        for row in range(self.commit_table.rowCount()):
            # SHA is in column 1 now (column 0 is graph)
            sha_item = self.commit_table.item(row, 1)
            if sha_item:
                commit_sha = sha_item.text()
                # Check for unpushed indicator (↑) in SHA text
                is_unpushed = commit_sha.startswith("↑") or commit_sha in self._unpushed_shas
                for col in range(self.commit_table.columnCount()):
                    item = self.commit_table.item(row, col)
                    if item:
                        if is_unpushed:
                            item.setBackground(QBrush(self._unpushed_bg_color))
                            item.setForeground(QBrush(self._unpushed_fg_color))
                        else:
                            item.setBackground(QBrush())
                            item.setForeground(QBrush())
