"""
Tests for ConflictResolver.
"""

from pathlib import Path

import pytest

from pygitmerge.core.conflict_resolver import ConflictResolver
from pygitmerge.models.conflict import (
    Conflict,
    ConflictMarker,
    ConflictType,
    ResolutionStrategy,
)


def test_conflict_resolver_creation():
    """Test that ConflictResolver can be created."""
    resolver = ConflictResolver()
    assert resolver is not None


def test_parse_conflict_markers_standard():
    """Test parsing standard conflict markers."""
    resolver = ConflictResolver()

    content = """line1
line2
<<<<<<< HEAD
ours line 3
ours line 4
=======
theirs line 3
theirs line 4
>>>>>>> branch
line5
"""

    conflicts = resolver.parse_file_conflicts(content)

    assert len(conflicts) == 1
    marker = conflicts[0]
    assert marker.start_line == 3
    assert len(marker.ours_content) == 2
    assert len(marker.theirs_content) == 2
    assert "ours line 3" in marker.ours_content[0]
    assert "theirs line 3" in marker.theirs_content[0]


def test_parse_conflict_markers_with_base():
    """Test parsing conflict markers with base (3-way merge)."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
ours
||||||| merged common ancestors
base
=======
theirs
>>>>>>> branch
line2
"""

    conflicts = resolver.parse_file_conflicts(content)

    assert len(conflicts) == 1
    marker = conflicts[0]
    assert marker.has_base
    assert len(marker.base_content) == 1
    assert "base" in marker.base_content[0]
    assert len(marker.ours_content) == 1
    assert len(marker.theirs_content) == 1


def test_parse_multiple_conflicts():
    """Test parsing multiple conflict regions in one file."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
ours1
=======
theirs1
>>>>>>> branch
line2
line3
<<<<<<< HEAD
ours2
=======
theirs2
>>>>>>> branch
line4
"""

    conflicts = resolver.parse_file_conflicts(content)

    assert len(conflicts) == 2
    assert conflicts[0].start_line < conflicts[1].start_line


def test_resolve_trivial_ours_same_as_base():
    """Test resolving trivial conflict where ours equals base."""
    resolver = ConflictResolver()

    marker = ConflictMarker(
        start_line=1,
        end_line=5,
        base_content=["line1", "line2"],
        ours_content=["line1", "line2"],
        theirs_content=["modified1", "line2"],
    )

    assert marker.is_trivial()

    strategy, content = resolver.resolve_trivial(marker)

    assert strategy == ResolutionStrategy.TAKE_THEIRS
    assert content == marker.theirs_content


def test_resolve_trivial_theirs_same_as_base():
    """Test resolving trivial conflict where theirs equals base."""
    resolver = ConflictResolver()

    marker = ConflictMarker(
        start_line=1,
        end_line=5,
        base_content=["line1", "line2"],
        ours_content=["modified1", "line2"],
        theirs_content=["line1", "line2"],
    )

    assert marker.is_trivial()

    strategy, content = resolver.resolve_trivial(marker)

    assert strategy == ResolutionStrategy.TAKE_OURS
    assert content == marker.ours_content


def test_resolve_trivial_both_same():
    """Test resolving trivial conflict where both sides are identical."""
    resolver = ConflictResolver()

    marker = ConflictMarker(
        start_line=1,
        end_line=5,
        base_content=["line1", "line2"],
        ours_content=["modified1", "line2"],
        theirs_content=["modified1", "line2"],
    )

    assert marker.is_trivial()

    strategy, content = resolver.resolve_trivial(marker)

    assert strategy in (ResolutionStrategy.TAKE_OURS, ResolutionStrategy.TAKE_THEIRS)
    assert content == marker.ours_content


def test_resolve_non_trivial():
    """Test that non-trivial conflicts return None."""
    resolver = ConflictResolver()

    marker = ConflictMarker(
        start_line=1,
        end_line=5,
        base_content=["line1", "line2"],
        ours_content=["modified1", "line2"],
        theirs_content=["different1", "line2"],
    )

    assert not marker.is_trivial()

    result = resolver.resolve_trivial(marker)

    assert result is None


def test_apply_resolution_take_ours():
    """Test applying TAKE_OURS resolution."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
ours
=======
theirs
>>>>>>> branch
line2
"""

    marker = ConflictMarker(
        start_line=2,
        end_line=6,
        ours_content=["ours"],
        theirs_content=["theirs"],
    )

    resolved = resolver.apply_resolution(
        content, marker, ResolutionStrategy.TAKE_OURS
    )

    assert "<<<<<<< HEAD" not in resolved
    assert "=======\n" not in resolved
    assert ">>>>>>>" not in resolved
    assert "ours" in resolved
    assert "theirs" not in resolved


def test_apply_resolution_take_theirs():
    """Test applying TAKE_THEIRS resolution."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
ours
=======
theirs
>>>>>>> branch
line2
"""

    marker = ConflictMarker(
        start_line=2,
        end_line=6,
        ours_content=["ours"],
        theirs_content=["theirs"],
    )

    resolved = resolver.apply_resolution(
        content, marker, ResolutionStrategy.TAKE_THEIRS
    )

    assert "<<<<<<< HEAD" not in resolved
    assert "theirs" in resolved
    assert "ours" not in resolved


