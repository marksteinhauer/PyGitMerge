"""
Unit tests for GitStatusManager.

Tests working directory status, staging/unstaging, and discard operations.
Some staging tests exist in test_staging_special_cases.py (renamed files).
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.changes import FileStatus


class TestGetWorkingDirectoryStatus:
    """Test get_working_directory_status."""

    def test_clean_status(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        status = gw.get_working_directory_status()
        assert len(status.staged_changes) == 0
        assert len(status.unstaged_changes) == 0
        assert len(status.untracked_files) == 0

    def test_untracked_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "new.txt").write_text("new")
        status = gw.get_working_directory_status(use_cache=False)
        assert Path("new.txt") in status.untracked_files

    def test_modified_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("modified content")
        status = gw.get_working_directory_status(use_cache=False)
        assert len(status.unstaged_changes) == 1
        assert status.unstaged_changes[0].status == FileStatus.MODIFIED

    def test_staged_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "new.txt").write_text("content")
        gw.stage_file(Path("new.txt"))
        status = gw.get_working_directory_status(use_cache=False)
        assert len(status.staged_changes) == 1
        assert status.staged_changes[0].status == FileStatus.ADDED

    def test_deleted_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").unlink()
        status = gw.get_working_directory_status(use_cache=False)
        assert len(status.unstaged_changes) == 1
        assert status.unstaged_changes[0].status == FileStatus.DELETED


class TestStageFile:
    """Test stage_file."""

    def test_stage_new_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "new.txt").write_text("content")
        gw.stage_file(Path("new.txt"))
        status = gw.get_working_directory_status(use_cache=False)
        assert any(c.path == Path("new.txt") for c in status.staged_changes)

    def test_stage_modified_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("modified")
        gw.stage_file(Path("README.md"))
        status = gw.get_working_directory_status(use_cache=False)
        assert any(c.path == Path("README.md") for c in status.staged_changes)

    def test_stage_deleted_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").unlink()
        gw.stage_file(Path("README.md"))
        status = gw.get_working_directory_status(use_cache=False)
        staged = [c for c in status.staged_changes if c.path == Path("README.md")]
        assert len(staged) == 1
        assert staged[0].status == FileStatus.DELETED


class TestUnstageFile:
    """Test unstage_file."""

    def test_unstage_new_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "new.txt").write_text("content")
        gw.stage_file(Path("new.txt"))

        # Verify staged
        status = gw.get_working_directory_status(use_cache=False)
        assert any(c.path == Path("new.txt") for c in status.staged_changes)

        # Unstage
        gw.unstage_file(Path("new.txt"))
        status = gw.get_working_directory_status(use_cache=False)
        assert not any(c.path == Path("new.txt") for c in status.staged_changes)
        # File should be untracked now
        assert Path("new.txt") in status.untracked_files

    def test_unstage_modified_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("modified")
        gw.stage_file(Path("README.md"))
        gw.unstage_file(Path("README.md"))

        status = gw.get_working_directory_status(use_cache=False)
        assert not any(c.path == Path("README.md") for c in status.staged_changes)
        assert any(c.path == Path("README.md") for c in status.unstaged_changes)


class TestStageAll:
    """Test stage_all and unstage_all."""

    def test_stage_all(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file1.txt").write_text("content1")
        (mock_repo / "file2.txt").write_text("content2")
        (mock_repo / "README.md").write_text("modified")

        gw.stage_all()
        status = gw.get_working_directory_status(use_cache=False)
        assert len(status.staged_changes) >= 3
        assert len(status.unstaged_changes) == 0
        assert len(status.untracked_files) == 0

    def test_unstage_all(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file1.txt").write_text("content1")
        (mock_repo / "README.md").write_text("modified")
        gw.stage_all()

        gw.unstage_all()
        status = gw.get_working_directory_status(use_cache=False)
        assert len(status.staged_changes) == 0


class TestDiscardChanges:
    """Test discard_changes."""

    def test_discard_modified_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").write_text("modified")

        gw.discard_changes(Path("README.md"))
        assert (mock_repo / "README.md").read_text() == "# Test Repository\n"

    def test_discard_deleted_file(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "README.md").unlink()
        assert not (mock_repo / "README.md").exists()

        gw.discard_changes(Path("README.md"))
        assert (mock_repo / "README.md").exists()


class TestStatusCache:
    """Test status caching."""

    def test_cache_invalidation(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.get_working_directory_status()
        assert gw._status_manager._status_cache is not None

        gw.invalidate_status_cache()
        assert gw._status_manager._status_cache is None

    def test_cache_used_on_second_call(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        status1 = gw.get_working_directory_status()
        status2 = gw.get_working_directory_status()
        # Should be the same cached object
        assert status1 is status2

    def test_cache_bypassed(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        status1 = gw.get_working_directory_status()
        status2 = gw.get_working_directory_status(use_cache=False)
        # Should NOT be the same object (fresh query)
        assert status1 is not status2
