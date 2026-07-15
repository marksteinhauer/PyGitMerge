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
Menu builder for MainWindow.

Constructs the menu bar with all menus and submenus.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from PyQt6.QtCore import QObject
from PyQt6.QtGui import QIcon

if TYPE_CHECKING:
    from pygitmerge.ui.main_window import MainWindow


class MenuBuilder(QObject):
    """
    Builds the menu bar for the MainWindow.

    This class is responsible for creating the menu structure and
    adding actions to the appropriate menus.
    """

    def __init__(self, window: MainWindow, icon_loader: Callable[[str], QIcon]) -> None:
        """
        Initialize the menu builder.

        Args:
            window: The MainWindow instance to build menus for
            icon_loader: Function to load icons
        """
        super().__init__(window)  # QObject parent for translations
        self._window = window
        self._load_icon = icon_loader

    def build_menus(self) -> None:
        """Build all menus and attach them to the window's menu bar."""
        menubar = self._window.menuBar()

        self._build_file_menu(menubar)
        self._build_edit_menu(menubar)
        self._build_view_menu(menubar)
        self._build_git_menu(menubar)
        self._build_tools_menu(menubar)
        self._build_help_menu(menubar)

    def rebuild_menus(self) -> None:
        """Clear and rebuild all menus (e.g. after language change)."""
        self._window.menuBar().clear()
        self.build_menus()

    def _build_file_menu(self, menubar) -> None:
        """Build the File menu."""
        w = self._window
        file_menu = menubar.addMenu(self.tr("&File"))
        file_menu.addAction(w.action_open)
        file_menu.addAction(w.action_clone)
        file_menu.addAction(w.action_init)
        file_menu.addAction(w.action_close)
        file_menu.addSeparator()
        file_menu.addAction(w.action_exit)

    def _build_edit_menu(self, menubar) -> None:
        """Build the Edit menu."""
        w = self._window
        edit_menu = menubar.addMenu(self.tr("&Edit"))
        edit_menu.addAction(w.action_git_settings)
        edit_menu.addAction(w.action_preferences)

    def _build_view_menu(self, menubar) -> None:
        """Build the View menu."""
        w = self._window
        view_menu = menubar.addMenu(self.tr("&View"))
        view_menu.addAction(w.action_refresh)
        view_menu.addSeparator()
        view_menu.addAction(w.action_view_history)
        view_menu.addAction(w.action_view_changes)
        view_menu.addAction(w.action_view_files)
        view_menu.addAction(w.action_quick_file_search)
        view_menu.addSeparator()
        view_menu.addAction(w.action_view_git_commands)
        view_menu.addAction(w.action_view_recent_projects)
        view_menu.addSeparator()
        view_menu.addAction(w.action_toggle_branches_panel)
        view_menu.addAction(w.action_toggle_changed_files_panel)

    def _build_git_menu(self, menubar) -> None:
        """Build the Git menu with submenus."""
        w = self._window
        git_menu = menubar.addMenu(self.tr("&Git"))

        # Basic Git operations
        git_menu.addAction(w.action_stage_all)
        git_menu.addAction(w.action_unstage_all)
        git_menu.addSeparator()
        git_menu.addAction(w.action_commit)
        git_menu.addSeparator()
        git_menu.addAction(w.action_fetch)
        git_menu.addAction(w.action_pull)
        git_menu.addAction(w.action_push)
        git_menu.addSeparator()

        # Merge submenu
        w._merge_menu = git_menu.addMenu(self.tr("&Merge"))
        w._merge_menu.setIcon(self._load_icon("git-merge.svg"))
        w._merge_menu.addAction(w.action_merge)
        w._merge_menu.addSeparator()
        w._merge_menu.addAction(w.action_continue_merge)
        w._merge_menu.addAction(w.action_abort_merge)

        # Rebase submenu
        w._rebase_menu = git_menu.addMenu(self.tr("&Rebase"))
        w._rebase_menu.setIcon(self._load_icon("git-fork.svg"))
        w._rebase_menu.addAction(w.action_rebase)
        w._rebase_menu.addAction(w.action_rebase_interactive)
        w._rebase_menu.addSeparator()
        w._rebase_menu.addAction(w.action_continue_rebase)
        w._rebase_menu.addAction(w.action_rebase_skip)
        w._rebase_menu.addAction(w.action_abort_rebase)

        # Cherry-Pick submenu
        w._cherry_pick_menu = git_menu.addMenu(self.tr("&Cherry-Pick"))
        w._cherry_pick_menu.setIcon(self._load_icon("git-commit-vertical.svg"))
        w._cherry_pick_menu.addAction(w.action_cherry_pick)
        w._cherry_pick_menu.addSeparator()
        w._cherry_pick_menu.addAction(w.action_cherry_pick_continue)
        w._cherry_pick_menu.addAction(w.action_cherry_pick_abort)

        git_menu.addSeparator()

        # Tags submenu
        w._tags_menu = git_menu.addMenu(self.tr("&Tags"))
        w._tags_menu.addAction(w.action_create_tag)
        w._tags_menu.addAction(w.action_push_all_tags)

        git_menu.addSeparator()
        git_menu.addAction(w.action_stash)
        git_menu.addSeparator()
        git_menu.addAction(w.action_compare_branches)
        git_menu.addSeparator()
        git_menu.addAction(w.action_manage_remotes)

    def _build_tools_menu(self, menubar) -> None:
        """Build the Tools menu."""
        w = self._window
        tools_menu = menubar.addMenu(self.tr("&Tools"))
        tools_menu.addAction(w.action_compare_files)
        tools_menu.addAction(w.action_compare_directories)
        tools_menu.addAction(w.action_merge_files)

    def _build_help_menu(self, menubar) -> None:
        """Build the Help menu."""
        w = self._window
        help_menu = menubar.addMenu(self.tr("&Help"))
        help_menu.addAction(w.action_help_index)
        help_menu.addAction(w.action_help_getting_started)
        help_menu.addAction(w.action_help_tutorial)
        help_menu.addSeparator()

        # Git Concepts submenu
        concepts_menu = help_menu.addMenu(self.tr("Git Concepts"))
        w._add_help_action(concepts_menu, self.tr("What is Git?"), "concepts/what-is-git")
        w._add_help_action(concepts_menu, self.tr("Branches"), "concepts/branches")
        w._add_help_action(concepts_menu, self.tr("Commits"), "concepts/commits")
        w._add_help_action(concepts_menu, self.tr("Merging"), "concepts/merging")
        w._add_help_action(concepts_menu, self.tr("Rebasing"), "concepts/rebasing")
        w._add_help_action(concepts_menu, self.tr("Conflicts"), "concepts/conflicts")
        w._add_help_action(concepts_menu, self.tr("Remotes"), "concepts/remotes")

        # Features submenu
        features_menu = help_menu.addMenu(self.tr("Features"))
        w._add_help_action(features_menu, self.tr("Changes View"), "features/changes-view")
        w._add_help_action(features_menu, self.tr("Files View"), "features/files-view")
        w._add_help_action(features_menu, self.tr("History"), "features/history")
        w._add_help_action(features_menu, self.tr("Merge Editor"), "features/merge-editor")
        w._add_help_action(features_menu, self.tr("Branch Management"), "features/branches")
        w._add_help_action(
            features_menu, self.tr("Remote Operations"), "features/remote-operations"
        )
        w._add_help_action(features_menu, self.tr("Stash"), "features/stash")

        # Best Practices submenu
        practices_menu = help_menu.addMenu(self.tr("Best Practices"))
        w._add_help_action(practices_menu, self.tr("Branch Naming"), "best-practices/branch-naming")
        w._add_help_action(
            practices_menu, self.tr("Commit Messages"), "best-practices/commit-messages"
        )
        w._add_help_action(
            practices_menu, self.tr("Merge vs. Rebase"), "best-practices/merge-vs-rebase"
        )
        w._add_help_action(
            practices_menu, self.tr("GitHub Flow"), "best-practices/workflows/github-flow"
        )
        w._add_help_action(practices_menu, self.tr("GitFlow"), "best-practices/workflows/gitflow")

        help_menu.addSeparator()
        help_menu.addAction(w.action_help_shortcuts)
        help_menu.addAction(w.action_performance_dashboard)
        help_menu.addSeparator()
        help_menu.addAction(w.action_start_tour)
        help_menu.addAction(w.action_create_training_repos)
        help_menu.addSeparator()
        help_menu.addAction(w.action_license_info)
        help_menu.addAction(w.action_about)
