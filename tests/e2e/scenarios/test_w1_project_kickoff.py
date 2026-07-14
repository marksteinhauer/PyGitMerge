"""
Workflow 1: Project Kickoff

Actor: Toni (Senior Developer)
Precondition: Remote repo is reset to clean state
Postcondition: Complete project with initial commit pushed

Steps:
1. Toni clones the repo
2. Project structure is generated
3. Stage all files
4. Initial commit
5. Push to origin/main
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(1)
@pytest.mark.e2e_gui
def test_w1_project_kickoff(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W1: Toni initializes the project."""

    # === SETUP: Create test repository ===
    e2e.narrate("Setup: Creating test repository for Toni")

    # Initialize local repo for testing (skip remote for unit test)
    repo_path = toni.init_local_repo("order-service")
    inspector = GitInspector(repo_path)

    # Create initial file
    readme = repo_path / "README.md"
    readme.write_text("# Order Service\n\nA sample project for E2E testing.\n")

    # === PHASE 1: Open in GUI ===
    e2e.narrate("Phase 1: Opening repository in GUI")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_repo_opened", "W1_project_kickoff")
        screenshot_manager.add_timeline_event("Toni", "Repository geöffnet")

    # === PHASE 2: Stage files ===
    e2e.narrate("Phase 2: Staging all files")
    e2e.click_tab("Changes")
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_unstaged_files", "W1_project_kickoff")

    e2e.stage_all()
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_staged_files", "W1_project_kickoff")
        screenshot_manager.add_timeline_event("Toni", "Dateien gestaged")

    # === PHASE 3: Initial Commit ===
    e2e.narrate("Phase 3: Creating initial commit")

    commit_message = (
        "Initial commit: Order Service project setup\n\n- Project documentation\n- Basic structure"
    )
    e2e.commit(commit_message)
    e2e.wait(1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "04_after_commit", "W1_project_kickoff")
        screenshot_manager.add_timeline_event("Toni", "Initial commit erstellt")

    # === VERIFICATION ===
    e2e.narrate("Verification: Checking Git state")

    # REVIEWER: Working directory should be clean
    assert inspector.is_clean(), "Working directory should be clean after commit"

    # REVIEWER: Commit should exist
    assert inspector.get_commit_count() >= 1, "At least one commit should exist"

    head = inspector.get_head_commit()
    assert "Initial commit" in head["subject"], "Commit message should contain 'Initial commit'"

    e2e.narrate("✓ Workflow 1 completed: Project initialized")


@pytest.mark.order(1)
@pytest.mark.e2e_gui
def test_w1_verify_file_staging(
    e2e: E2EApp,
    toni: Developer,
):
    """W1 Sub-test: Verify file staging works correctly."""

    # Initialize repo
    repo_path = toni.init_local_repo("staging-test")
    inspector = GitInspector(repo_path)

    # Create multiple files
    (repo_path / "file1.txt").write_text("File 1 content")
    (repo_path / "file2.txt").write_text("File 2 content")
    (repo_path / "subdir").mkdir()
    (repo_path / "subdir" / "file3.txt").write_text("File 3 content")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Verify files are untracked
    status = inspector.get_status()
    assert len(status["untracked"]) >= 3, "Should have at least 3 untracked files"

    # Stage all
    e2e.click_tab("Changes")
    e2e.stage_all()
    e2e.wait(0.5)

    # Verify files are staged
    status = inspector.get_status()
    assert len(status["staged"]) >= 3, "Should have at least 3 staged files"
    assert len(status["untracked"]) == 0, "Should have no untracked files"

    e2e.narrate("✓ File staging verification complete")
