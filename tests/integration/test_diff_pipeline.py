"""
Integration tests for the diff pipeline.

Tests the flow: DiffEngine → DiffAlignment → DiffPreprocessing → DiffCache
all working together on realistic data.
"""

from pathlib import Path

from pygitmerge.core.diff_alignment import (
    AlignedView,
    create_three_way_alignment,
    create_two_way_alignment,
)
from pygitmerge.core.diff_cache import (
    CachedDiffResult,
    DiffCache,
    DiffCacheKey,
    cached_diff,
)
from pygitmerge.core.diff_engine import DiffAlgorithm, DiffEngine, DiffLineType
from pygitmerge.core.diff_preprocessing import preprocess_for_diff
from pygitmerge.core.git_wrapper import GitWrapper


class TestDiffEngineAlgorithms:
    """Test DiffEngine with all three algorithms on realistic input."""

    ORIGINAL = "def hello():\n    print('hello')\n    return True\n"
    MODIFIED = "def hello():\n    print('hello world')\n    return True\n    # comment\n"

    def test_myers_diff(self):
        engine = DiffEngine(DiffAlgorithm.MYERS)
        hunks = engine.diff_texts(self.ORIGINAL, self.MODIFIED)
        assert len(hunks) >= 1
        # Should detect the print line change and comment addition
        all_lines = [line for h in hunks for line in h.lines]
        adds = [l for l in all_lines if l.line_type == DiffLineType.ADD]
        deletes = [l for l in all_lines if l.line_type == DiffLineType.DELETE]
        assert len(adds) >= 1
        assert len(deletes) >= 1

    def test_patience_diff(self):
        engine = DiffEngine(DiffAlgorithm.PATIENCE)
        hunks = engine.diff_texts(self.ORIGINAL, self.MODIFIED)
        assert len(hunks) >= 1

    def test_histogram_diff(self):
        engine = DiffEngine(DiffAlgorithm.HISTOGRAM)
        hunks = engine.diff_texts(self.ORIGINAL, self.MODIFIED)
        assert len(hunks) >= 1

    def test_all_algorithms_agree_on_patch(self):
        """All algorithms should produce hunks that apply to the same result."""
        for algo in DiffAlgorithm:
            engine = DiffEngine(algo)
            hunks = engine.diff_texts(self.ORIGINAL, self.MODIFIED)
            patched = engine.apply_patch(self.ORIGINAL, hunks)
            assert patched == self.MODIFIED.rstrip("\n"), (
                f"Algorithm {algo.value} produced incorrect patch"
            )

    def test_identical_texts_no_hunks(self):
        engine = DiffEngine()
        hunks = engine.diff_texts(self.ORIGINAL, self.ORIGINAL)
        # No changes should produce no hunks (only context)
        change_lines = [l for h in hunks for l in h.lines if l.line_type != DiffLineType.CONTEXT]
        assert len(change_lines) == 0

    def test_empty_to_content(self):
        engine = DiffEngine()
        hunks = engine.diff_texts("", "line1\nline2\n")
        all_lines = [l for h in hunks for l in h.lines]
        adds = [l for l in all_lines if l.line_type == DiffLineType.ADD]
        assert len(adds) >= 2

    def test_word_level_diff(self):
        engine = DiffEngine()
        result = engine.diff_words("hello world foo", "hello bar foo")
        words = [w for w, _ in result]
        assert "hello" in words
        assert "foo" in words

    def test_similarity_score(self):
        engine = DiffEngine()
        assert engine.get_similarity("a\nb\nc", "a\nb\nc") == 1.0
        assert engine.get_similarity("a\nb\nc", "x\ny\nz") == 0.0
        score = engine.get_similarity("a\nb\nc", "a\nb\nd")
        assert 0.0 < score < 1.0


