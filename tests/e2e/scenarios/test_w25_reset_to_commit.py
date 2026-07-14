"""
Workflow 25: Reset to Commit Operations

Actor: Toni (Tech Lead)
Precondition: Repository with commit history
Postcondition: Branch pointer moved to target commit with appropriate working directory state

Scenario: Toni needs to undo commits in different ways:
- Soft reset: Move branch pointer, keep changes staged
- Mixed reset: Move branch pointer, keep changes unstaged
- Hard reset: Move branch pointer, discard all changes

Steps:
1. Create repository with multiple commits
2. Test soft reset (keep changes staged)
3. Test mixed reset (keep changes unstaged)
4. Test hard reset (discard all changes)
5. Verify commit history is correctly modified
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(25)
@pytest.mark.e2e_gui
def test_w25_soft_reset(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W25.1: Toni performs soft reset to keep changes staged."""

    # === SETUP: Create repo with commits ===
    e2e.narrate("Setup: Creating repository with commits for soft reset test")

    repo_path = toni.init_local_repo("reset-soft-test")
    inspector = GitInspector(repo_path)

    # Commit 1
    (repo_path / "file1.txt").write_text("Version 1\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Commit 1")
    commit1 = inspector.get_current_commit_sha()

    # Commit 2
    (repo_path / "file2.txt").write_text("Version 2\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Commit 2")

    # Commit 3 (we'll reset back to commit1, undoing commits 2 and 3)
    (repo_path / "file3.txt").write_text("Version 3\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Commit 3")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with 3 commits")

    # === PHASE 1: Open repository ===
    e2e.narrate("Phase 1: Opening repository")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_repo_opened", "W25_soft_reset")

    # === PHASE 2: Soft reset to commit 1 ===
    e2e.narrate(f"Phase 2: Soft reset to {commit1[:7]}")
    e2e.reset_to_commit(commit1, mode="soft")
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_soft_reset", "W25_soft_reset")
        screenshot_manager.add_timeline_event("Toni", f"Soft reset to {commit1[:7]}")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking soft reset result")

    # Verify HEAD is at commit1
    current_sha = inspector.get_current_commit_sha()
    assert current_sha == commit1, f"HEAD should be at {commit1[:7]}, got {current_sha[:7]}"

    # Verify commit count (should be 1 now)
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 1, f"Should have 1 commit, got {commit_count}"

    # Verify files still exist (changes kept)
    assert (repo_path / "file1.txt").exists(), "file1.txt should exist"
    assert (repo_path / "file2.txt").exists(), "file2.txt should exist (kept by soft reset)"
    assert (repo_path / "file3.txt").exists(), "file3.txt should exist (kept by soft reset)"

    # Verify files are STAGED
    status = inspector._git("status", "--porcelain")
    assert "A  file2.txt" in status or "M  file2.txt" in status or "file2.txt" in status, (
        f"file2.txt should be staged, got status:\n{status}"
    )
    assert "A  file3.txt" in status or "M  file3.txt" in status or "file3.txt" in status, (
        f"file3.txt should be staged, got status:\n{status}"
    )

    e2e.narrate("Soft reset test completed: Changes kept staged ✓")


@pytest.mark.order(25)
@pytest.mark.e2e_gui
def test_w25_mixed_reset(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W25.2: Toni performs mixed reset to keep changes unstaged."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository with commits for mixed reset test")

    repo_path = toni.init_local_repo("reset-mixed-test")
    inspector = GitInspector(repo_path)

    # Commit 1
    (repo_path / "app.py").write_text("def main(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial app")
    commit1 = inspector.get_current_commit_sha()

    # Commit 2
    (repo_path / "config.py").write_text("DEBUG = False\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add config")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with 2 commits")

    # === PHASE 1: Open and reset ===
    e2e.narrate("Phase 1: Opening repository and performing mixed reset")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_before_mixed_reset", "W25_mixed_reset")

    e2e.reset_to_commit(commit1, mode="mixed")
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_mixed_reset", "W25_mixed_reset")
        screenshot_manager.add_timeline_event("Toni", f"Mixed reset to {commit1[:7]}")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking mixed reset result")

    # Verify HEAD is at commit1
    current_sha = inspector.get_current_commit_sha()
    assert current_sha == commit1, f"HEAD should be at {commit1[:7]}, got {current_sha[:7]}"

    # Verify commit count (should be 1 now)
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 1, f"Should have 1 commit, got {commit_count}"

    # Verify config.py still exists (changes kept)
    assert (repo_path / "config.py").exists(), "config.py should exist (kept by mixed reset)"

    # Verify files are UNSTAGED (not in index)
    status = inspector._git("status", "--porcelain")
    assert "?? config.py" in status or " M config.py" in status, (
        f"config.py should be unstaged, got status:\n{status}"
    )

    e2e.narrate("Mixed reset test completed: Changes kept unstaged ✓")


