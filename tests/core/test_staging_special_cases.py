"""Tests for staging/unstaging of renamed and deleted files.

These tests verify that GitWrapper correctly handles staging and unstaging
of files that have been deleted or renamed on disk. They complement the
E2E tests in test_bug_subdirectory_deletion.py by testing the core layer directly.

Key finding: pygit2's repo.status() does NOT detect renames — it reports
separate ADDED + DELETED entries. Rename detection only happens in the diff
API (git diff --cached). This means unstage_all() works correctly for renames
since it iterates both entries independently.
"""

import os

import pygit2
import pytest
from pathlib import Path

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.changes import FileStatus


def _create_repo_with_file(tmp_path, filename="test.txt", content="Test content\n"):
    """Helper: Create a repo with one committed file, return (repo_path, git)."""
    repo_path = tmp_path / "test_repo"
    repo_path.mkdir()
    repo = pygit2.init_repository(str(repo_path))
    repo.config["user.name"] = "Test User"
    repo.config["user.email"] = "test@example.com"
    git = GitWrapper(repo_path)

    test_file = repo_path / filename
    test_file.write_text(content)
    git.stage_file(Path(filename))
    git.create_commit(f"Initial: Add {filename}")

    return repo_path, git


class TestStagingDeletedFiles:
    """Tests for staging and unstaging deleted files via GitWrapper."""

    def test_stage_deleted_file(self, tmp_path):
        """Verify stage_file() handles a deleted file (uses index.remove)."""
        repo_path, git = _create_repo_with_file(tmp_path, "victim.txt")

        # Delete file from disk
        (repo_path / "victim.txt").unlink()

        # Should appear in unstaged as DELETED
        status = git.get_working_directory_status(use_cache=False)
        unstaged_paths = {str(c.path): c.status for c in status.unstaged_changes}
        assert "victim.txt" in unstaged_paths
        assert unstaged_paths["victim.txt"] == FileStatus.DELETED

        # Stage the deletion
        git.stage_file(Path("victim.txt"))

        # Should move to staged_changes as DELETED
        status = git.get_working_directory_status(use_cache=False)
        staged_paths = {str(c.path): c.status for c in status.staged_changes}
        assert "victim.txt" in staged_paths
        assert staged_paths["victim.txt"] == FileStatus.DELETED
        assert len(status.unstaged_changes) == 0

    def test_unstage_deleted_file(self, tmp_path):
        """Verify unstage_file() restores a staged deletion back to unstaged.

        After unstaging, the file should still not exist on disk — unstaging
        only restores the index entry, it does not recreate the file.
        """
        repo_path, git = _create_repo_with_file(tmp_path, "victim.txt", "Original\n")

        # Delete and stage the deletion
        (repo_path / "victim.txt").unlink()
        git.stage_file(Path("victim.txt"))

        # Verify it's staged
        status = git.get_working_directory_status(use_cache=False)
        assert any(c.path == Path("victim.txt") for c in status.staged_changes)

        # Unstage the deletion
        git.unstage_file(Path("victim.txt"))

        # Should move back to unstaged as DELETED
        status = git.get_working_directory_status(use_cache=False)
        assert len(status.staged_changes) == 0

        unstaged_paths = {str(c.path): c.status for c in status.unstaged_changes}
        assert "victim.txt" in unstaged_paths
        assert unstaged_paths["victim.txt"] == FileStatus.DELETED

        # File should still not exist on disk
        assert not (repo_path / "victim.txt").exists()


