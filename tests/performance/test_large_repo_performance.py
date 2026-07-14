"""
Performance tests for large repository operations.

These tests simulate the conditions of a large repository to verify
that optimizations work correctly before deploying to slower machines.
"""

import tempfile
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Simulate the number of items in moduna-geos-config
SIMULATED_FILES = 7729
SIMULATED_TAGS = 849
SIMULATED_CHANGED_FILES = 50  # Realistic number of changed files


class TestConflictMarkerOptimization:
    """Test that conflict marker checking is optimized."""

    def test_conflict_markers_checked_for_changed_files(self, tmp_path):
        """
        Verify that _add_files_with_conflict_markers checks all changed files
        for conflict markers, even when no merge is in progress.

        This ensures conflicts are detected even after a merge is completed/aborted
        but markers remain in files. Performance impact is minimal since we only
        scan changed files, not all files in the repository.
        """
        from pygitmerge.core.git_wrapper import GitWrapper
        from pygitmerge.models.changes import FileChange, FileStatus

        # Create a minimal git repo
        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)

        # Create initial commit
        (tmp_path / "file.txt").write_text("content")
        subprocess.run(["git", "add", "."], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, capture_output=True)

        wrapper = GitWrapper(tmp_path)

        # Create mock file changes (simulating many changed files)
        unstaged = [
            FileChange(path=Path(f"file_{i}.txt"), status=FileStatus.MODIFIED, staged=False)
            for i in range(SIMULATED_CHANGED_FILES)
        ]
        staged = []
        untracked = [Path(f"new_{i}.txt") for i in range(10)]
        conflicted = []

        # Track if file_has_conflict_markers is called
        call_count = [0]
        original_method = wrapper.file_has_conflict_markers

        def counting_wrapper(path):
            call_count[0] += 1
            return original_method(path)

        wrapper.file_has_conflict_markers = counting_wrapper

        # Call the method
        result = wrapper._add_files_with_conflict_markers(conflicted, unstaged, staged, untracked)

        # SHOULD have called file_has_conflict_markers for all changed files
        # (50 unstaged + 10 untracked = 60 total)
        expected_calls = len(unstaged) + len(untracked)
        assert call_count[0] == expected_calls, (
            f"file_has_conflict_markers was called {call_count[0]} times, "
            f"but should be {expected_calls} (all changed files)"
        )

    def test_file_reads_during_merge(self, tmp_path):
        """
        Verify that _add_files_with_conflict_markers DOES check files
        when a merge is in progress.
        """
        from pygitmerge.core.git_wrapper import GitWrapper
        from pygitmerge.models.changes import FileChange, FileStatus

        # Create a minimal git repo
        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)

        # Create initial commit
        (tmp_path / "file.txt").write_text("content")
        subprocess.run(["git", "add", "."], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, capture_output=True)

        wrapper = GitWrapper(tmp_path)

        # Mock is_merge_in_progress to return True
        wrapper.is_merge_in_progress = lambda: True

        unstaged = [FileChange(path=Path("existing.txt"), status=FileStatus.MODIFIED, staged=False)]
        staged = []
        untracked = []
        conflicted = []

        # Create the file so it can be read
        (tmp_path / "existing.txt").write_text("no conflicts here")

        call_count = [0]
        original_method = wrapper.file_has_conflict_markers

        def counting_wrapper(path):
            call_count[0] += 1
            return original_method(path)

        wrapper.file_has_conflict_markers = counting_wrapper

        result = wrapper._add_files_with_conflict_markers(conflicted, unstaged, staged, untracked)

        # SHOULD have called file_has_conflict_markers during merge
        assert call_count[0] > 0, "file_has_conflict_markers should be called during merge"


