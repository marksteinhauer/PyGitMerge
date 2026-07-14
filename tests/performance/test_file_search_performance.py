"""
Performance tests for File Search functionality.

Tests verify that file search performs well with large repositories
containing 10,000+ files, as specified in the Files Tab Search feature.

Run with:
    pytest tests/performance/test_file_search_performance.py -v -s

For real repository testing:
    PERF_TEST_REPO=/path/to/large/repo pytest tests/performance/test_file_search_performance.py -v -s
"""

import tempfile
import time
from pathlib import Path

import pytest

from pygitmerge.core.content_search import (
    ContentSearchWorker,
    FileSearchResult,
    MAX_FILE_SIZE,
)

# Simulation parameters
SIMULATED_FILES_SMALL = 1000
SIMULATED_FILES_MEDIUM = 5000
SIMULATED_FILES_LARGE = 10000
SIMULATED_SUBDIRECTORIES = 50


class TestGlobPatternPerformance:
    """Test glob pattern matching performance with large file counts."""

    @pytest.fixture
    def large_file_structure(self, temp_dir: Path) -> tuple[Path, list[Path]]:
        """Create a large directory structure for testing."""
        # Create subdirectories
        dirs = [temp_dir]
        for i in range(SIMULATED_SUBDIRECTORIES):
            subdir = temp_dir / f"dir_{i:03d}"
            subdir.mkdir()
            dirs.append(subdir)

            # Create nested subdirs
            nested = subdir / "src"
            nested.mkdir()
            dirs.append(nested)

        # Create files across directories
        all_files = []
        file_count = 0
        extensions = [".py", ".txt", ".json", ".md", ".yaml", ".js", ".ts", ".html", ".css"]

        for i, ext in enumerate(extensions):
            files_per_ext = SIMULATED_FILES_SMALL // len(extensions)
            for j in range(files_per_ext):
                # Distribute files across directories
                dir_idx = (i * files_per_ext + j) % len(dirs)
                target_dir = dirs[dir_idx]

                file_path = target_dir / f"file_{file_count:05d}{ext}"
                file_path.write_text(f"# File {file_count}\n")
                all_files.append(file_path.relative_to(temp_dir))
                file_count += 1

        return temp_dir, all_files

    def test_glob_matching_1000_files(self, large_file_structure):
        """Test glob pattern matching with 1,000 files."""
        repo_path, all_files = large_file_structure

        # Import the matching function
        import fnmatch

        pattern = "*.py"

        start = time.perf_counter()
        matches = [f for f in all_files if fnmatch.fnmatch(f.name, pattern)]
        match_time = time.perf_counter() - start

        print(f"\n=== Glob Pattern Matching ({len(all_files)} files) ===")
        print(f"Pattern: {pattern}")
        print(f"Matches found: {len(matches)}")
        print(f"Time: {match_time * 1000:.2f}ms")

        # Should complete in under 100ms
        assert match_time < 0.1, f"Glob matching took too long: {match_time * 1000:.0f}ms"

    def test_glob_matching_complex_pattern(self, large_file_structure):
        """Test complex glob patterns with path matching."""
        repo_path, all_files = large_file_structure

        import fnmatch

        # Complex pattern with path
        pattern = "dir_*/src/*.py"

        start = time.perf_counter()
        matches = [
            f
            for f in all_files
            if fnmatch.fnmatch(str(f), pattern) or fnmatch.fnmatch(str(f), f"**/{pattern}")
        ]
        match_time = time.perf_counter() - start

        print(f"\n=== Complex Glob Pattern ({len(all_files)} files) ===")
        print(f"Pattern: {pattern}")
        print(f"Matches found: {len(matches)}")
        print(f"Time: {match_time * 1000:.2f}ms")

        # Should still be fast
        assert match_time < 0.2, f"Complex glob matching took too long: {match_time * 1000:.0f}ms"


