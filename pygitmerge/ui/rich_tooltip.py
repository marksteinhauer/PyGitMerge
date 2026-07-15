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
Rich Tooltip Widget for PyGitMerge.

Provides enhanced tooltips with:
- Rich text formatting
- "Learn more" links to documentation
- Keyboard shortcut display
- Optional icons and visual indicators
"""

import logging

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QCursor, QEnterEvent
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from PyQt6.sip import isdeleted

logger = logging.getLogger(__name__)


class RichTooltip(QFrame):
    """A rich tooltip with formatted text and action links.

    Features:
    - Title and description text
    - Optional keyboard shortcut display
    - "Learn more" link to documentation
    - Auto-hide on mouse leave
    - Follows cursor position

    Signals:
        learn_more_clicked: Emitted when "Learn more" is clicked (topic: str)
        dismissed: Emitted when tooltip is dismissed
    """

    learn_more_clicked = pyqtSignal(str)  # help_topic
    dismissed = pyqtSignal()

    # Singleton tracking for active tooltip
    _active_tooltip: "RichTooltip | None" = None

    def __init__(
        self,
        title: str,
        description: str,
        shortcut: str | None = None,
        help_topic: str | None = None,
        parent: QWidget | None = None,
    ):
        """Initialize rich tooltip.

        Args:
            title: Tooltip title (bold)
            description: Tooltip description text
            shortcut: Optional keyboard shortcut to display
            help_topic: Optional help topic for "Learn more" link
            parent: Parent widget
        """
        super().__init__(parent)
        self._title = title
        self._description = description
        self._shortcut = shortcut
        self._help_topic = help_topic

        self._setup_ui()
        self._apply_styles()

        # Window flags for tooltip behavior
        self.setWindowFlags(
            Qt.WindowType.ToolTip
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        # Auto-hide timer
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self._on_hide_timeout)

    def _setup_ui(self) -> None:
        """Setup the tooltip UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        # Title
        title_label = QLabel(self._title)
        title_label.setObjectName("tooltipTitle")
        font = title_label.font()
        font.setBold(True)
        font.setPointSize(10)
        title_label.setFont(font)
        layout.addWidget(title_label)

        # Description
        desc_label = QLabel(self._description)
        desc_label.setObjectName("tooltipDescription")
        desc_label.setWordWrap(True)
        desc_label.setMinimumWidth(200)
        desc_label.setMaximumWidth(350)
        layout.addWidget(desc_label)

        # Shortcut (if provided)
        if self._shortcut:
            shortcut_layout = QHBoxLayout()
            shortcut_layout.setSpacing(4)

            shortcut_label = QLabel(QApplication.translate("RichTooltip", "Shortcut:"))
            shortcut_label.setObjectName("tooltipShortcutLabel")
            shortcut_layout.addWidget(shortcut_label)

            kbd_label = QLabel(self._shortcut)
            kbd_label.setObjectName("tooltipKbd")
            shortcut_layout.addWidget(kbd_label)

            shortcut_layout.addStretch()
            layout.addLayout(shortcut_layout)

        # Learn more link (if help topic provided)
        if self._help_topic:
            learn_more_btn = QPushButton(QApplication.translate("RichTooltip", "Learn more..."))
            learn_more_btn.setObjectName("tooltipLearnMore")
            learn_more_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            learn_more_btn.setFlat(True)
            learn_more_btn.clicked.connect(self._on_learn_more_clicked)
            layout.addWidget(learn_more_btn, alignment=Qt.AlignmentFlag.AlignLeft)

    def _apply_styles(self) -> None:
        """Apply tooltip styles.

        Styles are now defined in theme QSS files. This method just ensures
        the tooltip has the correct window flags and auto-fill behavior.
        """
        self.setAutoFillBackground(True)

    def _on_learn_more_clicked(self) -> None:
        """Handle learn more click."""
        if self._help_topic:
            self.learn_more_clicked.emit(self._help_topic)
            self.hide()

    def _on_hide_timeout(self) -> None:
        """Handle hide timeout."""
        self.hide()
        self.dismissed.emit()

    def show_at_cursor(self, delay_hide_ms: int = 5000) -> None:
        """Show tooltip at current cursor position.

        Args:
            delay_hide_ms: Time in ms before auto-hide (0 = no auto-hide)
        """
        # Hide any existing tooltip (check if it still exists first)
        if RichTooltip._active_tooltip and RichTooltip._active_tooltip != self:
            try:
                if not isdeleted(RichTooltip._active_tooltip):
                    RichTooltip._active_tooltip.hide()
            except RuntimeError:
                pass  # Object was already deleted
            RichTooltip._active_tooltip = None

        RichTooltip._active_tooltip = self

        # Wayland fix: Ensure we have a valid transient parent
        # Without this, Wayland refuses to create the popup window with error:
        # "qt.qpa.wayland: Failed to create popup. Ensure popup has a transientParent set"
        if not self.parent():
            active_window = QApplication.activeWindow()
            if active_window:
                # Re-parent to the active window for Wayland compatibility
                self.setParent(active_window)
                # Re-apply window flags (setParent resets them)
                self.setWindowFlags(
                    Qt.WindowType.ToolTip
                    | Qt.WindowType.FramelessWindowHint
                    | Qt.WindowType.WindowStaysOnTopHint
                )
                self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
                self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        # Recalculate size based on content
        self.adjustSize()

        # Position near cursor
        cursor_pos = QCursor.pos()
        self.move(cursor_pos.x() + 15, cursor_pos.y() + 15)

        # Ensure tooltip stays on screen
        screen = QApplication.screenAt(cursor_pos)
        if screen:
            screen_geo = screen.availableGeometry()

            # Need to re-check geometry after adjustSize
            self.adjustSize()
            tooltip_width = self.sizeHint().width()
            tooltip_height = self.sizeHint().height()

            new_x = cursor_pos.x() + 15
            new_y = cursor_pos.y() + 15

            # Adjust if going off right edge
            if new_x + tooltip_width > screen_geo.right():
                new_x = cursor_pos.x() - tooltip_width - 15

            # Adjust if going off bottom edge
            if new_y + tooltip_height > screen_geo.bottom():
                new_y = cursor_pos.y() - tooltip_height - 15

            self.move(new_x, new_y)

        self.show()
        self.raise_()

        # Start auto-hide timer
        if delay_hide_ms > 0:
            self._hide_timer.start(delay_hide_ms)

    def enterEvent(self, event: QEnterEvent) -> None:
        """Stop hide timer when mouse enters."""
        self._hide_timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        """Start hide timer when mouse leaves."""
        self._hide_timer.start(500)  # Short delay before hide
        super().leaveEvent(event)

    @classmethod
    def hide_active(cls) -> None:
        """Hide any active tooltip."""
        if cls._active_tooltip:
            try:
                if not isdeleted(cls._active_tooltip):
                    cls._active_tooltip.hide()
            except RuntimeError:
                pass  # Object was already deleted
            cls._active_tooltip = None


