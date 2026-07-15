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
Native Qt-based commit graph visualization using QGraphicsView.

This module provides a complete replacement for the WebEngine-based graph view,
using pure Qt/PyQt6 graphics with QGraphicsView and QGraphicsScene.

Features:
- Interactive zoom and pan
- Hover tooltips
- Export to PNG, SVG, clipboard
- Filters (search, branch type, date range, merges only)
- Two view modes: Classic and Story
- Git-Flow branch badges
- Dark/Light mode support
"""

import logging
from typing import TYPE_CHECKING

from PyQt6.QtCore import (
    QDate,
    Qt,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QGuiApplication,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QTransform,
)
from PyQt6.QtWidgets import (
    QCheckBox,
    QDateEdit,
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsPathItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsTextItem,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.merge_editor_components.colors import get_graph_colors
from pygitmerge.utils.gitflow_utils import detect_branch_type

if TYPE_CHECKING:
    from pygitmerge.models.commit import Commit

logger = logging.getLogger(__name__)

# Layout constants (matching WebEngine version)
LANE_WIDTH = 20
ROW_HEIGHT = 36
NODE_RADIUS = 5
LINE_WIDTH = 2
PADDING_LEFT = 15
PADDING_TOP = 10
BADGE_HEIGHT = 20
BADGE_RADIUS = 8


# Theme-aware color functions (follows THEME_GUIDELINES.md)
def _get_colors():
    """Get branch colors from centralized theme-aware helper."""
    return get_graph_colors().COLORS


def _get_branch_type_colors():
    """Get Git-Flow branch type colors from centralized theme-aware helper."""
    colors = get_graph_colors().COLORS
    # Use consistent semantic mapping: main=0, develop=1, feature=2, etc.
    return {
        "main": colors[0],  # Green (main branch)
        "master": colors[0],  # Green (same as main)
        "develop": colors[1],  # Blue
        "feature": colors[2],  # Orange
        "release": colors[4],  # Purple
        "hotfix": colors[3],  # Pink (for urgency)
        "bugfix": colors[6],  # Brown
        "support": colors[7],  # Blue Grey
        "other": colors[7],  # Blue Grey
        "default": colors[7],  # Blue Grey
    }


# Git-Flow branch type icons
BRANCH_TYPE_ICONS = {
    "main": "⭐",
    "master": "⭐",
    "develop": "🔧",
    "feature": "✨",
    "release": "🚀",
    "hotfix": "🔥",
    "bugfix": "🐛",
    "support": "🛠️",
    "other": "📌",
    "default": "📌",
}

# Story type colors
STORY_TYPE_COLORS = {
    "feature": QColor("#9C27B0"),  # Purple
    "bugfix": QColor("#E91E63"),  # Pink
    "hotfix": QColor("#F44336"),  # Red
    "release": QColor("#FF9800"),  # Orange
    "default": QColor("#607D8B"),  # Blue Grey
}


class CommitGraphicsItem(QGraphicsEllipseItem):
    """Graphics item representing a commit node."""

    def __init__(self, commit, lane: int, row: int, color: QColor, is_merge: bool):
        super().__init__(-NODE_RADIUS, -NODE_RADIUS, NODE_RADIUS * 2, NODE_RADIUS * 2)
        self.commit = commit
        self.lane = lane
        self.row = row
        self.color = color
        self.is_merge = is_merge

        # Set up appearance
        self.setBrush(QBrush(color))
        self.setPen(QPen(Qt.PenStyle.NoPen))
        self.setZValue(10)  # Nodes above edges

        # Enable hover events
        self.setAcceptHoverEvents(True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Draw merge indicator
        if is_merge:
            # Add outer ring for merge commits
            self.setPen(QPen(color.darker(110), 2))
            self.setBrush(QBrush(color))

    def hoverEnterEvent(self, event):
        """Handle hover enter - show highlight."""
        super().hoverEnterEvent(event)
        # Add highlight ring
        self.setPen(QPen(QColor("#FFD700"), 2))
        self.update()

    def hoverLeaveEvent(self, event):
        """Handle hover leave - remove highlight."""
        super().hoverLeaveEvent(event)
        if self.is_merge:
            self.setPen(QPen(self.color.darker(110), 2))
        else:
            self.setPen(QPen(Qt.PenStyle.NoPen))
        self.update()


class CommitGraphScene(QGraphicsScene):
    """Graphics scene for rendering commit graph."""

    commitClicked = pyqtSignal(str)  # SHA
    commitDoubleClicked = pyqtSignal(str)  # SHA
    commitRightClicked = pyqtSignal(str)  # SHA

    def __init__(self, parent=None):
        super().__init__(parent)
        self._commits = []
        self._graph = None
        self._branches = {}
        self._is_dark_mode = False
        self._commit_items = {}  # SHA -> CommitGraphicsItem
        self._view_mode = "classic"  # classic or story
        self._stories = []
        self._collapsed_stories = set()

    def set_dark_mode(self, dark: bool):
        """Set dark mode."""
        self._is_dark_mode = dark
        bg_color = QColor("#1e1e1e") if dark else QColor("#ffffff")
        self.setBackgroundBrush(QBrush(bg_color))

    def set_commits(self, commits: list, graph, branches: dict = None):
        """Set commits and graph data to display."""
        self._commits = commits
        self._graph = graph
        self._branches = branches or {}
        self._build_scene()

    def set_view_mode(self, mode: str):
        """Set view mode (classic or story)."""
        self._view_mode = mode
        self._build_scene()

    def _build_scene(self):
        """Build the complete scene with all graphics items."""
        self.clear()
        self._commit_items.clear()

        if not self._commits or not self._graph:
            return

        # Draw edges first (below nodes)
        self._draw_edges()

        # Draw nodes and labels
        self._draw_nodes()

    def _draw_edges(self):
        """Draw all edges (connections between commits)."""
        if not self._graph or not self._graph.edges:
            return

        for edge in self._graph.edges:
            colors = _get_colors()
            color = colors[edge.color_index % len(colors)]
            pen = QPen(color, LINE_WIDTH, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)

            x1 = self._lane_to_x(edge.from_lane)
            y1 = self._row_to_y(edge.from_row)
            x2 = self._lane_to_x(edge.to_lane)
            y2 = self._row_to_y(edge.to_row)

            if edge.from_lane == edge.to_lane:
                # Straight vertical line
                line = QGraphicsLineItem(x1, y1, x2, y2)
                line.setPen(pen)
                line.setZValue(1)
                self.addItem(line)
            else:
                # Diagonal - use smooth bezier curve
                path = QPainterPath()
                path.moveTo(x1, y1)
                mid_y = (y1 + y2) / 2
                path.cubicTo(x1, mid_y, x2, mid_y, x2, y2)

                path_item = QGraphicsPathItem(path)
                path_item.setPen(pen)
                path_item.setZValue(1)
                self.addItem(path_item)

    def _draw_nodes(self):
        """Draw all commit nodes and labels."""
        if not self._commits or not self._graph:
            return

        for _i, commit in enumerate(self._commits):
            node = self._graph.get_node(commit.sha)
            if not node:
                continue

            lane = node.lane
            row = node.row
            colors = _get_colors()
            color = colors[lane % len(colors)]
            is_merge = node.is_merge

            # Create commit node
            x = self._lane_to_x(lane)
            y = self._row_to_y(row)

            node_item = CommitGraphicsItem(commit, lane, row, color, is_merge)
            node_item.setPos(x, y)
            node_item.setToolTip(self._build_tooltip(commit))
            self.addItem(node_item)
            self._commit_items[commit.sha] = node_item

            # Draw text labels (SHA, author, message)
            text_x = PADDING_LEFT + ((self._graph.max_lanes + 1) * LANE_WIDTH) + 10
            current_x = text_x

            # Draw branch badges
            if commit.sha in self._branches:
                for branch in self._branches[commit.sha]:
                    badge_item = self._create_branch_badge(branch, current_x, y)
                    if badge_item:
                        self.addItem(badge_item)
                        current_x += badge_item.boundingRect().width() + 5

            # Draw SHA
            sha_text = QGraphicsTextItem(commit.sha[:7])
            sha_text.setDefaultTextColor(
                QColor("#e0e0e0") if self._is_dark_mode else QColor("#333333")
            )
            sha_text.setFont(QFont("monospace", 10))
            sha_text.setPos(current_x, y - 8)
            sha_text.setZValue(5)
            sha_text.setAcceptedMouseButtons(Qt.MouseButton.NoButton)  # Event-transparent
            self.addItem(sha_text)
            current_x += 70

            # Draw author
            if commit.author:
                author_name = (
                    commit.author.name if hasattr(commit.author, "name") else str(commit.author)
                )
                if len(author_name) > 12:
                    author_name = author_name[:12] + "…"
                author_text = QGraphicsTextItem(author_name)
                author_text.setDefaultTextColor(
                    QColor("#888888") if self._is_dark_mode else QColor("#999999")
                )
                author_text.setFont(QFont("sans-serif", 9))
                author_text.setPos(current_x, y - 8)
                author_text.setZValue(5)
                author_text.setAcceptedMouseButtons(Qt.MouseButton.NoButton)  # Event-transparent
                self.addItem(author_text)
                current_x += 90

            # Draw message (truncated)
            message = commit.message.split("\n")[0] if commit.message else ""
            if len(message) > 60:
                message = message[:60] + "..."
            msg_text = QGraphicsTextItem(message)
            msg_text.setDefaultTextColor(
                QColor("#a0a0a0") if self._is_dark_mode else QColor("#666666")
            )
            msg_text.setFont(QFont("sans-serif", 10))
            msg_text.setPos(current_x, y - 8)
            msg_text.setZValue(5)
            msg_text.setAcceptedMouseButtons(Qt.MouseButton.NoButton)  # Event-transparent
            self.addItem(msg_text)

    def _create_branch_badge(self, branch, x: float, y: float):
        """Create a branch badge graphics item."""
        # Get branch info
        if isinstance(branch, dict):
            branch_name = branch.get("name", "")
            branch_type = branch.get("type")
        else:
            branch_name = str(branch)
            branch_type = None

        if not branch_type:
            branch_info = detect_branch_type(branch_name)
            branch_type = branch_info["type"]

        # Get colors and icons
        branch_type_colors = _get_branch_type_colors()
        bg_color = branch_type_colors.get(branch_type, branch_type_colors["default"])
        icon = BRANCH_TYPE_ICONS.get(branch_type, BRANCH_TYPE_ICONS["default"])

        # Shorten branch name
        display_name = self._get_short_branch_name(branch_name)
        text = f"{icon} {display_name}"

        # Create badge
        badge_text = QGraphicsTextItem(text)
        badge_text.setDefaultTextColor(QColor("#ffffff"))
        badge_text.setFont(QFont("sans-serif", 9))

        # Create background rectangle
        text_width = badge_text.boundingRect().width()
        badge_width = text_width + 10

        # Create rect at (0,0) in item coordinates, then position the item in scene
        badge_bg = QGraphicsRectItem(0, -BADGE_HEIGHT / 2, badge_width, BADGE_HEIGHT)
        badge_bg.setPos(x, y)  # Position in scene coordinates
        badge_bg.setBrush(QBrush(bg_color))
        badge_bg.setPen(QPen(Qt.PenStyle.NoPen))
        badge_bg.setZValue(8)
        badge_bg.setAcceptedMouseButtons(Qt.MouseButton.NoButton)  # Event-transparent

        # Set text as child of badge_bg and position RELATIVE to parent
        badge_text.setParentItem(badge_bg)
        # Calculate vertical centering: Badge rect is from -BADGE_HEIGHT/2 to +BADGE_HEIGHT/2 (centered at Y=0)
        # We need to position the text so its center is at Y=0
        # Text bounding rect center is at: top() + height()/2
        # To center: y_offset + (top() + height()/2) = 0, therefore y_offset = -(top() + height()/2)
        text_rect = badge_text.boundingRect()
        y_offset = -(text_rect.top() + text_rect.height() / 2)
        badge_text.setPos(5, y_offset)  # Relative to badge_bg: 5px from left, vertically centered
        badge_text.setZValue(9)
        badge_text.setAcceptedMouseButtons(Qt.MouseButton.NoButton)  # Event-transparent

        return badge_bg

    def _get_short_branch_name(self, branch_name: str) -> str:
        """Get shortened branch name for display."""
        prefixes = [
            "feature/",
            "release/",
            "hotfix/",
            "bugfix/",
            "support/",
            "feat/",
            "fix/",
            "bug/",
            "rel/",
        ]
        for prefix in prefixes:
            if branch_name.lower().startswith(prefix):
                return branch_name[len(prefix) :]
        return branch_name

    def _build_tooltip(self, commit) -> str:
        """Build tooltip text for a commit."""
        message = commit.message if commit.message else "No message"
        if len(message) > 200:
            message = message[:200] + "..."
        author = commit.author.name if hasattr(commit.author, "name") else str(commit.author)
        date = (
            commit.author.timestamp.strftime("%Y-%m-%d %H:%M")
            if hasattr(commit.author, "timestamp") and commit.author.timestamp
            else "Unknown date"
        )
        return f"{commit.sha[:7]}\n{message}\n\n{author} - {date}"

    def _lane_to_x(self, lane: int) -> float:
        """Convert lane index to x coordinate."""
        return PADDING_LEFT + (lane * LANE_WIDTH) + (LANE_WIDTH / 2)

    def _row_to_y(self, row: int) -> float:
        """Convert row index to y coordinate."""
        return PADDING_TOP + (row * ROW_HEIGHT) + (ROW_HEIGHT / 2)

    def mousePressEvent(self, event):
        """Handle mouse press for commit selection."""
        item = self.itemAt(event.scenePos(), QTransform())
        if isinstance(item, CommitGraphicsItem):
            if event.button() == Qt.MouseButton.LeftButton:
                self.commitClicked.emit(item.commit.sha)
            elif event.button() == Qt.MouseButton.RightButton:
                self.commitRightClicked.emit(item.commit.sha)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        """Handle double-click for commit details."""
        item = self.itemAt(event.scenePos(), QTransform())
        if isinstance(item, CommitGraphicsItem):
            self.commitDoubleClicked.emit(item.commit.sha)
        super().mouseDoubleClickEvent(event)


class CommitGraphView(QGraphicsView):
    """QGraphicsView for commit graph with zoom and pan."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = CommitGraphScene(self)
        self.setScene(self._scene)

        # Enable smooth rendering
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        # Set up view behavior
        self.setDragMode(QGraphicsView.DragMode.NoDrag)  # No drag cursor, use middle-click for pan
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Zoom state
        self._zoom = 1.0
        self._min_zoom = 0.5
        self._max_zoom = 2.0

        # Pan state for middle-click dragging
        self._is_panning = False
        self._pan_start_pos = None

    def set_dark_mode(self, dark: bool):
        """Set dark mode."""
        self._scene.set_dark_mode(dark)

    def set_commits(self, commits: list, graph, branches: dict = None):
        """Set commits to display."""
        self._scene.set_commits(commits, graph, branches)
        # Calculate scene rect manually to ensure badges at bottom are not clipped
        if commits and graph:
            # Calculate the exact position of the last commit
            # Last commit is at row index (len(commits) - 1)
            last_row = len(commits) - 1
            last_y = PADDING_TOP + (last_row * ROW_HEIGHT) + (ROW_HEIGHT / 2)
            # Badges extend BADGE_HEIGHT/2 below and above the commit center
            # Add extra margin for safety
            final_height = (
                last_y + (BADGE_HEIGHT / 2) + ROW_HEIGHT
            )  # Full row height as bottom margin

            # Width: use itemsBoundingRect for width (text can be long)
            rect = self._scene.itemsBoundingRect()
            final_width = max(rect.right() + 200, 2000)  # At least 2000px wide

            self._scene.setSceneRect(0, 0, final_width, final_height)
            logger.info(
                f"Scene rect: width={final_width}, height={final_height}, last_y={last_y}, rect.bottom={rect.bottom()}"
            )
        else:
            self._scene.setSceneRect(0, 0, 2000, 1000)

    def zoom_in(self):
        """Zoom in."""
        if self._zoom < self._max_zoom:
            factor = 1.1
            self.scale(factor, factor)
            self._zoom *= factor

    def zoom_out(self):
        """Zoom out."""
        if self._zoom > self._min_zoom:
            factor = 0.9
            self.scale(factor, factor)
            self._zoom *= factor

    def reset_zoom(self):
        """Reset zoom to 100%."""
        self.resetTransform()
        self._zoom = 1.0

    def get_zoom_level(self) -> float:
        """Get current zoom level."""
        return self._zoom

    def export_to_png(self, filename: str):
        """Export graph to PNG file."""
        rect = self._scene.sceneRect()
        image = QImage(int(rect.width()), int(rect.height()), QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.white)

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._scene.render(painter)
        painter.end()

        image.save(filename)
        logger.info(f"Exported graph to PNG: {filename}")

    def export_to_svg(self, filename: str):
        """Export graph to SVG file."""
        from PyQt6.QtSvg import QSvgGenerator

        rect = self._scene.sceneRect()
        generator = QSvgGenerator()
        generator.setFileName(filename)
        generator.setSize(rect.size().toSize())
        generator.setViewBox(rect)
        generator.setTitle(self.tr("Commit Graph"))
        generator.setDescription(self.tr("Git commit graph visualization"))

        painter = QPainter(generator)
        self._scene.render(painter)
        painter.end()

        logger.info(f"Exported graph to SVG: {filename}")

    def copy_to_clipboard(self):
        """Copy graph to clipboard as image."""
        rect = self._scene.sceneRect()
        pixmap = QPixmap(int(rect.width()), int(rect.height()))
        pixmap.fill(Qt.GlobalColor.white)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._scene.render(painter)
        painter.end()

        QGuiApplication.clipboard().setPixmap(pixmap)
        logger.info("Copied graph to clipboard")

    def mousePressEvent(self, event):
        """Handle mouse press for middle-click panning."""
        if event.button() == Qt.MouseButton.MiddleButton:
            self._is_panning = True
            self._pan_start_pos = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Handle mouse move for middle-click panning."""
        if self._is_panning and self._pan_start_pos:
            delta = event.pos() - self._pan_start_pos
            self._pan_start_pos = event.pos()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Handle mouse release for middle-click panning."""
        if event.button() == Qt.MouseButton.MiddleButton:
            self._is_panning = False
            self._pan_start_pos = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        """Handle mouse wheel for zooming."""
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            # Zoom with Ctrl+Wheel
            if event.angleDelta().y() > 0:
                self.zoom_in()
            else:
                self.zoom_out()
            event.accept()
        else:
            # Normal scroll
            super().wheelEvent(event)


