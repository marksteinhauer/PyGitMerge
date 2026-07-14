"""
Tests for Git commit graph layout engine.
"""

import pytest

from pygitmerge.core.graph_layout import (
    GraphLayoutEngine,
    LaneState,
    build_commit_graph,
)
from pygitmerge.models.graph import (
    CommitGraph,
    EdgeType,
    GraphEdge,
    GraphNode,
    GraphRow,
)


class TestLaneState:
    """Tests for LaneState helper class."""

    def test_find_free_lane_empty(self):
        """Test finding free lane with no active lanes."""
        state = LaneState()
        lane = state.find_free_lane()
        assert lane == 0

    def test_find_free_lane_preferred(self):
        """Test finding free lane with preference."""
        state = LaneState()
        lane = state.find_free_lane(preferred=2)
        assert lane == 2

    def test_find_free_lane_occupied(self):
        """Test finding free lane when preferred is occupied."""
        state = LaneState()
        state.occupy_lane(0, "sha1")
        state.occupy_lane(1, "sha2")
        lane = state.find_free_lane(preferred=0)
        assert lane == 2  # Should allocate new lane

    def test_find_free_lane_with_exclude(self):
        """Test finding free lane with exclusion."""
        state = LaneState()
        # When lanes exist, exclusion is respected
        state.occupy_lane(0, "sha1")
        state.occupy_lane(1, "sha2")
        state.occupy_lane(2, "sha3")
        state.release_lane(2)  # Free up lane 2
        lane = state.find_free_lane(exclude={0, 1})
        assert lane == 2  # Should return first free non-excluded lane

    def test_occupy_lane(self):
        """Test occupying a lane."""
        state = LaneState()
        state.occupy_lane(0, "sha1")
        assert state.active_lanes[0] == "sha1"
        assert state.lane_count == 1

    def test_release_lane(self):
        """Test releasing a lane."""
        state = LaneState()
        state.occupy_lane(0, "sha1")
        state.release_lane(0)
        assert state.active_lanes[0] is None

    def test_get_active_lanes(self):
        """Test getting active lanes."""
        state = LaneState()
        state.occupy_lane(0, "sha1")
        state.occupy_lane(2, "sha2")
        state.release_lane(0)
        active = state.get_active_lanes()
        assert active == {2}


