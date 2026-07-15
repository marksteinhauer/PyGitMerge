# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Tree Refresh Manager for the File Tree View.

Handles tree refresh logic, lazy loading, and file filtering.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from pygitmerge.models.changes import FileStatus

if TYPE_CHECKING:
    from pygitmerge.ui.file_tree_view import FileTreeView

logger = logging.getLogger(__name__)


class TreeRefreshManager:
    """Manages tree refresh, lazy loading, and file filtering."""

    def __init__(self, view: FileTreeView) -> None:
        self._view = view

    def refresh(self):
        """Refresh file tree."""
        from pygitmerge.utils.logging_config import PerfTimer

        if not self._view._git_wrapper:
            return

        try:
            # Get status for change indicators (use cache - already loaded in background)
            with PerfTimer("file_tree_get_status"):
                status = self._view._git_wrapper.get_working_directory_status(use_cache=True)

            # Determine which files to show based on filter
            filter_mode = self._view._filter_combo.currentData()

            # Get base file list (respecting gitignore toggle)
            include_ignored = not self._view._respect_gitignore

            # NOTE: elif chain intentional — filter branches differ in parameters
            # passed to helper methods, not a simple dispatch (reviewed 2026-02)
            if filter_mode == "changed":
                # Show only changed files - use git status (already efficient!)
                files = self._get_changed_files(status, include_ignored, hide_timestamp_only=False)
                # Disable lazy loading for filtered views (small file sets)
                self._view._tree_widget.set_use_lazy_loading(False)
                self._view._tree_widget.populate_tree(files, status)

            elif filter_mode == "changed_no_timestamp":
                # Show only changed files, excluding timestamp-only changes
                files = self._get_changed_files(
                    status,
                    include_ignored,
                    hide_timestamp_only=True,
                    hide_line_ending_only=False,
                )
                self._view._tree_widget.set_use_lazy_loading(False)
                self._view._tree_widget.populate_tree(files, status)

            elif filter_mode == "changed_no_line_ending":
                # Show only changed files, excluding line-ending-only changes
                files = self._get_changed_files(
                    status,
                    include_ignored,
                    hide_timestamp_only=False,
                    hide_line_ending_only=True,
                )
                self._view._tree_widget.set_use_lazy_loading(False)
                self._view._tree_widget.populate_tree(files, status)

            elif filter_mode == "changed_no_insignificant":
                # Show only changed files, excluding both timestamp-only AND line-ending-only
                files = self._get_changed_files(
                    status,
                    include_ignored,
                    hide_timestamp_only=True,
                    hide_line_ending_only=True,
                )
                self._view._tree_widget.set_use_lazy_loading(False)
                self._view._tree_widget.populate_tree(files, status)

            elif filter_mode == "conflicts":
                # Show only conflict files - use git status (already efficient!)
                files = self._get_conflict_files(status)
                self._view._tree_widget.set_use_lazy_loading(False)
                self._view._tree_widget.populate_tree(files, status)

            else:
                # Show all files - USE LAZY LOADING for performance!
                # But skip lazy loading when a search filter is active, because
                # populate_lazy() shows ALL directories (even empty ones).
                # populate_tree() correctly builds only directories that contain matches.
                has_search_filter = self._view._tree_widget._search_filter is not None
                if self._view._lazy_manager and not has_search_filter:
                    with PerfTimer("file_tree_lazy_refresh"):
                        self._refresh_lazy(status)
                else:
                    with PerfTimer("file_tree_full_load"):
                        files = self._view._git_wrapper.get_repository_files(
                            include_ignored=include_ignored
                        )
                        self._view._tree_widget.populate_tree(files, status)

            # After refresh, only clear content view if no file is currently selected
            # (populate_tree/populate_lazy now restore selection, so we preserve editor state)
            selected_items = self._view._tree_widget.selectedItems()
            if not selected_items:
                self._view._content_view.clear()
            else:
                # Selection was restored - refresh the currently displayed file to update status
                self._view._content_view.refresh_current_file()

        except Exception as e:
            logger.exception(f"Error refreshing file tree: {e}")

    def _refresh_lazy(self, status):
        """Refresh file tree using lazy loading.

        Args:
            status: WorkingDirectoryStatus from git.
        """
        # Build status map for lazy manager
        status_map: dict[Path, FileStatus] = {}
        for change in status.unstaged_changes + status.staged_changes:
            status_map[change.path] = change.status
        for untracked in status.untracked_files:
            status_map[untracked] = FileStatus.UNTRACKED
        for conflict in status.conflicted_files:
            status_map[conflict.path] = conflict.status

        # Clear and re-initialize lazy manager cache
        self._view._lazy_manager.clear()
        self._view._lazy_manager.set_status_map(status_map)

        # Enable lazy loading
        self._view._tree_widget.set_use_lazy_loading(True)

        # Load only root level (fast!)
        root_nodes = self._view._lazy_manager.load_root()

        # Populate tree with root nodes only
        self._view._tree_widget.populate_lazy(root_nodes, status)

        # Start background prefetching (non-blocking)
        self._view._lazy_manager.start_background_prefetch()

        logger.debug(f"Lazy refresh complete: {len(root_nodes)} root items")

    def _get_changed_files(
        self,
        status,
        include_ignored: bool,
        hide_timestamp_only: bool = False,
        hide_line_ending_only: bool = False,
    ) -> list[Path]:
        """Get list of changed files from status."""
        changed_files = set()

        # Add all changed files
        for change in status.unstaged_changes + status.staged_changes:
            # Filter out timestamp-only files if requested
            if hide_timestamp_only and getattr(change, "timestamp_only", False):
                continue
            # Filter out line-ending-only files if requested
            if hide_line_ending_only and getattr(change, "line_ending_only", False):
                continue
            changed_files.add(change.path)

        # Add untracked files
        for untracked in status.untracked_files:
            # Filter ignored files if needed
            if not include_ignored and self._view._git_wrapper:
                try:
                    if self._view._git_wrapper._repo.path_is_ignored(str(untracked)):
                        continue
                except Exception:
                    pass
            changed_files.add(untracked)

        # Add conflict files
        for conflict in status.conflicted_files:
            changed_files.add(conflict.path)

        return sorted(changed_files, key=lambda p: str(p).lower())

    def _get_conflict_files(self, status) -> list[Path]:
        """Get list of conflict files from status."""
        conflict_files = set()

        for conflict in status.conflicted_files:
            conflict_files.add(conflict.path)

        return sorted(conflict_files, key=lambda p: str(p).lower())

    def on_filter_changed(self, index: int):
        """Handle filter combo box change."""
        self._view._current_filter = self._view._filter_combo.currentData()
        self.refresh()

    def on_gitignore_changed(self, state: int):
        """Handle gitignore checkbox change."""
        self._view._respect_gitignore = bool(state)
        self.refresh()
