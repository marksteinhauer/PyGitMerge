"""
Tests for GitWrapper merge operations.
"""

from pathlib import Path

import pytest
import pygit2

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.core.exceptions import (
    BranchNotFoundError,
    MergeConflictError,
    GitOperationError,
)
from pygitmerge.models.conflict import (
    MergeState,
    MergeStatus,
    ConflictType,
    MergeResult,
    ConflictContent,
)


def test_merge_fast_forward(mock_repo: Path):
    """Test fast-forward merge (no conflicts)."""
    wrapper = GitWrapper(mock_repo)

    # Create and switch to feature branch
    wrapper.create_branch("feature")
    wrapper.checkout_branch("feature")

    # Make a commit on feature
    test_file = mock_repo / "feature.txt"
    test_file.write_text("feature content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("feature.txt")
    index.write()
    tree = index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add feature",
        tree,
        [repo.head.target],
    )

    # Switch back to main
    wrapper.checkout_branch("main")

    # Merge feature (should be fast-forward)
    result = wrapper.merge("feature")

    assert result.success is True
    assert result.has_conflicts is False
    assert result.is_fast_forward is True
    assert len(result.conflicts) == 0


def test_merge_with_conflicts(mock_repo: Path):
    """Test merge with conflicts."""
    wrapper = GitWrapper(mock_repo)

    # Create file on main
    test_file = mock_repo / "conflict.txt"
    test_file.write_text("main content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on main",
        tree,
        [repo.head.target],
    )

    # Create feature branch from previous commit
    wrapper.create_branch("feature", "HEAD~1")
    wrapper.checkout_branch("feature")

    # Modify same file on feature
    test_file.write_text("feature content")
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on feature",
        tree,
        [repo.head.target],
    )

    # Switch back to main
    wrapper.checkout_branch("main")

    # Merge feature (should have conflicts)
    result = wrapper.merge("feature")

    assert result.success is False
    assert result.has_conflicts is True
    assert len(result.conflicts) > 0
    assert result.conflicts[0].file_path == Path("conflict.txt")


def test_merge_nonexistent_branch(mock_repo: Path):
    """Test merge with non-existent branch."""
    wrapper = GitWrapper(mock_repo)

    with pytest.raises(BranchNotFoundError):
        wrapper.merge("nonexistent")


def test_is_merge_in_progress_false(mock_repo: Path):
    """Test is_merge_in_progress when no merge is happening."""
    wrapper = GitWrapper(mock_repo)

    assert wrapper.is_merge_in_progress() is False


def test_is_merge_in_progress_true(mock_repo: Path):
    """Test is_merge_in_progress when merge has conflicts."""
    wrapper = GitWrapper(mock_repo)

    # Create a conflicting merge (similar to test_merge_with_conflicts)
    test_file = mock_repo / "conflict.txt"
    test_file.write_text("main content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on main",
        tree,
        [repo.head.target],
    )

    wrapper.create_branch("feature", "HEAD~1")
    wrapper.checkout_branch("feature")

    test_file.write_text("feature content")
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on feature",
        tree,
        [repo.head.target],
    )

    wrapper.checkout_branch("main")
    wrapper.merge("feature")

    # Now merge should be in progress
    assert wrapper.is_merge_in_progress() is True


def test_get_merge_state_idle(mock_repo: Path):
    """Test get_merge_state when no merge is happening."""
    wrapper = GitWrapper(mock_repo)

    state = wrapper.get_merge_state()

    assert state.status == MergeStatus.IDLE
    assert state.source_branch is None
    assert state.target_branch is None
    assert len(state.conflicts) == 0


def test_get_merge_state_during_merge(mock_repo: Path):
    """Test get_merge_state during conflicted merge."""
    wrapper = GitWrapper(mock_repo)

    # Create a conflicting merge
    test_file = mock_repo / "conflict.txt"
    test_file.write_text("main content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    sig = repo.default_signature
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on main",
        tree,
        [repo.head.target],
    )

    wrapper.create_branch("feature", "HEAD~1")
    wrapper.checkout_branch("feature")

    test_file.write_text("feature content")
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on feature",
        tree,
        [repo.head.target],
    )

    wrapper.checkout_branch("main")
    wrapper.merge("feature")

    state = wrapper.get_merge_state()

    assert state.status == MergeStatus.MERGING
    assert state.source_branch == "feature"
    assert state.target_branch == "main"
    assert len(state.conflicts) > 0


