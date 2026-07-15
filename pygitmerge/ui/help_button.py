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
HelpButton widget for contextual help access.

Provides a small "?" button that opens help documentation
for a specific topic.
"""

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import QPushButton, QWidget


class HelpButton(QPushButton):
    """
    Small help button that opens contextual help.

    Usage:
        # Simple topic
        help_btn = HelpButton("features/merge-editor")

        # Topic with specific anchor
        help_btn = HelpButton("concepts/conflicts", anchor="why-conflicts-happen")

        # With custom tooltip
        help_btn = HelpButton("features/stash", tooltip="Learn about stashing")
    """

    def __init__(
        self,
        topic: str,
        anchor: str | None = None,
        tooltip: str | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize help button.

        Args:
            topic: Help topic path (e.g., "features/merge-editor", "concepts/branches")
            anchor: Optional anchor within the topic (e.g., "conflict-navigation")
            tooltip: Custom tooltip text (default: "Click for help")
            parent: Parent widget
        """
        super().__init__("?", parent)

        self._topic = topic
        self._anchor = anchor

        # Styling
        self.setObjectName("helpButton")
        self.setFixedSize(QSize(20, 20))
        self.setCursor(Qt.CursorShape.WhatsThisCursor)
        self.setToolTip(tooltip or self.tr("Click for help"))

        # Connect click signal
        self.clicked.connect(self._show_help)

    def _show_help(self) -> None:
        """Open help dialog for the configured topic."""
        from pygitmerge.ui.help_dialog import HelpDialog

        # Find the main window, not just any window (popups would close)
        parent = self._find_main_window()
        HelpDialog.show_topic(self._topic, self._anchor, parent)

    def _find_main_window(self) -> QWidget | None:
        """Find the main application window, skipping popup dialogs."""
        from PyQt6.QtWidgets import QApplication

        # Try to find a non-popup parent window
        widget = self.window()
        while widget:
            flags = widget.windowFlags()
            # Skip popup windows - they close when focus is lost
            if not (flags & Qt.WindowType.Popup):
                return widget
            # Move to parent's window
            parent = widget.parent()
            widget = parent.window() if parent else None

        # Fallback to active window or first top-level window
        active = QApplication.activeWindow()
        if active and not (active.windowFlags() & Qt.WindowType.Popup):
            return active

        for w in QApplication.topLevelWidgets():
            if w.isVisible() and not (w.windowFlags() & Qt.WindowType.Popup):
                return w

        return None

    @property
    def topic(self) -> str:
        """Get the help topic."""
        return self._topic

    @topic.setter
    def topic(self, value: str) -> None:
        """Set the help topic."""
        self._topic = value

    @property
    def anchor(self) -> str | None:
        """Get the anchor within the topic."""
        return self._anchor

    @anchor.setter
    def anchor(self, value: str | None) -> None:
        """Set the anchor within the topic."""
        self._anchor = value


class HelpButtonSmall(HelpButton):
    """
    Even smaller help button (18x18) for tight spaces.
    """

    def __init__(
        self,
        topic: str,
        anchor: str | None = None,
        tooltip: str | None = None,
        parent: QWidget | None = None,
    ):
        super().__init__(topic, anchor, tooltip, parent)
        self.setObjectName("helpButtonSmall")
        self.setFixedSize(QSize(18, 18))