class TooltipMixin:
    """Mixin class to add rich tooltip support to widgets.

    Usage:
        class MyButton(QPushButton, TooltipMixin):
            def __init__(self):
                super().__init__()
                self.setup_rich_tooltip(
                    title="My Button",
                    description="Does something useful",
                    shortcut="Ctrl+M",
                    help_topic="features/my-feature"
                )
    """

    _rich_tooltip: RichTooltip | None = None
    _tooltip_show_timer: QTimer | None = None

    def setup_rich_tooltip(
        self,
        title: str,
        description: str,
        shortcut: str | None = None,
        help_topic: str | None = None,
        show_delay_ms: int = 700,
    ) -> None:
        """Setup rich tooltip for this widget.

        Args:
            title: Tooltip title
            description: Tooltip description
            shortcut: Optional keyboard shortcut
            help_topic: Optional help topic for "Learn more"
            show_delay_ms: Delay before showing tooltip
        """
        # Use widget's window as parent for Wayland compatibility
        parent_window = self.window() if hasattr(self, "window") else None

        self._rich_tooltip = RichTooltip(
            title=title,
            description=description,
            shortcut=shortcut,
            help_topic=help_topic,
            parent=parent_window,
        )

        # Connect learn more to help dialog
        self._rich_tooltip.learn_more_clicked.connect(self._on_tooltip_learn_more)

        # Setup show delay timer
        self._tooltip_show_timer = QTimer()
        self._tooltip_show_timer.setSingleShot(True)
        self._tooltip_show_timer.setInterval(show_delay_ms)
        self._tooltip_show_timer.timeout.connect(self._show_rich_tooltip)

        # Disable standard tooltip
        if hasattr(self, "setToolTip"):
            self.setToolTip("")

    def _show_rich_tooltip(self) -> None:
        """Show the rich tooltip."""
        if self._rich_tooltip:
            try:
                if not isdeleted(self._rich_tooltip):
                    self._rich_tooltip.show_at_cursor()
            except RuntimeError:
                pass  # Object was deleted

    def _on_tooltip_learn_more(self, topic: str) -> None:
        """Handle learn more click - open help dialog."""
        from pygitmerge.ui.help_dialog import HelpDialog

        # Find main window
        widget = self
        while widget.parent():
            widget = widget.parent()

        HelpDialog.show_topic(topic, parent=widget)

    def enterEvent(self, event: QEnterEvent) -> None:
        """Start tooltip timer on mouse enter."""
        if self._tooltip_show_timer:
            self._tooltip_show_timer.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        """Cancel tooltip on mouse leave."""
        if self._tooltip_show_timer:
            self._tooltip_show_timer.stop()
        if self._rich_tooltip:
            # Short delay before hiding to allow moving to tooltip
            QTimer.singleShot(100, self._check_hide_tooltip)
        super().leaveEvent(event)

    def _check_hide_tooltip(self) -> None:
        """Check if tooltip should be hidden."""
        if self._rich_tooltip:
            try:
                if not isdeleted(self._rich_tooltip) and not self._rich_tooltip.underMouse():
                    self._rich_tooltip.hide()
            except RuntimeError:
                pass  # Object was deleted


