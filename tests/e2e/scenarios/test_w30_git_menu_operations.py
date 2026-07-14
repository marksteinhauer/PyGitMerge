"""
Workflow 30: Git Menu Operations - State-Based Enable/Disable

Actor: Toni (Tech Lead)
Precondition: Repository with branches
Postcondition: All menu items behave correctly based on repository state

Scenario: Toni uses the new structured Git menu (Merge/Rebase/Cherry-Pick submenus)
to perform operations. The menu items should be enabled/disabled based on the
current repository state (NORMAL, MERGING, REBASING, CHERRY_PICKING, DETACHED_HEAD).

Steps:
1. Test Merge submenu in different states
2. Test Rebase submenu in different states
3. Test Cherry-Pick submenu in different states
4. Test state-based enable/disable logic
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.e2e.framework import Developer, E2EApp, GitInspector, ScreenshotManager


@pytest.mark.order(30)
@pytest.mark.e2e_gui
def test_w30_merge_menu_normal_state(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W30.1: Merge menu in NORMAL state - Merge enabled, Continue/Abort disabled."""

    # === SETUP: Create repo with branches ===
    e2e.narrate("Setup: Creating repository with multiple branches")

    repo_path = toni.init_local_repo("merge-menu-normal")
    inspector = GitInspector(repo_path)

    # Main branch with commits
    (repo_path / "README.md").write_text("# Project\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Create feature branch
    inspector._git("checkout", "-b", "feature")
    (repo_path / "feature.py").write_text("def feature(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature")

    # Back to main
    inspector._git("checkout", "main")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with 2 branches (main, feature)")

    # === PHASE 1: Open repository and verify menu state ===
    e2e.narrate("Phase 1: Verify Merge menu in NORMAL state")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)
    # Ensure menu states are updated after repository load
    e2e.refresh()
    e2e.wait(0.3)
    # Explicitly load branches and update operation menu states
    if e2e.window:
        if hasattr(e2e.window, "_load_branches"):
            e2e.window._load_branches()
            e2e.wait(0.1)
        if hasattr(e2e.window, "_update_operation_menu_visibility"):
            e2e.window._update_operation_menu_visibility()
            e2e.wait(0.1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_repo_opened_normal", "W30_merge_menu")

    # === VERIFICATION: Menu states ===
    e2e.narrate("Verification: Checking Merge submenu states")

    assert e2e.window is not None, "Window should be open"

    # In NORMAL state:
    # - action_merge: ENABLED (can start merge, not detached, has other branches)
    # - action_continue_merge: DISABLED (no merge in progress)
    # - action_abort_merge: DISABLED (no merge in progress)

    assert e2e.window.action_merge.isEnabled(), "Merge should be enabled in NORMAL state"
    assert not e2e.window.action_continue_merge.isEnabled(), (
        "Continue Merge should be disabled when no merge in progress"
    )
    assert not e2e.window.action_abort_merge.isEnabled(), (
        "Abort Merge should be disabled when no merge in progress"
    )

    e2e.narrate("✓ Merge menu states correct in NORMAL state")


@pytest.mark.order(30)
@pytest.mark.e2e_gui
def test_w30_merge_menu_merging_with_conflicts(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W30.2: Merge menu in MERGING state with conflicts - Continue/Abort enabled."""

    # === SETUP: Create repo with conflicting branches ===
    e2e.narrate("Setup: Creating repository with conflicting branches")

    repo_path = toni.init_local_repo("merge-menu-conflicts")
    inspector = GitInspector(repo_path)

    # Main branch
    (repo_path / "file.txt").write_text("main content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Feature branch with conflicting change
    inspector._git("checkout", "-b", "feature")
    (repo_path / "file.txt").write_text("feature content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Feature change")

    # Back to main, make conflicting change
    inspector._git("checkout", "main")
    (repo_path / "file.txt").write_text("main updated content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Main change")

    # Start merge (will conflict)
    try:
        inspector._git("merge", "feature")
    except Exception:
        pass  # Expected to fail with conflicts

    # Verify we're in MERGING state
    assert inspector._git("rev-parse", "--verify", "MERGE_HEAD"), "Should be in MERGING state"
    conflicted_files = inspector.get_conflicted_files()
    assert len(conflicted_files) > 0, "Should have conflicts"

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Merge started with conflicts")

    # === PHASE 1: Open repository and verify menu state ===
    e2e.narrate("Phase 1: Verify Merge menu in MERGING state with conflicts")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_merging_with_conflicts", "W30_merge_menu")

    # === VERIFICATION: Menu states ===
    e2e.narrate("Verification: Checking Merge submenu states during merge with conflicts")

    assert e2e.window is not None, "Window should be open"

    # In MERGING state with conflicts:
    # - action_merge: DISABLED (merge already in progress)
    # - action_continue_merge: ENABLED (opens MergeResolutionWindow which handles conflicts)
    # - action_abort_merge: ENABLED (can abort)

    assert not e2e.window.action_merge.isEnabled(), (
        "Merge should be disabled when merge in progress"
    )
    assert e2e.window.action_continue_merge.isEnabled(), (
        "Continue Merge should be enabled during merge (opens resolution window)"
    )
    assert e2e.window.action_abort_merge.isEnabled(), "Abort Merge should be enabled during merge"

    e2e.narrate("✓ Merge menu states correct in MERGING state with conflicts")


@pytest.mark.order(30)
@pytest.mark.e2e_gui
def test_w30_merge_menu_merging_resolved(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W30.3: Merge menu in MERGING state with resolved conflicts - Continue enabled."""

    # === SETUP: Create repo with resolved merge ===
    e2e.narrate("Setup: Creating repository with resolved merge")

    repo_path = toni.init_local_repo("merge-menu-resolved")
    inspector = GitInspector(repo_path)

    # Main branch
    (repo_path / "file.txt").write_text("main content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Feature branch with conflicting change
    inspector._git("checkout", "-b", "feature")
    (repo_path / "file.txt").write_text("feature content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Feature change")

    # Back to main, make conflicting change
    inspector._git("checkout", "main")
    (repo_path / "file.txt").write_text("main updated content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Main change")

    # Start merge (will conflict)
    try:
        inspector._git("merge", "feature")
    except Exception:
        pass  # Expected to fail with conflicts

    # Resolve conflicts manually
    (repo_path / "file.txt").write_text("merged content\n")
    inspector._git("add", "file.txt")

    # Verify conflicts resolved
    conflicted_files = inspector.get_conflicted_files()
    assert len(conflicted_files) == 0, "Conflicts should be resolved"

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Merge conflicts resolved and staged")

    # === PHASE 1: Open repository and verify menu state ===
    e2e.narrate("Phase 1: Verify Merge menu in MERGING state with resolved conflicts")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_merging_resolved", "W30_merge_menu")

    # === VERIFICATION: Menu states ===
    e2e.narrate("Verification: Checking Merge submenu states with resolved conflicts")

    assert e2e.window is not None, "Window should be open"

    # In MERGING state with resolved conflicts:
    # - action_merge: DISABLED (merge already in progress)
    # - action_continue_merge: ENABLED (opens MergeResolutionWindow)
    # - action_abort_merge: ENABLED (can still abort)

    assert not e2e.window.action_merge.isEnabled(), (
        "Merge should be disabled when merge in progress"
    )
    assert e2e.window.action_continue_merge.isEnabled(), (
        "Continue Merge should be enabled when conflicts resolved and staged"
    )
    assert e2e.window.action_abort_merge.isEnabled(), "Abort Merge should be enabled during merge"

    e2e.narrate("✓ Merge menu states correct in MERGING state with resolved conflicts")


@pytest.mark.order(30)
@pytest.mark.e2e_gui
def test_w30_rebase_menu_normal_state(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W30.4: Rebase menu in NORMAL state - Rebase enabled, Continue/Skip/Abort disabled."""

    # === SETUP: Create repo with branches ===
    e2e.narrate("Setup: Creating repository with branches for rebase")

    repo_path = toni.init_local_repo("rebase-menu-normal")
    inspector = GitInspector(repo_path)

    # Main branch
    (repo_path / "README.md").write_text("# Project\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Create feature branch
    inspector._git("checkout", "-b", "feature")
    (repo_path / "feature.py").write_text("def feature(): pass\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add feature")

    # Back to main
    inspector._git("checkout", "main")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with 2 branches for rebase")

    # === PHASE 1: Open repository and verify menu state ===
    e2e.narrate("Phase 1: Verify Rebase menu in NORMAL state")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)
    # Ensure menu states are updated after repository load
    e2e.refresh()
    e2e.wait(0.3)
    # Explicitly load branches and update operation menu states
    if e2e.window:
        if hasattr(e2e.window, "_load_branches"):
            e2e.window._load_branches()
            e2e.wait(0.1)
        if hasattr(e2e.window, "_update_operation_menu_visibility"):
            e2e.window._update_operation_menu_visibility()
            e2e.wait(0.1)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_rebase_normal", "W30_rebase_menu")

    # === VERIFICATION: Menu states ===
    e2e.narrate("Verification: Checking Rebase submenu states")

    assert e2e.window is not None, "Window should be open"

    # In NORMAL state:
    # - action_rebase: ENABLED (can start rebase)
    # - action_rebase_interactive: ENABLED (can start interactive rebase)
    # - action_continue_rebase: DISABLED (no rebase in progress)
    # - action_rebase_skip: DISABLED (no rebase in progress)
    # - action_abort_rebase: DISABLED (no rebase in progress)

    assert e2e.window.action_rebase.isEnabled(), "Rebase should be enabled in NORMAL state"
    assert e2e.window.action_rebase_interactive.isEnabled(), (
        "Interactive Rebase should be enabled in NORMAL state"
    )
    assert not e2e.window.action_continue_rebase.isEnabled(), (
        "Continue Rebase should be disabled when no rebase in progress"
    )
    assert not e2e.window.action_rebase_skip.isEnabled(), (
        "Skip should be disabled when no rebase in progress"
    )
    assert not e2e.window.action_abort_rebase.isEnabled(), (
        "Abort Rebase should be disabled when no rebase in progress"
    )

    e2e.narrate("✓ Rebase menu states correct in NORMAL state")


@pytest.mark.order(30)
@pytest.mark.e2e_gui
def test_w30_cherry_pick_menu_normal_state(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W30.5: Cherry-Pick menu in NORMAL state - Cherry-Pick enabled, Continue/Abort disabled."""

    # === SETUP: Create repo with commits ===
    e2e.narrate("Setup: Creating repository for cherry-pick")

    repo_path = toni.init_local_repo("cherry-pick-menu-normal")
    inspector = GitInspector(repo_path)

    # Main branch
    (repo_path / "README.md").write_text("# Project\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Another commit
    (repo_path / "file.py").write_text("content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Add file")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with commits for cherry-pick")

    # === PHASE 1: Open repository and verify menu state ===
    e2e.narrate("Phase 1: Verify Cherry-Pick menu in NORMAL state")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_cherry_pick_normal", "W30_cherry_pick_menu")

    # === VERIFICATION: Menu states ===
    e2e.narrate("Verification: Checking Cherry-Pick submenu states")

    assert e2e.window is not None, "Window should be open"

    # In NORMAL state:
    # - action_cherry_pick: ENABLED (can start cherry-pick)
    # - action_cherry_pick_continue: DISABLED (no cherry-pick in progress)
    # - action_cherry_pick_abort: DISABLED (no cherry-pick in progress)

    assert e2e.window.action_cherry_pick.isEnabled(), (
        "Cherry-Pick should be enabled in NORMAL state"
    )
    assert not e2e.window.action_cherry_pick_continue.isEnabled(), (
        "Continue Cherry-Pick should be disabled when no cherry-pick in progress"
    )
    assert not e2e.window.action_cherry_pick_abort.isEnabled(), (
        "Abort Cherry-Pick should be disabled when no cherry-pick in progress"
    )

    e2e.narrate("✓ Cherry-Pick menu states correct in NORMAL state")


@pytest.mark.order(30)
@pytest.mark.e2e_gui
def test_w30_detached_head_disables_operations(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W30.6: All operation menus disabled in DETACHED HEAD state."""

    # === SETUP: Create repo and enter detached HEAD ===
    e2e.narrate("Setup: Creating repository and entering DETACHED HEAD")

    repo_path = toni.init_local_repo("detached-head-test")
    inspector = GitInspector(repo_path)

    # Create commits
    (repo_path / "README.md").write_text("# Project\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "First commit")

    (repo_path / "file.py").write_text("content\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Second commit")
    second_commit_sha = inspector.get_current_commit_sha()

    # Go back to first commit (DETACHED HEAD)
    inspector._git("checkout", "HEAD~1")

    # Verify detached HEAD
    assert inspector.is_detached_head(), "Should be in DETACHED HEAD state"

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository in DETACHED HEAD state")

    # === PHASE 1: Open repository and verify menu state ===
    e2e.narrate("Phase 1: Verify all operation menus in DETACHED HEAD state")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_detached_head", "W30_detached_head")

    # === VERIFICATION: Menu states ===
    e2e.narrate("Verification: All operation start actions should be disabled in DETACHED HEAD")

    assert e2e.window is not None, "Window should be open"

    # In DETACHED HEAD state:
    # - All "start" operations should be DISABLED (can't merge/rebase/cherry-pick in detached HEAD)
    # - All "abort" operations should be DISABLED (no operations in progress)

    assert not e2e.window.action_merge.isEnabled(), "Merge should be disabled in DETACHED HEAD"
    assert not e2e.window.action_rebase.isEnabled(), "Rebase should be disabled in DETACHED HEAD"
    assert not e2e.window.action_rebase_interactive.isEnabled(), (
        "Interactive Rebase should be disabled in DETACHED HEAD"
    )
    assert not e2e.window.action_cherry_pick.isEnabled(), (
        "Cherry-Pick should be disabled in DETACHED HEAD"
    )

    e2e.narrate("✓ All operation start actions correctly disabled in DETACHED HEAD")


@pytest.mark.order(30)
@pytest.mark.e2e_gui
def test_w30_no_branches_disables_merge_rebase(
    e2e: E2EApp,
    toni: Developer,
    screenshot_manager: ScreenshotManager | None,
):
    """W30.7: Merge and Rebase disabled when no other branches exist."""

    # === SETUP: Create repo with only one branch ===
    e2e.narrate("Setup: Creating repository with single branch")

    repo_path = toni.init_local_repo("single-branch-test")
    inspector = GitInspector(repo_path)

    # Only main branch
    (repo_path / "README.md").write_text("# Project\n")
    inspector._git("add", ".")
    inspector._git("commit", "-m", "Initial commit")

    # Verify only one branch
    branches = inspector.get_local_branches()
    assert len(branches) == 1, "Should have only one branch"

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Setup", "Repository with single branch")

    # === PHASE 1: Open repository and verify menu state ===
    e2e.narrate("Phase 1: Verify Merge/Rebase disabled with single branch")
    e2e.open_repository(repo_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_single_branch", "W30_single_branch")

    # === VERIFICATION: Menu states ===
    e2e.narrate("Verification: Merge and Rebase should be disabled with only one branch")

    assert e2e.window is not None, "Window should be open"

    # With only one branch:
    # - action_merge: DISABLED (no other branches to merge from)
    # - action_rebase: DISABLED (no other branches to rebase onto)
    # - action_cherry_pick: ENABLED (can still cherry-pick from commits)
    # - action_rebase_interactive: ENABLED (can still do interactive rebase)

    assert not e2e.window.action_merge.isEnabled(), (
        "Merge should be disabled when no other branches"
    )
    assert not e2e.window.action_rebase.isEnabled(), (
        "Rebase should be disabled when no other branches"
    )
    assert e2e.window.action_cherry_pick.isEnabled(), (
        "Cherry-Pick should be enabled (doesn't require branches)"
    )
    assert e2e.window.action_rebase_interactive.isEnabled(), (
        "Interactive Rebase should be enabled (doesn't require other branches)"
    )

    e2e.narrate("✓ Merge/Rebase correctly disabled with single branch")
