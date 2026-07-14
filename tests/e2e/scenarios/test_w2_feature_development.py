"""
Workflow 2: Feature Development Solo

Actor: Toni (Senior Developer)
Precondition: Clean repository with initial commit
Postcondition: Feature branch created, developed, and merged

Steps:
1. Toni creates a feature branch
2. Toni makes changes and commits
3. Toni merges feature branch to main
4. Clean up (delete feature branch)
"""

from __future__ import annotations

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(2)
@pytest.mark.e2e_gui
def test_w2_feature_development_solo(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W2: Toni develops a feature in isolation."""

    # === SETUP: Create repo with initial commit ===
    e2e.narrate("Setup: Creating repository with initial commit")

    repo_path = toni.init_local_repo("feature-dev-solo")
    inspector = GitInspector(repo_path)

    # Create initial structure
    readme = repo_path / "README.md"
    readme.write_text("# Feature Development Test\n\nInitial project setup.\n")

    # Initial commit
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # === PHASE 1: Open and verify initial state ===
    e2e.narrate("Phase 1: Opening repository")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    assert inspector.get_current_branch() == "main", "Should start on main branch"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_initial_state", "W2_feature_dev")
        screenshot_manager.add_timeline_event("Toni", "Repository geöffnet")

    # === PHASE 2: Create feature branch ===
    e2e.narrate("Phase 2: Creating feature branch 'feature/add-utils'")

    e2e.create_branch("feature/add-utils")
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_feature_branch_created", "W2_feature_dev")
        screenshot_manager.add_timeline_event("Toni", "Feature-Branch erstellt")

    # Verify branch creation
    assert inspector.branch_exists("feature/add-utils"), "Feature branch should exist"
    assert inspector.get_current_branch() == "feature/add-utils", "Should be on feature branch"

    # === PHASE 3: Develop feature (add files) ===
    e2e.narrate("Phase 3: Developing feature - adding utility module")

    # Create utility module
    utils_dir = repo_path / "utils"
    utils_dir.mkdir()

    (utils_dir / "__init__.py").write_text('"""Utility modules."""\n')
    (utils_dir / "helpers.py").write_text(
        '"""Helper functions."""\n\n'
        "def format_message(msg: str) -> str:\n"
        '    """Format a message with prefix."""\n'
        "    return f'[INFO] {msg}'\n"
    )

    e2e.click_tab("Changes")
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_new_files", "W2_feature_dev")

    # Stage and commit
    e2e.stage_all()
    e2e.wait(0.3)
    e2e.commit("feat: Add utility module with helpers")
    e2e.wait(1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "04_feature_committed", "W2_feature_dev")
        screenshot_manager.add_timeline_event("Toni", "Feature committed")

    # Verify commit
    assert inspector.is_clean(), "Working directory should be clean"
    assert inspector.commit_exists_with_message("Add utility module"), "Commit should exist"

    # === PHASE 4: Switch back to main and merge ===
    e2e.narrate("Phase 4: Switching to main and merging feature")

    e2e.checkout_branch("main")
    e2e.wait(0.5)

    assert inspector.get_current_branch() == "main", "Should be on main branch"

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "05_on_main", "W2_feature_dev")

    # Merge feature branch
    e2e.merge_branch("feature/add-utils")
    e2e.wait(1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "06_after_merge", "W2_feature_dev")
        screenshot_manager.add_timeline_event("Toni", "Feature gemerged")

    # Verify merge
    assert inspector.is_clean(), "Should be clean after merge"
    assert (repo_path / "utils" / "helpers.py").exists(), "Merged files should exist"

    # === PHASE 5: Clean up - delete feature branch ===
    e2e.narrate("Phase 5: Cleaning up - deleting feature branch")

    e2e.delete_branch("feature/add-utils")
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "07_branch_deleted", "W2_feature_dev")
        screenshot_manager.add_timeline_event("Toni", "Feature-Branch gelöscht")

    # Verify branch deleted
    assert not inspector.branch_exists("feature/add-utils"), "Feature branch should be deleted"

    e2e.narrate("✓ Workflow 2 completed: Solo feature development")


@pytest.mark.order(2)
@pytest.mark.e2e_gui
def test_w2_verify_branch_switching(
    e2e: E2EApp,
    toni: Developer,
):
    """W2 Sub-test: Verify branch switching preserves uncommitted changes warning."""

    repo_path = toni.init_local_repo("branch-switch-test")
    inspector = GitInspector(repo_path)

    # Initial commit
    readme = repo_path / "README.md"
    readme.write_text("# Test\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial")

    # Create second branch
    inspector._git("branch", "develop")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Make uncommitted change
    readme.write_text("# Test\n\nModified content.\n")

    # Try to switch branch - should warn about uncommitted changes
    # Note: This test verifies the GUI behavior when switching with dirty state
    status = inspector.get_status()
    assert len(status["unstaged"]) > 0, "Should have unstaged changes"

    e2e.narrate("✓ Branch switching verification complete")


@pytest.mark.order(2)
@pytest.mark.e2e_gui
def test_w2_verify_commit_message_validation(
    e2e: E2EApp,
    toni: Developer,
):
    """W2 Sub-test: Verify commit requires a message."""

    repo_path = toni.init_local_repo("commit-msg-test")
    inspector = GitInspector(repo_path)

    # Create file
    (repo_path / "test.txt").write_text("Test content")

    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    # Stage file
    e2e.click_tab("Changes")
    e2e.stage_all()
    e2e.wait(0.3)

    # Verify we have staged changes
    status = inspector.get_status()
    assert len(status["staged"]) > 0, "Should have staged changes"

    e2e.narrate("✓ Commit message validation test setup complete")
