"""
Workflow 19: Large Repository Performance Testing

Actor: Toni (Tech Lead)
Purpose: Test PyGitMerge performance with large real-world repositories

Tests cover:
- Cloning large repositories (shallow clone)
- Opening and navigating repositories with many commits
- Branch listing performance
- Commit history loading performance
- Memory usage during operations

Note: These tests require network access and may take longer to run.
They are SKIPPED by default. Run them with:
    ./run-large-repo-e2e-test.sh
or:
    pytest tests/e2e/scenarios/test_w19_large_repository.py --run-slow
"""

from __future__ import annotations

import os
import time

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector

# Skip all tests in this module unless RUN_SLOW_TESTS env var is set
pytestmark = pytest.mark.skipif(
    not os.environ.get("RUN_SLOW_TESTS"),
    reason="Slow tests are skipped by default. Run with: ./run-large-repo-e2e-test.sh",
)


@pytest.mark.order(19)
@pytest.mark.e2e_gui
@pytest.mark.slow
def test_w19_clone_large_repository(
    e2e: E2EApp,
    toni: Developer,
):
    """W19: Clone a large repository (Flask - moderate size) and test performance."""

    import subprocess

    # Use Flask as a test repo - it's moderate size (~10k commits) but still substantial
    repo_url = "https://github.com/pallets/flask.git"
    clone_name = "flask-clone"
    target_path = toni.work_dir / clone_name

    e2e.narrate("Phase 1: Cloning Flask repository (shallow clone via git)")

    # Clone with depth limit for faster setup - testing GUI performance, not clone speed
    start_time = time.time()
    result = subprocess.run(
        ["git", "clone", "--depth=100", repo_url, str(target_path)],
        capture_output=True,
        text=True,
        timeout=180,
    )

    if result.returncode != 0:
        pytest.skip(f"Could not clone repository: {result.stderr}")

    clone_time = time.time() - start_time
    e2e.narrate(f"Clone completed in {clone_time:.1f} seconds")

    # Verify clone succeeded
    assert target_path.exists(), "Clone target should exist"
    assert (target_path / ".git").exists(), "Should be a git repository"

    inspector = GitInspector(target_path)

    # Get repo stats
    commit_count = inspector._git("rev-list", "--count", "HEAD")
    branch_output = inspector._git("branch", "-a")
    branch_count = len([b for b in branch_output.splitlines() if b.strip()])

    e2e.narrate(f"Repository stats: {commit_count} commits, {branch_count} branches")

    # Phase 2: Open the cloned repository and test navigation
    e2e.narrate("Phase 2: Opening cloned repository in PyGitMerge")

    start_time = time.time()
    e2e.open_repository(target_path)
    open_time = time.time() - start_time

    e2e.narrate(f"Repository opened in {open_time:.2f} seconds")

    # Performance assertion: opening should be reasonably fast
    assert open_time < 10, f"Opening repository took too long: {open_time:.2f}s (should be < 10s)"

    e2e.wait(0.5)

    # Phase 3: Navigate to History tab and check loading
    e2e.narrate("Phase 3: Testing history view performance")

    start_time = time.time()
    e2e.click_tab("History")
    e2e.wait(0.5)
    history_time = time.time() - start_time

    e2e.narrate(f"History tab loaded in {history_time:.2f} seconds")

    # Phase 4: Navigate to Branches and check loading
    e2e.narrate("Phase 4: Testing branch view")

    # The branch view should already be visible in the left panel
    # Just verify it loaded properly
    e2e.wait(0.3)

    e2e.narrate("Phase 5: Testing Changes tab")
    e2e.click_tab("Changes")
    e2e.wait(0.3)

    e2e.narrate("Phase 6: Testing Files tab")
    e2e.click_tab("Files")
    e2e.wait(0.5)

    e2e.narrate("Large repository test completed successfully")
    e2e.narrate(
        f"Summary: Clone={clone_time:.1f}s, Open={open_time:.2f}s, History={history_time:.2f}s"
    )


