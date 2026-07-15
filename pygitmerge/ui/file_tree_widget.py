# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""File tree widget for displaying repository files."""

import logging
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QInputDialog,
    QMessageBox,
    QTreeWidget,
    QTreeWidgetItem,
)

from pygitmerge.models.changes import FileChange, FileStatus, WorkingDirectoryStatus
from pygitmerge.ui.file_tree_context_menu import FileTreeContextMenuBuilder
from pygitmerge.ui.lazy_tree_manager import LazyFileTreeManager, LazyTreeNode

logger = logging.getLogger(__name__)


class FileTreeWidget(QTreeWidget):
    """
    Tree widget for displaying repository files.

    Shows all files in a hierarchical directory structure with status indicators.

    Signals:
        file_selected(Path, bool): Emitted when a file is selected
        file_double_clicked(Path, bool): Emitted when a file is double-clicked
        compare_with_head_requested(Path): Emitted when user wants to compare with HEAD
        compare_with_version_requested(Path): Emitted when user wants to compare with branch/commit
    """

    file_selected = pyqtSignal(Path, bool)  # file_path, is_changed
    file_double_clicked = pyqtSignal(Path, bool)  # file_path, is_changed
    folder_selected = pyqtSignal(Path)  # folder_path - emitted when a folder is clicked
    compare_with_head_requested = pyqtSignal(Path)  # file_path
    compare_with_version_requested = pyqtSignal(Path)  # file_path - opens version selector
    compare_with_file_requested = pyqtSignal(Path)  # file_path - opens file compare dialog
    compare_two_files_requested = pyqtSignal(
        Path, Path
    )  # left_path, right_path - compare 2 selected files
    merge_with_file_requested = pyqtSignal(Path)  # file_path - opens file merge dialog
    merge_two_files_requested = pyqtSignal(
        Path, Path
    )  # left_path, right_path - merge 2 selected files
    view_file_comparison_requested = pyqtSignal(Path, str)  # path, status (M/A/D/R)
    file_created = pyqtSignal(Path)  # emitted when a new file is created
    folder_created = pyqtSignal(Path)  # emitted when a new folder is created
    stash_file_requested = pyqtSignal(Path)  # emitted when user wants to stash a file
    open_in_editor_requested = pyqtSignal(Path)  # emitted when user wants to open file in editor
    discard_changes_requested = pyqtSignal(object)  # FileChange - discard changes for a file
    discard_changes_bulk_requested = pyqtSignal(list)  # list[FileChange] - no per-file confirmation
    delete_file_requested = pyqtSignal(Path)  # emitted when user wants to delete a file
    rename_file_requested = pyqtSignal(Path)  # emitted when user wants to rename a file
    reveal_in_file_manager_requested = pyqtSignal(Path)  # emitted to open containing folder
    view_file_history_requested = pyqtSignal(Path)  # emitted when user wants to view file history
    files_dropped = pyqtSignal(list, object)  # list[Path] source_paths, Path target_dir

    # File type icons (Unicode emojis)
    ICONS = {
        ".py": "🐍",
        ".js": "📜",
        ".ts": "📘",
        ".jsx": "⚛️",
        ".tsx": "⚛️",
        ".md": "📝",
        ".txt": "📄",
        ".json": "📋",
        ".yaml": "⚙️",
        ".yml": "⚙️",
        ".toml": "⚙️",
        ".xml": "📋",
        ".html": "🌐",
        ".css": "🎨",
        ".rs": "🦀",
        ".go": "🐹",
        ".java": "☕",
        ".cpp": "⚡",
        ".c": "⚡",
        ".h": "⚡",
        ".sh": "💻",
        ".bat": "💻",
        ".gitignore": "🚫",
        ".env": "🔐",
        # Default
        "default": "📄",
    }

    # Status symbols
    STATUS_SYMBOLS = {
        FileStatus.MODIFIED: " [M]",
        FileStatus.ADDED: " [A]",
        FileStatus.DELETED: " [D]",
        FileStatus.UNTRACKED: " [U]",
        FileStatus.RENAMED: " [R]",
    }

    # Status colors (for visual highlighting)
    STATUS_COLORS = {
        FileStatus.MODIFIED: QColor("#e65100"),  # Orange for modified
        FileStatus.ADDED: QColor("#2e7d32"),  # Green for added
        FileStatus.DELETED: QColor("#c62828"),  # Red for deleted
        FileStatus.UNTRACKED: QColor("#1565c0"),  # Blue for untracked
        FileStatus.RENAMED: QColor("#6a1b9a"),  # Purple for renamed
    }

    def __init__(self, parent=None):
        """Initialize file tree widget."""
        super().__init__(parent)

        self.setHeaderLabel(self.tr("Files"))
        self.setColumnCount(1)
        self.setAlternatingRowColors(True)
        self.setSortingEnabled(False)

        # Enable multi-selection
        self.setSelectionMode(QTreeWidget.SelectionMode.ExtendedSelection)

        # Connect signals
        self.itemClicked.connect(self._on_item_clicked)
        self.itemDoubleClicked.connect(self._on_item_double_clicked)

        # Enable context menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._on_context_menu)

        # Store file change map (full FileChange objects for status display)
        self._change_map: dict[Path, FileChange] = {}
        # Store repository root for file creation
        self._repo_root: Path | None = None

        # Lazy loading support
        self._lazy_manager: LazyFileTreeManager | None = None
        self._path_to_item: dict[Path, QTreeWidgetItem] = {}
        self._loading_paths: set[Path] = set()  # Paths currently being loaded
        self._use_lazy_loading: bool = True  # Enable lazy loading by default
        self._background_walk_complete: bool = False  # Track if background prefetch is done

        # Connect expand signal for lazy loading
        self.itemExpanded.connect(self._on_item_expanded)

        # Search filter function (used by FileTreeView)
        self._search_filter: callable | None = None

        # Apply custom styling for expand/collapse indicators
        self._apply_tree_styling()

        # Context menu builder
        self._context_menu_builder = FileTreeContextMenuBuilder(self)

        # Drop handler for external file drag-and-drop
        from pygitmerge.ui.file_tree_drop_handler import FileTreeDropHandler

        self._drop_handler = FileTreeDropHandler(self)
        self._drop_handler.setup()
        self._drop_handler.files_dropped.connect(self.files_dropped.emit)

    def set_repo_root(self, repo_root: Path):
        """Set the repository root path for file operations."""
        self._repo_root = repo_root

    def set_lazy_manager(self, manager: LazyFileTreeManager | None):
        """Set the lazy loading manager.

        Args:
            manager: LazyFileTreeManager instance or None to disable lazy loading.
        """
        # Disconnect old manager if exists
        if self._lazy_manager:
            try:
                self._lazy_manager.background_complete.disconnect(self._on_background_walk_complete)
            except Exception:
                pass

        self._lazy_manager = manager
        self._use_lazy_loading = manager is not None
        self._background_walk_complete = False  # Reset when new manager is set

        # Connect to background complete signal
        if self._lazy_manager:
            self._lazy_manager.background_complete.connect(self._on_background_walk_complete)

    def set_use_lazy_loading(self, enabled: bool):
        """Enable or disable lazy loading."""
        self._use_lazy_loading = enabled

    def set_search_filter(self, filter_func: "callable | None"):
        """Set a filter function for file visibility.

        Args:
            filter_func: A callable that takes a Path and returns True if
                         the file should be shown. None to clear the filter.
        """
        self._search_filter = filter_func

    def _save_tree_state(self) -> tuple[Path | None, set[Path]]:
        """
        Save current selection and expanded state.

        Returns:
            Tuple of (selected_file_path, set of expanded directory paths)
        """
        # Save selected item
        selected_path = None
        selected_items = self.selectedItems()
        if selected_items:
            selected_item = selected_items[0]
            selected_path = selected_item.data(0, Qt.ItemDataRole.UserRole)

        # Save expanded directories
        expanded_paths: set[Path] = set()

        def collect_expanded(item: QTreeWidgetItem, current_path: Path = Path()):
            """Recursively collect expanded directories."""
            if item.isExpanded():
                item_path = item.data(0, Qt.ItemDataRole.UserRole)
                if item_path:
                    expanded_paths.add(item_path)

            for i in range(item.childCount()):
                child = item.child(i)
                collect_expanded(child)

        # Collect from all top-level items
        for i in range(self.topLevelItemCount()):
            collect_expanded(self.topLevelItem(i))

        return selected_path, expanded_paths

    def _restore_tree_state(self, selected_path: Path | None, expanded_paths: set[Path]) -> bool:
        """
        Restore selection and expanded state.

        Args:
            selected_path: Path to select (or None)
            expanded_paths: Set of directory paths to expand

        Returns:
            True if selection was restored, False otherwise
        """
        selection_restored = False

        def find_and_restore(item: QTreeWidgetItem):
            """Recursively find and restore item states."""
            nonlocal selection_restored

            item_path = item.data(0, Qt.ItemDataRole.UserRole)
            if not item_path:
                return

            # Restore expanded state
            if item_path in expanded_paths:
                item.setExpanded(True)

            # Restore selection
            if selected_path and item_path == selected_path:
                self.setCurrentItem(item)
                self.scrollToItem(item)
                selection_restored = True

            # Recurse to children
            for i in range(item.childCount()):
                find_and_restore(item.child(i))

        # Process all top-level items
        for i in range(self.topLevelItemCount()):
            find_and_restore(self.topLevelItem(i))

        return selection_restored

    def populate_tree(self, files: list[Path], status: WorkingDirectoryStatus | None = None):
        """
        Populate tree with files and empty directories.

        Preserves selection and expanded state across rebuilds.

        Args:
            files: List of file/folder paths (relative to repository root)
            status: Working directory status (for showing changed files)
        """
        # Save current state before clearing
        selected_path, expanded_paths = self._save_tree_state()

        self.clear()
        self._change_map.clear()

        # Build change map (store full FileChange objects)
        if status:
            for change in status.unstaged_changes + status.staged_changes:
                self._change_map[change.path] = change
            for untracked in status.untracked_files:
                # Create a FileChange for untracked files
                self._change_map[untracked] = FileChange(
                    path=untracked, status=FileStatus.UNTRACKED, staged=False
                )

        # Apply search filter if set
        if self._search_filter:
            files = [f for f in files if self._search_filter(f)]

        # Track empty directories (paths that end with a directory, not a file)
        empty_dirs: set[Path] = set()
        if self._repo_root:
            for path in files:
                full_path = self._repo_root / path
                if full_path.is_dir():
                    empty_dirs.add(path)

        # Build directory structure
        root_items: dict[str, QTreeWidgetItem] = {}

        for file_path in sorted(files, key=lambda p: str(p).lower()):
            parts = file_path.parts

            # Check if this is an empty directory
            is_empty_dir = file_path in empty_dirs

            # Create parent directories if needed
            current_path = Path()
            parent_item = None

            # For empty dirs, process all parts; for files, all except last
            dir_parts = parts if is_empty_dir else parts[:-1]

            for part in dir_parts:
                current_path = current_path / part
                path_str = str(current_path)

                if path_str not in root_items:
                    # Create directory item
                    dir_item = QTreeWidgetItem()
                    dir_item.setText(0, f"📂 {part}")
                    dir_item.setData(0, Qt.ItemDataRole.UserRole, current_path)
                    dir_item.setData(0, Qt.ItemDataRole.UserRole + 1, True)  # is_dir

                    if parent_item:
                        parent_item.addChild(dir_item)
                    else:
                        self.addTopLevelItem(dir_item)

                    root_items[path_str] = dir_item
                    parent_item = dir_item
                else:
                    parent_item = root_items[path_str]

            # Skip file creation for empty directories (already added as directory)
            if is_empty_dir:
                continue

            # Create file item
            filename = parts[-1]
            icon = self._get_file_icon(filename)
            file_change = self._change_map.get(file_path, None)

            # Determine status symbol and color
            status_symbol = ""
            status_color = None
            if file_change:
                if file_change.timestamp_only and file_change.status == FileStatus.MODIFIED:
                    status_symbol = " [M*]"
                    status_color = QColor("#6a737d")  # Gray
                elif file_change.line_ending_only and file_change.status == FileStatus.MODIFIED:
                    status_symbol = " [M~]"
                    status_color = QColor("#6f42c1")  # Purple
                else:
                    status_symbol = self.STATUS_SYMBOLS.get(file_change.status, "")
                    status_color = self.STATUS_COLORS.get(file_change.status)

            file_item = QTreeWidgetItem()
            file_item.setText(0, f"{icon} {filename}{status_symbol}")
            file_item.setData(0, Qt.ItemDataRole.UserRole, file_path)
            file_item.setData(0, Qt.ItemDataRole.UserRole + 1, False)  # is_dir

            # Apply color if file has status
            if status_color:
                file_item.setForeground(0, status_color)

            if parent_item:
                parent_item.addChild(file_item)
            else:
                self.addTopLevelItem(file_item)

        # Restore previous state (selection + expanded directories)
        selection_restored = self._restore_tree_state(selected_path, expanded_paths)

        # If no previous state existed, expand first level for small trees
        if not selection_restored and len(files) < 200:
            for i in range(self.topLevelItemCount()):
                self.topLevelItem(i).setExpanded(True)

    def populate_lazy(
        self, nodes: list[LazyTreeNode], status: WorkingDirectoryStatus | None = None
    ):
        """Populate tree with lazy-loaded nodes (root level only).

        This method populates only the root level. Child directories
        are loaded on-demand when expanded. Preserves selection and expanded state.

        Args:
            nodes: List of root-level LazyTreeNode objects.
            status: Working directory status (for showing changed files).
        """
        # Reset background walk flag - a new walk will be started
        self._background_walk_complete = False
        # Save current state before clearing
        selected_path, expanded_paths = self._save_tree_state()

        self.clear()
        self._change_map.clear()
        self._path_to_item.clear()
        self._loading_paths.clear()

        # Build change map (store full FileChange objects)
        if status:
            for change in status.unstaged_changes + status.staged_changes:
                self._change_map[change.path] = change
            for untracked in status.untracked_files:
                self._change_map[untracked] = FileChange(
                    path=untracked, status=FileStatus.UNTRACKED, staged=False
                )

        # Add root level items (apply search filter if set)
        for node in nodes:
            # Apply search filter to files (not directories - we need to show them for context)
            if self._search_filter and not node.is_dir:
                if not self._search_filter(node.path):
                    continue

            item = self._create_lazy_item(node)
            self.addTopLevelItem(item)
            self._path_to_item[node.path] = item

            # Add placeholder child for directories with children
            if node.is_dir and node.has_children:
                self._add_loading_placeholder(item)

        # Restore previous state (selection + expanded directories)
        # For lazy loading, we may need to expand parent directories to restore selection
        self._restore_tree_state(selected_path, expanded_paths)

        logger.debug(f"Populated lazy tree with {len(nodes)} root items")

    def _create_lazy_item(self, node: LazyTreeNode) -> QTreeWidgetItem:
        """Create a tree item from a LazyTreeNode.

        Args:
            node: LazyTreeNode to create item from.

        Returns:
            QTreeWidgetItem configured with node data.
        """
        item = QTreeWidgetItem()

        if node.is_dir:
            item.setText(0, f"📂 {node.name}")
        else:
            icon = self._get_file_icon(node.name)

            # Check change_map for timestamp_only/line_ending_only status
            file_change = self._change_map.get(node.path)
            status_symbol = ""
            status_color = None

            if file_change:
                if file_change.timestamp_only and file_change.status == FileStatus.MODIFIED:
                    status_symbol = " [M*]"
                    status_color = QColor("#6a737d")  # Gray
                elif file_change.line_ending_only and file_change.status == FileStatus.MODIFIED:
                    status_symbol = " [M~]"
                    status_color = QColor("#6f42c1")  # Purple
                else:
                    status_symbol = self.STATUS_SYMBOLS.get(file_change.status, "")
                    status_color = self.STATUS_COLORS.get(file_change.status)
            elif node.status:
                # Fallback to node.status if no change_map entry
                status_symbol = self.STATUS_SYMBOLS.get(node.status, "")
                status_color = self.STATUS_COLORS.get(node.status)

            item.setText(0, f"{icon} {node.name}{status_symbol}")

            # Apply color if file has status
            if status_color:
                item.setForeground(0, status_color)

        item.setData(0, Qt.ItemDataRole.UserRole, node.path)
        item.setData(0, Qt.ItemDataRole.UserRole + 1, node.is_dir)

        return item

    def _add_loading_placeholder(self, parent_item: QTreeWidgetItem):
        """Add a placeholder child item to indicate children will be loaded.

        Args:
            parent_item: Parent item to add placeholder to.
        """
        placeholder = QTreeWidgetItem(parent_item)
        placeholder.setText(0, "⏳ Loading...")
        placeholder.setData(0, Qt.ItemDataRole.UserRole, None)  # No path
        placeholder.setData(0, Qt.ItemDataRole.UserRole + 1, False)  # Not a dir
        placeholder.setData(0, Qt.ItemDataRole.UserRole + 2, True)  # Is placeholder

    def _is_placeholder(self, item: QTreeWidgetItem) -> bool:
        """Check if item is a loading placeholder."""
        return item.data(0, Qt.ItemDataRole.UserRole + 2) is True

    def _on_item_expanded(self, item: QTreeWidgetItem):
        """Handle folder expansion - load children lazily.

        Args:
            item: The expanded QTreeWidgetItem.
        """
        if not self._use_lazy_loading or not self._lazy_manager:
            return

        path = item.data(0, Qt.ItemDataRole.UserRole)
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)

        if not path or not is_dir:
            return

        # Check if already loaded (no placeholder or placeholder removed)
        if item.childCount() > 0:
            first_child = item.child(0)
            if not self._is_placeholder(first_child):
                return  # Already loaded

        # Don't load if already loading
        if path in self._loading_paths:
            return

        self._loading_paths.add(path)

        # Load children from lazy manager
        children = self._lazy_manager.request_children(path)
        if children is not None:
            self._populate_lazy_children(item, children)

        self._loading_paths.discard(path)

    def _populate_lazy_children(self, parent_item: QTreeWidgetItem, children: list[LazyTreeNode]):
        """Populate children of a tree item from lazy nodes.

        Args:
            parent_item: Parent QTreeWidgetItem.
            children: List of child LazyTreeNode objects.
        """
        # Remove all children (including placeholder)
        while parent_item.childCount() > 0:
            parent_item.removeChild(parent_item.child(0))

        for node in children:
            # Apply search filter to files (not directories - we need to show them for context)
            if self._search_filter and not node.is_dir:
                if not self._search_filter(node.path):
                    continue

            child_item = self._create_lazy_item(node)
            parent_item.addChild(child_item)
            self._path_to_item[node.path] = child_item

            # Add placeholder for directories with children
            if node.is_dir and node.has_children:
                self._add_loading_placeholder(child_item)

    def _get_file_icon(self, filename: str) -> str:
        """Get icon for file based on extension."""
        # Check exact filename match first
        if filename in self.ICONS:
            return self.ICONS[filename]

        # Check extension
        path = Path(filename)
        ext = path.suffix.lower()
        return self.ICONS.get(ext, self.ICONS["default"])

    def _on_item_clicked(self, item: QTreeWidgetItem, column: int):
        """Handle item clicked."""
        file_path = item.data(0, Qt.ItemDataRole.UserRole)
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)

        if is_dir:
            # Emit folder_selected signal so content view can be cleared
            if file_path:
                self.folder_selected.emit(file_path)
        elif file_path:
            is_changed = file_path in self._change_map
            self.file_selected.emit(file_path, is_changed)

    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int):
        """Handle item double-clicked."""
        file_path = item.data(0, Qt.ItemDataRole.UserRole)
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)

        if not is_dir and file_path:
            is_changed = file_path in self._change_map
            self.file_double_clicked.emit(file_path, is_changed)

    def _on_context_menu(self, position):
        """Show context menu for file/directory operations."""
        self._context_menu_builder.show_context_menu(position)

    def _create_file(self, directory: Path):
        """Create a new file in the specified directory."""
        if not self._repo_root:
            QMessageBox.warning(self, self.tr("Error"), self.tr("No repository is currently open."))
            return

        # Ask for filename
        filename, ok = QInputDialog.getText(
            self,
            self.tr("Create File"),
            self.tr("Enter filename (in {0}):").format(directory or "root"),
            text="",
        )

        if not ok or not filename:
            return

        # Validate filename
        if "/" in filename or "\\" in filename:
            QMessageBox.warning(
                self,
                self.tr("Invalid Filename"),
                self.tr("Filename cannot contain path separators. Use directories in the tree."),
            )
            return

        # Build full path
        relative_path = directory / filename if directory else Path(filename)
        full_path = self._repo_root / relative_path

        # Check if file already exists
        if full_path.exists():
            QMessageBox.warning(
                self,
                self.tr("File Exists"),
                self.tr("A file with this name already exists:\n{0}").format(relative_path),
            )
            return

        try:
            # Create parent directories if needed
            full_path.parent.mkdir(parents=True, exist_ok=True)

            # Create empty file
            full_path.touch()

            # Emit signal
            self.file_created.emit(relative_path)

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Creating File"),
                self.tr("Could not create file:\n{0}").format(e),
            )

    def _create_folder(self, parent_directory: Path):
        """Create a new folder in the specified directory."""
        if not self._repo_root:
            QMessageBox.warning(self, self.tr("Error"), self.tr("No repository is currently open."))
            return

        # Ask for folder name
        folder_name, ok = QInputDialog.getText(
            self,
            self.tr("Create Folder"),
            self.tr("Enter folder name (in {0}):").format(parent_directory or "root"),
            text="",
        )

        if not ok or not folder_name:
            return

        # Validate folder name
        if "/" in folder_name or "\\" in folder_name:
            QMessageBox.warning(
                self,
                self.tr("Invalid Folder Name"),
                self.tr("Folder name cannot contain path separators."),
            )
            return

        # Build full path
        relative_path = parent_directory / folder_name if parent_directory else Path(folder_name)
        full_path = self._repo_root / relative_path

        # Check if folder already exists
        if full_path.exists():
            QMessageBox.warning(
                self,
                self.tr("Folder Exists"),
                self.tr("A folder with this name already exists:\n{0}").format(relative_path),
            )
            return

        try:
            # Create folder
            full_path.mkdir(parents=True, exist_ok=False)

            # Emit signal to refresh views
            self.folder_created.emit(relative_path)

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Creating Folder"),
                self.tr("Could not create folder:\n{0}").format(e),
            )

    def _apply_tree_styling(self):
        """Apply custom styling for tree expand/collapse indicators."""
        # The branch indicator icons are now properly loaded via the theme QSS files
        # (theme_dark.qss, theme_light.qss, etc.) after fixing relative path resolution
        # in load_stylesheet() in main.py.

        # Enable indentation and set root decoration visible
        self.setRootIsDecorated(True)
        self.setIndentation(20)

    def _expand_recursive(self, item: QTreeWidgetItem):
        """Recursively expand an item and all its children."""
        # Check if this is a directory
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if not is_dir:
            return

        # Expand this item (triggers lazy loading if needed)
        item.setExpanded(True)

        # After expansion, children should be loaded - recurse into them
        for i in range(item.childCount()):
            child = item.child(i)
            child_is_dir = child.data(0, Qt.ItemDataRole.UserRole + 1)
            if child_is_dir:  # Only recurse for folders
                self._expand_recursive(child)

    def _expand_recursive_with_limit(self, item: QTreeWidgetItem, depth: int, max_depth: int):
        """Recursively expand an item with depth limit.

        Args:
            item: Item to expand
            depth: Current recursion depth
            max_depth: Maximum recursion depth
        """
        # Safety check: prevent excessive recursion
        if depth >= max_depth:
            logger.warning(f"Expand All: Max depth {max_depth} reached, stopping recursion")
            return

        # Check if this is a directory
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if not is_dir:
            return

        # Expand this item (triggers lazy loading if needed)
        item.setExpanded(True)

        # Process events to prevent UI freeze
        if depth % 10 == 0:  # Every 10 levels
            QApplication.processEvents()

        # After expansion, children should be loaded - recurse into them
        for i in range(item.childCount()):
            child = item.child(i)
            child_is_dir = child.data(0, Qt.ItemDataRole.UserRole + 1)
            if child_is_dir:  # Only recurse for folders
                self._expand_recursive_with_limit(child, depth + 1, max_depth)

    def _collapse_recursive(self, item: QTreeWidgetItem):
        """Recursively collapse an item and all its children."""
        for i in range(item.childCount()):
            child = item.child(i)
            if child.childCount() > 0:  # Only recurse for folders
                self._collapse_recursive(child)
        item.setExpanded(False)

    def _collapse_recursive_with_limit(self, item: QTreeWidgetItem, depth: int, max_depth: int):
        """Recursively collapse an item with depth limit.

        Args:
            item: Item to collapse
            depth: Current recursion depth
            max_depth: Maximum recursion depth
        """
        # Safety check: prevent excessive recursion
        if depth >= max_depth:
            logger.warning(f"Collapse All: Max depth {max_depth} reached, stopping recursion")
            return

        # Process events to prevent UI freeze
        if depth % 10 == 0:  # Every 10 levels
            QApplication.processEvents()

        # Collapse all children first (depth-first)
        for i in range(item.childCount()):
            child = item.child(i)
            child_is_dir = child.data(0, Qt.ItemDataRole.UserRole + 1)
            if child_is_dir:  # Only recurse for folders
                self._collapse_recursive_with_limit(child, depth + 1, max_depth)

        # Then collapse this item
        item.setExpanded(False)

    def expand_all_lazy(self):
        """Expand all folders in the tree, triggering lazy loading as needed.

        This is a replacement for QTreeWidget.expandAll() that works correctly
        with lazy loading by ensuring children are loaded before recursing.
        """
        # Stop background walker first to avoid race conditions
        if self._lazy_manager:
            self._lazy_manager.stop_background_prefetch()

        # Expand all top-level items recursively (with depth limit for safety)
        MAX_DEPTH = 50  # Prevent infinite recursion or excessive depth
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)
            if is_dir:
                self._expand_recursive_with_limit(item, 0, MAX_DEPTH)

    def collapse_all_lazy(self):
        """Collapse all folders in the tree.

        This is a replacement for QTreeWidget.collapseAll() that works correctly
        with lazy loading and includes safety measures.
        """
        # Collapse all top-level items recursively (with depth limit for safety)
        MAX_DEPTH = 50  # Prevent infinite recursion or excessive depth
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)
            if is_dir:
                self._collapse_recursive_with_limit(item, 0, MAX_DEPTH)

    def _refresh_folder(self, item: QTreeWidgetItem, folder_path: Path):
        """Refresh the contents of a folder by invalidating cache and reloading.

        Args:
            item: QTreeWidgetItem representing the folder
            folder_path: Path to the folder (relative to repo root)
        """
        if not self._use_lazy_loading or not self._lazy_manager:
            logger.debug("Refresh not available - lazy loading not enabled")
            return

        # Save expanded state
        was_expanded = item.isExpanded()

        # Invalidate cache for this folder
        logger.debug(f"Refreshing folder: {folder_path}")
        self._lazy_manager.invalidate(folder_path)

        # Remove all children from tree item
        while item.childCount() > 0:
            item.removeChild(item.child(0))

        # Add placeholder to trigger reload on next expand
        self._add_loading_placeholder(item)

        # If folder was expanded, expand it again to trigger reload
        if was_expanded:
            item.setExpanded(True)

    def _on_background_walk_complete(self):
        """Handle background tree walk completion."""
        self._background_walk_complete = True
        logger.debug("Background tree walk completed, Expand All now safe to use")

    def _on_discard_files(self, file_changes: list[FileChange]):
        """Handle discard changes for one or more files."""
        if not file_changes:
            return

        # Import here to avoid circular dependency
        from pygitmerge.ui.file_list_dialog import DiscardConfirmationDialog

        # Show confirmation dialog
        if len(file_changes) == 1:
            # Single file - use simple QMessageBox with type-aware message
            fc = file_changes[0]
            if fc.status == FileStatus.UNTRACKED:
                msg = self.tr(
                    "Are you sure you want to delete the untracked file '{name}'?\n\n"
                    "This action cannot be undone."
                ).format(name=fc.path.name)
            else:
                msg = self.tr(
                    "Are you sure you want to discard all changes to '{name}'?\n\n"
                    "This action cannot be undone."
                ).format(name=fc.path.name)
            reply = QMessageBox.question(
                self,
                self.tr("Discard Changes"),
                msg,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            skip_individual_confirmation = False
        else:
            # Multiple files - use custom scrollable dialog with FileChange objects
            dialog = DiscardConfirmationDialog(file_changes=file_changes, parent=self)
            reply = dialog.exec()
            skip_individual_confirmation = dialog.skip_individual_confirmation()

        # Check if user confirmed
        if reply not in (QMessageBox.StandardButton.Yes, QDialog.DialogCode.Accepted):
            return

        # Emit signals based on checkbox state
        if skip_individual_confirmation and len(file_changes) > 1:
            # Use bulk signal - no per-file confirmation
            self.discard_changes_bulk_requested.emit(file_changes)
        else:
            # Use individual signals - allows per-file confirmation
            for fc in file_changes:
                self.discard_changes_requested.emit(fc)

    # --- Drag & Drop from OS file manager ---

    def dragEnterEvent(self, event):
        """Handle drag enter from external sources."""
        if not self._drop_handler.handle_drag_enter(event):
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        """Handle drag move - update drop target indicator."""
        if not self._drop_handler.handle_drag_move(event):
            super().dragMoveEvent(event)

    def dragLeaveEvent(self, event):
        """Handle drag leave - clear drop indicator."""
        self._drop_handler.handle_drag_leave()
        super().dragLeaveEvent(event)

    def dropEvent(self, event):
        """Handle drop - import files from OS file manager."""
        if not self._drop_handler.handle_drop(event):
            super().dropEvent(event)
