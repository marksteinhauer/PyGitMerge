"""
E2E Test: Upstream Rebase Detection and Resolution.

This test simulates the scenario where a colleague force-pushes a rebased branch,
causing the local user's branch to become "orphaned" from the remote history.

Test Flow:
1. Create "remote" bare repo and local working repo
2. Simulate colleague rebasing and force-pushing
3. User fetches - should see warning about upstream rebase
4. User tries to pull - should see resolution dialog
5. User resolves the situation using one of the three options
6. Verify successful resolution

This test can run:
- Interactively (slow mode) for manual verification
- Automatically (fast mode) for CI
"""

import subprocess
import time
from pathlib import Path

import pygit2
import pytest
from PyQt6.QtWidgets import QApplication, QMessageBox

from tests.e2e.framework import (
    Developer,
    E2EApp,
    GitInspector,
    ScreenshotManager,
    UpstreamRebaseDialogHelper,
    get_dialog_helper,
)


def _create_commit(repo: pygit2.Repository, message: str, filename: str = None) -> str:
    """Helper to create a commit in a repository."""
    if filename is None:
        filename = f"file_{message.replace(' ', '_').replace(':', '_')}.txt"

    # Create/modify file
    file_path = Path(repo.workdir) / filename
    file_path.write_text(f"Content for: {message}\n")

    # Stage and commit
    repo.index.add(filename)
    repo.index.write()
    tree = repo.index.write_tree()

    sig = pygit2.Signature("Test User", "test@example.com")
    parents = [repo.head.target] if not repo.head_is_unborn else []

    oid = repo.create_commit("HEAD", sig, sig, message, tree, parents)
    return str(oid)