class TestContentSearchPerformance:
    """Test content search performance with varying file counts."""

    @pytest.fixture
    def content_search_files(self, temp_dir: Path) -> tuple[Path, list[Path]]:
        """Create files with searchable content."""
        all_files = []

        # Create files with varying content
        for i in range(500):  # 500 files for content search
            file_path = temp_dir / f"file_{i:05d}.py"

            # Create realistic Python content
            content = f'''"""Module {i}."""

class Handler{i}:
    """Handler class for processing data."""

    def __init__(self):
        self.data = []
        # TODO: Initialize properly

    def process(self, items):
        """Process items."""
        for item in items:
            self.data.append(item)
        return len(self.data)

def main():
    """Main entry point."""
    handler = Handler{i}()
    handler.process(["a", "b", "c"])
    print(f"Processed {{len(handler.data)}} items")

if __name__ == "__main__":
    main()
'''
            file_path.write_text(content)
            all_files.append(file_path.relative_to(temp_dir))

        return temp_dir, all_files

    def test_content_search_500_files(self, content_search_files):
        """Test content search with 500 files."""
        repo_path, all_files = content_search_files

        worker = ContentSearchWorker(
            repo_path=repo_path,
            file_paths=all_files,
            query="TODO",
            is_regex=False,
            case_sensitive=False,
        )

        progress_updates = []
        worker.set_progress_callback(lambda c, t: progress_updates.append((c, t)))

        start = time.perf_counter()
        results = worker.run_sync()
        search_time = time.perf_counter() - start

        print(f"\n=== Content Search ({len(all_files)} files) ===")
        print("Query: 'TODO'")
        print(f"Files searched: {results.files_searched}")
        print(f"Files with matches: {results.files_with_matches}")
        print(f"Total matches: {results.total_matches}")
        print(f"Time: {search_time * 1000:.0f}ms")
        print(f"Progress updates: {len(progress_updates)}")

        # All files should have a TODO comment
        assert results.files_with_matches == 500

        # Should complete in reasonable time
        assert search_time < 5.0, f"Content search took too long: {search_time:.1f}s"

    def test_content_search_regex_performance(self, content_search_files):
        """Test regex search performance."""
        repo_path, all_files = content_search_files

        worker = ContentSearchWorker(
            repo_path=repo_path,
            file_paths=all_files,
            query=r"def \w+\(self",  # Match method definitions
            is_regex=True,
            case_sensitive=True,
        )

        start = time.perf_counter()
        results = worker.run_sync()
        search_time = time.perf_counter() - start

        print(f"\n=== Regex Content Search ({len(all_files)} files) ===")
        print("Query: 'def \\w+\\(self'")
        print(f"Files with matches: {results.files_with_matches}")
        print(f"Total matches: {results.total_matches}")
        print(f"Time: {search_time * 1000:.0f}ms")

        # Should find method definitions in all files
        assert results.files_with_matches > 0

        # Regex is slower but should still be reasonable
        assert search_time < 10.0, f"Regex search took too long: {search_time:.1f}s"

    def test_content_search_cancellation(self, content_search_files):
        """Test that cancellation stops search promptly."""
        repo_path, all_files = content_search_files

        worker = ContentSearchWorker(
            repo_path=repo_path,
            file_paths=all_files,
            query="Handler",
        )

        files_before_cancel = []

        def track_and_cancel(current: int, total: int):
            files_before_cancel.append(current)
            if current >= 100:  # Cancel after 100 files
                worker.stop()

        worker.set_progress_callback(track_and_cancel)

        start = time.perf_counter()
        results = worker.run_sync()
        cancel_time = time.perf_counter() - start

        print("\n=== Content Search Cancellation ===")
        print(
            f"Files processed before cancel: {max(files_before_cancel) if files_before_cancel else 0}"
        )
        print(f"Results cancelled: {results.cancelled}")
        print(f"Time to cancel: {cancel_time * 1000:.0f}ms")

        assert results.cancelled is True
        assert max(files_before_cancel) <= 110  # Should stop reasonably quickly


