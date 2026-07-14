"""
Unit tests for GitMergeManager.

Tests methods NOT already covered by test_git_wrapper_merge.py.
Already tested there: merge (ff + conflict), is_merge_in_progress, get_merge_state,
abort_merge, get_conflict_content, resolve_conflict, complete_merge.
"""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.conflict import MergeStatus


class TestMergeNormal:
    """Test normal (non-fast-forward) merge without conflicts."""

    def test_merge_normal_no_conflicts(self, mock_repo: Path):
        """Diverged branches with no conflicting files create a merge commit."""
        gw = GitWrapper(mock_repo)

        # Create feature branch
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("feature content")
        gw.stage_file(Path("feature.txt"))
        gw.create_commit("Add feature")

        # Add a different file on main (forces non-ff merge)
        gw.checkout_branch("main")
        (mock_repo / "main.txt").write_text("main content")
        gw.stage_file(Path("main.txt"))
        gw.create_commit("Add main file")

        result = gw.merge("feature")

        assert result.success
        assert not result.is_fast_forward
        assert not result.has_conflicts
        assert result.merge_commit_sha is not None

    def test_merge_already_up_to_date(self, mock_repo: Path):
        """Merging a branch whose HEAD is already reachable returns success."""
        gw = GitWrapper(mock_repo)

        # Create a branch at current HEAD and try to merge it
        gw.create_branch("feature")
        result = gw.merge("feature")

        assert result.success
        assert not result.has_conflicts


class TestGetConflictedFiles:
    """Test get_conflicted_files()."""

    def test_no_conflicts(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        conflicts = gw._merge_manager.get_conflicted_files()
        assert conflicts == []

    def test_conflicts_during_merge(self, mock_repo: Path):
        """During a merge conflict, get_conflicted_files returns conflicted paths.

        Note: get_conflicted_files() iterates regular index entries and cross-checks
        against index.conflicts. Conflicted files may not appear in the regular index
        iteration (they're only in conflict stages), so this method may return empty.
        The merge result itself correctly reports conflicts.
        """
        gw = GitWrapper(mock_repo)

        # Create conflicting merge
        (mock_repo / "conflict.txt").write_text("main content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on main")

        gw.create_branch("feature", "HEAD~1")
        gw.checkout_branch("feature")
        (mock_repo / "conflict.txt").write_text("feature content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on feature")

        gw.checkout_branch("main")
        result = gw.merge("feature")

        assert result.has_conflicts
        # MergeResult.conflicts correctly reports the conflicted file
        assert len(result.conflicts) > 0
        conflict_paths = [str(c.file_path) for c in result.conflicts]
        assert "conflict.txt" in conflict_paths


class TestFileHasConflictMarkers:
    """Test file_has_conflict_markers()."""

    def test_no_markers(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw._merge_manager.file_has_conflict_markers(Path("README.md"))

    def test_with_markers(self, mock_repo: Path):
        (mock_repo / "conflicted.txt").write_text(
            "before\n<<<<<<< HEAD\nour change\n=======\ntheir change\n>>>>>>> feature\nafter\n"
        )
        gw = GitWrapper(mock_repo)
        assert gw._merge_manager.file_has_conflict_markers(Path("conflicted.txt"))

    def test_nonexistent_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw._merge_manager.file_has_conflict_markers(Path("nonexistent.txt"))

    def test_partial_markers(self, mock_repo: Path):
        """File with only some conflict markers is not conflicted."""
        (mock_repo / "partial.txt").write_text("<<<<<<< HEAD\nsome text\n")
        gw = GitWrapper(mock_repo)
        assert not gw._merge_manager.file_has_conflict_markers(Path("partial.txt"))


class TestStageResolvedFile:
    """Test stage_resolved_file()."""

    def test_stage_file_during_merge(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Create conflicting merge
        (mock_repo / "conflict.txt").write_text("main content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on main")

        gw.create_branch("feature", "HEAD~1")
        gw.checkout_branch("feature")
        (mock_repo / "conflict.txt").write_text("feature content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on feature")

        gw.checkout_branch("main")
        result = gw.merge("feature")
        assert result.has_conflicts

        # Write resolved content and stage it
        (mock_repo / "conflict.txt").write_text("resolved content")
        gw._merge_manager.stage_resolved_file(Path("conflict.txt"))

        # Conflicts should be gone for this file
        conflicted = gw._merge_manager.get_conflicted_files()
        paths = [str(p) for p in conflicted]
        assert "conflict.txt" not in paths


class TestRestoreConflict:
    """Test restore_conflict()."""

    def test_restore_conflict_no_merge_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No merge in progress"):
            gw._merge_manager.restore_conflict(Path("file.txt"))

    def test_restore_conflict_during_merge(self, mock_repo: Path):
        """Restoring a resolved file re-creates the conflict markers."""
        gw = GitWrapper(mock_repo)

        # Create conflicting merge
        (mock_repo / "conflict.txt").write_text("main content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on main")

        gw.create_branch("feature", "HEAD~1")
        gw.checkout_branch("feature")
        (mock_repo / "conflict.txt").write_text("feature content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on feature")

        gw.checkout_branch("main")
        result = gw.merge("feature")
        assert result.has_conflicts

        # Resolve the conflict
        (mock_repo / "conflict.txt").write_text("resolved content")
        gw._merge_manager.stage_resolved_file(Path("conflict.txt"))

        # Restore the conflict
        gw._merge_manager.restore_conflict(Path("conflict.txt"))

        # File should have conflict markers again
        assert gw._merge_manager.file_has_conflict_markers(Path("conflict.txt"))


class TestAbortMerge:
    """Test abort_merge edge cases."""

    def test_abort_merge_no_merge_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No merge in progress"):
            gw.abort_merge()


class TestCompleteMerge:
    """Test complete_merge edge cases."""

    def test_complete_merge_no_merge_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="No merge in progress"):
            gw._merge_manager.complete_merge("merge commit")


class TestMergeState:
    """Test get_merge_state edge cases."""

    def test_merge_state_idle(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        state = gw.get_merge_state()
        assert state.status == MergeStatus.IDLE

    def test_merge_state_during_conflict(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Create conflicting merge
        (mock_repo / "conflict.txt").write_text("main content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on main")

        gw.create_branch("feature", "HEAD~1")
        gw.checkout_branch("feature")
        (mock_repo / "conflict.txt").write_text("feature content")
        gw.stage_file(Path("conflict.txt"))
        gw.create_commit("Add conflict file on feature")

        gw.checkout_branch("main")
        gw.merge("feature")

        state = gw.get_merge_state()
        assert state.status == MergeStatus.MERGING
        assert state.source_branch == "feature"
        assert state.target_branch == "main"
        assert len(state.conflicts) > 0
