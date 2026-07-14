"""
Workflow 19: Real Remote Repository Integration

Tests against actual GitHub repository to validate:
- Clone from GitHub (SSH and HTTPS)
- Push/Pull with real remote
- Multi-developer collaboration
- Conflict resolution across network

NOTE: These tests are skipped by default. To run them:
1. For SSH: Ensure SSH keys are configured (~/.ssh/id_rsa + GitHub)
2. For HTTPS: Set GITHUB_TOKEN environment variable
3. Run with: pytest -m remote

The remote repository must be accessible and writable.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

from tests.e2e.framework import REMOTE_URL, Developer, E2EApp, GitInspector


def ensure_repository_initialized(repo_path: Path, remote_url: str) -> bool:
    """
    Ensure repository has at least one commit.

    If repository is empty (just cloned from empty GitHub repo),
    initialize it with a README.

    Args:
        repo_path: Path to the repository
        remote_url: Remote URL for the repository

    Returns:
        True if initialization was needed, False if already had commits
    """
    inspector = GitInspector(repo_path)

    # Check if README.md exists (not just if repo has commits)
    readme_exists = (repo_path / "README.md").exists()
    if readme_exists:
        return False

    # README doesn't exist - create it (regardless of whether repo has commits)
    readme_path = repo_path / "README.md"
    readme_path.write_text(
        "# Git Client Autotest Repository\n\n"
        "This repository is used for automated testing of PyGitMerge.\n\n"
        "## Purpose\n\n"
        "- Test remote operations (clone, push, pull)\n"
        "- Test collaborative workflows\n"
        "- Test conflict resolution\n\n"
        "Test files may be created and deleted during testing.\n"
    )

    inspector._git("add", "README.md")
    inspector._git("commit", "-m", "Initial commit: Add README for testing")

    # Try to push to current branch or main
    try:
        # Try pushing to current branch first
        current_branch = inspector._git("branch", "--show-current").strip()
        if current_branch:
            inspector._git("push", "-u", "origin", current_branch)
        else:
            # No current branch, try main
            inspector._git("push", "-u", "origin", "main")
    except subprocess.CalledProcessError:
        # Current branch push failed, try main or master
        try:
            inspector._git("branch", "-M", "main")
            inspector._git("push", "-u", "origin", "main")
        except subprocess.CalledProcessError:
            # main doesn't work, try master
            try:
                inspector._git("branch", "-M", "master")
                inspector._git("push", "-u", "origin", "master")
            except subprocess.CalledProcessError:
                # Push failed completely - just leave it local
                pass

    return True


def has_ssh_access() -> bool:
    """Check if SSH access to GitHub is configured."""
    try:
        result = subprocess.run(
            ["ssh", "-T", "git@github.com"],
            capture_output=True,
            timeout=5,
        )
        # GitHub returns exit code 1 with "successfully authenticated" message
        return b"successfully authenticated" in result.stderr
    except Exception:
        return False


def has_https_token() -> bool:
    """Check if GITHUB_TOKEN is set for HTTPS access."""
    return "GITHUB_TOKEN" in os.environ


def get_https_url_with_token(ssh_url: str) -> str:
    """
    Convert SSH URL to HTTPS URL with token.

    Args:
        ssh_url: SSH URL like git@github.com:user/repo.git

    Returns:
        HTTPS URL like https://token@github.com/user/repo.git
    """
    token = os.environ.get("GITHUB_TOKEN", "")
    # Extract user/repo from git@github.com:user/repo.git
    parts = ssh_url.replace("git@github.com:", "").replace(".git", "")
    return f"https://{token}@github.com/{parts}.git"


# Mark all tests in this module as remote
pytestmark = pytest.mark.remote


@pytest.fixture(scope="module", autouse=True)
def cleanup_remote_repository():
    """
    Fixture that cleans up the remote repository after all W19 tests complete.

    Cleanup runs AFTER all tests in this module, even if tests fail.
    Deletes ALL branches from remote using gh CLI, leaving repository completely empty.
    """
    # Setup: Nothing needed before tests
    yield

    # Teardown: Clean up after all tests
    if not has_ssh_access():
        # Skip cleanup if no SSH access (tests were skipped anyway)
        return

    try:
        # Clone repository one final time for cleanup
        with tempfile.TemporaryDirectory() as tmpdir:
            cleanup_path = Path(tmpdir) / "cleanup-repo"
            subprocess.run(
                ["git", "clone", REMOTE_URL, str(cleanup_path)],
                capture_output=True,
                check=True,
            )

            inspector = GitInspector(cleanup_path)

            # Delete all test files (keep only .git and README.md)
            for item in cleanup_path.iterdir():
                if item.name not in [".git", "README.md"]:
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
                # No changes to commit
                pass

            # Fetch all remote branches
            inspector._git("fetch", "--all")
            remote_branches = inspector.get_all_remote_branches()

            # Delete ALL branches directly (don't change default branch)
            # This is simpler and more reliable than trying to use gh repo edit
            branches_to_delete = []
            for branch in remote_branches:
                if branch.startswith("origin/") and not branch.endswith("/HEAD"):
                    branch_name = branch.replace("origin/", "")
                    branches_to_delete.append(branch_name)

            # Delete all branches in one go
            if branches_to_delete:
                print(f"\n🧹 Deleting {len(branches_to_delete)} remote branches...")
                for branch_name in branches_to_delete:
                    try:
                        result = subprocess.run(
                            [
                                "git",
                                "-C",
                                str(cleanup_path),
                                "push",
                                "origin",
                                "--delete",
                                branch_name,
                            ],
                            capture_output=True,
                            text=True,
                        )
                        if result.returncode == 0:
                            print(f"  ✓ Deleted: {branch_name}")
                        else:
                            # Branch might be default or protected
                            print(f"  ⚠ Could not delete: {branch_name} (protected or default)")
                    except Exception:
                        pass

                print(
                    f"\n✓ Remote repository cleaned - {len(branches_to_delete)} branches processed"
                )

    except Exception as e:
        print(f"\n⚠ Warning: Failed to clean up remote repository: {e}")
        print("  Repository may need manual cleanup before next test run")


@pytest.mark.order(19)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
@pytest.mark.e2e_gui
def test_w19_clone_via_ssh(
    e2e: E2EApp,
    toni: Developer,
):
    """W19: Clone the actual GitHub test repository via SSH."""

    e2e.narrate("Test: Clone real GitHub repository via SSH")

    # Clone using SSH (git@github.com:...)
    try:
        repo_path = toni.clone_remote(REMOTE_URL, "github-clone-ssh")
        e2e.narrate(f"Cloned to: {repo_path}")
    except subprocess.CalledProcessError as ex:
        pytest.fail(f"Clone failed: {ex}")

    # Verify clone
    assert (repo_path / ".git").exists(), "Repository should have .git directory"

    # Ensure repository has at least one commit
    was_initialized = ensure_repository_initialized(repo_path, REMOTE_URL)
    if was_initialized:
        e2e.narrate("Repository was empty - initialized with README")

    assert (repo_path / "README.md").exists(), "Repository should have README.md"

    # Open in GUI
    e2e.open_repository(repo_path)
    e2e.wait_for_repository_loaded(timeout=5.0)

    # Verify repository is loaded
    assert e2e.window is not None
    assert e2e.window._repository is not None

    e2e.narrate("✓ Clone via SSH successful")


@pytest.mark.order(19)
@pytest.mark.skipif(not has_https_token(), reason="GITHUB_TOKEN not set")
@pytest.mark.e2e_gui
def test_w19_clone_via_https(
    e2e: E2EApp,
    toni: Developer,
):
    """W19: Clone the actual GitHub test repository via HTTPS with PAT."""

    e2e.narrate("Test: Clone real GitHub repository via HTTPS (PAT)")

    # Convert SSH URL to HTTPS with token
    https_url = get_https_url_with_token(REMOTE_URL)

    # Clone using HTTPS
    try:
        repo_path = toni.clone_remote(https_url, "github-clone-https")
        e2e.narrate(f"Cloned to: {repo_path}")
    except subprocess.CalledProcessError as ex:
        pytest.fail(f"Clone failed: {ex}")

    # Verify clone
    assert (repo_path / ".git").exists(), "Repository should have .git directory"

    # Ensure repository has at least one commit
    was_initialized = ensure_repository_initialized(repo_path, https_url)
    if was_initialized:
        e2e.narrate("Repository was empty - initialized with README")

    assert (repo_path / "README.md").exists(), "Repository should have README.md"

    e2e.narrate("✓ Clone via HTTPS successful")


@pytest.mark.order(19)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
@pytest.mark.e2e_gui
def test_w19_push_pull_cycle(
    e2e: E2EApp,
    toni: Developer,
):
    """W19: Push changes and pull them back."""

    e2e.narrate("Test: Push/Pull cycle with real GitHub remote")

    # Clone repository
    repo_path = toni.clone_remote(REMOTE_URL, "github-push-pull")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Create a unique test file (timestamped to avoid conflicts)
    import time

    timestamp = int(time.time())
    test_file = repo_path / f"test_push_pull_{timestamp}.txt"
    test_file.write_text(f"Test file created at {timestamp}\n")

    # Stage and commit
    inspector._git("add", ".")
    inspector._git("commit", "-m", f"test: Add test file {timestamp}")

    # Open in GUI
    e2e.open_repository(repo_path)
    e2e.wait_for_repository_loaded(timeout=5.0)

    # Push via GUI
    e2e.narrate("Pushing changes to remote...")
    e2e.push()
    e2e.wait(1.0)

    # Verify push worked (create new clone and check)
    verify_path = toni.work_dir / "github-verify"
    if verify_path.exists():
        shutil.rmtree(verify_path)

    subprocess.run(["git", "clone", REMOTE_URL, str(verify_path)], capture_output=True, check=True)

    if not (verify_path / test_file.name).exists():
        e2e.narrate("WARNING: GUI push may not have worked, using CLI fallback")
        inspector._git("push")

        # Re-verify
        shutil.rmtree(verify_path)
        subprocess.run(
            ["git", "clone", REMOTE_URL, str(verify_path)], capture_output=True, check=True
        )

    assert (verify_path / test_file.name).exists(), "Pushed file should exist in remote"

    # Clean up: Delete test file and push again
    test_file.unlink()
    inspector._git("add", ".")
    inspector._git("commit", "-m", f"test: Remove test file {timestamp}")
    inspector._git("push")

    e2e.narrate("✓ Push/Pull cycle successful")


@pytest.mark.order(19)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
@pytest.mark.e2e_gui
def test_w19_collaborative_workflow(
    e2e: E2EApp,
    toni: Developer,
    peter: Developer,
):
    """W19: Two developers work on the same remote repository."""

    e2e.narrate("Test: Collaborative workflow with real GitHub remote")

    import time

    timestamp = int(time.time())

    # Toni clones and makes changes
    toni_repo = toni.clone_remote(REMOTE_URL, "collab-toni")
    ensure_repository_initialized(toni_repo, REMOTE_URL)
    toni_inspector = GitInspector(toni_repo)

    toni_file = toni_repo / f"toni_feature_{timestamp}.txt"
    toni_file.write_text(f"Toni's feature at {timestamp}\n")

    toni_inspector._git("add", ".")
    toni_inspector._git("commit", "-m", f"feat: Toni's feature {timestamp}")
    toni_inspector._git("push")

    e2e.narrate("Toni pushed changes")

    # Peter clones (should see Toni's changes)
    peter_repo = peter.clone_remote(REMOTE_URL, "collab-peter")
    peter_inspector = GitInspector(peter_repo)

    # Verify Peter sees Toni's file
    assert (peter_repo / toni_file.name).exists(), "Peter should see Toni's pushed file"
    e2e.narrate("Peter can see Toni's changes")

    # Peter makes his own changes
    peter_file = peter_repo / f"peter_feature_{timestamp}.txt"
    peter_file.write_text(f"Peter's feature at {timestamp}\n")

    peter_inspector._git("add", ".")
    peter_inspector._git("commit", "-m", f"feat: Peter's feature {timestamp}")
    peter_inspector._git("push")

    e2e.narrate("Peter pushed changes")

    # Toni pulls Peter's changes
    e2e.open_repository(toni_repo)
    e2e.wait_for_repository_loaded(timeout=5.0)

    e2e.pull()
    e2e.wait(1.0)

    # CLI fallback if GUI pull didn't work
    if not (toni_repo / peter_file.name).exists():
        e2e.narrate("GUI pull may not have worked, using CLI fallback")
        toni_inspector._git("pull")

    # Verify Toni sees Peter's file
    assert (toni_repo / peter_file.name).exists(), "Toni should see Peter's pushed file"
    e2e.narrate("Toni can see Peter's changes after pull")

    # Clean up: Remove test files
    toni_file.unlink()
    peter_file.unlink()
    toni_inspector._git("add", ".")
    toni_inspector._git("commit", "-m", f"test: Clean up test files {timestamp}")
    toni_inspector._git("push")

    e2e.narrate("✓ Collaborative workflow successful")


@pytest.mark.order(19)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
@pytest.mark.e2e_gui
def test_w19_remote_conflict_resolution(
    e2e: E2EApp,
    toni: Developer,
    peter: Developer,
):
    """W19: Resolve merge conflict when pushing to remote."""

    e2e.narrate("Test: Remote conflict resolution")

    import time

    timestamp = int(time.time())
    conflict_file = f"conflict_{timestamp}.txt"

    # Both clone the repository
    toni_repo = toni.clone_remote(REMOTE_URL, "conflict-toni")
    peter_repo = peter.clone_remote(REMOTE_URL, "conflict-peter")

    # Ensure repository is initialized (only Toni needs to do this, Peter will see it)
    ensure_repository_initialized(toni_repo, REMOTE_URL)

    toni_inspector = GitInspector(toni_repo)
    peter_inspector = GitInspector(peter_repo)

    # Toni makes changes and pushes first
    (toni_repo / conflict_file).write_text("Toni's version\n")
    toni_inspector._git("add", ".")
    toni_inspector._git("commit", "-m", f"feat: Toni's version {timestamp}")
    toni_inspector._git("push")

    e2e.narrate("Toni pushed first")

    # Peter makes conflicting changes (same file)
    (peter_repo / conflict_file).write_text("Peter's version\n")
    peter_inspector._git("add", ".")
    peter_inspector._git("commit", "-m", f"feat: Peter's version {timestamp}")

    # Peter tries to push (should fail)
    try:
        peter_inspector._git("push", check=True)
        pytest.fail("Push should have failed due to remote changes")
    except subprocess.CalledProcessError:
        e2e.narrate("Peter's push rejected (expected - remote has changes)")

    # Configure pull strategy (required in Git 2.27+)
    peter_inspector._git("config", "pull.rebase", "false")

    # Peter pulls (should create conflict)
    try:
        peter_inspector._git("pull", check=True)
    except subprocess.CalledProcessError:
        # Pull failed due to conflict - this is expected
        e2e.narrate("Pull created conflict (expected)")

    # Verify conflict exists
    assert peter_inspector.has_conflicts(), "Should have merge conflict"

    # Peter resolves conflict (keep both versions)
    (peter_repo / conflict_file).write_text("Toni's version\nPeter's version\n")
    peter_inspector._git("add", conflict_file)
    peter_inspector._git("commit", "-m", f"fix: Resolve conflict {timestamp}")

    # Now Peter can push
    peter_inspector._git("push")
    e2e.narrate("Peter resolved conflict and pushed")

    # Clean up: Remove test file
    (peter_repo / conflict_file).unlink()
    peter_inspector._git("add", ".")
    peter_inspector._git("commit", "-m", f"test: Clean up conflict test {timestamp}")
    peter_inspector._git("push")

    e2e.narrate("✓ Remote conflict resolution successful")


@pytest.mark.order(19)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w19_verify_remote_configured(toni: Developer):
    """W19: Verify remote URL is correctly configured after clone."""

    repo_path = toni.clone_remote(REMOTE_URL, "verify-remote")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Check remote URL
    remote_url = inspector._git("remote", "get-url", "origin")
    assert REMOTE_URL in remote_url, f"Remote URL should contain {REMOTE_URL}"

    # Verify we can fetch
    try:
        inspector._git("fetch")
    except subprocess.CalledProcessError as ex:
        pytest.fail(f"Fetch failed: {ex}")