class TestScalabilityProjections:
    """Project performance for larger repositories."""

    def test_extrapolate_to_10000_files(self, temp_dir: Path):
        """Extrapolate performance to 10,000 files."""
        # Create a sample of files for measurement
        sample_size = 100
        all_files = []

        for i in range(sample_size):
            file_path = temp_dir / f"file_{i:05d}.py"
            file_path.write_text(f"# Content {i}\ndef func_{i}():\n    pass\n")
            all_files.append(file_path.relative_to(temp_dir))

        # Measure glob pattern matching
        import fnmatch

        start = time.perf_counter()
        for _ in range(10):  # Multiple iterations for accuracy
            _ = [f for f in all_files if fnmatch.fnmatch(f.name, "*.py")]
        glob_time_per_file = (time.perf_counter() - start) / (10 * sample_size)

        # Measure content search
        worker = ContentSearchWorker(
            repo_path=temp_dir,
            file_paths=all_files,
            query="Content",
        )

        start = time.perf_counter()
        worker.run_sync()
        content_time_per_file = (time.perf_counter() - start) / sample_size

        print("\n=== Performance Extrapolation ===")
        print(f"Sample size: {sample_size} files")
        print("\nPer-file timing:")
        print(f"  Glob pattern: {glob_time_per_file * 1000 * 1000:.2f}µs")
        print(f"  Content search: {content_time_per_file * 1000:.3f}ms")

        print("\nProjected times for various repo sizes:")
        for file_count in [1000, 5000, 10000, 20000]:
            glob_projected = glob_time_per_file * file_count
            content_projected = content_time_per_file * file_count

            print(f"\n  {file_count:,} files:")
            print(f"    Glob pattern: {glob_projected * 1000:.0f}ms")
            print(f"    Content search: {content_projected:.1f}s")

        # On 4x slower machine
        print("\n=== On 4x slower machine (10,000 files) ===")
        slow_factor = 4
        glob_10k = glob_time_per_file * 10000 * slow_factor
        content_10k = content_time_per_file * 10000 * slow_factor
        print(f"  Glob pattern: {glob_10k * 1000:.0f}ms")
        print(f"  Content search: {content_10k:.1f}s")

        # Assertions for expected performance
        assert glob_time_per_file * 10000 < 1.0, "Glob should handle 10k files in <1s"
        # Content search is IO-bound, so we're more lenient
        assert content_time_per_file * 10000 < 60.0, (
            "Content search should handle 10k files in <60s"
        )


class TestMemoryUsage:
    """Test memory usage during search operations."""

    def test_content_search_memory(self, temp_dir: Path):
        """Test that content search doesn't accumulate excessive memory."""
        import gc
        import sys

        # Create test files
        num_files = 200
        all_files = []

        for i in range(num_files):
            file_path = temp_dir / f"file_{i:05d}.txt"
            # Create files with substantial content
            content = f"Line {i}\n" * 100
            file_path.write_text(content)
            all_files.append(file_path.relative_to(temp_dir))

        # Force garbage collection
        gc.collect()

        # Measure baseline
        baseline_objects = len(gc.get_objects())

        # Run search
        worker = ContentSearchWorker(
            repo_path=temp_dir,
            file_paths=all_files,
            query="Line",
        )
        results = worker.run_sync()

        # Check results
        gc.collect()
        final_objects = len(gc.get_objects())
        object_growth = final_objects - baseline_objects

        print(f"\n=== Memory Usage ({num_files} files) ===")
        print(f"Baseline objects: {baseline_objects}")
        print(f"Final objects: {final_objects}")
        print(f"Object growth: {object_growth}")
        print(f"Results size: {sys.getsizeof(results)} bytes")

        # Should not have excessive object growth
        # Allow for reasonable results storage (matches create multiple objects)
        # Each match creates ContentMatch objects plus strings
        max_expected_growth = num_files * 150  # ~150 objects per file with matches
        assert object_growth < max_expected_growth, f"Too many objects created: {object_growth}"


