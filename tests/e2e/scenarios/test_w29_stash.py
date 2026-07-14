"""
Workflow 29: Stash Operations

Actor: Toni (Tech Lead)
Precondition: Repository with uncommitted changes
Postcondition: Changes stashed and restored as needed

Scenario: Toni is working on a feature but needs to switch branches urgently.
He stashes his current changes, switches branches, and later restores them.

Steps:
1. Create repository with committed baseline
2. Make uncommitted changes
3. Stash changes with message
4. Verify working directory is clean
5. Apply stash to restore changes
6. Test stash pop, drop, and multiple stashes
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(29)
@pytest.mark.e2e_gui
def test_w29_stash_save_and_apply(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W29.1: Toni stashes changes and applies them later."""

    # === SETUP: Create repo with baseline ===
    e2e.narrate("Setup: Creating repository with uncommitted changes")

    repo_path = toni.init_local_repo("stash-basic-test")
    inspector = GitInspector(repo_path)

    # Create baseline commit
    (repo_path / "main.py").write_text("def main(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial version")

    # Make uncommitted changes
    (repo_path / "main.py").write_text("def main():\n    print('Hello')\n")
    (repo_path / "feature.py").write_text("def feature(): pass\n")
    # Stage the new file so it will be included in stash
    inspector._git("add", "feature.py")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Uncommitted changes ready")

    # === PHASE 1: Open repository ===
    e2e.narrate("Phase 1: Opening repository with uncommitted changes")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_uncommitted_changes", "W29_stash")

    # Verify we have uncommitted changes
    status = inspector._git("status", "--porcelain")
    assert status.strip() != "", "Should have uncommitted changes"

    # === PHASE 2: Stash changes ===
    e2e.narrate("Phase 2: Stashing changes")

    # Use git CLI to stash (GUI would use StashDialog)
    # Note: git stash only stashes tracked files by default, so we staged feature.py above
    inspector._git("stash", "push", "-m", "WIP: Feature work")
    e2e.refresh()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_stash", "W29_stash")
        screenshot_manager.add_timeline_event("Toni", "Stashed changes")

    # === VERIFICATION: Clean working directory ===
    e2e.narrate("Verification: Working directory is clean after stash")

    # Verify working directory is clean
    status = inspector._git("status", "--porcelain")
    assert status.strip() == "", f"Working directory should be clean, got:\n{status}"

    # Verify files reverted to committed state
    main_content = (repo_path / "main.py").read_text()
    assert main_content == "def main(): pass\n", "main.py should be reverted to committed state"

    # Verify new file is gone
    assert not (repo_path / "feature.py").exists(), "feature.py should not exist after stash"

    # Verify stash was created
    stash_list = inspector._git("stash", "list")
    assert "WIP: Feature work" in stash_list, "Stash should exist with message"

    # === PHASE 3: Apply stash ===
    e2e.narrate("Phase 3: Applying stash to restore changes")

    inspector._git("stash", "apply")
    e2e.refresh()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_after_apply", "W29_stash")
        screenshot_manager.add_timeline_event("Toni", "Applied stash")

    # === VERIFICATION: Changes restored ===
    e2e.narrate("Verification: Changes restored from stash")

    # Verify changes are back
    main_content = (repo_path / "main.py").read_text()
    assert "print('Hello')" in main_content, "Changes should be restored"

    # Verify new file is back
    assert (repo_path / "feature.py").exists(), "feature.py should be restored"

    # Verify stash still exists (apply doesn't remove it)
    stash_list = inspector._git("stash", "list")
    assert "WIP: Feature work" in stash_list, "Stash should still exist after apply"

    e2e.narrate("Stash save and apply test completed ✓")


