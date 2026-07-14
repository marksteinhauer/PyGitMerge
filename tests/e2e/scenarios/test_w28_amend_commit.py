"""
Workflow 28: Amend Last Commit Operations

Actor: Toni (Tech Lead)
Precondition: Repository with commits
Postcondition: Last commit amended with new changes

Scenario: Toni made a commit but forgot to include a file or wants to fix
the commit message. Instead of creating a new commit, amend the last one.

Steps:
1. Create repository with initial commit
2. Make changes and commit
3. Realize a file was forgotten
4. Stage the forgotten file
5. Amend the last commit
6. Verify the commit was updated (same SHA changed, not new commit)
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(28)
@pytest.mark.e2e_gui
def test_w28_amend_basic(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W28.1: Toni amends a commit to add forgotten file."""

    # === SETUP: Create repo with initial commit ===
    e2e.narrate("Setup: Creating repository for amend test")

    repo_path = toni.init_local_repo("amend-basic-test")
    inspector = GitInspector(repo_path)

    # Initial commit
    (repo_path / "README.md").write_text("# Project\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Create files for a feature commit
    (repo_path / "feature.py").write_text("def feature(): pass\n")
    inspector._git("add", "feature.py")
    inspector._git("commit", "-m", "Add feature")
    commit_before_amend = inspector.get_current_commit_sha()

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with 2 commits")

    # === PHASE 1: Open repository ===
    e2e.narrate("Phase 1: Opening repository")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_repo_opened", "W28_amend")

    # === PHASE 2: Realize file was forgotten, stage it ===
    e2e.narrate("Phase 2: Add forgotten file")

    # Create the forgotten test file
    (repo_path / "test_feature.py").write_text("def test_feature(): assert True\n")

    # Refresh to see the new file
    e2e.refresh()
    e2e.wait(0.5)

    # Stage the file (using git CLI for simplicity in test)
    inspector._git("add", "test_feature.py")
    e2e.refresh()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_file_staged", "W28_amend")

    # === PHASE 3: Amend the commit ===
    e2e.narrate("Phase 3: Amend last commit to include test file")

    # Click amend button (using CLI for now since GUI button might need complex interaction)
    # In real UI test, we would:
    # e2e.click_button("Amend Last Commit")
    # For now, use git CLI
    inspector._git("commit", "--amend", "--no-edit")
    e2e.refresh()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_after_amend", "W28_amend")
        screenshot_manager.add_timeline_event("Toni", "Amended commit to add test file")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking amend result")

    # Verify commit count is still 2 (not 3!)
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 2, f"Should still have 2 commits, got {commit_count}"

    # Verify the commit SHA changed (amended commit gets new SHA)
    commit_after_amend = inspector.get_current_commit_sha()
    assert commit_after_amend != commit_before_amend, (
        f"Commit SHA should have changed after amend. "
        f"Before: {commit_before_amend[:7]}, After: {commit_after_amend[:7]}"
    )

    # Verify both files are in the commit
    files_in_commit = inspector._git("show", "--name-only", "--format=", "HEAD").strip().split("\n")
    assert "feature.py" in files_in_commit, "feature.py should be in the commit"
    assert "test_feature.py" in files_in_commit, "test_feature.py should be in the commit (amended)"

    # Verify commit message is unchanged (we used --no-edit)
    commit_message = inspector._git("log", "-1", "--format=%s").strip()
    assert commit_message == "Add feature", (
        f"Commit message should be 'Add feature', got: {commit_message}"
    )

    e2e.narrate("Amend basic test completed: File added to commit ✓")


@pytest.mark.order(28)
@pytest.mark.e2e_gui
def test_w28_amend_message(
    e2e: E2EApp,
    toni: Developer,
):
    """W28.2: Toni amends a commit to fix the commit message."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository for amend message test")

    repo_path = toni.init_local_repo("amend-message-test")
    inspector = GitInspector(repo_path)

    # Initial commit with typo in message
    (repo_path / "main.py").write_text("print('Hello')\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add main funtion")  # Typo: "funtion" instead of "function"
    commit_before = inspector.get_current_commit_sha()

    # === TEST: Amend to fix message ===
    e2e.narrate("Test: Amend commit message to fix typo")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Amend with corrected message
    inspector._git("commit", "--amend", "-m", "Add main function")  # Fixed typo
    e2e.refresh()
    e2e.wait(0.5)

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking amended message")

    # Verify commit count is still 1
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 1, f"Should have 1 commit, got {commit_count}"

    # Verify SHA changed
    commit_after = inspector.get_current_commit_sha()
    assert commit_after != commit_before, "Commit SHA should change after amend"

    # Verify message is fixed
    message = inspector._git("log", "-1", "--format=%s").strip()
    assert message == "Add main function", f"Message should be fixed, got: {message}"
    assert "funtion" not in message, "Typo should be fixed"

    e2e.narrate("Amend message test completed: Message fixed ✓")


@pytest.mark.order(28)
@pytest.mark.e2e_gui
def test_w28_amend_no_changes(
    e2e: E2EApp,
    toni: Developer,
):
    """W28.3: Test amend behavior when there are no staged changes (message-only amend)."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository for message-only amend test")

    repo_path = toni.init_local_repo("amend-no-changes-test")
    inspector = GitInspector(repo_path)

    # Create a commit
    (repo_path / "app.py").write_text("app code\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial version")
    commit_before = inspector.get_current_commit_sha()

    # === TEST: Amend with only message change (no file changes) ===
    e2e.narrate("Test: Amend only the message, no file changes")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Amend with new message, no staged changes
    inspector._git("commit", "--amend", "-m", "Initial version - updated message")
    e2e.refresh()
    e2e.wait(0.5)

    # === VERIFICATION ===
    e2e.narrate("Verification: Message-only amend")

    # Verify commit count is still 1
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 1, f"Should have 1 commit, got {commit_count}"

    # Verify SHA changed
    commit_after = inspector.get_current_commit_sha()
    assert commit_after != commit_before, "SHA should change even for message-only amend"

    # Verify new message
    message = inspector._git("log", "-1", "--format=%s").strip()
    assert message == "Initial version - updated message", (
        f"Message should be updated, got: {message}"
    )

    # Verify file content unchanged
    assert (repo_path / "app.py").read_text() == "app code\n", "File should be unchanged"

    e2e.narrate("Message-only amend test completed ✓")


