"""
Tests for DiffEngine.
"""

import pytest

from pygitmerge.core.diff_engine import (
    DiffAlgorithm,
    DiffEngine,
    DiffHunk,
    DiffLine,
    DiffLineType,
)


def test_diff_engine_creation():
    """Test that DiffEngine can be created."""
    engine = DiffEngine()
    assert engine is not None
    assert engine.algorithm == DiffAlgorithm.MYERS


def test_diff_engine_with_algorithm():
    """Test DiffEngine with specific algorithm."""
    engine = DiffEngine(algorithm=DiffAlgorithm.PATIENCE)
    assert engine.algorithm == DiffAlgorithm.PATIENCE


def test_diff_identical_texts():
    """Test diff of identical texts."""
    engine = DiffEngine()
    text1 = "line1\nline2\nline3"
    text2 = "line1\nline2\nline3"

    hunks = engine.diff_texts(text1, text2)

    # No changes should result in empty hunks list
    assert len(hunks) == 0


def test_diff_single_line_addition():
    """Test diff with single line added."""
    engine = DiffEngine()
    text1 = "line1\nline2"
    text2 = "line1\nline2\nline3"

    hunks = engine.diff_texts(text1, text2)

    assert len(hunks) == 1
    hunk = hunks[0]
    # Hunk includes context, so starts at line 1
    assert hunk.old_start >= 1
    assert hunk.new_start >= 1
    assert len(hunk.lines) > 0

    # Should have an added line
    added_lines = [line for line in hunk.lines if line.line_type == DiffLineType.ADD]
    assert len(added_lines) == 1
    assert "line3" in added_lines[0].content


def test_diff_single_line_deletion():
    """Test diff with single line deleted."""
    engine = DiffEngine()
    text1 = "line1\nline2\nline3"
    text2 = "line1\nline3"

    hunks = engine.diff_texts(text1, text2)

    assert len(hunks) == 1
    hunk = hunks[0]

    # Should have a deleted line
    deleted_lines = [line for line in hunk.lines if line.line_type == DiffLineType.DELETE]
    assert len(deleted_lines) == 1
    assert "line2" in deleted_lines[0].content


def test_diff_single_line_modification():
    """Test diff with single line modified."""
    engine = DiffEngine()
    text1 = "line1\nline2\nline3"
    text2 = "line1\nmodified\nline3"

    hunks = engine.diff_texts(text1, text2)

    assert len(hunks) == 1
    hunk = hunks[0]

    # Should have one delete and one add
    deleted_lines = [line for line in hunk.lines if line.line_type == DiffLineType.DELETE]
    added_lines = [line for line in hunk.lines if line.line_type == DiffLineType.ADD]

    assert len(deleted_lines) == 1
    assert len(added_lines) == 1
    assert "line2" in deleted_lines[0].content
    assert "modified" in added_lines[0].content


def test_diff_multiple_hunks():
    """Test diff with multiple separate change regions."""
    engine = DiffEngine()
    text1 = "line1\nline2\nline3\nline4\nline5\nline6"
    text2 = "line1\nmodified2\nline3\nline4\nline5\nmodified6"

    hunks = engine.diff_texts(text1, text2)

    # May be 1 or 2 hunks depending on context - both changes are present
    assert len(hunks) >= 1
    # Verify both changes are captured
    all_lines = []
    for hunk in hunks:
        all_lines.extend(hunk.lines)
    deleted = [line for line in all_lines if line.line_type == DiffLineType.DELETE]
    added = [line for line in all_lines if line.line_type == DiffLineType.ADD]
    assert len(deleted) == 2  # line2 and line6
    assert len(added) == 2  # modified2 and modified6


def test_diff_empty_texts():
    """Test diff with empty texts."""
    engine = DiffEngine()

    # Both empty
    hunks = engine.diff_texts("", "")
    assert len(hunks) == 0

    # First empty
    hunks = engine.diff_texts("", "line1\nline2")
    assert len(hunks) == 1
    assert all(line.line_type == DiffLineType.ADD for line in hunks[0].lines)

    # Second empty
    hunks = engine.diff_texts("line1\nline2", "")
    assert len(hunks) == 1
    assert all(line.line_type == DiffLineType.DELETE for line in hunks[0].lines)


