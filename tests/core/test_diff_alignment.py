"""
Tests for diff_alignment module.

Tests the phantom line alignment algorithm for synchronized
multi-panel diff views.
"""

from pygitmerge.core.diff_alignment import (
    AlignedLine,
    AlignedView,
    create_three_way_alignment,
    create_two_way_alignment,
)


class TestAlignedLine:
    """Tests for AlignedLine dataclass."""

    def test_create_real_line(self):
        """Test creating a real (non-phantom) line."""
        line = AlignedLine(
            display_row=0,
            content="hello",
            is_phantom=False,
            real_line_number=0,
            diff_type="equal",
        )
        assert line.display_row == 0
        assert line.content == "hello"
        assert line.is_phantom is False
        assert line.real_line_number == 0
        assert line.diff_type == "equal"

    def test_create_phantom_line(self):
        """Test creating a phantom (padding) line."""
        line = AlignedLine(
            display_row=5,
            content="",
            is_phantom=True,
            real_line_number=-1,
            diff_type="phantom",
        )
        assert line.is_phantom is True
        assert line.real_line_number == -1
        assert line.content == ""


class TestAlignedView:
    """Tests for AlignedView dataclass."""

    def test_empty_view(self):
        """Test empty aligned view."""
        view = AlignedView()
        assert len(view) == 0
        assert view.get_display_text() == ""
        assert view.get_line_number_map() == {}
        assert view.get_phantom_rows() == []

    def test_view_with_lines(self):
        """Test aligned view with real lines."""
        view = AlignedView(
            lines=[
                AlignedLine(0, "line1", False, 0, "equal"),
                AlignedLine(1, "line2", False, 1, "equal"),
            ]
        )
        assert len(view) == 2
        assert view.get_display_text() == "line1\nline2"
        assert view.get_line_number_map() == {0: 0, 1: 1}
        assert view.get_phantom_rows() == []

    def test_view_with_phantom_lines(self):
        """Test aligned view with phantom lines."""
        view = AlignedView(
            lines=[
                AlignedLine(0, "line1", False, 0, "equal"),
                AlignedLine(1, "", True, -1, "phantom"),
                AlignedLine(2, "line2", False, 1, "equal"),
            ]
        )
        assert len(view) == 3
        assert view.get_display_text() == "line1\n\nline2"
        assert view.get_line_number_map() == {0: 0, 1: -1, 2: 1}
        assert view.get_phantom_rows() == [1]

    def test_diff_type_map(self):
        """Test getting diff type map from aligned view."""
        view = AlignedView(
            lines=[
                AlignedLine(0, "line1", False, 0, "equal"),
                AlignedLine(1, "added", False, 1, "added"),
                AlignedLine(2, "", True, -1, "phantom"),
            ]
        )
        diff_map = view.get_diff_type_map()
        assert diff_map == {0: "equal", 1: "added", 2: "phantom"}


class TestTwoWayAlignment:
    """Tests for create_two_way_alignment function."""

    def test_identical_content(self):
        """Test alignment of identical content - no phantoms needed."""
        lines = ["a", "b", "c"]
        left, right = create_two_way_alignment(lines, lines)

        assert len(left) == len(right) == 3
        assert left.get_phantom_rows() == []
        assert right.get_phantom_rows() == []

        # All lines should be equal
        for i, line in enumerate(left.lines):
            assert line.diff_type == "equal"
            assert line.real_line_number == i

    def test_insertion_creates_phantom_on_left(self):
        """Test that insertion creates phantom on the left side."""
        left = ["a", "c"]
        right = ["a", "b", "c"]

        left_view, right_view = create_two_way_alignment(left, right)

        # Both views should have same number of rows
        assert len(left_view) == len(right_view) == 3

        # Row 0: "a" on both sides
        assert left_view.lines[0].content == "a"
        assert right_view.lines[0].content == "a"
        assert left_view.lines[0].is_phantom is False
        assert right_view.lines[0].is_phantom is False

        # Row 1: phantom on left, "b" on right
        assert left_view.lines[1].is_phantom is True
        assert left_view.lines[1].content == ""
        assert right_view.lines[1].content == "b"
        assert right_view.lines[1].is_phantom is False
        assert right_view.lines[1].diff_type == "added"

        # Row 2: "c" on both sides
        assert left_view.lines[2].content == "c"
        assert right_view.lines[2].content == "c"

    def test_deletion_creates_phantom_on_right(self):
        """Test that deletion creates phantom on the right side."""
        left = ["a", "b", "c"]
        right = ["a", "c"]

        left_view, right_view = create_two_way_alignment(left, right)

        assert len(left_view) == len(right_view) == 3

        # Row 1: "b" on left, phantom on right
        assert left_view.lines[1].content == "b"
        assert left_view.lines[1].diff_type == "deleted"
        assert right_view.lines[1].is_phantom is True

    def test_replacement_shows_both_sides(self):
        """Test that replacement shows content on both sides with changed marker."""
        left = ["a", "old", "c"]
        right = ["a", "new", "c"]

        left_view, right_view = create_two_way_alignment(left, right)

        assert len(left_view) == len(right_view) == 3

        # Row 1: both have content, marked as changed
        assert left_view.lines[1].content == "old"
        assert right_view.lines[1].content == "new"
        assert left_view.lines[1].diff_type == "changed"
        assert right_view.lines[1].diff_type == "changed"

    def test_replacement_with_different_line_counts(self):
        """Test replacement where sides have different number of lines."""
        left = ["a", "x", "c"]
        right = ["a", "y1", "y2", "c"]

        left_view, right_view = create_two_way_alignment(left, right)

        # Should have 4 rows total (max of replacement block + equal lines)
        assert len(left_view) == len(right_view) == 4

        # Row 1: "x" on left, "y1" on right
        assert left_view.lines[1].content == "x"
        assert right_view.lines[1].content == "y1"

        # Row 2: phantom on left, "y2" on right
        assert left_view.lines[2].is_phantom is True
        assert right_view.lines[2].content == "y2"

        # Row 3: "c" on both
        assert left_view.lines[3].content == "c"
        assert right_view.lines[3].content == "c"

    def test_line_number_map_skips_phantoms(self):
        """Test that line number map has -1 for phantom lines."""
        left = ["a", "c"]
        right = ["a", "b", "c"]

        left_view, right_view = create_two_way_alignment(left, right)

        left_map = left_view.get_line_number_map()
        assert left_map[0] == 0  # Real line "a"
        assert left_map[1] == -1  # Phantom
        assert left_map[2] == 1  # Real line "c"

        right_map = right_view.get_line_number_map()
        assert right_map[0] == 0  # Real line "a"
        assert right_map[1] == 1  # Real line "b"
        assert right_map[2] == 2  # Real line "c"

    def test_empty_left_side(self):
        """Test alignment when left side is empty."""
        left = []
        right = ["a", "b"]

        left_view, right_view = create_two_way_alignment(left, right)

        assert len(left_view) == len(right_view) == 2
        assert all(line.is_phantom for line in left_view.lines)
        assert all(not line.is_phantom for line in right_view.lines)

    def test_empty_right_side(self):
        """Test alignment when right side is empty."""
        left = ["a", "b"]
        right = []

        left_view, right_view = create_two_way_alignment(left, right)

        assert len(left_view) == len(right_view) == 2
        assert all(not line.is_phantom for line in left_view.lines)
        assert all(line.is_phantom for line in right_view.lines)

    def test_both_empty(self):
        """Test alignment when both sides are empty."""
        left_view, right_view = create_two_way_alignment([], [])

        assert len(left_view) == len(right_view) == 0