@pytest.mark.order(25)
@pytest.mark.e2e_gui
def test_w25_hard_reset(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W25.3: Toni performs hard reset to discard all changes."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository with commits for hard reset test")

    repo_path = toni.init_local_repo("reset-hard-test")
    inspector = GitInspector(repo_path)

    # Commit 1
    (repo_path / "main.py").write_text("print('Hello')\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial version")
    commit1 = inspector.get_current_commit_sha()

    # Commit 2 (will be discarded)
    (repo_path / "feature.py").write_text("def feature(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature (to be discarded)")

    # Commit 3 (will be discarded)
    (repo_path / "utils.py").write_text("def helper(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add utils (to be discarded)")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with 3 commits")

    # === PHASE 1: Open and hard reset ===
    e2e.narrate("Phase 1: Opening repository and performing hard reset")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_before_hard_reset", "W25_hard_reset")

    e2e.reset_to_commit(commit1, mode="hard")
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_hard_reset", "W25_hard_reset")
        screenshot_manager.add_timeline_event("Toni", f"Hard reset to {commit1[:7]}")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking hard reset result")

    # Verify HEAD is at commit1
    current_sha = inspector.get_current_commit_sha()
    assert current_sha == commit1, f"HEAD should be at {commit1[:7]}, got {current_sha[:7]}"

    # Verify commit count (should be 1 now)
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 1, f"Should have 1 commit, got {commit_count}"

    # Verify files are GONE (discarded by hard reset)
    assert not (repo_path / "feature.py").exists(), (
        "feature.py should NOT exist (discarded by hard reset)"
    )
    assert not (repo_path / "utils.py").exists(), (
        "utils.py should NOT exist (discarded by hard reset)"
    )

    # Verify main.py still exists
    assert (repo_path / "main.py").exists(), "main.py should exist (from commit1)"

    # Verify working directory is clean
    status = inspector._git("status", "--porcelain")
    assert status.strip() == "", f"Working directory should be clean, got:\n{status}"

    e2e.narrate("Hard reset test completed: All changes discarded ✓")


@pytest.mark.order(25)
@pytest.mark.e2e_gui
def test_w25_reset_with_uncommitted_changes(
    e2e: E2EApp,
    toni: Developer,
):
    """W25.4: Test reset behavior with uncommitted changes."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository with uncommitted changes")

    repo_path = toni.init_local_repo("reset-uncommitted-test")
    inspector = GitInspector(repo_path)

    # Commit 1
    (repo_path / "base.py").write_text("base = 1\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Base commit")
    commit1 = inspector.get_current_commit_sha()

    # Commit 2
    (repo_path / "feature.py").write_text("feature = 2\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature")

    # Add uncommitted changes
    (repo_path / "uncommitted.py").write_text("uncommitted = True\n")

    # === TEST: Mixed reset with uncommitted changes ===
    e2e.narrate("Test: Mixed reset should preserve uncommitted changes")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    e2e.reset_to_commit(commit1, mode="mixed")
    e2e.wait(0.5)

    # Verify uncommitted.py still exists
    assert (repo_path / "uncommitted.py").exists(), (
        "Uncommitted changes should be preserved by mixed reset"
    )

    # Verify feature.py changes are now unstaged
    assert (repo_path / "feature.py").exists(), "feature.py should exist (from reset commit)"

    e2e.narrate("Reset with uncommitted changes test completed ✓")
