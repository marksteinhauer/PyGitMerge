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
MainWindow package.

This package contains the MainWindow class and UI builder components:
- MainWindow: The main application window
- ActionFactory: Creates all QAction instances
- MenuBuilder: Builds the menu bar
- ToolbarBuilder: Builds the toolbar

Controllers have been moved to pygitmerge.ui.controllers package.
"""

from pygitmerge.ui.main_window.action_factory import ActionFactory
from pygitmerge.ui.main_window.menu_builder import MenuBuilder
from pygitmerge.ui.main_window.signal_connector import SignalConnector
from pygitmerge.ui.main_window.toolbar_builder import ToolbarBuilder
from pygitmerge.ui.main_window.window import MainWindow

__all__ = [
    "ActionFactory",
    "MainWindow",
    "MenuBuilder",
    "SignalConnector",
    "ToolbarBuilder",
]