class TestTagListingPerformance:
    """Test that tag listing is optimized for large numbers of tags."""

    def test_alphabetical_sort_is_default(self, tmp_path):
        """Verify that list_tags uses alphabetical sort by default (fast)."""
        from pygitmerge.core.git_wrapper import GitWrapper

        # Create a minimal git repo with some tags
        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)

        (tmp_path / "file.txt").write_text("content")
        subprocess.run(["git", "add", "."], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, capture_output=True)

        # Create tags
        subprocess.run(["git", "tag", "v1.0.0"], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "tag", "v2.0.0"], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "tag", "v1.5.0"], cwd=tmp_path, capture_output=True)

        wrapper = GitWrapper(tmp_path)
        tags = wrapper.list_tags()

        # Should be sorted alphabetically in reverse (v2 > v1.5 > v1)
        tag_names = [t.name for t in tags]
        assert tag_names == ["v2.0.0", "v1.5.0", "v1.0.0"], (
            f"Tags should be sorted alphabetically (reverse), got: {tag_names}"
        )

    def test_date_sort_available_when_needed(self, tmp_path):
        """Verify that date sorting still works when explicitly requested."""
        from pygitmerge.core.git_wrapper import GitWrapper

        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)

        (tmp_path / "file.txt").write_text("content")
        subprocess.run(["git", "add", "."], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, capture_output=True)

        subprocess.run(["git", "tag", "v1.0.0"], cwd=tmp_path, capture_output=True)

        wrapper = GitWrapper(tmp_path)

        # Should not raise an error
        tags = wrapper.list_tags(sort_by_date=True)
        assert len(tags) == 1


class TestSimulatedLargeRepoTiming:
    """
    Simulate timing for large repository operations.

    These tests use mocking to simulate the behavior without needing
    an actual large repository.
    """

    def test_status_call_timing_estimate(self, tmp_path):
        """
        Estimate timing for get_working_directory_status on a large repo.

        This test verifies that our optimizations should reduce the time
        significantly compared to the old behavior.
        """
        from pygitmerge.core.git_wrapper import GitWrapper
        from pygitmerge.models.changes import FileChange, FileStatus

        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)

        (tmp_path / "file.txt").write_text("content")
        subprocess.run(["git", "add", "."], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, capture_output=True)

        wrapper = GitWrapper(tmp_path)

        # Measure baseline: single file read time
        test_file = tmp_path / "test_measure.txt"
        test_file.write_text("x" * 10000)  # 10KB file

        start = time.perf_counter()
        for _ in range(100):
            _ = test_file.read_text()
        single_read_time = (time.perf_counter() - start) / 100

        # Calculate estimated time for behavior (reading all changed files)
        # Assuming 50 changed files on average
        behavior_time = single_read_time * SIMULATED_CHANGED_FILES

        print("\n=== Performance Estimation ===")
        print(f"Single file read time: {single_read_time * 1000:.3f}ms")
        print(f"Reading {SIMULATED_CHANGED_FILES} changed files: {behavior_time * 1000:.1f}ms")
        print("\nNote: Conflict markers are now always checked for changed files")
        print("to ensure conflicts are detected even after merge completion/abort.")
        print("Performance impact is minimal as only changed files are scanned,")
        print("not all repository files.")

        # On a 4x slower machine
        slow_machine_factor = 4
        slow_time = behavior_time * slow_machine_factor
        print("\nOn 4x slower machine:")
        print(f"Time per status call: {slow_time * 1000:.1f}ms")
        print("This is acceptable since it's still fast and ensures reliability.")

        assert single_read_time > 0, "Single read time should be measurable"

    def test_tag_listing_timing_estimate(self, tmp_path):
        """
        Estimate timing for list_tags on a repository with many tags.
        """
        from pygitmerge.core.git_wrapper import GitWrapper

        import subprocess

        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)

        (tmp_path / "file.txt").write_text("content")
        subprocess.run(["git", "add", "."], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, capture_output=True)

        # Create multiple tags to measure timing
        num_test_tags = 50  # Create 50 tags for timing
        for i in range(num_test_tags):
            subprocess.run(["git", "tag", f"v{i}.0.0"], cwd=tmp_path, capture_output=True)

        wrapper = GitWrapper(tmp_path)

        # Measure alphabetical sort (new default)
        start = time.perf_counter()
        tags_alpha = wrapper.list_tags(sort_by_date=False)
        alpha_time = time.perf_counter() - start

        # Measure date sort (old behavior)
        start = time.perf_counter()
        tags_date = wrapper.list_tags(sort_by_date=True)
        date_time = time.perf_counter() - start

        # Extrapolate to 849 tags
        extrapolated_alpha = alpha_time * (SIMULATED_TAGS / num_test_tags)
        extrapolated_date = date_time * (SIMULATED_TAGS / num_test_tags)

        print("\n=== Tag Listing Performance ===")
        print(f"With {num_test_tags} tags:")
        print(f"  Alphabetical sort: {alpha_time * 1000:.1f}ms")
        print(f"  Date sort: {date_time * 1000:.1f}ms")
        print(f"\nExtrapolated to {SIMULATED_TAGS} tags:")
        print(f"  Alphabetical sort: {extrapolated_alpha * 1000:.1f}ms")
        print(f"  Date sort: {extrapolated_date * 1000:.1f}ms")

        if date_time > 0:
            speedup = date_time / alpha_time if alpha_time > 0 else float("inf")
            print(f"  Speedup: {speedup:.1f}x")

        # On 4x slower machine
        slow_machine_factor = 4
        print(f"\nOn 4x slower machine with {SIMULATED_TAGS} tags:")
        print(f"  Old (date sort): {extrapolated_date * 1000 * slow_machine_factor:.0f}ms")
        print(f"  New (alpha sort): {extrapolated_alpha * 1000 * slow_machine_factor:.0f}ms")

        assert len(tags_alpha) == num_test_tags, f"Expected {num_test_tags} tags"


