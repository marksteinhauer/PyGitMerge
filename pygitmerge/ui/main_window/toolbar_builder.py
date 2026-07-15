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
Toolbar builder for MainWindow.

Constructs the main toolbar with buttons and icons.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from PyQt6.QtCore import QObject, Qt
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QSizePolicy,
    QStyle,
    QToolButton,
    QWidget,
)

if TYPE_CHECKING:
    from pygitmerge.ui.main_window import MainWindow

# Check if SVG module is available
try:
    from PyQt6 import QtSvg  # noqa: F401

    HAS_SVG = True
except ImportError:
    HAS_SVG = False


class ToolbarBuilder(QObject):
    """
    Builds the toolbar for the MainWindow.

    This class creates the main toolbar with icon buttons for
    common operations like open, refresh, fetch, pull, push, etc.
    """

    def __init__(self, window: MainWindow, icon_loader: Callable[[str], QIcon]) -> None:
        """
        Initialize the toolbar builder.

        Args:
            window: The MainWindow instance to build toolbar for
            icon_loader: Function to load icons
        """
        super().__init__(window)  # QObject parent for translations
        self._window = window
        self._load_icon = icon_loader

    def build_toolbar(self) -> None:
        """Build the main toolbar and attach it to the window."""
        w = self._window
        toolbar = w.addToolBar(self.tr("Main Toolbar"))
        toolbar.setObjectName("MainToolbar")  # Required for QMainWindow::saveState()
        w._toolbar = toolbar  # Store reference for onboarding tour
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)

        # Icon mappings
        lucide_icons = {
            "open": "folder-open.svg",
            "refresh": "refresh-cw.svg",
            "fetch": "git-compare-arrows.svg",
            "pull": "git-pull-request-arrow.svg",
            "push": "upload.svg",
            "merge": "git-merge.svg",
            "rebase": "git-fork.svg",
        }

        # Fallback QStyle icons
        style = QApplication.style()
        fallback_icons = {
            "open": style.standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon),
            "refresh": style.standardIcon(QStyle.StandardPixmap.SP_BrowserReload),
            "fetch": style.standardIcon(QStyle.StandardPixmap.SP_DriveNetIcon),
            "pull": style.standardIcon(QStyle.StandardPixmap.SP_ArrowDown),
            "push": style.standardIcon(QStyle.StandardPixmap.SP_ArrowUp),
            "merge": style.standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton),
            "rebase": style.standardIcon(QStyle.StandardPixmap.SP_ArrowRight),
        }

        def create_tool_button(action: QAction, icon_key: str) -> QToolButton:
            """Create a QToolButton with icon."""
            btn = QToolButton()
            btn.setDefaultAction(action)
            btn.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)

            # Try Lucide icon first
            if HAS_SVG and icon_key in lucide_icons:
                icon = self._load_icon(lucide_icons[icon_key])
                if not icon.isNull():
                    action.setIcon(icon)
                    return btn

            # Use fallback QStyle icon
            if icon_key in fallback_icons:
                action.setIcon(fallback_icons[icon_key])
            return btn

        # File operations
        w._tb_open = create_tool_button(w.action_open, "open")
        toolbar.addWidget(w._tb_open)

        toolbar.addSeparator()

        # View operations
        w._tb_refresh = create_tool_button(w.action_refresh, "refresh")
        toolbar.addWidget(w._tb_refresh)

        toolbar.addSeparator()

        # Remote sync operations
        w._tb_fetch = create_tool_button(w.action_fetch, "fetch")
        toolbar.addWidget(w._tb_fetch)

        w._tb_pull = create_tool_button(w.action_pull, "pull")
        toolbar.addWidget(w._tb_pull)

        w._tb_push = create_tool_button(w.action_push, "push")
        toolbar.addWidget(w._tb_push)

        toolbar.addSeparator()

        # Branch operations
        w._tb_merge = create_tool_button(w.action_merge, "merge")
        toolbar.addWidget(w._tb_merge)

        w._tb_rebase = create_tool_button(w.action_rebase, "rebase")
        toolbar.addWidget(w._tb_rebase)

        # Spacer to push sync status to the right
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        spacer.setStyleSheet("background: transparent;")
        toolbar.addWidget(spacer)

        # Sync status label in toolbar
        w._sync_status_label = QLabel("")
        toolbar.addWidget(w._sync_status_label)

        # Apply rich tooltips
        self._apply_toolbar_tooltips()

    def _apply_toolbar_tooltips(self) -> None:
        """Apply rich tooltips with help links to toolbar buttons."""
        w = self._window

        # Import here to avoid circular imports
        try:
            from pygitmerge.ui.help_definitions import TOOLBAR_HELP
            from pygitmerge.ui.rich_tooltip import create_rich_tooltip
        except ImportError:
            return  # Help tooltips not available

        # Map toolbar buttons to their help definition keys and actions
        button_help_map = {
            w._tb_pull: ("pullButton", w.action_pull),
            w._tb_push: ("pushButton", w.action_push),
            w._tb_fetch: ("fetchButton", w.action_fetch),
            w._tb_merge: ("mergeButton", w.action_merge),
            w._tb_rebase: ("rebaseButton", w.action_rebase),
            w._tb_open: ("openButton", w.action_open),
            w._tb_refresh: ("refreshButton", w.action_refresh),
        }

        for button, (help_key, action) in button_help_map.items():
            if help_key in TOOLBAR_HELP:
                help_def = TOOLBAR_HELP[help_key]
                # Clear standard tooltip from action (otherwise it overrides)
                action.setToolTip("")
                create_rich_tooltip(
                    widget=button,
                    title=help_def.title,
                    description=help_def.description,
                    shortcut=help_def.shortcut,
                    help_topic=help_def.help_topic,
                )
