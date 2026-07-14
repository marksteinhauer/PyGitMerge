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
