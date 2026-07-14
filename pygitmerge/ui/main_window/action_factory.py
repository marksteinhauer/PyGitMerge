"""
Action factory for MainWindow.

Creates all QAction instances for menus and toolbars.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from PyQt6.QtCore import QObject
from PyQt6.QtGui import QAction, QIcon

from pygitmerge.utils.shortcut_manager import get_shortcut_manager

if TYPE_CHECKING:
    from pygitmerge.ui.main_window import MainWindow

# Mapping from ShortcutManager action IDs to MainWindow action attribute names.
# Only actions that have a corresponding ShortcutManager entry are listed here.
_SHORTCUT_ACTION_MAP: dict[str, str] = {
    "file.open": "action_open",
    "file.close": "action_close",
    "file.exit": "action_exit",
    "view.refresh": "action_refresh",
    "git.commit": "action_commit",
    "git.push": "action_push",
    "git.pull": "action_pull",
    "git.fetch": "action_fetch",
    "git.stage": "action_stash",
    "branch.new": "action_init",
    "branch.checkout": "action_clone",
    "branch.merge": "action_merge_files",
    "help.show": "action_help_index",
}


class ActionFactory(QObject):
    """
    Creates and configures all actions for the MainWindow.

    This class is responsible for creating QAction instances with proper
    shortcuts, tooltips, icons, and signal connections.
    """

    def __init__(self, window: MainWindow, icon_loader: Callable[[str], QIcon]) -> None:
        """
        Initialize the action factory.

        Args:
            window: The MainWindow instance to create actions for
            icon_loader: Function to load icons (e.g., _load_lucide_icon)
        """
        super().__init__(window)  # QObject parent for translations
        self._window = window
        self._load_icon = icon_loader
        self._sm = get_shortcut_manager()

    def create_all_actions(self) -> None:
        """Create all actions and attach them to the window."""
        self._create_file_actions()
        self._create_edit_actions()
        self._create_view_actions()
        self._create_git_actions()
        self._create_remote_actions()
        self._create_cherry_pick_actions()
        self._create_merge_rebase_actions()
        self._create_tag_actions()
        self._create_help_actions()
        self._create_tools_actions()

    def retranslate(self) -> None:
        """Re-apply translated text and statusTip to all actions after language change."""
        w = self._window

        # File
        w.action_open.setText(self.tr("&Open Repository..."))
        w.action_open.setStatusTip(self.tr("Open a Git repository"))
        w.action_clone.setText(self.tr("&Clone Repository..."))
        w.action_clone.setStatusTip(self.tr("Clone a repository from URL"))
        w.action_init.setText(self.tr("&Initialize Repository..."))
        w.action_init.setStatusTip(self.tr("Initialize a new Git repository"))
        w.action_close.setText(self.tr("&Close Repository"))
        w.action_close.setStatusTip(self.tr("Close current repository"))
        w.action_exit.setText(self.tr("E&xit"))
        w.action_exit.setStatusTip(self.tr("Exit application"))

        # Edit
        w.action_preferences.setText(self.tr("&Preferences..."))
        w.action_preferences.setStatusTip(self.tr("Open preferences"))
        w.action_git_settings.setText(self.tr("&Git Configuration..."))
        w.action_git_settings.setStatusTip(self.tr("Configure Git identity, aliases and behavior"))
        # View
        w.action_refresh.setText(self.tr("&Refresh"))
        w.action_refresh.setStatusTip(self.tr("Refresh current view"))
        w.action_view_history.setText(self.tr("&History"))
        w.action_view_history.setStatusTip(self.tr("Switch to History tab"))
        w.action_view_changes.setText(self.tr("&Changes"))
        w.action_view_changes.setStatusTip(self.tr("Switch to Changes tab"))
        w.action_view_files.setText(self.tr("&Files"))
        w.action_view_files.setStatusTip(self.tr("Switch to Files tab"))
        w.action_quick_file_search.setText(self.tr("&Quick File Search"))
        w.action_quick_file_search.setStatusTip(self.tr("Open file search in Files tab"))
        w.action_view_git_commands.setText(self.tr("&Git Commands"))
        w.action_view_git_commands.setStatusTip(self.tr("Toggle Git command panel"))
        w.action_view_recent_projects.setText(self.tr("&Repositories"))
        w.action_view_recent_projects.setStatusTip(self.tr("Toggle repositories panel"))
        w.action_toggle_branches_panel.setText(self.tr("&Branches Panel"))
        w.action_toggle_branches_panel.setStatusTip(self.tr("Toggle branches panel visibility"))
        w.action_toggle_changed_files_panel.setText(self.tr("&Changed Files Panel"))
        w.action_toggle_changed_files_panel.setStatusTip(
            self.tr("Toggle changed files panel visibility (History tab only)")
        )

        # Git
        w.action_merge.setText(self.tr("&Merge..."))
        w.action_merge.setStatusTip(self.tr("Merge branches"))
        w.action_rebase.setText(self.tr("&Rebase..."))
        w.action_rebase.setStatusTip(self.tr("Rebase current branch"))
        w.action_stage_all.setText(self.tr("Stage &All"))
        w.action_stage_all.setStatusTip(self.tr("Stage all changes"))
        w.action_unstage_all.setText(self.tr("&Unstage All"))
        w.action_unstage_all.setStatusTip(self.tr("Unstage all changes"))
        w.action_commit.setText(self.tr("&Commit..."))
        w.action_commit.setStatusTip(self.tr("Create commit"))

        # Remote
        w.action_fetch.setText(self.tr("&Fetch"))
        w.action_fetch.setStatusTip(self.tr("Fetch from remote"))
        w.action_pull.setText(self.tr("Pu&ll"))
        w.action_pull.setStatusTip(self.tr("Pull from remote"))
        w.action_push.setText(self.tr("&Push"))
        w.action_push.setStatusTip(self.tr("Push to remote"))
        w.action_manage_remotes.setText(self.tr("Manage &Remotes..."))
        w.action_manage_remotes.setStatusTip(self.tr("Manage remote repositories"))
        w.action_stash.setText(self.tr("&Stash..."))
        w.action_stash.setStatusTip(self.tr("Manage stashes"))
        w.action_compare_branches.setText(self.tr("&Compare Branches..."))
        w.action_compare_branches.setStatusTip(self.tr("Compare two branches"))

        # Cherry-pick
        w.action_cherry_pick.setText(self.tr("Cherry-&Pick..."))
        w.action_cherry_pick.setStatusTip(self.tr("Cherry-pick a commit"))
        w.action_cherry_pick_continue.setText(self.tr("C&ontinue Cherry-Pick"))
        w.action_cherry_pick_continue.setStatusTip(
            self.tr("Continue cherry-pick after resolving conflicts")
        )
        w.action_cherry_pick_abort.setText(self.tr("&Abort Cherry-Pick"))
        w.action_cherry_pick_abort.setStatusTip(self.tr("Abort the current cherry-pick operation"))

        # Merge/Rebase
        w.action_abort_merge.setText(self.tr("Abort &Merge"))
        w.action_abort_merge.setStatusTip(self.tr("Abort the current merge operation"))
        w.action_abort_rebase.setText(self.tr("Abort &Rebase"))
        w.action_abort_rebase.setStatusTip(self.tr("Abort the current rebase operation"))
        w.action_continue_merge.setText(self.tr("&Continue Merge"))
        w.action_continue_merge.setStatusTip(self.tr("Continue merge after resolving conflicts"))
        w.action_continue_rebase.setText(self.tr("C&ontinue Rebase"))
        w.action_continue_rebase.setStatusTip(self.tr("Continue rebase after resolving conflicts"))
        w.action_rebase_skip.setText(self.tr("&Skip Current Commit"))
        w.action_rebase_skip.setStatusTip(self.tr("Skip current commit during rebase"))
        w.action_rebase_interactive.setText(self.tr("&Interactive Rebase..."))
        w.action_rebase_interactive.setStatusTip(self.tr("Start interactive rebase"))

        # Tags
        w.action_create_tag.setText(self.tr("&Create Tag..."))
        w.action_create_tag.setStatusTip(self.tr("Create a new tag"))
        w.action_push_all_tags.setText(self.tr("&Push All Tags"))
        w.action_push_all_tags.setStatusTip(self.tr("Push all tags to remote"))

        # Help
        w.action_help_index.setText(self.tr("&User Guide"))
        w.action_help_index.setStatusTip(self.tr("Open user documentation"))
        w.action_help_getting_started.setText(self.tr("&Getting Started"))
        w.action_help_getting_started.setStatusTip(self.tr("Quick start guide"))
        w.action_help_tutorial.setText(self.tr("Complete &Tutorial"))
        w.action_help_tutorial.setStatusTip(self.tr("Step-by-step tutorial with screenshots"))
        w.action_help_shortcuts.setText(self.tr("&Keyboard Shortcuts"))
        w.action_help_shortcuts.setStatusTip(self.tr("View keyboard shortcuts"))
        w.action_license_info.setText(self.tr("&License Information"))
        w.action_license_info.setStatusTip(
            self.tr("View license information for PyGitMerge and dependencies")
        )
        w.action_about.setText(self.tr("&About"))
        w.action_about.setStatusTip(self.tr("About PyGitMerge"))
        w.action_performance_dashboard.setText(self.tr("&Performance Dashboard"))
        w.action_performance_dashboard.setStatusTip(
            self.tr("View performance statistics and bottlenecks")
        )
        w.action_start_tour.setText(self.tr("Start &Tour..."))
        w.action_start_tour.setStatusTip(self.tr("Start the guided tour of PyGitMerge"))
        w.action_create_training_repos.setText(self.tr("Create Training &Repos..."))
        w.action_create_training_repos.setStatusTip(
            self.tr("Create training repositories for learning PyGitMerge")
        )

        # Tools
        w.action_compare_files.setText(self.tr("Compare &Files..."))
        w.action_compare_files.setStatusTip(self.tr("Compare two Git-versioned files"))
        w.action_compare_directories.setText(self.tr("Compare &Directories..."))
        w.action_compare_directories.setStatusTip(self.tr("Compare two directories"))
        w.action_merge_files.setText(self.tr("&Merge Files..."))
        w.action_merge_files.setStatusTip(self.tr("Merge two arbitrary files"))

    def apply_shortcuts(self) -> None:
        """Re-read all shortcuts from ShortcutManager and apply to QActions.

        Call this after the Settings Dialog closes to pick up user changes.
        """
        self._sm = get_shortcut_manager()
        for action_id, attr_name in _SHORTCUT_ACTION_MAP.items():
            action = getattr(self._window, attr_name, None)
            if action is not None:
                action.setShortcut(self._sm.get_shortcut(action_id))

    def _create_file_actions(self) -> None:
        """Create file menu actions."""
        w = self._window

        w.action_open = QAction(self.tr("&Open Repository..."), w)
        w.action_open.setShortcut(self._sm.get_shortcut("file.open"))
        w.action_open.setStatusTip(self.tr("Open a Git repository"))
        w.action_open.triggered.connect(w._on_open_repository)

        w.action_clone = QAction(self.tr("&Clone Repository..."), w)
        w.action_clone.setShortcut(self._sm.get_shortcut("branch.checkout"))
        w.action_clone.setStatusTip(self.tr("Clone a repository from URL"))
        w.action_clone.triggered.connect(w._on_clone_repository)

        w.action_init = QAction(self.tr("&Initialize Repository..."), w)
        w.action_init.setShortcut(self._sm.get_shortcut("branch.new"))
        w.action_init.setStatusTip(self.tr("Initialize a new Git repository"))
        w.action_init.triggered.connect(w._on_init_repository)

        w.action_close = QAction(self.tr("&Close Repository"), w)
        w.action_close.setShortcut(self._sm.get_shortcut("file.close"))
        w.action_close.setStatusTip(self.tr("Close current repository"))
        w.action_close.triggered.connect(w._on_close_repository)
        w.action_close.setEnabled(False)

        w.action_exit = QAction(self.tr("E&xit"), w)
        w.action_exit.setShortcut(self._sm.get_shortcut("file.exit"))
        w.action_exit.setStatusTip(self.tr("Exit application"))
        w.action_exit.triggered.connect(w.close)

    def _create_edit_actions(self) -> None:
        """Create edit menu actions."""
        w = self._window

        w.action_preferences = QAction(self.tr("&Preferences..."), w)
        w.action_preferences.setShortcut("Ctrl+,")
        w.action_preferences.setStatusTip(self.tr("Open preferences"))
        w.action_preferences.triggered.connect(w._on_preferences)

        w.action_git_settings = QAction(self.tr("&Git Configuration..."), w)
        w.action_git_settings.setStatusTip(self.tr("Configure Git identity, aliases and behavior"))
        w.action_git_settings.triggered.connect(w._on_git_settings)

    def _create_view_actions(self) -> None:
        """Create view menu actions."""
        w = self._window

        w.action_refresh = QAction(self.tr("&Refresh"), w)
        w.action_refresh.setShortcut(self._sm.get_shortcut("view.refresh"))
        w.action_refresh.setStatusTip(self.tr("Refresh current view"))
        w.action_refresh.triggered.connect(w._on_refresh_action)
        w.action_refresh.setEnabled(False)

        w.action_view_history = QAction(self.tr("&History"), w)
        w.action_view_history.setShortcut("Ctrl+1")
        w.action_view_history.setStatusTip(self.tr("Switch to History tab"))
        w.action_view_history.triggered.connect(lambda: w._tab_widget.setCurrentIndex(0))
        w.action_view_history.setEnabled(False)

        w.action_view_changes = QAction(self.tr("&Changes"), w)
        w.action_view_changes.setShortcut("Ctrl+2")
        w.action_view_changes.setStatusTip(self.tr("Switch to Changes tab"))
        w.action_view_changes.triggered.connect(lambda: w._tab_widget.setCurrentIndex(1))
        w.action_view_changes.setEnabled(False)

        w.action_view_files = QAction(self.tr("&Files"), w)
        w.action_view_files.setShortcut("Ctrl+3")
        w.action_view_files.setStatusTip(self.tr("Switch to Files tab"))
        w.action_view_files.triggered.connect(lambda: w._tab_widget.setCurrentIndex(2))
        w.action_view_files.setEnabled(False)

        w.action_quick_file_search = QAction(self.tr("&Quick File Search"), w)
        w.action_quick_file_search.setShortcut("Ctrl+P")
        w.action_quick_file_search.setStatusTip(self.tr("Open file search in Files tab"))
        w.action_quick_file_search.triggered.connect(w._on_quick_file_search)
        w.action_quick_file_search.setEnabled(False)

        w.action_view_git_commands = QAction(self.tr("&Git Commands"), w)
        w.action_view_git_commands.setShortcut("Ctrl+G")
        w.action_view_git_commands.setStatusTip(self.tr("Toggle Git command panel"))
        w.action_view_git_commands.setCheckable(True)
        w.action_view_git_commands.triggered.connect(w._on_toggle_git_commands)

        w.action_view_recent_projects = QAction(self.tr("&Repositories"), w)
        w.action_view_recent_projects.setShortcut("Ctrl+Shift+R")
        w.action_view_recent_projects.setStatusTip(self.tr("Toggle repositories panel"))
        w.action_view_recent_projects.setCheckable(True)
        w.action_view_recent_projects.triggered.connect(w._on_toggle_recent_projects)

        w.action_toggle_branches_panel = QAction(self.tr("&Branches Panel"), w)
        w.action_toggle_branches_panel.setShortcut("Ctrl+Shift+B")
        w.action_toggle_branches_panel.setStatusTip(self.tr("Toggle branches panel visibility"))
        w.action_toggle_branches_panel.setCheckable(True)
        w.action_toggle_branches_panel.setChecked(True)
        w.action_toggle_branches_panel.triggered.connect(w._on_toggle_branches_panel)
        w.action_toggle_branches_panel.setEnabled(False)

        w.action_toggle_changed_files_panel = QAction(self.tr("&Changed Files Panel"), w)
        w.action_toggle_changed_files_panel.setShortcut("Ctrl+E")
        w.action_toggle_changed_files_panel.setStatusTip(
            self.tr("Toggle changed files panel visibility (History tab only)")
        )
        w.action_toggle_changed_files_panel.setCheckable(True)
        w.action_toggle_changed_files_panel.setChecked(True)
        w.action_toggle_changed_files_panel.triggered.connect(w._on_toggle_changed_files_panel)
        w.action_toggle_changed_files_panel.setEnabled(False)

    def _create_git_actions(self) -> None:
        """Create core Git actions."""
        w = self._window

        w.action_merge = QAction(self.tr("&Merge..."), w)
        w.action_merge.setStatusTip(self.tr("Merge branches"))
        w.action_merge.setIcon(self._load_icon("git-merge.svg"))
        w.action_merge.triggered.connect(w._merge_rebase_controller.on_merge)
        w.action_merge.setEnabled(False)

        w.action_rebase = QAction(self.tr("&Rebase..."), w)
        w.action_rebase.setStatusTip(self.tr("Rebase current branch"))
        w.action_rebase.setIcon(self._load_icon("git-fork.svg"))
        w.action_rebase.triggered.connect(w._merge_rebase_controller.on_rebase)
        w.action_rebase.setEnabled(False)

        w.action_stage_all = QAction(self.tr("Stage &All"), w)
        w.action_stage_all.setStatusTip(self.tr("Stage all changes"))
        w.action_stage_all.triggered.connect(w._file_ops_controller.on_stage_all)
        w.action_stage_all.setEnabled(False)

        w.action_unstage_all = QAction(self.tr("&Unstage All"), w)
        w.action_unstage_all.setStatusTip(self.tr("Unstage all changes"))
        w.action_unstage_all.triggered.connect(w._file_ops_controller.on_unstage_all)
        w.action_unstage_all.setEnabled(False)

        w.action_commit = QAction(self.tr("&Commit..."), w)
        w.action_commit.setShortcut(self._sm.get_shortcut("git.commit"))
        w.action_commit.setStatusTip(self.tr("Create commit"))
        w.action_commit.triggered.connect(w._git_ops_controller.on_commit)
        w.action_commit.setEnabled(False)

    def _create_remote_actions(self) -> None:
        """Create remote operations actions."""
        w = self._window

        w.action_fetch = QAction(self.tr("&Fetch"), w)
        w.action_fetch.setShortcut(self._sm.get_shortcut("git.fetch"))
        w.action_fetch.setStatusTip(self.tr("Fetch from remote"))
        w.action_fetch.triggered.connect(w._git_ops_controller.on_fetch)
        w.action_fetch.setEnabled(False)

        w.action_pull = QAction(self.tr("Pu&ll"), w)
        w.action_pull.setShortcut(self._sm.get_shortcut("git.pull"))
        w.action_pull.setStatusTip(self.tr("Pull from remote"))
        w.action_pull.triggered.connect(w._git_ops_controller.on_pull)
        w.action_pull.setEnabled(False)

        w.action_push = QAction(self.tr("&Push"), w)
        w.action_push.setShortcut(self._sm.get_shortcut("git.push"))
        w.action_push.setStatusTip(self.tr("Push to remote"))
        w.action_push.triggered.connect(w._git_ops_controller.on_push)
        w.action_push.setEnabled(False)

        w.action_manage_remotes = QAction(self.tr("Manage &Remotes..."), w)
        w.action_manage_remotes.setStatusTip(self.tr("Manage remote repositories"))
        w.action_manage_remotes.triggered.connect(w._git_ops_controller.on_manage_remotes)
        w.action_manage_remotes.setEnabled(False)

        w.action_stash = QAction(self.tr("&Stash..."), w)
        w.action_stash.setStatusTip(self.tr("Manage stashes"))
        w.action_stash.setShortcut(self._sm.get_shortcut("git.stage"))
        w.action_stash.triggered.connect(w._git_ops_controller.on_stash)
        w.action_stash.setEnabled(False)

        w.action_compare_branches = QAction(self.tr("&Compare Branches..."), w)
        w.action_compare_branches.setStatusTip(self.tr("Compare two branches"))
        w.action_compare_branches.triggered.connect(w._view_compare_controller.on_compare_branches)
        w.action_compare_branches.setEnabled(False)

    def _create_cherry_pick_actions(self) -> None:
        """Create cherry-pick related actions."""
        w = self._window

        w.action_cherry_pick = QAction(self.tr("Cherry-&Pick..."), w)
        w.action_cherry_pick.setStatusTip(self.tr("Cherry-pick a commit"))
        w.action_cherry_pick.setIcon(self._load_icon("git-commit-vertical.svg"))
        w.action_cherry_pick.triggered.connect(w._cherry_pick_controller.on_cherry_pick)
        w.action_cherry_pick.setEnabled(False)

        w.action_cherry_pick_continue = QAction(self.tr("C&ontinue Cherry-Pick"), w)
        w.action_cherry_pick_continue.setStatusTip(
            self.tr("Continue cherry-pick after resolving conflicts")
        )
        w.action_cherry_pick_continue.setIcon(self._load_icon("git-commit-vertical.svg"))
        w.action_cherry_pick_continue.triggered.connect(
            w._cherry_pick_controller.on_cherry_pick_continue
        )
        w.action_cherry_pick_continue.setEnabled(False)

        w.action_cherry_pick_abort = QAction(self.tr("&Abort Cherry-Pick"), w)
        w.action_cherry_pick_abort.setStatusTip(self.tr("Abort the current cherry-pick operation"))
        w.action_cherry_pick_abort.setIcon(self._load_icon("git-commit-vertical.svg"))
        w.action_cherry_pick_abort.triggered.connect(w._cherry_pick_controller.on_cherry_pick_abort)
        w.action_cherry_pick_abort.setEnabled(False)

    def _create_merge_rebase_actions(self) -> None:
        """Create merge and rebase operation actions."""
        w = self._window

        w.action_abort_merge = QAction(self.tr("Abort &Merge"), w)
        w.action_abort_merge.setStatusTip(self.tr("Abort the current merge operation"))
        w.action_abort_merge.setIcon(self._load_icon("git-merge.svg"))
        w.action_abort_merge.triggered.connect(w._merge_rebase_controller.on_abort_merge)
        w.action_abort_merge.setEnabled(False)

        w.action_abort_rebase = QAction(self.tr("Abort &Rebase"), w)
        w.action_abort_rebase.setStatusTip(self.tr("Abort the current rebase operation"))
        w.action_abort_rebase.setIcon(self._load_icon("git-fork.svg"))
        w.action_abort_rebase.triggered.connect(w._merge_rebase_controller.on_abort_rebase)
        w.action_abort_rebase.setEnabled(False)

        w.action_continue_merge = QAction(self.tr("&Continue Merge"), w)
        w.action_continue_merge.setStatusTip(self.tr("Continue merge after resolving conflicts"))
        w.action_continue_merge.setIcon(self._load_icon("git-merge.svg"))
        w.action_continue_merge.triggered.connect(w._merge_rebase_controller.on_continue_merge)
        w.action_continue_merge.setEnabled(False)

        w.action_continue_rebase = QAction(self.tr("C&ontinue Rebase"), w)
        w.action_continue_rebase.setStatusTip(self.tr("Continue rebase after resolving conflicts"))
        w.action_continue_rebase.setIcon(self._load_icon("git-fork.svg"))
        w.action_continue_rebase.triggered.connect(w._merge_rebase_controller.on_continue_rebase)
        w.action_continue_rebase.setEnabled(False)

        w.action_rebase_skip = QAction(self.tr("&Skip Current Commit"), w)
        w.action_rebase_skip.setStatusTip(self.tr("Skip current commit during rebase"))
        w.action_rebase_skip.setIcon(self._load_icon("git-fork.svg"))
        w.action_rebase_skip.triggered.connect(w._merge_rebase_controller.on_rebase_skip)
        w.action_rebase_skip.setEnabled(False)

        w.action_rebase_interactive = QAction(self.tr("&Interactive Rebase..."), w)
        w.action_rebase_interactive.setStatusTip(self.tr("Start interactive rebase"))
        w.action_rebase_interactive.setIcon(self._load_icon("git-fork.svg"))
        w.action_rebase_interactive.triggered.connect(
            w._merge_rebase_controller.on_rebase_interactive
        )
        w.action_rebase_interactive.setEnabled(False)

    def _create_tag_actions(self) -> None:
        """Create tag related actions."""
        w = self._window

        w.action_create_tag = QAction(self.tr("&Create Tag..."), w)
        w.action_create_tag.setStatusTip(self.tr("Create a new tag"))
        w.action_create_tag.triggered.connect(w._tag_controller.on_tag_create)
        w.action_create_tag.setEnabled(False)

        w.action_push_all_tags = QAction(self.tr("&Push All Tags"), w)
        w.action_push_all_tags.setStatusTip(self.tr("Push all tags to remote"))
        w.action_push_all_tags.triggered.connect(w._tag_controller.on_push_all_tags)
        w.action_push_all_tags.setEnabled(False)

    def _create_help_actions(self) -> None:
        """Create help menu actions."""
        w = self._window

        w.action_help_index = QAction(self.tr("&User Guide"), w)
        w.action_help_index.setShortcut(self._sm.get_shortcut("help.show"))
        w.action_help_index.setStatusTip(self.tr("Open user documentation"))
        w.action_help_index.triggered.connect(w._on_help_index)

        w.action_help_getting_started = QAction(self.tr("&Getting Started"), w)
        w.action_help_getting_started.setStatusTip(self.tr("Quick start guide"))
        w.action_help_getting_started.triggered.connect(w._on_help_getting_started)

        w.action_help_tutorial = QAction(self.tr("Complete &Tutorial"), w)
        w.action_help_tutorial.setStatusTip(self.tr("Step-by-step tutorial with screenshots"))
        w.action_help_tutorial.triggered.connect(w._on_help_tutorial)

        w.action_help_shortcuts = QAction(self.tr("&Keyboard Shortcuts"), w)
        w.action_help_shortcuts.setStatusTip(self.tr("View keyboard shortcuts"))
        w.action_help_shortcuts.triggered.connect(w._on_help_shortcuts)

        w.action_license_info = QAction(self.tr("&License Information"), w)
        w.action_license_info.setStatusTip(
            self.tr("View license information for PyGitMerge and dependencies")
        )
        w.action_license_info.triggered.connect(w._on_license_info)

        w.action_about = QAction(self.tr("&About"), w)
        w.action_about.setStatusTip(self.tr("About PyGitMerge"))
        w.action_about.triggered.connect(w._on_about)

        w.action_performance_dashboard = QAction(self.tr("&Performance Dashboard"), w)
        w.action_performance_dashboard.setStatusTip(
            self.tr("View performance statistics and bottlenecks")
        )
        w.action_performance_dashboard.triggered.connect(w._on_performance_dashboard)

        w.action_start_tour = QAction(self.tr("Start &Tour..."), w)
        w.action_start_tour.setStatusTip(self.tr("Start the guided tour of PyGitMerge"))
        w.action_start_tour.triggered.connect(w._on_start_tour)

        w.action_create_training_repos = QAction(self.tr("Create Training &Repos..."), w)
        w.action_create_training_repos.setStatusTip(
            self.tr("Create training repositories for learning PyGitMerge")
        )
        w.action_create_training_repos.triggered.connect(w._on_create_training_repos)

    def _create_tools_actions(self) -> None:
        """Create tools menu actions."""
        w = self._window

        w.action_compare_files = QAction(self.tr("Compare &Files..."), w)
        w.action_compare_files.setShortcut(self._sm.get_shortcut("git.discard"))
        w.action_compare_files.setStatusTip(self.tr("Compare two Git-versioned files"))
        w.action_compare_files.setIcon(self._load_icon("file-diff.svg"))
        w.action_compare_files.triggered.connect(w._view_compare_controller.on_compare_files)
        w.action_compare_files.setEnabled(False)

        w.action_compare_directories = QAction(self.tr("Compare &Directories..."), w)
        w.action_compare_directories.setShortcut("Ctrl+Shift+Alt+D")
        w.action_compare_directories.setStatusTip(self.tr("Compare two directories"))
        w.action_compare_directories.setIcon(self._load_icon("folder-git-2.svg"))
        w.action_compare_directories.triggered.connect(
            w._view_compare_controller.on_compare_directories
        )
        w.action_compare_directories.setEnabled(False)

        w.action_merge_files = QAction(self.tr("&Merge Files..."), w)
        w.action_merge_files.setShortcut(self._sm.get_shortcut("branch.merge"))
        w.action_merge_files.setStatusTip(self.tr("Merge two arbitrary files"))
        w.action_merge_files.setIcon(self._load_icon("git-merge.svg"))
        w.action_merge_files.triggered.connect(w._view_compare_controller.on_merge_files)