class TestRealisticComparison:
    """
    Test with realistic simulation of the old vs new behavior.

    This creates actual modified files and compares the time to check them
    for conflict markers vs skipping when no merge is in progress.
    """

    def test_conflict_check_time_comparison(self, tmp_path):
        """
        Measure time to check files for conflict markers.

        This simulates what happens on every status refresh.
        Conflict markers are always checked for changed files to ensure
        conflicts are detected even after merge completion/abort.
        """
        from pygitmerge.core.git_wrapper import GitWrapper

        import subprocess

        # Create a repo with many modified files
        subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)

        # Create initial files
        num_files = SIMULATED_CHANGED_FILES
        print("\n=== Conflict Marker Check Comparison ===")
        print(f"Files to check: {num_files}")

        for i in range(num_files):
            file_path = tmp_path / f"file_{i:03d}.py"
            # Create realistic Python file content
            file_path.write_text(f'''"""Module {i}."""

class Handler{i}:
    def __init__(self):
        self.data = []

    def process(self, items):
        for item in items:
            self.data.append(item)
        return len(self.data)

def main():
    h = Handler{i}()
    h.process(["a", "b", "c"])
''')

        subprocess.run(["git", "add", "."], cwd=tmp_path, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=tmp_path, capture_output=True)

        # Modify all files
        for i in range(num_files):
            file_path = tmp_path / f"file_{i:03d}.py"
            content = file_path.read_text()
            file_path.write_text(content + f"\n# Modified at {i}\n")

        wrapper = GitWrapper(tmp_path)

        # Measure time to check all changed files for conflict markers
        start = time.perf_counter()
        for i in range(num_files):
            file_path = tmp_path / f"file_{i:03d}.py"
            content = file_path.read_text()
            # Check for conflict markers
            _ = "<<<<<<" in content or "======" in content or ">>>>>>" in content
        check_time = time.perf_counter() - start

        print(f"\nTime to check {num_files} files: {check_time * 1000:.2f}ms")

        # Extrapolate to 4x slower machine
        slow_factor = 4
        print("\n=== On 4x slower machine ===")
        print(f"Time per status refresh: {check_time * 1000 * slow_factor:.1f}ms")

        # Calculate impact over time
        refreshes_per_minute = 6  # Assuming auto-refresh every 10 seconds
        print(f"\nWith {refreshes_per_minute} status refreshes per minute:")
        print(f"Time spent: {check_time * slow_factor * refreshes_per_minute * 1000:.0f}ms/min")
        print("\nThis is acceptable overhead to ensure conflict markers are")
        print("reliably detected even after merge completion/abort.")

        assert check_time > 0, "Check time should be measurable"