def test_apply_resolution_take_both():
    """Test applying TAKE_BOTH resolution."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
ours
=======
theirs
>>>>>>> branch
line2
"""

    marker = ConflictMarker(
        start_line=2,
        end_line=6,
        ours_content=["ours"],
        theirs_content=["theirs"],
    )

    resolved = resolver.apply_resolution(
        content, marker, ResolutionStrategy.TAKE_BOTH
    )

    assert "ours" in resolved
    assert "theirs" in resolved
    assert "<<<<<<< HEAD" not in resolved


def test_auto_resolve_all_trivial():
    """Test auto-resolving all trivial conflicts in content."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
same
||||||| merged common ancestors
same
=======
modified
>>>>>>> branch
line2
"""

    resolved_content, markers = resolver.auto_resolve(content)

    # This conflict is trivial (ours = base), should be resolved
    assert "<<<<<<< HEAD" not in resolved_content
    assert "modified" in resolved_content
    assert "same" not in resolved_content

    # Should have resolved marker info
    assert len(markers) == 1
    assert markers[0].resolved
    assert markers[0].strategy == ResolutionStrategy.AUTO


def test_auto_resolve_mixed_conflicts():
    """Test auto-resolve with mix of trivial and non-trivial conflicts."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
same
||||||| merged common ancestors
same
=======
modified
>>>>>>> branch
line2
<<<<<<< HEAD
ours
=======
theirs
>>>>>>> branch
line3
"""

    resolved_content, markers = resolver.auto_resolve(content)

    # First conflict should be resolved (trivial)
    # Second conflict should remain (non-trivial without base)
    assert markers[0].resolved
    assert not markers[1].resolved


def test_create_conflict_model():
    """Test creating Conflict model from parsed markers."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
ours
=======
theirs
>>>>>>> branch
line2
"""

    markers = resolver.parse_file_conflicts(content)

    conflict = Conflict(
        file_path=Path("test.txt"),
        conflict_type=ConflictType.CONTENT,
        markers=markers,
        our_content=content,
        their_content=content,
    )

    assert conflict.has_markers
    assert conflict.marker_count == 1
    assert not conflict.resolved


def test_parse_empty_file():
    """Test parsing file with no conflicts."""
    resolver = ConflictResolver()

    content = "line1\nline2\nline3"

    conflicts = resolver.parse_file_conflicts(content)

    assert len(conflicts) == 0


def test_parse_incomplete_markers():
    """Test handling incomplete or malformed markers."""
    resolver = ConflictResolver()

    # Missing closing marker
    content = """line1
<<<<<<< HEAD
ours
=======
theirs
line2
"""

    # Should handle gracefully (may return empty or partial parse)
    conflicts = resolver.parse_file_conflicts(content)
    # Implementation may vary, just ensure it doesn't crash
    assert isinstance(conflicts, list)


def test_resolve_with_custom_content():
    """Test applying custom resolution content."""
    resolver = ConflictResolver()

    content = """line1
<<<<<<< HEAD
ours
=======
theirs
>>>>>>> branch
line2
"""

    marker = ConflictMarker(
        start_line=2,
        end_line=6,
        ours_content=["ours"],
        theirs_content=["theirs"],
        resolution=["custom resolution"],
    )

    resolved = resolver.apply_custom_resolution(content, marker)

    assert "custom resolution" in resolved
    assert "ours" not in resolved
    assert "theirs" not in resolved
    assert "<<<<<<< HEAD" not in resolved


def test_marker_line_count():
    """Test ConflictMarker line_count property."""
    marker = ConflictMarker(
        start_line=10,
        end_line=20,
        ours_content=["line1", "line2"],
        theirs_content=["line3"],
    )

    assert marker.line_count == 11  # 20 - 10 + 1


def test_marker_has_base_property():
    """Test ConflictMarker has_base property."""
    # Without base
    marker1 = ConflictMarker(
        start_line=1,
        end_line=5,
        ours_content=["ours"],
        theirs_content=["theirs"],
    )
    assert not marker1.has_base

    # With base
    marker2 = ConflictMarker(
        start_line=1,
        end_line=5,
        base_content=["base"],
        ours_content=["ours"],
        theirs_content=["theirs"],
    )
    assert marker2.has_base


def test_resolve_strategy_priorities():
    """Test that resolution strategies are applied correctly."""
    resolver = ConflictResolver()

    # Test with different scenarios
    scenarios = [
        # (base, ours, theirs, expected_strategy)
        (["a"], ["a"], ["b"], ResolutionStrategy.TAKE_THEIRS),  # ours=base
        (["a"], ["b"], ["a"], ResolutionStrategy.TAKE_OURS),  # theirs=base
        (["a"], ["b"], ["b"], ResolutionStrategy.TAKE_OURS),  # ours=theirs
    ]

    for base, ours, theirs, expected in scenarios:
        marker = ConflictMarker(
            start_line=1,
            end_line=5,
            base_content=base,
            ours_content=ours,
            theirs_content=theirs,
        )

        if marker.is_trivial():
            strategy, _ = resolver.resolve_trivial(marker)
            assert strategy == expected
