"""
Unit tests for GitTagManager.

Tests local tag operations. Remote tag operations (push, fetch, delete_from_remote)
are skipped as they require a remote repository.
"""

from pathlib import Path

import pytest

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.core.git_wrapper import GitWrapper


class TestCreateTag:
    """Test tag creation."""

    def test_create_lightweight_tag(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        tag = gw.create_tag("v1.0.0", annotated=False)
        assert tag.name == "v1.0.0"
        assert not tag.is_annotated

    def test_create_annotated_tag(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        tag = gw.create_tag("v1.0.0", message="Release 1.0.0")
        assert tag.name == "v1.0.0"
        assert tag.is_annotated
        assert tag.message == "Release 1.0.0"

    def test_create_tag_at_specific_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        (mock_repo / "file.txt").write_text("content")
        gw.stage_file(Path("file.txt"))
        gw.create_commit("Second commit")

        commits = gw.list_commits(limit=10)
        first_sha = commits[-1].sha

        tag = gw.create_tag("v0.1", target=first_sha, annotated=False)
        assert tag.sha == first_sha

    def test_create_duplicate_tag_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_tag("v1.0.0", annotated=False)
        with pytest.raises(GitOperationError, match="already exists"):
            gw.create_tag("v1.0.0", annotated=False)


class TestDeleteTag:
    """Test tag deletion."""

    def test_delete_tag(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_tag("v1.0.0", annotated=False)

        tags = gw.list_tags(include_remote=False)
        assert any(t.name == "v1.0.0" for t in tags)

        gw.delete_tag("v1.0.0")

        tags = gw.list_tags(include_remote=False)
        assert not any(t.name == "v1.0.0" for t in tags)

    def test_delete_nonexistent_tag_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError, match="not found"):
            gw.delete_tag("nonexistent")


class TestListTags:
    """Test tag listing."""

    def test_list_tags_empty(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        tags = gw.list_tags(include_remote=False)
        assert tags == []

    def test_list_tags_local(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_tag("v1.0.0", annotated=False)
        gw.create_tag("v2.0.0", annotated=False)

        tags = gw.list_tags(include_remote=False)
        names = [t.name for t in tags]
        assert "v1.0.0" in names
        assert "v2.0.0" in names

    def test_list_tags_sorted_alphabetically(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_tag("v1.0", annotated=False)
        gw.create_tag("v2.0", annotated=False)
        gw.create_tag("v1.5", annotated=False)

        tags = gw.list_tags(include_remote=False)
        names = [t.name for t in tags]
        # Reverse alphabetical: v2.0, v1.5, v1.0
        assert names == sorted(names, reverse=True)

    def test_list_tags_sort_by_date_returns_all(self, mock_repo: Path):
        """sort_by_date=True returns all tags."""
        gw = GitWrapper(mock_repo)
        gw.create_tag("v1.0", annotated=False)
        gw.create_tag("v2.0", annotated=False)

        tags = gw.list_tags(sort_by_date=True, include_remote=False)
        names = [t.name for t in tags]
        assert "v1.0" in names
        assert "v2.0" in names


class TestTagCache:
    """Test tag caching."""

    def test_cache_is_used(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_tag("v1.0", annotated=False)

        # First call populates cache
        tags1 = gw.list_tags(include_remote=False)
        # Second call should use cache
        tags2 = gw.list_tags(include_remote=False)
        assert len(tags1) == len(tags2)

    def test_invalidate_cache(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_tag("v1.0", annotated=False)
        gw.list_tags(include_remote=False)

        gw._tag_manager.invalidate_cache()
        assert gw._tag_manager._tags_cache is None
