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
Graph column delegate for rendering commit graph visualization.

This module provides the custom delegate for drawing the branch graph
in the commit history view.
"""

import logging

from PyQt6.QtCore import QModelIndex, QPoint, QRect, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QStyledItemDelegate, QStyleOptionViewItem, QWidget

from pygitmerge.models.graph import (
    CommitGraph,
    GraphNode,
    GraphRow,
)
from pygitmerge.ui.merge_editor_components.colors import get_graph_colors

logger = logging.getLogger(__name__)

# Layout constants
LANE_WIDTH = 14  # Pixels per lane
NODE_RADIUS = 4  # Radius of commit dots
LINE_WIDTH = 2  # Width of connection lines
PADDING = 4  # Padding on left side


class GraphColumnDelegate(QStyledItemDelegate):
    """
    Delegate for rendering the graph column in commit views.

    This delegate draws:
    - Commit nodes as colored circles
    - Vertical lines for continuing branches
    - Diagonal lines for merges and forks
    """

    def __init__(self, parent: QWidget | None = None):
        """Initialize the delegate."""
        super().__init__(parent)
        self._graph: CommitGraph | None = None
        self._colors: list[QColor] = []
        self._init_colors()

    def _init_colors(self) -> None:
        """Initialize the color palette based on current theme."""
        graph_colors = get_graph_colors()
        self._colors = graph_colors.COLORS

    def set_graph(self, graph: CommitGraph | None) -> None:
        """Set the graph data to render."""
        self._graph = graph

    def get_color(self, lane: int) -> QColor:
        """Get color for a lane."""
        return self._colors[lane % len(self._colors)]

    def sizeHint(self, option: QStyleOptionViewItem, index: QModelIndex) -> QRect:
        """Return the size hint for the graph column."""
        base_size = super().sizeHint(option, index)

        # Calculate width based on max lanes
        if self._graph:
            width = PADDING + (self._graph.max_lanes + 1) * LANE_WIDTH
        else:
            width = PADDING + 3 * LANE_WIDTH  # Default width

        return base_size.expandedTo(base_size.__class__(width, base_size.height()))

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        """Paint the graph for a single row."""
        if not self._graph:
            return

        row_index = index.row()
        row = self._graph.get_row(row_index)
        if not row:
            return

        # Let base class handle selection background (consistent with other columns)
        # This ensures uniform highlight color across all columns
        super().paint(painter, option, index)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Disable clipping so lines can extend beyond row boundaries
        painter.setClipping(False)

        rect = option.rect

        # Draw all edges in a unified way
        self._draw_all_edges(painter, rect, row)

        # Draw the commit node (last, so it's on top)
        self._draw_node(painter, rect, row.node)

        painter.restore()

    def _draw_node(self, painter: QPainter, rect: QRect, node: GraphNode) -> None:
        """Draw a commit node (circle)."""
        x = self._lane_to_x(rect, node.lane)
        y = rect.y() + rect.height() // 2

        color = self.get_color(node.lane)

        if node.is_merge:
            # Merge commits: larger node with double ring
            radius = NODE_RADIUS + 1
            # Outer ring
            painter.setPen(QPen(color.darker(110), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPoint(x, y), radius + 2, radius + 2)
            # Inner filled circle
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawEllipse(QPoint(x, y), radius, radius)
        else:
            # Regular commits: simple filled circle
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawEllipse(QPoint(x, y), NODE_RADIUS, NODE_RADIUS)

    def _draw_all_edges(self, painter: QPainter, rect: QRect, row: GraphRow) -> None:
        """Draw all edges related to this row.

        Each row draws its portion of edges. Lines use overlap at boundaries
        to ensure seamless connections. Diagonal curves transition to vertical
        lines at the row boundary.
        """
        if not self._graph:
            return

        # Overlap for vertical lines to ensure seamless connections
        OVERLAP = 4
        y_top = rect.y() - OVERLAP
        y_center = rect.y() + rect.height() // 2
        y_bottom = rect.y() + rect.height() + OVERLAP
        # Exact row boundary (no overlap) for curve endpoints
        y_row_bottom = rect.y() + rect.height()
        current_row_idx = row.node.row

        # Track which lanes we've drawn to avoid duplicates
        drawn_segments: set[tuple[int, str]] = set()

        for edge in self._graph.edges:
            color = self.get_color(edge.color_index)
            pen = QPen(color, LINE_WIDTH)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)

            # Case 1: Edge starts at this row (outgoing to parent)
            if edge.from_row == current_row_idx:
                x1 = self._lane_to_x(rect, edge.from_lane)
                x2 = self._lane_to_x(rect, edge.to_lane)

                if edge.from_lane == edge.to_lane:
                    # Straight vertical line from center to bottom (with overlap)
                    painter.drawLine(x1, y_center, x1, y_bottom)
                else:
                    # Diagonal curve from node center to row boundary at target lane
                    path = QPainterPath()
                    path.moveTo(x1, y_center)
                    # S-curve: control points create smooth transition
                    ctrl_y = y_center + (y_row_bottom - y_center) * 0.6
                    path.cubicTo(x1, ctrl_y, x2, ctrl_y, x2, y_row_bottom)
                    painter.drawPath(path)
                    # Continue with vertical line from row boundary into next row
                    painter.drawLine(x2, y_row_bottom, x2, y_bottom)

            # Case 2: Edge ends at this row (incoming from above)
            elif edge.to_row == current_row_idx:
                x_end = self._lane_to_x(rect, edge.to_lane)
                # Draw vertical line from top (with overlap) to node center
                painter.drawLine(x_end, y_top, x_end, y_center)

            # Case 3: Edge passes through this row
            elif edge.from_row < current_row_idx < edge.to_row:
                if edge.from_lane == edge.to_lane:
                    lane = edge.from_lane
                else:
                    # Diagonal edge - continues vertically in to_lane after first row
                    lane = edge.to_lane

                segment_key = (lane, "pass")
                if segment_key not in drawn_segments:
                    drawn_segments.add(segment_key)
                    x = self._lane_to_x(rect, lane)
                    painter.drawLine(x, y_top, x, y_bottom)

    def _lane_to_x(self, rect: QRect, lane: int) -> int:
        """Convert lane index to x coordinate."""
        return rect.x() + PADDING + lane * LANE_WIDTH + LANE_WIDTH // 2


def calculate_graph_column_width(max_lanes: int) -> int:
    """Calculate the required width for the graph column."""
    return PADDING + (max_lanes + 1) * LANE_WIDTH