def create_rich_tooltip(
    widget: QWidget,
    title: str,
    description: str,
    shortcut: str | None = None,
    help_topic: str | None = None,
) -> RichTooltip:
    """Create and attach a rich tooltip to a widget.

    This is a convenience function for widgets that don't use the mixin.

    Args:
        widget: Widget to attach tooltip to
        title: Tooltip title
        description: Tooltip description
        shortcut: Optional keyboard shortcut
        help_topic: Optional help topic

    Returns:
        The created RichTooltip instance
    """
    # Use widget's window as parent for Wayland compatibility
    # Wayland requires popups to have a transient parent
    parent_window = widget.window() if widget else None

    tooltip = RichTooltip(
        title=title,
        description=description,
        shortcut=shortcut,
        help_topic=help_topic,
        parent=parent_window,
    )

    # Store reference on widget
    widget._rich_tooltip = tooltip

    # Helper to safely call tooltip methods (object may be deleted)
    def safe_show():
        try:
            if not isdeleted(tooltip):
                tooltip.show_at_cursor()
        except RuntimeError:
            pass  # Object was deleted

    def safe_hide():
        try:
            if not isdeleted(tooltip) and not tooltip.underMouse():
                tooltip.hide()
        except RuntimeError:
            pass  # Object was deleted

    # Create show timer
    show_timer = QTimer()
    show_timer.setSingleShot(True)
    show_timer.setInterval(700)
    show_timer.timeout.connect(safe_show)
    widget._tooltip_show_timer = show_timer

    # Patch enter/leave events
    original_enter = widget.enterEvent
    original_leave = widget.leaveEvent

    def new_enter(event):
        show_timer.start()
        original_enter(event)

    def new_leave(event):
        show_timer.stop()
        QTimer.singleShot(100, safe_hide)
        original_leave(event)

    widget.enterEvent = new_enter
    widget.leaveEvent = new_leave

    # Disable standard tooltip completely
    # For QToolButton, we need to disable the tooltip from the widget itself
    widget.setToolTip("")

    # Also check for associated QAction (QToolButton uses action's tooltip)
    if hasattr(widget, "defaultAction"):
        action = widget.defaultAction()
        if action:
            action.setToolTip("")

    # Install event filter to block native tooltip events
    from PyQt6.QtCore import QEvent, QObject

    class TooltipBlocker(QObject):
        def eventFilter(self, obj, event):
            # Block native tooltip event, pass through everything else
            return event.type() == QEvent.Type.ToolTip

    blocker = TooltipBlocker(widget)
    widget.installEventFilter(blocker)
    widget._tooltip_blocker = blocker  # Keep reference

    # Connect learn more
    def on_learn_more(topic):
        from pygitmerge.ui.help_dialog import HelpDialog

        parent = widget.window()
        HelpDialog.show_topic(topic, parent=parent)

    tooltip.learn_more_clicked.connect(on_learn_more)

    return tooltip
