# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Context menu builder for BranchView.

This module extracts context menu building logic from BranchView.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import QObject, Qt
from PyQt6.QtWidgets import QMenu

from pygitmerge.models.repository import Branch

if TYPE_CHECKING:
    from PyQt6.QtCore import QPoint
    from PyQt6.QtWidgets import QListWidgetItem

    from pygitmerge.ui.branch_view import BranchView


class BranchViewContextMenuBuilder(QObject):
    """
    Builds context menus for BranchView.

    This class handles:
    - Building branch context menus (checkout, merge, rebase, compare, etc.)
    - Building tag context menus (checkout, create, delete, push, etc.)
    - Adding appropriate actions based on branch/tag state
    """

    def __init__(self, widget: BranchView):
        """
        Initialize the context menu builder.

        Args:
            widget: The BranchView instance
        """
        super().__init__(widget)
        self._widget = widget

    # === Branch Context Menu ===

    def show_branch_context_menu(self, pos: QPoint) -> None:
        """
        Show context menu for branch operations.

        Menu structure:
        - Group 1: Primary branch operations (checkout, merge, rebase, compare)
        - Group 2: Branch management (create, rename, delete)
        - Group 3: Additional options (upstream tracking, copy name)

        Args:
            pos: Position where menu should appear
        """
        item = self._widget.branch_list.itemAt(pos)
        if not item:
            return

        branch_name = item.data(Qt.ItemDataRole.UserRole)
        branch = item.data(Qt.ItemDataRole.UserRole + 1)
        is_current = branch_name == self._widget._current_branch
        is_remote = branch and isinstance(branch, Branch) and branch.is_remote

        menu = QMenu(self._widget)

        self._add_primary_branch_actions(menu, branch_name, is_current, is_remote)
        self._add_branch_management_actions(menu, branch_name, branch, is_current, is_remote)
        self._add_branch_tracking_actions(menu, branch_name, branch, is_remote)

        menu.exec(self._widget.branch_list.mapToGlobal(pos))

    def _add_primary_branch_actions(
        self, menu: QMenu, branch_name: str, is_current: bool, is_remote: bool
    ) -> None:
        """Add primary branch operations (checkout, merge, rebase, compare)."""
        # Checkout action
        checkout_action = menu.addAction(self.tr("Checkout"))
        checkout_action.triggered.connect(self._widget._on_checkout_branch)
        checkout_action.setEnabled(not is_current)
        if is_current:
            checkout_action.setToolTip(self.tr("Already on this branch"))
        elif is_remote:
            checkout_action.setToolTip(self.tr("Create local tracking branch and checkout"))
        else:
            checkout_action.setToolTip(self.tr("Switch to {name}").format(name=branch_name))

        # Merge action
        merge_action = menu.addAction(self.tr("Merge into Current..."))
        merge_action.triggered.connect(self._widget._on_merge_branch)
        merge_action.setEnabled(not is_current)
        if is_current:
            merge_action.setToolTip(self.tr("Cannot merge a branch into itself"))
        else:
            merge_action.setToolTip(
                self.tr("Merge {name} into current branch").format(name=branch_name)
            )

        # Rebase onto action
        rebase_action = menu.addAction(self.tr("Rebase Current onto This..."))
        rebase_action.triggered.connect(self._widget._on_rebase_onto_branch)
        rebase_action.setEnabled(not is_current)
        if is_current:
            rebase_action.setToolTip(self.tr("Cannot rebase a branch onto itself"))
        else:
            rebase_action.setToolTip(
                self.tr("Rebase current branch onto {name}").format(name=branch_name)
            )

        # Compare action
        compare_action = menu.addAction(self.tr("Compare with Current..."))
        compare_action.triggered.connect(self._widget._on_compare_branch)
        compare_action.setEnabled(not is_current)
        if is_current:
            compare_action.setToolTip(self.tr("Cannot compare a branch with itself"))
        else:
            compare_action.setToolTip(
                self.tr("Show differences between current branch and {name}").format(
                    name=branch_name
                )
            )

    def _add_branch_management_actions(
        self,
        menu: QMenu,
        branch_name: str,
        branch: Branch | None,
        is_current: bool,
        is_remote: bool,
    ) -> None:
        """Add branch management actions (create, rename, delete)."""
        menu.addSeparator()

        # Create branch action (always available)
        create_action = menu.addAction(self.tr("Create Branch..."))
        create_action.triggered.connect(self._widget._on_create_branch)
        create_action.setToolTip(self.tr("Create a new branch from this branch"))

        # Rename action
        rename_action = menu.addAction(self.tr("Rename..."))
        rename_action.triggered.connect(self._widget._on_rename_branch)
        rename_action.setEnabled(not is_remote)
        if is_remote:
            rename_action.setToolTip(self.tr("Remote branches cannot be renamed"))
        else:
            rename_action.setToolTip(
                self.tr("Rename '{name}' to a different name").format(name=branch_name)
            )

        # Delete action
        delete_action = menu.addAction(self.tr("Delete"))
        if is_remote:
            delete_action.setEnabled(True)
            delete_action.setToolTip(
                self.tr("Delete {name} from the remote server").format(name=branch_name)
            )
            delete_action.triggered.connect(self._widget._on_delete_remote_branch)
        else:
            delete_action.triggered.connect(self._widget._on_delete_branch)
            delete_action.setEnabled(not is_current)
            if is_current:
                delete_action.setToolTip(self.tr("Cannot delete the current branch"))
            else:
                delete_action.setToolTip(
                    self.tr("Delete local branch '{name}'").format(name=branch_name)
                )

    def _add_branch_tracking_actions(
        self, menu: QMenu, branch_name: str, branch: Branch | None, is_remote: bool
    ) -> None:
        """Add branch tracking actions (publish, set/unset upstream, copy name)."""
        menu.addSeparator()

        # Publish Branch (for local branches without remote)
        publish_action = menu.addAction(self.tr("Publish Branch..."))
        publish_action.triggered.connect(self._widget._on_publish_branch)
        if branch and isinstance(branch, Branch) and branch.can_publish:
            publish_action.setEnabled(True)
            publish_action.setToolTip(self.tr("Push this branch to origin and set up tracking"))
        else:
            publish_action.setEnabled(False)
            if is_remote:
                publish_action.setToolTip(self.tr("Remote branches cannot be published"))
            elif branch and isinstance(branch, Branch) and branch.remote_exists:
                publish_action.setToolTip(
                    self.tr("Branch already exists on remote (use 'Set Upstream' instead)")
                )
            else:
                publish_action.setToolTip(self.tr("Not available for this branch"))

        # Set Upstream (for local branches with remote but no tracking)
        set_upstream_action = menu.addAction(self.tr("Set Upstream..."))
        set_upstream_action.triggered.connect(self._widget._on_set_upstream)
        if branch and isinstance(branch, Branch) and branch.can_set_upstream:
            set_upstream_action.setEnabled(True)
            set_upstream_action.setToolTip(
                self.tr("Link to existing remote branch origin/{name}").format(name=branch_name)
            )
        else:
            set_upstream_action.setEnabled(False)
            if is_remote:
                set_upstream_action.setToolTip(
                    self.tr("Remote branches do not need upstream tracking")
                )
            elif branch and isinstance(branch, Branch) and not branch.remote_exists:
                set_upstream_action.setToolTip(
                    self.tr("No remote branch exists (use 'Publish Branch' instead)")
                )
            elif branch and isinstance(branch, Branch) and branch.has_tracking:
                set_upstream_action.setToolTip(self.tr("Upstream tracking already configured"))
            else:
                set_upstream_action.setToolTip(self.tr("Not available for this branch"))

        # Remove Upstream Tracking (for local branches with tracking)
        unset_upstream_action = menu.addAction(self.tr("Remove Upstream Tracking"))
        unset_upstream_action.triggered.connect(self._widget._on_unset_upstream)
        if branch and isinstance(branch, Branch) and branch.has_tracking:
            unset_upstream_action.setEnabled(True)
            unset_upstream_action.setToolTip(
                self.tr("Stop tracking {upstream}").format(upstream=branch.upstream)
            )
        else:
            unset_upstream_action.setEnabled(False)
            if is_remote:
                unset_upstream_action.setToolTip(
                    self.tr("Remote branches do not have upstream tracking")
                )
            else:
                unset_upstream_action.setToolTip(self.tr("No upstream tracking configured"))

        # Copy branch name (always available)
        copy_action = menu.addAction(self.tr("Copy Branch Name"))
        copy_action.triggered.connect(self._widget._on_copy_branch_name)
        copy_action.setToolTip(self.tr("Copy '{name}' to clipboard").format(name=branch_name))

    # === Tag Context Menu ===

    def show_tag_context_menu(self, pos: QPoint) -> None:
        """
        Show context menu for tag operations.

        Menu structure (local tags):
        - Group 1: Primary tag operations (checkout, view, create branch)
        - Group 2: Tag management (create, delete, push, delete remote)
        - Group 3: Utilities (copy name)

        Args:
            pos: Position where menu should appear
        """
        item = self._widget.tag_list.itemAt(pos)

        menu = QMenu(self._widget)

        if item:
            is_local = item.data(Qt.ItemDataRole.UserRole + 4)

            if not is_local:
                self._build_remote_only_tag_menu(menu, item)
            else:
                self._build_local_tag_menu(menu, item)
        else:
            # No tag selected - only show Create Tag option
            create_action = menu.addAction(self.tr("Create Tag..."))
            create_action.triggered.connect(self._widget._on_create_tag)
            create_action.setToolTip(self.tr("Create a new tag at the current commit"))

        menu.exec(self._widget.tag_list.mapToGlobal(pos))

    def _build_remote_only_tag_menu(self, menu: QMenu, item: QListWidgetItem) -> None:
        """Build context menu for remote-only tags (deleted locally)."""
        tag_name = item.data(Qt.ItemDataRole.UserRole)

        # Group 1: Restore
        fetch_action = menu.addAction(self.tr("Fetch Tag (Restore Locally)"))
        fetch_action.triggered.connect(self._widget._on_fetch_tag)
        fetch_action.setToolTip(
            self.tr("Fetch tag '{name}' from remote to restore it locally").format(name=tag_name)
        )

        # Group 2: Delete
        menu.addSeparator()
        delete_remote_action = menu.addAction(self.tr("Delete Tag from Remote"))
        delete_remote_action.triggered.connect(self._widget._on_delete_tag_from_remote)
        delete_remote_action.setToolTip(
            self.tr("Delete tag '{name}' from remote server").format(name=tag_name)
        )

        # Group 3: Utilities
        menu.addSeparator()
        copy_action = menu.addAction(self.tr("Copy Tag Name"))
        copy_action.triggered.connect(self._widget._on_copy_tag_name)
        copy_action.setToolTip(self.tr("Copy '{name}' to clipboard").format(name=tag_name))

    def _build_local_tag_menu(self, menu: QMenu, item: QListWidgetItem) -> None:
        """Build context menu for local tags (full menu)."""
        tag_name = item.data(Qt.ItemDataRole.UserRole)
        is_annotated = item.data(Qt.ItemDataRole.UserRole + 1)
        is_on_remote = item.data(Qt.ItemDataRole.UserRole + 3)

        # GROUP 1: Primary Tag Operations
        self._add_primary_tag_actions(menu, is_annotated)

        # GROUP 2: Tag Management
        menu.addSeparator()
        self._add_tag_management_actions(menu, tag_name, is_on_remote)

        # GROUP 3: Utilities
        menu.addSeparator()
        copy_action = menu.addAction(self.tr("Copy Tag Name"))
        copy_action.triggered.connect(self._widget._on_copy_tag_name)
        copy_action.setToolTip(self.tr("Copy '{name}' to clipboard").format(name=tag_name))

    def _add_primary_tag_actions(self, menu: QMenu, is_annotated: bool) -> None:
        """Add primary tag operations (checkout, view details, create branch)."""
        checkout_action = menu.addAction(self.tr("Checkout (Detached HEAD)"))
        checkout_action.triggered.connect(self._widget._on_checkout_tag)
        checkout_action.setToolTip(self.tr("Checkout this tag (detached HEAD state)"))

        # View details for annotated tags
        details_action = menu.addAction(self.tr("View Details..."))
        details_action.triggered.connect(self._widget._on_view_tag_details)
        details_action.setEnabled(is_annotated)
        if is_annotated:
            details_action.setToolTip(self.tr("Show tag message, tagger, and date"))
        else:
            details_action.setToolTip(
                self.tr("Only annotated tags have details (this is a lightweight tag)")
            )

        # Create branch from tag
        create_branch_action = menu.addAction(self.tr("Create Branch from Tag..."))
        create_branch_action.triggered.connect(self._widget._on_create_branch_from_tag)
        create_branch_action.setToolTip(self.tr("Create a new branch starting at this tag"))

    def _add_tag_management_actions(self, menu: QMenu, tag_name: str, is_on_remote: bool) -> None:
        """Add tag management actions (create, delete, push, delete remote)."""
        # Create tag (always available, even with tag selected)
        create_action = menu.addAction(self.tr("Create Tag..."))
        create_action.triggered.connect(self._widget._on_create_tag)
        create_action.setToolTip(self.tr("Create a new tag at the current commit"))

        # Delete tag (local)
        delete_action = menu.addAction(self.tr("Delete Tag"))
        delete_action.triggered.connect(self._widget._on_delete_tag)
        delete_action.setToolTip(self.tr("Delete local tag '{name}'").format(name=tag_name))

        # Delete tag from remote
        delete_remote_action = menu.addAction(self.tr("Delete Tag from Remote"))
        delete_remote_action.triggered.connect(self._widget._on_delete_tag_from_remote)
        delete_remote_action.setEnabled(is_on_remote)
        if is_on_remote:
            delete_remote_action.setToolTip(
                self.tr("Delete tag '{name}' from remote server").format(name=tag_name)
            )
        else:
            delete_remote_action.setToolTip(self.tr("Tag is not on remote"))

        # Push tag to remote
        push_action = menu.addAction(self.tr("Push Tag"))
        push_action.triggered.connect(self._widget._on_push_tag)
        push_action.setEnabled(not is_on_remote)
        if is_on_remote:
            push_action.setToolTip(self.tr("Tag is already on remote"))
        else:
            push_action.setToolTip(
                self.tr("Push tag '{name}' to remote server").format(name=tag_name)
            )
