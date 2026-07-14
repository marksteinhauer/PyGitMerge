"""
Workflow 20: Remote Branch Operations

Tests comprehensive branch operations with real GitHub repository:
- Creating and pushing branches
- Fetching and checking out remote branches
- Deleting branches (local and remote)
- Branch tracking and upstream configuration
- Multi-branch workflows
- Tags with remote

NOTE: These tests are skipped by default. To run them:
1. For SSH: Ensure SSH keys are configured (~/.ssh/id_rsa + GitHub)
2. For HTTPS: Set GITHUB_TOKEN environment variable
3. Run with: pytest -m remote

The remote repository must be accessible and writable.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from tests.e2e.framework import REMOTE_URL, Developer, GitInspector
from tests.e2e.scenarios.test_w19_real_remote_integration import (
    ensure_repository_initialized,
    has_ssh_access,
)

# Mark all tests in this module as remote
pytestmark = pytest.mark.remote


@pytest.fixture(scope="module", autouse=True)
def cleanup_remote_repository_w20():
    """
    Cleanup runs AFTER all W20 tests in this module.

    Deletes ALL remote branches using gh CLI to ensure clean state
    for next test run.
    """
    yield

    if not has_ssh_access():
        return

    import shutil
    import tempfile
    import time

    # Create temporary directory for cleanup
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir) / "cleanup"

        try:
            # Clone the repository
            subprocess.run(
                ["git", "clone", REMOTE_URL, str(temp_path)],
                capture_output=True,
                check=True,
                timeout=30,
            )

            inspector = GitInspector(temp_path)

            # Delete all test files
            for item in temp_path.iterdir():
                if item.name != ".git":
                    if item.is_dir():
                        shutil.rmtree(item)
                    else:
                        item.unlink()

            # Commit and push deletion
            inspector._git("add", "-A")
            try:
                inspector._git("commit", "-m", "test: Clean up all files")
                inspector._git("push")
            except subprocess.CalledProcessError:
                pass  # No changes

            # Fetch all remote branches
            inspector._git("fetch", "--all")
            remote_branches = inspector.get_all_remote_branches()

            # Delete ALL branches directly
            branches_to_delete = []
            for branch in remote_branches:
                if branch.startswith("origin/") and not branch.endswith("/HEAD"):
                    branch_name = branch.replace("origin/", "")
                    branches_to_delete.append(branch_name)

            # Delete all branches
            if branches_to_delete:
                for branch_name in branches_to_delete:
                    try:
                        subprocess.run(
                            [
                                "git",
                                "-C",
                                str(temp_path),
                                "push",
                                "origin",
                                "--delete",
                                branch_name,
                            ],
                            capture_output=True,
                        )
                        time.sleep(0.1)  # Rate limiting
                    except Exception:
                        pass  # Branch might be protected or default

        except Exception:
            pass  # Cleanup is best-effort


@pytest.mark.order(20)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w20_create_and_push_branch(toni: Developer):
    """W20: Create local branch and push to remote."""

    repo_path = toni.clone_remote(REMOTE_URL, "branch-create")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Create feature branch
    inspector._git("checkout", "-b", "feature/test-branch")

    # Make some changes
    (repo_path / "feature.txt").write_text("Feature work\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "feat: Add feature")

    # Push to remote with upstream tracking
    inspector._git("push", "-u", "origin", "feature/test-branch")

    # Verify branch exists on remote
    assert inspector.remote_branch_exists("feature/test-branch", "origin")

    # Verify upstream is set
    upstream = inspector._git("rev-parse", "--abbrev-ref", "feature/test-branch@{upstream}")
    assert upstream == "origin/feature/test-branch"


@pytest.mark.order(20)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w20_fetch_remote_branch(toni: Developer, peter: Developer):
    """W20: One developer creates branch, other fetches and checks out."""

    # Toni creates and pushes branch
    toni_repo = toni.clone_remote(REMOTE_URL, "branch-toni")
    ensure_repository_initialized(toni_repo, REMOTE_URL)
    toni_inspector = GitInspector(toni_repo)

    toni_inspector._git("checkout", "-b", "feature/shared")
    (toni_repo / "shared.txt").write_text("Shared work\n")
    toni_inspector._git("add", ".")
    toni_inspector._git("commit", "-m", "feat: Shared feature")
    toni_inspector._git("push", "-u", "origin", "feature/shared")

    # Peter fetches and checks out
    peter_repo = peter.clone_remote(REMOTE_URL, "branch-peter")
    peter_inspector = GitInspector(peter_repo)

    peter_inspector._git("fetch")
    peter_inspector._git("checkout", "feature/shared")

    # Verify Peter has the file
    assert (peter_repo / "shared.txt").exists()
    assert peter_inspector.get_current_branch() == "feature/shared"

    # Verify upstream tracking
    upstream = peter_inspector._git("rev-parse", "--abbrev-ref", "@{upstream}")
    assert upstream == "origin/feature/shared"


@pytest.mark.order(20)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w20_delete_remote_branch(toni: Developer):
    """W20: Delete branch from remote repository."""

    repo_path = toni.clone_remote(REMOTE_URL, "branch-delete")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Create and push temporary branch
    inspector._git("checkout", "-b", "temp/to-delete")
    (repo_path / "temp.txt").write_text("Temporary\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "temp: Temporary work")
    inspector._git("push", "-u", "origin", "temp/to-delete")

    # Verify branch exists
    assert inspector.remote_branch_exists("temp/to-delete", "origin")

    # Delete remote branch
    inspector._git("push", "origin", "--delete", "temp/to-delete")

    # Fetch to update remote tracking
    inspector._git("fetch", "--prune")

    # Verify branch is gone from remote
    assert not inspector.remote_branch_exists("temp/to-delete", "origin")

    # But local branch still exists
    assert inspector.branch_exists("temp/to-delete")

    # Delete local branch too (checkout to main or master first)
    try:
        inspector._git("checkout", "main")
    except subprocess.CalledProcessError:
        # main might not exist, try master or create main
        try:
            inspector._git("checkout", "master")
        except subprocess.CalledProcessError:
            # Neither exists, we're on temp/to-delete, can't delete current branch
            # Create a new branch to switch to
            inspector._git("checkout", "-b", "main")

    inspector._git("branch", "-D", "temp/to-delete")  # Force delete (not merged)
    assert not inspector.branch_exists("temp/to-delete")


@pytest.mark.order(20)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w20_multiple_branches_workflow(toni: Developer):
    """W20: Work with multiple feature branches simultaneously."""

    repo_path = toni.clone_remote(REMOTE_URL, "multi-branch")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Create and push multiple branches
    branches = ["feature/ui", "feature/backend", "bugfix/critical"]

    for branch in branches:
        inspector._git("checkout", "-b", branch)
        file_name = branch.replace("/", "_") + ".txt"
        (repo_path / file_name).write_text(f"Work on {branch}\n")
        inspector._git("add", ".")
        inspector._git("commit", "-m", f"feat: Work on {branch}")
        inspector._git("push", "-u", "origin", branch)

    # Verify all branches exist on remote
    for branch in branches:
        assert inspector.remote_branch_exists(branch, "origin")

    # Switch between branches
    inspector._git("checkout", "feature/ui")
    assert inspector.get_current_branch() == "feature/ui"

    inspector._git("checkout", "bugfix/critical")
    assert inspector.get_current_branch() == "bugfix/critical"

    # List all branches (local and remote)
    all_branches = inspector.get_all_local_branches()
    assert len(all_branches) >= 4  # main + 3 feature branches

    remote_branches = inspector.get_all_remote_branches()
    assert len(remote_branches) >= 3  # 3 pushed branches


@pytest.mark.order(20)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w20_branch_ahead_behind(toni: Developer, peter: Developer):
    """W20: Track ahead/behind status of branches."""

    import time

    timestamp = int(time.time())

    # Toni and Peter both work on same branch
    toni_repo = toni.clone_remote(REMOTE_URL, "ahead-toni")
    peter_repo = peter.clone_remote(REMOTE_URL, "ahead-peter")

    ensure_repository_initialized(toni_repo, REMOTE_URL)

    toni_inspector = GitInspector(toni_repo)
    peter_inspector = GitInspector(peter_repo)

    # Both create same branch
    branch_name = f"feature/tracking_{timestamp}"

    toni_inspector._git("checkout", "-b", branch_name)
    (toni_repo / "toni_work.txt").write_text("Toni's initial work\n")
    toni_inspector._git("add", ".")
    toni_inspector._git("commit", "-m", "feat: Toni's initial work")
    toni_inspector._git("push", "-u", "origin", branch_name)

    # Peter fetches and checks out
    peter_inspector._git("fetch")
    peter_inspector._git("checkout", branch_name)

    # Both are in sync
    ahead, behind = peter_inspector.get_ahead_behind(branch_name)
    assert ahead == 0 and behind == 0, "Should be in sync"

    # Peter makes local commit (not pushed yet)
    (peter_repo / "peter_work.txt").write_text("Peter's work\n")
    peter_inspector._git("add", ".")
    peter_inspector._git("commit", "-m", "feat: Peter's work")

    # Peter is now 1 ahead
    ahead, behind = peter_inspector.get_ahead_behind(branch_name)
    assert ahead == 1 and behind == 0, "Should be 1 ahead"

    # Toni makes another commit and pushes
    (toni_repo / "toni_work2.txt").write_text("More work\n")
    toni_inspector._git("add", ".")
    toni_inspector._git("commit", "-m", "feat: More work")
    toni_inspector._git("push")

    # Peter fetches
    peter_inspector._git("fetch")

    # Peter is now 1 ahead, 1 behind
    ahead, behind = peter_inspector.get_ahead_behind(branch_name)
    assert ahead == 1 and behind == 1, "Should be 1 ahead, 1 behind"


@pytest.mark.order(20)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w20_tags_remote(toni: Developer):
    """W20: Create, push, and fetch tags."""

    repo_path = toni.clone_remote(REMOTE_URL, "tags-test")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Clean up any existing tags from previous runs (local and remote)
    for tag in ["v1.0.0", "v1.1.0"]:
        try:
            inspector._git("tag", "-d", tag)
        except subprocess.CalledProcessError:
            pass  # Tag doesn't exist locally, that's fine
        try:
            inspector._git("push", "origin", "--delete", tag)
        except subprocess.CalledProcessError:
            pass  # Tag doesn't exist on remote, that's fine

    # Make a commit to tag
    (repo_path / "release.txt").write_text("Release version\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "feat: Release version")

    # Create lightweight tag
    inspector._git("tag", "v1.0.0")

    # Create annotated tag
    inspector._git("tag", "-a", "v1.1.0", "-m", "Release v1.1.0")

    # Verify tags exist locally
    assert inspector.tag_exists("v1.0.0")
    assert inspector.tag_exists("v1.1.0")

    # Push tags to remote
    inspector._git("push", "--tags")

    # Clone fresh to verify tags are on remote
    fresh_repo = toni.work_dir / "tags-verify"
    subprocess.run(["git", "clone", REMOTE_URL, str(fresh_repo)], capture_output=True, check=True)

    fresh_inspector = GitInspector(fresh_repo)

    # Tags should be fetched automatically
    assert fresh_inspector.tag_exists("v1.0.0")
    assert fresh_inspector.tag_exists("v1.1.0")

    # Clean up: Delete tags from remote
    inspector._git("push", "origin", "--delete", "v1.0.0")
    inspector._git("push", "origin", "--delete", "v1.1.0")
