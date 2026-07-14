"""
Main application window for PyGitMerge.
"""

import logging
from pathlib import Path

from PyQt6.QtCore import QSettings, Qt, QTimer
from PyQt6.QtGui import QAction, QIcon, QPainter, QPixmap

# Try to import SVG renderer, fallback to None if not available
try:
    from PyQt6.QtSvg import QSvgRenderer

    HAS_SVG = True
except ImportError:
    HAS_SVG = False
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressDialog,
    QSplitter,
    QStatusBar,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.exceptions import (
    CredentialRequiredError,
    SSHPassphraseRequiredError,
)
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.repository import Repository
from pygitmerge.ui.branch_view import BranchView
from pygitmerge.ui.changes_view import ChangesView
from pygitmerge.ui.collapsible_splitter import CollapsibleSplitter
from pygitmerge.ui.commit_view import CommitView
from pygitmerge.ui.console.editor_dialog import EditorDialog
from pygitmerge.ui.controllers import (
    BranchController,
    ChangesController,
    CheckoutController,
    CherryPickController,
    CommitController,
    ConflictController,
    FileOperationsController,
    GitOperationsController,
    MergeRebaseController,
    TagController,
    UpstreamRebaseController,
    ViewCompareController,
)
from pygitmerge.ui.credential_dialog import CredentialDialog, SSHPassphraseDialog
from pygitmerge.ui.file_tree_view import FileTreeView
from pygitmerge.ui.git_panel_container import GitPanelContainer
from pygitmerge.ui.main_window.action_factory import ActionFactory
from pygitmerge.ui.main_window.menu_builder import MenuBuilder
from pygitmerge.ui.main_window.signal_connector import SignalConnector
from pygitmerge.ui.main_window.toolbar_builder import ToolbarBuilder
from pygitmerge.ui.onboarding_tour import (
    OnboardingTour,
    mark_onboarding_completed,
    should_show_onboarding,
)
from pygitmerge.ui.recent_projects_panel import RecentProjectsPanel
from pygitmerge.ui.repository_loader import RepositoryLoadResult, RepositoryLoadWorker
from pygitmerge.ui.training_dialog import (
    TrainingDialog,
    mark_training_offered,
    should_offer_training,
)
from pygitmerge.utils.credentials import get_remote_callbacks
from pygitmerge.utils.i18n import get_language_manager
from pygitmerge.utils.logging_config import log_user_action
from pygitmerge.utils.resources import get_app_icon_path, get_resource_path

logger = logging.getLogger(__name__)

# Global reference for language change handling
_current_main_window: "MainWindow | None" = None


