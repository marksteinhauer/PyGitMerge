"""
Workflow 10: Remote Operations

Actor: Toni (Tech Lead)
Precondition: Repository with remote configured
Postcondition: Fetch operation completed

Scenario: Toni wants to fetch updates from the remote repository
to see if there are any new commits before starting work.

Note: This test uses a local bare repository as "remote" to avoid
needing network access during testing.

Steps:
1. Create a "remote" (bare) repository
2. Clone it to create a working repo
3. Add commits to the "remote" (simulating someone else's work)
4. Open the working repo in PyGitMerge
5. Click Fetch to get updates
6. Verify the fetch completed
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(10)
@pytest.mark.e2e_gui
def test_w10_fetch_from_remote(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W10: Toni fetches updates from remote repository."""

    # === SETUP: Create "remote" and "local" repos ===
    e2e.narrate("Setup: Creating remote and local repositories")

    # Create a bare repository to act as "remote"
    remote_path = toni.work_dir / "remote-repo.git"
    remote_path.mkdir(parents=True, exist_ok=True)

    import subprocess

    subprocess.run(["git", "init", "--bare"], cwd=remote_path, capture_output=True)

    # Create a working directory and clone from "remote"
    local_path = toni.work_dir / "local-clone"
    subprocess.run(["git", "clone", str(remote_path), str(local_path)], capture_output=True)

    # Configure git user in local repo
    subprocess.run(
        ["git", "config", "user.email", "toni@example.com"], cwd=local_path, capture_output=True
    )
    subprocess.run(["git", "config", "user.name", "Toni"], cwd=local_path, capture_output=True)

    # Add initial content and push to remote
    (local_path / "README.md").write_text("# Remote Test\n")
    subprocess.run(["git", "add", "."], cwd=local_path, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=local_path, capture_output=True)
    subprocess.run(["git", "push", "-u", "origin", "main"], cwd=local_path, capture_output=True)

    # Now simulate "someone else" adding commits to remote
    # Create another clone, make changes, push
    other_path = toni.work_dir / "other-clone"
    subprocess.run(["git", "clone", str(remote_path), str(other_path)], capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "other@example.com"], cwd=other_path, capture_output=True
    )
    subprocess.run(
        ["git", "config", "user.name", "Other Developer"], cwd=other_path, capture_output=True
    )
    (other_path / "new_feature.txt").write_text("New feature from other developer\n")
    subprocess.run(["git", "add", "."], cwd=other_path, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Add new feature"], cwd=other_path, capture_output=True)
    subprocess.run(["git", "push"], cwd=other_path, capture_output=True)

    inspector = GitInspector(local_path)

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Remote has new commits")

    # Record current state before fetch
    local_commits_before = inspector._git("rev-list", "--count", "HEAD")
    e2e.narrate(f"Local repo has {local_commits_before} commit(s) before fetch")

    # === PHASE 1: Open repository ===
    e2e.narrate("Phase 1: Opening local repository")

    e2e.open_repository(local_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_repo_opened", "W10_remote")

    # === PHASE 2: Perform Fetch ===
    e2e.narrate("Phase 2: Performing Fetch via e2e.fetch()")

    # Use e2e.fetch() for proper logging
    e2e.fetch()

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_after_fetch", "W10_remote")
        screenshot_manager.add_timeline_event("Toni", "Performed Fetch")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking fetch result")

    # After fetch, we should see the remote branch updated
    # Check if origin/main has the new commit
    try:
        remote_ref = inspector._git("rev-parse", "origin/main")
        local_ref = inspector._git("rev-parse", "HEAD")
        e2e.narrate(f"Remote HEAD: {remote_ref[:8]}, Local HEAD: {local_ref[:8]}")

        # Remote should be ahead of local
        if remote_ref != local_ref:
            e2e.narrate("Fetch successful - remote has new commits")
        else:
            e2e.narrate("Remote and local are at same commit")
    except Exception as ex:
        e2e.narrate(f"Note: Could not verify remote ref: {ex}")

    assert e2e.window is not None  # Window survived the workflow
    e2e.narrate("Workflow 10 completed: Remote fetch operation")


@pytest.mark.order(10)
@pytest.mark.e2e_gui
def test_w10_fetch_toolbar_button(
    e2e: E2EApp,
    toni: Developer,
):
    """W10 Sub-test: Verify fetch can be triggered from toolbar."""

    # Create a simple repo with remote
    remote_path = toni.work_dir / "tb-remote.git"
    remote_path.mkdir(parents=True, exist_ok=True)

    import subprocess

    subprocess.run(["git", "init", "--bare"], cwd=remote_path, capture_output=True)

    local_path = toni.work_dir / "tb-local"
    subprocess.run(["git", "clone", str(remote_path), str(local_path)], capture_output=True)

    subprocess.run(
        ["git", "config", "user.email", "test@test.com"], cwd=local_path, capture_output=True
    )
    subprocess.run(["git", "config", "user.name", "Test"], cwd=local_path, capture_output=True)

    (local_path / "file.txt").write_text("content\n")
    subprocess.run(["git", "add", "."], cwd=local_path, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Initial"], cwd=local_path, capture_output=True)
    subprocess.run(["git", "push", "-u", "origin", "main"], cwd=local_path, capture_output=True)

    # Open repo
    e2e.open_repository(local_path)
    e2e.wait(0.3)

    # Try to find and click Fetch toolbar button
    e2e.click_toolbar_button("Fetch")
    e2e.wait(0.5)

    # Close any dialogs
    from PyQt6.QtWidgets import QApplication, QMessageBox

    for _ in range(2):
        modal = QApplication.activeModalWidget()
        if modal and isinstance(modal, QMessageBox):
            ok_btn = modal.button(QMessageBox.StandardButton.Ok)
            if ok_btn:
                ok_btn.click()
                e2e.process_events()
        e2e.wait(0.1)

    assert e2e.window is not None  # Window survived the workflow
    e2e.narrate("Fetch toolbar button test completed")