def test_abort_merge(mock_repo: Path):
    """Test aborting a merge."""
    wrapper = GitWrapper(mock_repo)

    # Create a conflicting merge
    test_file = mock_repo / "conflict.txt"
    test_file.write_text("main content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on main",
        tree,
        [repo.head.target],
    )

    original_head = str(repo.head.target)

    wrapper.create_branch("feature", "HEAD~1")
    wrapper.checkout_branch("feature")

    test_file.write_text("feature content")
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on feature",
        tree,
        [repo.head.target],
    )

    wrapper.checkout_branch("main")
    wrapper.merge("feature")

    # Verify merge is in progress
    assert wrapper.is_merge_in_progress() is True

    # Abort merge
    wrapper.abort_merge()

    # Merge should no longer be in progress
    assert wrapper.is_merge_in_progress() is False

    # HEAD should be back to original
    assert str(repo.head.target) == original_head


def test_get_conflict_content(mock_repo: Path):
    """Test getting conflict content from a file."""
    wrapper = GitWrapper(mock_repo)

    # Create a conflicting merge
    test_file = mock_repo / "conflict.txt"
    test_file.write_text("main content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on main",
        tree,
        [repo.head.target],
    )

    wrapper.create_branch("feature", "HEAD~1")
    wrapper.checkout_branch("feature")

    test_file.write_text("feature content")
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on feature",
        tree,
        [repo.head.target],
    )

    wrapper.checkout_branch("main")
    wrapper.merge("feature")

    # Get conflict content
    content = wrapper.get_conflict_content(Path("conflict.txt"))

    # Base content may be None if no common ancestor
    assert content.ours_content == "main content"
    assert content.theirs_content == "feature content"
    assert "<<<<<<" in content.conflicted_content


def test_resolve_conflict(mock_repo: Path):
    """Test resolving a conflict."""
    wrapper = GitWrapper(mock_repo)

    # Create a conflicting merge
    test_file = mock_repo / "conflict.txt"
    test_file.write_text("main content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on main",
        tree,
        [repo.head.target],
    )

    wrapper.create_branch("feature", "HEAD~1")
    wrapper.checkout_branch("feature")

    test_file.write_text("feature content")
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on feature",
        tree,
        [repo.head.target],
    )

    wrapper.checkout_branch("main")
    wrapper.merge("feature")

    # Resolve conflict
    resolved_content = "resolved content"
    wrapper.resolve_conflict(Path("conflict.txt"), resolved_content)

    # File should have resolved content
    assert test_file.read_text() == resolved_content

    # File should be staged
    index = repo.index
    index.read()
    assert "conflict.txt" in [e.path for e in index]


def test_stage_resolved_file(mock_repo: Path):
    """Test staging a resolved file."""
    wrapper = GitWrapper(mock_repo)

    # Create a simple file
    test_file = mock_repo / "test.txt"
    test_file.write_text("content")

    # Stage it
    wrapper.stage_resolved_file(Path("test.txt"))

    # Check it's in index
    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.read()
    assert "test.txt" in [e.path for e in index]


def test_complete_merge(mock_repo: Path):
    """Test completing a merge after resolving conflicts."""
    wrapper = GitWrapper(mock_repo)

    # Create a conflicting merge
    test_file = mock_repo / "conflict.txt"
    test_file.write_text("main content")

    repo = pygit2.Repository(str(mock_repo))
    index = repo.index
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on main",
        tree,
        [repo.head.target],
    )

    wrapper.create_branch("feature", "HEAD~1")
    wrapper.checkout_branch("feature")

    test_file.write_text("feature content")
    index.add("conflict.txt")
    index.write()
    tree = index.write_tree()

    repo.create_commit(
        "HEAD",
        sig,
        sig,
        "Add conflict.txt on feature",
        tree,
        [repo.head.target],
    )

    wrapper.checkout_branch("main")
    wrapper.merge("feature")

    # Resolve and stage
    wrapper.resolve_conflict(Path("conflict.txt"), "resolved content")

    # Complete merge
    commit_sha = wrapper.complete_merge("Merge feature into main")

    assert commit_sha is not None
    assert len(commit_sha) == 40  # Full SHA
    assert wrapper.is_merge_in_progress() is False