class CommitGraphWidget(QWidget):
    """
    Complete commit graph widget with toolbar and filters.

    This is the main widget that provides the full graph visualization
    experience with all features from the WebEngine version.
    """

    commitSelected = pyqtSignal(str)
    commitDoubleClicked = pyqtSignal(str)
    commitRightClicked = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._commits = []
        self._all_commits = []  # Unfiltered commits
        self._graph = None
        self._branches = {}
        self._setup_ui()

    def _setup_ui(self):
        """Set up the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Graph view (create first so toolbar can reference it)
        self._view = CommitGraphView(self)
        self._view._scene.commitClicked.connect(self.commitSelected)
        self._view._scene.commitDoubleClicked.connect(self.commitDoubleClicked)
        self._view._scene.commitRightClicked.connect(self.commitRightClicked)

        # Toolbar
        toolbar = self._create_toolbar()
        layout.addWidget(toolbar)

        # Filter panel
        filter_panel = self._create_filter_panel()
        layout.addWidget(filter_panel)
        self._filter_panel = filter_panel
        self._filter_panel.hide()  # Hidden by default

        # Add view to layout
        layout.addWidget(self._view)

    def _create_toolbar(self):
        """Create toolbar with controls."""
        toolbar = QWidget()
        toolbar.setStyleSheet(
            "QWidget { background: palette(window); border-bottom: 1px solid palette(mid); }"
        )
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(5, 5, 5, 5)

        # View mode toggle
        self._view_mode_btn = QPushButton(self.tr("Classic"))
        self._view_mode_btn.setToolTip(self.tr("Toggle between classic and story view"))
        self._view_mode_btn.clicked.connect(self._toggle_view_mode)
        layout.addWidget(self._view_mode_btn)

        # Separator
        layout.addWidget(self._create_separator())

        # Zoom controls
        zoom_out_btn = QToolButton()
        zoom_out_btn.setText("−")
        zoom_out_btn.setToolTip(self.tr("Zoom out (Ctrl+Wheel down)"))
        zoom_out_btn.clicked.connect(self._zoom_out)
        layout.addWidget(zoom_out_btn)

        self._zoom_label = QLabel("100%")
        self._zoom_label.setMinimumWidth(50)
        self._zoom_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._zoom_label)

        zoom_in_btn = QToolButton()
        zoom_in_btn.setText("+")
        zoom_in_btn.setToolTip(self.tr("Zoom in (Ctrl+Wheel up)"))
        zoom_in_btn.clicked.connect(self._zoom_in)
        layout.addWidget(zoom_in_btn)

        reset_zoom_btn = QToolButton()
        reset_zoom_btn.setText("↺")
        reset_zoom_btn.setToolTip(self.tr("Reset zoom to 100%"))
        reset_zoom_btn.clicked.connect(self._reset_zoom)
        layout.addWidget(reset_zoom_btn)

        # Separator
        layout.addWidget(self._create_separator())

        # Export controls
        export_png_btn = QPushButton("PNG")
        export_png_btn.setToolTip(self.tr("Export to PNG"))
        export_png_btn.clicked.connect(self._export_png)
        layout.addWidget(export_png_btn)

        export_svg_btn = QPushButton("SVG")
        export_svg_btn.setToolTip(self.tr("Export to SVG"))
        export_svg_btn.clicked.connect(self._export_svg)
        layout.addWidget(export_svg_btn)

        copy_btn = QPushButton(self.tr("Copy"))
        copy_btn.setToolTip(self.tr("Copy to clipboard"))
        copy_btn.clicked.connect(self._view.copy_to_clipboard)
        layout.addWidget(copy_btn)

        # Separator
        layout.addWidget(self._create_separator())

        # Filter toggle
        filter_btn = QPushButton(self.tr("Filters"))
        filter_btn.setToolTip(self.tr("Show/hide filter panel"))
        filter_btn.setCheckable(True)
        filter_btn.clicked.connect(self._toggle_filters)
        layout.addWidget(filter_btn)
        self._filter_btn = filter_btn

        layout.addStretch()

        # Hint text
        hint = QLabel(self.tr("Ctrl+Wheel: zoom | Middle-click: pan"))
        hint.setStyleSheet("color: gray; font-size: 11px;")
        layout.addWidget(hint)

        return toolbar

    def _create_filter_panel(self):
        """Create filter panel."""
        panel = QWidget()
        panel.setStyleSheet(
            "QWidget { background: palette(window); border-bottom: 1px solid palette(mid); padding: 5px; }"
        )
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(5, 5, 5, 5)

        # Search
        layout.addWidget(QLabel("Search:"))
        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText(self.tr("Author or message..."))
        self._search_edit.textChanged.connect(self._apply_filters)
        layout.addWidget(self._search_edit)

        layout.addWidget(self._create_separator())

        # Merges only (shows only merge commits with 2+ parents)
        self._merges_check = QCheckBox(self.tr("Merges only"))
        self._merges_check.stateChanged.connect(self._apply_filters)
        layout.addWidget(self._merges_check)

        # Date range
        layout.addWidget(QLabel(self.tr("From:")))
        self._date_from = QDateEdit()
        self._date_from.setCalendarPopup(True)
        self._date_from.setDate(QDate.currentDate().addYears(-1))
        self._date_from.dateChanged.connect(self._apply_filters)
        layout.addWidget(self._date_from)

        layout.addWidget(QLabel(self.tr("To:")))
        self._date_to = QDateEdit()
        self._date_to.setCalendarPopup(True)
        self._date_to.setDate(QDate.currentDate())
        self._date_to.dateChanged.connect(self._apply_filters)
        layout.addWidget(self._date_to)

        # Clear button
        clear_btn = QPushButton(self.tr("Clear"))
        clear_btn.clicked.connect(self._clear_filters)
        layout.addWidget(clear_btn)

        layout.addStretch()

        return panel

    def _create_separator(self):
        """Create vertical separator."""
        sep = QWidget()
        sep.setFixedWidth(1)
        sep.setFixedHeight(20)
        sep.setStyleSheet("background: palette(mid);")
        return sep

    def _toggle_view_mode(self):
        """Toggle view mode between classic and story."""
        # TODO: Implement story view
        pass

    def _zoom_in(self):
        """Zoom in and update label."""
        self._view.zoom_in()
        self._update_zoom_label()

    def _zoom_out(self):
        """Zoom out and update label."""
        self._view.zoom_out()
        self._update_zoom_label()

    def _reset_zoom(self):
        """Reset zoom and update label."""
        self._view.reset_zoom()
        self._update_zoom_label()

    def _update_zoom_label(self):
        """Update zoom label."""
        zoom = self._view.get_zoom_level()
        self._zoom_label.setText(f"{int(zoom * 100)}%")

    def _export_png(self):
        """Export to PNG."""
        from PyQt6.QtWidgets import QFileDialog

        filename, _ = QFileDialog.getSaveFileName(
            self, self.tr("Export to PNG"), "graph.png", self.tr("PNG Files (*.png)")
        )
        if filename:
            self._view.export_to_png(filename)

    def _export_svg(self):
        """Export to SVG."""
        from PyQt6.QtWidgets import QFileDialog

        filename, _ = QFileDialog.getSaveFileName(
            self, self.tr("Export to SVG"), "graph.svg", self.tr("SVG Files (*.svg)")
        )
        if filename:
            self._view.export_to_svg(filename)

    def _toggle_filters(self):
        """Toggle filter panel visibility."""
        self._filter_panel.setVisible(not self._filter_panel.isVisible())

    def _apply_filters(self):
        """Apply current filters."""
        if not self._all_commits:
            return

        # Get filter values
        search_text = self._search_edit.text().lower()
        merges_only = self._merges_check.isChecked()
        date_from = self._date_from.date().toPyDate()
        date_to = self._date_to.date().toPyDate()

        logger.debug(
            f"Applying filters: merges_only={merges_only}, "
            f"search={search_text}, total_commits={len(self._all_commits)}"
        )

        # Filter commits
        filtered = []
        for commit in self._all_commits:
            # Search filter
            if search_text:
                author_match = (
                    commit.author.name.lower().find(search_text) >= 0
                    if hasattr(commit.author, "name")
                    else False
                )
                message_match = (
                    commit.message.lower().find(search_text) >= 0 if commit.message else False
                )
                if not (author_match or message_match):
                    continue

            # Merges only filter (commits with 2+ parents)
            if merges_only:
                if not hasattr(commit, "parents") or not commit.parents or len(commit.parents) <= 1:
                    continue

            # Date range filter
            if hasattr(commit.author, "timestamp") and commit.author.timestamp:
                commit_date = commit.author.timestamp.date()
                if commit_date < date_from or commit_date > date_to:
                    continue

            filtered.append(commit)

        logger.info(f"Filtered {len(filtered)} commits out of {len(self._all_commits)}")

        # Rebuild graph with filtered commits
        self._commits = filtered
        self._rebuild_graph()

    def _clear_filters(self):
        """Clear all filters."""
        self._search_edit.clear()
        self._merges_check.setChecked(False)
        self._date_from.setDate(QDate.currentDate().addYears(-1))
        self._date_to.setDate(QDate.currentDate())
        self._commits = self._all_commits
        self._rebuild_graph()

    def _rebuild_graph(self):
        """Rebuild graph with current commits."""
        if not self._commits:
            return

        from pygitmerge.core.graph_layout import build_commit_graph

        # Convert to dict format for graph builder
        commit_dicts = []
        for commit in self._commits:
            commit_dicts.append(
                {
                    "sha": commit.sha,
                    "parents": list(commit.parents) if commit.parents else [],
                }
            )

        # Build graph
        self._graph = build_commit_graph(commit_dicts, max_lanes=10)

        # Update view
        self._view.set_commits(self._commits, self._graph, self._branches)

    def set_dark_mode(self, dark: bool):
        """Set dark mode."""
        self._view.set_dark_mode(dark)

    def set_commits(self, commits: list["Commit"]):
        """Set commits to display."""
        self._all_commits = commits
        self._commits = commits
        self._rebuild_graph()

    def set_branches(self, branches: dict[str, list]):
        """Set branch information."""
        self._branches = branches
        if self._graph:
            self._view.set_commits(self._commits, self._graph, self._branches)

    def select_commit(self, sha: str):
        """Select a commit programmatically."""
        # TODO: Implement selection
        pass

    def clear(self):
        """Clear the graph."""
        self._commits = []
        self._all_commits = []
        self._graph = None
        self._branches = {}
        self._view._scene.clear()
