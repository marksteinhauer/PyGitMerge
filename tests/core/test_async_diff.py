"""
Tests for async_diff module (pure Python version).

Tests:
- AsyncDiffLoader sync loading
- AsyncDiffLoader async loading with callbacks
- AsyncDiffLoader threshold detection
- AsyncDiffResult structure
- DiffWorker functionality
"""

import threading
import time

import pytest

from pygitmerge.core.async_diff import (
    AsyncDiffLoader,
    AsyncDiffResult,
    DiffWorker,
)


@pytest.fixture
def async_loader():
    """Create AsyncDiffLoader instance."""
    return AsyncDiffLoader()


class TestAsyncDiffLoader:
    """Test AsyncDiffLoader functionality."""

    def test_should_load_async_small_file(self, async_loader):
        """Test that small files don't trigger async loading."""
        incoming = ["line" + str(i) for i in range(100)]
        result = ["line" + str(i) for i in range(100)]
        current = ["line" + str(i) for i in range(100)]

        should_async = async_loader.should_load_async(incoming, result, current)
        assert not should_async

    def test_should_load_async_large_file(self, async_loader):
        """Test that large files trigger async loading."""
        incoming = ["line" + str(i) for i in range(300)]
        result = ["line" + str(i) for i in range(300)]
        current = ["line" + str(i) for i in range(300)]

        should_async = async_loader.should_load_async(incoming, result, current)
        assert should_async

    def test_load_sync_returns_result(self, async_loader):
        """Test synchronous loading returns valid result."""
        incoming = ["line1", "line2", "line3"]
        result = ["line1", "line2", "line4"]  # Changed
        current = ["line1", "line2", "line4"]

        diff_result = async_loader.load_sync(incoming, result, current)

        assert isinstance(diff_result, AsyncDiffResult)
        assert diff_result.incoming_view is not None
        assert diff_result.result_view is not None
        assert diff_result.current_view is not None
        assert diff_result.elapsed_ms >= 0

    def test_load_sync_aligned_views_match_length(self, async_loader):
        """Test that aligned views have matching lengths."""
        incoming = ["a", "b", "c"]
        result = ["a", "x", "c"]  # Middle line different
        current = ["a", "x", "c"]

        diff_result = async_loader.load_sync(incoming, result, current)

        # All views should have same number of lines after alignment
        assert len(diff_result.incoming_view) == len(diff_result.result_view)
        assert len(diff_result.result_view) == len(diff_result.current_view)

    def test_load_sync_empty_content(self, async_loader):
        """Test handling of empty content."""
        diff_result = async_loader.load_sync([], [], [])

        assert isinstance(diff_result, AsyncDiffResult)
        assert len(diff_result.incoming_view) == 0

    def test_is_loading_initially_false(self, async_loader):
        """Test that is_loading is initially False."""
        assert not async_loader.is_loading

    def test_cancel_when_not_loading(self, async_loader):
        """Test that cancel() is safe when not loading."""
        async_loader.cancel()  # Should not raise
        assert not async_loader.is_loading


class TestAsyncDiffLoaderCallbacks:
    """Test AsyncDiffLoader callback functionality."""

    def test_set_result_callback(self, async_loader):
        """Test setting result callback."""
        results = []
        async_loader.set_result_callback(lambda r: results.append(r))

        # load_sync doesn't trigger callbacks, only load_async does
        async_loader.load_sync(["a"], ["a"], ["a"])
        assert async_loader._on_result_ready is not None

    def test_load_async_calls_callbacks(self, async_loader):
        """Test that async loading calls all callbacks."""
        events = {
            "started": False,
            "progress": [],
            "result": None,
            "error": None,
            "cancelled": False,
        }

        async_loader.set_loading_started_callback(lambda: events.update({"started": True}))
        async_loader.set_progress_callback(lambda p, m: events["progress"].append((p, m)))
        async_loader.set_result_callback(lambda r: events.update({"result": r}))
        async_loader.set_error_callback(lambda e: events.update({"error": e}))
        async_loader.set_cancelled_callback(lambda: events.update({"cancelled": True}))

        # Start async loading
        incoming = ["line1", "line2"]
        result = ["line1", "line3"]
        current = ["line1", "line3"]

        async_loader.load_async(incoming, result, current)

        # Wait for completion
        time.sleep(0.5)

        assert events["started"] is True
        assert events["result"] is not None
        assert isinstance(events["result"], AsyncDiffResult)
        assert events["error"] is None
        assert events["cancelled"] is False
        assert len(events["progress"]) > 0

    def test_load_async_progress_increases(self, async_loader):
        """Test that progress values increase."""
        progress_values = []
        async_loader.set_progress_callback(lambda p, m: progress_values.append(p))

        async_loader.load_async(["a", "b"], ["a", "c"], ["a", "c"])
        time.sleep(0.5)

        # Progress should be monotonically increasing
        for i in range(1, len(progress_values)):
            assert progress_values[i] >= progress_values[i - 1]

        # Should reach 100%
        assert 100 in progress_values

    def test_cancel_async_loading(self, async_loader):
        """Test cancelling async loading."""
        cancelled = {"value": False}
        async_loader.set_cancelled_callback(lambda: cancelled.update({"value": True}))

        # Start with large content to ensure it takes some time
        large_content = ["line" + str(i) for i in range(1000)]
        async_loader.load_async(large_content, large_content, large_content)

        # Cancel immediately
        async_loader.cancel()

        # Wait a bit
        time.sleep(0.2)

        # Should not be loading anymore
        assert not async_loader.is_loading