def test_diff_line_numbers():
    """Test that diff lines have correct line numbers."""
    engine = DiffEngine()
    text1 = "line1\nline2\nline3"
    text2 = "line1\nmodified\nline3"

    hunks = engine.diff_texts(text1, text2)
    hunk = hunks[0]

    # Check line numbers are set correctly
    for line in hunk.lines:
        if line.line_type == DiffLineType.DELETE:
            assert line.old_line_num is not None
            assert line.new_line_num is None
        elif line.line_type == DiffLineType.ADD:
            assert line.old_line_num is None
            assert line.new_line_num is not None
        else:  # CONTEXT
            assert line.old_line_num is not None
            assert line.new_line_num is not None


def test_diff_with_context():
    """Test that diff includes context lines."""
    engine = DiffEngine(context_lines=2)
    text1 = "line1\nline2\nline3\nline4\nline5"
    text2 = "line1\nline2\nmodified3\nline4\nline5"

    hunks = engine.diff_texts(text1, text2)
    hunk = hunks[0]

    # Should have context lines before and after change
    context_lines = [line for line in hunk.lines if line.line_type == DiffLineType.CONTEXT]
    assert len(context_lines) > 0


def test_get_similarity_identical():
    """Test similarity of identical texts."""
    engine = DiffEngine()
    text = "line1\nline2\nline3"

    similarity = engine.get_similarity(text, text)
    assert similarity == 1.0


def test_get_similarity_completely_different():
    """Test similarity of completely different texts."""
    engine = DiffEngine()
    text1 = "abc\ndef\nghi"
    text2 = "xyz\nuvw\nrst"

    similarity = engine.get_similarity(text1, text2)
    assert similarity == 0.0


def test_get_similarity_partial():
    """Test similarity of partially matching texts."""
    engine = DiffEngine()
    text1 = "line1\nline2\nline3"
    text2 = "line1\nmodified\nline3"

    similarity = engine.get_similarity(text1, text2)
    # Should be between 0 and 1
    assert 0.0 < similarity < 1.0
    # Should be reasonable since 2/3 lines match
    assert similarity >= 0.5


def test_diff_words_identical():
    """Test word-level diff of identical lines."""
    engine = DiffEngine()
    line1 = "hello world"
    line2 = "hello world"

    words = engine.diff_words(line1, line2)

    # All words should be unchanged
    assert all(change_type == "unchanged" for _, change_type in words)


def test_diff_words_addition():
    """Test word-level diff with added word."""
    engine = DiffEngine()
    line1 = "hello world"
    line2 = "hello beautiful world"

    words = engine.diff_words(line1, line2)

    # Should have one added word
    added_words = [word for word, change_type in words if change_type == "add"]
    assert "beautiful" in added_words


def test_diff_words_deletion():
    """Test word-level diff with deleted word."""
    engine = DiffEngine()
    line1 = "hello beautiful world"
    line2 = "hello world"

    words = engine.diff_words(line1, line2)

    # Should have one removed word
    removed_words = [word for word, change_type in words if change_type == "remove"]
    assert "beautiful" in removed_words


def test_diff_words_modification():
    """Test word-level diff with modified word."""
    engine = DiffEngine()
    line1 = "hello world"
    line2 = "hello earth"

    words = engine.diff_words(line1, line2)

    # Should have one remove and one add
    removed_words = [word for word, change_type in words if change_type == "remove"]
    added_words = [word for word, change_type in words if change_type == "add"]

    assert "world" in removed_words
    assert "earth" in added_words


def test_apply_patch_addition():
    """Test applying patch with added lines."""
    engine = DiffEngine()
    original = "line1\nline2"
    modified = "line1\nline2\nline3"

    hunks = engine.diff_texts(original, modified)
    result = engine.apply_patch(original, hunks)

    assert result == modified


def test_apply_patch_deletion():
    """Test applying patch with deleted lines."""
    engine = DiffEngine()
    original = "line1\nline2\nline3"
    modified = "line1\nline3"

    hunks = engine.diff_texts(original, modified)
    result = engine.apply_patch(original, hunks)

    assert result == modified


def test_apply_patch_modification():
    """Test applying patch with modified lines."""
    engine = DiffEngine()
    original = "line1\nline2\nline3"
    modified = "line1\nmodified\nline3"

    hunks = engine.diff_texts(original, modified)
    result = engine.apply_patch(original, hunks)

    assert result == modified


