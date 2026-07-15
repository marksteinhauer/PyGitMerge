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
Onboarding Tour for PyGitMerge.

Provides a guided first-run experience that introduces users to key features
through an interactive step-by-step tour with highlighting and tooltips.
"""

import logging
from dataclasses import dataclass
from enum import Enum

from PyQt6.QtCore import (
    QCoreApplication,
    QEvent,
    QPoint,
    QRect,
    QSettings,
    Qt,
    pyqtSignal,
)
from PyQt6.QtGui import QColor, QPainter, QPainterPath
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

logger = logging.getLogger(__name__)


class TourStepPosition(Enum):
    """Position of the tour step popup relative to the highlighted widget."""

    TOP = "top"
    BOTTOM = "bottom"
    LEFT = "left"
    RIGHT = "right"
    CENTER = "center"  # For welcome/finish screens


@dataclass
class TourStep:
    """A single step in the onboarding tour.

    Attributes:
        id: Unique identifier for this step
        title: Step title
        description: Step description/instructions
        widget_name: QObject name of the widget to highlight (None for overlay-only)
        position: Position of the popup relative to widget
        help_topic: Optional help topic for "Learn more"
        action_text: Custom text for the action button (default: "Next")
        can_skip: Whether this step can be skipped
    """

    id: str
    title: str
    description: str
    widget_name: str | None = None
    position: TourStepPosition = TourStepPosition.BOTTOM
    help_topic: str | None = None
    action_text: str = ""  # Empty = use default "Next"
    can_skip: bool = True


def _tr(source: str) -> str:
    """Translate a string in the OnboardingTour context."""
    return QCoreApplication.translate("OnboardingTour", source)


def get_default_tour_steps() -> list[TourStep]:
    """Create default onboarding tour steps with translated strings.

    Must be called after QApplication is created (not at module level).
    """
    return [
        TourStep(
            id="welcome",
            title=_tr("Welcome to PyGitMerge!"),
            description=(
                _tr("This short tour shows you the most important areas of the application.")
                + "\n\n"
                + _tr("You can click 'Skip' at any time to end the tour.")
            ),
            widget_name=None,
            position=TourStepPosition.CENTER,
            action_text=_tr("Let's go!"),
        ),
        TourStep(
            id="branch_panel",
            title=_tr("Branch Panel"),
            description=(
                _tr("Here you can see all branches of your repository.")
                + "\n\n"
                + _tr("Double-click to switch branches")
                + "\n"
                + _tr("Right-click to open the context menu")
                + "\n"
                + _tr("The current branch is shown in bold")
            ),
            widget_name="branchPanel",
            position=TourStepPosition.RIGHT,
            help_topic="features/branches",
        ),
        TourStep(
            id="history_tab",
            title=_tr("History Tab"),
            description=(
                _tr("The commit history shows all changes as a graph.")
                + "\n\n"
                + _tr("Click on a commit to see details")
                + "\n"
                + _tr("Right-click for actions like Cherry-Pick or Revert")
            ),
            widget_name="historyTab",
            position=TourStepPosition.TOP,
            help_topic="features/history",
        ),
        TourStep(
            id="changes_tab",
            title=_tr("Changes Tab"),
            description=(
                _tr("Here you can see all uncommitted changes.")
                + "\n\n"
                + _tr("Click '+' to stage files")
                + "\n"
                + _tr("Write a commit message and click 'Commit'")
                + "\n"
                + _tr("Shortcut: Ctrl+Enter to commit")
            ),
            widget_name="changesTab",
            position=TourStepPosition.TOP,
            help_topic="features/changes-view",
        ),
        TourStep(
            id="toolbar",
            title=_tr("Toolbar"),
            description=(
                _tr("Quick access to common actions:")
                + "\n\n"
                + "Pull (Ctrl+Shift+L)\n"
                + "Push (Ctrl+Shift+P)\n"
                + "Fetch\n"
                + "Stash (Ctrl+Shift+S)"
            ),
            widget_name="mainToolBar",
            position=TourStepPosition.BOTTOM,
            help_topic="keyboard-shortcuts",
        ),
        TourStep(
            id="finish",
            title=_tr("Ready to go!"),
            description=(
                _tr("You now know the most important areas of PyGitMerge.")
                + "\n\n"
                + _tr("Tips:")
                + "\n"
                + _tr("Press F1 for help")
                + "\n\n"
                + _tr("Good luck with your projects!")
            ),
            widget_name=None,
            position=TourStepPosition.CENTER,
            action_text=_tr("Finish tour"),
        ),
    ]


class TourOverlay(QWidget):
    """Semi-transparent overlay that highlights a specific widget.

    Creates a dark overlay over the entire window with a "spotlight"
    cutout around the target widget.
    """

    clicked_outside = pyqtSignal()  # Emitted when user clicks outside the spotlight

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self._target_rect: QRect | None = None
        self._padding = 8

        # Allow mouse events but make the spotlight area clickable
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)

    def mousePressEvent(self, event) -> None:
        """Handle mouse press - allow clicks in spotlight area."""
        if self._target_rect and self._target_rect.contains(event.pos()):
            # Click is in the spotlight area - let it through to the widget below
            event.ignore()
        else:
            # Click is outside spotlight - consume the event (block it)
            self.clicked_outside.emit()
            event.accept()

    def set_target(self, widget: QWidget | None) -> None:
        """Set the widget to highlight.

        Args:
            widget: Widget to highlight, or None for full overlay
        """
        if widget:
            # Get widget rect in overlay coordinates
            global_pos = widget.mapToGlobal(QPoint(0, 0))
            local_pos = self.mapFromGlobal(global_pos)
            self._target_rect = QRect(
                local_pos.x() - self._padding,
                local_pos.y() - self._padding,
                widget.width() + 2 * self._padding,
                widget.height() + 2 * self._padding,
            )
        else:
            self._target_rect = None
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the overlay with spotlight cutout."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Create overlay path (full widget)
        overlay_path = QPainterPath()
        overlay_path.addRect(0, 0, self.width(), self.height())

        # If we have a target, cut out a rounded rect
        if self._target_rect:
            cutout_path = QPainterPath()
            cutout_path.addRoundedRect(
                self._target_rect.x(),
                self._target_rect.y(),
                self._target_rect.width(),
                self._target_rect.height(),
                12,
                12,
            )
            overlay_path = overlay_path.subtracted(cutout_path)

        # Draw semi-transparent overlay
        painter.fillPath(overlay_path, QColor(0, 0, 0, 160))

        # Draw highlight border around target
        if self._target_rect:
            painter.setPen(QColor(59, 130, 246))  # Blue border
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(self._target_rect, 12, 12)


class TourPopup(QFrame):
    """Popup widget showing tour step content.

    Signals:
        next_clicked: Emitted when next/action button is clicked
        skip_clicked: Emitted when skip button is clicked
        learn_more_clicked: Emitted when learn more is clicked (topic: str)
    """

    next_clicked = pyqtSignal()
    skip_clicked = pyqtSignal()
    learn_more_clicked = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("tourPopup")

        # Enable transparent background for rounded corners
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self._setup_ui()
        self._apply_styles()

    def _setup_ui(self) -> None:
        """Setup the popup UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # Title
        self._title_label = QLabel()
        self._title_label.setObjectName("tourTitle")
        font = self._title_label.font()
        font.setBold(True)
        font.setPointSize(12)
        self._title_label.setFont(font)
        layout.addWidget(self._title_label)

        # Description
        self._desc_label = QLabel()
        self._desc_label.setObjectName("tourDescription")
        self._desc_label.setWordWrap(True)
        self._desc_label.setMaximumWidth(350)
        layout.addWidget(self._desc_label)

        # Learn more link
        self._learn_more_btn = QPushButton(self.tr("Learn more..."))
        self._learn_more_btn.setObjectName("tourLearnMore")
        self._learn_more_btn.setFlat(True)
        self._learn_more_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._learn_more_btn.clicked.connect(self._on_learn_more)
        self._learn_more_btn.hide()
        layout.addWidget(self._learn_more_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        # Progress indicator
        self._progress_label = QLabel()
        self._progress_label.setObjectName("tourProgress")
        layout.addWidget(self._progress_label)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)

        self._skip_btn = QPushButton(self.tr("Skip"))
        self._skip_btn.setObjectName("tourSkipButton")
        self._skip_btn.clicked.connect(self.skip_clicked.emit)
        button_layout.addWidget(self._skip_btn)

        button_layout.addStretch()

        self._next_btn = QPushButton(self.tr("Next"))
        self._next_btn.setObjectName("tourNextButton")
        self._next_btn.clicked.connect(self.next_clicked.emit)
        button_layout.addWidget(self._next_btn)

        layout.addLayout(button_layout)

        self._help_topic: str | None = None

    def _apply_styles(self) -> None:
        """Apply popup styles."""
        # Note: background is drawn in paintEvent for proper rounded corners
        self.setStyleSheet("""
            QFrame#tourPopup {
                background-color: transparent;
                border: none;
            }
            QLabel#tourTitle {
                color: #1e293b;
                background: transparent;
            }
            QLabel#tourDescription {
                color: #475569;
                font-size: 10pt;
                line-height: 1.5;
                background: transparent;
            }
            QLabel#tourProgress {
                color: #94a3b8;
                font-size: 9pt;
                background: transparent;
            }
            QPushButton#tourLearnMore {
                color: #3b82f6;
                border: none;
                padding: 0;
                text-align: left;
                font-size: 9pt;
                background: transparent;
            }
            QPushButton#tourLearnMore:hover {
                color: #2563eb;
                text-decoration: underline;
            }
            QPushButton#tourNextButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 20px;
                font-weight: bold;
            }
            QPushButton#tourNextButton:hover {
                background-color: #2563eb;
            }
            QPushButton#tourSkipButton {
                background-color: transparent;
                color: #64748b;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton#tourSkipButton:hover {
                background-color: #f1f5f9;
            }
        """)

    def paintEvent(self, event) -> None:
        """Paint the popup with rounded corners and border."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw rounded rectangle background
        path = QPainterPath()
        path.addRoundedRect(1, 1, self.width() - 2, self.height() - 2, 12, 12)

        # Fill with white background
        painter.fillPath(path, QColor(255, 255, 255))

        # Draw blue border
        painter.setPen(QColor(59, 130, 246))  # #3b82f6
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(1, 1, self.width() - 2, self.height() - 2, 12, 12)

    def set_step(
        self,
        title: str,
        description: str,
        current: int,
        total: int,
        action_text: str = "",
        help_topic: str | None = None,
        can_skip: bool = True,
    ) -> None:
        """Set the popup content for a tour step.

        Args:
            title: Step title
            description: Step description
            current: Current step number (1-based)
            total: Total number of steps
            action_text: Text for the action button (empty = "Next")
            help_topic: Optional help topic
            can_skip: Whether skip button should be visible
        """
        self._title_label.setText(title)
        self._desc_label.setText(description)
        self._progress_label.setText(
            self.tr("Step {current} of {total}").format(current=current, total=total)
        )
        self._next_btn.setText(action_text or self.tr("Next"))
        self._skip_btn.setVisible(can_skip)

        self._help_topic = help_topic
        self._learn_more_btn.setVisible(help_topic is not None)

    def _on_learn_more(self) -> None:
        """Handle learn more click."""
        if self._help_topic:
            self.learn_more_clicked.emit(self._help_topic)


class OnboardingTour(QWidget):
    """Main onboarding tour controller.

    Manages the tour flow, overlay, and popup positioning.

    Signals:
        tour_completed: Emitted when tour is finished normally
        tour_skipped: Emitted when tour is skipped
        step_changed: Emitted when moving to a new step (step_index: int)
    """

    tour_completed = pyqtSignal()
    tour_skipped = pyqtSignal()
    step_changed = pyqtSignal(int)

    def __init__(
        self,
        main_window: QWidget,
        steps: list[TourStep] | None = None,
    ):
        """Initialize onboarding tour.

        Args:
            main_window: The main application window
            steps: Tour steps (default: get_default_tour_steps())
        """
        super().__init__(main_window)
        self._main_window = main_window
        self._steps = steps or get_default_tour_steps()
        self._current_step = 0

        # Create overlay as child of main window
        self._overlay = TourOverlay(main_window)

        # Create popup as independent top-level window (no parent)
        # This allows it to remain enabled when main window is disabled
        self._popup = TourPopup()  # No parent!
        self._popup.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool  # Tool window stays on top of app windows
        )

        # Connect signals
        self._popup.next_clicked.connect(self._next_step)
        self._popup.skip_clicked.connect(self._skip_tour)
        self._popup.learn_more_clicked.connect(self._on_learn_more)
        self._overlay.clicked_outside.connect(self._on_overlay_clicked)

        # Initially hidden
        self._overlay.hide()
        self._popup.hide()

        # Install event filter for resize handling
        main_window.installEventFilter(self)

    def _on_overlay_clicked(self) -> None:
        """Handle click on overlay (outside spotlight)."""
        # Optional: could skip tour or show hint
        pass

    def start(self) -> None:
        """Start the onboarding tour."""
        logger.info("Starting onboarding tour")
        self._current_step = 0
        # Disable main window to prevent interaction during tour
        self._main_window.setEnabled(False)
        self._show_step()

    def stop(self) -> None:
        """Stop the tour without completing."""
        self._overlay.hide()
        self._popup.hide()
        # Re-enable main window
        self._main_window.setEnabled(True)
        self._popup.close()  # Close top-level window

    def cleanup(self) -> None:
        """Clean up tour resources."""
        self.stop()
        self._popup.deleteLater()

    def _show_step(self) -> None:
        """Show the current tour step."""
        if self._current_step >= len(self._steps):
            self._complete_tour()
            return

        step = self._steps[self._current_step]
        logger.info(f"Showing tour step: {step.id}")

        # Resize overlay to cover main window
        self._overlay.setGeometry(self._main_window.rect())
        self._overlay.show()
        self._overlay.raise_()

        # Find and highlight target widget
        target_widget = None
        if step.widget_name:
            target_widget = self._main_window.findChild(QWidget, step.widget_name)
            if not target_widget:
                logger.warning(f"Tour target widget not found: {step.widget_name}")

        self._overlay.set_target(target_widget)

        # Update popup content
        self._popup.set_step(
            title=step.title,
            description=step.description,
            current=self._current_step + 1,
            total=len(self._steps),
            action_text=step.action_text,
            help_topic=step.help_topic,
            can_skip=step.can_skip,
        )

        # Position popup
        self._position_popup(target_widget, step.position)

        self._popup.show()
        self._popup.raise_()

        self.step_changed.emit(self._current_step)

    def _position_popup(
        self,
        target: QWidget | None,
        position: TourStepPosition,
    ) -> None:
        """Position the popup relative to the target widget.

        Args:
            target: Target widget (None for center)
            position: Desired position
        """
        self._popup.adjustSize()
        popup_size = self._popup.sizeHint()
        window_rect = self._main_window.rect()
        window_global = self._main_window.mapToGlobal(QPoint(0, 0))

        if target is None or position == TourStepPosition.CENTER:
            # Center in window
            x = (window_rect.width() - popup_size.width()) // 2
            y = (window_rect.height() - popup_size.height()) // 2
        else:
            # Position relative to target
            target_global = target.mapToGlobal(QPoint(0, 0))
            target_local = self._main_window.mapFromGlobal(target_global)
            target_rect = QRect(target_local, target.size())

            margin = 20

            if position == TourStepPosition.BOTTOM:
                x = target_rect.center().x() - popup_size.width() // 2
                y = target_rect.bottom() + margin
            elif position == TourStepPosition.TOP:
                x = target_rect.center().x() - popup_size.width() // 2
                y = target_rect.top() - popup_size.height() - margin
            elif position == TourStepPosition.LEFT:
                x = target_rect.left() - popup_size.width() - margin
                y = target_rect.center().y() - popup_size.height() // 2
            elif position == TourStepPosition.RIGHT:
                x = target_rect.right() + margin
                y = target_rect.center().y() - popup_size.height() // 2
            else:
                x = target_rect.center().x() - popup_size.width() // 2
                y = target_rect.bottom() + margin

            # Keep popup within window bounds
            x = max(margin, min(x, window_rect.width() - popup_size.width() - margin))
            y = max(margin, min(y, window_rect.height() - popup_size.height() - margin))

        # Convert to global coordinates since popup is a top-level window
        global_x = window_global.x() + x
        global_y = window_global.y() + y
        self._popup.move(global_x, global_y)

    def _next_step(self) -> None:
        """Move to the next tour step."""
        self._current_step += 1
        if self._current_step >= len(self._steps):
            self._complete_tour()
        else:
            self._show_step()

    def _skip_tour(self) -> None:
        """Skip the remaining tour."""
        logger.info("Tour skipped")
        self._overlay.hide()
        self._popup.hide()
        # Re-enable main window
        self._main_window.setEnabled(True)
        self.tour_skipped.emit()

    def _complete_tour(self) -> None:
        """Complete the tour."""
        logger.info("Tour completed")
        self._overlay.hide()
        self._popup.hide()
        # Re-enable main window
        self._main_window.setEnabled(True)
        self.tour_completed.emit()

    def _on_learn_more(self, topic: str) -> None:
        """Handle learn more click."""
        from pygitmerge.ui.help_dialog import HelpDialog

        HelpDialog.show_topic(topic, parent=self._main_window)

    def eventFilter(self, obj, event) -> bool:
        """Handle main window resize and activation."""
        if obj == self._main_window:
            if event.type() == QEvent.Type.Resize:
                if self._overlay.isVisible():
                    self._overlay.setGeometry(self._main_window.rect())
                    # Reposition popup
                    if self._current_step < len(self._steps):
                        step = self._steps[self._current_step]
                        target = None
                        if step.widget_name:
                            target = self._main_window.findChild(QWidget, step.widget_name)
                        self._overlay.set_target(target)
                        self._position_popup(target, step.position)

            elif event.type() == QEvent.Type.WindowActivate:
                # When main window gets focus while tour is active,
                # bring popup back to front (fixes Linux WM issues)
                if self._overlay.isVisible() and self._popup.isVisible():
                    self._popup.raise_()
                    self._popup.activateWindow()

        return super().eventFilter(obj, event)


def should_show_onboarding() -> bool:
    """Check if onboarding tour should be shown.

    Returns True if this is a first run or user hasn't completed the tour.
    """
    settings = QSettings("PyGitMerge", "PyGitMerge")
    return not settings.value("onboarding/tour_completed", False, type=bool)


def mark_onboarding_completed() -> None:
    """Mark the onboarding tour as completed."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("onboarding/tour_completed", True)


def reset_onboarding() -> None:
    """Reset onboarding state (for testing)."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("onboarding/tour_completed", False)
