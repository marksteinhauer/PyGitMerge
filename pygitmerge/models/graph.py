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
Data models for Git commit graph visualization.

This module provides the data structures needed to represent
a commit history as a visual graph with lanes (columns) for branches.
"""

from dataclasses import dataclass, field
from enum import Enum


class EdgeType(Enum):
    """Type of edge (connection) between commits in the graph."""

    STRAIGHT = "straight"  # Vertical line, same lane
    MERGE_LEFT = "merge_left"  # Diagonal to the left (merge from right)
    MERGE_RIGHT = "merge_right"  # Diagonal to the right (merge from left)
    FORK_LEFT = "fork_left"  # Branch starts, goes left
    FORK_RIGHT = "fork_right"  # Branch starts, goes right


@dataclass
class GraphNode:
    """
    A node in the commit graph representing a single commit.

    Attributes:
        commit_sha: Full SHA of the commit
        parents: List of parent commit SHAs
        children: List of child commit SHAs (filled during graph building)
        lane: Assigned lane (column) for this commit (0 = leftmost)
        row: Row index in the visible list
        is_merge: True if commit has multiple parents
        is_fork: True if commit has multiple children
    """

    commit_sha: str
    parents: list[str] = field(default_factory=list)
    children: list[str] = field(default_factory=list)
    lane: int = 0
    row: int = 0
    is_merge: bool = False
    is_fork: bool = False

    def __post_init__(self):
        """Set is_merge based on parent count."""
        self.is_merge = len(self.parents) > 1

    @property
    def short_sha(self) -> str:
        """Get short SHA (7 characters)."""
        return self.commit_sha[:7]


@dataclass
class GraphEdge:
    """
    An edge (connection) between two commits in the graph.

    Edges connect a commit to its parent(s). For merge commits,
    there will be multiple edges from the same commit.

    Attributes:
        from_sha: SHA of the child commit (newer)
        to_sha: SHA of the parent commit (older)
        from_lane: Lane of the child commit
        to_lane: Lane of the parent commit
        from_row: Row of the child commit
        to_row: Row of the parent commit
        edge_type: Type of edge (straight, merge, fork)
        color_index: Index into color palette for this edge
    """

    from_sha: str
    to_sha: str
    from_lane: int
    to_lane: int
    from_row: int = 0
    to_row: int = 0
    edge_type: EdgeType = EdgeType.STRAIGHT
    color_index: int = 0

    def __post_init__(self):
        """Determine edge type based on lanes."""
        if self.from_lane == self.to_lane:
            self.edge_type = EdgeType.STRAIGHT
        elif self.from_lane > self.to_lane:
            self.edge_type = EdgeType.MERGE_LEFT
        else:
            self.edge_type = EdgeType.MERGE_RIGHT


@dataclass
class GraphRow:
    """
    Represents a single row in the graph visualization.

    Each row corresponds to one commit and contains the node
    and all edges that pass through or connect to this row.

    Attributes:
        node: The GraphNode for the commit at this row
        edges: Edges that need to be drawn for this row
        active_lanes: Which lanes have lines passing through (for vertical lines)
        max_lane: Maximum lane number used in this row
    """

    node: GraphNode
    edges: list[GraphEdge] = field(default_factory=list)
    active_lanes: set[int] = field(default_factory=set)
    max_lane: int = 0


@dataclass
class CommitGraph:
    """
    Complete graph structure for a set of commits.

    This is the main data structure used by the graph visualization.
    It contains all nodes, edges, and row information needed for rendering.

    Attributes:
        nodes: Dict mapping SHA to GraphNode
        edges: List of all edges in the graph
        rows: List of GraphRow in display order (newest first)
        max_lanes: Maximum number of lanes used
    """

    nodes: dict[str, GraphNode] = field(default_factory=dict)
    edges: list[GraphEdge] = field(default_factory=list)
    rows: list[GraphRow] = field(default_factory=list)
    max_lanes: int = 0

    def get_node(self, sha: str) -> GraphNode | None:
        """Get node by SHA."""
        return self.nodes.get(sha)

    def get_row(self, index: int) -> GraphRow | None:
        """Get row by index."""
        if 0 <= index < len(self.rows):
            return self.rows[index]
        return None

    def get_edges_for_row(self, row_index: int) -> list[GraphEdge]:
        """Get all edges that need to be drawn for a specific row."""
        if 0 <= row_index < len(self.rows):
            return self.rows[row_index].edges
        return []

    @property
    def commit_count(self) -> int:
        """Number of commits in the graph."""
        return len(self.nodes)


# Color palette for graph lanes (colorblind-friendly)
GRAPH_COLORS = [
    "#4CAF50",  # Green (main branch)
    "#2196F3",  # Blue
    "#FF9800",  # Orange
    "#E91E63",  # Pink
    "#9C27B0",  # Purple
    "#00BCD4",  # Cyan
    "#795548",  # Brown
    "#607D8B",  # Blue Grey
]


def get_lane_color(lane: int) -> str:
    """Get color for a lane (cycles through palette)."""
    return GRAPH_COLORS[lane % len(GRAPH_COLORS)]
