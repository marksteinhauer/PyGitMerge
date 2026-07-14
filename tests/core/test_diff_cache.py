"""
Tests for diff_cache module (Phase 5 Performance).

Tests:
- DiffCache LRU behavior
- Cache hit/miss tracking
- Cached diff computation
- ChunkedDiffProcessor
"""

import pytest

from pygitmerge.core.diff_cache import (
    CachedDiffResult,
    ChunkedDiffProcessor,
    DiffCache,
    DiffCacheKey,
    cached_diff,
    get_diff_cache,
)


class TestDiffCacheKey:
    """Test DiffCacheKey creation and hashing."""

    def test_from_content_strings(self):
        """Test creating cache key from string content."""
        key = DiffCacheKey.from_content("line1\nline2", "line1\nline3")
        assert key.left_hash
        assert key.right_hash
        assert key.left_hash != key.right_hash

    def test_from_content_lists(self):
        """Test creating cache key from list content."""
        key = DiffCacheKey.from_content(["line1", "line2"], ["line1", "line3"])
        assert key.left_hash
        assert key.right_hash

    def test_same_content_same_key(self):
        """Test that same content produces same key."""
        key1 = DiffCacheKey.from_content("a\nb\nc", "x\ny\nz")
        key2 = DiffCacheKey.from_content("a\nb\nc", "x\ny\nz")
        assert key1 == key2

    def test_different_content_different_key(self):
        """Test that different content produces different key."""
        key1 = DiffCacheKey.from_content("a\nb\nc", "x\ny\nz")
        key2 = DiffCacheKey.from_content("a\nb\nc", "x\ny\nw")  # different
        assert key1 != key2

    def test_key_is_hashable(self):
        """Test that cache key can be used in dict."""
        key = DiffCacheKey.from_content("test", "test2")
        d = {key: "value"}
        assert d[key] == "value"


class TestDiffCache:
    """Test DiffCache LRU behavior."""

    def test_put_and_get(self):
        """Test basic put and get operations."""
        cache = DiffCache(max_size=10)
        key = DiffCacheKey.from_content("a", "b")
        result = CachedDiffResult(
            opcodes=[("equal", 0, 1, 0, 1)],
            left_lines=["a"],
            right_lines=["b"],
        )

        cache.put(key, result)
        retrieved = cache.get(key)

        assert retrieved is not None
        assert retrieved.opcodes == result.opcodes

    def test_cache_miss(self):
        """Test cache miss returns None."""
        cache = DiffCache(max_size=10)
        key = DiffCacheKey.from_content("not", "cached")

        result = cache.get(key)
        assert result is None

    def test_lru_eviction(self):
        """Test LRU eviction when cache is full."""
        cache = DiffCache(max_size=3)

        # Add 3 items
        for i in range(3):
            key = DiffCacheKey.from_content(f"left{i}", f"right{i}")
            result = CachedDiffResult(opcodes=[], left_lines=[], right_lines=[])
            cache.put(key, result)

        # First key should still be present
        key0 = DiffCacheKey.from_content("left0", "right0")
        assert cache.get(key0) is not None

        # Add one more (should evict key0 since we just accessed it, so key1 is oldest)
        key3 = DiffCacheKey.from_content("left3", "right3")
        cache.put(key3, CachedDiffResult(opcodes=[], left_lines=[], right_lines=[]))

        # key0 was accessed recently, should still be there
        # key1 was oldest, should be evicted
        key1 = DiffCacheKey.from_content("left1", "right1")
        assert cache.get(key1) is None

    def test_stats_tracking(self):
        """Test hit/miss statistics."""
        cache = DiffCache(max_size=10)
        key = DiffCacheKey.from_content("a", "b")
        result = CachedDiffResult(opcodes=[], left_lines=[], right_lines=[])

        # Miss
        cache.get(key)
        assert cache.stats["misses"] == 1
        assert cache.stats["hits"] == 0

        # Put and hit
        cache.put(key, result)
        cache.get(key)
        assert cache.stats["hits"] == 1
        assert cache.stats["misses"] == 1
        assert cache.stats["hit_rate"] == 0.5

    def test_clear(self):
        """Test clearing the cache."""
        cache = DiffCache(max_size=10)
        key = DiffCacheKey.from_content("a", "b")
        cache.put(key, CachedDiffResult(opcodes=[], left_lines=[], right_lines=[]))

        # Verify item is in cache
        assert cache.stats["size"] == 1

        cache.clear()

        # After clear, size should be 0 and stats reset
        assert cache.stats["size"] == 0
        assert cache.stats["hits"] == 0
        assert cache.stats["misses"] == 0

        # Getting a cleared item should return None (and register a miss)
        assert cache.get(key) is None
        assert cache.stats["misses"] == 1


