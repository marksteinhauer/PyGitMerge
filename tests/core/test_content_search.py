"""
Unit tests for content_search module.

Tests:
- ContentSearchWorker basic functionality
- Plain text and regex search
- Case sensitivity
- Binary file detection
- Large file skipping
- Progress and completion callbacks
- Cancellation support
"""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from pygitmerge.core.content_search import (
    BINARY_EXTENSIONS,
    MAX_FILE_SIZE,
    ContentMatch,
    ContentSearchResults,
    ContentSearchWorker,
    FileSearchResult,
)


class TestContentMatch:
    """Test ContentMatch dataclass."""

    def test_create_content_match(self):
        """Test creating a content match."""
        match = ContentMatch(
            line_number=10,
            line_content="This is a test line",
            match_start=10,
            match_end=14,
        )
        assert match.line_number == 10
        assert match.line_content == "This is a test line"
        assert match.match_start == 10
        assert match.match_end == 14


class TestFileSearchResult:
    """Test FileSearchResult dataclass."""

    def test_create_empty_result(self):
        """Test creating empty search result."""
        result = FileSearchResult(path=Path("test.py"))
        assert result.path == Path("test.py")
        assert result.matches == []
        assert result.error is None
        assert result.match_count == 0

    def test_match_count(self):
        """Test match count property."""
        result = FileSearchResult(
            path=Path("test.py"),
            matches=[
                ContentMatch(1, "line1", 0, 5),
                ContentMatch(2, "line2", 0, 5),
                ContentMatch(3, "line3", 0, 5),
            ],
        )
        assert result.match_count == 3


class TestContentSearchResults:
    """Test ContentSearchResults dataclass."""

    def test_create_results(self):
        """Test creating search results."""
        results = ContentSearchResults(
            query="test",
            is_regex=False,
            files_searched=10,
            files_with_matches=3,
            total_matches=5,
        )
        assert results.query == "test"
        assert results.is_regex is False
        assert results.files_searched == 10
        assert results.files_with_matches == 3
        assert results.total_matches == 5
        assert results.cancelled is False
        assert results.error is None