class TestTwoWayAlignment:
    """Test two-way diff alignment with phantom lines."""

    def test_alignment_same_height(self):
        left = ["line1", "line2", "line3"]
        right = ["line1", "modified", "line3"]
        left_view, right_view = create_two_way_alignment(left, right)

        assert len(left_view.lines) == len(right_view.lines)

    def test_alignment_with_additions(self):
        left = ["A", "B"]
        right = ["A", "X", "B"]
        left_view, right_view = create_two_way_alignment(left, right)

        # Views should be same height
        assert len(left_view.lines) == len(right_view.lines)
        # Left should have a phantom where X was added
        assert len(left_view.get_phantom_rows()) >= 1

    def test_alignment_with_deletions(self):
        left = ["A", "X", "B"]
        right = ["A", "B"]
        left_view, right_view = create_two_way_alignment(left, right)

        assert len(left_view.lines) == len(right_view.lines)
        # Right should have a phantom where X was deleted
        assert len(right_view.get_phantom_rows()) >= 1

    def test_alignment_preserves_content(self):
        left = ["hello", "world"]
        right = ["hello", "earth"]
        left_view, right_view = create_two_way_alignment(left, right)

        # Non-phantom lines should have real content
        real_left = [l for l in left_view.lines if not l.is_phantom]
        assert len(real_left) == 2
        assert real_left[0].content == "hello"

    def test_alignment_diff_type_map(self):
        left = ["same", "changed"]
        right = ["same", "modified"]
        left_view, right_view = create_two_way_alignment(left, right)

        left_types = left_view.get_diff_type_map()
        # Should contain both "equal" and non-equal types
        type_values = set(left_types.values())
        assert "equal" in type_values


class TestThreeWayAlignment:
    """Test three-way alignment for merge editor."""

    def test_three_way_same_height(self):
        incoming = ["A", "B", "C"]
        result = ["A", "B", "C"]
        current = ["A", "B", "C"]

        inc_view, res_view, cur_view = create_three_way_alignment(incoming, result, current)
        assert len(inc_view.lines) == len(res_view.lines) == len(cur_view.lines)

    def test_three_way_with_conflicts(self):
        incoming = ["A", "X", "C"]
        result = ["A", "B", "C"]
        current = ["A", "Y", "C"]

        inc_view, res_view, cur_view = create_three_way_alignment(incoming, result, current)
        # All panels same height
        assert len(inc_view.lines) == len(res_view.lines) == len(cur_view.lines)

        # Should detect differences
        inc_types = set(inc_view.get_diff_type_map().values())
        assert len(inc_types) > 1  # Not all "equal"

    def test_three_way_with_additions(self):
        incoming = ["A", "B", "C"]
        result = ["A", "NEW", "B", "C"]
        current = ["A", "B", "C"]

        inc_view, res_view, cur_view = create_three_way_alignment(incoming, result, current)
        assert len(inc_view.lines) == len(res_view.lines) == len(cur_view.lines)
        # Incoming and current should have phantoms
        assert len(inc_view.get_phantom_rows()) >= 1


class TestDiffPreprocessing:
    """Test diff preprocessing with ignore options."""

    def test_ignore_whitespace(self):
        content = "  hello   world  \n\tindented\t"
        result = preprocess_for_diff(content, ignore_whitespace=True)
        lines = result.split("\n")
        assert lines[0] == "hello world"

    def test_ignore_case(self):
        content = "Hello WORLD\nFoo Bar"
        result = preprocess_for_diff(content, ignore_case=True)
        assert result == "hello world\nfoo bar"

    def test_ignore_comments_python(self):
        content = "code line\n# comment\nmore code"
        result = preprocess_for_diff(content, ignore_comments=True, language="python")
        lines = result.split("\n")
        assert "# comment" not in lines

    def test_ignore_comments_javascript(self):
        content = "let x = 1;\n// comment\nlet y = 2;"
        result = preprocess_for_diff(content, ignore_comments=True, language="javascript")
        lines = result.split("\n")
        assert "// comment" not in lines

    def test_preprocessing_then_diff(self):
        """Integration: preprocess, then diff — whitespace-only changes should vanish."""
        original = "hello   world\nfoo  bar"
        modified = "hello world\nfoo bar"

        pre_orig = preprocess_for_diff(original, ignore_whitespace=True)
        pre_mod = preprocess_for_diff(modified, ignore_whitespace=True)

        engine = DiffEngine()
        hunks = engine.diff_texts(pre_orig, pre_mod)
        # After normalizing whitespace, texts should be identical
        change_lines = [l for h in hunks for l in h.lines if l.line_type != DiffLineType.CONTEXT]
        assert len(change_lines) == 0


