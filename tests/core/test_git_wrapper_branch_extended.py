"""Tests for GitWrapper extended branch operations."""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.core.exceptions import BranchNotFoundError, GitOperationError


class TestBranchRename:
    """Test branch rename operations."""

    def test_rename_branch(self, mock_repo: Path):
        """Test renaming a branch."""
        git_wrapper = GitWrapper(mock_repo)

        # Create a branch to rename
        git_wrapper.create_branch("old-name")

        # Rename it
        git_wrapper.rename_branch("old-name", "new-name")

        # Verify
        branches = git_wrapper.list_branches()
        branch_names = [b.name for b in branches]
        assert "new-name" in branch_names
        assert "old-name" not in branch_names

    def test_rename_nonexistent_branch_fails(self, mock_repo: Path):
        """Test that renaming nonexistent branch fails."""
        git_wrapper = GitWrapper(mock_repo)

        with pytest.raises(BranchNotFoundError):
            git_wrapper.rename_branch("nonexistent", "new-name")

    def test_rename_to_existing_branch_fails(self, mock_repo: Path):
        """Test that renaming to existing branch name fails."""
        git_wrapper = GitWrapper(mock_repo)

        # Create two branches
        git_wrapper.create_branch("branch-a")
        git_wrapper.create_branch("branch-b")

        # Try to rename branch-a to branch-b
        from pygitmerge.core.exceptions import BranchAlreadyExistsError

        with pytest.raises(BranchAlreadyExistsError):
            git_wrapper.rename_branch("branch-a", "branch-b")


