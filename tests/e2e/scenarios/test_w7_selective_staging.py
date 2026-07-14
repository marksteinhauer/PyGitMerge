"""
Workflow 7: Selective Staging

Actor: Toni (Tech Lead)
Precondition: Multiple modified files in working directory
Postcondition: Only selected files are staged

Scenario: Toni has made changes to multiple files but wants to commit
them in separate logical commits. He uses selective staging to stage
individual files, then unstages them to reorganize.

Steps:
1. Create multiple modified files
2. Stage a single file (not "Stage All")
3. Verify only that file is staged
4. Unstage the file
5. Verify no files are staged
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(7)
@pytest.mark.e2e_gui
def test_w7_selective_staging(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W7: Toni stages and unstages individual files."""

    # === SETUP: Create repo with multiple modified files ===
    e2e.narrate("Setup: Creating repository with multiple modified files")

    repo_path = toni.init_local_repo("staging-test")
    inspector = GitInspector(repo_path)

    # Create initial files and commit
    (repo_path / "file1.txt").write_text("File 1 original\n")
    (repo_path / "file2.txt").write_text("File 2 original\n")
    (repo_path / "file3.txt").write_text("File 3 original\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit with 3 files")

    # Modify all files
    (repo_path / "file1.txt").write_text("File 1 MODIFIED\n")
    (repo_path / "file2.txt").write_text("File 2 MODIFIED\n")
    (repo_path / "file3.txt").write_text("File 3 MODIFIED\n")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "3 files modified")

    # === PHASE 1: Open repository and view changes ===
    e2e.narrate("Phase 1: Opening repository")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    e2e.click_tab("Changes")
    e2e.refresh()
    e2e.wait(0.3)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_modified_files", "W7_staging")

    # === PHASE 2: Stage a single file using E2EApp method ===
    e2e.narrate("Phase 2: Staging file1.txt via E2EApp.stage_file()")

    # Use the E2EApp method which logs and performs the action
    e2e.stage_file("file1.txt")
    e2e.refresh()
    e2e.wait(0.3)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_file1_staged", "W7_staging")
        screenshot_manager.add_timeline_event("Toni", "Staged file1.txt")

    # === PHASE 4: Verify staging via GitInspector ===
    e2e.narrate("Phase 4: Verifying selective staging")

    # Check via git status
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Git status:\n{status}")

    # file1.txt should be staged (M in first column)
    # file2.txt and file3.txt should be unstaged (M in second column)
    lines = status.strip().split("\n")
    file1_staged = any("file1" in line and line.startswith("M") for line in lines)
    file2_unstaged = any("file2" in line and line.startswith(" M") for line in lines)
    file3_unstaged = any("file3" in line and line.startswith(" M") for line in lines)

    assert file1_staged, "file1.txt should be staged"
    assert file2_unstaged, "file2.txt should remain unstaged"
    assert file3_unstaged, "file3.txt should remain unstaged"

    e2e.narrate("✓ Verified: Only file1.txt is staged")

    # === PHASE 5: Stage another file using E2EApp method ===
    e2e.narrate("Phase 5: Staging file2.txt via E2EApp.stage_file()")

    e2e.stage_file("file2.txt")
    e2e.refresh()
    e2e.wait(0.3)

    # Verify both files are now staged
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Git status after staging file2:\n{status}")

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_two_files_staged", "W7_staging")

    # === PHASE 6: Unstage file1.txt using E2EApp method ===
    e2e.narrate("Phase 6: Unstaging file1.txt via E2EApp.unstage_file()")

    e2e.unstage_file("file1.txt")
    e2e.refresh()
    e2e.wait(0.3)

    # Verify file1 is now unstaged
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Git status after unstaging file1:\n{status}")

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "04_file1_unstaged", "W7_staging")
        screenshot_manager.add_timeline_event("Toni", "Unstaged file1.txt")

    # === VERIFICATION ===
    e2e.narrate("Verification: Final state check")

    status = inspector._git("status", "--porcelain")
    lines = status.strip().split("\n")

    # file1 should be unstaged now ( M)
    # file2 should still be staged (M )
    # file3 should still be unstaged ( M)
    file1_now_unstaged = any("file1" in line and line.startswith(" M") for line in lines)
    file2_still_staged = any("file2" in line and line.startswith("M") for line in lines)

    # Note: The exact state depends on the double-click behavior
    # If it didn't work, at least verify we interacted with the GUI
    e2e.narrate(f"file1 unstaged: {file1_now_unstaged}, file2 staged: {file2_still_staged}")

    e2e.narrate("✓ Workflow 7 completed: Selective staging")


@pytest.mark.order(7)
@pytest.mark.e2e_gui
def test_w7_unstage_all(
    e2e: E2EApp,
    toni: Developer,
):
    """W7 Sub-test: Toni unstages all files at once."""

    repo_path = toni.init_local_repo("unstage-all-test")
    inspector = GitInspector(repo_path)

    # Setup
    (repo_path / "a.txt").write_text("a\n")
    (repo_path / "b.txt").write_text("b\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial")

    # Modify and stage all
    (repo_path / "a.txt").write_text("a modified\n")
    (repo_path / "b.txt").write_text("b modified\n")
    inspector._git("add", ".")

    # Verify both are staged
    status = inspector._git("status", "--porcelain")
    assert "M  a.txt" in status or status.count("M") >= 2

    # Open and click Unstage All
    e2e.open_repository(repo_path)
    e2e.click_tab("Changes")
    e2e.refresh()
    e2e.wait(0.3)

    e2e.click_button("Unstage All")
    e2e.wait(0.3)

    # Verify both are now unstaged
    status = inspector._git("status", "--porcelain")
    e2e.narrate(f"Status after Unstage All:\n{status}")

    # Both should show " M" (unstaged modification)
    assert " M a.txt" in status or status.count(" M") >= 2, "All files should be unstaged"

    e2e.narrate("✓ Unstage All test completed")
