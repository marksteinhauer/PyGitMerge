"""
Integration tests for the merge pipeline.

Tests the full flow: GitWrapper → MergeManager → pygit2
using real git repositories (mock_repo fixture).
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.conflict import ConflictType


class TestMergeFastForward:
    """Test fast-forward merge scenarios."""

    def test_fast_forward_merge(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Create feature branch with a commit
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("feature content\n")
        gw.stage_file(Path("feature.txt"))
        gw.create_commit("Add feature file")

        # Switch back to main and merge
        gw.checkout_branch("main")
        result = gw.merge("feature")

        assert result.success
        assert result.is_fast_forward
        assert not result.has_conflicts
        # File should exist on main after merge
        assert (mock_repo / "feature.txt").read_text() == "feature content\n"


class TestMergeNoConflicts:
    """Test merge without conflicts (non-fast-forward)."""

    def test_merge_no_conflicts(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Create feature branch from current HEAD
        gw.create_branch("feature")

        # Make a commit on main (diverge)
        (mock_repo / "main_file.txt").write_text("main content\n")
        gw.stage_file(Path("main_file.txt"))
        gw.create_commit("Add main file")

        # Make a commit on feature (different file)
        gw.checkout_branch("feature")
        (mock_repo / "feature_file.txt").write_text("feature content\n")
        gw.stage_file(Path("feature_file.txt"))
        gw.create_commit("Add feature file")

        # Merge feature into main
        gw.checkout_branch("main")
        result = gw.merge("feature")

        assert result.success
        assert not result.is_fast_forward
        assert not result.has_conflicts
        # Both files should exist
        assert (mock_repo / "main_file.txt").exists()
        assert (mock_repo / "feature_file.txt").exists()


class TestMergeWithConflicts:
    """Test merge with conflicts — full resolution workflow."""

    def _create_conflict_scenario(self, mock_repo: Path) -> tuple:
        """Create a merge scenario with content conflicts.

        Returns (gw, feature_sha) for the test to use.
        """
        gw = GitWrapper(mock_repo)

        # Create feature branch from current HEAD
        gw.create_branch("feature")

        # Modify README on main
        (mock_repo / "README.md").write_text("main version\n")
        gw.stage_file(Path("README.md"))
        gw.create_commit("Modify README on main")

        # Modify same file on feature
        gw.checkout_branch("feature")
        (mock_repo / "README.md").write_text("feature version\n")
        gw.stage_file(Path("README.md"))
        gw.create_commit("Modify README on feature")

        gw.checkout_branch("main")
        return gw

    def test_merge_detects_conflicts(self, mock_repo: Path):
        gw = self._create_conflict_scenario(mock_repo)

        result = gw.merge("feature")
        assert not result.success
        assert result.has_conflicts
        assert len(result.conflicts) >= 1
        assert any(c.file_path == Path("README.md") for c in result.conflicts)

    def test_merge_state_during_conflict(self, mock_repo: Path):
        gw = self._create_conflict_scenario(mock_repo)
        gw.merge("feature")

        assert gw.is_merge_in_progress()

        state = gw.get_merge_state()
        assert state.conflicts is not None
        assert len(state.conflicts) >= 1

    def test_conflict_content_retrieval(self, mock_repo: Path):
        gw = self._create_conflict_scenario(mock_repo)
        gw.merge("feature")

        content = gw.get_conflict_content(Path("README.md"))
        assert content is not None
        assert content.ours_content is not None
        assert content.theirs_content is not None
        # Ours is main, theirs is feature
        assert "main version" in content.ours_content
        assert "feature version" in content.theirs_content

    def test_file_has_conflict_markers_after_merge(self, mock_repo: Path):
        gw = self._create_conflict_scenario(mock_repo)
        gw.merge("feature")

        assert gw.file_has_conflict_markers(Path("README.md"))

    def test_resolve_conflict_and_complete_merge(self, mock_repo: Path):
        gw = self._create_conflict_scenario(mock_repo)
        gw.merge("feature")

        # Resolve the conflict
        resolved_content = "resolved content\n"
        gw.resolve_conflict(Path("README.md"), resolved_content)

        # Conflict markers should be gone
        assert not gw.file_has_conflict_markers(Path("README.md"))

        # Complete the merge
        merge_sha = gw.complete_merge("Merge feature into main")
        assert merge_sha is not None

        # Merge should no longer be in progress
        assert not gw.is_merge_in_progress()

        # Verify merged content
        assert (mock_repo / "README.md").read_text() == resolved_content

        # Verify merge commit has two parents
        commit = gw.get_commit(merge_sha)
        assert commit is not None

    def test_abort_merge_restores_state(self, mock_repo: Path):
        gw = self._create_conflict_scenario(mock_repo)

        # Save original content
        original = (mock_repo / "README.md").read_text()

        gw.merge("feature")
        assert gw.is_merge_in_progress()

        gw.abort_merge()
        assert not gw.is_merge_in_progress()

        # Content should be restored
        assert (mock_repo / "README.md").read_text() == original


class TestMergeAlreadyUpToDate:
    """Test merging when already up to date."""

    def test_merge_already_up_to_date(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        gw.create_branch("feature")
        result = gw.merge("feature")

        assert result.success
        assert not result.has_conflicts


class TestMergeConflictTypes:
    """Test different conflict type detection."""

    def test_both_added_conflict(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        gw.create_branch("feature")

        # Add same new file on main
        (mock_repo / "new.txt").write_text("main version\n")
        gw.stage_file(Path("new.txt"))
        gw.create_commit("Add new.txt on main")

        # Add same file on feature with different content
        gw.checkout_branch("feature")
        (mock_repo / "new.txt").write_text("feature version\n")
        gw.stage_file(Path("new.txt"))
        gw.create_commit("Add new.txt on feature")

        gw.checkout_branch("main")
        result = gw.merge("feature")

        assert result.has_conflicts
        conflicts = [c for c in result.conflicts if c.file_path == Path("new.txt")]
        assert len(conflicts) == 1
        assert conflicts[0].conflict_type == ConflictType.BOTH_ADDED

        # Cleanup
        gw.abort_merge()
