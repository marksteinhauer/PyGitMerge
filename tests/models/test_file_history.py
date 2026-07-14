"""Tests for file history data models."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from pygitmerge.models.file_history import (
    CommitType,
    FileHistoryEntry,
    FileHistoryFilters,
)


# Tests for CommitType


def test_commit_type_from_message_conventional_commits():
    """Test commit type classification from conventional commit messages."""
    assert CommitType.from_message("feat: Add new feature") == CommitType.FEATURE
    assert CommitType.from_message("feature: Add login") == CommitType.FEATURE
    assert CommitType.from_message("fix: Fix critical bug") == CommitType.BUGFIX
    assert CommitType.from_message("bugfix: Resolve issue") == CommitType.BUGFIX
    assert CommitType.from_message("refactor: Restructure code") == CommitType.REFACTOR
    assert CommitType.from_message("docs: Update README") == CommitType.DOCS
    assert CommitType.from_message("style: Fix formatting") == CommitType.STYLE
    assert CommitType.from_message("test: Add unit tests") == CommitType.TEST
    assert CommitType.from_message("tests: Add coverage") == CommitType.TEST
    assert CommitType.from_message("chore: Update dependencies") == CommitType.CHORE
    assert CommitType.from_message("build: Update build script") == CommitType.CHORE
    assert CommitType.from_message("ci: Fix CI pipeline") == CommitType.CHORE
    assert CommitType.from_message("revert: Revert previous commit") == CommitType.REVERT


def test_commit_type_from_message_keywords():
    """Test commit type classification from message keywords."""
    assert CommitType.from_message("Add user authentication") == CommitType.FEATURE
    assert CommitType.from_message("Implement login page") == CommitType.FEATURE
    assert CommitType.from_message("Create new component") == CommitType.FEATURE
    assert CommitType.from_message("Fix typo in README") == CommitType.BUGFIX
    assert CommitType.from_message("Bug fix for login") == CommitType.BUGFIX
    assert CommitType.from_message("Patch security issue") == CommitType.BUGFIX
    assert CommitType.from_message("Initial commit") == CommitType.INITIAL
    assert CommitType.from_message("First commit") == CommitType.INITIAL
    assert CommitType.from_message("Update documentation") == CommitType.DOCS
    assert CommitType.from_message("Format code properly") == CommitType.STYLE


def test_commit_type_from_message_merge():
    """Test that merge commits are always classified as MERGE."""
    assert CommitType.from_message("Merge branch 'feature'", is_merge=True) == CommitType.MERGE
    assert CommitType.from_message("feat: Add feature", is_merge=True) == CommitType.MERGE


def test_commit_type_from_message_other():
    """Test that unrecognized messages return OTHER."""
    assert CommitType.from_message("Random commit message") == CommitType.OTHER
    assert CommitType.from_message("WIP") == CommitType.OTHER
    assert CommitType.from_message("...") == CommitType.OTHER


def test_commit_type_icon():
    """Test that each commit type has an icon."""
    assert CommitType.FEATURE.icon == "✨"
    assert CommitType.BUGFIX.icon == "🐛"
    assert CommitType.REFACTOR.icon == "♻️"
    assert CommitType.DOCS.icon == "📝"
    assert CommitType.STYLE.icon == "💄"
    assert CommitType.TEST.icon == "✅"
    assert CommitType.CHORE.icon == "🔧"
    assert CommitType.MERGE.icon == "🔀"
    assert CommitType.REVERT.icon == "⏪"
    assert CommitType.INITIAL.icon == "🎉"
    assert CommitType.OTHER.icon == "📦"


def test_commit_type_display_name():
    """Test display name formatting."""
    assert CommitType.FEATURE.display_name == "Feature"
    assert CommitType.BUGFIX.display_name == "Bugfix"
    assert CommitType.OTHER.display_name == "Other"


# Tests for FileHistoryEntry


def test_file_history_entry_basic():
    """Test basic FileHistoryEntry creation."""
    now = datetime.now(timezone.utc)
    entry = FileHistoryEntry(
        sha="abc123" * 7,  # 40 chars
        short_sha="abc123",
        message="feat: Add feature\n\nDetailed description",
        message_short="feat: Add feature",
        author="John Doe",
        author_email="john@example.com",
        date=now,
        file_path=Path("src/main.py"),
        lines_added=10,
        lines_deleted=5,
        commit_type=CommitType.FEATURE,
    )

    assert entry.sha.startswith("abc123")
    assert entry.short_sha == "abc123"
    assert entry.author == "John Doe"
    assert entry.file_path == Path("src/main.py")
    assert entry.lines_added == 10
    assert entry.lines_deleted == 5
    assert entry.commit_type == CommitType.FEATURE


def test_file_history_entry_was_renamed():
    """Test rename detection."""
    entry_normal = FileHistoryEntry(
        sha="a" * 40,
        short_sha="aaaaaaa",
        message="Update file",
        message_short="Update file",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )
    assert not entry_normal.was_renamed

    entry_renamed = FileHistoryEntry(
        sha="b" * 40,
        short_sha="bbbbbbb",
        message="Rename file",
        message_short="Rename file",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("new_name.txt"),
        old_file_path=Path("old_name.txt"),
        commit_type=CommitType.OTHER,
    )
    assert entry_renamed.was_renamed


def test_file_history_entry_lines_changed():
    """Test total lines changed calculation."""
    entry = FileHistoryEntry(
        sha="c" * 40,
        short_sha="ccccccc",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        lines_added=15,
        lines_deleted=8,
        commit_type=CommitType.OTHER,
    )
    assert entry.lines_changed == 23


def test_file_history_entry_date_formatted():
    """Test date formatting."""
    date = datetime(2024, 2, 5, 14, 30, 0, tzinfo=timezone.utc)
    entry = FileHistoryEntry(
        sha="d" * 40,
        short_sha="ddddddd",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=date,
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )
    assert entry.date_formatted == "2024-02-05 14:30"


def test_file_history_entry_relative_date():
    """Test relative date formatting."""
    now = datetime.now(timezone.utc)

    # Just now
    entry_now = FileHistoryEntry(
        sha="e" * 40,
        short_sha="eeeeeee",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=now,
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )
    assert entry_now.relative_date == "just now"

    # Hours ago
    entry_hours = FileHistoryEntry(
        sha="f" * 40,
        short_sha="fffffff",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=now - timedelta(hours=3),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )
    assert "hour" in entry_hours.relative_date

    # Days ago
    entry_days = FileHistoryEntry(
        sha="1" * 40,
        short_sha="1111111",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=now - timedelta(days=5),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )
    assert "day" in entry_days.relative_date


def test_file_history_entry_rename_info():
    """Test rename info string."""
    entry_normal = FileHistoryEntry(
        sha="g" * 40,
        short_sha="ggggggg",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )
    assert entry_normal.rename_info == ""

    entry_renamed = FileHistoryEntry(
        sha="h" * 40,
        short_sha="hhhhhhh",
        message="Rename",
        message_short="Rename",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("new.txt"),
        old_file_path=Path("old.txt"),
        commit_type=CommitType.OTHER,
    )
    assert "old.txt" in entry_renamed.rename_info
    assert "new.txt" in entry_renamed.rename_info
    assert "→" in entry_renamed.rename_info


def test_file_history_entry_immutable():
    """Test that FileHistoryEntry is frozen (immutable)."""
    entry = FileHistoryEntry(
        sha="i" * 40,
        short_sha="iiiiiii",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )

    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        entry.author = "New Author"


# Tests for FileHistoryFilters


def test_file_history_filters_default():
    """Test default filter values."""
    filters = FileHistoryFilters()
    assert filters.since is None
    assert filters.until is None
    assert filters.author is None
    assert filters.message_filter is None
    assert filters.commit_types is None
    assert filters.follow_renames is True
    assert filters.limit == 100


def test_file_history_filters_custom():
    """Test custom filter values."""
    now = datetime.now(timezone.utc)
    filters = FileHistoryFilters(
        since=now - timedelta(days=30),
        until=now,
        author="John",
        message_filter="bug",
        commit_types=[CommitType.BUGFIX, CommitType.FEATURE],
        follow_renames=False,
        limit=50,
    )

    assert filters.since is not None
    assert filters.until is not None
    assert filters.author == "John"
    assert filters.message_filter == "bug"
    assert len(filters.commit_types) == 2
    assert filters.follow_renames is False
    assert filters.limit == 50


def test_file_history_filters_is_active():
    """Test is_active property."""
    # No filters active
    filters_empty = FileHistoryFilters()
    assert not filters_empty.is_active

    # One filter active
    filters_author = FileHistoryFilters(author="John")
    assert filters_author.is_active

    # Multiple filters active
    filters_multiple = FileHistoryFilters(
        author="John",
        message_filter="fix",
        commit_types=[CommitType.BUGFIX],
    )
    assert filters_multiple.is_active


def test_file_history_filters_active_filter_count():
    """Test active filter counting."""
    # No filters
    assert FileHistoryFilters().active_filter_count == 0

    # One filter
    assert FileHistoryFilters(author="John").active_filter_count == 1

    # Multiple filters
    now = datetime.now(timezone.utc)
    filters = FileHistoryFilters(
        since=now - timedelta(days=30),
        until=now,
        author="John",
        message_filter="bug",
        commit_types=[CommitType.BUGFIX],
    )
    assert filters.active_filter_count == 5


def test_file_history_filters_clear():
    """Test clearing all filters."""
    now = datetime.now(timezone.utc)
    filters = FileHistoryFilters(
        since=now - timedelta(days=30),
        until=now,
        author="John",
        message_filter="bug",
        commit_types=[CommitType.BUGFIX],
        follow_renames=False,
        limit=50,
    )

    # Clear filters
    cleared = filters.clear()

    assert cleared.since is None
    assert cleared.until is None
    assert cleared.author is None
    assert cleared.message_filter is None
    assert cleared.commit_types is None
    # follow_renames and limit should be preserved
    assert cleared.follow_renames is False
    assert cleared.limit == 50


def test_file_history_entry_branches_empty():
    """Test FileHistoryEntry with empty branches list (default)."""
    entry = FileHistoryEntry(
        sha="j" * 40,
        short_sha="jjjjjjj",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
    )

    assert entry.branches == []
    assert entry.branches_display == ""


def test_file_history_entry_branches_single():
    """Test FileHistoryEntry with single branch."""
    entry = FileHistoryEntry(
        sha="k" * 40,
        short_sha="kkkkkkk",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
        branches=["main"],
    )

    assert entry.branches == ["main"]
    assert entry.branches_display == "main"


def test_file_history_entry_branches_multiple():
    """Test FileHistoryEntry with multiple branches."""
    entry = FileHistoryEntry(
        sha="l" * 40,
        short_sha="lllllll",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
        branches=["main", "develop", "feature/login"],
    )

    assert entry.branches == ["main", "develop", "feature/login"]
    assert entry.branches_display == "main, develop, feature/login"


def test_file_history_entry_branches_display_limit():
    """Test branches_display truncates after 3 branches."""
    entry = FileHistoryEntry(
        sha="m" * 40,
        short_sha="mmmmmmm",
        message="Update",
        message_short="Update",
        author="Author",
        author_email="author@example.com",
        date=datetime.now(timezone.utc),
        file_path=Path("file.txt"),
        commit_type=CommitType.OTHER,
        branches=["main", "develop", "feature/a", "feature/b", "feature/c"],
    )

    assert len(entry.branches) == 5
    # Should show first 3 + indicator for remaining
    assert "main" in entry.branches_display
    assert "develop" in entry.branches_display
    assert "feature/a" in entry.branches_display
    assert "... (+2)" in entry.branches_display
    assert "feature/b" not in entry.branches_display
    assert "feature/c" not in entry.branches_display