class TestCachedDiff:
    """Test cached_diff function."""

    def test_cached_diff_computes_correctly(self):
        """Test that cached_diff produces correct opcodes."""
        left = ["line1", "line2", "line3"]
        right = ["line1", "line2", "line4"]  # line3 -> line4

        opcodes = cached_diff(left, right)

        # Should have equal for first two lines, replace for third
        tags = [op[0] for op in opcodes]
        assert "equal" in tags
        assert "replace" in tags or "delete" in tags or "insert" in tags

    def test_cached_diff_uses_cache(self):
        """Test that repeated calls use cache."""
        cache = DiffCache(max_size=10)
        left = ["a", "b", "c"]
        right = ["a", "b", "d"]

        # First call
        cached_diff(left, right, cache)
        assert cache.stats["misses"] == 1

        # Second call - should hit cache
        cached_diff(left, right, cache)
        assert cache.stats["hits"] == 1

    def test_global_cache(self):
        """Test that global cache is accessible."""
        cache = get_diff_cache()
        assert cache is not None
        assert isinstance(cache, DiffCache)


class TestChunkedDiffProcessor:
    """Test ChunkedDiffProcessor for large file handling."""

    def test_iter_chunks_small_file(self):
        """Test chunking with small file."""
        processor = ChunkedDiffProcessor(chunk_size=10)
        lines = ["line" + str(i) for i in range(5)]

        chunks = list(processor.iter_chunks(lines))

        assert len(chunks) == 1
        assert chunks[0] == (0, 5, lines)

    def test_iter_chunks_large_file(self):
        """Test chunking with large file."""
        processor = ChunkedDiffProcessor(chunk_size=10)
        lines = ["line" + str(i) for i in range(25)]

        chunks = list(processor.iter_chunks(lines))

        assert len(chunks) == 3
        assert chunks[0] == (0, 10, lines[0:10])
        assert chunks[1] == (10, 20, lines[10:20])
        assert chunks[2] == (20, 25, lines[20:25])

    def test_progress_tracking(self):
        """Test progress is tracked during iteration."""
        processor = ChunkedDiffProcessor(chunk_size=10)
        lines = ["line" + str(i) for i in range(30)]

        iterator = processor.iter_chunks(lines)
        next(iterator)
        assert processor.progress == pytest.approx(1 / 3, rel=0.1)

        next(iterator)
        assert processor.progress == pytest.approx(2 / 3, rel=0.1)

        next(iterator)
        assert processor.progress == pytest.approx(1.0)

    def test_cancellation(self):
        """Test cancellation stops iteration."""
        processor = ChunkedDiffProcessor(chunk_size=10)
        lines = ["line" + str(i) for i in range(50)]

        iterator = processor.iter_chunks(lines)
        next(iterator)  # Get first chunk

        processor.cancel()

        with pytest.raises(StopIteration):
            next(iterator)

        assert processor.is_cancelled

    def test_reset(self):
        """Test reset clears state."""
        processor = ChunkedDiffProcessor(chunk_size=10)
        processor._current_chunk = 5
        processor._cancelled = True

        processor.reset()

        assert processor._current_chunk == 0
        assert not processor._cancelled


class TestPerformance:
    """Performance-related tests."""

    def test_cache_improves_repeated_diff(self):
        """Test that caching improves performance for repeated diffs."""
        import time

        # Create moderately large content
        left = ["line" + str(i) for i in range(500)]
        right = ["line" + str(i) if i % 10 != 0 else "changed" + str(i) for i in range(500)]

        cache = DiffCache(max_size=10)

        # First call (uncached)
        start = time.perf_counter()
        cached_diff(left, right, cache)
        first_time = time.perf_counter() - start

        # Second call (cached)
        start = time.perf_counter()
        cached_diff(left, right, cache)
        second_time = time.perf_counter() - start

        # Cached call should be significantly faster
        assert second_time < first_time * 0.5  # At least 2x faster

    def test_empty_content_handling(self):
        """Test handling of empty content."""
        opcodes = cached_diff([], [])
        assert opcodes == [("equal", 0, 0, 0, 0)] or opcodes == []

        opcodes = cached_diff(["a"], [])
        assert len(opcodes) > 0

        opcodes = cached_diff([], ["a"])
        assert len(opcodes) > 0
