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
Scroll Synchronization Manager for Merge Editor.

Handles synchronized scrolling between editor panels (left, middle, right, base).
"""

from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pygitmerge.ui.merge_editor_components.widgets import EditorPanel


class ScrollSyncManager:
    """
    Manages synchronized scrolling between editor panels.

    Ensures that when one panel scrolls, all other panels follow.
    Prevents scroll feedback loops with a syncing flag.
    """

    def __init__(
        self,
        left_panel: "EditorPanel",
        middle_panel: "EditorPanel",
        right_panel: "EditorPanel",
        on_viewport_changed: Callable[[], None] | None = None,
    ):
        """
        Initialize scroll sync manager.

        Args:
            left_panel: Left (incoming) editor panel
            middle_panel: Middle (result) editor panel
            right_panel: Right (current) editor panel
            on_viewport_changed: Optional callback when viewport changes (for minimap)
        """
        self._left_panel = left_panel
        self._middle_panel = middle_panel
        self._right_panel = right_panel
        self._base_panel: EditorPanel | None = None
        self._show_base_panel = False
        self._syncing_scroll = False
        self._on_viewport_changed = on_viewport_changed

    def set_base_panel(self, panel: "EditorPanel | None", visible: bool = False) -> None:
        """
        Set or update the base panel reference.

        Args:
            panel: Base panel instance or None
            visible: Whether base panel is currently visible
        """
        self._base_panel = panel
        self._show_base_panel = visible

    def set_base_panel_visible(self, visible: bool) -> None:
        """Update base panel visibility state."""
        self._show_base_panel = visible

    def setup_connections(self) -> None:
        """Setup signal connections for synchronized scrolling."""
        # Vertical scroll sync - all panels sync each other
        self._left_panel.scroll_changed.connect(
            lambda line: self._sync_vertical_scroll(line, source="left")
        )
        self._middle_panel.scroll_changed.connect(
            lambda line: self._sync_vertical_scroll(line, source="middle")
        )
        self._right_panel.scroll_changed.connect(
            lambda line: self._sync_vertical_scroll(line, source="right")
        )

        # Horizontal scroll sync - all panels sync each other
        self._left_panel.editor.horizontalScrollBar().valueChanged.connect(
            lambda val: self._sync_horizontal_scroll(val, source="left")
        )
        self._middle_panel.editor.horizontalScrollBar().valueChanged.connect(
            lambda val: self._sync_horizontal_scroll(val, source="middle")
        )
        self._right_panel.editor.horizontalScrollBar().valueChanged.connect(
            lambda val: self._sync_horizontal_scroll(val, source="right")
        )

    def setup_base_panel_connections(self) -> None:
        """Setup scroll sync connections for base panel (call after base panel created)."""
        if self._base_panel is None:
            return

        self._base_panel.scroll_changed.connect(
            lambda line: self._sync_vertical_scroll(line, source="base")
        )
        self._base_panel.editor.horizontalScrollBar().valueChanged.connect(
            lambda val: self._sync_horizontal_scroll(val, source="base")
        )

    def _sync_vertical_scroll(self, line: int, source: str) -> None:
        """
        Sync vertical scroll position across all panels.

        Args:
            line: Line number to scroll to
            source: Which panel triggered the scroll ("left", "middle", "right", "base")
        """
        if self._syncing_scroll:
            return

        self._syncing_scroll = True

        if source != "left":
            self._left_panel.set_scroll_value(line)
        if source != "middle":
            self._middle_panel.set_scroll_value(line)
        if source != "right":
            self._right_panel.set_scroll_value(line)
        # Sync base panel if visible
        if source != "base" and self._base_panel is not None and self._show_base_panel:
            self._base_panel.set_scroll_value(line)

        # Notify viewport changed (for minimap update)
        if self._on_viewport_changed:
            self._on_viewport_changed()

        self._syncing_scroll = False

    def _sync_horizontal_scroll(self, value: int, source: str) -> None:
        """
        Sync horizontal scroll position across all panels.

        Args:
            value: Scroll bar value
            source: Which panel triggered the scroll ("left", "middle", "right", "base")
        """
        if self._syncing_scroll:
            return

        self._syncing_scroll = True

        if source != "left":
            self._left_panel.editor.horizontalScrollBar().setValue(value)
        if source != "middle":
            self._middle_panel.editor.horizontalScrollBar().setValue(value)
        if source != "right":
            self._right_panel.editor.horizontalScrollBar().setValue(value)
        # Sync base panel if visible
        if source != "base" and self._base_panel is not None and self._show_base_panel:
            self._base_panel.editor.horizontalScrollBar().setValue(value)

        self._syncing_scroll = False

    def scroll_to_line(self, line: int) -> None:
        """
        Scroll all panels to a specific line.

        Args:
            line: Line number to scroll to
        """
        self._sync_vertical_scroll(line, source="external")