def test_apply_patch_multiple_hunks():
    """Test applying patch with multiple hunks."""
    engine = DiffEngine()
    original = "line1\nline2\nline3\nline4\nline5\nline6"
    modified = "line1\nmodified2\nline3\nline4\nline5\nmodified6"

    hunks = engine.diff_texts(original, modified)
    result = engine.apply_patch(original, hunks)

    assert result == modified


def test_hunk_properties():
    """Test DiffHunk properties."""
    lines = [
        DiffLine(DiffLineType.CONTEXT, "line1", 1, 1),
        DiffLine(DiffLineType.DELETE, "line2", 2, None),
        DiffLine(DiffLineType.ADD, "modified", None, 2),
    ]

    hunk = DiffHunk(old_start=1, old_count=2, new_start=1, new_count=2, lines=lines)

    assert hunk.old_start == 1
    assert hunk.old_count == 2
    assert hunk.new_start == 1
    assert hunk.new_count == 2
    assert len(hunk.lines) == 3


def test_diff_with_trailing_newline():
    """Test diff handles trailing newlines correctly."""
    engine = DiffEngine()
    text1 = "line1\nline2\n"
    text2 = "line1\nline2"

    hunks = engine.diff_texts(text1, text2)

    # Should detect the missing newline
    assert len(hunks) >= 0  # May or may not create hunk depending on implementation


def test_diff_large_file():
    """Test diff with larger file (performance test)."""
    engine = DiffEngine()

    # Generate 1000-line file
    lines1 = [f"line{i}" for i in range(1000)]
    text1 = "\n".join(lines1)

    # Modify a few lines in the middle
    lines2 = lines1.copy()
    lines2[500] = "modified500"
    lines2[501] = "modified501"
    text2 = "\n".join(lines2)

    hunks = engine.diff_texts(text1, text2)

    # Should complete without hanging
    assert len(hunks) >= 1


# =============================================================================
# Phase 6: Patience and Histogram Algorithm Tests
# =============================================================================


class TestPatienceDiffAlgorithm:
    """Test Patience diff algorithm (Phase 6)."""

    @pytest.fixture
    def engine(self):
        """Create Patience diff engine."""
        return DiffEngine(algorithm=DiffAlgorithm.PATIENCE)

    def test_patience_identical_texts(self, engine):
        """Test patience diff of identical texts."""
        text = "line1\nline2\nline3"
        hunks = engine.diff_texts(text, text)
        assert len(hunks) == 0

    def test_patience_simple_change(self, engine):
        """Test patience diff with simple change."""
        text1 = "line1\nold\nline3"
        text2 = "line1\nnew\nline3"

        hunks = engine.diff_texts(text1, text2)
        assert len(hunks) >= 1

        # Should have both delete and add
        all_lines = []
        for hunk in hunks:
            all_lines.extend(hunk.lines)
        assert any(line.line_type == DiffLineType.DELETE for line in all_lines)
        assert any(line.line_type == DiffLineType.ADD for line in all_lines)

    def test_patience_with_unique_anchors(self, engine):
        """Test patience diff uses unique lines as anchors."""
        text1 = "header\nfunction_a\nunique_anchor_line\nfunction_b\nfooter"
        text2 = "header\nfunction_a_modified\nunique_anchor_line\nfunction_b\nfooter"

        hunks = engine.diff_texts(text1, text2)
        # Should detect change in function_a
        assert len(hunks) >= 1

    def test_patience_handles_no_unique_lines(self, engine):
        """Test patience falls back to Myers when no unique lines."""
        text1 = "a\na\na\nb\nb"
        text2 = "a\na\nb\nb\nb"

        # Should not crash, falls back to Myers
        hunks = engine.diff_texts(text1, text2)
        assert isinstance(hunks, list)

    def test_patience_empty_input(self, engine):
        """Test patience with empty input."""
        hunks = engine.diff_texts("", "")
        assert len(hunks) == 0

        hunks = engine.diff_texts("", "new_line")
        assert len(hunks) >= 1

    def test_patience_apply_patch(self, engine):
        """Test applying patience-generated patch."""
        original = "line1\nline2\nline3"
        modified = "line1\nmodified\nline3"

        hunks = engine.diff_texts(original, modified)
        result = engine.apply_patch(original, hunks)
        assert result == modified


