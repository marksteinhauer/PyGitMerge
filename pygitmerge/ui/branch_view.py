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
Branch view widget for PyGitMerge.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.models.repository import Branch, Tag
from pygitmerge.ui.branch_view_context_menu import BranchViewContextMenuBuilder
from pygitmerge.ui.help_button import HelpButtonSmall


class BranchView(QWidget):
    """
    Widget for displaying and managing Git branches and tags.

    Features:
    - List all local and remote branches
    - Highlight current branch (HEAD)
    - Show tracking status (ahead/behind)
    - Remote branches displayed with ⚡ symbol
    - Context menu for branch operations
    - Double-click to checkout
    - Signals for branch operations
    - Tag listing and management

    Signals:
        branch_checkout_requested: Emitted when user wants to checkout a branch
        branch_create_requested: Emitted when user wants to create a new branch
        branch_delete_requested: Emitted when user wants to delete a branch
        branch_rename_requested: Emitted when user wants to rename a branch
        tag_checkout_requested: Emitted when user wants to checkout a tag
        tag_create_requested: Emitted when user wants to create a new tag
        tag_delete_requested: Emitted when user wants to delete a tag
    """

    # Branch Signals
    branch_checkout_requested = pyqtSignal(str)  # branch_name
    branch_create_requested = pyqtSignal()
    branch_delete_requested = pyqtSignal(str)  # branch_name
    branch_rename_requested = pyqtSignal(str)  # branch_name
    branch_compare_requested = pyqtSignal(str)  # branch_name (compare with current)
    branch_merge_requested = pyqtSignal(str)  # branch_name (merge into current)
    branch_selected = pyqtSignal(str)  # branch_name (single-click selection)

    # Tag Signals
    tag_checkout_requested = pyqtSignal(str)  # tag_name
    tag_create_requested = pyqtSignal()
    tag_delete_requested = pyqtSignal(str)  # tag_name
    tag_push_requested = pyqtSignal(str)  # tag_name
    tag_delete_from_remote_requested = pyqtSignal(str)  # tag_name
    tag_fetch_requested = pyqtSignal(str)  # tag_name (fetch remote-only tag)
    tag_selected = pyqtSignal(str)  # tag_name (single-click selection)

    # Rebase Signal
    branch_rebase_onto_requested = pyqtSignal(str)  # target branch to rebase onto

    # Remote Tracking Signals
    branch_publish_requested = pyqtSignal(str)  # branch_name (push -u)
    branch_set_upstream_requested = pyqtSignal(str)  # branch_name
    branch_unset_upstream_requested = pyqtSignal(str)  # branch_name

    # Remote Branch Operations
    branch_delete_remote_requested = pyqtSignal(str)  # remote_branch_name (e.g., "origin/feature")

    def __init__(self, parent: QWidget | None = None):
        """
        Initialize branch view.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.setObjectName("branchView")

        self._branches: list[Branch] = []
        self._tags: list[Tag] = []
        self._current_branch: str | None = None
        self._head_sha: str | None = None  # For detecting checked-out tags
        self._context_menu_builder = BranchViewContextMenuBuilder(self)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Search/filter box (applies to both branches and tags)
        self._search_box = QLineEdit()
        self._search_box.setObjectName("filterField")
        self._search_box.setPlaceholderText(self.tr("Filter branches & tags..."))
        self._search_box.setClearButtonEnabled(True)
        self._search_box.textChanged.connect(self._on_filter_changed)
        layout.addWidget(self._search_box)

        # Splitter for branches and tags sections
        self._splitter = QSplitter(Qt.Orientation.Vertical)

        # === Branches Section ===
        branches_widget = QWidget()
        branches_layout = QVBoxLayout(branches_widget)
        branches_layout.setContentsMargins(0, 0, 0, 0)
        branches_layout.setSpacing(2)

        # Branches header
        branches_header_layout = QHBoxLayout()
        branches_header_layout.setContentsMargins(5, 5, 5, 0)
        branches_header = QLabel(self.tr("Branches"))
        branches_header.setObjectName("sectionHeader")
        branches_header_layout.addWidget(branches_header)
        branches_header_layout.addStretch()
        help_btn = HelpButtonSmall("features/branches", tooltip=self.tr("Help with branches"))
        branches_header_layout.addWidget(help_btn)
        branches_layout.addLayout(branches_header_layout)

        # Branch list
        self.branch_list = QListWidget()
        self.branch_list.setObjectName("branchList")
        self.branch_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.branch_list.customContextMenuRequested.connect(
            self._context_menu_builder.show_branch_context_menu
        )
        self.branch_list.itemDoubleClicked.connect(self._on_branch_double_clicked)
        self.branch_list.currentItemChanged.connect(self._on_branch_selection_changed)
        branches_layout.addWidget(self.branch_list)

        self._splitter.addWidget(branches_widget)

        # === Tags Section ===
        tags_widget = QWidget()
        tags_layout = QVBoxLayout(tags_widget)
        tags_layout.setContentsMargins(0, 0, 0, 0)
        tags_layout.setSpacing(2)

        # Tags header
        tags_header_layout = QHBoxLayout()
        tags_header_layout.setContentsMargins(5, 5, 5, 0)
        tags_header = QLabel(self.tr("Tags"))
        tags_header.setObjectName("sectionHeader")
        tags_header_layout.addWidget(tags_header)
        tags_header_layout.addStretch()
        self._tags_count_label = QLabel(self.tr("({count})").format(count=0))
        self._tags_count_label.setObjectName("countLabel")
        tags_header_layout.addWidget(self._tags_count_label)
        tags_layout.addLayout(tags_header_layout)

        # Tag list
        self.tag_list = QListWidget()
        self.tag_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tag_list.customContextMenuRequested.connect(
            self._context_menu_builder.show_tag_context_menu
        )
        self.tag_list.itemDoubleClicked.connect(self._on_tag_double_clicked)
        self.tag_list.currentItemChanged.connect(self._on_tag_selection_changed)
        tags_layout.addWidget(self.tag_list)

        self._splitter.addWidget(tags_widget)

        # Set initial sizes (70% branches, 30% tags)
        self._splitter.setSizes([700, 300])

        layout.addWidget(self._splitter)

    def set_branches(self, branches: list[Branch]) -> None:
        """
        Set branches to display.

        Args:
            branches: List of Branch objects
        """
        self._branches = branches

        # Find current branch
        self._current_branch = None
        for branch in branches:
            if branch.is_head:
                self._current_branch = branch.name
                break

        # Clear and repopulate list
        self.branch_list.clear()

        for branch in branches:
            self._add_branch_item(branch)

        # Apply current filter
        self._apply_filter()

    def set_tags(self, tags: list[Tag], head_sha: str | None = None) -> None:
        """
        Set tags to display.

        Args:
            tags: List of Tag objects
            head_sha: Current HEAD SHA (to highlight checked-out tag in detached state)
        """
        self._tags = tags
        self._head_sha = head_sha

        # Clear and repopulate tag list
        self.tag_list.clear()

        for tag in tags:
            self._add_tag_item(tag)

        # Update count label
        self._tags_count_label.setText(self.tr("({count})").format(count=len(tags)))

        # Apply current filter
        self._apply_filter()

    def select_current_branch(self) -> None:
        """Select the current branch in the list (the one marked as HEAD)."""
        if not self._current_branch:
            return

        # Find and select the current branch item
        for i in range(self.branch_list.count()):
            item = self.branch_list.item(i)
            if item and item.data(Qt.ItemDataRole.UserRole) == self._current_branch:
                self.branch_list.setCurrentItem(item)
                break

    def get_current_branch_name(self) -> str | None:
        """Get the name of the current branch (HEAD)."""
        return self._current_branch

    def _add_tag_item(self, tag: Tag) -> None:
        """
        Add a tag item to the list.

        Args:
            tag: Tag object
        """
        # Build display text
        if not tag.is_local:
            # Remote-only tag (deleted locally)
            icon = "☁️"
            text = f"{icon} {tag.name}"
            text += f"  ({tag.short_sha})"
            text += self.tr("  [remote only]")
        else:
            # Local tag (may also be on remote)
            icon = "🏷️" if tag.is_annotated else "🔖"
            text = f"{icon} {tag.name}"

            # Add commit SHA
            text += f"  ({tag.short_sha})"

            # Add remote status symbol (similar to branches)
            # ☁ = on remote (pushed), ○ = local only (not pushed)
            if tag.is_on_remote:
                text += "  ☁"
            else:
                text += "  ○"

        # Create item
        item = QListWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, tag.name)
        item.setData(Qt.ItemDataRole.UserRole + 1, tag.is_annotated)
        item.setData(Qt.ItemDataRole.UserRole + 2, tag.sha)
        item.setData(Qt.ItemDataRole.UserRole + 3, tag.is_on_remote)
        item.setData(Qt.ItemDataRole.UserRole + 4, tag.is_local)

        # Gray out remote-only tags
        if not tag.is_local:
            item.setForeground(QColor("#888888"))

        # Add tooltip with more details
        tooltip = self.tr("Tag: {name}\nCommit: {sha}").format(name=tag.name, sha=tag.short_sha)

        # Add local/remote status to tooltip
        if not tag.is_local:
            tooltip += self.tr("\n\n☁️ Remote only (deleted locally)")
            tooltip += self.tr("\n→ Right-click → 'Fetch Tag' to restore locally")
            tooltip += self.tr("\n→ Or: 'Delete Tag from Remote' to remove completely")
        elif tag.is_on_remote:
            tooltip += self.tr("\n\n☁ Pushed to remote")
        else:
            tooltip += self.tr(
                "\n\n○ Local only (not pushed)\n→ Right-click → 'Push Tag' to share it"
            )

        # Add commit information if available
        if tag.commit:
            tooltip += f"\n\n📝 {tag.commit.message_short}"
            tooltip += f"\n📅 {tag.commit.author.timestamp.strftime('%Y-%m-%d %H:%M')}"
            tooltip += f"\n👤 {tag.commit.author.name}"

        # Add tag message for annotated tags
        if tag.is_annotated and tag.message:
            tooltip += f"\n\n🏷️ Tag message:\n{tag.message.strip()}"
        if tag.tagger:
            tooltip += f"\n\nTagged by: {tag.tagger.name}"
        item.setToolTip(tooltip)

        # Highlight checked-out tag (in detached HEAD state)
        if self._head_sha and tag.sha == self._head_sha:
            font = QFont()
            font.setBold(True)
            item.setFont(font)

        self.tag_list.addItem(item)

    def _on_filter_changed(self, text: str) -> None:
        """
        Handle filter text change.

        Args:
            text: Filter text
        """
        self._apply_filter()

    def _apply_filter(self) -> None:
        """Apply current filter to branch and tag lists."""
        filter_text = self._search_box.text().lower()

        # Filter branches
        for i in range(self.branch_list.count()):
            item = self.branch_list.item(i)
            branch_name = item.data(Qt.ItemDataRole.UserRole)
            # Show item if filter is empty or branch name contains filter text
            should_hide = bool(filter_text) and filter_text not in branch_name.lower()
            item.setHidden(should_hide)

        # Filter tags
        for i in range(self.tag_list.count()):
            item = self.tag_list.item(i)
            tag_name = item.data(Qt.ItemDataRole.UserRole)
            # Show item if filter is empty or tag name contains filter text
            should_hide = bool(filter_text) and filter_text not in tag_name.lower()
            item.setHidden(should_hide)

    def _add_branch_item(self, branch: Branch) -> None:
        """
        Add a branch item to the list.

        Args:
            branch: Branch object
        """
        # Build display text with symbols
        # Symbol legend (local branches):
        # - ☁ = connected to remote (has tracking)
        # - ⚠ = remote exists but NOT linked (needs action!)
        # - ○ = local only (not on remote)
        # Symbol legend (remote branches):
        # - ⚡ = remote branch

        # Check if this is a remote branch
        if branch.is_remote:
            # Remote branch - use display_name (e.g., "origin/branch")
            text = f"{branch.display_name}  ⚡"
            tooltip = self.tr(
                "⚡ Remote branch\n\n"
                "This branch exists on the remote '{remote}'.\n"
                "Checkout to create a local tracking branch."
            ).format(remote=branch.remote_name)
        else:
            # Local branch - use name only
            text = branch.name

            if branch.upstream:
                # Has tracking - show cloud + sync status
                if branch.tracking_status:
                    text += f"  ☁ {branch.tracking_status}"
                else:
                    text += "  ☁"  # Connected and synced
            elif branch.remote_exists:
                # PROBLEM: Remote exists but NOT linked - warning!
                text += "  ⚠"
            else:
                # Local only
                text += "  ○"

            # Set tooltip for local branches
            if branch.upstream:
                if branch.ahead == 0 and branch.behind == 0:
                    tooltip = self.tr(
                        "☁ Connected to remote\n\nTracking: {upstream}\n✓ Up to date with remote"
                    ).format(upstream=branch.upstream)
                else:
                    parts = []
                    if branch.ahead > 0:
                        parts.append(
                            self.tr("↑ {count} commit(s) to push").format(count=branch.ahead)
                        )
                    if branch.behind > 0:
                        parts.append(
                            self.tr("↓ {count} commit(s) to pull").format(count=branch.behind)
                        )
                    tooltip = self.tr("☁ Connected to remote\n\nTracking: {upstream}\n").format(
                        upstream=branch.upstream
                    ) + "\n".join(parts)
            elif branch.remote_exists:
                tooltip = self.tr(
                    "⚠ Not linked to remote!\n\n"
                    "Remote branch 'origin/{name}' exists,\n"
                    "but this local branch doesn't track it.\n\n"
                    "→ Right-click → 'Set Upstream' to link them"
                ).format(name=branch.name)
            else:
                tooltip = self.tr(
                    "○ Local branch only\n\n"
                    "This branch exists only on your computer.\n"
                    "It has not been pushed to the remote yet.\n\n"
                    "→ Right-click → 'Publish Branch' to share it"
                )

        # Create item
        item = QListWidgetItem(text)
        # For remote branches, store display_name (e.g., "origin/main")
        # For local branches, store name (e.g., "main")
        branch_identifier = branch.display_name if branch.is_remote else branch.name
        item.setData(Qt.ItemDataRole.UserRole, branch_identifier)
        # Store full branch object for context menu decisions
        item.setData(Qt.ItemDataRole.UserRole + 1, branch)
        item.setToolTip(tooltip)

        # Highlight current branch
        if branch.is_head:
            font = QFont()
            font.setBold(True)
            item.setFont(font)
            item.setText(f"● {text}")

        self.branch_list.addItem(item)

    def _on_branch_double_clicked(self, item: QListWidgetItem) -> None:
        """
        Handle branch double-click (checkout).

        Args:
            item: List widget item
        """
        branch_name = item.data(Qt.ItemDataRole.UserRole)

        # Don't checkout if already current
        if branch_name == self._current_branch:
            return

        self.branch_checkout_requested.emit(branch_name)

    def _on_checkout_branch(self) -> None:
        """Handle checkout branch action."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        # Don't checkout if already current
        if branch_name == self._current_branch:
            return

        self.branch_checkout_requested.emit(branch_name)

    def _on_create_branch(self) -> None:
        """Handle create branch action."""
        self.branch_create_requested.emit()

    def _on_delete_branch(self) -> None:
        """Handle delete branch action."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        # Prevent deleting current branch
        if branch_name == self._current_branch:
            QMessageBox.warning(
                self,
                self.tr("Cannot Delete"),
                self.tr("Cannot delete the current branch. Please checkout another branch first."),
            )
            return

        self.branch_delete_requested.emit(branch_name)

    def _on_rename_branch(self) -> None:
        """Handle rename branch action."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        self.branch_rename_requested.emit(branch_name)

    def _on_compare_branch(self) -> None:
        """Handle compare branch action."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        self.branch_compare_requested.emit(branch_name)

    def _on_merge_branch(self) -> None:
        """Handle merge branch action."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        self.branch_merge_requested.emit(branch_name)

    def _on_rebase_onto_branch(self) -> None:
        """Handle rebase onto branch action."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        # Confirm rebase operation
        result = QMessageBox.question(
            self,
            self.tr("Rebase Current Branch"),
            self.tr(
                "This will rebase your current branch '{current}' onto '{target}'.\n\n"
                "This rewrites commit history. Make sure you haven't pushed these commits.\n\n"
                "Continue?"
            ).format(current=self._current_branch, target=branch_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if result == QMessageBox.StandardButton.Yes:
            self.branch_rebase_onto_requested.emit(branch_name)

    def _on_copy_branch_name(self) -> None:
        """Copy selected branch name to clipboard."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        clipboard = QApplication.clipboard()
        clipboard.setText(branch_name)

    def _on_publish_branch(self) -> None:
        """Publish selected branch to remote (push -u)."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        result = QMessageBox.question(
            self,
            self.tr("Publish Branch"),
            self.tr(
                "Push branch '{name}' to origin and set up tracking?\n\n"
                "This will create 'origin/{name}' on the remote."
            ).format(name=branch_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )

        if result == QMessageBox.StandardButton.Yes:
            self.branch_publish_requested.emit(branch_name)

    def _on_set_upstream(self) -> None:
        """Set upstream tracking for selected branch."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        result = QMessageBox.question(
            self,
            self.tr("Set Upstream"),
            self.tr(
                "Link branch '{name}' to 'origin/{name}'?\n\n"
                "This will set up tracking so pull/push work automatically."
            ).format(name=branch_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )

        if result == QMessageBox.StandardButton.Yes:
            self.branch_set_upstream_requested.emit(branch_name)

    def _on_unset_upstream(self) -> None:
        """Remove upstream tracking for selected branch."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        result = QMessageBox.question(
            self,
            self.tr("Remove Upstream Tracking"),
            self.tr(
                "Remove upstream tracking for branch '{name}'?\n\n"
                "The branch will remain local but won't track a remote branch."
            ).format(name=branch_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result == QMessageBox.StandardButton.Yes:
            self.branch_unset_upstream_requested.emit(branch_name)

    def _on_delete_remote_branch(self) -> None:
        """Handle delete remote branch action."""
        branch_name = self.get_selected_branch()
        if not branch_name:
            return

        # Emit signal with the full remote branch name (e.g., "origin/feature")
        self.branch_delete_remote_requested.emit(branch_name)

    def get_selected_branch(self) -> str | None:
        """
        Get currently selected branch name.

        Returns:
            Selected branch name or None if no selection
        """
        current_item = self.branch_list.currentItem()
        if not current_item:
            return None

        return current_item.data(Qt.ItemDataRole.UserRole)

    def clear(self) -> None:
        """Clear all branches and tags from view."""
        self._branches = []
        self._tags = []
        self._current_branch = None
        self.branch_list.clear()
        self.tag_list.clear()
        self._tags_count_label.setText(self.tr("({count})").format(count=0))

    def _on_branch_selection_changed(
        self, current: QListWidgetItem, previous: QListWidgetItem
    ) -> None:
        """
        Handle branch selection change (single-click).

        Args:
            current: Currently selected item
            previous: Previously selected item
        """
        if current:
            branch_name = current.data(Qt.ItemDataRole.UserRole)
            if branch_name:
                self.branch_selected.emit(branch_name)

    def _on_tag_selection_changed(
        self, current: QListWidgetItem, previous: QListWidgetItem
    ) -> None:
        """
        Handle tag selection change (single-click).

        Args:
            current: Currently selected item
            previous: Previously selected item
        """
        if current:
            tag_name = current.data(Qt.ItemDataRole.UserRole)
            if tag_name:
                self.tag_selected.emit(tag_name)

    def _on_tag_double_clicked(self, item: QListWidgetItem) -> None:
        """
        Handle tag double-click (checkout with detached HEAD).

        Args:
            item: List widget item
        """
        tag_name = item.data(Qt.ItemDataRole.UserRole)
        if tag_name:
            # Warn user about detached HEAD
            result = QMessageBox.question(
                self,
                self.tr("Checkout Tag"),
                self.tr(
                    "Checking out tag '{name}' will result in a detached HEAD state.\n\n"
                    "This means you are not on any branch. Any commits you make will be lost "
                    "unless you create a new branch.\n\nContinue?"
                ).format(name=tag_name),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if result == QMessageBox.StandardButton.Yes:
                self.tag_checkout_requested.emit(tag_name)

    def _on_checkout_tag(self) -> None:
        """Handle checkout tag action."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return

        # Warn user about detached HEAD
        result = QMessageBox.question(
            self,
            self.tr("Checkout Tag"),
            self.tr(
                "Checking out tag '{name}' will result in a detached HEAD state.\n\n"
                "This means you are not on any branch. Any commits you make will be lost "
                "unless you create a new branch.\n\nContinue?"
            ).format(name=tag_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if result == QMessageBox.StandardButton.Yes:
            self.tag_checkout_requested.emit(tag_name)

    def _on_create_tag(self) -> None:
        """Handle create tag action."""
        self.tag_create_requested.emit()

    def _on_delete_tag(self) -> None:
        """Handle delete tag action."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return

        result = QMessageBox.question(
            self,
            self.tr("Delete Tag"),
            self.tr(
                "Are you sure you want to delete tag '{name}'?\n\nThis action cannot be undone."
            ).format(name=tag_name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if result == QMessageBox.StandardButton.Yes:
            self.tag_delete_requested.emit(tag_name)

    def _on_push_tag(self) -> None:
        """Handle push tag action."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return
        self.tag_push_requested.emit(tag_name)

    def _on_delete_tag_from_remote(self) -> None:
        """Handle delete tag from remote action."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return
        self.tag_delete_from_remote_requested.emit(tag_name)

    def _on_fetch_tag(self) -> None:
        """Handle fetch tag action (for remote-only tags)."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return
        self.tag_fetch_requested.emit(tag_name)

    def _on_view_tag_details(self) -> None:
        """Show details for an annotated tag."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return

        # Find the tag in our list
        for tag in self._tags:
            if tag.name == tag_name:
                tag_type = self.tr("Annotated") if tag.is_annotated else self.tr("Lightweight")
                details = self.tr("Tag: {name}\n").format(name=tag.name)
                details += self.tr("Commit: {sha}\n").format(sha=tag.sha)
                details += self.tr("Type: {type}\n").format(type=tag_type)
                if tag.tagger:
                    details += self.tr("\nTagged by: {name} <{email}>\n").format(
                        name=tag.tagger.name, email=tag.tagger.email
                    )
                    details += self.tr("Date: {date}\n").format(
                        date=tag.tagger.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                    )
                if tag.message:
                    details += self.tr("\nMessage:\n{message}").format(message=tag.message.strip())

                QMessageBox.information(self, self.tr("Tag: {name}").format(name=tag_name), details)
                break

    def _on_create_branch_from_tag(self) -> None:
        """Create a new branch from the selected tag."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return

        # Emit signal to create branch (MainWindow will handle the actual creation)
        # We reuse branch_create_requested but MainWindow needs to know the start point
        # For now, emit a message - this will be connected in MainWindow
        self.branch_create_requested.emit()

    def _on_copy_tag_name(self) -> None:
        """Copy selected tag name to clipboard."""
        tag_name = self.get_selected_tag()
        if not tag_name:
            return

        clipboard = QApplication.clipboard()
        clipboard.setText(tag_name)

    def get_selected_tag(self) -> str | None:
        """
        Get currently selected tag name.

        Returns:
            Selected tag name or None if no selection
        """
        current_item = self.tag_list.currentItem()
        if not current_item:
            return None

        return current_item.data(Qt.ItemDataRole.UserRole)