class TestThreeWayAlignment:
    """Tests for create_three_way_alignment function."""

    def test_identical_content(self):
        """Test alignment when all three panels have identical content."""
        lines = ["a", "b", "c"]

        incoming, result, current = create_three_way_alignment(lines, lines, lines)

        assert len(incoming) == len(result) == len(current) == 3

        for view in [incoming, result, current]:
            assert view.get_phantom_rows() == []
            for line in view.lines:
                assert line.diff_type == "equal"

    def test_incoming_has_extra_line(self):
        """Test alignment when incoming has a line not in result/current."""
        incoming_lines = ["a", "extra", "b"]
        result_lines = ["a", "b"]
        current_lines = ["a", "b"]

        incoming, result, current = create_three_way_alignment(
            incoming_lines, result_lines, current_lines
        )

        # All three should have same display row count
        assert len(incoming) == len(result) == len(current)

        # Find the "extra" line row
        extra_row = None
        for line in incoming.lines:
            if line.content == "extra":
                extra_row = line.display_row
                break

        assert extra_row is not None

        # Result and current should have phantom at that row
        assert result.lines[extra_row].is_phantom
        assert current.lines[extra_row].is_phantom

    def test_current_has_extra_line(self):
        """Test alignment when current has a line not in incoming/result."""
        incoming_lines = ["a", "b"]
        result_lines = ["a", "b"]
        current_lines = ["a", "extra", "b"]

        incoming, result, current = create_three_way_alignment(
            incoming_lines, result_lines, current_lines
        )

        assert len(incoming) == len(result) == len(current)

    def test_result_has_new_line(self):
        """Test alignment when result has a new line not in incoming/current."""
        incoming_lines = ["a", "b"]
        result_lines = ["a", "new", "b"]
        current_lines = ["a", "b"]

        incoming, result, current = create_three_way_alignment(
            incoming_lines, result_lines, current_lines
        )

        assert len(incoming) == len(result) == len(current)

        # Find the "new" line row
        new_row = None
        for line in result.lines:
            if line.content == "new":
                new_row = line.display_row
                break

        assert new_row is not None
        assert result.lines[new_row].diff_type == "added"

    def test_line_numbers_are_correct(self):
        """Test that line numbers correctly map to original file lines."""
        incoming_lines = ["a", "b", "c"]
        result_lines = ["a", "x", "c"]
        current_lines = ["a", "c"]

        incoming, result, current = create_three_way_alignment(
            incoming_lines, result_lines, current_lines
        )

        # Check incoming line numbers
        incoming_map = incoming.get_line_number_map()
        # Should have sequential real line numbers for non-phantom lines
        real_numbers = [v for v in incoming_map.values() if v >= 0]
        assert sorted(real_numbers) == list(range(len(incoming_lines)))

    def test_complex_merge_scenario(self):
        """Test a complex merge scenario with multiple differences."""
        incoming_lines = [
            "header",
            "incoming_only",
            "common1",
            "common2",
        ]
        result_lines = [
            "header",
            "common1",
            "new_in_result",
            "common2",
        ]
        current_lines = [
            "header",
            "common1",
            "common2",
            "current_only",
        ]

        incoming, result, current = create_three_way_alignment(
            incoming_lines, result_lines, current_lines
        )

        # All panels should have same row count
        assert len(incoming) == len(result) == len(current)

        # Check that header is on row 0 in all panels
        assert incoming.lines[0].content == "header"
        assert result.lines[0].content == "header"
        assert current.lines[0].content == "header"