class TestContentSearchWorker:
    """Test ContentSearchWorker functionality."""

    @pytest.fixture
    def search_dir(self, temp_dir: Path) -> Path:
        """Create a directory with test files."""
        # Create test files
        (temp_dir / "file1.py").write_text("def hello():\n    print('Hello')\n")
        (temp_dir / "file2.py").write_text("def world():\n    print('World')\n    # TODO: fix\n")
        (temp_dir / "file3.txt").write_text("This is a test file\nWith multiple lines\n")
        (temp_dir / "empty.txt").write_text("")

        # Create subdirectory
        subdir = temp_dir / "subdir"
        subdir.mkdir()
        (subdir / "nested.py").write_text("# Nested file\n# Contains TODO\n")

        return temp_dir

    def test_plain_text_search(self, search_dir: Path):
        """Test plain text search."""
        files = [
            Path("file1.py"),
            Path("file2.py"),
            Path("file3.txt"),
        ]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="print",
        )

        results = worker.run_sync()

        assert results.query == "print"
        assert results.is_regex is False
        assert results.files_searched == 3
        assert results.files_with_matches == 2  # file1.py and file2.py
        assert results.total_matches == 2

    def test_case_insensitive_search(self, search_dir: Path):
        """Test case insensitive search (default)."""
        files = [Path("file1.py")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="HELLO",
            case_sensitive=False,
        )

        results = worker.run_sync()

        # Should find "hello" in "def hello()" and "Hello" in "print('Hello')"
        assert results.files_with_matches == 1
        assert results.total_matches == 2  # Two occurrences of hello/Hello

    def test_case_sensitive_search(self, search_dir: Path):
        """Test case sensitive search."""
        files = [Path("file1.py")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="HELLO",
            case_sensitive=True,
        )

        results = worker.run_sync()

        # Should not find "Hello" when searching for "HELLO"
        assert results.files_with_matches == 0
        assert results.total_matches == 0

    def test_regex_search(self, search_dir: Path):
        """Test regex search."""
        files = [
            Path("file1.py"),
            Path("file2.py"),
        ]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query=r"def \w+\(\)",  # Match function definitions
            is_regex=True,
        )

        results = worker.run_sync()

        assert results.is_regex is True
        assert results.files_with_matches == 2  # Both files have function defs
        assert results.total_matches == 2

    def test_invalid_regex_pattern(self, search_dir: Path):
        """Test handling of invalid regex pattern."""
        files = [Path("file1.py")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query=r"[invalid(regex",  # Invalid regex
            is_regex=True,
        )

        results = worker.run_sync()

        assert results.error is not None
        assert "Invalid regex" in results.error
        assert results.files_searched == 0

    def test_progress_callback(self, search_dir: Path):
        """Test progress callback is called."""
        files = [
            Path("file1.py"),
            Path("file2.py"),
            Path("file3.txt"),
        ]

        progress_calls = []

        def progress_callback(current: int, total: int):
            progress_calls.append((current, total))

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="test",
        )
        worker.set_progress_callback(progress_callback)

        worker.run_sync()

        # Should have called progress for each file
        assert len(progress_calls) == 3
        assert progress_calls[0] == (1, 3)
        assert progress_calls[1] == (2, 3)
        assert progress_calls[2] == (3, 3)

    def test_file_searched_callback(self, search_dir: Path):
        """Test file searched callback is called for matches."""
        files = [
            Path("file1.py"),
            Path("file2.py"),
        ]

        file_results = []

        def file_callback(result: FileSearchResult):
            file_results.append(result)

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="print",
        )
        worker.set_file_searched_callback(file_callback)

        worker.run_sync()

        # Should have callbacks for files with matches
        assert len(file_results) == 2

    def test_completion_callback(self, search_dir: Path):
        """Test completion callback is called."""
        files = [Path("file1.py")]

        completion_result = []

        def completion_callback(results: ContentSearchResults):
            completion_result.append(results)

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="test",
        )
        worker.set_completion_callback(completion_callback)

        worker.run_sync()

        assert len(completion_result) == 1
        assert isinstance(completion_result[0], ContentSearchResults)

    def test_stop_search(self, search_dir: Path):
        """Test stopping search."""
        # Create many files
        for i in range(20):
            (search_dir / f"test{i}.txt").write_text(f"Content {i}\n")

        files = [Path(f"test{i}.txt") for i in range(20)]

        stop_after = 5
        progress_calls = []

        def progress_callback(current: int, total: int):
            progress_calls.append((current, total))
            if current >= stop_after:
                worker.stop()

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="Content",
        )
        worker.set_progress_callback(progress_callback)

        results = worker.run_sync()

        assert results.cancelled is True
        assert len(progress_calls) <= stop_after + 1  # May process one more after stop

    def test_is_running_property(self, search_dir: Path):
        """Test is_running property."""
        files = [Path("file1.py")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="test",
        )

        assert worker.is_running is False

        # We can't easily test is_running=True without threading,
        # but we can verify it's False after completion
        worker.run_sync()
        assert worker.is_running is False

    def test_skip_binary_files(self, search_dir: Path):
        """Test that binary files are skipped."""
        # Create a file with binary extension
        (search_dir / "image.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        (search_dir / "archive.zip").write_bytes(b"PK\x03\x04")

        files = [
            Path("file1.py"),
            Path("image.png"),
            Path("archive.zip"),
        ]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="test",
        )

        results = worker.run_sync()

        # Only file1.py should be searched, binary files skipped
        assert results.files_searched == 1

    def test_skip_large_files(self, search_dir: Path):
        """Test that files larger than max size are skipped."""
        # Create a large file
        large_content = "x" * (MAX_FILE_SIZE + 1000)
        (search_dir / "large.txt").write_text(large_content)

        files = [
            Path("file1.py"),
            Path("large.txt"),
        ]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="x",
        )

        results = worker.run_sync()

        # Large file should be skipped
        assert results.files_searched == 1
        assert results.files_with_matches == 0  # file1.py doesn't contain 'x'

    def test_custom_max_file_size(self, search_dir: Path):
        """Test custom max file size."""
        # Create a 100 byte file
        (search_dir / "medium.txt").write_text("a" * 100)

        files = [Path("medium.txt")]

        # With very small limit, file should be skipped
        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="a",
            max_file_size=50,  # 50 bytes limit
        )

        results = worker.run_sync()

        assert results.files_searched == 0  # Skipped due to size

        # With larger limit, file should be searched
        worker2 = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="a",
            max_file_size=200,  # 200 bytes limit
        )

        results2 = worker2.run_sync()

        assert results2.files_searched == 1

    def test_handle_missing_file(self, search_dir: Path):
        """Test handling of missing files."""
        files = [
            Path("file1.py"),
            Path("nonexistent.py"),
        ]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="print",
        )

        results = worker.run_sync()

        # Should continue with existing files
        assert results.files_searched == 1
        assert results.files_with_matches == 1

    def test_handle_encoding_fallback(self, search_dir: Path):
        """Test handling of files with non-UTF-8 encoding."""
        # Create a file with latin-1 encoding
        latin1_content = "Café résumé naïve"
        (search_dir / "latin1.txt").write_bytes(latin1_content.encode("latin-1"))

        files = [Path("latin1.txt")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="Café",
        )

        results = worker.run_sync()

        # Should find the text with latin-1 fallback
        assert results.files_searched == 1
        assert results.files_with_matches == 1

    def test_empty_file(self, search_dir: Path):
        """Test searching empty file."""
        files = [Path("empty.txt")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="test",
        )

        results = worker.run_sync()

        assert results.files_searched == 1
        assert results.files_with_matches == 0

    def test_no_files(self, search_dir: Path):
        """Test search with no files."""
        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=[],
            query="test",
        )

        results = worker.run_sync()

        assert results.files_searched == 0
        assert results.files_with_matches == 0
        assert results.cancelled is False

    def test_multiple_matches_per_line(self, search_dir: Path):
        """Test finding multiple matches in same line."""
        (search_dir / "multi.txt").write_text("test test test\n")

        files = [Path("multi.txt")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="test",
        )

        results = worker.run_sync()

        assert results.files_with_matches == 1
        assert results.total_matches == 3  # Three occurrences of "test"

    def test_match_positions(self, search_dir: Path):
        """Test match positions are correct."""
        (search_dir / "positions.txt").write_text("Hello world test here\n")

        files = [Path("positions.txt")]

        worker = ContentSearchWorker(
            repo_path=search_dir,
            file_paths=files,
            query="test",
        )

        results = worker.run_sync()

        assert len(results.results) == 1
        file_result = results.results[0]
        assert len(file_result.matches) == 1

        match = file_result.matches[0]
        assert match.line_number == 1
        assert match.match_start == 12  # "test" starts at position 12
        assert match.match_end == 16
        assert match.line_content == "Hello world test here"


class TestBinaryExtensions:
    """Test binary extension list."""

    def test_common_image_extensions(self):
        """Test common image extensions are in list."""
        assert ".png" in BINARY_EXTENSIONS
        assert ".jpg" in BINARY_EXTENSIONS
        assert ".gif" in BINARY_EXTENSIONS

    def test_common_archive_extensions(self):
        """Test common archive extensions are in list."""
        assert ".zip" in BINARY_EXTENSIONS
        assert ".tar" in BINARY_EXTENSIONS
        assert ".gz" in BINARY_EXTENSIONS

    def test_compiled_extensions(self):
        """Test compiled file extensions are in list."""
        assert ".pyc" in BINARY_EXTENSIONS
        assert ".exe" in BINARY_EXTENSIONS
        assert ".dll" in BINARY_EXTENSIONS


class TestMaxFileSize:
    """Test MAX_FILE_SIZE constant."""

    def test_max_file_size_is_1mb(self):
        """Test default max file size is 1 MB."""
        assert MAX_FILE_SIZE == 1024 * 1024