class MainWindow(QMainWindow):
    """
    Main application window.

    Features:
    - Menu bar with File, Edit, View, Git, Help menus
    - Toolbar with common actions
    - Status bar showing current branch and status
    - Central widget for different views
    - Window state persistence
    """

    def __init__(self, repo_path: Path | None = None, parent: QWidget | None = None):
        """
        Initialize main window.

        Args:
            repo_path: Optional path to Git repository to open
            parent: Parent widget
        """
        super().__init__(parent)

        self._logger = logging.getLogger(__name__)
        self._repo_path: Path | None = None
        self._git_wrapper: GitWrapper | None = None
        self._repository: Repository | None = None
        self._remote_callbacks = get_remote_callbacks()  # Reusable callbacks with caching
        self._onboarding_tour: OnboardingTour | None = None  # Onboarding tour instance

        # Repository loading (background thread)
        self._repo_load_worker: RepositoryLoadWorker | None = None
        self._repo_load_progress: QProgressDialog | None = None

        # Store pending repo path for deferred loading
        self._pending_repo_path = repo_path

        # Create controllers BEFORE _setup_ui so signals can connect to them
        self._git_ops_controller = GitOperationsController(self)
        self._tag_controller = TagController(self)
        self._branch_controller = BranchController(self)
        self._cherry_pick_controller = CherryPickController(self)
        self._merge_rebase_controller = MergeRebaseController(self)
        self._file_ops_controller = FileOperationsController(self)
        self._commit_controller = CommitController(self)
        self._conflict_controller = ConflictController(self)
        self._checkout_controller = CheckoutController(self)
        self._view_compare_controller = ViewCompareController(self)
        self._upstream_rebase_controller = UpstreamRebaseController(self)
        self._changes_controller = ChangesController(self)

        self._setup_ui()

        # Use builders to create actions, menus, toolbar, and connect signals
        self._action_factory = ActionFactory(self, self._load_lucide_icon)
        self._action_factory.create_all_actions()

        self._menu_builder = MenuBuilder(self, self._load_lucide_icon)
        self._menu_builder.build_menus()

        toolbar_builder = ToolbarBuilder(self, self._load_lucide_icon)
        toolbar_builder.build_toolbar()

        signal_connector = SignalConnector(self)
        signal_connector.connect_all_signals()

        self._create_status_bar()
        self._restore_window_state()

        # Connect to language change signal for dynamic UI update
        global _current_main_window
        _current_main_window = self
        get_language_manager().language_changed.connect(self._on_language_changed)

        # DON'T open repository here - defer to initialize_deferred()
        # This makes the window appear faster

    def _setup_ui(self) -> None:
        """Setup basic UI structure.

        Layout structure (IDE-style with QSplitter):
        ┌─────────────────────────────────────────────────────────────────┐
        │                           Toolbar                               │
        ├────────┬───────────────────────────────────────────────┬────────┤
        │ Left   │         Vertical Splitter                     │ Right  │
        │ Toggle │  ┌─────────────────────────────────────────┐  │ Toggle │
        │ Strip  │  │      Horizontal Outer Splitter          │  │ Strip  │
        │        │  │ ┌───────┬─────────────────┬───────────┐ │  │        │
        │        │  │ │Repos  │  Main Splitter  │ Assistant │ │  │        │
        │        │  │ │Panel  │ (Branch+Content)│  Panel    │ │  │        │
        │        │  │ └───────┴─────────────────┴───────────┘ │  │        │
        │        │  ├─────────────────────────────────────────┤  │        │
        │        │  │         Git Commands Panel              │  │        │
        │        │  └─────────────────────────────────────────┘  │        │
        ├────────┴───────────────────────────────────────────────┴────────┤
        │                    Bottom Toggle Strip                          │
        └─────────────────────────────────────────────────────────────────┘
        """
        self.setWindowTitle(self.tr("PyGitMerge"))
        self._set_window_icon()
        self.setMinimumSize(800, 600)
        self.resize(1400, 900)

        # Central widget with horizontal layout
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left toggle strip for Repositories panel
        self._repos_toggle_strip = self._create_toggle_strip(
            "Repositories", "repos", Qt.Edge.LeftEdge
        )
        main_layout.addWidget(self._repos_toggle_strip)

        # Main content area with vertical layout (for bottom toggle strip)
        main_content = QWidget()
        main_content_layout = QVBoxLayout(main_content)
        main_content_layout.setContentsMargins(0, 0, 0, 0)
        main_content_layout.setSpacing(0)

        # Vertical splitter (top: horizontal panels, bottom: git commands)
        self._vertical_splitter = QSplitter(Qt.Orientation.Vertical)

        # Outer horizontal splitter (repos panel | main splitter | assistant panel)
        self._outer_splitter = QSplitter(Qt.Orientation.Horizontal)

        # Recent Projects Panel (left side, integrated via QSplitter)
        # Signal connections are handled by SignalConnector
        self._recent_projects_panel = RecentProjectsPanel(self)
        self._recent_projects_panel.hide()  # Initially hidden
        self._outer_splitter.addWidget(self._recent_projects_panel)
        self._outer_splitter.setCollapsible(0, False)  # Prevent collapse via splitter drag

        # Create horizontal collapsible splitter for branch view and content (central area)
        self._main_splitter = CollapsibleSplitter(Qt.Orientation.Horizontal)

        # Left sidebar for branches and tags
        # Signal connections are handled by SignalConnector
        self._branch_view = BranchView()
        self._main_splitter.addWidget(
            self._branch_view, panel_title=self.tr("Branches"), panel_icon="🌳"
        )

        # Track selected branch for commit history
        self._selected_branch: str | None = None

        # Main content area with tabs
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)

        # Tab widget for History and Changes
        self._tab_widget = QTabWidget()
        self._tab_widget.setDocumentMode(True)

        # History tab (Commit view)
        # Signal connections are handled by SignalConnector
        self._commit_view = CommitView()
        self._tab_widget.addTab(self._commit_view, self.tr("History"))

        # Graph dialog (created on demand)
        self._graph_dialog = None
        self._graph_commits = []
        self._graph_branch_map = {}
        self._graph_commits_branch = None  # Track which branch these commits are for

        # Changes tab
        # Signal connections are handled by SignalConnector
        self._changes_view = ChangesView()
        self._changes_view.set_controller(self._changes_controller)
        self._tab_widget.addTab(self._changes_view, self.tr("Changes"))

        # Files tab
        # Signal connections are handled by SignalConnector
        self._files_view = FileTreeView()
        self._tab_widget.addTab(self._files_view, self.tr("Files"))

        content_layout.addWidget(self._tab_widget)

        # Placeholder label
        self._placeholder_label = QLabel(self.tr("No repository opened"))
        self._placeholder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(self._placeholder_label)

        self._main_splitter.addWidget(
            content_widget, panel_title=self.tr("Content"), panel_icon="📑"
        )

        # Set splitter proportions: 20% branches, 80% content
        self._main_splitter.setStretchFactor(0, 1)  # Branch view
        self._main_splitter.setStretchFactor(1, 4)  # Content view
        # Splitter signals are connected by SignalConnector

        # Add main splitter to outer splitter
        self._outer_splitter.addWidget(self._main_splitter)

        # Set outer splitter proportions: repos ~10%, main ~90%
        self._outer_splitter.setStretchFactor(0, 1)  # Repos panel
        self._outer_splitter.setStretchFactor(1, 17)  # Main splitter

        # Add horizontal splitter to vertical splitter
        self._vertical_splitter.addWidget(self._outer_splitter)

        # Git Panel Container (bottom, integrated via QSplitter)
        # Contains tabs for Git Commands and Git Shell
        # Signal connections are handled by SignalConnector
        self._git_command_panel = GitPanelContainer(self)
        self._git_command_panel.hide()  # Initially hidden
        self._vertical_splitter.addWidget(self._git_command_panel)
        self._vertical_splitter.setCollapsible(1, False)  # Prevent collapse via splitter drag

        # Set vertical splitter proportions: 85% main, 15% git commands
        self._vertical_splitter.setStretchFactor(0, 6)
        self._vertical_splitter.setStretchFactor(1, 1)

        main_content_layout.addWidget(self._vertical_splitter)

        # Bottom toggle strip for Git Commands panel
        self._git_commands_toggle_strip = self._create_toggle_strip(
            "Git Commands", "git_commands", Qt.Edge.BottomEdge
        )
        main_content_layout.addWidget(self._git_commands_toggle_strip)

        main_layout.addWidget(main_content)

        self.setCentralWidget(central_widget)
        # Git events signal is connected by SignalConnector

        # Hide views initially
        self._branch_view.hide()
        self._tab_widget.hide()

    def _create_toggle_strip(self, label: str, panel_id: str, edge: Qt.Edge) -> QWidget:
        """Create a toggle strip for a dock panel.

        Args:
            label: Display text for the strip
            panel_id: Identifier for the panel ('repos', 'git_commands', 'assistant')
            edge: Which edge (LeftEdge, BottomEdge, RightEdge)

        Returns:
            QWidget: The toggle strip widget
        """
        from pygitmerge.ui.main_window.toggle_strip import (
            HorizontalToggleStrip,
            VerticalToggleStrip,
        )

        is_vertical = edge in (Qt.Edge.LeftEdge, Qt.Edge.RightEdge)

        if is_vertical:
            strip = VerticalToggleStrip(label, edge)
            strip.setFixedWidth(20)
        else:
            strip = HorizontalToggleStrip(label)
            strip.setFixedHeight(18)

        strip.setObjectName(f"{panel_id}ToggleStrip")
        strip.setCursor(Qt.CursorShape.PointingHandCursor)

        # Store reference for set_open calls
        setattr(self, f"_{panel_id}_strip_widget", strip)

        # Connect click handler
        strip.mousePressEvent = self._create_toggle_click_handler(panel_id)

        return strip

    def _create_toggle_click_handler(self, panel_id: str):
        """Create a click handler for a toggle strip.

        Args:
            panel_id: Panel identifier

        Returns:
            Click event handler function
        """

        def on_click(event):
            if panel_id == "repos":
                self._toggle_repos_panel()
            elif panel_id == "git_commands":
                self._toggle_git_commands_panel()

        return on_click

    def _toggle_repos_panel(self) -> None:
        """Toggle the Repositories panel."""
        if self._recent_projects_panel.isVisible():
            self._recent_projects_panel.hide()
        else:
            self._recent_projects_panel.show()

    def _toggle_git_commands_panel(self) -> None:
        """Toggle the Git Commands panel."""
        if self._git_command_panel.isVisible():
            self._git_command_panel.hide()
        else:
            self._git_command_panel.show()

    def _toggle_branches_panel(self) -> None:
        """Toggle the Branches panel in the main splitter."""
        if hasattr(self, "_main_splitter") and self._main_splitter:
            # Panel index 0 is the branch view
            self._main_splitter.toggle_panel(0)
            # Update action checked state based on collapsed state
            is_visible = not self._main_splitter.is_panel_collapsed(0)
            self.action_toggle_branches_panel.setChecked(is_visible)

    def _toggle_changed_files_panel(self) -> None:
        """Toggle the Changed Files panel in the commit view."""
        # Only works when History tab is active
        if self._tab_widget.currentWidget() != self._commit_view:
            return

        if hasattr(self._commit_view, "_main_splitter") and self._commit_view._main_splitter:
            # Panel index 1 is the changed files widget
            self._commit_view._main_splitter.toggle_panel(1)
            # Update action checked state based on collapsed state
            is_visible = not self._commit_view._main_splitter.is_panel_collapsed(1)
            self.action_toggle_changed_files_panel.setChecked(is_visible)

    def _on_repos_visibility_changed(self, visible: bool) -> None:
        """Handle Repositories panel visibility change."""
        if hasattr(self, "_repos_strip_widget"):
            self._repos_strip_widget.set_open(visible)
        if hasattr(self, "action_view_recent"):
            self.action_view_recent.setChecked(visible)

    def _on_git_commands_visibility_changed(self, visible: bool) -> None:
        """Handle Git Commands panel visibility change."""
        if hasattr(self, "_git_commands_strip_widget"):
            self._git_commands_strip_widget.set_open(visible)
        if hasattr(self, "action_view_git_commands"):
            self.action_view_git_commands.setChecked(visible)

    def _set_window_icon(self) -> None:
        """Set the application window icon."""
        icon_path = get_app_icon_path()

        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

    def _load_lucide_icon(self, filename: str, size: int = 24) -> QIcon:
        """Load a Lucide SVG icon with theme-appropriate colors.

        Args:
            filename: SVG filename (e.g., 'folder-open.svg')
            size: Icon size in pixels (default 24)

        Returns:
            QIcon with the loaded SVG, or empty icon if loading fails
        """
        if not HAS_SVG:
            # SVG module not available, return empty icon (fallback handled elsewhere)
            return QIcon()

        # Determine icon path (works with PyInstaller)
        icon_path = get_resource_path(f"ui/icons/{filename}")

        if not icon_path.exists():
            return QIcon()

        # Read SVG content
        svg_content = icon_path.read_text()

        # Determine stroke color based on theme
        palette = QApplication.instance().palette()
        bg_color = palette.window().color()
        is_dark = bg_color.lightness() < 127

        # Set stroke color for theme
        stroke_color = "#c9d1d9" if is_dark else "#24292f"
        svg_content = svg_content.replace('stroke="currentColor"', f'stroke="{stroke_color}"')

        # Render SVG to pixmap
        renderer = QSvgRenderer(svg_content.encode())
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()

        return QIcon(pixmap)

    def _create_status_bar(self) -> None:
        """Create status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # Status label
        self._status_label = QLabel("Ready")
        self.status_bar.addWidget(self._status_label)

        # State indicator (merge/rebase in progress) - right side
        self._state_label = QLabel("")
        self._state_label.hide()  # Initially hidden
        self.status_bar.addPermanentWidget(self._state_label)

        # Branch label (right side)
        self._branch_label = QLabel("")
        self.status_bar.addPermanentWidget(self._branch_label)

    def _restore_window_state(self) -> None:
        """Restore window size and position from settings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")

        # Restore geometry
        geometry = settings.value("window/geometry")
        if geometry:
            self.restoreGeometry(geometry)

        # Restore state
        state = settings.value("window/state")
        if state:
            self.restoreState(state)

        # Restore Git Command Panel state after window is fully shown
        # (delayed to ensure correct height calculations)
        QTimer.singleShot(100, self._restore_git_panel_state)

    def _restore_git_panel_state(self) -> None:
        """Restore dock panel states (called after window is shown)."""
        settings = QSettings("PyGitMerge", "PyGitMerge")

        # Restore Git Commands Panel state
        git_panel_visible = settings.value("view/git_commands_panel", False, type=bool)
        if git_panel_visible:
            self._git_command_panel.show()
        else:
            self._git_command_panel.hide()
        self.action_view_git_commands.setChecked(git_panel_visible)
        if hasattr(self, "_git_commands_strip_widget"):
            self._git_commands_strip_widget.set_open(git_panel_visible)

        # Restore Recent Projects Panel state
        recent_panel_visible = settings.value("view/recent_projects_panel", False, type=bool)
        if recent_panel_visible:
            self._recent_projects_panel.show()
        else:
            self._recent_projects_panel.hide()
        self.action_view_recent_projects.setChecked(recent_panel_visible)
        if hasattr(self, "_repos_strip_widget"):
            self._repos_strip_widget.set_open(recent_panel_visible)

    def _save_window_state(self) -> None:
        """Save window size and position to settings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")
        settings.setValue("window/geometry", self.saveGeometry())
        settings.setValue("window/state", self.saveState())

        # Save Git Command Panel state
        settings.setValue("view/git_commands_panel", self._git_command_panel.isVisible())

        # Save Recent Projects Panel state
        settings.setValue("view/recent_projects_panel", self._recent_projects_panel.isVisible())

    def _save_last_repository(self, repo_path: Path) -> None:
        """Save last opened repository path to settings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")
        settings.setValue("repository/last_path", str(repo_path))

    def _add_to_recent_repositories(self, repo_path: Path) -> None:
        """
        Add repository to recent list in QSettings.

        Args:
            repo_path: Path to repository to add
        """
        settings = QSettings("PyGitMerge", "PyGitMerge")
        recent = settings.value("repository/recent", [])

        if not isinstance(recent, list):
            recent = [recent] if recent else []

        repo_str = str(repo_path)

        # Remove if already exists (to avoid duplicates)
        if repo_str in recent:
            recent.remove(repo_str)

        # Add to front of list
        recent.insert(0, repo_str)

        # Limit to max_recent_repos from settings
        max_recent = settings.value("repository/max_recent_repos", 20, type=int)
        recent = recent[:max_recent]

        # Save to settings
        settings.setValue("repository/recent", recent)

    def _restore_last_repository(self) -> None:
        """Restore and open last opened repository from settings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")
        last_path = settings.value("repository/last_path")

        if last_path:
            repo_path = Path(last_path)
            if repo_path.exists():
                self._logger.info(f"Restoring last repository: {repo_path}")
                self.open_repository(repo_path)
            else:
                self._logger.warning(f"Last repository no longer exists: {repo_path}")

    def initialize_deferred(self) -> None:
        """Initialize heavy components after window is visible.

        This method should be called after show() to improve
        perceived startup performance. It opens the repository
        (if any was pending), or offers training repos on first start.
        """
        self._logger.debug("MainWindow: initializing deferred components")

        # Now open repository (was deferred from __init__)
        if self._pending_repo_path:
            self.open_repository(self._pending_repo_path)
            self._pending_repo_path = None
        else:
            self._restore_last_repository()

        # If no repo is open and this is the first start, offer training repos
        if self._git_wrapper is None and should_offer_training():
            QTimer.singleShot(300, self._offer_training_repos)

        self._logger.debug("MainWindow: deferred initialization complete")

    def _offer_training_repos(self) -> None:
        """Show the training dialog on first start."""
        mark_training_offered()

        dialog = TrainingDialog(self, first_start=True)
        if dialog.exec() == TrainingDialog.DialogCode.Accepted:
            repo_path = dialog.get_first_repo_path()
            if repo_path and repo_path.exists():
                self.open_repository(repo_path)

    def _on_create_training_repos(self) -> None:
        """Show the training dialog from the Help menu."""
        dialog = TrainingDialog(self, first_start=False)
        if dialog.exec() == TrainingDialog.DialogCode.Accepted:
            repo_path = dialog.get_first_repo_path()
            if repo_path and repo_path.exists():
                self.open_repository(repo_path)

    def _on_language_changed(self, language_code: str) -> None:
        """Handle language change by retranslating all visible UI text.

        Args:
            language_code: The new language code
        """
        self._logger.info(f"Language changed to '{language_code}', retranslating UI...")

        # Retranslate action texts
        self._action_factory.retranslate()

        # Rebuild menus (titles are set during creation)
        self._menu_builder.rebuild_menus()

        # Update toggle strip labels
        self._repos_toggle_strip.set_text(self.tr("Repositories"))
        self._git_commands_toggle_strip.set_text(self.tr("Git Commands"))

        # Update window title
        if self._repository:
            self.setWindowTitle(self.tr("PyGitMerge - {name}").format(name=self._repository.name))
        else:
            self.setWindowTitle(self.tr("PyGitMerge"))

    def closeEvent(self, event) -> None:
        """Handle window close event."""
        self._logger.debug("MainWindow: closeEvent - cleaning up background threads")

        # Stop repository loading worker if running
        if self._repo_load_worker and self._repo_load_worker.isRunning():
            self._logger.debug("Stopping repository load worker...")
            self._repo_load_worker.terminate()
            self._repo_load_worker.wait(2000)  # Wait up to 2 seconds

        # Stop lazy tree manager background worker if running
        if hasattr(self, "_files_view") and self._files_view:
            try:
                # Access the lazy manager and stop background operations
                if hasattr(self._files_view, "_lazy_manager") and self._files_view._lazy_manager:
                    self._logger.debug("Stopping lazy tree manager...")
                    self._files_view._lazy_manager.stop_background_prefetch()
            except Exception as e:
                self._logger.warning(f"Error stopping lazy tree manager: {e}")

        self._save_window_state()
        self._logger.debug("MainWindow: closeEvent complete")
        event.accept()

    # Action handlers

    def _on_open_repository(self) -> None:
        """Handle open repository action."""
        log_user_action("Open Repository Dialog")
        from pygitmerge.ui.repository_dialog import RepositoryDialog

        dialog = RepositoryDialog(self)
        if dialog.exec() == dialog.DialogCode.Accepted:
            repo_path = dialog.get_selected_path()
            if repo_path:
                log_user_action("Open Repository", {"path": str(repo_path)})
                self.open_repository(repo_path)

    def _on_clone_repository(self) -> None:
        """Handle clone repository action."""
        from pygitmerge.ui.clone_dialog import CloneDialog

        dialog = CloneDialog(self)
        dialog.clone_completed.connect(self.open_repository)
        dialog.exec()

    def _on_init_repository(self) -> None:
        """Handle initialize repository action."""
        import pygit2
        from PyQt6.QtWidgets import QFileDialog

        from pygitmerge.ui.clone_dialog import get_default_clone_parent_directory

        # Get smart default directory
        default_dir = get_default_clone_parent_directory()

        # Ask for directory
        dir_path = QFileDialog.getExistingDirectory(
            self,
            "Select Directory for New Repository",
            str(default_dir),
            QFileDialog.Option.ShowDirsOnly,
        )

        if not dir_path:
            return

        repo_path = Path(dir_path)

        # Check if already a git repository
        git_dir = repo_path / ".git"
        if git_dir.exists():
            QMessageBox.warning(
                self,
                "Already a Repository",
                f"'{repo_path}' is already a Git repository.",
            )
            # Open it anyway
            self.open_repository(repo_path)
            return

        try:
            # Initialize repository
            pygit2.init_repository(str(repo_path))
            log_user_action("Initialize Repository", {"path": str(repo_path)})

            QMessageBox.information(
                self,
                "Repository Created",
                f"Initialized empty Git repository in:\n{repo_path}",
            )

            # Open the new repository
            self.open_repository(repo_path)

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to initialize repository:\n{e}",
            )

    def _on_close_repository(self) -> None:
        """Handle close repository action."""
        self.close_repository()

    def _on_preferences(self) -> None:
        """Handle preferences action."""
        from pygitmerge.ui.settings_dialog import SettingsDialog

        dialog = SettingsDialog(self)
        dialog.exec()
        # Refresh shortcuts in case the user changed them
        self._action_factory.apply_shortcuts()

    def _on_git_settings(self, initial_page: int | None = None) -> None:
        """Open Git Configuration dialog with background loading.

        Args:
            initial_page: If given, jump directly to this page index
                          (e.g. GitSettingsDialog.PAGE_SSH = 4).
        """
        from pygitmerge.ui.git_settings_dialog import GitSettingsDialog, load_all_git_config
        from pygitmerge.utils.workers import BackgroundWorker

        # Get remote URL for SSH test host pre-fill
        remote_url = ""
        if self._git_wrapper:
            try:
                remote_url = self._git_wrapper.get_remote_url("origin") or ""
            except Exception:
                pass

        progress = QProgressDialog(self.tr("Loading Git configuration..."), None, 0, 0, self)
        progress.setWindowTitle(self.tr("Git Configuration"))
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        QApplication.processEvents()

        def _on_loaded(git_config: dict) -> None:
            progress.close()
            dialog = GitSettingsDialog(git_config, self, remote_url=remote_url)
            if initial_page is not None:
                dialog.sidebar.setCurrentRow(initial_page)
            dialog.exec()

        def _on_error(error_msg: str) -> None:
            progress.close()
            QMessageBox.warning(
                self,
                self.tr("Git Configuration"),
                self.tr("Could not load Git configuration:\n{error}").format(error=error_msg),
            )

        self._git_config_worker = BackgroundWorker(load_all_git_config)
        self._git_config_worker.finished_with_result.connect(_on_loaded)
        self._git_config_worker.error_occurred.connect(_on_error)
        self._git_config_worker.start()

    def _on_refresh_action(self) -> None:
        """Handle refresh action from toolbar/menu with progress dialog."""
        if not self._git_wrapper:
            return

        progress = QProgressDialog(self.tr("Refreshing..."), None, 0, 0, self)
        progress.setWindowTitle(self.tr("Refresh"))
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(0)
        progress.show()
        QApplication.processEvents()

        try:
            self._on_refresh()
        finally:
            progress.close()

    def _on_refresh(self) -> None:
        """Handle refresh - internal method without progress dialog."""
        if self._git_wrapper:
            self._repository = self._git_wrapper.get_repository_info()
            self._update_repository_info()
            self._load_branches()
            self._load_commits()
            self._changes_view.refresh()
            self._files_view.refresh()
            self._update_operation_menu_visibility()
            self._update_state_indicator()
            self._status_label.setText(self.tr("Refreshed"))

    def _on_quick_file_search(self) -> None:
        """Handle Ctrl+P - switch to Files tab and focus search field."""
        # Switch to Files tab (index 2)
        self._tab_widget.setCurrentIndex(2)
        # Focus the search field in files view
        self._files_view._focus_search()

    def _on_console_command_executed(self) -> None:
        """Handle console command execution with lightweight refresh.

        This is called after every git command in the console.
        Unlike _on_refresh(), this only updates the working directory status
        (staged/unstaged files) without reloading branches, tags, or commits.

        This is a performance optimization - branches/tags rarely change from
        console commands, but file status almost always does.

        The refresh is deferred to the next event loop iteration so the
        console prompt appears immediately (non-blocking).
        """
        if self._git_wrapper:
            # Defer refresh to next event loop iteration for non-blocking behavior
            QTimer.singleShot(0, self._do_console_refresh)

    def _do_console_refresh(self) -> None:
        """Perform the actual console refresh (called deferred)."""
        if self._git_wrapper:
            # Only refresh working directory status - this is what usually changes
            self._changes_view.refresh()
            # Update operation menu state (e.g., cherry-pick in progress)
            self._update_operation_menu_visibility()
            self._update_state_indicator()

    def _on_console_edit_file(self, filepath: str) -> None:
        """Handle file edit request from console."""
        dialog = EditorDialog(Path(filepath), self)
        if dialog.exec():
            # File was saved - only refresh working directory status
            # No need for full refresh (branches/tags/commits don't change)
            self._do_console_refresh()

    def _on_changes_refreshed(self) -> None:
        """Handle changes view refresh."""
        if self._git_wrapper:
            # Update status bar
            self._status_label.setText(self.tr("Changes refreshed"))

    def _on_files_refreshed(self) -> None:
        """Handle files view refresh."""
        if self._git_wrapper:
            # Update status bar
            self._status_label.setText(self.tr("Files refreshed"))

    def _on_merge_branch(self, branch_name: str) -> None:
        """
        Merge the specified branch into current branch.

        This method is called by E2E tests and delegates to the merge controller.

        Args:
            branch_name: Branch to merge into current
        """
        self._merge_rebase_controller.on_merge_branch(branch_name)

    def _on_tab_changed(self, index: int) -> None:
        """Handle tab change - reset branch selection to current branch."""
        if self._git_wrapper and hasattr(self, "_branch_view"):
            # Reset to current branch when switching tabs
            self._branch_view.select_current_branch()

    def _handle_credential_error(
        self,
        error: CredentialRequiredError,
        retry_callback,
    ) -> None:
        """
        Handle a credential error by showing the credential dialog.

        Args:
            error: The CredentialRequiredError that was raised
            retry_callback: Function to call after credentials are provided
        """
        self._status_label.setText(self.tr("Authentication required..."))

        # Show credential dialog
        result = CredentialDialog.ask_credentials(
            url=error.url,
            parent=self,
            error=error,
        )

        if result:
            username, password, should_save = result

            # Set credentials in the instance callbacks for retry
            self._remote_callbacks.set_credentials(error.url, username, password)

            # Store credentials using git credential helper if requested
            if should_save:
                self._remote_callbacks.store_credentials(error.url, username, password)

            # Retry the operation
            retry_callback()
        else:
            self._status_label.setText(self.tr("Authentication cancelled"))

    def _handle_ssh_passphrase_error(
        self,
        error: SSHPassphraseRequiredError,
        retry_callback,
    ) -> None:
        """
        Handle an SSH passphrase error by showing the passphrase dialog.

        Args:
            error: The SSHPassphraseRequiredError that was raised
            retry_callback: Function to call after passphrase is provided
        """
        self._status_label.setText(self.tr("SSH passphrase required..."))

        # Show passphrase dialog
        result = SSHPassphraseDialog.ask_passphrase(
            key_path=error.key_path,
            parent=self,
        )

        if result:
            passphrase, remember = result

            # Set passphrase in the instance callbacks for retry
            self._remote_callbacks.set_passphrase(error.key_path, passphrase)

            # Retry the operation
            retry_callback()
        else:
            self._status_label.setText(self.tr("Authentication cancelled"))

    def _update_sync_status(self) -> None:
        """Update the sync status indicator in toolbar."""
        self._git_ops_controller.update_sync_status()

    def _on_about(self) -> None:
        """Handle about action."""
        from pygitmerge import __version__

        QMessageBox.about(
            self,
            self.tr("About PyGitMerge"),
            self.tr(
                "<h2>PyGitMerge v{version}</h2>"
                "<p>Professional Git Client with Advanced Merge/Rebase</p>"
                "<p>Built with Python, PyQt6, and pygit2</p>"
                "<p>&copy; 2026 PyGitMerge Project</p>"
            ).format(version=__version__),
        )

    def _on_license_info(self) -> None:
        """Handle license information action."""
        from pygitmerge.ui.license_info_dialog import LicenseInfoDialog

        dialog = LicenseInfoDialog(self)
        dialog.exec()

    def _on_performance_dashboard(self) -> None:
        """Show performance dashboard."""
        from pygitmerge.ui.performance_dashboard import PerformanceDashboard

        dialog = PerformanceDashboard(self)
        dialog.exec()

    def _add_help_action(self, menu, title: str, topic: str) -> None:
        """Add a help action to a menu."""
        action = QAction(title, self)
        action.triggered.connect(lambda: self._show_help_topic(topic))
        menu.addAction(action)

    def _show_help_topic(self, topic: str, anchor: str = None) -> None:
        """Show a help topic in the help dialog."""
        from pygitmerge.ui.help_dialog import HelpDialog

        HelpDialog.show_topic(topic, anchor, self)

    def _on_help_index(self) -> None:
        """Show main help index."""
        log_user_action("Help - User Guide")
        from pygitmerge.ui.help_dialog import HelpDialog

        HelpDialog.show_index(self)

    def _on_help_getting_started(self) -> None:
        """Show getting started guide."""
        log_user_action("Help - Getting Started")
        self._show_help_topic("getting-started")

    def _on_help_tutorial(self) -> None:
        """Show complete tutorial."""
        log_user_action("Help - Complete Tutorial")
        self._show_help_topic("tutorial/index")

    def _on_help_shortcuts(self) -> None:
        """Show keyboard shortcuts."""
        log_user_action("Help - Keyboard Shortcuts")
        shortcuts_html = """
        <h2>Keyboard Shortcuts</h2>

        <h3>General</h3>
        <table>
        <tr><td><kbd>F1</kbd></td><td>Open Help</td></tr>
        <tr><td><kbd>Ctrl+O</kbd></td><td>Open Repository</td></tr>
        <tr><td><kbd>Ctrl+R</kbd></td><td>Refresh</td></tr>
        <tr><td><kbd>Ctrl+,</kbd></td><td>Preferences</td></tr>
        </table>

        <h3>Tabs</h3>
        <table>
        <tr><td><kbd>Ctrl+1</kbd></td><td>History Tab</td></tr>
        <tr><td><kbd>Ctrl+2</kbd></td><td>Changes Tab</td></tr>
        <tr><td><kbd>Ctrl+3</kbd></td><td>Files Tab</td></tr>
        </table>

        <h3>Changes View</h3>
        <table>
        <tr><td><kbd>Ctrl+Return</kbd></td><td>Commit staged changes</td></tr>
        <tr><td><kbd>Ctrl+Shift+S</kbd></td><td>Open Stash Manager</td></tr>
        </table>

        <h3>Merge Editor</h3>
        <table>
        <tr><td><kbd>F7</kbd></td><td>Previous conflict</td></tr>
        <tr><td><kbd>F8</kbd></td><td>Next conflict</td></tr>
        <tr><td><kbd>Alt+1</kbd></td><td>Take left (ours)</td></tr>
        <tr><td><kbd>Alt+2</kbd></td><td>Take right (theirs)</td></tr>
        <tr><td><kbd>Alt+3</kbd></td><td>Take both</td></tr>
        <tr><td><kbd>Tab</kbd></td><td>Switch between panels</td></tr>
        <tr><td><kbd>Ctrl+Z</kbd></td><td>Undo</td></tr>
        <tr><td><kbd>Ctrl+Shift+Z</kbd></td><td>Redo</td></tr>
        <tr><td><kbd>Ctrl+PageUp</kbd></td><td>Previous file (multi-file)</td></tr>
        <tr><td><kbd>Ctrl+PageDown</kbd></td><td>Next file (multi-file)</td></tr>
        </table>
        """
        QMessageBox.information(self, self.tr("Keyboard Shortcuts"), shortcuts_html)

    # Repository management

    def open_repository(self, repo_path: Path) -> None:
        """
        Open a Git repository using background thread with progress dialog.

        This method starts a background worker to load the repository data
        without blocking the GUI. A progress dialog is shown during loading.

        Args:
            repo_path: Path to repository
        """
        self._logger.info(f"Opening repository: {repo_path}")

        # Clean up any existing worker
        if self._repo_load_worker:
            # Disconnect all signals from old worker to prevent multiple triggers
            try:
                self._repo_load_worker.progress.disconnect()
                self._repo_load_worker.finished_with_result.disconnect()
                self._repo_load_worker.error_occurred.disconnect()
            except (TypeError, RuntimeError):
                # Signals already disconnected or worker deleted
                pass

            # Terminate if still running
            if self._repo_load_worker.isRunning():
                self._logger.warning("Repository load already in progress, aborting previous load")
                self._repo_load_worker.terminate()
                self._repo_load_worker.wait()

            # Mark for deletion
            self._repo_load_worker.deleteLater()
            self._repo_load_worker = None

        # Create progress dialog
        self._repo_load_progress = QProgressDialog(
            self.tr("Opening repository..."), self.tr("Cancel"), 0, 100, self
        )
        self._repo_load_progress.setWindowTitle(self.tr("Open Repository"))
        self._repo_load_progress.setWindowModality(Qt.WindowModality.WindowModal)
        self._repo_load_progress.setMinimumDuration(500)  # Show after 500ms
        self._repo_load_progress.setAutoClose(True)
        self._repo_load_progress.setAutoReset(False)
        self._repo_load_progress.canceled.connect(self._on_repository_load_canceled)

        # Create and configure worker
        self._repo_load_worker = RepositoryLoadWorker(repo_path, self)
        # Use UniqueConnection to prevent duplicate connections (defense in depth)
        self._repo_load_worker.progress.connect(
            self._on_repository_load_progress, Qt.ConnectionType.UniqueConnection
        )
        self._repo_load_worker.finished_with_result.connect(
            self._on_repository_load_finished, Qt.ConnectionType.UniqueConnection
        )
        self._repo_load_worker.error_occurred.connect(
            self._on_repository_load_error, Qt.ConnectionType.UniqueConnection
        )

        # Start loading
        self._repo_load_worker.start()

    def _on_repository_load_progress(self, message: str, percentage: int):
        """
        Handle progress updates from repository load worker.

        Args:
            message: Progress message
            percentage: Progress percentage (0-100)
        """
        if self._repo_load_progress:
            self._repo_load_progress.setLabelText(message)
            self._repo_load_progress.setValue(percentage)

    def _on_repository_load_canceled(self):
        """Handle user canceling the repository load."""
        if self._repo_load_worker and self._repo_load_worker.isRunning():
            self._logger.info("User canceled repository load")
            self._repo_load_worker.terminate()
            self._repo_load_worker.wait()

    def _on_repository_load_error(self, error_message: str):
        """
        Handle error from repository load worker.

        Args:
            error_message: Error message
        """
        self._logger.error(f"Repository load error: {error_message}")

        # Close progress dialog
        if self._repo_load_progress:
            self._repo_load_progress.close()
            self._repo_load_progress = None

        # Show error to user
        if "RepositoryNotFoundError" in error_message or "No such file" in error_message:
            QMessageBox.critical(
                self,
                self.tr("Error"),
                self.tr("No Git repository found at the specified path.\n\n{error}").format(
                    error=error_message
                ),
            )
        elif "InvalidRepositoryError" in error_message or "not a git repository" in error_message:
            QMessageBox.critical(
                self,
                self.tr("Error"),
                self.tr("Invalid Git repository.\n\n{error}").format(error=error_message),
            )
        else:
            QMessageBox.critical(
                self,
                self.tr("Error"),
                self.tr(
                    "Unexpected error opening repository:\n\n{error}\n\n"
                    "Check log files in: ~/.config/pygitmerge/logs/"
                ).format(error=error_message),
            )

    def _on_repository_load_finished(self, result: RepositoryLoadResult):
        """
        Handle successful repository load.

        Args:
            result: Repository load result containing all loaded data
        """

        self._logger.info(f"Repository load finished: {result.repo_path}")

        # Close progress dialog
        if self._repo_load_progress:
            self._repo_load_progress.close()
            self._repo_load_progress = None

        # Finalize repository load in main thread (UI updates)
        try:
            self._finalize_repository_load(result)
        except Exception as e:
            self._logger.exception(f"Error finalizing repository load: {e}")
            QMessageBox.critical(
                self,
                self.tr("Error"),
                self.tr("Error finalizing repository load:\n\n{error_type}: {error}").format(
                    error_type=type(e).__name__, error=e
                ),
            )

    def _finalize_repository_load(self, result: RepositoryLoadResult):
        """
        Finalize repository load with UI updates (runs in main thread).

        This method receives the data loaded by the background worker and
        updates the UI accordingly.

        Args:
            result: Repository load result
        """
        from pygitmerge.utils.logging_config import PerfTimer

        # Validate repository path exists
        if not self._validate_repo_path(result.repo_path):
            return

        with PerfTimer("finalize_repository_load"):
            self._set_repository_state(result)
            self._populate_views_from_result(result)
            self._finalize_repo_post_load(result.repo_path)

    def _validate_repo_path(self, repo_path: Path) -> bool:
        """
        Validate that repository path still exists.

        Args:
            repo_path: Path to validate

        Returns:
            True if path exists, False if it's a temp path that was deleted

        Raises:
            FileNotFoundError: If non-temp path no longer exists
        """
        path = Path(repo_path) if isinstance(repo_path, str) else repo_path
        if path.exists():
            return True

        self._logger.warning(f"Repository path no longer exists, skipping finalize: {path}")
        # Only silently skip if this looks like a test temp directory
        if "/tmp/" in str(path) or "tmp_" in str(path):
            return False
        # For non-temp directories, re-raise to show error to user
        raise FileNotFoundError(f"Repository path no longer exists: {path}")

    def _set_repository_state(self, result: RepositoryLoadResult) -> None:
        """
        Set instance variables from repository load result.

        Args:
            result: Repository load result
        """
        self._git_wrapper = result.git_wrapper
        self._repo_path = result.repo_path
        self._repository = result.repository_info
        self._selected_branch = result.selected_branch
        self._git_command_panel.set_repository(result.repo_path)

    def _populate_views_from_result(self, result: RepositoryLoadResult) -> None:
        """
        Populate all views with data from repository load result.

        Args:
            result: Repository load result
        """
        from pygitmerge.utils.logging_config import PerfTimer

        with PerfTimer("update_repository_info"):
            self._update_repository_info()

        with PerfTimer("set_branches_tags"):
            self._branch_view.set_branches(result.branches)
            self._branch_view.set_tags(result.tags, head_sha=result.head_sha)

        # Set commits (pre-loaded from worker)
        with PerfTimer("set_commits"):
            self._commit_view.set_head_sha(result.head_sha)
            self._commit_view.set_commits(result.recent_commits)

        self._enable_repository_actions(True)

        # Initialize changes view with pre-loaded status (no git_status call)
        with PerfTimer("init_changes_view"):
            self._changes_view.set_git_wrapper(self._git_wrapper, auto_refresh=False)
            self._changes_view._status = result.working_dir_status
            self._changes_view._update_file_lists()
            self._changes_view._update_commit_button()

        # Initialize files view (defer refresh for better UX)
        self._files_view.set_git_wrapper(self._git_wrapper)

        # Show views immediately
        self._branch_view.show()
        self._tab_widget.show()
        self._placeholder_label.hide()

    def _finalize_repo_post_load(self, repo_path: Path) -> None:
        """
        Complete post-load tasks after views are populated.

        Args:
            repo_path: Path to the loaded repository
        """
        from PyQt6.QtCore import QTimer

        from pygitmerge.utils.logging_config import PerfTimer

        # Defer file tree refresh (150ms) for better perceived load time
        def deferred_file_tree_refresh():
            with PerfTimer("init_files_view"):
                self._files_view.refresh()

        QTimer.singleShot(150, deferred_file_tree_refresh)

        # Update status
        self._update_sync_status()
        self._update_operation_menu_visibility()
        self._status_label.setText(self.tr("Opened: {path}").format(path=repo_path))
        self._logger.info(f"Successfully opened repository: {repo_path}")

        # Save and update panels
        self._save_last_repository(repo_path)
        self._add_to_recent_repositories(repo_path)
        self._recent_projects_panel.set_current_repository(repo_path, update_selection=False)
        self._recent_projects_panel.refresh()

        # Show empty repository dialog if HEAD is unborn
        if self._git_wrapper and self._git_wrapper.is_head_unborn():
            QTimer.singleShot(300, self._handle_empty_repository)
            return

        # Show onboarding tour on first run
        if should_show_onboarding():
            QTimer.singleShot(500, self._start_onboarding_tour)

    def _handle_empty_repository(self) -> None:
        """Show EmptyRepositoryDialog and initialize the repository."""
        from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

        if not self._git_wrapper or not self._repo_path:
            return

        has_remote = self._repository.has_remotes if self._repository else False

        # Detect existing git identity
        git_user_name, git_user_email = self._git_wrapper.get_user_identity()

        self._empty_repo_dialog = EmptyRepositoryDialog(
            parent=self,
            repo_path=self._repo_path,
            has_remote=has_remote,
            git_user_name=git_user_name,
            git_user_email=git_user_email,
        )

        # Use non-modal show() + signal instead of blocking exec()
        # so Qt event loop stays responsive (important for E2E tests)
        self._empty_repo_dialog.accepted.connect(self._on_empty_repository_accepted)
        self._empty_repo_dialog.show()

    def _on_empty_repository_accepted(self) -> None:
        """Handle EmptyRepositoryDialog acceptance."""
        dialog = self._empty_repo_dialog
        if not dialog or not self._git_wrapper:
            return

        branch_name = dialog.get_branch_name()
        should_commit = dialog.should_create_commit()
        commit_message = dialog.get_commit_message()
        should_push = dialog.should_push()

        try:
            # Set git identity in local repo config if it was missing
            if dialog.needs_git_identity():
                self._git_wrapper.set_user_identity(
                    dialog.get_author_name(), dialog.get_author_email()
                )

            # Set HEAD to desired branch
            self._git_wrapper.initialize_empty_repository(branch_name)

            # Create initial commit if requested
            if should_commit:
                self._git_wrapper.create_commit(commit_message, allow_empty=True)
                self._logger.info(f"Created initial commit on branch '{branch_name}'")

            # Push if requested
            if should_push and should_commit:
                try:
                    self._git_wrapper.push(branch=branch_name)
                    self._logger.info("Pushed initial commit to remote")
                except Exception as push_error:
                    self._logger.warning(f"Push failed: {push_error}")
                    QMessageBox.warning(
                        self,
                        self.tr("Push Failed"),
                        self.tr("Initial commit was created but push failed:\n\n{error}").format(
                            error=str(push_error)
                        ),
                    )

            # Refresh UI to show new state
            self._on_refresh()

        except Exception as e:
            self._logger.exception(f"Failed to initialize repository: {e}")
            QMessageBox.critical(
                self,
                self.tr("Error"),
                self.tr("Failed to initialize repository:\n\n{error}").format(error=str(e)),
            )
        finally:
            self._empty_repo_dialog = None

    def close_repository(self) -> None:
        """Close current repository and remove from recent list."""
        repo_path = self._repo_path

        self._git_wrapper = None
        self._repo_path = None
        self._repository = None

        # Clear shell widget repository
        self._git_command_panel.set_repository(None)

        # Update UI
        self._placeholder_label.setText(self.tr("No repository opened"))
        self._placeholder_label.show()
        self._branch_label.setText("")
        self._status_label.setText(self.tr("Ready"))
        self._enable_repository_actions(False)

        # Update operation menu visibility
        self._update_operation_menu_visibility()

        # Hide and clear all views
        self._branch_view.hide()
        self._branch_view.clear()
        self._commit_view.clear()
        self._changes_view.clear()
        self._files_view.clear()
        self._tab_widget.hide()

        # Close and clear graph dialog if open
        if self._graph_dialog:
            self._graph_dialog.close()
            self._graph_dialog.clear()

        self.setWindowTitle(self.tr("PyGitMerge"))

        # Remove from recent projects list
        if repo_path:
            self._recent_projects_panel.remove_repository(repo_path)

    def _start_onboarding_tour(self) -> None:
        """Start the onboarding tour for first-time users."""
        if self._onboarding_tour is not None:
            return  # Tour already running

        # Set object names for widgets so tour can find them
        self._branch_view.setObjectName("branchPanel")
        self._tab_widget.setObjectName("historyTab")  # Tab widget contains history
        self._changes_view.setObjectName("changesTab")
        self._commit_view.setObjectName("commitView")
        self._toolbar.setObjectName("mainToolBar")

        # Create tour with default steps
        self._onboarding_tour = OnboardingTour(self)
        self._onboarding_tour.tour_completed.connect(self._on_onboarding_completed)
        self._onboarding_tour.tour_skipped.connect(self._on_onboarding_completed)
        self._onboarding_tour.start()

    def _on_onboarding_completed(self) -> None:
        """Handle onboarding tour completion."""
        mark_onboarding_completed()
        self._onboarding_tour = None
        self._logger.info("Onboarding tour completed")

    def _on_start_tour(self) -> None:
        """Manually start the onboarding tour from menu."""
        if self._git_wrapper is None:
            QMessageBox.information(
                self,
                self.tr("Tour"),
                self.tr("Please open a repository first to start the tour."),
            )
            return
        self._start_onboarding_tour()

    def _get_default_branch(self) -> str | None:
        """
        Get the default branch for the current repository.

        Tries in order:
        1. Current HEAD branch
        2. 'master' branch
        3. 'main' branch
        4. None (will use HEAD)

        Returns:
            Branch name or None
        """
        if not self._git_wrapper:
            return None

        try:
            # Try current branch first
            head = self._git_wrapper.get_head()
            if head and head.name:
                return head.name

            # Get all branches to check for master/main
            branches = self._git_wrapper.list_branches()
            branch_names = {b.name for b in branches}

            # Try master, then main
            if "master" in branch_names:
                return "master"
            if "main" in branch_names:
                return "main"

            # Fall back to None (will use HEAD)
            return None
        except Exception as e:
            self._logger.warning(f"Failed to get default branch: {e}")
            return None

    def _update_repository_info(self) -> None:
        """Update repository information in UI."""
        if not self._repository:
            return

        # Update window title
        self.setWindowTitle(self.tr("PyGitMerge - {name}").format(name=self._repository.name))

        # Update branch label
        if self._repository.current_branch:
            branch_text = self.tr("Branch: {name}").format(
                name=self._repository.current_branch.name
            )
            if self._repository.current_branch.tracking_status:
                branch_text += f" {self._repository.current_branch.tracking_status}"
            self._branch_label.setText(branch_text)
        elif self._repository.head_detached:
            self._branch_label.setText(self.tr("HEAD detached"))
        else:
            self._branch_label.setText(self.tr("No branch"))

        # Update state indicator
        self._update_state_indicator()

    def _update_state_indicator(self) -> None:
        """Update the repository state indicator (merge/rebase in progress)."""
        if not self._git_wrapper:
            self._state_label.setText("")
            self._state_label.hide()
            return

        state_text = ""
        if self._git_wrapper.is_merge_in_progress():
            state_text = self.tr("MERGE IN PROGRESS")
        elif self._git_wrapper.is_rebase_in_progress():
            state_text = self.tr("REBASE IN PROGRESS")
        elif self._git_wrapper.is_cherry_pick_in_progress():
            state_text = self.tr("CHERRY-PICK IN PROGRESS")

        if state_text:
            self._state_label.setText(f"  [{state_text}]  ")
            self._state_label.setProperty("class", "state-label-error")
            self._state_label.setStyle(self._state_label.style())  # Force style refresh
            self._state_label.show()
        else:
            self._state_label.setText("")
            self._state_label.hide()

    def _enable_repository_actions(self, enabled: bool) -> None:
        """Enable/disable repository-specific actions."""
        self.action_close.setEnabled(enabled)
        self.action_refresh.setEnabled(enabled)
        self.action_view_history.setEnabled(enabled)
        self.action_view_changes.setEnabled(enabled)
        self.action_view_files.setEnabled(enabled)
        self.action_quick_file_search.setEnabled(enabled)
        self.action_toggle_branches_panel.setEnabled(enabled)
        self.action_toggle_changed_files_panel.setEnabled(enabled)
        self.action_merge.setEnabled(enabled)
        self.action_rebase.setEnabled(enabled)
        self.action_stage_all.setEnabled(enabled)
        self.action_unstage_all.setEnabled(enabled)
        self.action_commit.setEnabled(enabled)
        # Remote actions
        self.action_fetch.setEnabled(enabled)
        self.action_pull.setEnabled(enabled)
        self.action_push.setEnabled(enabled)
        self.action_manage_remotes.setEnabled(enabled)
        self.action_compare_branches.setEnabled(enabled)
        self.action_stash.setEnabled(enabled)
        # Tag actions
        self.action_create_tag.setEnabled(enabled)
        self.action_push_all_tags.setEnabled(enabled)
        # Tools actions
        self.action_compare_files.setEnabled(enabled)
        self.action_compare_directories.setEnabled(enabled)

    def _load_branches(self) -> None:
        """Load branches and tags from repository and update branch view."""
        from pygitmerge.utils.logging_config import PerfTimer

        if not self._git_wrapper:
            return

        try:
            # Load branches (local + untracked remote branches)
            with PerfTimer("list_branches") as timer:
                branches = self._git_wrapper.list_branches(local=True, remote=True)
                timer.add_detail("count", len(branches))
            self._branch_view.set_branches(branches)

            # Load tags (sorted by date, newest first). include_remote=False so
            # a refresh never does a blocking `git ls-remote` on the GUI thread —
            # that hung the UI for seconds when the remote was unreachable
            # (offline/VPN). Remote tag status is resolved on demand (BUG-U9).
            with PerfTimer("list_tags") as timer:
                tags = self._git_wrapper.list_tags(sort_by_date=True, include_remote=False)
                timer.add_detail("count", len(tags))
            # Pass HEAD SHA to highlight checked-out tag in detached state
            head_sha = None
            if self._repository and self._repository.head_detached:
                head_sha = self._git_wrapper.get_head_sha()
            self._branch_view.set_tags(tags, head_sha=head_sha)
        except Exception as e:
            self._logger.exception("Failed to load branches/tags")
            QMessageBox.warning(
                self,
                self.tr("Error"),
                self.tr("Failed to load branches:\n{error}").format(error=e),
            )

    def _load_commits(self, limit: int = 100) -> None:
        """
        Load commits from repository and update commit view.

        Args:
            limit: Maximum number of commits to load
        """
        if not self._git_wrapper:
            return

        try:
            show_all = self._commit_view.is_showing_all_branches()
            branch = self._get_branch_name()

            commits = self._fetch_commits(branch, limit, show_all)
            has_more = len(commits) == limit

            # Get unpushed commits to mark them in the view
            unpushed = self._git_wrapper.get_unpushed_commits(branch)
            self._commit_view.set_unpushed_commits(set(unpushed))

            # Set branch context and HEAD SHA
            current_ref, head_sha = self._get_current_ref_and_head_sha()
            viewing_branch = branch if branch else current_ref
            self._commit_view.set_branch_context(current_ref, viewing_branch)
            self._commit_view.set_head_sha(head_sha)
            self._commit_view.set_commits(commits, has_more=has_more)

            # Store for graph dialog
            self._graph_commits = commits
            self._graph_commits_branch = viewing_branch

            self._update_graph_dialog_if_visible(commits)

            self._logger.debug(
                f"Loaded {len(commits)} commits for branch '{branch}' "
                f"(has_more={has_more}, unpushed={len(unpushed)}, exclusive={not show_all})"
            )
        except Exception as e:
            self._logger.exception("Failed to load commits")
            QMessageBox.warning(
                self,
                self.tr("Error"),
                self.tr("Failed to load commits:\n{error}").format(error=e),
            )

    def _get_branch_name(self) -> str | None:
        """Get branch name as string from selected branch."""
        branch = self._selected_branch
        if branch and hasattr(branch, "name"):
            return branch.name
        return branch

    def _fetch_commits(self, branch: str | None, limit: int, show_all: bool) -> list:
        """
        Fetch commits from the repository.

        Args:
            branch: Branch to fetch commits for
            limit: Maximum number of commits
            show_all: If True, show all commits; if False, show exclusive commits

        Returns:
            List of commits
        """
        if show_all:
            return self._git_wrapper.list_commits(branch=branch, limit=limit)
        return self._git_wrapper.list_commits(branch=branch, limit=limit, exclusive=True)

    def _get_current_ref_and_head_sha(self) -> tuple[str | None, str | None]:
        """
        Get current reference name and HEAD SHA.

        Handles detached HEAD state by checking for tags.

        Returns:
            Tuple of (current_ref, head_sha)
        """
        head = self._git_wrapper.get_head()
        current_ref = head.name if head else None
        head_sha = self._git_wrapper.get_head_sha()

        # If HEAD is detached, check if we're on a tag
        if current_ref is None and self._repository and self._repository.head_detached:
            if head_sha:
                cached_tags = getattr(self._branch_view, "_tags", [])
                for tag in cached_tags:
                    if tag.sha == head_sha:
                        current_ref = f"tag: {tag.name}"
                        break

        return current_ref, head_sha

    def _update_graph_dialog_if_visible(self, commits: list) -> None:
        """
        Update graph dialog with commits if it's visible.

        Args:
            commits: List of commits to display
        """
        if not (self._graph_dialog and self._graph_dialog.isVisible()):
            return

        try:
            from pygitmerge.utils.gitflow_utils import format_branch_from_model

            self._graph_branch_map = {}
            branches = self._git_wrapper.list_branches(local=True, remote=False)
            self._logger.debug(
                f"Building graph branch map for {len(branches)} branches (graph dialog is open)"
            )
            for b in branches:
                sha = b.commit.sha
                if sha not in self._graph_branch_map:
                    self._graph_branch_map[sha] = []
                branch_info = format_branch_from_model(b)
                self._graph_branch_map[sha].append(branch_info)
                self._logger.debug(f"Branch {b.name}: {branch_info}")

            self._graph_dialog.set_commits(commits, self._graph_branch_map)
        except Exception as e:
            self._logger.exception(f"Failed to update graph dialog: {e}")

    def _on_load_more_commits(self) -> None:
        """Handle load more commits request."""
        if not self._git_wrapper:
            return

        try:
            # Get current number of commits
            current_count = len(self._commit_view._commits)

            # Check if we should show all branches or only selected branch exclusive
            show_all = self._commit_view.is_showing_all_branches()

            # Use selected branch if available
            branch = self._selected_branch

            # Load next batch
            limit = 100
            if show_all:
                commits = self._git_wrapper.list_commits(branch=branch, limit=current_count + limit)
            else:
                commits = self._git_wrapper.list_commits(
                    branch=branch, limit=current_count + limit, exclusive=True
                )

            # Get only the new commits
            new_commits = commits[current_count:]

            # Check if there might be more
            has_more = len(commits) == current_count + limit

            self._commit_view.append_commits(new_commits, has_more=has_more)
        except Exception as e:
            QMessageBox.warning(
                self,
                self.tr("Error"),
                self.tr("Failed to load more commits:\n{error}").format(error=e),
            )

    def _on_commit_files_requested(self, commit_sha: str) -> None:
        """
        Handle request for files in a commit.

        Args:
            commit_sha: The commit SHA to get files for
        """
        if not self._git_wrapper:
            return

        try:
            files = self._git_wrapper.get_commit_files(commit_sha)
            self._commit_view.set_commit_files(commit_sha, files)
        except Exception:
            # Silently fail - just don't show files
            self._commit_view.set_commit_files(commit_sha, [])

    def _on_show_graph(self) -> None:
        """
        Handle show graph request from commit view.

        Opens interactive graph visualization dialog with native Qt implementation
        (QGraphicsView-based, no WebEngine needed).
        """
        from pygitmerge.ui.graph_dialog import GraphDialog
        from pygitmerge.utils.gitflow_utils import format_branch_from_model

        # Create and show graph dialog
        if not hasattr(self, "_graph_dialog") or self._graph_dialog is None:
            self._graph_dialog = GraphDialog(self)
            self._graph_dialog.commit_selected.connect(self._on_graph_commit_selected)
            self._graph_dialog.commit_double_clicked.connect(self._on_graph_commit_double_clicked)
            self._graph_dialog.commit_right_clicked.connect(self._on_graph_commit_right_clicked)

        # Get ALL commits (full history), independent of commit view filter
        # Graph should always show complete history, not filtered by "Branch Only" mode
        try:
            commits = self._git_wrapper.list_commits(branch=None, limit=1000)
        except Exception as e:
            self._logger.error(f"Failed to load commits for graph: {e}")
            commits = []

        # Build branch map (mapping from commit SHA to branch info list)
        self._graph_branch_map = {}
        try:
            branches = self._git_wrapper.list_branches(local=True, remote=False)
            for branch in branches:
                sha = branch.commit.sha
                if sha not in self._graph_branch_map:
                    self._graph_branch_map[sha] = []
                branch_info = format_branch_from_model(branch)
                self._graph_branch_map[sha].append(branch_info)
        except Exception as e:
            self._logger.warning(f"Failed to build branch map for graph: {e}")
            self._graph_branch_map = {}

        # Set commits and branch info
        self._graph_dialog.set_commits(commits, self._graph_branch_map)
        self._graph_dialog.show()
        self._graph_dialog.raise_()
        self._graph_dialog.activateWindow()

    def _on_graph_commit_selected(self, commit_sha: str) -> None:
        """
        Handle commit selection in the graph webview.

        Synchronizes selection with the History tab and loads commit files.

        Args:
            commit_sha: The SHA of the selected commit
        """
        self._logger.debug(f"Graph commit selected: {commit_sha}")

        # Sync selection with the History tab
        self._commit_view.select_commit(commit_sha)

        # Load commit files (reuse existing handler)
        self._on_commit_files_requested(commit_sha)

    def _on_graph_commit_double_clicked(self, commit_sha: str) -> None:
        """
        Handle double-click on a commit in the graph webview.

        Opens a CommitDetailsDialog showing commit metadata and changed files.

        Args:
            commit_sha: The SHA of the double-clicked commit
        """
        if not self._git_wrapper:
            return

        self._logger.debug(f"Graph commit double-clicked: {commit_sha}")

        try:
            # Get commit details
            commit = self._git_wrapper.get_commit(commit_sha)
            if not commit:
                from PyQt6.QtWidgets import QMessageBox

                QMessageBox.warning(
                    self,
                    self.tr("Error"),
                    self.tr("Commit {sha} not found").format(sha=commit_sha[:7]),
                )
                return

            # Get changed files
            files = self._git_wrapper.get_commit_files(commit_sha)

            # Open CommitDetailsDialog
            from pygitmerge.ui.commit_details_dialog import CommitDetailsDialog

            dialog = CommitDetailsDialog(commit, files, self._graph_dialog)

            # Connect signals to handle file viewing/comparing
            dialog.view_file_requested.connect(self._view_compare_controller.on_view_commit_file)
            dialog.compare_file_requested.connect(
                self._view_compare_controller.on_compare_commit_file
            )

            dialog.exec()
        except Exception as e:
            self._logger.exception(f"Failed to show commit details for {commit_sha[:7]}")
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                self.tr("Error"),
                self.tr("Failed to load commit details:\n{error}").format(error=e),
            )

    def _on_graph_commit_right_clicked(self, commit_sha: str) -> None:
        """
        Handle right-click on a commit in the graph webview.

        Shows a context menu with common git operations.

        Args:
            commit_sha: The SHA of the right-clicked commit
        """
        if not self._git_wrapper:
            return

        self._logger.debug(f"Graph commit right-clicked: {commit_sha}")

        from PyQt6.QtGui import QCursor
        from PyQt6.QtWidgets import QMenu

        # Create context menu
        menu = QMenu(self)

        # View Commit Details
        view_action = menu.addAction(self.tr("View Commit Details..."))
        view_action.triggered.connect(lambda: self._on_graph_commit_double_clicked(commit_sha))

        menu.addSeparator()

        # Cherry-Pick
        cherry_pick_action = menu.addAction(self.tr("Cherry-Pick This Commit"))
        cherry_pick_action.setToolTip(self.tr("Apply this commit to current branch"))
        cherry_pick_action.triggered.connect(lambda: self._cherry_pick_commit(commit_sha))

        # Revert
        revert_action = menu.addAction(self.tr("Revert This Commit"))
        revert_action.setToolTip(self.tr("Create a new commit that undoes this commit"))
        revert_action.triggered.connect(lambda: self._revert_commit(commit_sha))

        menu.addSeparator()

        # Create Branch
        create_branch_action = menu.addAction(self.tr("Create Branch Here..."))
        create_branch_action.setToolTip(self.tr("Create a new branch pointing to this commit"))
        create_branch_action.triggered.connect(lambda: self._create_branch_at_commit(commit_sha))

        # Create Tag
        create_tag_action = menu.addAction(self.tr("Create Tag Here..."))
        create_tag_action.setToolTip(self.tr("Create a new tag pointing to this commit"))
        create_tag_action.triggered.connect(lambda: self._create_tag_at_commit(commit_sha))

        menu.addSeparator()

        # Checkout Commit (Detached HEAD)
        checkout_action = menu.addAction(self.tr("Checkout This Commit (Detached HEAD)..."))
        checkout_action.setToolTip(self.tr("Checkout this commit in detached HEAD state"))
        checkout_action.triggered.connect(lambda: self._checkout_commit(commit_sha))

        menu.addSeparator()

        # Compare with HEAD
        compare_action = menu.addAction(self.tr("Compare with HEAD..."))
        compare_action.setToolTip(self.tr("Show differences between this commit and current HEAD"))
        compare_action.triggered.connect(lambda: self._compare_commit_with_head(commit_sha))

        # Reset to Here
        reset_action = menu.addAction(self.tr("Reset to Here..."))
        reset_action.setToolTip(self.tr("Move current branch to this commit"))
        reset_action.triggered.connect(lambda: self._reset_to_commit(commit_sha))

        # Copy SHA
        menu.addSeparator()
        copy_sha_action = menu.addAction(self.tr("Copy SHA ({sha})").format(sha=commit_sha[:7]))
        copy_sha_action.setToolTip(self.tr("Copy full commit SHA to clipboard"))
        copy_sha_action.triggered.connect(lambda: self._copy_to_clipboard(commit_sha))

        # Show menu at cursor position
        menu.exec(QCursor.pos())

    def _copy_to_clipboard(self, text: str) -> None:
        """Copy text to clipboard."""
        from PyQt6.QtWidgets import QApplication

        QApplication.clipboard().setText(text)
        self._status_label.setText(self.tr("Copied to clipboard: {text}...").format(text=text[:20]))

    def _checkout_commit(self, commit_sha: str) -> None:
        """Checkout a specific commit (detached HEAD)."""
        from PyQt6.QtWidgets import QMessageBox

        reply = QMessageBox.question(
            self,
            self.tr("Checkout Commit"),
            self.tr(
                "Checkout commit {sha} in detached HEAD state?\n\n"
                "This will put you in 'detached HEAD' state. You can look around, "
                "make experimental changes and commit them, but any commits you make "
                "in this state will be lost when you switch to another branch."
            ).format(sha=commit_sha[:7]),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self._git_wrapper.checkout_commit(commit_sha)
                self._status_label.setText(
                    self.tr("Checked out commit {sha} (detached HEAD)").format(sha=commit_sha[:7])
                )
                self._load_branches()
                self._load_commits()
            except Exception as e:
                self._logger.exception(f"Failed to checkout commit {commit_sha[:7]}")
                QMessageBox.critical(
                    self,
                    self.tr("Checkout Failed"),
                    self.tr("Failed to checkout commit:\n{error}").format(error=e),
                )

    def _compare_commit_with_head(self, commit_sha: str) -> None:
        """Compare a commit with the current HEAD."""
        from pygitmerge.ui.commit_compare_dialog import CommitCompareDialog

        try:
            head = self._git_wrapper.get_head()
            if not head:
                from PyQt6.QtWidgets import QMessageBox

                QMessageBox.warning(
                    self,
                    self.tr("Error"),
                    self.tr("No HEAD reference found"),
                )
                return

            # Get HEAD commit SHA
            head_sha = head.commit_sha

            # Don't compare if same commit
            if commit_sha == head_sha:
                from PyQt6.QtWidgets import QMessageBox

                QMessageBox.information(
                    self,
                    self.tr("Same Commit"),
                    self.tr("The selected commit is the current HEAD."),
                )
                return

            # Open compare dialog
            dialog = CommitCompareDialog(
                self._git_wrapper,
                commit_sha,  # Base (older)
                head_sha,  # Compare (HEAD)
                parent=self,
            )
            dialog.setWindowTitle(self.tr("Compare {sha} with HEAD").format(sha=commit_sha[:7]))
            dialog.view_file_diff_requested.connect(self._on_compare_file_diff_requested)
            dialog.exec()
        except Exception as e:
            self._logger.exception(f"Failed to compare commit {commit_sha[:7]} with HEAD")
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.critical(
                self,
                self.tr("Compare Failed"),
                self.tr("Failed to compare commit:\n{error}").format(error=e),
            )

    def _on_compare_file_diff_requested(self, path: str, sha1: str, sha2: str) -> None:
        """Handle request to view file diff from compare dialog."""
        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog

        try:
            # Get file content at both commits
            content1 = self._git_wrapper.get_file_content_at_commit(path, sha1)
            content2 = self._git_wrapper.get_file_content_at_commit(path, sha2)

            dialog = UnifiedDiffDialog(
                left_content=content1 or "",
                right_content=content2 or "",
                left_label=f"{path} @ {sha1[:7]}",
                right_label=f"{path} @ {sha2[:7]}",
                file_path=path,
                parent=self,
            )
            dialog.exec()
        except Exception as e:
            self._logger.exception(f"Failed to get file diff for {path}")
            from PyQt6.QtWidgets import QMessageBox

            QMessageBox.critical(
                self,
                self.tr("Error"),
                self.tr("Failed to load file diff:\n{error}").format(error=e),
            )

    def _reset_to_commit(self, commit_sha: str) -> None:
        """Reset current branch to specified commit."""
        from PyQt6.QtWidgets import (
            QDialog,
            QGroupBox,
            QMessageBox,
            QPushButton,
            QRadioButton,
        )

        # Check if there are uncommitted changes
        status = self._git_wrapper.get_working_directory_status()
        has_changes = status.has_changes

        # Create reset mode dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("Reset to Commit"))
        dialog.setMinimumWidth(400)

        layout = QVBoxLayout(dialog)

        # Info label
        info_label = QLabel(
            self.tr("Reset current branch to commit {sha}?").format(sha=commit_sha[:7])
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # Reset mode options
        mode_group = QGroupBox(self.tr("Reset Mode"))
        mode_layout = QVBoxLayout(mode_group)

        soft_radio = QRadioButton(self.tr("Soft - Keep all changes staged"))
        soft_radio.setToolTip(
            self.tr("Moves HEAD to the commit but keeps all changes staged for commit.")
        )
        mode_layout.addWidget(soft_radio)

        mixed_radio = QRadioButton(self.tr("Mixed - Keep changes unstaged (default)"))
        mixed_radio.setToolTip(
            self.tr("Moves HEAD and unstages changes, but keeps them in working directory.")
        )
        mixed_radio.setChecked(True)
        mode_layout.addWidget(mixed_radio)

        hard_radio = QRadioButton(self.tr("Hard - Discard all changes (DANGEROUS)"))
        hard_radio.setToolTip(self.tr("Moves HEAD and discards ALL changes. Cannot be undone!"))
        hard_radio.setProperty("class", "section-header-critical")
        mode_layout.addWidget(hard_radio)

        layout.addWidget(mode_group)

        # Warning for uncommitted changes
        if has_changes:
            warning_label = QLabel(self.tr("⚠️ Warning: You have uncommitted changes!"))
            warning_label.setProperty("class", "section-header-warning")
            layout.addWidget(warning_label)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_btn = QPushButton(self.tr("Cancel"))
        cancel_btn.clicked.connect(dialog.reject)
        button_layout.addWidget(cancel_btn)

        reset_btn = QPushButton(self.tr("Reset"))
        reset_btn.clicked.connect(dialog.accept)
        button_layout.addWidget(reset_btn)

        layout.addLayout(button_layout)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        # Determine mode
        if soft_radio.isChecked():
            mode = "soft"
        elif hard_radio.isChecked():
            mode = "hard"
            # Extra confirmation for hard reset
            reply = QMessageBox.warning(
                self,
                self.tr("Confirm Hard Reset"),
                self.tr(
                    "Hard reset will PERMANENTLY DISCARD all uncommitted changes!\n\n"
                    "This cannot be undone. Are you sure?"
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        else:
            mode = "mixed"

        try:
            self._git_wrapper.reset_to_commit(commit_sha, mode=mode)
            self._status_label.setText(
                self.tr("Reset to {sha} ({mode})").format(sha=commit_sha[:7], mode=mode)
            )
            self._load_branches()
            self._load_commits()
            self._refresh_changes_view()
        except Exception as e:
            self._logger.exception(f"Failed to reset to commit {commit_sha[:7]}")
            QMessageBox.critical(
                self,
                self.tr("Reset Failed"),
                self.tr("Failed to reset:\n{error}").format(error=e),
            )

    def _cherry_pick_commit(self, commit_sha: str) -> None:
        """Cherry-pick a commit to current branch."""
        from PyQt6.QtWidgets import QMessageBox

        try:
            current_branch = self._git_wrapper.get_head()
            if not current_branch or not current_branch.name:
                QMessageBox.warning(
                    self,
                    self.tr("Error"),
                    self.tr("Cannot cherry-pick while in detached HEAD state"),
                )
                return

            reply = QMessageBox.question(
                self,
                self.tr("Cherry-Pick Commit"),
                self.tr("Cherry-pick commit {sha} to current branch '{branch}'?").format(
                    sha=commit_sha[:7], branch=current_branch.name
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )

            if reply == QMessageBox.StandardButton.Yes:
                self._git_wrapper.cherry_pick(commit_sha)
                self._status_label.setText(
                    self.tr("Cherry-picked commit {sha}").format(sha=commit_sha[:7])
                )
                self._load_commits()
                self._changes_view.refresh()
        except Exception as e:
            self._logger.exception(f"Failed to cherry-pick commit {commit_sha[:7]}")
            QMessageBox.critical(
                self,
                self.tr("Cherry-Pick Failed"),
                self.tr("Failed to cherry-pick:\n{error}").format(error=e),
            )

    def _revert_commit(self, commit_sha: str) -> None:
        """Revert a commit (create inverse commit)."""
        from PyQt6.QtWidgets import QMessageBox

        try:
            reply = QMessageBox.question(
                self,
                self.tr("Revert Commit"),
                self.tr("Create a new commit that reverts changes from {sha}?").format(
                    sha=commit_sha[:7]
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )

            if reply == QMessageBox.StandardButton.Yes:
                self._git_wrapper.revert_commit(commit_sha)
                self._status_label.setText(
                    self.tr("Reverted commit {sha}").format(sha=commit_sha[:7])
                )
                self._load_commits()
                self._changes_view.refresh()
        except Exception as e:
            self._logger.exception(f"Failed to revert commit {commit_sha[:7]}")
            QMessageBox.critical(
                self,
                self.tr("Revert Failed"),
                self.tr("Failed to revert commit:\n{error}").format(error=e),
            )

    def _create_branch_at_commit(self, commit_sha: str) -> None:
        """Create a new branch at a specific commit."""
        from PyQt6.QtWidgets import QInputDialog, QMessageBox

        branch_name, ok = QInputDialog.getText(
            self,
            self.tr("Create Branch"),
            self.tr("Enter name for new branch at commit {sha}:").format(sha=commit_sha[:7]),
            text="new-branch",
        )

        if ok and branch_name:
            try:
                self._git_wrapper.create_branch(branch_name, commit_sha)
                self._status_label.setText(
                    self.tr("Created branch '{name}' at {sha}").format(
                        name=branch_name, sha=commit_sha[:7]
                    )
                )
                self._load_branches()
            except Exception as e:
                self._logger.exception(f"Failed to create branch at {commit_sha[:7]}")
                QMessageBox.critical(
                    self,
                    self.tr("Create Branch Failed"),
                    self.tr("Failed to create branch:\n{error}").format(error=e),
                )

    def _create_tag_at_commit(self, commit_sha: str) -> None:
        """Create a new tag at a specific commit."""
        from PyQt6.QtWidgets import QInputDialog, QMessageBox

        tag_name, ok = QInputDialog.getText(
            self,
            self.tr("Create Tag"),
            self.tr("Enter name for new tag at commit {sha}:").format(sha=commit_sha[:7]),
            text="v1.0.0",
        )

        if ok and tag_name:
            try:
                self._git_wrapper.create_tag(tag_name, commit_sha)
                self._status_label.setText(
                    self.tr("Created tag '{name}' at {sha}").format(
                        name=tag_name, sha=commit_sha[:7]
                    )
                )
                # Tags don't need UI refresh, but we can reload commits to show the tag
                self._load_commits()
            except Exception as e:
                self._logger.exception(f"Failed to create tag at {commit_sha[:7]}")
                QMessageBox.critical(
                    self,
                    self.tr("Create Tag Failed"),
                    self.tr("Failed to create tag:\n{error}").format(error=e),
                )

    def _update_operation_menu_visibility(self) -> None:
        """
        Update Git operation menu items state based on current repository state.

        Enables/disables menu items based on:
        - Repository state (normal, merging, rebasing, cherry-picking, detached HEAD)
        - Conflicts status (resolved vs unresolved)
        - Staged changes availability
        """
        if not self._git_wrapper:
            self._disable_all_operation_actions()
            return

        state = self._get_operation_state()
        self._update_merge_menu_state(state)
        self._update_rebase_menu_state(state)
        self._update_cherry_pick_menu_state(state)

    def _disable_all_operation_actions(self) -> None:
        """Disable all operation-related menu actions when no repository is open."""
        self.action_merge.setEnabled(False)
        self.action_continue_merge.setEnabled(False)
        self.action_abort_merge.setEnabled(False)

        self.action_rebase.setEnabled(False)
        self.action_rebase_interactive.setEnabled(False)
        self.action_continue_rebase.setEnabled(False)
        self.action_rebase_skip.setEnabled(False)
        self.action_abort_rebase.setEnabled(False)

        self.action_cherry_pick.setEnabled(False)
        self.action_cherry_pick_continue.setEnabled(False)
        self.action_cherry_pick_abort.setEnabled(False)

    def _get_operation_state(self) -> dict:
        """
        Get current repository operation state for menu updates.

        Returns:
            Dict with keys: is_merging, is_rebasing, is_cherry_picking,
            is_detached, has_conflicts, has_staged, has_other_branches
        """
        state = {
            "is_merging": self._git_wrapper.is_merge_in_progress(),
            "is_rebasing": self._git_wrapper.is_rebase_in_progress(),
            "is_cherry_picking": self._git_wrapper.is_cherry_pick_in_progress(),
            "is_detached": self._git_wrapper.is_head_detached(),
            "has_conflicts": len(self._git_wrapper.get_conflicted_files()) > 0,
            "has_staged": False,
            "has_other_branches": False,
        }

        try:
            status = self._git_wrapper.get_working_directory_status(use_cache=True)
            state["has_staged"] = status.can_commit
        except Exception:
            pass

        try:
            branches = self._git_wrapper.list_branches(local=True, remote=False)
            state["has_other_branches"] = len(branches) > 1
        except Exception:
            pass

        return state

    def _update_merge_menu_state(self, state: dict) -> None:
        """Update merge menu actions based on operation state."""
        is_normal = (
            not state["is_merging"] and not state["is_rebasing"] and not state["is_cherry_picking"]
        )

        # Can start merge if: NORMAL state, not detached, has other branches
        self.action_merge.setEnabled(
            is_normal and not state["is_detached"] and state["has_other_branches"]
        )

        # Can continue merge if: MERGING (opens MergeResolutionWindow)
        self.action_continue_merge.setEnabled(state["is_merging"])

        # Can abort merge if: MERGING
        self.action_abort_merge.setEnabled(state["is_merging"])

    def _update_rebase_menu_state(self, state: dict) -> None:
        """Update rebase menu actions based on operation state."""
        is_normal = (
            not state["is_merging"] and not state["is_rebasing"] and not state["is_cherry_picking"]
        )

        # Can start rebase if: NORMAL state, not detached, has other branches
        self.action_rebase.setEnabled(
            is_normal and not state["is_detached"] and state["has_other_branches"]
        )

        # Can start interactive rebase if: NORMAL state, not detached
        self.action_rebase_interactive.setEnabled(is_normal and not state["is_detached"])

        # Can continue rebase if: REBASING, all conflicts resolved
        self.action_continue_rebase.setEnabled(state["is_rebasing"] and not state["has_conflicts"])

        # Can skip commit if: REBASING
        self.action_rebase_skip.setEnabled(state["is_rebasing"])

        # Can abort rebase if: REBASING
        self.action_abort_rebase.setEnabled(state["is_rebasing"])

    def _update_cherry_pick_menu_state(self, state: dict) -> None:
        """Update cherry-pick menu actions based on operation state."""
        is_normal = (
            not state["is_merging"] and not state["is_rebasing"] and not state["is_cherry_picking"]
        )

        # Can start cherry-pick if: NORMAL state, not detached
        self.action_cherry_pick.setEnabled(is_normal and not state["is_detached"])

        # Can continue cherry-pick if: CHERRY_PICKING, all conflicts resolved
        self.action_cherry_pick_continue.setEnabled(
            state["is_cherry_picking"] and not state["has_conflicts"]
        )

        # Can abort cherry-pick if: CHERRY_PICKING
        self.action_cherry_pick_abort.setEnabled(state["is_cherry_picking"])

    # Recent Projects Panel handlers

    def _on_toggle_recent_projects(self, checked: bool = None) -> None:
        """Handle toggle Recent Projects panel action from menu."""
        self._toggle_repos_panel()

    def _on_toggle_branches_panel(self, checked: bool = None) -> None:
        """Handle toggle Branches panel action from menu."""
        self._toggle_branches_panel()

    def _on_toggle_changed_files_panel(self, checked: bool = None) -> None:
        """Handle toggle Changed Files panel action from menu."""
        self._toggle_changed_files_panel()

    def _on_main_splitter_panel_changed(self, panel_index: int) -> None:
        """Handle main splitter panel collapse/expand to update menu actions.

        Args:
            panel_index: Index of the panel that changed (0 = branches)
        """
        if panel_index == 0:  # Branches panel
            is_visible = not self._main_splitter.is_panel_collapsed(0)
            self.action_toggle_branches_panel.setChecked(is_visible)

    def _on_commit_view_splitter_panel_changed(self, panel_index: int) -> None:
        """Handle commit view splitter panel collapse/expand to update menu actions.

        Args:
            panel_index: Index of the panel that changed (1 = changed files)
        """
        if panel_index == 1:  # Changed files panel
            is_visible = not self._commit_view._main_splitter.is_panel_collapsed(1)
            self.action_toggle_changed_files_panel.setChecked(is_visible)

    # Git Command Panel handlers

    def _on_toggle_git_commands(self, checked: bool = None) -> None:
        """Handle toggle Git command panel action from menu."""
        self._toggle_git_commands_panel()

    @staticmethod
    def _humanize_sha(value: str) -> str:
        """Verkürzt SHA-Hashes auf 7 Zeichen (Git-Standard)."""
        # SHA-1 Pattern: 40 Hex-Zeichen
        if len(value) == 40 and all(c in "0123456789abcdef" for c in value.lower()):
            return value[:7]
        return value

    @staticmethod
    def _simplify_refspec(refspec: str) -> str:
        """Vereinfacht Git-Refspecs."""
        if refspec.startswith("refs/heads/"):
            return refspec[11:]  # Remove "refs/heads/"
        if refspec.startswith("refs/remotes/"):
            return refspec[13:]  # Remove "refs/remotes/"
        return refspec

    def _on_git_command_executed(
        self,
        command: str,
        args: dict,
        duration_ms: float,
        success: bool,
        backend: str = "pygit2",
        stdout: str = "",
        stderr: str = "",
        source: str = "user",
    ) -> None:
        """Handle Git command execution event with stdout/stderr and source support."""
        from pygitmerge.ui.git_command_explainer import format_operation_to_cli_args
        from pygitmerge.ui.git_command_panel import CommandData

        # Convert args dict to proper CLI argument list
        args_list = format_operation_to_cli_args(command, args)

        # Humanize SHAs and Refspecs in the resulting args
        args_list = [self._simplify_refspec(self._humanize_sha(arg)) for arg in args_list]

        data = CommandData(
            command=command,
            args=args_list if args_list else None,
            duration_ms=duration_ms,
            success=success,
            backend=backend,
            stdout=stdout,
            stderr=stderr,
            source=source,
        )
        self._git_command_panel.add_command(data)