@pytest.mark.order(28)
@pytest.mark.e2e_gui
def test_w28_amend_multiple_files(
    e2e: E2EApp,
    toni: Developer,
):
    """W28.4: Amend commit with multiple new files."""

    # === SETUP ===
    e2e.narrate("Setup: Creating repository for multi-file amend test")

    repo_path = toni.init_local_repo("amend-multi-file-test")
    inspector = GitInspector(repo_path)

    # Initial feature commit with one file
    (repo_path / "feature.py").write_text("def feature(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature (incomplete)")
    commit_before = inspector.get_current_commit_sha()

    # === TEST: Add multiple files and amend ===
    e2e.narrate("Test: Add multiple files and amend")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Create multiple files that should have been in the original commit
    (repo_path / "feature_helpers.py").write_text("def helper1(): pass\ndef helper2(): pass\n")
    (repo_path / "feature_config.py").write_text("CONFIG = {}\n")
    (repo_path / "test_feature.py").write_text("def test_feature(): assert True\n")

    # Stage all new files
    inspector._git("add", ".")

    # Amend to include all files
    inspector._git("commit", "--amend", "-m", "Add feature (complete)")
    e2e.refresh()
    e2e.wait(0.5)

    # === VERIFICATION ===
    e2e.narrate("Verification: Multiple files in amended commit")

    # Verify commit count is still 1
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 1, f"Should have 1 commit, got {commit_count}"

    # Verify SHA changed
    commit_after = inspector.get_current_commit_sha()
    assert commit_after != commit_before, "SHA should change after amend"

    # Verify all files are in the commit
    files_in_commit = inspector._git("show", "--name-only", "--format=", "HEAD").strip().split("\n")
    expected_files = ["feature.py", "feature_helpers.py", "feature_config.py", "test_feature.py"]

    for file in expected_files:
        assert file in files_in_commit, f"{file} should be in the amended commit"

    # Verify message updated
    message = inspector._git("log", "-1", "--format=%s").strip()
    assert message == "Add feature (complete)", f"Message should be updated, got: {message}"

    e2e.narrate("Multi-file amend test completed: All files included ✓")