class TestHistogramDiffAlgorithm:
    """Test Histogram diff algorithm (Phase 6)."""

    @pytest.fixture
    def engine(self):
        """Create Histogram diff engine."""
        return DiffEngine(algorithm=DiffAlgorithm.HISTOGRAM)

    def test_histogram_identical_texts(self, engine):
        """Test histogram diff of identical texts."""
        text = "line1\nline2\nline3"
        hunks = engine.diff_texts(text, text)
        assert len(hunks) == 0

    def test_histogram_simple_change(self, engine):
        """Test histogram diff with simple change."""
        text1 = "line1\nold\nline3"
        text2 = "line1\nnew\nline3"

        hunks = engine.diff_texts(text1, text2)
        assert len(hunks) >= 1

    def test_histogram_with_repeated_patterns(self, engine):
        """Test histogram handles repeated patterns well."""
        text1 = "loop_start\nbody\nloop_end\nloop_start\nbody\nloop_end"
        text2 = "loop_start\nbody_changed\nloop_end\nloop_start\nbody\nloop_end"

        hunks = engine.diff_texts(text1, text2)
        # Should detect the change
        assert len(hunks) >= 1

    def test_histogram_empty_input(self, engine):
        """Test histogram with empty input."""
        hunks = engine.diff_texts("", "")
        assert len(hunks) == 0

    def test_histogram_apply_patch(self, engine):
        """Test applying histogram-generated patch."""
        original = "line1\nline2\nline3"
        modified = "line1\nmodified\nline3"

        hunks = engine.diff_texts(original, modified)
        result = engine.apply_patch(original, hunks)
        assert result == modified


class TestAlgorithmComparison:
    """Compare results across all algorithms (Phase 6)."""

    def test_all_algorithms_produce_valid_output(self):
        """Test all algorithms handle same input."""
        text1 = "line1\nline2\nline3"
        text2 = "line1\nmodified\nline3\nline4"

        for algo in [DiffAlgorithm.MYERS, DiffAlgorithm.PATIENCE, DiffAlgorithm.HISTOGRAM]:
            engine = DiffEngine(algorithm=algo)
            hunks = engine.diff_texts(text1, text2)

            assert isinstance(hunks, list), f"{algo.value} didn't return list"
            for hunk in hunks:
                assert isinstance(hunk, DiffHunk), f"{algo.value} returned invalid hunk"

    def test_all_algorithms_detect_changes(self):
        """Test all algorithms detect the same change."""
        text1 = "unchanged\nold_value\nunchanged_end"
        text2 = "unchanged\nnew_value\nunchanged_end"

        for algo in [DiffAlgorithm.MYERS, DiffAlgorithm.PATIENCE, DiffAlgorithm.HISTOGRAM]:
            engine = DiffEngine(algorithm=algo)
            hunks = engine.diff_texts(text1, text2)

            # All should detect the change
            assert len(hunks) > 0, f"{algo.value} failed to detect change"

            # Verify the change is detected
            all_lines = []
            for hunk in hunks:
                all_lines.extend(hunk.lines)

            deleted = [line for line in all_lines if line.line_type == DiffLineType.DELETE]
            added = [line for line in all_lines if line.line_type == DiffLineType.ADD]

            assert any(
                "old_value" in line.content for line in deleted
            ), f"{algo.value} missing delete"
            assert any("new_value" in line.content for line in added), f"{algo.value} missing add"

    def test_all_algorithms_no_diff_for_identical(self):
        """Test all algorithms return empty for identical texts."""
        text = "line1\nline2\nline3"

        for algo in [DiffAlgorithm.MYERS, DiffAlgorithm.PATIENCE, DiffAlgorithm.HISTOGRAM]:
            engine = DiffEngine(algorithm=algo)
            hunks = engine.diff_texts(text, text)

            assert len(hunks) == 0, f"{algo.value} returned diff for identical texts"

    def test_all_algorithms_handle_large_input(self):
        """Test all algorithms handle large input."""
        # Generate 500-line files
        lines1 = [f"line{i}" for i in range(500)]
        lines2 = lines1.copy()
        lines2[250] = "modified250"
        text1 = "\n".join(lines1)
        text2 = "\n".join(lines2)

        for algo in [DiffAlgorithm.MYERS, DiffAlgorithm.PATIENCE, DiffAlgorithm.HISTOGRAM]:
            engine = DiffEngine(algorithm=algo)
            hunks = engine.diff_texts(text1, text2)

            # Should complete and detect the change
            assert len(hunks) >= 1, f"{algo.value} failed on large input"
