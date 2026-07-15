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
Toggle strip widgets for panel visibility controls.

These widgets provide visual indicators and click targets for
toggling side panels (Repositories, Git Commands, Assistant).
"""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QFrame


class VerticalToggleStrip(QFrame):
    """
    Vertical toggle strip for left/right edge panels.

    Displays rotated text and an arrow indicator showing
    whether the panel is open or closed.
    """

    def __init__(self, text: str, edge: Qt.Edge, parent=None):
        """
        Initialize the vertical toggle strip.

        Args:
            text: Label text to display (rotated 90 degrees)
            edge: Qt.Edge.LeftEdge or Qt.Edge.RightEdge
            parent: Parent widget
        """
        super().__init__(parent)
        self._text = text
        self._edge = edge
        self._is_open = False

    def set_text(self, text: str) -> None:
        """Update the displayed label text and repaint."""
        self._text = text
        self.update()

    def set_open(self, is_open: bool) -> None:
        """
        Set the open/closed state and update display.

        Args:
            is_open: True if the associated panel is visible
        """
        self._is_open = is_open
        self.update()

    def paintEvent(self, event):
        """Paint the rotated text and arrow indicator."""
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        font = painter.font()
        font.setPointSize(9)
        painter.setFont(font)
        painter.setPen(self.palette().text().color())

        top_margin = 120
        text_rect = painter.fontMetrics().boundingRect(self._text)

        # Draw rotated text (+90 degrees, text reads top-to-bottom)
        painter.save()
        painter.translate(self.width() / 2, top_margin)
        painter.rotate(90)
        painter.drawText(0, text_rect.height() // 4, self._text)
        painter.restore()

        # Draw arrow below text
        # Left edge: < for open (pointing left), > for closed (pointing right)
        # Right edge: > for open (pointing right), < for closed (pointing left)
        if self._edge == Qt.Edge.LeftEdge:
            arrow = "<" if self._is_open else ">"
        else:  # RightEdge
            arrow = ">" if self._is_open else "<"
        arrow_x = (self.width() - painter.fontMetrics().horizontalAdvance(arrow)) // 2
        arrow_y = top_margin + text_rect.width() + 20
        painter.drawText(arrow_x, arrow_y, arrow)


class HorizontalToggleStrip(QFrame):
    """
    Horizontal toggle strip for bottom edge panels.

    Displays text with an arrow indicator showing
    whether the panel is open or closed.
    """

    def __init__(self, text: str, parent=None):
        """
        Initialize the horizontal toggle strip.

        Args:
            text: Label text to display
            parent: Parent widget
        """
        super().__init__(parent)
        self._text = text
        self._is_open = False

    def set_text(self, text: str) -> None:
        """Update the displayed label text and repaint."""
        self._text = text
        self.update()

    def set_open(self, is_open: bool) -> None:
        """
        Set the open/closed state and update display.

        Args:
            is_open: True if the associated panel is visible
        """
        self._is_open = is_open
        self.update()

    def paintEvent(self, event):
        """Paint the text with arrow indicator."""
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        font = painter.font()
        font.setPointSize(8)
        painter.setFont(font)
        painter.setPen(self.palette().text().color())

        # Draw arrow and text horizontally
        arrow = "v" if self._is_open else "^"
        text = f"{arrow}  {self._text}"
        text_rect = painter.fontMetrics().boundingRect(text)

        x = 8
        y = (self.height() + text_rect.height()) // 2 - 2
        painter.drawText(x, y, text)
