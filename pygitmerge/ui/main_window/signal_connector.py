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
Signal connector for MainWindow.

Connects all widget signals to their handlers (controllers and window methods).
This extracts the signal wiring logic from _setup_ui for better organization.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pygitmerge.ui.main_window import MainWindow


class SignalConnector:
    """
    Connects widget signals to handlers for the MainWindow.

    This class is responsible for wiring up all signal-slot connections
    between views (BranchView, CommitView, etc.) and their handlers
    (controllers and window methods).
    """

    def __init__(self, window: MainWindow) -> None:
        """
        Initialize the signal connector.

        Args:
            window: The MainWindow instance to connect signals for
        """
        self._window = window

    def connect_all_signals(self) -> None:
        """Connect all widget signals to their handlers."""
        self._connect_branch_view_signals()
        self._connect_commit_view_signals()
        self._connect_changes_view_signals()
        self._connect_files_view_signals()
        self._connect_panel_signals()
        self._connect_splitter_signals()

    def _connect_branch_view_signals(self) -> None:
        """Connect BranchView signals to controllers."""
        w = self._window
        bv = w._branch_view

        # Branch signals → controllers
        bv.branch_checkout_requested.connect(w._checkout_controller.on_branch_checkout)
        bv.branch_create_requested.connect(w._branch_controller.on_branch_create)
        bv.branch_delete_requested.connect(w._branch_controller.on_branch_delete)
        bv.branch_rename_requested.connect(w._branch_controller.on_branch_rename)
        bv.branch_compare_requested.connect(w._branch_controller.on_branch_compare)
        bv.branch_merge_requested.connect(w._branch_controller.on_branch_merge_selected)
        bv.branch_selected.connect(w._branch_controller.on_branch_selected)

        # Tag signals → TagController
        bv.tag_checkout_requested.connect(w._tag_controller.on_tag_checkout)
        bv.tag_create_requested.connect(w._tag_controller.on_tag_create)
        bv.tag_delete_requested.connect(w._tag_controller.on_tag_delete)
        bv.tag_push_requested.connect(w._tag_controller.on_tag_push)
        bv.tag_delete_from_remote_requested.connect(w._tag_controller.on_tag_delete_from_remote)
        bv.tag_fetch_requested.connect(w._tag_controller.on_tag_fetch)

        # Rebase signal → MergeRebaseController
        bv.branch_rebase_onto_requested.connect(w._merge_rebase_controller.on_rebase_onto)

        # Remote tracking signals → BranchController
        bv.branch_publish_requested.connect(w._branch_controller.on_branch_publish)
        bv.branch_set_upstream_requested.connect(w._branch_controller.on_branch_set_upstream)
        bv.branch_unset_upstream_requested.connect(w._branch_controller.on_branch_unset_upstream)
        bv.branch_delete_remote_requested.connect(w._branch_controller.on_delete_remote_branch)

    def _connect_commit_view_signals(self) -> None:
        """Connect CommitView signals to controllers and window methods."""
        w = self._window
        cv = w._commit_view

        cv.load_more_requested.connect(w._on_load_more_commits)
        cv.branch_filter_changed.connect(w._branch_controller.on_branch_filter_changed)
        cv.cherry_pick_requested.connect(w._cherry_pick_controller.do_cherry_pick)
        cv.push_up_to_requested.connect(w._git_ops_controller.on_push_up_to)
        cv.commit_files_requested.connect(w._on_commit_files_requested)
        cv.view_commit_file_requested.connect(w._view_compare_controller.on_view_commit_file)
        cv.compare_file_requested.connect(w._view_compare_controller.on_compare_commit_file)
        cv.compare_commits_requested.connect(w._view_compare_controller.on_compare_commits)
        cv.revert_commit_requested.connect(w._commit_controller.on_revert_commit)
        cv.commit_reset_requested.connect(w._commit_controller.on_reset_to_commit)
        cv.commit_checkout_requested.connect(w._checkout_controller.on_checkout_commit)
        cv.edit_commit_message_requested.connect(w._commit_controller.on_edit_commit_message)
        cv.show_graph_requested.connect(w._on_show_graph)
        cv.open_in_editor_requested.connect(w._file_ops_controller.on_open_in_editor)
        cv.view_file_history_requested.connect(w._view_compare_controller.on_view_file_history)

    def _connect_changes_view_signals(self) -> None:
        """Connect ChangesView signals to controllers."""
        w = self._window
        chv = w._changes_view

        chv.commit_created.connect(w._commit_controller.on_commit_created)
        chv.refresh_requested.connect(w._on_changes_refreshed)
        chv.resolve_conflict_requested.connect(w._conflict_controller.on_resolve_conflict)
        chv.compare_file_requested.connect(w._view_compare_controller.on_compare_file)
        chv.compare_with_version_requested.connect(
            w._view_compare_controller.on_compare_file_with_version
        )
        chv.compare_with_file_requested.connect(w._view_compare_controller.on_compare_with_file)
        chv.compare_two_files_requested.connect(w._view_compare_controller.on_compare_two_files)
        chv.merge_with_file_requested.connect(w._view_compare_controller.on_merge_with_file)
        chv.merge_two_files_requested.connect(w._view_compare_controller.on_merge_two_files)
        chv.view_file_comparison_requested.connect(
            w._view_compare_controller.on_view_file_comparison
        )
        chv.view_file_history_requested.connect(w._view_compare_controller.on_view_file_history)
        chv.discard_changes_requested.connect(w._file_ops_controller.on_discard_changes)
        chv.discard_changes_bulk_requested.connect(w._file_ops_controller.on_discard_changes_bulk)

    def _connect_files_view_signals(self) -> None:
        """Connect FilesView (FileTreeView) signals to controllers."""
        w = self._window
        fv = w._files_view

        fv.refresh_requested.connect(w._on_files_refreshed)
        fv.compare_with_head_requested.connect(w._view_compare_controller.on_compare_file_with_head)
        fv.compare_with_version_requested.connect(
            w._view_compare_controller.on_compare_file_with_version
        )
        fv.compare_with_file_requested.connect(w._view_compare_controller.on_compare_with_file)
        fv.compare_two_files_requested.connect(w._view_compare_controller.on_compare_two_files)
        fv.merge_with_file_requested.connect(w._view_compare_controller.on_merge_with_file)
        fv.merge_two_files_requested.connect(w._view_compare_controller.on_merge_two_files)
        fv.view_file_history_requested.connect(w._view_compare_controller.on_view_file_history)
        fv.resolve_conflict_requested.connect(w._conflict_controller.on_resolve_conflict)
        fv.view_file_comparison_requested.connect(
            w._view_compare_controller.on_view_file_comparison
        )
        fv.stash_file_requested.connect(w._file_ops_controller.on_stash_file)
        fv.file_created.connect(w._file_ops_controller.on_file_or_folder_created)
        fv.folder_created.connect(w._file_ops_controller.on_file_or_folder_created)
        fv.file_saved.connect(w._file_ops_controller.on_file_saved)
        fv.open_in_editor_requested.connect(w._file_ops_controller.on_open_in_editor)
        fv.discard_changes_requested.connect(w._file_ops_controller.on_discard_changes)
        fv.discard_changes_bulk_requested.connect(w._file_ops_controller.on_discard_changes_bulk)
        fv.delete_file_requested.connect(w._file_ops_controller.on_delete_file)
        fv.rename_file_requested.connect(w._file_ops_controller.on_rename_file)
        fv.reveal_in_file_manager_requested.connect(
            w._file_ops_controller.on_reveal_in_file_manager
        )
        fv.files_dropped.connect(w._file_ops_controller.on_files_dropped)

    def _connect_panel_signals(self) -> None:
        """Connect panel visibility signals."""
        w = self._window

        # Recent Projects Panel
        w._recent_projects_panel.repository_selected.connect(w.open_repository)
        w._recent_projects_panel.repository_close_requested.connect(w.close_repository)
        w._recent_projects_panel.visibility_changed.connect(w._on_repos_visibility_changed)

        # Git Command Panel
        w._git_command_panel.visibility_changed.connect(w._on_git_commands_visibility_changed)
        w._git_command_panel.console.command_executed.connect(w._on_console_command_executed)
        w._git_command_panel.console.edit_file_requested.connect(w._on_console_edit_file)

    def _connect_splitter_signals(self) -> None:
        """Connect splitter panel change signals."""
        w = self._window

        # Main splitter (branch view / content)
        w._main_splitter.panel_collapsed.connect(w._on_main_splitter_panel_changed)
        w._main_splitter.panel_expanded.connect(w._on_main_splitter_panel_changed)

        # Commit view splitter
        w._commit_view._main_splitter.panel_collapsed.connect(
            w._on_commit_view_splitter_panel_changed
        )
        w._commit_view._main_splitter.panel_expanded.connect(
            w._on_commit_view_splitter_panel_changed
        )

        # Tab widget
        w._tab_widget.currentChanged.connect(w._on_tab_changed)

        # Git events (use Qt wrapper for signal-based interface)
        from pygitmerge.ui.workers import get_qt_git_events

        git_events = get_qt_git_events()
        git_events.command_executed.connect(w._on_git_command_executed)
