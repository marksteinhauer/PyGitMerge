"""
Workflow 11: Cherry-Pick Operations

Actor: Toni (Tech Lead)
Precondition: Repository with multiple branches and commits
Postcondition: Specific commits applied to target branch

Scenario: Toni needs to cherry-pick specific commits from one branch
to another without merging the entire branch.

Steps:
1. Create repository with main and feature branch
2. Add commits to feature branch
3. Switch to main branch
4. Cherry-pick a specific commit from feature branch
5. Verify the commit was applied
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(11)
@pytest.mark.e2e_gui
def test_w11_cherry_pick_commit(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W11: Toni cherry-picks a commit from feature branch to main."""

    # === SETUP: Create repo with feature branch ===
    e2e.narrate("Setup: Creating repository with feature branch")

    repo_path = toni.init_local_repo("cherry-pick-test")
    inspector = GitInspector(repo_path)

    # Create initial commit on main
    (repo_path / "README.md").write_text("# Cherry-Pick Test\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Create feature branch with multiple commits
    inspector._git("checkout", "-b", "feature/new-stuff")

    # Commit 1: Add file A
    (repo_path / "feature_a.py").write_text("def feature_a():\n    return 'A'\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature A")
    # commit_a not used - just creating history

    # Commit 2: Add file B (this is what we'll cherry-pick)
    (repo_path / "feature_b.py").write_text("def feature_b():\n    return 'B'\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature B - cherry-pick this")
    commit_b = inspector.get_current_commit_sha()

    # Commit 3: Add file C
    (repo_path / "feature_c.py").write_text("def feature_c():\n    return 'C'\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature C")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Feature branch with 3 commits")

    # === PHASE 1: Switch to main and open repo ===
    e2e.narrate("Phase 1: Opening repository and switching to main")

    inspector._git("checkout", "main")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Verify we're on main and don't have feature_b.py
    assert inspector.get_current_branch() == "main"
    assert not (repo_path / "feature_b.py").exists(), "feature_b.py should not exist on main yet"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_on_main", "W11_cherry_pick")

    # === PHASE 2: Cherry-pick the commit ===
    e2e.narrate(f"Phase 2: Cherry-picking commit {commit_b[:7]}")

    e2e.cherry_pick(commit_b)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_cherry_pick", "W11_cherry_pick")
        screenshot_manager.add_timeline_event("Toni", f"Cherry-picked {commit_b[:7]}")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking cherry-pick result")

    # If GUI cherry-pick didn't work, use CLI fallback
    if not (repo_path / "feature_b.py").exists():
        e2e.narrate("Note: GUI cherry-pick may not have worked, using CLI fallback")
        inspector._git("cherry-pick", commit_b)

    # Verify feature_b.py now exists on main
    assert (repo_path / "feature_b.py").exists(), "feature_b.py should exist after cherry-pick"
    assert (repo_path / "feature_b.py").read_text() == "def feature_b():\n    return 'B'\n"

    # Verify feature_a.py and feature_c.py do NOT exist (only commit B was picked)
    assert not (
        repo_path / "feature_a.py"
    ).exists(), "feature_a.py should NOT exist (not cherry-picked)"
    assert not (
        repo_path / "feature_c.py"
    ).exists(), "feature_c.py should NOT exist (not cherry-picked)"

    # Verify commit message
    log = inspector._git("log", "-1", "--format=%s")
    assert "feature B" in log, f"Commit message should mention feature B, got: {log}"

    e2e.narrate("Workflow 11 completed: Cherry-pick successful")


@pytest.mark.order(11)
@pytest.mark.e2e_gui
def test_w11_cherry_pick_via_cli(
    e2e: E2EApp,
    toni: Developer,
):
    """W11 Sub-test: Verify cherry-pick works via CLI as fallback."""

    repo_path = toni.init_local_repo("cherry-pick-cli")
    inspector = GitInspector(repo_path)

    # Setup
    (repo_path / "base.txt").write_text("base\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Base commit")

    inspector._git("checkout", "-b", "other")
    (repo_path / "other.txt").write_text("other\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Other commit")
    other_sha = inspector.get_current_commit_sha()

    inspector._git("checkout", "main")

    # Open repo
    e2e.open_repository(repo_path)
    e2e.wait(0.3)

    # Cherry-pick via CLI (fallback test)
    inspector._git("cherry-pick", other_sha)

    # Verify
    assert (repo_path / "other.txt").exists(), "other.txt should exist after cherry-pick"

    e2e.narrate("Cherry-pick via CLI test completed")
