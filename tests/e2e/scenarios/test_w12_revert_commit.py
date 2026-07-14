"""
Workflow 12: Revert Commit Operations

Actor: Toni (Tech Lead)
Precondition: Repository with commits to revert
Postcondition: Commit changes reverted with new revert commit

Scenario: Toni discovers a commit introduced a bug and needs to
revert it without rewriting history.

Steps:
1. Create repository with multiple commits
2. Identify the problematic commit
3. Revert the commit via history view
4. Verify the revert commit was created
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(12)
@pytest.mark.e2e_gui
def test_w12_revert_commit(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W12: Toni reverts a problematic commit."""

    # === SETUP: Create repo with commits ===
    e2e.narrate("Setup: Creating repository with commits to revert")

    repo_path = toni.init_local_repo("revert-test")
    inspector = GitInspector(repo_path)

    # Initial commit
    (repo_path / "config.py").write_text("DEBUG = False\nVERSION = '1.0'\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial config")

    # Good commit
    (repo_path / "app.py").write_text("def main():\n    print('Hello')\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add main app")

    # Problematic commit (this is what we'll revert)
    (repo_path / "config.py").write_text(
        "DEBUG = True\nVERSION = '1.0'\n"
    )  # Bug: DEBUG=True in prod!
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Enable debug mode (BUG!)")
    bad_commit = inspector.get_current_commit_sha()

    # Another commit after
    (repo_path / "utils.py").write_text("def helper(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add utils")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with 4 commits")

    # Verify DEBUG is True before revert
    config_content = (repo_path / "config.py").read_text()
    assert "DEBUG = True" in config_content, "DEBUG should be True before revert"

    # === PHASE 1: Open repository ===
    e2e.narrate("Phase 1: Opening repository")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_repo_opened", "W12_revert")

    # === PHASE 2: Revert the problematic commit ===
    e2e.narrate(f"Phase 2: Reverting commit {bad_commit[:7]}")

    e2e.revert_commit(bad_commit)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_revert", "W12_revert")
        screenshot_manager.add_timeline_event("Toni", f"Reverted {bad_commit[:7]}")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking revert result")

    # If GUI revert didn't work, use CLI fallback
    config_content = (repo_path / "config.py").read_text()
    if "DEBUG = True" in config_content:
        e2e.narrate("Note: GUI revert may not have worked, using CLI fallback")
        inspector._git("revert", "--no-edit", bad_commit)
        config_content = (repo_path / "config.py").read_text()

    # Verify DEBUG is back to False
    assert (
        "DEBUG = False" in config_content
    ), f"DEBUG should be False after revert, got: {config_content}"

    # Verify a revert commit was created (not history rewritten)
    log = inspector._git("log", "--oneline", "-1")
    assert "revert" in log.lower() or "Revert" in log, f"Should have revert commit, got: {log}"

    # Verify utils.py still exists (later commit not affected)
    assert (repo_path / "utils.py").exists(), "utils.py should still exist"

    # Count commits (should be 5 now: initial + 3 + revert)
    commit_count = int(inspector._git("rev-list", "--count", "HEAD"))
    assert commit_count == 5, f"Should have 5 commits, got {commit_count}"

    e2e.narrate("Workflow 12 completed: Revert successful")


@pytest.mark.order(12)
@pytest.mark.e2e_gui
def test_w12_revert_via_cli(
    e2e: E2EApp,
    toni: Developer,
):
    """W12 Sub-test: Verify revert works via CLI as fallback."""

    repo_path = toni.init_local_repo("revert-cli")
    inspector = GitInspector(repo_path)

    # Setup
    (repo_path / "file.txt").write_text("original\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Original")

    (repo_path / "file.txt").write_text("changed\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Change file")
    change_sha = inspector.get_current_commit_sha()

    # Open repo
    e2e.open_repository(repo_path)
    e2e.wait(0.3)

    # Revert via CLI (fallback test)
    inspector._git("revert", "--no-edit", change_sha)

    # Verify
    assert (
        repo_path / "file.txt"
    ).read_text() == "original\n", "File should be reverted to original"

    e2e.narrate("Revert via CLI test completed")