class TestAsyncDiffResult:
    """Test AsyncDiffResult structure."""

    def test_result_contains_all_fields(self, async_loader):
        """Test that result contains all expected fields."""
        incoming = ["line1", "line2"]
        result = ["line1", "line3"]
        current = ["line1", "line3"]

        diff_result = async_loader.load_sync(incoming, result, current)

        # Check all fields exist
        assert hasattr(diff_result, "incoming_view")
        assert hasattr(diff_result, "result_view")
        assert hasattr(diff_result, "current_view")
        assert hasattr(diff_result, "incoming_blocks")
        assert hasattr(diff_result, "current_blocks")
        assert hasattr(diff_result, "elapsed_ms")

    def test_diff_blocks_are_lists(self, async_loader):
        """Test that diff blocks are lists."""
        incoming = ["a", "b"]
        result = ["a", "c"]
        current = ["a", "c"]

        diff_result = async_loader.load_sync(incoming, result, current)

        assert isinstance(diff_result.incoming_blocks, list)
        assert isinstance(diff_result.current_blocks, list)


class TestDiffWorker:
    """Test DiffWorker functionality."""

    def test_worker_creation(self):
        """Test DiffWorker can be created."""
        worker = DiffWorker()
        assert worker is not None

    def test_worker_set_content(self):
        """Test setting content on worker."""
        worker = DiffWorker()
        worker.set_content(
            incoming_lines=["a", "b"],
            result_lines=["a", "c"],
            current_lines=["a", "c"],
        )
        assert worker._incoming_lines == ["a", "b"]
        assert worker._result_lines == ["a", "c"]
        assert worker._current_lines == ["a", "c"]

    def test_worker_cancel(self):
        """Test worker cancellation."""
        worker = DiffWorker()
        assert not worker._cancelled

        worker.cancel()
        assert worker._cancelled

    def test_worker_run_with_callbacks(self):
        """Test worker run with callbacks."""
        worker = DiffWorker()
        worker.set_content(["a", "b"], ["a", "c"], ["a", "c"])

        results = {"progress": [], "finished": None, "error": None}

        worker.set_progress_callback(lambda p, m: results["progress"].append(p))
        worker.set_finished_callback(lambda r: results.update({"finished": r}))
        worker.set_error_callback(lambda e: results.update({"error": e}))

        worker.run()

        assert results["finished"] is not None
        assert results["error"] is None
        assert len(results["progress"]) > 0
        assert 100 in results["progress"]

    def test_worker_run_in_thread(self):
        """Test worker can run in a separate thread."""
        worker = DiffWorker()
        worker.set_content(["a", "b"], ["a", "c"], ["a", "c"])

        results = {"finished": None}
        worker.set_finished_callback(lambda r: results.update({"finished": r}))

        thread = threading.Thread(target=worker.run)
        thread.start()
        thread.join(timeout=5.0)

        assert results["finished"] is not None


class TestThresholds:
    """Test async loading thresholds."""

    def test_threshold_constant(self, async_loader):
        """Test that threshold constant is reasonable."""
        assert async_loader.ASYNC_THRESHOLD > 0
        assert async_loader.ASYNC_THRESHOLD < 10000  # Reasonable upper bound

    def test_threshold_boundary(self, async_loader):
        """Test behavior at threshold boundary."""
        threshold = async_loader.ASYNC_THRESHOLD

        # Just under threshold (divided by 3 for the three inputs)
        size = (threshold // 3) - 1
        incoming = ["line"] * size
        result = ["line"] * size
        current = ["line"] * size

        # Should be sync
        assert not async_loader.should_load_async(incoming, result, current)

        # Add enough to go over
        incoming = ["line"] * (threshold // 2)
        result = ["line"] * (threshold // 2)

        # Should now be async
        assert async_loader.should_load_async(incoming, result, current)


class TestIntegration:
    """Integration tests for async diff."""

    def test_sync_load_with_conflicts(self, async_loader):
        """Test sync loading with content that has differences."""
        incoming = [
            "# Header",
            "line 1",
            "incoming only",
            "line 3",
        ]
        result = [
            "# Header",
            "line 1",
            "result version",
            "line 3",
        ]
        current = [
            "# Header",
            "line 1",
            "current only",
            "line 3",
        ]

        diff_result = async_loader.load_sync(incoming, result, current)

        # Should have blocks showing differences
        assert len(diff_result.incoming_blocks) > 0 or len(diff_result.current_blocks) > 0

    def test_sync_load_identical_content(self, async_loader):
        """Test sync loading with identical content."""
        lines = ["line1", "line2", "line3"]

        diff_result = async_loader.load_sync(lines, lines, lines)

        # No differences, so no blocks
        assert len(diff_result.incoming_blocks) == 0
        assert len(diff_result.current_blocks) == 0

    def test_async_load_completes(self, async_loader):
        """Test that async loading completes successfully."""
        result_holder = {"result": None}

        async_loader.set_result_callback(lambda r: result_holder.update({"result": r}))

        incoming = ["a", "b", "c"]
        result = ["a", "x", "c"]
        current = ["a", "y", "c"]

        async_loader.load_async(incoming, result, current)

        # Wait for completion
        start = time.time()
        while result_holder["result"] is None and time.time() - start < 5.0:
            time.sleep(0.1)

        assert result_holder["result"] is not None
        assert isinstance(result_holder["result"], AsyncDiffResult)
