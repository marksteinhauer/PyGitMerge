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
Git commit graph layout engine.

This module implements the lane assignment algorithm for visualizing
git commit history as a graph with branches shown as colored lanes.
"""

import logging
from dataclasses import dataclass, field

from pygitmerge.models.graph import (
    CommitGraph,
    GraphEdge,
    GraphNode,
    GraphRow,
)

logger = logging.getLogger(__name__)


@dataclass
class LaneState:
    """
    Tracks the state of lanes during graph layout.

    Attributes:
        active_lanes: Maps lane index to the SHA currently using it
        lane_count: Total number of lanes allocated
    """

    active_lanes: dict[int, str | None] = field(default_factory=dict)
    lane_count: int = 0

    def find_free_lane(
        self,
        preferred: int | None = None,
        exclude: set[int] | None = None,
        near: int | None = None,
    ) -> int:
        """
        Find a free lane, preferring the given lane if available.

        Args:
            preferred: Preferred lane to use if free
            exclude: Set of lanes to exclude from consideration
            near: Prefer lanes close to this lane (for minimizing crossings)

        Returns:
            Index of a free lane
        """
        exclude = exclude or set()

        def is_free(lane: int) -> bool:
            if lane in exclude or lane < 0:
                return False
            return lane not in self.active_lanes or self.active_lanes[lane] is None

        # Try preferred lane first
        if preferred is not None and is_free(preferred):
            return preferred

        # If 'near' is specified, search outward from that lane
        if near is not None:
            # Try lanes adjacent to 'near' first, then expand outward
            for distance in range(1, max(self.lane_count + 2, near + 2)):
                # Try right side first (new branches typically go right)
                right_lane = near + distance
                if is_free(right_lane):
                    return right_lane
                # Then try left side
                left_lane = near - distance
                if left_lane >= 0 and is_free(left_lane):
                    return left_lane

        # Find first free lane (fallback)
        for lane in range(self.lane_count):
            if is_free(lane):
                return lane

        # No free lane, create new one
        new_lane = self.lane_count
        self.lane_count += 1
        return new_lane

    def occupy_lane(self, lane: int, sha: str) -> None:
        """Mark a lane as occupied by a commit."""
        self.active_lanes[lane] = sha
        if lane >= self.lane_count:
            self.lane_count = lane + 1

    def release_lane(self, lane: int) -> None:
        """Mark a lane as free."""
        if lane in self.active_lanes:
            self.active_lanes[lane] = None

    def get_active_lanes(self) -> set[int]:
        """Get set of currently occupied lane indices."""
        return {lane for lane, sha in self.active_lanes.items() if sha is not None}


class GraphLayoutEngine:
    """
    Engine for computing graph layout from commit data.

    The algorithm processes commits in topological order (newest first)
    and assigns each commit to a lane while tracking parent relationships.
    """

    def __init__(self, max_lanes: int = 10):
        """
        Initialize the layout engine.

        Args:
            max_lanes: Maximum number of lanes to use (excess commits share lanes)
        """
        self.max_lanes = max_lanes
        self._reset()

    def _reset(self) -> None:
        """Reset internal state for new layout computation."""
        self._nodes: dict[str, GraphNode] = {}
        self._edges: list[GraphEdge] = []
        self._rows: list[GraphRow] = []
        self._lane_state = LaneState()
        self._sha_to_lane: dict[str, int] = {}
        self._sha_to_row: dict[str, int] = {}

    def build_graph(self, commits: list[dict]) -> CommitGraph:
        """
        Build a complete graph from commit data.

        Args:
            commits: List of commit dicts with 'sha' and 'parents' keys.
                    Must be in topological order (newest first).

        Returns:
            CommitGraph ready for rendering
        """
        self._reset()

        if not commits:
            return CommitGraph()

        # Phase 1: Create nodes and build children relationships
        self._create_nodes(commits)

        # Phase 2: Assign lanes to each commit
        self._assign_lanes(commits)

        # Phase 3: Create edges between commits
        self._create_edges()

        # Phase 4: Build rows for rendering
        self._build_rows()

        return CommitGraph(
            nodes=self._nodes,
            edges=self._edges,
            rows=self._rows,
            max_lanes=self._lane_state.lane_count,
        )

    def _create_nodes(self, commits: list[dict]) -> None:
        """Create GraphNode objects and establish parent/child relationships."""
        # First pass: create all nodes
        for i, commit in enumerate(commits):
            sha = commit["sha"]
            parents = commit.get("parents", [])

            node = GraphNode(
                commit_sha=sha,
                parents=parents,
                row=i,
            )
            self._nodes[sha] = node
            self._sha_to_row[sha] = i

        # Second pass: populate children
        for sha, node in self._nodes.items():
            for parent_sha in node.parents:
                parent_node = self._nodes.get(parent_sha)
                if parent_node:
                    parent_node.children.append(sha)

        # Mark fork points (commits with multiple children)
        for node in self._nodes.values():
            node.is_fork = len(node.children) > 1

    def _assign_lanes(self, commits: list[dict]) -> None:
        """
        Assign each commit to a lane using a greedy algorithm.

        The algorithm:
        1. Process commits from newest to oldest
        2. First parent continues on same lane (linear history)
        3. Additional parents get new lanes (merge visualization)
        4. Release lanes when they're no longer needed
        """
        for _i, commit in enumerate(commits):
            sha = commit["sha"]
            node = self._nodes[sha]
            parents = node.parents

            # Determine lane for this commit
            if sha in self._sha_to_lane:
                # Lane already assigned by a child commit
                lane = self._sha_to_lane[sha]
            else:
                # New commit needs a lane
                lane = self._lane_state.find_free_lane(preferred=0)

            # Assign lane to node
            node.lane = lane
            self._sha_to_lane[sha] = lane
            self._lane_state.occupy_lane(lane, sha)

            # Assign lanes to parents
            for j, parent_sha in enumerate(parents):
                if parent_sha not in self._sha_to_lane:
                    if j == 0:
                        # First parent: continue on same lane
                        self._sha_to_lane[parent_sha] = lane
                    else:
                        # Additional parents (merge): get lane near current
                        # This minimizes horizontal distance and crossings
                        parent_lane = self._lane_state.find_free_lane(
                            exclude={lane},
                            near=lane,
                        )
                        self._sha_to_lane[parent_sha] = parent_lane
                        self._lane_state.occupy_lane(parent_lane, parent_sha)

            # Check if we should release this lane
            # A lane is released if no more parents will use it
            if not parents:
                # Root commit - release lane
                self._lane_state.release_lane(lane)
            elif self._sha_to_lane.get(parents[0]) != lane:
                # First parent is on different lane - release this one
                self._lane_state.release_lane(lane)

    def _create_edges(self) -> None:
        """Create edges connecting commits to their parents."""
        for sha, node in self._nodes.items():
            for i, parent_sha in enumerate(node.parents):
                parent_node = self._nodes.get(parent_sha)
                if parent_node is None:
                    # Parent not in our commit list (truncated history)
                    continue

                # Color logic:
                # - First parent (i=0): use commit's lane (main line continues)
                # - Other parents (merges): use parent's lane (shows branch origin)
                if i == 0:
                    color_index = node.lane
                else:
                    color_index = parent_node.lane

                edge = GraphEdge(
                    from_sha=sha,
                    to_sha=parent_sha,
                    from_lane=node.lane,
                    to_lane=parent_node.lane,
                    from_row=node.row,
                    to_row=parent_node.row,
                    color_index=color_index,
                )
                self._edges.append(edge)

    def _build_rows(self) -> None:
        """Build row objects for rendering."""
        # Sort nodes by row
        sorted_nodes = sorted(self._nodes.values(), key=lambda n: n.row)

        for node in sorted_nodes:
            # Find edges that originate from this row
            row_edges = [e for e in self._edges if e.from_row == node.row]

            # Find active lanes (lanes that have lines passing through)
            active_lanes = self._compute_active_lanes(node.row)

            row = GraphRow(
                node=node,
                edges=row_edges,
                active_lanes=active_lanes,
                max_lane=max(active_lanes) if active_lanes else node.lane,
            )
            self._rows.append(row)

    def _compute_active_lanes(self, row_index: int) -> set[int]:
        """
        Compute which lanes have lines passing through a row.

        A lane is active if there's an edge that spans this row
        (starts above and ends below, or vice versa).
        """
        active = set()

        for edge in self._edges:
            # Check if edge passes through this row
            min_row = min(edge.from_row, edge.to_row)
            max_row = max(edge.from_row, edge.to_row)

            if min_row <= row_index <= max_row:
                # For diagonal edges, determine which lane is active at this row
                if edge.from_lane == edge.to_lane:
                    # Straight edge - lane is active throughout
                    active.add(edge.from_lane)
                else:
                    # Diagonal edge - both lanes may be active
                    if row_index == edge.from_row:
                        active.add(edge.from_lane)
                    elif row_index == edge.to_row:
                        active.add(edge.to_lane)
                    else:
                        # In between - use from_lane for now
                        active.add(edge.from_lane)

        return active


def build_commit_graph(commits: list[dict], max_lanes: int = 10) -> CommitGraph:
    """
    Convenience function to build a commit graph.

    Args:
        commits: List of commit dicts with 'sha' and 'parents' keys.
        max_lanes: Maximum number of lanes to use.

    Returns:
        CommitGraph ready for rendering
    """
    engine = GraphLayoutEngine(max_lanes=max_lanes)
    return engine.build_graph(commits)
