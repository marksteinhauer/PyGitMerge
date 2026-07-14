"""Tests for upstream rebase (force-push) detection."""

from pathlib import Path

import pygit2
import pytest

from pygitmerge.core.git_wrapper import GitWrapper


def _create_commit(repo: pygit2.Repository, message: str, filename: str = None) -> str:
    """Helper to create a commit in a repository."""
    if filename is None:
        filename = f"file_{message.replace(' ', '_')}.txt"

    # Create/modify file
    file_path = Path(repo.workdir) / filename
    file_path.write_text(f"Content for: {message}\n")

    # Stage and commit
    repo.index.add(filename)
    repo.index.write()
    tree = repo.index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    parents = [repo.head.target] if not repo.head_is_unborn else []

    oid = repo.create_commit("HEAD", sig, sig, message, tree, parents)
    return str(oid)


def _force_push_to_bare(repo: pygit2.Repository, remote_path: Path, branch: str = "main"):
    """Force push a branch to a bare repo using git CLI."""
    import subprocess

    result = subprocess.run(
        ["git", "push", "--force", str(remote_path), f"{branch}:{branch}"],
        cwd=repo.workdir,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Force push failed: {result.stderr}")


@pytest.fixture
def force_push_scenario(tmp_path):
    """
    Set up a force-push scenario:
    1. Create "remote" bare repo
    2. Create local repo, push initial commits
    3. Create "colleague" clone
    4. Colleague rebases and force-pushes
    5. Local repo fetches (now diverged due to force-push)
    """
    # 1. Create bare "remote"
    remote_path = tmp_path / "remote.git"
    remote_repo = pygit2.init_repository(str(remote_path), bare=True)

    # Set default branch to main
    remote_repo.set_head("refs/heads/main")

    # 2. Create local repo
    local_path = tmp_path / "local"
    local_path.mkdir()
    local_repo = pygit2.init_repository(str(local_path), initial_head="main")

    # Configure user
    config = local_repo.config
    config["user.name"] = "Local User"
    config["user.email"] = "local@example.com"
    config["init.defaultBranch"] = "main"

    # Add remote
    local_repo.remotes.create("origin", str(remote_path))

    # Create initial commits
    (local_path / "README.md").write_text("# Test\n")
    local_repo.index.add("README.md")
    local_repo.index.write()
    tree = local_repo.index.write_tree()
    sig = pygit2.Signature("Local User", "local@example.com")
    initial_oid = local_repo.create_commit("HEAD", sig, sig, "Initial commit", tree, [])

    # Add more commits
    _create_commit(local_repo, "Second commit")
    _create_commit(local_repo, "Third commit")

    # Push to remote (this creates main branch on remote)
    local_repo.remotes["origin"].push(["refs/heads/main:refs/heads/main"])

    # Fetch to get remote refs
    local_repo.remotes["origin"].fetch()

    # Set up tracking
    local_branch = local_repo.branches.get("main")
    local_branch.upstream = local_repo.references.get("refs/remotes/origin/main")

    # 3. Create "colleague" repo (manual clone to ensure main branch)
    colleague_path = tmp_path / "colleague"
    colleague_path.mkdir()
    colleague_repo = pygit2.init_repository(str(colleague_path), initial_head="main")

    # Configure colleague
    config = colleague_repo.config
    config["user.name"] = "Colleague"
    config["user.email"] = "colleague@example.com"
    config["init.defaultBranch"] = "main"

    # Add remote and fetch
    colleague_repo.remotes.create("origin", str(remote_path))
    colleague_repo.remotes["origin"].fetch()

    # Create local main branch from origin/main
    remote_main = colleague_repo.references.get("refs/remotes/origin/main")
    colleague_repo.create_branch("main", colleague_repo.get(remote_main.target))

    # Checkout main
    colleague_repo.checkout(colleague_repo.branches.get("main"))

    # Set tracking
    colleague_branch = colleague_repo.branches.get("main")
    colleague_branch.upstream = remote_main

    return {
        "local_path": local_path,
        "local_repo": local_repo,
        "remote_path": remote_path,
        "colleague_path": colleague_path,
        "colleague_repo": colleague_repo,
    }


class TestUpstreamRebaseDetection:
    """Tests for detect_upstream_rebase() method."""

    def test_no_divergence_returns_none(self, mock_repo: Path):
        """When branches are in sync, should return None."""
        git_wrapper = GitWrapper(mock_repo)

        result = git_wrapper.detect_upstream_rebase()

        assert result is None

    def test_no_upstream_returns_none(self, tmp_path: Path):
        """When branch has no upstream, should return None."""
        repo_path = tmp_path / "repo"
        repo_path.mkdir()
        repo = pygit2.init_repository(str(repo_path))

        # Configure and create initial commit
        config = repo.config
        config["user.name"] = "Test User"
        config["user.email"] = "test@example.com"

        (repo_path / "README.md").write_text("# Test\n")
        repo.index.add("README.md")
        repo.index.write()
        tree = repo.index.write_tree()
        sig = pygit2.Signature("Test User", "test@example.com")
        repo.create_commit("HEAD", sig, sig, "Initial", tree, [])

        git_wrapper = GitWrapper(repo_path)
        result = git_wrapper.detect_upstream_rebase()

        assert result is None

    def test_normal_divergence_returns_none(self, force_push_scenario):
        """Normal divergence (both sides have commits) without force-push returns None."""
        local_repo = force_push_scenario["local_repo"]
        colleague_repo = force_push_scenario["colleague_repo"]
        remote_path = force_push_scenario["remote_path"]

        # Local makes a new commit
        _create_commit(local_repo, "Local new commit")

        # Colleague makes a different commit (no rebase, just divergence)
        _create_commit(colleague_repo, "Colleague new commit")
        colleague_repo.remotes["origin"].push(["refs/heads/main:refs/heads/main"])

        # Local fetches
        local_repo.remotes["origin"].fetch()

        git_wrapper = GitWrapper(force_push_scenario["local_path"])
        result = git_wrapper.detect_upstream_rebase()

        # Normal divergence - both sides have commits based on same ancestor
        # This should NOT be detected as force-push
        assert result is None

    def test_force_push_detected(self, force_push_scenario):
        """Force-push (rebase) should be detected."""
        local_repo = force_push_scenario["local_repo"]
        colleague_repo = force_push_scenario["colleague_repo"]
        local_path = force_push_scenario["local_path"]
        remote_path = force_push_scenario["remote_path"]

        # Local makes a new commit
        _create_commit(local_repo, "Local work that will be orphaned")

        # Colleague does a rebase (rewrite commits)
        # Simulate this by resetting to initial commit and creating new commits
        initial_commit = list(
            colleague_repo.walk(colleague_repo.head.target, pygit2.GIT_SORT_REVERSE)
        )[0]

        colleague_repo.reset(initial_commit.id, pygit2.GIT_RESET_HARD)

        # Create new commits with different content (simulating rebase)
        _create_commit(colleague_repo, "Rebased: Second commit")
        _create_commit(colleague_repo, "Rebased: Third commit")
        _create_commit(colleague_repo, "New commit from colleague")

        # Force push by updating bare repo refs directly
        _force_push_to_bare(colleague_repo, remote_path, "main")

        # Local fetches
        local_repo.remotes["origin"].fetch()

        # Now detect
        git_wrapper = GitWrapper(local_path)
        result = git_wrapper.detect_upstream_rebase()

        # Should detect force-push
        assert result is not None
        assert result.is_force_push is True
        assert result.local_branch == "main"
        assert "origin/main" in result.remote_branch
        assert result.has_local_work is True
        assert result.local_commits_ahead >= 1

    def test_force_push_detected_even_without_new_local_commits(self, force_push_scenario):
        """Force-push should be detected even if user hasn't made new commits.

        The user's local branch still has the OLD commits that are now orphaned.
        This is important to detect so the user can reset to the new remote state.
        """
        local_repo = force_push_scenario["local_repo"]
        colleague_repo = force_push_scenario["colleague_repo"]
        local_path = force_push_scenario["local_path"]
        remote_path = force_push_scenario["remote_path"]

        # DON'T make new local commits - just stay at pushed state
        # But local still has original Second and Third commits

        # Colleague does a rebase
        initial_commit = list(
            colleague_repo.walk(colleague_repo.head.target, pygit2.GIT_SORT_REVERSE)
        )[0]

        colleague_repo.reset(initial_commit.id, pygit2.GIT_RESET_HARD)
        _create_commit(colleague_repo, "Rebased: Second commit")
        _create_commit(colleague_repo, "Rebased: Third commit")

        # Force push by updating bare repo refs directly
        _force_push_to_bare(colleague_repo, remote_path, "main")

        # Local fetches
        local_repo.remotes["origin"].fetch()

        git_wrapper = GitWrapper(local_path)
        result = git_wrapper.detect_upstream_rebase()

        # Should detect force-push - local commits are now orphaned
        assert result is not None
        assert result.is_force_push is True
        # Local still has the old commits (Second, Third) that are orphaned
        assert result.local_commits_ahead == 2
        # has_local_work is True because local HAS commits that differ from remote
        assert result.has_local_work is True

    def test_rebase_info_contains_commit_details(self, force_push_scenario):
        """UpstreamRebaseInfo should contain commit details for display."""
        local_repo = force_push_scenario["local_repo"]
        colleague_repo = force_push_scenario["colleague_repo"]
        local_path = force_push_scenario["local_path"]
        remote_path = force_push_scenario["remote_path"]

        # Local makes commits
        _create_commit(local_repo, "Important local fix")
        _create_commit(local_repo, "Another local change")

        # Colleague rebases and force-pushes
        initial_commit = list(
            colleague_repo.walk(colleague_repo.head.target, pygit2.GIT_SORT_REVERSE)
        )[0]

        colleague_repo.reset(initial_commit.id, pygit2.GIT_RESET_HARD)
        _create_commit(colleague_repo, "Rebased commit A")
        _create_commit(colleague_repo, "Rebased commit B")

        # Force push by updating bare repo refs directly
        _force_push_to_bare(colleague_repo, remote_path, "main")

        # Local fetches
        local_repo.remotes["origin"].fetch()

        git_wrapper = GitWrapper(local_path)
        result = git_wrapper.detect_upstream_rebase()

        assert result is not None
        assert len(result.orphaned_commits) >= 1
        assert len(result.new_remote_commits) >= 1

        # Check commit structure
        if result.orphaned_commits:
            commit = result.orphaned_commits[0]
            assert "sha" in commit
            assert "message_short" in commit

    def test_severity_critical_with_local_work(self, force_push_scenario):
        """Severity should be 'critical' when local work would be lost."""
        local_repo = force_push_scenario["local_repo"]
        colleague_repo = force_push_scenario["colleague_repo"]
        local_path = force_push_scenario["local_path"]
        remote_path = force_push_scenario["remote_path"]

        # Local makes commits
        _create_commit(local_repo, "Local work")

        # Colleague rebases and force-pushes
        initial_commit = list(
            colleague_repo.walk(colleague_repo.head.target, pygit2.GIT_SORT_REVERSE)
        )[0]

        colleague_repo.reset(initial_commit.id, pygit2.GIT_RESET_HARD)
        _create_commit(colleague_repo, "Rebased")

        # Force push by updating bare repo refs directly
        _force_push_to_bare(colleague_repo, remote_path, "main")
        local_repo.remotes["origin"].fetch()

        git_wrapper = GitWrapper(local_path)
        result = git_wrapper.detect_upstream_rebase()

        assert result is not None
        assert result.severity == "critical"
        assert result.has_local_work is True
