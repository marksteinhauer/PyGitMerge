"""Tests for pygitmerge.core.file_import module."""

from pathlib import Path

import pytest

from pygitmerge.core.file_import import (
    ImportFileEntry,
    copy_import_files,
    enumerate_import_files,
    files_are_identical,
)


# --- files_are_identical ---


class TestFilesAreIdentical:
    """Tests for the files_are_identical function."""

    def test_identical_content(self, tmp_path):
        """Exact same content returns True."""
        a = tmp_path / "a.txt"
        b = tmp_path / "b.txt"
        a.write_text("hello world\n")
        b.write_text("hello world\n")
        assert files_are_identical(a, b) is True

    def test_different_content(self, tmp_path):
        """Different content returns False."""
        a = tmp_path / "a.txt"
        b = tmp_path / "b.txt"
        a.write_text("hello")
        b.write_text("world")
        assert files_are_identical(a, b) is False

    def test_line_ending_difference_treated_as_identical(self, tmp_path):
        """CRLF vs LF difference is treated as identical."""
        a = tmp_path / "a.txt"
        b = tmp_path / "b.txt"
        a.write_bytes(b"line1\r\nline2\r\n")
        b.write_bytes(b"line1\nline2\n")
        assert files_are_identical(a, b) is True

    def test_nonexistent_source(self, tmp_path):
        """Non-existent source returns False."""
        a = tmp_path / "missing.txt"
        b = tmp_path / "b.txt"
        b.write_text("data")
        assert files_are_identical(a, b) is False

    def test_nonexistent_dest(self, tmp_path):
        """Non-existent destination returns False."""
        a = tmp_path / "a.txt"
        b = tmp_path / "missing.txt"
        a.write_text("data")
        assert files_are_identical(a, b) is False

    def test_directory_returns_false(self, tmp_path):
        """Passing a directory returns False."""
        a = tmp_path / "dir_a"
        b = tmp_path / "dir_b"
        a.mkdir()
        b.mkdir()
        assert files_are_identical(a, b) is False

    def test_binary_identical(self, tmp_path):
        """Binary files with same content are identical."""
        a = tmp_path / "a.bin"
        b = tmp_path / "b.bin"
        data = bytes(range(256))
        a.write_bytes(data)
        b.write_bytes(data)
        assert files_are_identical(a, b) is True

    def test_binary_different(self, tmp_path):
        """Binary files with different content are not identical."""
        a = tmp_path / "a.bin"
        b = tmp_path / "b.bin"
        a.write_bytes(b"\x00\x01\x02")
        b.write_bytes(b"\x00\x01\x03")
        assert files_are_identical(a, b) is False

    def test_empty_files_identical(self, tmp_path):
        """Two empty files are identical."""
        a = tmp_path / "a.txt"
        b = tmp_path / "b.txt"
        a.write_text("")
        b.write_text("")
        assert files_are_identical(a, b) is True


# --- enumerate_import_files ---