def _force_push_to_bare(repo: pygit2.Repository, remote_path: Path, branch: str = "main"):
    """Force push a branch to a bare repo using git CLI."""
    result = subprocess.run(
        ["git", "push", "--force", str(remote_path), f"{branch}:{branch}"],
        cwd=repo.workdir,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Force push failed: {result.stderr}")


@pytest.fixture
def upstream_rebase_scenario(tmp_path):
    """
    Set up an upstream rebase (force-push) scenario for E2E testing.

    Creates:
    - A bare "remote" repository
    - A local working repository (user's repo)
    - A "colleague" repository that will force-push

    The scenario simulates:
    1. Shared commits A, B, C on main
    2. Local user adds commit D (local work)
    3. Colleague rebases A→B'→C'→E and force-pushes
    4. Local user's commit D is now "orphaned"

    Returns dict with paths and repos.
    """
    # 1. Create bare "remote"
    remote_path = tmp_path / "remote.git"
    remote_repo = pygit2.init_repository(str(remote_path), bare=True)
    remote_repo.set_head("refs/heads/main")

    # 2. Create local repo
    local_path = tmp_path / "local"
    local_path.mkdir()
    local_repo = pygit2.init_repository(str(local_path), initial_head="main")

    # Configure user
    config = local_repo.config
    config["user.name"] = "Local User"
    config["user.email"] = "local@example.com"
    config["init.defaultBranch"] = "main"

    # Add remote
    local_repo.remotes.create("origin", str(remote_path))

    # Create initial commits (shared history)
    (local_path / "README.md").write_text("# Test Project\n\nShared content.\n")
    local_repo.index.add("README.md")
    local_repo.index.write()
    tree = local_repo.index.write_tree()
    sig = pygit2.Signature("Local User", "local@example.com")
    local_repo.create_commit("HEAD", sig, sig, "Initial commit", tree, [])

    _create_commit(local_repo, "Add feature A")
    _create_commit(local_repo, "Add feature B")

    # Push shared history to remote
    local_repo.remotes["origin"].push(["refs/heads/main:refs/heads/main"])

    # Fetch to get remote refs and set up tracking
    local_repo.remotes["origin"].fetch()
    local_branch = local_repo.branches.get("main")
    local_branch.upstream = local_repo.references.get("refs/remotes/origin/main")

    # 3. Create "colleague" repo
    colleague_path = tmp_path / "colleague"
    colleague_path.mkdir()
    colleague_repo = pygit2.init_repository(str(colleague_path), initial_head="main")

    # Configure colleague
    config = colleague_repo.config
    config["user.name"] = "Colleague"
    config["user.email"] = "colleague@example.com"
    config["init.defaultBranch"] = "main"

    # Add remote and fetch
    colleague_repo.remotes.create("origin", str(remote_path))
    colleague_repo.remotes["origin"].fetch()

    # Create local main branch from origin/main
    remote_main = colleague_repo.references.get("refs/remotes/origin/main")
    colleague_repo.create_branch("main", colleague_repo.get(remote_main.target))
    colleague_repo.checkout(colleague_repo.branches.get("main"))

    # Set tracking
    colleague_branch = colleague_repo.branches.get("main")
    colleague_branch.upstream = remote_main

    return {
        "local_path": local_path,
        "local_repo": local_repo,
        "remote_path": remote_path,
        "colleague_path": colleague_path,
        "colleague_repo": colleague_repo,
    }


def _simulate_colleague_force_push(scenario: dict) -> None:
    """
    Simulate a colleague rebasing and force-pushing.

    The colleague:
    1. Resets to initial commit
    2. Creates new commits with different content
    3. Force-pushes to remote
    """
    colleague_repo = scenario["colleague_repo"]
    remote_path = scenario["remote_path"]

    # Reset to initial commit
    initial_commit = list(colleague_repo.walk(colleague_repo.head.target, pygit2.GIT_SORT_REVERSE))[
        0
    ]

    colleague_repo.reset(initial_commit.id, pygit2.GIT_RESET_HARD)

    # Create new (rebased) commits
    _create_commit(colleague_repo, "Rebased: Add feature A")
    _create_commit(colleague_repo, "Rebased: Add feature B")
    _create_commit(colleague_repo, "Colleague's new feature")

    # Force push
    _force_push_to_bare(colleague_repo, remote_path, "main")


def _add_local_work(scenario: dict) -> str:
    """Add local work that will become orphaned after force-push."""
    local_repo = scenario["local_repo"]
    local_path = scenario["local_path"]

    (local_path / "local_work.txt").write_text("Important local work\n")
    local_repo.index.add("local_work.txt")
    local_repo.index.write()
    tree = local_repo.index.write_tree()
    sig = pygit2.Signature("Local User", "local@example.com")
    oid = local_repo.create_commit(
        "HEAD", sig, sig, "Add local work", tree, [local_repo.head.target]
    )
    return str(oid)


def _dismiss_message_box(confirm: bool = True) -> bool:
    """
    Dismiss the currently active message box.

    Args:
        confirm: If True, click confirm/yes/ok. If False, click cancel/no.

    Returns:
        True if a dialog was dismissed, False otherwise.
    """
    from PyQt6.QtWidgets import QPushButton

    QApplication.processEvents()
    modal = QApplication.activeModalWidget()

    if not isinstance(modal, QMessageBox):
        return False

    # First try standard buttons
    if confirm:
        for btn_type in [QMessageBox.StandardButton.Ok, QMessageBox.StandardButton.Yes]:
            btn = modal.button(btn_type)
            if btn:
                btn.click()
                QApplication.processEvents()
                return True
    else:
        for btn_type in [QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.No]:
            btn = modal.button(btn_type)
            if btn:
                btn.click()
                QApplication.processEvents()
                return True

    # If no standard buttons, find custom buttons by role
    # This handles dialogs created with addButton()
    buttons = modal.findChildren(QPushButton)
    for btn in buttons:
        role = modal.buttonRole(btn)
        if confirm:
            # Click destructive, accept, or yes role buttons
            if role in [
                QMessageBox.ButtonRole.DestructiveRole,
                QMessageBox.ButtonRole.AcceptRole,
                QMessageBox.ButtonRole.YesRole,
            ]:
                btn.click()
                QApplication.processEvents()
                return True
        else:
            # Click reject or no role buttons
            if role in [
                QMessageBox.ButtonRole.RejectRole,
                QMessageBox.ButtonRole.NoRole,
            ]:
                btn.click()
                QApplication.processEvents()
                return True

    return False


def _dismiss_message_boxes(confirm: bool = True, count: int = 5):
    """
    Dismiss multiple message boxes that may appear in sequence.

    Args:
        confirm: If True, click confirm/yes/ok. If False, click cancel/no.
        count: Max number of dialogs to dismiss.
    """
    for _ in range(count):
        if not _dismiss_message_box(confirm):
            break
        time.sleep(0.1)


def _auto_confirm_dialogs(action_func, *args, **kwargs):
    """
    Execute an action that may show blocking dialogs, auto-confirming them.

    Uses QTimer to schedule dialog dismissal before the blocking call.

    Args:
        action_func: The function to call that may show dialogs.
        *args: Arguments to pass to action_func.
        **kwargs: Keyword arguments to pass to action_func.
    """
    from PyQt6.QtCore import QTimer

    def check_and_dismiss():
        _dismiss_message_box(confirm=True)
        # Keep checking for more dialogs
        QTimer.singleShot(100, check_and_dismiss)

    # Start the auto-dismiss timer before calling the action
    QTimer.singleShot(50, check_and_dismiss)

    # Call the action
    action_func(*args, **kwargs)

    # Process remaining events
    for _ in range(10):
        QApplication.processEvents()
        time.sleep(0.05)


# =============================================================================
# INTERACTIVE E2E TESTS
# =============================================================================


@pytest.mark.order(40)
@pytest.mark.e2e_gui
def test_upstream_rebase_full_flow_backup_and_accept(
    e2e: E2EApp,
    upstream_rebase_scenario,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Test the full flow: detect upstream rebase and resolve with backup & accept.

    This is the safest resolution option and the default when local work exists.

    Steps:
    1. Open repository
    2. Add local work
    3. Colleague force-pushes (simulated)
    4. Fetch - see warning
    5. Pull - see resolution dialog
    6. Choose "Backup & Accept"
    7. Verify backup branch created and local matches remote
    """
    local_path = upstream_rebase_scenario["local_path"]
    inspector = GitInspector(local_path)

    # === PHASE 1: Open repository ===
    e2e.narrate("PHASE 1: Open repository")
    e2e.open_repository(local_path)
    e2e.wait(0.5)

    assert inspector.get_current_branch() == "main"
    e2e.narrate(f"Repository opened. Branch: {inspector.get_current_branch()}")

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_initial", "upstream_rebase_flow")
        screenshot_manager.add_timeline_event("Setup", "Repository opened")

    # === PHASE 2: Add local work ===
    e2e.narrate("PHASE 2: Add local work (commit that will be orphaned)")

    local_commit = _add_local_work(upstream_rebase_scenario)
    e2e.refresh()
    e2e.wait(0.3)

    e2e.narrate(f"Local commit created: {local_commit[:7]}")

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "02_local_work", "upstream_rebase_flow")
        screenshot_manager.add_timeline_event("Test", "Local work added")

    # === PHASE 3: Colleague force-pushes ===
    e2e.narrate("PHASE 3: Colleague rebases and force-pushes (simulated externally)")

    _simulate_colleague_force_push(upstream_rebase_scenario)

    e2e.narrate("Colleague has force-pushed. Local branch is now orphaned.")

    if screenshot_manager:
        screenshot_manager.add_timeline_event("Test", "Colleague force-pushed")

    # === PHASE 4: Fetch - detection ===
    e2e.narrate("PHASE 4: Fetch - should detect upstream rebase")

    # Fetch via direct method (more reliable in tests)
    upstream_rebase_scenario["local_repo"].remotes["origin"].fetch()
    e2e.refresh()
    e2e.wait(0.5)

    # Verify detection works
    rebase_info = e2e.window._git_wrapper.detect_upstream_rebase()
    assert rebase_info is not None, "Upstream rebase should be detected after fetch"
    assert rebase_info.is_force_push is True

    e2e.narrate(f"Detection result: {rebase_info.local_commits_ahead} local commits orphaned")
    e2e.narrate(f"Remote has {rebase_info.remote_commits_ahead} new commits")

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_after_fetch", "upstream_rebase_flow")
        screenshot_manager.add_timeline_event("Test", "Upstream rebase detected")

    # === PHASE 5: Show resolution dialog ===
    e2e.narrate("PHASE 5: Show resolution dialog")

    # Show the dialog directly (in real use, this happens on pull attempt)
    from pygitmerge.ui.upstream_rebase_dialog import UpstreamRebaseDialog

    dialog = UpstreamRebaseDialog(rebase_info, parent=e2e.window)
    helper = UpstreamRebaseDialogHelper(dialog)

    # Show dialog non-modally for inspection
    dialog.show()
    e2e.wait(0.5)
    QApplication.processEvents()

    if screenshot_manager:
        screenshot_manager.capture(dialog, "04_resolution_dialog", "upstream_rebase_flow")

    # Verify dialog content
    e2e.narrate(f"Dialog shows: {helper.get_local_commits_count()} local commits")
    e2e.narrate(f"Selected option: {helper.get_selected_option()}")
    e2e.narrate(f"Backup enabled: {helper.is_backup_enabled()}")

    # With local work, default should be "backup_and_accept"
    assert helper.get_selected_option() == "backup_and_accept", (
        "With local work, 'Backup & Accept' should be default"
    )
    assert helper.is_backup_enabled(), "Backup should be enabled by default"

    # === PHASE 6: Resolve ===
    e2e.narrate("PHASE 6: Click Resolve with 'Backup & Accept' option")

    # Close dialog and resolve via controller
    dialog.close()
    e2e.wait(0.3)

    # Resolve directly via controller
    controller = e2e.window._upstream_rebase_controller
    controller._resolve_backup_and_accept(rebase_info)
    e2e.wait(0.5)

    # Dismiss success message
    _dismiss_message_boxes()

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "05_after_resolve", "upstream_rebase_flow")
        screenshot_manager.add_timeline_event("Test", "Resolution complete")

    # === VERIFICATION ===
    e2e.narrate("VERIFICATION: Check results")

    # Check backup branch exists
    branches = [b.name for b in e2e.window._git_wrapper.list_branches()]
    backup_branches = [b for b in branches if "backup" in b.lower()]
    assert len(backup_branches) > 0, "Backup branch should have been created"
    e2e.narrate(f"Backup branch created: {backup_branches[0]}")

    # Check local now matches remote
    local_head = str(upstream_rebase_scenario["local_repo"].head.target)
    remote_ref = upstream_rebase_scenario["local_repo"].references.get("refs/remotes/origin/main")
    remote_head = str(remote_ref.target)
    assert local_head == remote_head, "Local should now match remote"

    e2e.narrate("SUCCESS: Local branch reset to remote, backup preserved")

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "06_final", "upstream_rebase_flow")


@pytest.mark.order(41)
@pytest.mark.e2e_gui
def test_upstream_rebase_accept_remote_no_local_work(
    e2e: E2EApp,
    upstream_rebase_scenario,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Test accept remote when there's no additional local work.

    When local only has the orphaned shared commits (no new work),
    "Accept remote" is the recommended option.

    Steps:
    1. Open repository (don't add local work)
    2. Colleague force-pushes
    3. Fetch
    4. Resolution dialog shows "Accept remote" as default
    5. Verify local matches remote after resolution
    """
    local_path = upstream_rebase_scenario["local_path"]
    inspector = GitInspector(local_path)

    # === Setup ===
    e2e.narrate("Setup: Open repository WITHOUT adding local work")
    e2e.open_repository(local_path)
    e2e.wait(0.5)

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "01_initial", "upstream_rebase_accept")

    # === Colleague force-pushes ===
    e2e.narrate("Colleague force-pushes (no local work to lose)")
    _simulate_colleague_force_push(upstream_rebase_scenario)

    # Fetch
    upstream_rebase_scenario["local_repo"].remotes["origin"].fetch()
    e2e.refresh()
    e2e.wait(0.3)

    # Verify detection
    rebase_info = e2e.window._git_wrapper.detect_upstream_rebase()
    assert rebase_info is not None, "Should detect upstream rebase"

    # Note: Even without NEW local work, the original shared commits are now orphaned
    e2e.narrate(
        f"Detected: {rebase_info.local_commits_ahead} commits orphaned (original shared commits)"
    )

    # === Show dialog ===
    from pygitmerge.ui.upstream_rebase_dialog import UpstreamRebaseDialog

    dialog = UpstreamRebaseDialog(rebase_info, parent=e2e.window)
    helper = UpstreamRebaseDialogHelper(dialog)

    dialog.show()
    e2e.wait(0.3)
    QApplication.processEvents()

    if screenshot_manager:
        screenshot_manager.capture(dialog, "02_dialog", "upstream_rebase_accept")

    e2e.narrate(f"Selected option: {helper.get_selected_option()}")

    # Close and resolve
    dialog.close()
    e2e.wait(0.2)

    # Resolve via accept remote (no backup needed for this test)
    # Note: This may show a confirmation dialog if has_local_work is True
    controller = e2e.window._upstream_rebase_controller
    _auto_confirm_dialogs(controller._resolve_accept_remote, rebase_info, create_backup=False)
    e2e.wait(0.3)

    # === Verify ===
    local_head = str(upstream_rebase_scenario["local_repo"].head.target)
    remote_ref = upstream_rebase_scenario["local_repo"].references.get("refs/remotes/origin/main")
    remote_head = str(remote_ref.target)
    assert local_head == remote_head, "Local should match remote after accept"

    e2e.narrate("SUCCESS: Local branch reset to remote")

    if screenshot_manager:
        screenshot_manager.capture(e2e.window, "03_final", "upstream_rebase_accept")


@pytest.mark.order(42)
@pytest.mark.e2e_gui
def test_upstream_rebase_dialog_cancel(
    e2e: E2EApp,
    upstream_rebase_scenario,
    screenshot_manager: ScreenshotManager | None,
):
    """
    Test that canceling the dialog leaves the repository unchanged.

    Steps:
    1. Set up force-push scenario
    2. Open resolution dialog
    3. Cancel
    4. Verify nothing changed
    """
    local_path = upstream_rebase_scenario["local_path"]

    e2e.narrate("Setup: Create force-push scenario")
    e2e.open_repository(local_path)
    e2e.wait(0.3)

    local_commit = _add_local_work(upstream_rebase_scenario)
    _simulate_colleague_force_push(upstream_rebase_scenario)
    upstream_rebase_scenario["local_repo"].remotes["origin"].fetch()
    e2e.refresh()

    # Record state before dialog
    local_head_before = str(upstream_rebase_scenario["local_repo"].head.target)
    branches_before = set(b.name for b in e2e.window._git_wrapper.list_branches())

    # Show dialog
    rebase_info = e2e.window._git_wrapper.detect_upstream_rebase()
    from pygitmerge.ui.upstream_rebase_dialog import UpstreamRebaseDialog

    dialog = UpstreamRebaseDialog(rebase_info, parent=e2e.window)
    helper = UpstreamRebaseDialogHelper(dialog)

    dialog.show()
    e2e.wait(0.3)

    if screenshot_manager:
        screenshot_manager.capture(dialog, "01_dialog", "upstream_rebase_cancel")

    # Cancel
    e2e.narrate("Click Cancel")
    helper.click_cancel()
    e2e.wait(0.3)

    # Verify nothing changed
    local_head_after = str(upstream_rebase_scenario["local_repo"].head.target)
    branches_after = set(b.name for b in e2e.window._git_wrapper.list_branches())

    assert local_head_before == local_head_after, "HEAD should not change after cancel"
    assert branches_before == branches_after, "No new branches should be created after cancel"

    e2e.narrate("SUCCESS: Cancel left repository unchanged")


@pytest.mark.order(43)
@pytest.mark.e2e_gui
def test_upstream_rebase_detection_api(
    e2e: E2EApp,
    upstream_rebase_scenario,
):
    """
    Test the detection API directly (unit-test style but using E2E infrastructure).

    This is useful for verifying the detection works without GUI interaction.
    """
    local_path = upstream_rebase_scenario["local_path"]

    e2e.narrate("API Test: Detection algorithm")
    e2e.open_repository(local_path)
    e2e.wait(0.3)

    # Before force-push: no detection
    result = e2e.window._git_wrapper.detect_upstream_rebase()
    assert result is None, "Should not detect rebase before force-push"
    e2e.narrate("Before force-push: No detection (correct)")

    # Add local work
    _add_local_work(upstream_rebase_scenario)

    # Colleague force-pushes
    _simulate_colleague_force_push(upstream_rebase_scenario)
    upstream_rebase_scenario["local_repo"].remotes["origin"].fetch()

    # After force-push: should detect
    result = e2e.window._git_wrapper.detect_upstream_rebase()
    assert result is not None, "Should detect rebase after force-push"
    assert result.is_force_push is True
    assert result.local_commits_ahead > 0
    assert result.remote_commits_ahead > 0

    e2e.narrate("After force-push: Detected!")
    e2e.narrate(f"  - is_force_push: {result.is_force_push}")
    e2e.narrate(f"  - reason: {result.reason}")
    e2e.narrate(f"  - local_commits_ahead: {result.local_commits_ahead}")
    e2e.narrate(f"  - remote_commits_ahead: {result.remote_commits_ahead}")
    e2e.narrate(f"  - severity: {result.severity}")
    e2e.narrate(f"  - has_local_work: {result.has_local_work}")

    e2e.narrate("SUCCESS: Detection API works correctly")
