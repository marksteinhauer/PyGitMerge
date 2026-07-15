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
Collapsible QSplitter with visual collapsed state.

Provides a QSplitter that automatically collapses panels to a thin strip
when resized below a threshold, with a visual indicator to expand them again.
"""

from PyQt6.QtCore import QCoreApplication, QEvent, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPainter
from PyQt6.QtWidgets import QSizePolicy, QSplitter, QWidget


class CollapsedPanel(QWidget):
    """
    Visual indicator for a collapsed splitter panel.

    Shows as a thin strip with text and icon, clickable to expand.
    Orientation adapts based on splitter type (horizontal/vertical).
    """

    clicked = pyqtSignal()

    def __init__(
        self,
        title: str,
        icon: str = "",
        orientation: Qt.Orientation = Qt.Orientation.Horizontal,
        parent: QWidget | None = None,
    ):
        """
        Initialize collapsed panel.

        Args:
            title: Panel title text
            icon: Optional icon/emoji to display
            orientation: Splitter orientation (Horizontal = vertical strip, Vertical = horizontal strip)
            parent: Parent widget
        """
        super().__init__(parent)
        self._title = title
        self._icon = icon
        self._orientation = orientation

        # Set object name for QSS styling
        self.setObjectName("CollapsedPanel")

        if orientation == Qt.Orientation.Horizontal:
            # Horizontal splitter → Vertical collapsed strip (28px wide)
            self.setFixedWidth(28)
            self.setMinimumHeight(100)
            # Ensure splitter can't shrink us horizontally
            self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        else:
            # Vertical splitter → Horizontal collapsed strip (28px high)
            self.setFixedHeight(28)
            self.setMinimumWidth(100)
            # Ensure splitter can't shrink us vertically
            self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(
            QCoreApplication.translate("CollapsibleSplitter", "Click to expand {0}").format(title)
        )

        # Ensure widget receives mouse events and respects QSS styling
        self.setAutoFillBackground(True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

    def sizeHint(self) -> QSize:
        """Return the preferred size for the collapsed panel."""
        if self._orientation == Qt.Orientation.Horizontal:
            # Horizontal splitter → Vertical strip (28px wide, flexible height)
            return QSize(28, 100)
        else:
            # Vertical splitter → Horizontal strip (flexible width, 28px high)
            return QSize(100, 28)

    def paintEvent(self, event) -> None:
        """Paint the collapsed panel indicator."""
        from PyQt6.QtWidgets import QStyle, QStyleOption

        # Let QSS handle the background
        opt = QStyleOption()
        opt.initFrom(self)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.style().drawPrimitive(QStyle.PrimitiveElement.PE_Widget, opt, painter, self)

        # Get text color from palette (respects QSS color property)
        text_color = self.palette().windowText().color()

        if self._orientation == Qt.Orientation.Horizontal:
            # Horizontal splitter → Vertical strip (icon top, text rotated)
            self._paint_vertical_strip(painter, text_color)
        else:
            # Vertical splitter → Horizontal strip (icon left, text horizontal)
            self._paint_horizontal_strip(painter, text_color)

    def _paint_vertical_strip(self, painter: QPainter, text_color) -> None:
        """Paint vertical collapsed strip for horizontal splitters."""
        # Draw icon at top if provided
        if self._icon:
            font = QFont(painter.font())
            font.setPointSize(14)
            painter.setFont(font)
            painter.setPen(text_color)
            icon_rect = self.rect().adjusted(0, 10, 0, -self.height() + 30)
            painter.drawText(icon_rect, Qt.AlignmentFlag.AlignCenter, self._icon)

        # Draw vertical text
        painter.save()
        painter.translate(self.width() // 2, self.height() - 10)
        painter.rotate(-90)

        font = QFont(painter.font())
        font.setPointSize(9)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(text_color)

        text_width = self.height() - 60  # Reserve space for icon
        painter.drawText(
            0,
            -6,
            text_width,
            20,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self._title,
        )

        painter.restore()

    def _paint_horizontal_strip(self, painter: QPainter, text_color) -> None:
        """Paint horizontal collapsed strip for vertical splitters."""
        # Draw icon at left if provided
        x_offset = 5
        if self._icon:
            font = QFont(painter.font())
            font.setPointSize(14)
            painter.setFont(font)
            painter.setPen(text_color)
            icon_rect = self.rect().adjusted(5, 0, -self.width() + 25, 0)
            painter.drawText(icon_rect, Qt.AlignmentFlag.AlignCenter, self._icon)
            x_offset = 30  # Space after icon

        # Draw horizontal text
        font = QFont(painter.font())
        font.setPointSize(9)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(text_color)

        text_rect = self.rect().adjusted(x_offset, 0, -5, 0)
        painter.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self._title,
        )

    def mousePressEvent(self, event) -> None:
        """Handle mouse click to expand."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class CollapsibleSplitter(QSplitter):
    """
    QSplitter with automatic collapse/expand behavior.

    Features:
    - Automatically collapses panels to 28px when resized below threshold (100px)
    - Shows visual CollapsedPanel indicator with icon and text
    - Click on collapsed panel to expand to default size
    - Emits signals when panels collapse/expand

    Signals:
        panel_collapsed(int): Emitted when a panel is collapsed (index)
        panel_expanded(int): Emitted when a panel is expanded (index)
    """

    panel_collapsed = pyqtSignal(int)  # Panel index
    panel_expanded = pyqtSignal(int)  # Panel index

    COLLAPSE_THRESHOLD = 100  # px - below this, panel collapses
    COLLAPSED_WIDTH = 28  # px - width of collapsed panel
    DEFAULT_EXPANDED_WIDTH = 250  # px - default width when expanding

    def __init__(
        self,
        orientation: Qt.Orientation = Qt.Orientation.Horizontal,
        parent: QWidget | None = None,
    ):
        """
        Initialize collapsible splitter.

        Args:
            orientation: Splitter orientation (Horizontal or Vertical)
            parent: Parent widget
        """
        super().__init__(orientation, parent)

        self._collapsed_panels: dict[int, tuple[QWidget, CollapsedPanel, int]] = {}
        # Stores: {index: (original_widget, collapsed_widget, original_size)}

        self._ignore_splitter_moved = False

        # Install event filter to handle clicks on collapsed panels
        self.installEventFilter(self)

        # Connect to splitter moved signal
        self.splitterMoved.connect(self._on_splitter_moved)

    def addWidget(
        self, widget: QWidget, panel_title: str = "", panel_icon: str = "", collapsible: bool = True
    ) -> None:
        """
        Add a widget to the splitter with collapse support.

        Args:
            widget: Widget to add
            panel_title: Title shown in collapsed state (default: widget objectName)
            panel_icon: Icon/emoji shown in collapsed state (default: "")
            collapsible: Whether this panel can be collapsed (default: True)
        """
        if not panel_title:
            panel_title = widget.objectName() or "Panel"

        # Store metadata on widget
        widget.setProperty("panel_title", panel_title)
        widget.setProperty("panel_icon", panel_icon)
        widget.setProperty("collapsible", collapsible)

        super().addWidget(widget)

    def _on_splitter_moved(self, pos: int, index: int) -> None:
        """
        Handle splitter movement to detect collapse/expand.

        Args:
            pos: New position of splitter handle
            index: Index of the splitter handle (0-based)
        """
        if self._ignore_splitter_moved:
            return

        # Use sizes() instead of widget.width()/height() for accurate values
        # widget geometry may not be updated yet when signal fires
        current_sizes = self.sizes()

        # Check panels on both sides of the moved handle
        # In Qt's splitterMoved, handle index N is between widget N-1 and widget N
        # So we check widgets at index-1 and index
        for widget_index in [index - 1, index]:
            if widget_index < 0 or widget_index >= self.count():
                continue

            widget = self.widget(widget_index)
            if not widget:
                continue

            # Get current size from sizes() array - more reliable than widget geometry
            if widget_index < len(current_sizes):
                current_size = current_sizes[widget_index]
            else:
                # Fallback to widget geometry
                if self.orientation() == Qt.Orientation.Horizontal:
                    current_size = widget.width()
                else:
                    current_size = widget.height()

            is_collapsed = widget_index in self._collapsed_panels

            # Check if panel is collapsible (default: True for backwards compatibility)
            is_collapsible = widget.property("collapsible")
            if is_collapsible is None:
                is_collapsible = True

            # Check for collapse condition (only if panel is collapsible)
            if is_collapsible and not is_collapsed and current_size < self.COLLAPSE_THRESHOLD:
                self._collapse_panel(widget_index)
            # Check for expand condition (manual drag to expand)
            elif is_collapsed and current_size > self.COLLAPSE_THRESHOLD:
                self._expand_panel(widget_index)

    def _collapse_panel(self, index: int) -> None:
        """
        Collapse a panel to thin strip with visual indicator.

        Args:
            index: Index of the panel to collapse
        """
        widget = self.widget(index)
        if not widget or index in self._collapsed_panels:
            return

        # Get current size before collapsing
        if self.orientation() == Qt.Orientation.Horizontal:
            original_size = widget.width()
        else:
            original_size = widget.height()

        # Ensure we remember a reasonable size for restoration (not the tiny pre-collapse size)
        if original_size < self.DEFAULT_EXPANDED_WIDTH:
            original_size = self.DEFAULT_EXPANDED_WIDTH

        # Create collapsed indicator with correct orientation
        panel_title = widget.property("panel_title") or widget.objectName() or "Panel"
        panel_icon = widget.property("panel_icon") or ""
        collapsed_widget = CollapsedPanel(panel_title, panel_icon, self.orientation(), self)
        collapsed_widget.clicked.connect(lambda idx=index: self._expand_panel(idx))

        # Store original widget and size
        self._collapsed_panels[index] = (widget, collapsed_widget, original_size)

        # Replace widget in splitter
        self._ignore_splitter_moved = True

        widget.hide()
        # Remove old widget from splitter first (shifts following widgets left)
        widget.setParent(None)
        # Now insert collapsed widget at the same index
        self.insertWidget(index, collapsed_widget)
        collapsed_widget.show()  # Explicitly show the collapsed panel

        # Set stretch factor to 0 for collapsed panel (prevents splitter from resizing it)
        self.setStretchFactor(index, 0)

        # Calculate new sizes based on current splitter size
        if self.orientation() == Qt.Orientation.Horizontal:
            total_size = self.width()
        else:
            total_size = self.height()

        # Create sizes array
        new_sizes = [0] * self.count()
        new_sizes[index] = self.COLLAPSED_WIDTH

        # Distribute remaining space to other panels
        remaining_size = total_size - self.COLLAPSED_WIDTH
        num_other_panels = self.count() - 1
        if num_other_panels > 0:
            for i in range(self.count()):
                if i != index:
                    new_sizes[i] = remaining_size // num_other_panels

        self.setSizes(new_sizes)

        # Force geometry update
        collapsed_widget.updateGeometry()
        self.updateGeometry()

        self._ignore_splitter_moved = False

        self.panel_collapsed.emit(index)

    def _expand_panel(self, index: int) -> None:
        """
        Expand a collapsed panel to its original size.

        Args:
            index: Index of the panel to expand
        """
        if index not in self._collapsed_panels:
            return

        original_widget, collapsed_widget, original_size = self._collapsed_panels[index]

        # Restore original widget
        self._ignore_splitter_moved = True
        collapsed_widget.hide()
        self.insertWidget(index, original_widget)
        # Remove collapsed indicator
        collapsed_widget.setParent(None)
        collapsed_widget.deleteLater()
        original_widget.show()

        # Set stretch factor to 1 (standard)
        self.setStretchFactor(index, 1)

        # Calculate proper sizes - take space from other panels
        if self.orientation() == Qt.Orientation.Horizontal:
            total_size = self.width()
        else:
            total_size = self.height()

        # Determine restore size (use original or default, but ensure it's reasonable)
        restore_size = (
            original_size
            if original_size >= self.COLLAPSE_THRESHOLD
            else self.DEFAULT_EXPANDED_WIDTH
        )

        # Ensure restore_size is not more than 50% of total
        max_restore_size = total_size // 2
        restore_size = min(restore_size, max_restore_size)

        # Ensure it's at least above threshold
        restore_size = max(restore_size, self.COLLAPSE_THRESHOLD + 50)

        # Distribute sizes: expanded panel gets restore_size, others share the rest
        sizes = [0] * self.count()
        remaining = total_size - restore_size
        other_count = self.count() - 1

        for i in range(self.count()):
            if i == index:
                sizes[i] = restore_size
            elif other_count > 0:
                sizes[i] = remaining // other_count

        self.setSizes(sizes)

        # Force geometry update
        original_widget.updateGeometry()
        self.updateGeometry()

        self._ignore_splitter_moved = False

        # Remove from collapsed dict
        del self._collapsed_panels[index]

        self.panel_expanded.emit(index)

    def is_panel_collapsed(self, index: int) -> bool:
        """
        Check if a panel is currently collapsed.

        Args:
            index: Index of the panel

        Returns:
            True if panel is collapsed, False otherwise
        """
        return index in self._collapsed_panels

    def expand_panel(self, index: int) -> None:
        """
        Programmatically expand a panel (public API).

        Args:
            index: Index of the panel to expand
        """
        self._expand_panel(index)

    def collapse_panel(self, index: int) -> None:
        """
        Programmatically collapse a panel (public API).

        Args:
            index: Index of the panel to collapse
        """
        self._collapse_panel(index)

    def toggle_panel(self, index: int) -> None:
        """
        Toggle a panel between collapsed and expanded state.

        Args:
            index: Index of the panel to toggle
        """
        if self.is_panel_collapsed(index):
            self.expand_panel(index)
        else:
            self.collapse_panel(index)

    def eventFilter(self, obj, event) -> bool:
        """
        Filter events to handle clicks on collapsed panels.

        QSplitter sometimes intercepts mouse events before they reach child widgets.
        This filter catches mouse press events and forwards them to collapsed panels.
        """
        if event.type() == QEvent.Type.MouseButtonPress:
            # Check if click is on a collapsed panel
            for index, (_, collapsed_widget, _) in self._collapsed_panels.items():
                if collapsed_widget.isVisible() and collapsed_widget.geometry().contains(
                    event.pos()
                ):
                    # Manually trigger expand
                    self._expand_panel(index)
                    return True  # Event handled

        return super().eventFilter(obj, event)
