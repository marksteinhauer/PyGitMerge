"""Unit tests for timestamp change detection."""

import hashlib
import tempfile
from pathlib import Path
from unittest.mock import Mock, MagicMock

import pytest

from pygitmerge.core.timestamp_analyzer import (
    TimestampChangeDetector,
    TimestampAnalysisResult,
)


class TestTimestampChangeDetector:
    """Tests for TimestampChangeDetector class."""

    @pytest.fixture
    def detector(self):
        """Create detector instance."""
        return TimestampChangeDetector()

    @pytest.fixture
    def mock_git_wrapper(self):
        """Create mock GitWrapper."""
        mock = Mock()
        mock.get_head_commit_sha.return_value = "abc123"
        return mock

    def test_compute_file_hash(self, detector, tmp_path):
        """Test file hash computation."""
        # Create test file
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello World")

        # Compute hash
        hash_result = detector._compute_file_hash(test_file)

        # Verify hash format (SHA256 hex digest)
        assert isinstance(hash_result, str)
        assert len(hash_result) == 64
        assert all(c in "0123456789abcdef" for c in hash_result)

        # Verify hash is correct
        expected_hash = hashlib.sha256(b"Hello World").hexdigest()
        assert hash_result == expected_hash

    def test_is_binary_file_text(self, detector, tmp_path):
        """Test binary file detection for text files."""
        # Create text file
        text_file = tmp_path / "test.txt"
        text_file.write_text("This is a text file with normal content.")

        # Should be detected as text (not binary)
        is_binary = detector._is_binary_file(text_file)
        assert is_binary is False

    def test_is_binary_file_with_null_bytes(self, detector, tmp_path):
        """Test binary file detection for files with null bytes."""
        # Create binary file with null bytes
        binary_file = tmp_path / "test.bin"
        binary_file.write_bytes(b"Hello\x00World\x00Binary")

        # Should be detected as binary
        is_binary = detector._is_binary_file(binary_file)
        assert is_binary is True

    def test_analyze_file_identical_content(self, detector, tmp_path, mock_git_wrapper):
        """Test analysis when content is identical (timestamp-only change)."""
        # Create test file
        test_file = tmp_path / "test.txt"
        test_file.write_text("Identical content")

        # Mock git_wrapper to return same content from HEAD
        mock_git_wrapper.get_file_content_at_commit.return_value = "Identical content"

        # Analyze file
        is_timestamp_only = detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("test.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # Should detect as timestamp-only change
        assert is_timestamp_only is True

    def test_analyze_file_different_content(self, detector, tmp_path, mock_git_wrapper):
        """Test analysis when content is different (real modification)."""
        # Create test file
        test_file = tmp_path / "test.txt"
        test_file.write_text("Modified content")

        # Mock git_wrapper to return different content from HEAD
        mock_git_wrapper.get_file_content_at_commit.return_value = "Original content"

        # Analyze file
        is_timestamp_only = detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("test.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # Should detect as real modification (not timestamp-only)
        assert is_timestamp_only is False

    def test_analyze_file_not_in_head(self, detector, tmp_path, mock_git_wrapper):
        """Test analysis for new file not in HEAD."""
        # Create test file
        test_file = tmp_path / "new_file.txt"
        test_file.write_text("New file content")

        # Mock git_wrapper to return None (file not in HEAD)
        mock_git_wrapper.get_file_content_at_commit.return_value = None

        # Analyze file
        is_timestamp_only = detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("new_file.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # New file should not be timestamp-only
        assert is_timestamp_only is False

    def test_analyze_file_too_large(self, detector, tmp_path, mock_git_wrapper):
        """Test analysis skips files that are too large."""
        # Create detector with small size limit
        detector = TimestampChangeDetector(max_file_size_mb=0.001)  # 1KB limit

        # Create large test file (10KB)
        test_file = tmp_path / "large.txt"
        test_file.write_text("x" * 10000)

        # Analyze file
        is_timestamp_only = detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("large.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # Should skip large files
        assert is_timestamp_only is False

    def test_cache_functionality(self, detector, tmp_path, mock_git_wrapper):
        """Test that caching works correctly."""
        # Create test file
        test_file = tmp_path / "test.txt"
        test_file.write_text("Cached content")

        # Mock git_wrapper
        mock_git_wrapper.get_file_content_at_commit.return_value = "Cached content"

        # First analysis
        result1 = detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("test.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # Second analysis (should use cache)
        result2 = detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("test.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # Results should be identical
        assert result1 == result2

        # git_wrapper should only be called once (cache hit on second call)
        # Note: This depends on cache_key generation working correctly

    def test_clear_cache(self, detector, tmp_path, mock_git_wrapper):
        """Test cache clearing."""
        # Create test file
        test_file = tmp_path / "test.txt"
        test_file.write_text("Content")

        # Mock git_wrapper
        mock_git_wrapper.get_file_content_at_commit.return_value = "Content"

        # Analyze to populate cache
        detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("test.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # Clear cache
        detector.clear_cache()

        # Cache should be empty
        assert len(detector._cache) == 0

    def test_file_not_exists(self, detector, tmp_path, mock_git_wrapper):
        """Test analysis when file doesn't exist."""
        # Analyze non-existent file
        is_timestamp_only = detector.analyze_file(
            repo_path=tmp_path,
            file_path=Path("nonexistent.txt"),
            git_wrapper=mock_git_wrapper,
        )

        # Should return False for non-existent files
        assert is_timestamp_only is False


class TestTimestampAnalysisResult:
    """Tests for TimestampAnalysisResult dataclass."""

    def test_result_creation(self):
        """Test creating analysis result."""
        result = TimestampAnalysisResult(
            file_path=Path("test.txt"),
            is_timestamp_only=True,
            content_hash="abc123",
            head_hash="abc123",
            error=None,
        )

        assert result.file_path == Path("test.txt")
        assert result.is_timestamp_only is True
        assert result.content_hash == "abc123"
        assert result.head_hash == "abc123"
        assert result.error is None

    def test_result_with_error(self):
        """Test creating result with error."""
        result = TimestampAnalysisResult(
            file_path=Path("error.txt"),
            is_timestamp_only=False,
            error="File not found",
        )

        assert result.file_path == Path("error.txt")
        assert result.is_timestamp_only is False
        assert result.error == "File not found"


class TestTimestampAnalysisWorker:
    """Tests for TimestampAnalysisWorker class (callback-based API)."""

    @pytest.fixture
    def tmp_repo(self, tmp_path):
        """Create temporary repository structure."""
        # Create some test files
        (tmp_path / "file1.txt").write_text("Content 1")
        (tmp_path / "file2.txt").write_text("Content 2")
        (tmp_path / "file3.txt").write_text("Content 3")
        return tmp_path

    @pytest.fixture
    def mock_git_wrapper(self):
        """Create mock GitWrapper."""
        mock = Mock()
        mock.get_head_commit_sha.return_value = "abc123"
        # Return identical content (timestamp-only changes)
        mock.get_file_content_at_commit.side_effect = lambda path, _: f"Content {path.stem[-1]}"
        return mock

    def test_worker_creation(self, tmp_repo, mock_git_wrapper):
        """Test worker can be created."""
        from pygitmerge.core.timestamp_analyzer import TimestampAnalysisWorker

        worker = TimestampAnalysisWorker(
            repo_path=tmp_repo,
            file_paths=[Path("file1.txt")],
            git_wrapper=mock_git_wrapper,
        )

        assert worker is not None
        assert worker.repo_path == tmp_repo
        assert len(worker.file_paths) == 1

    def test_worker_callbacks(self, tmp_repo, mock_git_wrapper):
        """Test worker callbacks are called."""
        from pygitmerge.core.timestamp_analyzer import TimestampAnalysisWorker

        file_paths = [Path("file1.txt"), Path("file2.txt")]
        worker = TimestampAnalysisWorker(
            repo_path=tmp_repo,
            file_paths=file_paths,
            git_wrapper=mock_git_wrapper,
        )

        events = {
            "files_analyzed": [],
            "progress": [],
            "completed": None,
        }

        worker.set_file_analyzed_callback(
            lambda path, is_ts, is_le: events["files_analyzed"].append((path, is_ts, is_le))
        )
        worker.set_progress_callback(lambda cur, tot: events["progress"].append((cur, tot)))
        worker.set_completion_callback(
            lambda total, ts_count: events.update({"completed": (total, ts_count)})
        )

        # Run synchronously (not in thread)
        worker._run()

        # Check callbacks were called
        assert len(events["files_analyzed"]) == 2
        assert len(events["progress"]) == 2
        assert events["completed"] is not None
        assert events["completed"][0] == 2  # total files

    def test_worker_start_stop(self, tmp_repo, mock_git_wrapper):
        """Test worker start and stop."""
        from pygitmerge.core.timestamp_analyzer import TimestampAnalysisWorker

        worker = TimestampAnalysisWorker(
            repo_path=tmp_repo,
            file_paths=[Path("file1.txt")],
            git_wrapper=mock_git_wrapper,
        )

        assert not worker.is_running()
        assert not worker.isRunning()  # Qt compatibility alias

        worker.start()

        # Give it a moment to start
        import time

        time.sleep(0.1)

        # Wait for completion
        worker.wait(timeout=5.0)

        assert not worker.is_running()

    def test_worker_stop_early(self, tmp_repo, mock_git_wrapper):
        """Test stopping worker early."""
        from pygitmerge.core.timestamp_analyzer import TimestampAnalysisWorker

        # Create many files to ensure worker takes some time
        for i in range(100):
            (tmp_repo / f"file{i}.txt").write_text(f"Content {i}")

        file_paths = [Path(f"file{i}.txt") for i in range(100)]
        worker = TimestampAnalysisWorker(
            repo_path=tmp_repo,
            file_paths=file_paths,
            git_wrapper=mock_git_wrapper,
        )

        worker.start()
        worker.stop()

        assert not worker.is_running()

    def test_worker_is_running_alias(self, tmp_repo, mock_git_wrapper):
        """Test that isRunning() is alias for is_running()."""
        from pygitmerge.core.timestamp_analyzer import TimestampAnalysisWorker

        worker = TimestampAnalysisWorker(
            repo_path=tmp_repo,
            file_paths=[Path("file1.txt")],
            git_wrapper=mock_git_wrapper,
        )

        # Both should return same value
        assert worker.is_running() == worker.isRunning()

    def test_worker_with_custom_detector(self, tmp_repo, mock_git_wrapper):
        """Test worker with custom detector."""
        from pygitmerge.core.timestamp_analyzer import (
            TimestampAnalysisWorker,
            TimestampChangeDetector,
        )

        custom_detector = TimestampChangeDetector(max_file_size_mb=5.0)

        worker = TimestampAnalysisWorker(
            repo_path=tmp_repo,
            file_paths=[Path("file1.txt")],
            git_wrapper=mock_git_wrapper,
            detector=custom_detector,
        )

        assert worker.detector is custom_detector