class TestEnumerateImportFiles:
    """Tests for the enumerate_import_files function."""

    def test_single_file(self, tmp_path):
        """Single file enumeration."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_text("data")

        entries = enumerate_import_files(
            source_paths=[source / "file.txt"],
            target_dir=Path(),
            repo_root=repo,
        )
        assert len(entries) == 1
        assert entries[0].relative_dest == Path("file.txt")
        assert entries[0].exists_at_dest is False
        assert entries[0].is_identical is False
        assert entries[0].is_dir is False

    def test_directory_recursive(self, tmp_path):
        """Recursive directory enumeration."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        subdir = source / "mydir"
        subdir.mkdir()
        (subdir / "a.txt").write_text("aaa")
        (subdir / "b.txt").write_text("bbb")
        nested = subdir / "sub"
        nested.mkdir()
        (nested / "c.txt").write_text("ccc")

        entries = enumerate_import_files(
            source_paths=[subdir],
            target_dir=Path(),
            repo_root=repo,
        )
        assert len(entries) == 3
        rel_paths = {str(e.relative_dest) for e in entries}
        assert "mydir/a.txt" in rel_paths
        assert "mydir/b.txt" in rel_paths
        assert "mydir/sub/c.txt" in rel_paths

    def test_detects_existing_file(self, tmp_path):
        """Files that already exist at destination are flagged."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_text("new content")
        (repo / "file.txt").write_text("old content")

        entries = enumerate_import_files(
            source_paths=[source / "file.txt"],
            target_dir=Path(),
            repo_root=repo,
        )
        assert len(entries) == 1
        assert entries[0].exists_at_dest is True
        assert entries[0].is_identical is False

    def test_detects_identical_file(self, tmp_path):
        """Identical files are flagged as identical."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_text("same content")
        (repo / "file.txt").write_text("same content")

        entries = enumerate_import_files(
            source_paths=[source / "file.txt"],
            target_dir=Path(),
            repo_root=repo,
        )
        assert len(entries) == 1
        assert entries[0].exists_at_dest is True
        assert entries[0].is_identical is True

    def test_detects_identical_with_line_ending_diff(self, tmp_path):
        """Files differing only in line endings are flagged as identical."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_bytes(b"line1\r\nline2\r\n")
        (repo / "file.txt").write_bytes(b"line1\nline2\n")

        entries = enumerate_import_files(
            source_paths=[source / "file.txt"],
            target_dir=Path(),
            repo_root=repo,
        )
        assert entries[0].exists_at_dest is True
        assert entries[0].is_identical is True

    def test_target_dir_prefix(self, tmp_path):
        """Files are placed under the target directory."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_text("data")

        entries = enumerate_import_files(
            source_paths=[source / "file.txt"],
            target_dir=Path("subdir"),
            repo_root=repo,
        )
        assert entries[0].relative_dest == Path("subdir/file.txt")

    def test_multiple_sources(self, tmp_path):
        """Multiple source files are enumerated."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "a.txt").write_text("aaa")
        (source / "b.txt").write_text("bbb")

        entries = enumerate_import_files(
            source_paths=[source / "a.txt", source / "b.txt"],
            target_dir=Path(),
            repo_root=repo,
        )
        assert len(entries) == 2


# --- copy_import_files ---


class TestCopyImportFiles:
    """Tests for the copy_import_files function."""

    def test_copy_single_file(self, tmp_path):
        """Single file is copied correctly."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_text("hello")

        entries = [
            ImportFileEntry(
                source_path=source / "file.txt",
                relative_dest=Path("file.txt"),
                exists_at_dest=False,
                is_identical=False,
                is_dir=False,
            )
        ]

        success, failures = copy_import_files(entries, repo)
        assert success == 1
        assert failures == []
        assert (repo / "file.txt").read_text() == "hello"

    def test_creates_parent_directories(self, tmp_path):
        """Parent directories are created automatically."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_text("data")

        entries = [
            ImportFileEntry(
                source_path=source / "file.txt",
                relative_dest=Path("deep/nested/dir/file.txt"),
                exists_at_dest=False,
                is_identical=False,
                is_dir=False,
            )
        ]

        success, failures = copy_import_files(entries, repo)
        assert success == 1
        assert (repo / "deep/nested/dir/file.txt").read_text() == "data"

    def test_overwrites_existing_file(self, tmp_path):
        """Existing files are overwritten."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "file.txt").write_text("new")
        (repo / "file.txt").write_text("old")

        entries = [
            ImportFileEntry(
                source_path=source / "file.txt",
                relative_dest=Path("file.txt"),
                exists_at_dest=True,
                is_identical=False,
                is_dir=False,
            )
        ]

        success, failures = copy_import_files(entries, repo)
        assert success == 1
        assert (repo / "file.txt").read_text() == "new"

    def test_skips_directory_entries(self, tmp_path):
        """Directory entries are skipped (only files are copied)."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        entries = [
            ImportFileEntry(
                source_path=source,
                relative_dest=Path("mydir"),
                exists_at_dest=False,
                is_identical=False,
                is_dir=True,
            )
        ]

        success, failures = copy_import_files(entries, repo)
        assert success == 0
        assert failures == []

    def test_progress_callback(self, tmp_path):
        """Progress callback is called for each file."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        for i in range(3):
            (source / f"file{i}.txt").write_text(f"data{i}")

        entries = [
            ImportFileEntry(
                source_path=source / f"file{i}.txt",
                relative_dest=Path(f"file{i}.txt"),
                exists_at_dest=False,
                is_identical=False,
                is_dir=False,
            )
            for i in range(3)
        ]

        progress_calls = []
        copy_import_files(
            entries, repo, progress_callback=lambda c, t: progress_calls.append((c, t))
        )
        assert progress_calls == [(1, 3), (2, 3), (3, 3)]

    def test_reports_failures(self, tmp_path):
        """Failures are reported without stopping the whole operation."""
        source = tmp_path / "source"
        source.mkdir()
        repo = tmp_path / "repo"
        repo.mkdir()

        (source / "good.txt").write_text("good")

        entries = [
            ImportFileEntry(
                source_path=source / "good.txt",
                relative_dest=Path("good.txt"),
                exists_at_dest=False,
                is_identical=False,
                is_dir=False,
            ),
            ImportFileEntry(
                source_path=source / "nonexistent.txt",
                relative_dest=Path("bad.txt"),
                exists_at_dest=False,
                is_identical=False,
                is_dir=False,
            ),
        ]

        success, failures = copy_import_files(entries, repo)
        assert success == 1
        assert len(failures) == 1
        assert failures[0][0] == Path("bad.txt")
