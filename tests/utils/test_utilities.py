"""Tests for utility modules."""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch
from datetime import datetime


class TestWorkers:
    """Tests for workers utilities."""

    def test_lazy_loader_basic(self):
        """Test basic lazy loading functionality."""
        from pygitmerge.utils.workers import LazyLoader

        # Create mock fetch function
        items = list(range(100))

        def fetch(skip, limit):
            return items[skip : skip + limit]

        loader = LazyLoader(fetch, page_size=10)

        # Load first page
        page1 = loader.load_next_page()
        assert len(page1) == 10
        assert page1 == [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        assert loader.has_more is True

        # Load second page
        page2 = loader.load_next_page()
        assert len(page2) == 10
        assert page2 == [10, 11, 12, 13, 14, 15, 16, 17, 18, 19]

    def test_lazy_loader_end(self):
        """Test lazy loader reaching end of data."""
        from pygitmerge.utils.workers import LazyLoader

        items = [1, 2, 3]

        def fetch(skip, limit):
            return items[skip : skip + limit]

        loader = LazyLoader(fetch, page_size=10)

        page = loader.load_next_page()
        assert len(page) == 3
        assert loader.has_more is False

    def test_lazy_loader_reset(self):
        """Test lazy loader reset."""
        from pygitmerge.utils.workers import LazyLoader

        items = [1, 2, 3]

        def fetch(skip, limit):
            return items[skip : skip + limit]

        loader = LazyLoader(fetch, page_size=10)
        loader.load_next_page()
        assert loader.loaded_count == 3

        loader.reset()
        assert loader.loaded_count == 0
        assert loader.has_more is True

    def test_cached_operations(self):
        """Test cached operations."""
        from pygitmerge.utils.workers import CachedGitOperations

        cache = CachedGitOperations(max_size=3)

        # First call should compute
        call_count = 0

        def compute():
            nonlocal call_count
            call_count += 1
            return f"result_{call_count}"

        result1 = cache.get_or_compute("key1", compute)
        assert result1 == "result_1"
        assert call_count == 1

        # Second call should use cache
        result2 = cache.get_or_compute("key1", compute)
        assert result2 == "result_1"
        assert call_count == 1  # Not incremented

    def test_cached_operations_invalidate(self):
        """Test cache invalidation."""
        from pygitmerge.utils.workers import CachedGitOperations

        cache = CachedGitOperations()
        cache.get_or_compute("key1", lambda: "value1")
        cache.get_or_compute("key2", lambda: "value2")

        cache.invalidate("key1")

        # key1 should be recomputed
        result = cache.get_or_compute("key1", lambda: "new_value1")
        assert result == "new_value1"

    def test_batch_processor(self):
        """Test batch processor."""
        from pygitmerge.utils.workers import BatchProcessor

        items = [1, 2, 3, 4, 5]
        processor = BatchProcessor(items, batch_size=2)

        results = []

        # Process first batch
        batch1 = processor.process_batch(lambda x: x * 2)
        results.extend(batch1)
        assert batch1 == [2, 4]
        assert processor.progress == (2, 5)
        assert processor.is_complete is False

        # Process second batch
        batch2 = processor.process_batch(lambda x: x * 2)
        results.extend(batch2)
        assert batch2 == [6, 8]

        # Process final batch
        batch3 = processor.process_batch(lambda x: x * 2)
        results.extend(batch3)
        assert batch3 == [10]
        assert processor.is_complete is True

        assert results == [2, 4, 6, 8, 10]


class TestErrorHandler:
    """Tests for error handler utilities."""

    def test_get_error_info_known_exception(self):
        """Test error info for known exception types."""
        from pygitmerge.utils.error_handler import get_error_info
        from pygitmerge.core.exceptions import BranchNotFoundError

        exc = BranchNotFoundError("feature/test")
        info = get_error_info(exc)

        assert info["title"] == "Branch Not Found"
        assert "feature/test" in info["message"]

    def test_get_error_info_unknown_exception(self):
        """Test error info for unknown exception."""
        from pygitmerge.utils.error_handler import get_error_info

        exc = ValueError("test error")
        info = get_error_info(exc)

        assert info["title"] == "Unexpected Error"
        assert "test error" in info["message"]

    def test_error_context_suppresses_exception(self):
        """Test that ErrorContext suppresses exceptions by default."""
        from pygitmerge.utils.error_handler import ErrorContext

        reached_end = False
        with patch("pygitmerge.utils.error_handler.show_error"):
            with ErrorContext(None, "test operation", show_dialog=False):
                raise ValueError("test")
            reached_end = True

        assert reached_end  # Exception was suppressed, execution continued

    def test_error_context_reraises(self):
        """Test that ErrorContext re-raises when configured."""
        from pygitmerge.utils.error_handler import ErrorContext

        with pytest.raises(ValueError):
            with patch("pygitmerge.utils.error_handler.show_error"):
                with ErrorContext(None, "test", show_dialog=False, reraise=True):
                    raise ValueError("test")


class TestFileUtils:
    """Tests for file utilities."""

    def test_is_binary_extension(self):
        """Test binary extension detection."""
        from pygitmerge.utils.file_utils import is_binary_extension

        assert is_binary_extension("image.png") is True
        assert is_binary_extension("document.pdf") is True
        assert is_binary_extension("script.py") is False
        assert is_binary_extension("data.json") is False

    def test_is_binary_content_null_bytes(self):
        """Test binary content detection with null bytes."""
        from pygitmerge.utils.file_utils import is_binary_content

        assert is_binary_content(b"hello\x00world") is True
        assert is_binary_content(b"hello world") is False

    def test_is_binary_content_signatures(self):
        """Test binary content detection with file signatures."""
        from pygitmerge.utils.file_utils import is_binary_content

        # PNG signature
        assert is_binary_content(b"\x89PNG\r\n\x1a\n") is True
        # Plain text
        assert is_binary_content(b"def hello():\n    print('hi')") is False

    def test_get_file_size_display(self):
        """Test file size display formatting."""
        from pygitmerge.utils.file_utils import get_file_size_display

        assert get_file_size_display(500) == "500.0 B"
        assert get_file_size_display(1024) == "1.0 KB"
        assert get_file_size_display(1024 * 1024) == "1.0 MB"
        assert get_file_size_display(1024 * 1024 * 1024) == "1.0 GB"

    def test_truncate_diff(self):
        """Test diff truncation."""
        from pygitmerge.utils.file_utils import truncate_diff

        # Short diff should not be truncated
        short_diff = "line1\nline2\nline3"
        result, truncated = truncate_diff(short_diff, max_lines=10)
        assert truncated is False
        assert result == short_diff

        # Long diff should be truncated
        long_diff = "\n".join([f"line{i}" for i in range(100)])
        result, truncated = truncate_diff(long_diff, max_lines=10)
        assert truncated is True
        assert "truncated" in result
        assert "10 of 100" in result

    def test_get_file_type_description(self):
        """Test file type descriptions."""
        from pygitmerge.utils.file_utils import get_file_type_description

        assert get_file_type_description("script.py") == "Python"
        assert get_file_type_description("app.js") == "JavaScript"
        assert get_file_type_description("data.json") == "JSON"
        assert get_file_type_description("styles.css") == "CSS"
        assert get_file_type_description("README.md") == "Markdown"
        assert get_file_type_description("unknown.xyz") == "File"

    def test_read_file_safely_missing(self, tmp_path):
        """Test reading missing file."""
        from pygitmerge.utils.file_utils import read_file_safely

        content, error = read_file_safely(tmp_path / "nonexistent.txt")
        assert content is None
        assert "not found" in error.lower()

    def test_read_file_safely_success(self, tmp_path):
        """Test reading valid file."""
        from pygitmerge.utils.file_utils import read_file_safely

        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        content, error = read_file_safely(test_file)
        assert content == "Hello, World!"
        assert error is None

    def test_read_file_safely_binary(self, tmp_path):
        """Test reading binary file."""
        from pygitmerge.utils.file_utils import read_file_safely

        test_file = tmp_path / "test.png"
        test_file.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)

        content, error = read_file_safely(test_file)
        assert content is None
        assert "binary" in error.lower()