class TestBranchComparison:
    """Test branch comparison operations."""

    def test_compare_identical_branches(self, mock_repo: Path):
        """Test comparing identical branches."""
        git_wrapper = GitWrapper(mock_repo)

        # Create a branch at current HEAD
        git_wrapper.create_branch("feature")

        # Compare - should be identical
        comparison = git_wrapper.compare_branches("main", "feature")

        assert comparison.base_branch == "main"
        assert comparison.compare_branch == "feature"
        assert comparison.ahead == 0
        assert comparison.behind == 0
        assert comparison.is_identical

    def test_compare_branch_ahead(self, mock_repo: Path):
        """Test comparing when feature is ahead of base."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        # Add commits to feature
        (mock_repo / "feature1.txt").write_text("feature 1")
        git_wrapper.stage_file(Path("feature1.txt"))
        git_wrapper.create_commit("Feature commit 1")

        (mock_repo / "feature2.txt").write_text("feature 2")
        git_wrapper.stage_file(Path("feature2.txt"))
        git_wrapper.create_commit("Feature commit 2")

        # Compare
        comparison = git_wrapper.compare_branches("main", "feature")

        assert comparison.ahead == 2
        assert comparison.behind == 0
        assert len(comparison.commits_ahead) == 2
        assert not comparison.is_identical

    def test_compare_branch_behind(self, mock_repo: Path):
        """Test comparing when feature is behind base."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch at current HEAD
        git_wrapper.create_branch("feature")

        # Add commits to main
        (mock_repo / "main1.txt").write_text("main 1")
        git_wrapper.stage_file(Path("main1.txt"))
        git_wrapper.create_commit("Master commit 1")

        # Compare
        comparison = git_wrapper.compare_branches("main", "feature")

        assert comparison.ahead == 0
        assert comparison.behind == 1
        assert len(comparison.commits_behind) == 1
        assert comparison.can_fast_forward

    def test_compare_diverged_branches(self, mock_repo: Path):
        """Test comparing diverged branches."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch
        git_wrapper.create_branch("feature")

        # Add commit to main
        (mock_repo / "main1.txt").write_text("main 1")
        git_wrapper.stage_file(Path("main1.txt"))
        git_wrapper.create_commit("Master commit")

        # Switch to feature and add commit
        git_wrapper.checkout_branch("feature")
        (mock_repo / "feature1.txt").write_text("feature 1")
        git_wrapper.stage_file(Path("feature1.txt"))
        git_wrapper.create_commit("Feature commit")

        # Compare
        comparison = git_wrapper.compare_branches("main", "feature")

        assert comparison.ahead == 1
        assert comparison.behind == 1
        assert not comparison.is_identical
        assert not comparison.can_fast_forward

    def test_compare_nonexistent_branch_fails(self, mock_repo: Path):
        """Test that comparing nonexistent branch fails."""
        git_wrapper = GitWrapper(mock_repo)

        with pytest.raises(BranchNotFoundError):
            git_wrapper.compare_branches("main", "nonexistent")

    def test_comparison_summary(self, mock_repo: Path):
        """Test BranchComparison summary property."""
        git_wrapper = GitWrapper(mock_repo)

        # Create identical branches
        git_wrapper.create_branch("feature")
        comparison = git_wrapper.compare_branches("main", "feature")
        assert comparison.summary == "Branches are identical"


class TestCherryPick:
    """Test cherry-pick operations."""

    def test_cherry_pick_success(self, mock_repo: Path):
        """Test successful cherry-pick."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch with a commit
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Feature commit")

        # Get the commit SHA
        commits = git_wrapper.list_commits()
        feature_commit_sha = commits[0].sha

        # Switch back to main and cherry-pick
        git_wrapper.checkout_branch("main")
        result = git_wrapper.cherry_pick(feature_commit_sha)

        assert result.success
        assert result.commit_sha == feature_commit_sha
        assert result.new_commit_sha is not None
        assert not result.has_conflicts
        assert (mock_repo / "feature.txt").exists()

    def test_is_commit_reachable_from_head(self, mock_repo: Path):
        """Test checking if commit is reachable from HEAD."""
        git_wrapper = GitWrapper(mock_repo)

        # Get initial commit SHA
        initial_commits = git_wrapper.list_commits()
        initial_sha = initial_commits[0].sha

        # Create feature branch with a new commit
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")
        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Feature commit")

        # Get feature commit SHA
        feature_commits = git_wrapper.list_commits()
        feature_sha = feature_commits[0].sha

        # From feature branch, initial commit is reachable
        assert git_wrapper.is_commit_reachable_from_head(initial_sha) is True

        # From feature branch, feature commit is reachable (it's HEAD)
        assert git_wrapper.is_commit_reachable_from_head(feature_sha) is True

        # Switch to main - feature commit should NOT be reachable
        git_wrapper.checkout_branch("main")
        assert git_wrapper.is_commit_reachable_from_head(feature_sha) is False

        # But initial commit is still reachable from main
        assert git_wrapper.is_commit_reachable_from_head(initial_sha) is True

    def test_cherry_pick_nonexistent_commit_fails(self, mock_repo: Path):
        """Test cherry-pick with nonexistent commit fails."""
        git_wrapper = GitWrapper(mock_repo)

        with pytest.raises(GitOperationError):
            git_wrapper.cherry_pick("0" * 40)

    def test_cherry_pick_with_conflict(self, mock_repo: Path):
        """Test cherry-pick that causes a conflict."""
        git_wrapper = GitWrapper(mock_repo)

        # Create conflicting file on main
        (mock_repo / "conflict.txt").write_text("main content")
        git_wrapper.stage_file(Path("conflict.txt"))
        git_wrapper.create_commit("Master adds conflict.txt")

        # Create feature branch from before this commit
        git_wrapper.create_branch("feature", "HEAD~1")
        git_wrapper.checkout_branch("feature")

        # Create same file with different content
        (mock_repo / "conflict.txt").write_text("feature content")
        git_wrapper.stage_file(Path("conflict.txt"))
        git_wrapper.create_commit("Feature adds conflict.txt")

        # Get feature commit SHA
        commits = git_wrapper.list_commits()
        feature_commit_sha = commits[0].sha

        # Switch to main and try cherry-pick
        git_wrapper.checkout_branch("main")
        result = git_wrapper.cherry_pick(feature_commit_sha)

        assert not result.success
        assert result.has_conflicts
        assert len(result.conflicted_files) > 0
        assert "conflict.txt" in result.conflicted_files

    def test_cherry_pick_abort(self, mock_repo: Path):
        """Test aborting a cherry-pick."""
        git_wrapper = GitWrapper(mock_repo)

        # Setup conflicting cherry-pick
        (mock_repo / "conflict.txt").write_text("main content")
        git_wrapper.stage_file(Path("conflict.txt"))
        git_wrapper.create_commit("Master adds conflict.txt")

        git_wrapper.create_branch("feature", "HEAD~1")
        git_wrapper.checkout_branch("feature")

        (mock_repo / "conflict.txt").write_text("feature content")
        git_wrapper.stage_file(Path("conflict.txt"))
        git_wrapper.create_commit("Feature adds conflict.txt")

        feature_commit_sha = git_wrapper.list_commits()[0].sha

        git_wrapper.checkout_branch("main")
        result = git_wrapper.cherry_pick(feature_commit_sha)

        # Verify cherry-pick in progress
        assert result.has_conflicts
        assert git_wrapper.is_cherry_pick_in_progress()

        # Abort
        git_wrapper.cherry_pick_abort()

        # Verify aborted
        assert not git_wrapper.is_cherry_pick_in_progress()
        # File should have main content
        assert (mock_repo / "conflict.txt").read_text() == "main content"

    def test_is_cherry_pick_in_progress(self, mock_repo: Path):
        """Test checking if cherry-pick is in progress."""
        git_wrapper = GitWrapper(mock_repo)

        # Initially not in progress
        assert not git_wrapper.is_cherry_pick_in_progress()


