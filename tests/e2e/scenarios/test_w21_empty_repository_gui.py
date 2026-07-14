"""
Workflow 21: Empty Repository Dialog (GUI Testing)

Tests the EmptyRepositoryDialog with real repository initialization:
- Dialog appearance on empty repository
- Branch name selection (main, master, custom)
- Initial commit creation
- Push to remote (if configured)
- Preference persistence

NOTE: These tests are skipped by default. To run them:
1. For SSH: Ensure SSH keys are configured (~/.ssh/id_rsa + GitHub)
2. For HTTPS: Set GITHUB_TOKEN environment variable
3. Run with: pytest -m remote

The remote repository must be accessible and writable.
"""

from __future__ import annotations

import time
from pathlib import Path

import pytest
from PyQt6.QtCore import Qt

from tests.e2e.framework import REMOTE_URL, Developer, GitInspector
from tests.e2e.scenarios.test_w19_real_remote_integration import (
    cleanup_remote_repository,
    ensure_repository_initialized,
    has_ssh_access,
)

# Mark all tests in this module as remote
pytestmark = pytest.mark.remote


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_empty_repo_no_remote(toni: Developer, qtbot):
    """W21: EmptyRepositoryDialog appears for local empty repository."""
    from PyQt6.QtCore import QSettings

    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    # Reset QSettings to ensure test isolation
    # Must use same scope as EmptyRepositoryDialog: QSettings("PyGitMerge", "PyGitMerge")
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("repository/default_branch", "main")

    # Initialize empty local repository
    repo_path = toni.init_local_repo("empty-local")
    inspector = GitInspector(repo_path)

    # Verify repository is empty (no commits means get_commit_count raises error)
    try:
        inspector.get_commit_count("HEAD")
        pytest.fail("Should not have commits in empty repo")
    except Exception:
        pass  # Expected - empty repo has no HEAD

    # Open dialog
    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Verify initial state
    assert dialog.radio_main.isChecked()  # main is default
    assert dialog.create_commit_checkbox.isChecked()  # commit is default
    assert dialog.push_checkbox is None  # no remote, no push option

    # Verify branch name
    assert dialog.get_branch_name() == "main"
    assert dialog.should_create_commit() is True

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_select_master_branch(toni: Developer, qtbot):
    """W21: User selects 'master' as default branch."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.init_local_repo("empty-master")

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Select master
    dialog.radio_master.setChecked(True)
    assert dialog.radio_master.isChecked()
    assert dialog.get_branch_name() == "master"

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_custom_branch_name(toni: Developer, qtbot):
    """W21: User enters custom branch name."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.init_local_repo("empty-custom")

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Select custom
    dialog.radio_custom.setChecked(True)
    assert dialog.radio_custom.isChecked()
    assert dialog.custom_branch_input.isEnabled()

    # Enter custom name (clear first in case QSettings pre-populated it)
    dialog.custom_branch_input.clear()
    qtbot.keyClicks(dialog.custom_branch_input, "develop")
    assert dialog.get_branch_name() == "develop"

    # Verify OK button is enabled
    ok_button = dialog.button_box.button(dialog.button_box.StandardButton.Ok)
    assert ok_button.isEnabled()

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_invalid_branch_name(toni: Developer, qtbot):
    """W21: Invalid branch names disable OK button."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.init_local_repo("empty-invalid")

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Select custom
    dialog.radio_custom.setChecked(True)

    # Try invalid characters
    invalid_names = ["branch name", "branch~1", "branch^", "branch:", "branch*"]

    for invalid_name in invalid_names:
        dialog.custom_branch_input.clear()
        qtbot.keyClicks(dialog.custom_branch_input, invalid_name)

        # OK button should be disabled
        ok_button = dialog.button_box.button(dialog.button_box.StandardButton.Ok)
        assert not ok_button.isEnabled(), f"OK should be disabled for '{invalid_name}'"

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_no_initial_commit(toni: Developer, qtbot):
    """W21: User opts out of creating initial commit."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.init_local_repo("empty-no-commit")

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Uncheck create commit
    dialog.create_commit_checkbox.setChecked(False)
    assert not dialog.create_commit_checkbox.isChecked()
    assert dialog.should_create_commit() is False

    # Commit message should be disabled
    assert not dialog.commit_message_input.isEnabled()

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_custom_commit_message(toni: Developer, qtbot):
    """W21: User enters custom commit message."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.init_local_repo("empty-custom-msg")

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Change commit message
    dialog.commit_message_input.clear()
    dialog.commit_message_input.setPlainText("🚀 Start new project")

    assert dialog.get_commit_message() == "🚀 Start new project"

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_with_remote_push_option(toni: Developer, qtbot):
    """W21: Dialog shows push option when remote is configured."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    # Clone remote repo but don't make any commits
    repo_path = toni.clone_remote(REMOTE_URL, "empty-with-remote")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Remove all commits to make it empty
    # (This is a bit contrived, but demonstrates the dialog with remote)
    inspector._git("checkout", "--orphan", "temp")
    inspector._git("rm", "-rf", ".", check=False)

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=True,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Verify push option is available
    assert dialog.push_checkbox is not None
    assert dialog.push_checkbox.isEnabled()
    assert not dialog.push_checkbox.isChecked()  # default is no push

    # Check the push checkbox
    dialog.push_checkbox.setChecked(True)
    assert dialog.should_push() is True

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_push_requires_commit(toni: Developer, qtbot):
    """W21: Push option is disabled when not creating commit."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.clone_remote(REMOTE_URL, "empty-push-no-commit")
    ensure_repository_initialized(repo_path, REMOTE_URL)
    inspector = GitInspector(repo_path)

    # Make repo empty
    inspector._git("checkout", "--orphan", "temp")
    inspector._git("rm", "-rf", ".", check=False)

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=True,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Uncheck create commit
    dialog.create_commit_checkbox.setChecked(False)

    # Push should be disabled and unchecked
    assert not dialog.push_checkbox.isEnabled()
    assert not dialog.push_checkbox.isChecked()

    dialog.close()


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_preferences_persistence(toni: Developer, qtbot):
    """W21: Dialog remembers user preferences across sessions."""
    from PyQt6.QtCore import QSettings

    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.init_local_repo("empty-prefs")

    # Clear existing settings
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.remove("repository/default_branch")
    settings.remove("repository/create_initial_commit")

    # First dialog - set preferences to master + no commit
    dialog1 = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog1)

    dialog1.radio_master.setChecked(True)
    dialog1.create_commit_checkbox.setChecked(False)

    # Accept dialog to save preferences
    qtbot.mouseClick(
        dialog1.button_box.button(dialog1.button_box.StandardButton.Ok),
        Qt.MouseButton.LeftButton,
    )

    # Small delay to ensure settings are written
    time.sleep(0.1)

    # Second dialog - should remember preferences
    dialog2 = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog2)

    assert dialog2.radio_master.isChecked(), "Should remember 'master' preference"
    assert not dialog2.create_commit_checkbox.isChecked(), "Should remember 'no commit' preference"

    dialog2.close()

    # Clean up settings
    settings.remove("repository/default_branch")
    settings.remove("repository/create_initial_commit")


@pytest.mark.order(21)
@pytest.mark.skipif(not has_ssh_access(), reason="SSH access to GitHub not configured")
def test_w21_dialog_accept_creates_values(toni: Developer, qtbot):
    """W21: Dialog returns correct values when accepted."""
    from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

    repo_path = toni.init_local_repo("empty-accept")

    dialog = EmptyRepositoryDialog(
        repo_path=repo_path,
        has_remote=False,
        git_user_name="Test User",
        git_user_email="test@example.com",
    )
    qtbot.addWidget(dialog)

    # Configure: custom branch, custom message
    dialog.radio_custom.setChecked(True)
    qtbot.keyClicks(dialog.custom_branch_input, "feature/init")

    dialog.commit_message_input.clear()
    dialog.commit_message_input.setPlainText("Initialize repository")

    # Verify values before accepting
    assert dialog.get_branch_name() == "feature/init"
    assert dialog.should_create_commit() is True
    assert dialog.get_commit_message() == "Initialize repository"

    # Accept dialog
    qtbot.mouseClick(
        dialog.button_box.button(dialog.button_box.StandardButton.Ok),
        Qt.MouseButton.LeftButton,
    )

    # Dialog should be accepted
    assert dialog.result() == dialog.DialogCode.Accepted