class TestDiffCache:
    """Test diff cache hit/miss behavior."""

    def test_cache_miss_then_hit(self):
        cache = DiffCache(max_size=10)
        left = ["line1", "line2"]
        right = ["line1", "modified"]

        # First call — miss
        opcodes1 = cached_diff(left, right, cache=cache)
        assert cache.stats["misses"] == 1
        assert cache.stats["hits"] == 0

        # Second call — hit
        opcodes2 = cached_diff(left, right, cache=cache)
        assert cache.stats["hits"] == 1
        assert opcodes1 == opcodes2

    def test_cache_eviction(self):
        cache = DiffCache(max_size=2)

        # Fill cache with 3 entries (evicts first)
        cached_diff(["a"], ["b"], cache=cache)
        cached_diff(["c"], ["d"], cache=cache)
        cached_diff(["e"], ["f"], cache=cache)

        assert cache.stats["size"] == 2

    def test_cache_key_from_content(self):
        key1 = DiffCacheKey.from_content("hello", "world")
        key2 = DiffCacheKey.from_content("hello", "world")
        key3 = DiffCacheKey.from_content("hello", "different")

        assert key1 == key2
        assert key1 != key3

    def test_cache_clear(self):
        cache = DiffCache(max_size=10)
        cached_diff(["a"], ["b"], cache=cache)
        assert cache.stats["size"] == 1

        cache.clear()
        assert cache.stats["size"] == 0
        assert cache.stats["hits"] == 0
        assert cache.stats["misses"] == 0


class TestDiffPipelineEndToEnd:
    """End-to-end tests combining multiple diff pipeline stages."""

    def test_preprocess_align_cache(self):
        """Full pipeline: preprocess → alignment → cache."""
        original = "def foo():\n    return 1\n"
        modified = "def foo():\n    return 2\n    # new line\n"

        # Preprocess
        pre_orig = preprocess_for_diff(original)
        pre_mod = preprocess_for_diff(modified)

        # Split into lines for alignment
        orig_lines = pre_orig.splitlines()
        mod_lines = pre_mod.splitlines()

        # Two-way alignment
        left_view, right_view = create_two_way_alignment(orig_lines, mod_lines)
        assert len(left_view.lines) == len(right_view.lines)

        # Cache the diff
        cache = DiffCache(max_size=10)
        opcodes = cached_diff(orig_lines, mod_lines, cache=cache)
        assert len(opcodes) >= 1
        assert cache.stats["misses"] == 1

    def test_git_diff_with_real_repo(self, mock_repo: Path):
        """Integration: get diff from real git repo, then process it."""
        gw = GitWrapper(mock_repo)

        # Modify a file
        (mock_repo / "README.md").write_text("modified line 1\nline 2\n")

        # Get diff from git
        diff_text = gw.get_file_diff(Path("README.md"))
        assert len(diff_text) > 0
        assert "modified" in diff_text or "+" in diff_text

    def test_staged_diff_pipeline(self, mock_repo: Path):
        """Staged diff: modify, stage, get staged diff."""
        gw = GitWrapper(mock_repo)

        (mock_repo / "README.md").write_text("staged content\n")
        gw.stage_file(Path("README.md"))

        diff_text = gw.get_file_diff(Path("README.md"), staged=True)
        assert len(diff_text) > 0

    def test_commit_files_pipeline(self, mock_repo: Path):
        """Get files changed in a commit."""
        gw = GitWrapper(mock_repo)

        (mock_repo / "new.txt").write_text("content\n")
        gw.stage_file(Path("new.txt"))
        sha = gw.create_commit("Add new file")

        files = gw.get_commit_files(sha)
        paths = [f["path"] for f in files]
        assert "new.txt" in paths
        assert any(f["status"] == "A" for f in files if f["path"] == "new.txt")

    def test_compare_commits_pipeline(self, mock_repo: Path):
        """Compare two commits and get changes."""
        gw = GitWrapper(mock_repo)

        commits_before = gw.list_commits(limit=1)
        sha1 = commits_before[0].sha

        (mock_repo / "README.md").write_text("v2\n")
        gw.stage_file(Path("README.md"))
        sha2 = gw.create_commit("Update README")

        diff = gw.compare_commits(sha1, sha2)
        assert diff is not None