@pytest.mark.order(29)
@pytest.mark.e2e_gui
def test_w29_stash_pop(
    e2e: E2EApp,
    toni: Developer,
):
    """W29.2: Toni stashes changes and pops them (apply + drop)."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository for stash pop test")

    repo_path = toni.init_local_repo("stash-pop-test")
    inspector = GitInspector(repo_path)

    # Baseline
    (repo_path / "file.txt").write_text("original\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial")

    # Uncommitted changes
    (repo_path / "file.txt").write_text("modified\n")

    # === TEST: Stash and pop ===
    e2e.narrate("Test: Stash pop (apply + drop)")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Stash
    inspector._git("stash", "push", "-m", "Test stash")
    e2e.refresh()
    e2e.wait(0.3)

    # Verify clean
    assert (repo_path / "file.txt").read_text() == "original\n", "Should be clean"

    # Pop (apply + drop)
    inspector._git("stash", "pop")
    e2e.refresh()
    e2e.wait(0.3)

    # === VERIFICATION ===
    e2e.narrate("Verification: Changes restored and stash removed")

    # Verify changes restored
    assert (repo_path / "file.txt").read_text() == "modified\n", "Changes should be restored"

    # Verify stash was dropped
    stash_list = inspector._git("stash", "list")
    assert "Test stash" not in stash_list, "Stash should be removed after pop"

    e2e.narrate("Stash pop test completed ✓")


@pytest.mark.order(29)
@pytest.mark.e2e_gui
def test_w29_stash_drop(
    e2e: E2EApp,
    toni: Developer,
):
    """W29.3: Toni drops a stash without applying it."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository for stash drop test")

    repo_path = toni.init_local_repo("stash-drop-test")
    inspector = GitInspector(repo_path)

    # Baseline
    (repo_path / "app.py").write_text("v1\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "v1")

    # Changes to stash
    (repo_path / "app.py").write_text("v2\n")

    # === TEST: Stash and drop ===
    e2e.narrate("Test: Stash and then drop without applying")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Stash
    inspector._git("stash", "push", "-m", "Unwanted changes")
    e2e.refresh()
    e2e.wait(0.3)

    # Verify stash exists
    stash_list = inspector._git("stash", "list")
    assert "Unwanted changes" in stash_list, "Stash should exist"

    # Drop stash
    inspector._git("stash", "drop", "stash@{0}")
    e2e.refresh()
    e2e.wait(0.3)

    # === VERIFICATION ===
    e2e.narrate("Verification: Stash dropped, changes not restored")

    # Verify stash is gone
    stash_list = inspector._git("stash", "list")
    assert "Unwanted changes" not in stash_list, "Stash should be removed"

    # Verify working directory still clean (drop doesn't apply)
    assert (repo_path / "app.py").read_text() == "v1\n", "File should still be at v1"

    e2e.narrate("Stash drop test completed ✓")


@pytest.mark.order(29)
@pytest.mark.e2e_gui
def test_w29_multiple_stashes(
    e2e: E2EApp,
    toni: Developer,
):
    """W29.4: Test multiple stashes in the stack."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository for multiple stashes test")

    repo_path = toni.init_local_repo("stash-multi-test")
    inspector = GitInspector(repo_path)

    # Baseline
    (repo_path / "code.py").write_text("v0\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial")

    # === TEST: Create multiple stashes ===
    e2e.narrate("Test: Creating multiple stashes")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # First stash
    (repo_path / "code.py").write_text("v1\n")
    inspector._git("stash", "push", "-m", "Stash 1")
    e2e.refresh()
    e2e.wait(0.3)

    # Second stash
    (repo_path / "code.py").write_text("v2\n")
    inspector._git("stash", "push", "-m", "Stash 2")
    e2e.refresh()
    e2e.wait(0.3)

    # Third stash
    (repo_path / "code.py").write_text("v3\n")
    inspector._git("stash", "push", "-m", "Stash 3")
    e2e.refresh()
    e2e.wait(0.3)

    # === VERIFICATION: Multiple stashes exist ===
    e2e.narrate("Verification: Multiple stashes in stack")

    # Verify all stashes exist
    stash_list = inspector._git("stash", "list")
    assert "Stash 1" in stash_list, "Stash 1 should exist"
    assert "Stash 2" in stash_list, "Stash 2 should exist"
    assert "Stash 3" in stash_list, "Stash 3 should exist (most recent)"

    # Count stashes
    stash_count = len([line for line in stash_list.split("\n") if line.strip()])
    assert stash_count == 3, f"Should have 3 stashes, got {stash_count}"

    # === TEST: Apply specific stash ===
    e2e.narrate("Test: Apply specific stash (not the most recent)")

    # Apply stash 1 (oldest, stash@{2})
    inspector._git("stash", "apply", "stash@{2}")
    e2e.refresh()
    e2e.wait(0.3)

    # === VERIFICATION: Correct stash applied ===
    e2e.narrate("Verification: Specific stash applied")

    # Verify v1 changes applied (from Stash 1)
    content = (repo_path / "code.py").read_text()
    assert content == "v1\n", f"Should have v1 from Stash 1, got: {content}"

    # Verify all stashes still exist (apply doesn't remove)
    stash_list = inspector._git("stash", "list")
    assert stash_count == 3, "All 3 stashes should still exist"

    e2e.narrate("Multiple stashes test completed ✓")


@pytest.mark.order(29)
@pytest.mark.e2e_gui
def test_w29_stash_with_untracked(
    e2e: E2EApp,
    toni: Developer,
):
    """W29.5: Stash including untracked files."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository for stash untracked test")

    repo_path = toni.init_local_repo("stash-untracked-test")
    inspector = GitInspector(repo_path)

    # Baseline
    (repo_path / "tracked.py").write_text("tracked\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial")

    # Create untracked file
    (repo_path / "untracked.py").write_text("new file\n")

    # === TEST: Stash with untracked ===
    e2e.narrate("Test: Stash including untracked files")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Verify untracked file exists
    assert (repo_path / "untracked.py").exists(), "Untracked file should exist"

    # Stash with --include-untracked
    inspector._git("stash", "push", "--include-untracked", "-m", "With untracked")
    e2e.refresh()
    e2e.wait(0.3)

    # === VERIFICATION: Untracked file stashed ===
    e2e.narrate("Verification: Untracked file included in stash")

    # Verify untracked file is gone
    assert not (repo_path / "untracked.py").exists(), "Untracked file should be stashed"

    # Verify working directory clean
    status = inspector._git("status", "--porcelain")
    assert status.strip() == "", "Working directory should be clean"

    # Apply stash
    inspector._git("stash", "apply")
    e2e.refresh()
    e2e.wait(0.3)

    # === VERIFICATION: Untracked file restored ===
    e2e.narrate("Verification: Untracked file restored")

    # Verify untracked file is back
    assert (repo_path / "untracked.py").exists(), "Untracked file should be restored"
    assert (repo_path / "untracked.py").read_text() == "new file\n", "Content should match"

    e2e.narrate("Stash with untracked test completed ✓")


