# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Lazy loading manager for file tree.

Provides efficient lazy loading of file tree contents for large repositories.
Files and directories are loaded on-demand when folders are expanded.
"""

import logging
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

from PyQt6.QtCore import QObject, QThread, pyqtSignal

from pygitmerge.models.changes import FileStatus

logger = logging.getLogger(__name__)


@dataclass
class LazyTreeNode:
    """Represents a node in the lazy-loaded tree."""

    path: Path
    name: str
    is_dir: bool
    is_loaded: bool = False  # Children loaded?
    is_ignored: bool | None = None  # None = not checked yet
    children: list["LazyTreeNode"] | None = None  # None = not loaded
    status: FileStatus | None = None  # Git status if known
    has_children: bool | None = None  # None = unknown, for dirs

    def __hash__(self):
        return hash(self.path)


@dataclass
class FileTreeCache:
    """Cache for file tree data."""

    _nodes: dict[Path, LazyTreeNode] = field(default_factory=dict)
    _git_status: dict[Path, FileStatus] = field(default_factory=dict)
    _ignored_paths: set[Path] = field(default_factory=set)

    def get_node(self, path: Path) -> LazyTreeNode | None:
        """Get cached node or None if not in cache."""
        return self._nodes.get(path)

    def set_node(self, node: LazyTreeNode):
        """Add or update a node in cache."""
        self._nodes[node.path] = node

    def get_children(self, path: Path) -> list[LazyTreeNode] | None:
        """Get cached children or None if not loaded."""
        node = self._nodes.get(path)
        return node.children if node and node.is_loaded else None

    def set_children(self, path: Path, children: list[LazyTreeNode]):
        """Set children for a node."""
        node = self._nodes.get(path)
        if node:
            node.children = children
            node.is_loaded = True

    def set_status(self, path: Path, status: FileStatus):
        """Set git status for a file."""
        self._git_status[path] = status
        node = self._nodes.get(path)
        if node:
            node.status = status

    def get_status(self, path: Path) -> FileStatus | None:
        """Get git status for a file."""
        return self._git_status.get(path)

    def invalidate(self, path: Path | None = None):
        """Invalidate cache for path or entire cache."""
        if path is None:
            self._nodes.clear()
            self._git_status.clear()
            self._ignored_paths.clear()
        else:
            # Invalidate this path and all children
            to_remove = [p for p in self._nodes if p == path or path in p.parents]
            for p in to_remove:
                del self._nodes[p]

    def clear(self):
        """Clear entire cache."""
        self._nodes.clear()
        self._git_status.clear()
        self._ignored_paths.clear()


class BackgroundTreeWalker(QThread):
    """Background thread for progressive tree walking."""

    batch_ready = pyqtSignal(list)  # List of LazyTreeNode
    progress = pyqtSignal(int, int)  # loaded, total estimate
    finished_walking = pyqtSignal()

    BATCH_SIZE = 100
    BATCH_DELAY_MS = 20  # Don't hog CPU

    def __init__(self, root: Path, cache: FileTreeCache, parent=None):
        super().__init__(parent)
        self._root = root
        self._cache = cache
        self._should_stop = False

    def stop(self):
        """Request the walker to stop."""
        self._should_stop = True

    def run(self):
        """Walk tree level by level, yielding batches."""
        batch: list[LazyTreeNode] = []
        total_processed = 0

        # BFS traversal for level-by-level loading
        queue: deque[Path] = deque([self._root])

        while queue and not self._should_stop:
            current = queue.popleft()

            try:
                for item in sorted(
                    current.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())
                ):
                    if self._should_stop:
                        break
                    if item.name == ".git":
                        continue

                    # Skip if already in cache
                    if self._cache.get_node(item) is not None:
                        if item.is_dir():
                            queue.append(item)
                        continue

                    is_dir = item.is_dir()
                    node = LazyTreeNode(
                        path=item,
                        name=item.name,
                        is_dir=is_dir,
                        has_children=is_dir,  # Assume dirs have children
                    )

                    # Check for status from cache
                    rel_path = item.relative_to(self._root)
                    status = self._cache.get_status(rel_path)
                    if status:
                        node.status = status

                    batch.append(node)
                    total_processed += 1

                    if is_dir:
                        queue.append(item)

                    # Emit batch when full
                    if len(batch) >= self.BATCH_SIZE:
                        self.batch_ready.emit(batch)
                        batch = []
                        self.progress.emit(total_processed, -1)
                        self.msleep(self.BATCH_DELAY_MS)

            except PermissionError:
                continue
            except OSError as e:
                logger.debug(f"Error accessing {current}: {e}")
                continue

        # Emit remaining items
        if batch:
            self.batch_ready.emit(batch)
            self.progress.emit(total_processed, total_processed)

        self.finished_walking.emit()
        logger.info(f"Background tree walk completed: {total_processed} items")


class LazyFileTreeManager(QObject):
    """Manages lazy loading of file tree."""

    # Signals
    children_loaded = pyqtSignal(Path, list)  # path, children (list of LazyTreeNode)
    status_updated = pyqtSignal(Path, object)  # path, FileStatus
    loading_progress = pyqtSignal(int, int)  # loaded, total estimate
    background_complete = pyqtSignal()

    def __init__(self, repo_root: Path, parent=None):
        super().__init__(parent)
        self._repo_root = repo_root
        self._cache = FileTreeCache()
        self._worker: BackgroundTreeWalker | None = None
        self._pending_expansions: set[Path] = set()
        self._status_map: dict[Path, FileStatus] = {}

    @property
    def cache(self) -> FileTreeCache:
        """Get the file tree cache."""
        return self._cache

    def set_status_map(self, status_map: dict[Path, FileStatus]):
        """Set the git status map for files."""
        self._status_map = status_map
        # Update cache with status
        for path, status in status_map.items():
            self._cache.set_status(path, status)

    def load_root(self) -> list[LazyTreeNode]:
        """Load root level children synchronously (fast).

        Returns:
            List of root-level nodes (files and directories).
        """
        from pygitmerge.utils.logging_config import PerfTimer

        children = []
        try:
            with PerfTimer("lazy_tree_load_root") as timer:
                for item in sorted(
                    self._repo_root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())
                ):
                    if item.name == ".git":
                        continue

                    is_dir = item.is_dir()
                    rel_path = item.relative_to(self._repo_root)

                    node = LazyTreeNode(
                        path=rel_path,
                        name=item.name,
                        is_dir=is_dir,
                        has_children=self._dir_has_visible_children(item) if is_dir else False,
                        status=self._status_map.get(rel_path),
                    )
                    children.append(node)
                    self._cache.set_node(node)
                timer.add_detail("items", len(children))

        except PermissionError as e:
            logger.warning(f"Permission denied accessing {self._repo_root}: {e}")
        except OSError as e:
            logger.warning(f"Error accessing {self._repo_root}: {e}")

        logger.info(f"Loaded {len(children)} root items")
        return children

    def _dir_has_visible_children(self, dir_path: Path) -> bool:
        """Quick check if directory has any visible children (non-.git)."""
        try:
            for item in dir_path.iterdir():
                if item.name != ".git":
                    return True
        except (PermissionError, OSError):
            pass
        return False

    def load_children(self, rel_path: Path) -> list[LazyTreeNode]:
        """Load children of a directory synchronously.

        Args:
            rel_path: Relative path to directory.

        Returns:
            List of child nodes.
        """
        # Check cache first
        cached = self._cache.get_children(rel_path)
        if cached is not None:
            return cached

        full_path = self._repo_root / rel_path
        children = []

        try:
            for item in sorted(full_path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
                if item.name == ".git":
                    continue

                is_dir = item.is_dir()
                child_rel_path = rel_path / item.name

                node = LazyTreeNode(
                    path=child_rel_path,
                    name=item.name,
                    is_dir=is_dir,
                    has_children=self._dir_has_visible_children(item) if is_dir else False,
                    status=self._status_map.get(child_rel_path),
                )
                children.append(node)
                self._cache.set_node(node)

        except PermissionError as e:
            logger.warning(f"Permission denied accessing {full_path}: {e}")
        except OSError as e:
            logger.warning(f"Error accessing {full_path}: {e}")

        # Update cache
        self._cache.set_children(rel_path, children)

        logger.debug(f"Loaded {len(children)} children for {rel_path}")
        return children

    def request_children(self, rel_path: Path) -> list[LazyTreeNode] | None:
        """Request children for a path. Returns cached or loads synchronously.

        Args:
            rel_path: Relative path to directory.

        Returns:
            List of child nodes or None if path is invalid.
        """
        cached = self._cache.get_children(rel_path)
        if cached is not None:
            return cached

        return self.load_children(rel_path)

    def start_background_prefetch(self):
        """Start background prefetching of entire tree."""
        if self._worker is not None and self._worker.isRunning():
            logger.debug("Background walker already running")
            return

        self._worker = BackgroundTreeWalker(self._repo_root, self._cache, self)
        self._worker.batch_ready.connect(self._on_batch_ready)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished_walking.connect(self._on_walk_finished)
        self._worker.start()
        logger.info("Started background tree prefetch")

    def stop_background_prefetch(self):
        """Stop background prefetching."""
        if self._worker is not None:
            self._worker.stop()
            self._worker.wait(1000)  # Wait up to 1 second
            self._worker = None

    def _on_batch_ready(self, nodes: list[LazyTreeNode]):
        """Handle batch of nodes from background worker."""
        for node in nodes:
            # Convert absolute path to relative
            try:
                if node.path.is_absolute():
                    rel_path = node.path.relative_to(self._repo_root)
                    node.path = rel_path
            except ValueError:
                pass  # Already relative or outside repo

            # Update status from our map
            if node.path in self._status_map:
                node.status = self._status_map[node.path]

            self._cache.set_node(node)

    def _on_progress(self, loaded: int, total: int):
        """Handle progress update from background worker."""
        self.loading_progress.emit(loaded, total)

    def _on_walk_finished(self):
        """Handle background walk completion."""
        logger.info("Background tree walk finished")
        self.background_complete.emit()

    def invalidate(self, path: Path | None = None):
        """Invalidate cache for path or entire cache."""
        self.stop_background_prefetch()
        self._cache.invalidate(path)

    def clear(self):
        """Clear cache and stop any background operations."""
        self.stop_background_prefetch()
        self._cache.clear()
        self._status_map.clear()