class TestBranchGraph:
    """Test branch graph operations."""

    def test_get_branch_graph_basic(self, mock_repo: Path):
        """Test getting branch graph data."""
        git_wrapper = GitWrapper(mock_repo)

        graph = git_wrapper.get_branch_graph()

        assert len(graph) > 0
        first_commit = graph[0]
        assert first_commit.sha
        assert first_commit.short_sha == first_commit.sha[:7]
        assert first_commit.author_name
        assert first_commit.timestamp

    def test_get_branch_graph_with_branches(self, mock_repo: Path):
        """Test branch graph shows branch labels."""
        git_wrapper = GitWrapper(mock_repo)

        # Create a branch at HEAD
        git_wrapper.create_branch("feature")

        graph = git_wrapper.get_branch_graph()

        # Find HEAD commit
        head_commit = next((c for c in graph if c.is_head), None)
        assert head_commit is not None
        # Should have both main and feature pointing to it
        assert len(head_commit.branches) >= 1

    def test_get_branch_graph_max_commits(self, mock_repo: Path):
        """Test branch graph respects max_commits."""
        git_wrapper = GitWrapper(mock_repo)

        # Add several commits
        for i in range(5):
            (mock_repo / f"file{i}.txt").write_text(f"content {i}")
            git_wrapper.stage_file(Path(f"file{i}.txt"))
            git_wrapper.create_commit(f"Commit {i}")

        # Get limited graph
        graph = git_wrapper.get_branch_graph(max_commits=3)
        assert len(graph) == 3

    def test_get_branch_graph_merge_commit(self, mock_repo: Path):
        """Test branch graph identifies merge commits."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        (mock_repo / "feature.txt").write_text("feature")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Feature commit")

        # Go back to main and add a commit there too (to force a true merge)
        git_wrapper.checkout_branch("main")
        (mock_repo / "main_file.txt").write_text("main content")
        git_wrapper.stage_file(Path("main_file.txt"))
        git_wrapper.create_commit("Main commit")

        # Now merge feature - this will create a real merge commit
        git_wrapper.merge("feature")

        # Get graph
        graph = git_wrapper.get_branch_graph()

        # HEAD should be a merge commit
        head_commit = graph[0]
        assert head_commit.is_merge
        assert len(head_commit.parents) == 2


class TestBranchModels:
    """Test branch-related model properties."""

    def test_branch_comparison_is_identical(self):
        """Test BranchComparison.is_identical property."""
        from pygitmerge.models.repository import BranchComparison

        identical = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=0,
            behind=0,
        )
        assert identical.is_identical

        not_identical = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=1,
            behind=0,
        )
        assert not not_identical.is_identical

    def test_branch_comparison_can_fast_forward(self):
        """Test BranchComparison.can_fast_forward property."""
        from pygitmerge.models.repository import BranchComparison

        can_ff = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=0,
            behind=2,
        )
        assert can_ff.can_fast_forward

        cannot_ff = BranchComparison(
            base_branch="main",
            compare_branch="feature",
            ahead=1,
            behind=2,
        )
        assert not cannot_ff.can_fast_forward

    def test_cherry_pick_result_summary(self):
        """Test CherryPickResult.summary property."""
        from pygitmerge.models.repository import CherryPickResult

        success = CherryPickResult(
            success=True,
            commit_sha="abc1234567890",
        )
        assert "abc1234" in success.summary

        with_conflicts = CherryPickResult(
            success=False,
            commit_sha="abc1234567890",
            has_conflicts=True,
            conflicted_files=["file1.txt", "file2.txt"],
        )
        assert "2 file" in with_conflicts.summary

    def test_graph_commit_properties(self):
        """Test GraphCommit model."""
        from datetime import datetime
        from pygitmerge.models.repository import GraphCommit

        commit = GraphCommit(
            sha="abc1234567890" * 3 + "1234",
            short_sha="abc1234",
            message_short="Test commit",
            author_name="Test User",
            author_email="test@example.com",
            timestamp=datetime.now(),
            parents=["def5678" * 5 + "5678"],
            is_merge=False,
            is_head=True,
            column=0,
        )

        assert commit.short_sha == "abc1234"
        assert commit.is_head
        assert not commit.is_merge


class TestCherryPickDuplicateDetection:
    """Test cherry-pick duplicate detection."""

    def test_is_commit_already_applied_after_cherry_pick(self, mock_repo: Path):
        """Test that is_commit_already_applied detects cherry-picked commits."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch with a commit
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Feature commit")

        # Get the feature commit SHA
        feature_commits = git_wrapper.list_commits("feature", limit=1)
        feature_sha = feature_commits[0].sha

        # Switch back to main
        git_wrapper.checkout_branch("main")

        # Before cherry-pick, commit should not be detected as applied
        assert not git_wrapper.is_commit_already_applied(feature_sha)

        # Cherry-pick the commit
        git_wrapper.cherry_pick(feature_sha)

        # Now it should be detected (same message, same patch, different SHA)
        assert git_wrapper.is_commit_already_applied(feature_sha)

    def test_is_commit_already_applied_with_different_content(self, mock_repo: Path):
        """Test that is_commit_already_applied returns False for different content."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch with a commit
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Feature commit")

        # Get the feature commit SHA
        feature_commits = git_wrapper.list_commits("feature", limit=1)
        feature_sha = feature_commits[0].sha

        # Switch back to main and create a different commit with same message
        git_wrapper.checkout_branch("main")

        (mock_repo / "other.txt").write_text("different content")
        git_wrapper.stage_file(Path("other.txt"))
        git_wrapper.create_commit("Feature commit")  # Same message, different changes

        # Should NOT be detected as applied (different patch content)
        assert not git_wrapper.is_commit_already_applied(feature_sha)

    def test_is_commit_already_applied_with_different_message(self, mock_repo: Path):
        """Test that is_commit_already_applied returns False for different message."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch with a commit
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Feature commit")

        # Get the feature commit SHA
        feature_commits = git_wrapper.list_commits("feature", limit=1)
        feature_sha = feature_commits[0].sha

        # Switch back to main and create commit with same file but different message
        git_wrapper.checkout_branch("main")

        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Different message")

        # Should NOT be detected as applied (different message)
        assert not git_wrapper.is_commit_already_applied(feature_sha)

    def test_is_commit_reachable_from_head_after_cherry_pick(self, mock_repo: Path):
        """Test that is_commit_reachable_from_head returns False for cherry-picked commits.

        NOTE: We need to add a commit on main BEFORE cherry-picking to ensure
        the cherry-picked commit gets a different SHA. Otherwise, if main hasn't
        diverged from the branch point, the cherry-pick would create a commit with
        the same SHA as the original (same tree, same parent, same message).
        """
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch with a commit
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        git_wrapper.create_commit("Feature commit")

        feature_commits = git_wrapper.list_commits("feature", limit=1)
        feature_sha = feature_commits[0].sha

        # Switch back to main and ADD a commit to diverge the history
        git_wrapper.checkout_branch("main")

        (mock_repo / "main-change.txt").write_text("main branch change")
        git_wrapper.stage_file(Path("main-change.txt"))
        git_wrapper.create_commit("Main branch commit")

        # Now cherry-pick - this will create a commit with different SHA
        # because the parent is different
        result = git_wrapper.cherry_pick(feature_sha)

        # The original SHA should NOT be reachable (it's a different commit)
        assert not git_wrapper.is_commit_reachable_from_head(feature_sha)

        # But is_commit_already_applied should return True
        assert git_wrapper.is_commit_already_applied(feature_sha)

        # Also verify the new commit SHA is different from the original
        assert result.new_commit_sha != feature_sha