class TestStagingRenamedFiles:
    """Tests for staging and unstaging renamed files via GitWrapper.

    Important: pygit2's repo.status() does NOT detect renames. After staging
    a rename, it reports two separate entries: ADDED (new name) + DELETED (old name).
    Rename detection only happens via the diff API (git diff --cached --name-status).
    """

    def test_stage_renamed_file_via_stage_all(self, tmp_path):
        """Verify stage_all() correctly stages both halves of a rename.

        pygit2 status reports renames as separate ADDED + DELETED entries
        (no INDEX_RENAMED flag). Git's diff API detects the rename by
        content similarity, but the status API does not.
        """
        repo_path, git = _create_repo_with_file(
            tmp_path, "old_name.txt", "Content for rename detection\n"
        )

        # Rename on disk
        os.rename(repo_path / "old_name.txt", repo_path / "new_name.txt")

        # Before staging: old shows as deleted, new as untracked
        status = git.get_working_directory_status(use_cache=False)
        unstaged_paths = {str(c.path) for c in status.unstaged_changes}
        untracked_paths = {str(p) for p in status.untracked_files}
        assert "old_name.txt" in unstaged_paths
        assert "new_name.txt" in untracked_paths

        # Stage all
        git.stage_all()

        # After staging: pygit2 reports ADDED + DELETED (not RENAMED)
        status = git.get_working_directory_status(use_cache=False)
        staged_paths = {str(c.path): c.status for c in status.staged_changes}

        assert "new_name.txt" in staged_paths
        assert "old_name.txt" in staged_paths
        assert staged_paths["new_name.txt"] == FileStatus.ADDED
        assert staged_paths["old_name.txt"] == FileStatus.DELETED

        assert len(status.unstaged_changes) == 0
        assert len(status.untracked_files) == 0

    def test_stage_renamed_file_individually(self, tmp_path):
        """Verify individual staging of both halves of a rename.

        Staging the old file (deletion) and new file (addition) individually
        produces the same result as stage_all().
        """
        repo_path, git = _create_repo_with_file(
            tmp_path, "old_name.txt", "Content for rename test\n"
        )

        # Rename on disk
        os.rename(repo_path / "old_name.txt", repo_path / "new_name.txt")

        # Stage old file (deletion) — index.remove() since file doesn't exist
        git.stage_file(Path("old_name.txt"))

        # Intermediate check: old is staged as deleted, new still untracked
        status = git.get_working_directory_status(use_cache=False)
        staged_paths = {str(c.path): c.status for c in status.staged_changes}
        assert "old_name.txt" in staged_paths
        assert staged_paths["old_name.txt"] == FileStatus.DELETED
        assert Path("new_name.txt") in status.untracked_files

        # Stage new file (addition) — index.add() since file exists
        git.stage_file(Path("new_name.txt"))

        # Both halves staged
        status = git.get_working_directory_status(use_cache=False)
        staged_paths = {str(c.path): c.status for c in status.staged_changes}

        assert "new_name.txt" in staged_paths
        assert staged_paths["new_name.txt"] == FileStatus.ADDED
        assert "old_name.txt" in staged_paths
        assert staged_paths["old_name.txt"] == FileStatus.DELETED

        assert len(status.unstaged_changes) == 0
        assert len(status.untracked_files) == 0

    def test_unstage_new_name_only(self, tmp_path):
        """Unstaging only the new name leaves old name staged as DELETED.

        When only the ADDED (new name) entry is unstaged, the DELETED (old name)
        entry remains staged. The new file becomes untracked again.
        """
        repo_path, git = _create_repo_with_file(tmp_path, "old_name.txt", "Content for rename\n")

        # Rename and stage
        os.rename(repo_path / "old_name.txt", repo_path / "new_name.txt")
        git.stage_all()

        # Unstage only the new path (the ADDED entry)
        git.unstage_file(Path("new_name.txt"))

        status = git.get_working_directory_status(use_cache=False)

        # old_name.txt still staged as DELETED
        staged_paths = {str(c.path): c.status for c in status.staged_changes}
        assert "old_name.txt" in staged_paths
        assert staged_paths["old_name.txt"] == FileStatus.DELETED

        # new_name.txt becomes untracked (exists on disk, removed from index)
        untracked_paths = {str(p) for p in status.untracked_files}
        assert "new_name.txt" in untracked_paths

    def test_unstage_renamed_file_full_undo(self, tmp_path):
        """Verify full undo of a staged rename by unstaging both paths.

        Calling unstage_file() on both the new and old path fully reverts
        the rename staging. The result is the same state as before staging:
        old_name.txt shows as unstaged deletion, new_name.txt as untracked.
        """
        repo_path, git = _create_repo_with_file(tmp_path, "old_name.txt", "Content for rename\n")

        # Rename, stage both halves
        os.rename(repo_path / "old_name.txt", repo_path / "new_name.txt")
        git.stage_all()

        # Unstage both paths
        git.unstage_file(Path("new_name.txt"))
        git.unstage_file(Path("old_name.txt"))

        # Should be fully unstaged
        status = git.get_working_directory_status(use_cache=False)
        assert len(status.staged_changes) == 0

        # old_name.txt: deleted on disk, restored in index from HEAD → unstaged delete
        unstaged_paths = {str(c.path): c.status for c in status.unstaged_changes}
        assert "old_name.txt" in unstaged_paths
        assert unstaged_paths["old_name.txt"] == FileStatus.DELETED

        # new_name.txt: exists on disk, not in index → untracked
        untracked_paths = {str(p) for p in status.untracked_files}
        assert "new_name.txt" in untracked_paths

    def test_unstage_all_with_renamed_file(self, tmp_path):
        """Verify unstage_all() correctly handles both halves of a staged rename.

        Since pygit2 reports renames as two separate entries (ADDED + DELETED),
        unstage_all() iterates both and correctly unstages each one.
        """
        repo_path, git = _create_repo_with_file(tmp_path, "old_name.txt", "Content for rename\n")

        # Rename and stage
        os.rename(repo_path / "old_name.txt", repo_path / "new_name.txt")
        git.stage_all()

        # Verify both entries are staged
        status = git.get_working_directory_status(use_cache=False)
        assert len(status.staged_changes) == 2

        # Unstage all
        git.unstage_all()

        # All should be unstaged
        status = git.get_working_directory_status(use_cache=False)
        assert len(status.staged_changes) == 0

        # old_name.txt back to unstaged deletion
        unstaged_paths = {str(c.path): c.status for c in status.unstaged_changes}
        assert "old_name.txt" in unstaged_paths
        assert unstaged_paths["old_name.txt"] == FileStatus.DELETED

        # new_name.txt back to untracked
        untracked_paths = {str(p) for p in status.untracked_files}
        assert "new_name.txt" in untracked_paths