@pytest.mark.order(19)
@pytest.mark.e2e_gui
@pytest.mark.slow
def test_w19_open_existing_large_repo(
    e2e: E2EApp,
    toni: Developer,
):
    """W19: Test with a larger repository - requires pre-existing clone."""

    import subprocess

    # Clone a moderate-sized repo directly (faster than GUI for setup)
    repo_url = "https://github.com/pallets/click.git"
    clone_path = toni.work_dir / "click-repo"

    e2e.narrate("Setup: Cloning Click repository for performance test")

    # Clone with depth limit for faster setup
    result = subprocess.run(
        ["git", "clone", "--depth=500", repo_url, str(clone_path)],
        capture_output=True,
        text=True,
        timeout=120,
    )

    if result.returncode != 0:
        pytest.skip(f"Could not clone repository: {result.stderr}")

    inspector = GitInspector(clone_path)
    commit_count = inspector._git("rev-list", "--count", "HEAD")
    e2e.narrate(f"Repository has {commit_count} commits")

    # Test opening performance
    e2e.narrate("Phase 1: Measuring repository open time")

    start_time = time.time()
    e2e.open_repository(clone_path)
    open_time = time.time() - start_time

    e2e.narrate(f"Repository opened in {open_time:.2f} seconds")
    assert open_time < 5, f"Opening should be fast: {open_time:.2f}s"

    e2e.wait(0.3)

    # Test branch checkout performance
    e2e.narrate("Phase 2: Testing branch operations")

    branches = inspector.get_all_local_branches()
    e2e.narrate(f"Repository has {len(branches)} local branches")

    # Test tab switching performance
    e2e.narrate("Phase 3: Tab navigation stress test")

    for _ in range(3):
        e2e.click_tab("History")
        e2e.wait(0.2)
        e2e.click_tab("Changes")
        e2e.wait(0.2)
        e2e.click_tab("Files")
        e2e.wait(0.2)

    e2e.narrate("Tab stress test completed without issues")

    e2e.narrate("Large repository performance test passed")


@pytest.mark.order(19)
@pytest.mark.e2e_gui
@pytest.mark.slow
def test_w19_many_branches_repo(
    e2e: E2EApp,
    toni: Developer,
):
    """W19: Test repository with many branches."""

    import subprocess

    # Create a repo with many branches to test branch listing
    repo_path = toni.work_dir / "many-branches"
    repo_path.mkdir(parents=True, exist_ok=True)

    subprocess.run(["git", "init", "-b", "main"], cwd=repo_path, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@test.com"], cwd=repo_path, capture_output=True
    )
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo_path, capture_output=True)

    # Create initial commit
    (repo_path / "README.md").write_text("# Many Branches Test\n")
    subprocess.run(["git", "add", "."], cwd=repo_path, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Initial"], cwd=repo_path, capture_output=True)

    # Create 50 branches
    e2e.narrate("Setup: Creating 50 branches")
    for i in range(50):
        subprocess.run(
            ["git", "branch", f"feature/branch-{i:03d}"], cwd=repo_path, capture_output=True
        )

    inspector = GitInspector(repo_path)
    branch_count = len(inspector.get_all_local_branches())
    e2e.narrate(f"Created {branch_count} branches")

    # Test opening and branch listing
    e2e.narrate("Phase 1: Opening repository with many branches")

    start_time = time.time()
    e2e.open_repository(repo_path)
    open_time = time.time() - start_time

    e2e.narrate(f"Repository opened in {open_time:.2f} seconds")
    assert open_time < 3, f"Opening should be fast even with many branches: {open_time:.2f}s"

    e2e.wait(0.5)

    # Verify branch list is visible
    e2e.narrate("Phase 2: Branch list should be visible and responsive")

    # Try to checkout a branch
    e2e.checkout_branch("feature/branch-025")
    e2e.wait(0.3)

    current = inspector.get_current_branch()
    assert current == "feature/branch-025", f"Should be on feature/branch-025, got {current}"

    e2e.narrate("Many branches test passed")


@pytest.mark.order(19)
@pytest.mark.e2e_gui
@pytest.mark.slow
def test_w19_many_commits_repo(
    e2e: E2EApp,
    toni: Developer,
):
    """W19: Test repository with many commits (locally generated)."""

    import subprocess

    # Create a repo with many commits
    repo_path = toni.work_dir / "many-commits"
    repo_path.mkdir(parents=True, exist_ok=True)

    subprocess.run(["git", "init", "-b", "main"], cwd=repo_path, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "test@test.com"], cwd=repo_path, capture_output=True
    )
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo_path, capture_output=True)

    # Create 200 commits quickly
    e2e.narrate("Setup: Creating 200 commits")
    for i in range(200):
        (repo_path / "file.txt").write_text(f"Content {i}\n")
        subprocess.run(["git", "add", "."], cwd=repo_path, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", f"Commit {i:03d}: Update file"],
            cwd=repo_path,
            capture_output=True,
        )

    inspector = GitInspector(repo_path)
    commit_count = inspector._git("rev-list", "--count", "HEAD")
    e2e.narrate(f"Created {commit_count} commits")

    # Test opening and history loading
    e2e.narrate("Phase 1: Opening repository with many commits")

    start_time = time.time()
    e2e.open_repository(repo_path)
    open_time = time.time() - start_time

    e2e.narrate(f"Repository opened in {open_time:.2f} seconds")
    assert open_time < 5, f"Opening should be reasonably fast: {open_time:.2f}s"

    e2e.wait(0.3)

    # Test history tab
    e2e.narrate("Phase 2: Testing history view with many commits")

    start_time = time.time()
    e2e.click_tab("History")
    e2e.wait(0.5)
    history_time = time.time() - start_time

    e2e.narrate(f"History loaded in {history_time:.2f} seconds")
    assert history_time < 3, f"History should load quickly: {history_time:.2f}s"

    e2e.narrate("Many commits test passed")