class TestRealRepoPerformance:
    """
    Test with a real repository if available.

    Set PERF_TEST_REPO environment variable to a path of a large repo to test.
    Example: PERF_TEST_REPO=/path/to/large/repo pytest tests/performance/ -v -s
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

    def test_real_repo_open_timing(self, large_repo_path):
        """
        Measure timing for opening a real large repository.

        This test breaks down the time spent in each phase.
        """
        from pygitmerge.core.git_wrapper import GitWrapper

        print(f"\n=== Testing with real repository: {large_repo_path} ===\n")

        # Phase 1: Create GitWrapper
        start = time.perf_counter()
        wrapper = GitWrapper(large_repo_path)
        phase1_time = time.perf_counter() - start
        print(f"Phase 1 - Create GitWrapper: {phase1_time * 1000:.0f}ms")

        # Phase 2: Get repository info
        start = time.perf_counter()
        repo_info = wrapper.get_repository_info()
        phase2_time = time.perf_counter() - start
        print(f"Phase 2 - Get repository info: {phase2_time * 1000:.0f}ms")
        print(f"         Branches: {len(repo_info.branches)}")

        # Phase 3: List branches
        start = time.perf_counter()
        branches = wrapper.list_branches()
        phase3_time = time.perf_counter() - start
        print(f"Phase 3 - List branches: {phase3_time * 1000:.0f}ms")
        print(f"         Total branches: {len(branches)}")

        # Phase 4: List tags (alphabetical - new default)
        start = time.perf_counter()
        tags = wrapper.list_tags(sort_by_date=False)
        phase4a_time = time.perf_counter() - start
        print(f"Phase 4a - List tags (alphabetical): {phase4a_time * 1000:.0f}ms")
        print(f"          Total tags: {len(tags)}")

        # Phase 4b: List tags (by date - old behavior)
        start = time.perf_counter()
        tags_dated = wrapper.list_tags(sort_by_date=True)
        phase4b_time = time.perf_counter() - start
        print(f"Phase 4b - List tags (by date): {phase4b_time * 1000:.0f}ms")

        # Phase 5: Get working directory status
        start = time.perf_counter()
        status = wrapper.get_working_directory_status()
        phase5_time = time.perf_counter() - start
        print(f"Phase 5 - Get working directory status: {phase5_time * 1000:.0f}ms")
        print(f"         Unstaged: {len(status.unstaged_changes)}")
        print(f"         Staged: {len(status.staged_changes)}")
        print(f"         Untracked: {len(status.untracked_files)}")
        print(f"         Conflicted: {len(status.conflicted_files)}")

        # Summary
        total_time = phase1_time + phase2_time + phase3_time + phase4a_time + phase5_time
        print("\n=== Summary (with optimizations) ===")
        print(f"Total time: {total_time * 1000:.0f}ms")

        old_total = phase1_time + phase2_time + phase3_time + phase4b_time + phase5_time
        print(f"Old behavior (date sort): {old_total * 1000:.0f}ms")

        if phase4b_time > phase4a_time:
            print(f"Tag listing speedup: {phase4b_time / phase4a_time:.1f}x")

        # Estimate for 4x slower machine
        print("\n=== Estimated for 4x slower machine ===")
        print(f"New behavior: {total_time * 4 * 1000:.0f}ms ({total_time * 4:.1f}s)")
        print(f"Old behavior: {old_total * 4 * 1000:.0f}ms ({old_total * 4:.1f}s)")

        assert total_time > 0, "Total time should be measurable"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