@pytest.mark.order(29)
@pytest.mark.e2e_gui
def test_w29_stash_clear(
    e2e: E2EApp,
    toni: Developer,
):
    """W29.6: Clear all stashes at once."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository with multiple stashes for clear test")

    repo_path = toni.init_local_repo("stash-clear-test")
    inspector = GitInspector(repo_path)

    # Baseline
    (repo_path / "file.txt").write_text("base\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Base")

    # Create several stashes
    for i in range(1, 4):
        (repo_path / "file.txt").write_text(f"version {i}\n")
        inspector._git("stash", "push", "-m", f"Stash {i}")

    # === TEST: Clear all stashes ===
    e2e.narrate("Test: Clear all stashes")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Verify stashes exist
    stash_list = inspector._git("stash", "list")
    stash_count = len([line for line in stash_list.split("\n") if line.strip()])
    assert stash_count == 3, f"Should have 3 stashes before clear, got {stash_count}"

    # Clear all stashes
    inspector._git("stash", "clear")
    e2e.refresh()
    e2e.wait(0.3)

    # === VERIFICATION: All stashes cleared ===
    e2e.narrate("Verification: All stashes removed")

    # Verify no stashes remain
    stash_list = inspector._git("stash", "list")
    assert stash_list.strip() == "", f"No stashes should remain, got:\n{stash_list}"

    e2e.narrate("Stash clear test completed ✓")