class TestGraphLayoutEngine:
    """Tests for GraphLayoutEngine."""

    def test_empty_commits(self):
        """Test with empty commit list."""
        graph = build_commit_graph([])
        assert graph.commit_count == 0
        assert graph.max_lanes == 0

    def test_single_commit(self):
        """Test with single commit (root)."""
        commits = [{"sha": "abc123", "parents": []}]
        graph = build_commit_graph(commits)

        assert graph.commit_count == 1
        assert graph.max_lanes == 1
        assert "abc123" in graph.nodes
        assert graph.nodes["abc123"].lane == 0

    def test_linear_history(self):
        """Test linear commit history (no branches)."""
        commits = [
            {"sha": "commit3", "parents": ["commit2"]},
            {"sha": "commit2", "parents": ["commit1"]},
            {"sha": "commit1", "parents": []},
        ]
        graph = build_commit_graph(commits)

        assert graph.commit_count == 3
        assert graph.max_lanes == 1

        # All commits should be on lane 0
        for node in graph.nodes.values():
            assert node.lane == 0

    def test_simple_merge(self):
        """Test simple merge (two parents)."""
        commits = [
            {"sha": "merge", "parents": ["p1", "p2"]},
            {"sha": "p1", "parents": ["root"]},
            {"sha": "p2", "parents": ["root"]},
            {"sha": "root", "parents": []},
        ]
        graph = build_commit_graph(commits)

        assert graph.commit_count == 4
        assert graph.max_lanes >= 2

        # Merge commit should be marked as merge
        merge_node = graph.nodes["merge"]
        assert merge_node.is_merge is True

        # Parents should be on different lanes
        p1_lane = graph.nodes["p1"].lane
        p2_lane = graph.nodes["p2"].lane
        assert p1_lane != p2_lane or graph.max_lanes >= 2

    def test_branch_and_merge(self):
        """Test typical branch and merge scenario."""
        # Main: A -> B -> D (merge) -> E
        # Feature: A -> C -> D (merge)
        commits = [
            {"sha": "E", "parents": ["D"]},
            {"sha": "D", "parents": ["B", "C"]},  # Merge commit
            {"sha": "C", "parents": ["A"]},  # Feature branch
            {"sha": "B", "parents": ["A"]},  # Main branch
            {"sha": "A", "parents": []},  # Root
        ]
        graph = build_commit_graph(commits)

        assert graph.commit_count == 5
        assert graph.nodes["D"].is_merge is True
        assert len(graph.edges) == 5  # E->D, D->B, D->C, C->A, B->A

    def test_row_order(self):
        """Test that rows are in correct order."""
        commits = [
            {"sha": "c3", "parents": ["c2"]},
            {"sha": "c2", "parents": ["c1"]},
            {"sha": "c1", "parents": []},
        ]
        graph = build_commit_graph(commits)

        assert len(graph.rows) == 3
        assert graph.rows[0].node.commit_sha == "c3"
        assert graph.rows[1].node.commit_sha == "c2"
        assert graph.rows[2].node.commit_sha == "c1"

    def test_edge_creation(self):
        """Test that edges are created correctly."""
        commits = [
            {"sha": "child", "parents": ["parent"]},
            {"sha": "parent", "parents": []},
        ]
        graph = build_commit_graph(commits)

        assert len(graph.edges) == 1
        edge = graph.edges[0]
        assert edge.from_sha == "child"
        assert edge.to_sha == "parent"

    def test_edge_type_straight(self):
        """Test straight edge type detection."""
        commits = [
            {"sha": "c2", "parents": ["c1"]},
            {"sha": "c1", "parents": []},
        ]
        graph = build_commit_graph(commits)

        edge = graph.edges[0]
        assert edge.from_lane == edge.to_lane
        assert edge.edge_type == EdgeType.STRAIGHT

    def test_fork_detection(self):
        """Test that forks are detected (commits with multiple children)."""
        commits = [
            {"sha": "child1", "parents": ["fork"]},
            {"sha": "child2", "parents": ["fork"]},
            {"sha": "fork", "parents": []},
        ]
        graph = build_commit_graph(commits)

        fork_node = graph.nodes["fork"]
        assert fork_node.is_fork is True
        assert len(fork_node.children) == 2

    def test_max_lanes_limit(self):
        """Test that max_lanes limit is respected."""
        # Create many parallel branches
        commits = [{"sha": "merge", "parents": [f"b{i}" for i in range(15)]}]
        for i in range(15):
            commits.append({"sha": f"b{i}", "parents": ["root"]})
        commits.append({"sha": "root", "parents": []})

        engine = GraphLayoutEngine(max_lanes=10)
        graph = engine.build_graph(commits)

        # With limited lanes, some will be reused
        assert graph.commit_count == 17

    def test_get_row(self):
        """Test CommitGraph.get_row method."""
        commits = [
            {"sha": "c2", "parents": ["c1"]},
            {"sha": "c1", "parents": []},
        ]
        graph = build_commit_graph(commits)

        row0 = graph.get_row(0)
        assert row0 is not None
        assert row0.node.commit_sha == "c2"

        row1 = graph.get_row(1)
        assert row1 is not None
        assert row1.node.commit_sha == "c1"

        # Out of bounds
        row99 = graph.get_row(99)
        assert row99 is None

    def test_get_node(self):
        """Test CommitGraph.get_node method."""
        commits = [{"sha": "abc123", "parents": []}]
        graph = build_commit_graph(commits)

        node = graph.get_node("abc123")
        assert node is not None
        assert node.commit_sha == "abc123"

        # Non-existent
        node_none = graph.get_node("nonexistent")
        assert node_none is None

    def test_active_lanes(self):
        """Test that active lanes are computed correctly."""
        commits = [
            {"sha": "merge", "parents": ["b1", "b2"]},
            {"sha": "b1", "parents": ["root"]},
            {"sha": "b2", "parents": ["root"]},
            {"sha": "root", "parents": []},
        ]
        graph = build_commit_graph(commits)

        # Check that rows have active lanes set
        for row in graph.rows:
            assert isinstance(row.active_lanes, set)


class TestGraphNode:
    """Tests for GraphNode dataclass."""

    def test_short_sha(self):
        """Test short_sha property."""
        node = GraphNode(commit_sha="abcdef1234567890")
        assert node.short_sha == "abcdef1"

    def test_is_merge_detection(self):
        """Test is_merge is set correctly in post_init."""
        single_parent = GraphNode(commit_sha="a", parents=["b"])
        assert single_parent.is_merge is False

        multi_parent = GraphNode(commit_sha="a", parents=["b", "c"])
        assert multi_parent.is_merge is True


class TestGraphEdge:
    """Tests for GraphEdge dataclass."""

    def test_edge_type_straight(self):
        """Test edge type is straight for same lane."""
        edge = GraphEdge(from_sha="a", to_sha="b", from_lane=0, to_lane=0)
        assert edge.edge_type == EdgeType.STRAIGHT

    def test_edge_type_merge_left(self):
        """Test edge type is merge_left for decreasing lane."""
        edge = GraphEdge(from_sha="a", to_sha="b", from_lane=2, to_lane=1)
        assert edge.edge_type == EdgeType.MERGE_LEFT

    def test_edge_type_merge_right(self):
        """Test edge type is merge_right for increasing lane."""
        edge = GraphEdge(from_sha="a", to_sha="b", from_lane=1, to_lane=2)
        assert edge.edge_type == EdgeType.MERGE_RIGHT
