# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Drop handler for external file drag-and-drop into FileTreeWidget.

Handles dragging files/directories from the OS file manager into the file tree
to copy them into the repository.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtCore import QMimeData, QObject, Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDragMoveEvent, QDropEvent
from PyQt6.QtWidgets import QAbstractItemView, QTreeWidgetItem

if TYPE_CHECKING:
    from pygitmerge.ui.file_tree_widget import FileTreeWidget

logger = logging.getLogger(__name__)


class FileTreeDropHandler(QObject):
    """Handles external drag-and-drop operations for FileTreeWidget.

    Accepts file/directory drops from the OS file manager and emits
    a signal so the controller can handle the actual copy operation.

    Signals:
        files_dropped(list, object): source_paths (list[Path]), target_directory (Path)
    """

    files_dropped = pyqtSignal(list, object)

    def __init__(self, widget: FileTreeWidget):
        super().__init__(widget)
        self._widget = widget

    def setup(self) -> None:
        """Enable drop acceptance on the widget."""
        self._widget.setAcceptDrops(True)
        self._widget.viewport().setAcceptDrops(True)
        self._widget.setDragDropMode(QAbstractItemView.DragDropMode.DropOnly)

    def handle_drag_enter(self, event: QDragEnterEvent) -> bool:
        """Handle drag enter event. Returns True if handled."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            return True
        return False

    def handle_drag_move(self, event: QDragMoveEvent) -> bool:
        """Handle drag move - accept if we have URLs."""
        if not event.mimeData().hasUrls():
            return False
        event.acceptProposedAction()
        return True

    def handle_drag_leave(self) -> None:
        """Handle drag leave - clear visual feedback."""
        pass

    def handle_drop(self, event: QDropEvent) -> bool:
        """Handle drop event - extract paths and emit signal."""
        if not event.mimeData().hasUrls():
            return False

        source_paths = self._extract_paths(event.mimeData())
        if not source_paths:
            return False

        item = self._widget.itemAt(event.position().toPoint())
        target_dir = self._resolve_drop_target(item)

        event.acceptProposedAction()
        logger.info("Drop: %d items into '%s'", len(source_paths), target_dir)
        self.files_dropped.emit(source_paths, target_dir)
        return True

    def _resolve_drop_target(self, item: QTreeWidgetItem | None) -> Path:
        """Resolve the drop target directory from a tree item.

        - Directory item → that directory
        - File item → its parent directory
        - None (empty area) → repository root (Path())
        """
        if item is None:
            return Path()

        file_path = item.data(0, Qt.ItemDataRole.UserRole)
        is_dir = item.data(0, Qt.ItemDataRole.UserRole + 1)

        if not file_path:
            return Path()

        if is_dir:
            return file_path
        return file_path.parent if file_path.parent != file_path else Path()

    def _extract_paths(self, mime_data: QMimeData) -> list[Path]:
        """Extract file system paths from mime data URLs."""
        paths = []
        for url in mime_data.urls():
            if url.isLocalFile():
                path = Path(url.toLocalFile())
                if path.exists():
                    paths.append(path)
                else:
                    logger.warning("Dropped path does not exist: %s", path)
        return paths
