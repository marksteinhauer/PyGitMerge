"""
Unit tests for GitBranchManager.

Tests methods that are NOT already covered by test_git_wrapper_branch_extended.py.
Already tested there: create_branch, checkout_branch, list_branches, rename_branch,
compare_branches, get_branches_containing_commit.
"""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.exceptions import (
    BranchAlreadyExistsError,
    BranchNotFoundError,
    GitOperationError,
)
from pygitmerge.core.git_wrapper import GitWrapper


class TestHeadState:
    """Test HEAD state queries."""

    def test_is_head_detached_false(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw.is_head_detached()

    def test_is_head_detached_true(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        gw.checkout_commit(commits[0].sha)
        assert gw.is_head_detached()

    def test_is_head_unborn_false(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw.is_head_unborn()

    def test_is_head_unborn_true(self, temp_dir: Path):
        """An empty repo with no commits has an unborn HEAD."""
        repo_path = temp_dir / "empty_repo"
        repo_path.mkdir()
        pygit2.init_repository(str(repo_path), bare=False)
        gw = GitWrapper(repo_path)
        assert gw.is_head_unborn()

    def test_get_head_sha(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        sha = gw.get_head_sha()
        assert sha is not None
        assert len(sha) == 40

    def test_get_head_sha_matches_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        assert gw.get_head_sha() == commits[0].sha

    def test_get_current_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert gw.get_current_branch() == "main"

    def test_get_current_branch_after_checkout(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        assert gw.get_current_branch() == "feature"

    def test_get_current_branch_detached(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        gw.checkout_commit(commits[0].sha)
        assert gw.get_current_branch() is None

    def test_get_current_branch_unborn(self, temp_dir: Path):
        repo_path = temp_dir / "empty_repo"
        repo_path.mkdir()
        pygit2.init_repository(str(repo_path), bare=False)
        gw = GitWrapper(repo_path)
        assert gw.get_current_branch() is None


class TestGetHead:
    """Test get_head() returning full Branch object."""

    def test_get_head_returns_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        head = gw.get_head()
        assert head is not None
        assert head.name == "main"
        assert head.is_head is True
        assert head.is_remote is False
        assert head.commit is not None

    def test_get_head_detached_returns_none(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        gw.checkout_commit(commits[0].sha)
        assert gw.get_head() is None

    def test_get_head_unborn_returns_none(self, temp_dir: Path):
        repo_path = temp_dir / "empty_repo"
        repo_path.mkdir()
        pygit2.init_repository(str(repo_path), bare=False)
        gw = GitWrapper(repo_path)
        assert gw.get_head() is None


class TestDeleteBranch:
    """Test branch deletion."""

    def test_delete_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("to-delete")

        # Verify it exists
        names = [b.name for b in gw.list_branches()]
        assert "to-delete" in names

        gw.delete_branch("to-delete")

        # Verify it's gone
        names = [b.name for b in gw.list_branches()]
        assert "to-delete" not in names

    def test_delete_nonexistent_branch_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(BranchNotFoundError):
            gw.delete_branch("nonexistent")

    def test_delete_branch_force(self, mock_repo: Path):
        """Force delete works for unmerged branch."""
        gw = GitWrapper(mock_repo)
        gw.create_branch("unmerged")
        gw.checkout_branch("unmerged")

        # Make a commit on unmerged branch
        (mock_repo / "unmerged.txt").write_text("content")
        gw.stage_file(Path("unmerged.txt"))
        gw.create_commit("Unmerged commit")

        gw.checkout_branch("main")
        gw.delete_branch("unmerged", force=True)

        names = [b.name for b in gw.list_branches()]
        assert "unmerged" not in names


class TestCheckoutCommit:
    """Test commit checkout (detached HEAD)."""

    def test_checkout_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Make a second commit
        (mock_repo / "file2.txt").write_text("content")
        gw.stage_file(Path("file2.txt"))
        gw.create_commit("Second commit")

        # Get first commit SHA
        commits = gw.list_commits(limit=10)
        first_sha = commits[-1].sha

        gw.checkout_commit(first_sha)
        assert gw.is_head_detached()
        assert gw.get_head_sha() == first_sha

    def test_checkout_commit_short_sha(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        short_sha = commits[0].sha[:7]

        gw.checkout_commit(short_sha)
        assert gw.is_head_detached()

    def test_checkout_nonexistent_commit_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError):
            gw.checkout_commit("0" * 40)


class TestInitializeEmptyRepository:
    """Test empty repository initialization."""

    def test_initialize_empty_repo(self, temp_dir: Path):
        repo_path = temp_dir / "empty_repo"
        repo_path.mkdir()
        pygit2.init_repository(str(repo_path), bare=False)
        gw = GitWrapper(repo_path)

        assert gw.is_head_unborn()
        gw.initialize_empty_repository("main")
        # HEAD should still be unborn (no commits yet), but now points to refs/heads/main
        assert gw.is_head_unborn()

    def test_initialize_does_nothing_if_not_empty(self, mock_repo: Path):
        """Calling on a non-empty repo is a no-op."""
        gw = GitWrapper(mock_repo)
        # Should not raise
        gw.initialize_empty_repository("main")
        assert gw.get_current_branch() == "main"


class TestHasRemoteBranch:
    """Test remote branch existence check."""

    def test_has_remote_branch_no_remotes(self, mock_repo: Path):
        """Without remotes, has_remote_branch returns False."""
        gw = GitWrapper(mock_repo)
        assert not gw.has_remote_branch("main")

    def test_has_remote_branch_nonexistent(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        assert not gw.has_remote_branch("nonexistent-branch")


class TestBranchTrackingInfo:
    """Test get_branch_tracking_info()."""

    def test_tracking_info_local_only(self, mock_repo: Path):
        """Local branch without upstream returns no upstream."""
        gw = GitWrapper(mock_repo)
        info = gw.get_branch_tracking_info("main")
        assert info is not None
        assert info["upstream"] is None
        assert info["ahead"] == 0
        assert info["behind"] == 0
        assert info["remote_exists"] is False
        assert info["can_publish"] is True

    def test_tracking_info_nonexistent_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        info = gw.get_branch_tracking_info("nonexistent")
        assert info is None

    def test_tracking_info_new_branch(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        info = gw.get_branch_tracking_info("feature")
        assert info is not None
        assert info["upstream"] is None
        assert info["can_publish"] is True


class TestUpstream:
    """Test set_upstream and unset_upstream."""

    def test_set_upstream_nonexistent_branch_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(BranchNotFoundError):
            gw.set_upstream("nonexistent", "origin/main")

    def test_set_upstream_nonexistent_remote_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError):
            gw.set_upstream("main", "origin/main")

    def test_unset_upstream_nonexistent_branch_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        with pytest.raises(BranchNotFoundError):
            gw.unset_upstream("nonexistent")

    def test_unset_upstream_no_upstream_raises(self, mock_repo: Path):
        """Unsetting upstream on branch without upstream raises."""
        gw = GitWrapper(mock_repo)
        with pytest.raises(GitOperationError):
            gw.unset_upstream("main")


class TestGetCheckoutConflictingFiles:
    """Test get_checkout_conflicting_files() (internal BranchManager method)."""

    def test_no_conflicts_clean_workdir(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        conflicts = gw._branch_manager.get_checkout_conflicting_files("feature")
        assert conflicts == []

    def test_detects_conflicting_files(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Create feature branch with different content
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "README.md").write_text("Feature version\n")
        gw.stage_file(Path("README.md"))
        gw.create_commit("Feature changes README")

        # Go back to main and modify the same file
        gw.checkout_branch("main")
        (mock_repo / "README.md").write_text("Modified on main\n")

        # Check conflicts
        conflicts = gw._branch_manager.get_checkout_conflicting_files("feature")
        assert "README.md" in conflicts

    def test_no_conflicts_different_files(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Create feature branch with a new file
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("feature content\n")
        gw.stage_file(Path("feature.txt"))
        gw.create_commit("Add feature file")

        # Go back to main and modify a different file
        gw.checkout_branch("main")
        (mock_repo / "other.txt").write_text("other content\n")

        # No conflicts because the modified file doesn't exist in either branch tree
        conflicts = gw._branch_manager.get_checkout_conflicting_files("feature")
        assert "other.txt" not in conflicts

    def test_nonexistent_branch_returns_empty(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        conflicts = gw._branch_manager.get_checkout_conflicting_files("nonexistent")
        assert conflicts == []


class TestListBranches:
    """Test list_branches edge cases not covered in other tests."""

    def test_list_branches_default_only_local(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        branches = gw.list_branches()
        names = [b.name for b in branches]
        assert "main" in names
        assert "feature" in names
        assert all(not b.is_remote for b in branches)

    def test_list_branches_marks_current(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        branches = gw.list_branches()
        current = [b for b in branches if b.is_head]
        assert len(current) == 1
        assert current[0].name == "main"

    def test_list_branches_after_checkout(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        branches = gw.list_branches()
        current = [b for b in branches if b.is_head]
        assert len(current) == 1
        assert current[0].name == "feature"

    def test_list_branches_detached_head_no_current(self, mock_repo: Path):
        """In detached HEAD state, no branch is marked as current."""
        gw = GitWrapper(mock_repo)
        commits = gw.list_commits(limit=1)
        gw.checkout_commit(commits[0].sha)
        branches = gw.list_branches()
        current = [b for b in branches if b.is_head]
        assert len(current) == 0


class TestCreateBranch:
    """Test create_branch edge cases."""

    def test_create_branch_from_specific_commit(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Add a second commit
        (mock_repo / "file2.txt").write_text("content")
        gw.stage_file(Path("file2.txt"))
        gw.create_commit("Second commit")

        # Create branch from first commit
        commits = gw.list_commits(limit=10)
        first_sha = commits[-1].sha

        branch = gw.create_branch("from-first", start_point=first_sha)
        assert branch.name == "from-first"

        # Verify it points to the first commit
        gw.checkout_branch("from-first")
        assert gw.get_head_sha() == first_sha

    def test_create_duplicate_branch_raises(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)
        gw.create_branch("feature")
        with pytest.raises(BranchAlreadyExistsError):
            gw.create_branch("feature")