class TestBranchesContainingCommit:
    """Test getting branches that contain a specific commit."""

    def test_get_branches_containing_commit_single_branch(self, mock_repo: Path):
        """Test getting branches for a commit on a single branch."""
        git_wrapper = GitWrapper(mock_repo)

        # Get latest commit on main
        commits = git_wrapper.list_commits("main", limit=1)
        commit_sha = commits[0].sha

        # Check which branches contain this commit
        branches = git_wrapper.get_branches_containing_commit(commit_sha)

        # Should contain at least main
        assert "main" in branches

    def test_get_branches_containing_commit_multiple_branches(self, mock_repo: Path):
        """Test getting branches for a commit that exists on multiple branches."""
        git_wrapper = GitWrapper(mock_repo)

        # Get initial commit (should be on main)
        commits = git_wrapper.list_commits("main", limit=100)
        initial_commit = commits[-1]  # Oldest commit

        # Create a new branch from initial commit
        git_wrapper.create_branch("feature", start_point=initial_commit.sha)

        # Check which branches contain the initial commit
        branches = git_wrapper.get_branches_containing_commit(initial_commit.sha)

        # Should contain both main and feature
        assert "main" in branches
        assert "feature" in branches

    def test_get_branches_containing_commit_only_on_feature_branch(self, mock_repo: Path):
        """Test getting branches for a commit that only exists on a feature branch."""
        git_wrapper = GitWrapper(mock_repo)

        # Create feature branch
        git_wrapper.create_branch("feature")
        git_wrapper.checkout_branch("feature")

        # Add commit to feature branch
        (mock_repo / "feature.txt").write_text("feature content")
        git_wrapper.stage_file(Path("feature.txt"))
        feature_commit_sha = git_wrapper.create_commit("Feature commit")

        # Check which branches contain this commit
        branches = git_wrapper.get_branches_containing_commit(feature_commit_sha)

        # Should only be on feature
        assert "feature" in branches
        assert "main" not in branches

    def test_get_branches_containing_commit_nonexistent_commit(self, mock_repo: Path):
        """Test getting branches for a nonexistent commit returns empty list."""
        git_wrapper = GitWrapper(mock_repo)

        # Use a fake SHA
        fake_sha = "0" * 40

        # Should return empty list (not raise error)
        branches = git_wrapper.get_branches_containing_commit(fake_sha)
        assert branches == []

    def test_get_branches_containing_commit_include_remote(self, mock_repo: Path):
        """Test getting branches including remote branches."""
        git_wrapper = GitWrapper(mock_repo)

        # Get latest commit
        commits = git_wrapper.list_commits("main", limit=1)
        commit_sha = commits[0].sha

        # Get branches including remote (if any)
        # Note: mock_repo may not have remotes, so this just tests the parameter works
        branches = git_wrapper.get_branches_containing_commit(commit_sha, include_remote=True)

        # Should still contain main
        assert "main" in branches