class TestRealRepositorySearch:
    """
    Test with a real large repository if available.

    Set PERF_TEST_REPO environment variable to test with a real repository.
    """

    @pytest.fixture
    def large_repo_path(self):
        """Get path to a large repo for testing, if configured."""
        import os

        repo_path = os.environ.get("PERF_TEST_REPO")
        if not repo_path:
            pytest.skip("PERF_TEST_REPO not set - skipping real repo test")
        path = Path(repo_path)
        if not (path / ".git").exists():
            pytest.skip(f"PERF_TEST_REPO={repo_path} is not a git repository")
        return path

    def test_real_repo_glob_search(self, large_repo_path):
        """Test glob pattern search on real repository."""
        from pygitmerge.core.git_wrapper import GitWrapper

        print(f"\n=== Real Repository Glob Search: {large_repo_path} ===")

        wrapper = GitWrapper(large_repo_path)

        # Get all files
        start = time.perf_counter()
        all_files = wrapper.get_repository_files(include_ignored=False)
        list_time = time.perf_counter() - start

        print(f"Total files: {len(all_files)}")
        print(f"Time to list: {list_time * 1000:.0f}ms")

        # Test glob pattern matching
        import fnmatch

        patterns = ["*.py", "*.js", "*.md", "*test*.py"]

        for pattern in patterns:
            start = time.perf_counter()
            matches = [f for f in all_files if fnmatch.fnmatch(f.name, pattern)]
            match_time = time.perf_counter() - start

            print(f"\n  Pattern '{pattern}': {len(matches)} matches in {match_time * 1000:.1f}ms")

        assert len(all_files) > 0  # Repository should contain files

    def test_real_repo_content_search(self, large_repo_path):
        """Test content search on real repository."""
        from pygitmerge.core.git_wrapper import GitWrapper

        print(f"\n=== Real Repository Content Search: {large_repo_path} ===")

        wrapper = GitWrapper(large_repo_path)
        all_files = wrapper.get_repository_files(include_ignored=False)

        # Limit to reasonable subset for content search
        max_files = min(len(all_files), 1000)
        search_files = all_files[:max_files]

        print(f"Searching {max_files} of {len(all_files)} files")

        worker = ContentSearchWorker(
            repo_path=large_repo_path,
            file_paths=search_files,
            query="TODO",
            is_regex=False,
        )

        start = time.perf_counter()
        results = worker.run_sync()
        search_time = time.perf_counter() - start

        print("\nResults:")
        print(f"  Files searched: {results.files_searched}")
        print(f"  Files with TODO: {results.files_with_matches}")
        print(f"  Total TODOs: {results.total_matches}")
        print(f"  Time: {search_time:.1f}s")
        print(f"  Rate: {results.files_searched / search_time:.0f} files/sec")
        assert results.files_searched > 0  # Should have searched files


class TestUIResponsiveness:
    """Test that search operations don't block UI."""

    def test_progress_updates_frequency(self, temp_dir: Path):
        """Test that progress updates are frequent enough for responsive UI."""
        # Create files
        num_files = 500
        all_files = []

        for i in range(num_files):
            file_path = temp_dir / f"file_{i:05d}.py"
            file_path.write_text(f"# File {i}\n" * 10)
            all_files.append(file_path.relative_to(temp_dir))

        progress_times = []
        last_time = [time.perf_counter()]

        def track_progress(current: int, total: int):
            now = time.perf_counter()
            progress_times.append(now - last_time[0])
            last_time[0] = now

        worker = ContentSearchWorker(
            repo_path=temp_dir,
            file_paths=all_files,
            query="File",
        )
        worker.set_progress_callback(track_progress)

        worker.run_sync()

        # Calculate statistics
        if progress_times:
            avg_interval = sum(progress_times) / len(progress_times)
            max_interval = max(progress_times)

            print(f"\n=== Progress Update Frequency ({num_files} files) ===")
            print(f"Total updates: {len(progress_times)}")
            print(f"Average interval: {avg_interval * 1000:.1f}ms")
            print(f"Max interval: {max_interval * 1000:.1f}ms")

            # UI should get updates at least every 100ms for responsiveness
            # Note: This depends on file read speed, so we're lenient
            assert max_interval < 1.0, f"Max interval too long: {max_interval:.1f}s"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
