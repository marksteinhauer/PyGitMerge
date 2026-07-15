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
Custom splash screen with progress bar for PyGitMerge.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QLabel, QProgressBar, QVBoxLayout, QWidget

from pygitmerge.utils.resources import get_splash_path


class SplashScreen(QWidget):
    """Custom splash screen with progress indicator."""

    def __init__(self) -> None:
        super().__init__()

        # Window flags: frameless, stays on top, tool window (no taskbar entry)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        # Load splash image
        splash_path = get_splash_path()
        pixmap = QPixmap(str(splash_path))

        # Set fixed size to match splash image
        self.setFixedSize(pixmap.width(), pixmap.height())

        # Create layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Background image label
        self._background = QLabel()
        self._background.setPixmap(pixmap)
        self._background.setFixedSize(pixmap.width(), pixmap.height())

        # Progress bar - positioned at bottom
        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setTextVisible(False)
        self._progress.setFixedHeight(4)
        self._progress.setStyleSheet("""
            QProgressBar {
                background-color: #2a3142;
                border: none;
                border-radius: 0px;
            }
            QProgressBar::chunk {
                background-color: #4A90D9;
                border-radius: 0px;
            }
        """)

        # Status label
        self._status = QLabel(self.tr("Loading..."))
        self._status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status.setStyleSheet("""
            QLabel {
                color: #8899AA;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
                background-color: #1a1f2e;
                padding: 8px;
            }
        """)

        # Stack widgets using absolute positioning
        self._background.setParent(self)
        self._background.move(0, 0)

        # Position progress bar at bottom
        self._progress.setParent(self)
        self._progress.setGeometry(0, pixmap.height() - 4, pixmap.width(), 4)

        # Position status label above progress bar
        self._status.setParent(self)
        self._status.setGeometry(0, pixmap.height() - 30, pixmap.width(), 26)

        # Center on screen
        self._center_on_screen()

    def _center_on_screen(self) -> None:
        """Center the splash screen on the primary screen."""
        from PyQt6.QtGui import QGuiApplication

        screen = QGuiApplication.primaryScreen()
        if screen:
            screen_geometry = screen.availableGeometry()
            x = (screen_geometry.width() - self.width()) // 2 + screen_geometry.x()
            y = (screen_geometry.height() - self.height()) // 2 + screen_geometry.y()
            self.move(x, y)

    def set_progress(self, value: int, status: str | None = None) -> None:
        """Update progress bar and optional status text.

        Args:
            value: Progress value (0-100)
            status: Optional status message to display
        """
        self._progress.setValue(value)
        if status is not None:
            self._status.setText(status)

        # Process events to update display
        from PyQt6.QtWidgets import QApplication

        QApplication.processEvents()

    def finish(self, main_window: QWidget) -> None:
        """Close the splash screen.

        Args:
            main_window: The main window to activate after closing
        """
        self.close()
        main_window.activateWindow()
        main_window.raise_()
