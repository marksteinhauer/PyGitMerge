"""
Pytest fixtures for controller unit tests.

Provides mocks for MainWindowProtocol, GitWrapper, and common UI elements
to enable isolated testing of controller logic.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, PropertyMock

import pytest


@pytest.fixture
def mock_logger() -> MagicMock:
    """Create a mock logger."""
    logger = MagicMock()
    logger.info = MagicMock()
    logger.warning = MagicMock()
    logger.error = MagicMock()
    logger.exception = MagicMock()
    logger.debug = MagicMock()
    return logger


@pytest.fixture
def mock_git_wrapper(temp_dir: Path) -> MagicMock:
    """
    Create a comprehensive mock GitWrapper.

    The mock provides commonly used git operations with sensible defaults.
    Tests can override specific behaviors as needed.
    """
    wrapper = MagicMock()
    wrapper.repo_path = temp_dir

    # Branch operations
    wrapper.create_branch = MagicMock()
    wrapper.delete_branch = MagicMock()
    wrapper.rename_branch = MagicMock()
    wrapper.rename_branch_with_remote = MagicMock()
    wrapper.get_branch_tracking_info = MagicMock(return_value=None)
    wrapper.publish_branch = MagicMock()
    wrapper.set_upstream = MagicMock()
    wrapper.unset_upstream = MagicMock()
    wrapper.delete_remote_branch = MagicMock()
    wrapper.list_branches = MagicMock(return_value=[])

    # Commit operations
    wrapper.get_commit = MagicMock(return_value=MagicMock(message="Test commit"))
    wrapper.get_head_sha = MagicMock(return_value="abc1234567890")
    wrapper.get_commit_parent_sha = MagicMock(return_value="def1234567890")
    wrapper.revert_commit = MagicMock(
        return_value=MagicMock(success=True, has_conflicts=False, new_commit_sha="new123")
    )
    wrapper.reset_to_commit = MagicMock()
    wrapper.reword_commit_message = MagicMock()
    wrapper.get_head = MagicMock(return_value=MagicMock(name="main"))

    # File operations
    wrapper.get_file_content_at_commit = MagicMock(return_value="file content")
    wrapper.get_file_content_at_head = MagicMock(return_value="head content")
    wrapper.get_file_content_working = MagicMock(return_value="working content")
    wrapper.get_file_content_staged = MagicMock(return_value="staged content")
    wrapper.get_file_content_at_branch = MagicMock(return_value="branch content")
    wrapper.discard_changes = MagicMock()
    wrapper.get_working_directory_status = MagicMock(return_value=MagicMock(has_changes=False))
    wrapper.has_staged_changes = MagicMock(return_value=False)
    wrapper.get_conflicted_files = MagicMock(return_value=[])

    # Remote operations
    wrapper.fetch = MagicMock(return_value=MagicMock(has_updates=False, summary="No updates"))
    wrapper.pull = MagicMock(
        return_value=MagicMock(
            has_conflicts=False, up_to_date=True, conflicts=[], summary="Up to date"
        )
    )
    wrapper.push = MagicMock(
        return_value=MagicMock(rejected=False, up_to_date=False, summary="Pushed 1 commit")
    )
    wrapper.get_ahead_behind = MagicMock(return_value=(0, 0))

    # Upstream rebase detection (returns None = no rebase detected)
    wrapper.detect_upstream_rebase = MagicMock(return_value=None)

    # Cherry-pick operations
    wrapper.cherry_pick = MagicMock(return_value=MagicMock(success=True, has_conflicts=False))
    wrapper.is_cherry_pick_in_progress = MagicMock(return_value=False)
    wrapper.cherry_pick_continue = MagicMock(
        return_value=MagicMock(success=True, has_conflicts=False)
    )
    wrapper.cherry_pick_abort = MagicMock()
    wrapper.is_commit_reachable_from_head = MagicMock(return_value=False)
    wrapper.is_commit_already_applied = MagicMock(return_value=False)

    # Tag operations
    wrapper.checkout_tag = MagicMock()
    wrapper.create_tag = MagicMock()
    wrapper.delete_tag = MagicMock()
    wrapper.push_tag = MagicMock()
    wrapper.delete_tag_from_remote = MagicMock()
    wrapper.fetch_tag = MagicMock()
    wrapper.push_all_tags = MagicMock(return_value=3)

    # Checkout operations
    wrapper.checkout_commit = MagicMock()
    wrapper.checkout_branch = MagicMock()

    # Merge operations
    wrapper.merge = MagicMock(
        return_value=MagicMock(is_fast_forward=True, has_conflicts=False, success=True)
    )
    wrapper.is_merge_in_progress = MagicMock(return_value=False)
    wrapper.abort_merge = MagicMock()
    wrapper.complete_merge = MagicMock()

    # Rebase operations
    wrapper.is_rebase_in_progress = MagicMock(return_value=False)
    wrapper.rebase = MagicMock(
        return_value=MagicMock(completed=True, has_conflicts=False, message="")
    )
    wrapper.rebase_abort = MagicMock()
    wrapper.rebase_continue = MagicMock(
        return_value=MagicMock(completed=True, has_conflicts=False, message="")
    )
    wrapper.rebase_skip = MagicMock(
        return_value=MagicMock(completed=True, has_conflicts=False, message="")
    )
    wrapper.rebase_execute = MagicMock(
        return_value=MagicMock(completed=True, has_conflicts=False, message="")
    )

    # Repository info
    wrapper.get_repository_info = MagicMock(
        return_value=MagicMock(has_remotes=True, current_branch="main")
    )

    return wrapper


@pytest.fixture
def mock_status_label() -> MagicMock:
    """Create a mock QLabel for status display."""
    label = MagicMock()
    label.setText = MagicMock()
    label.text = MagicMock(return_value="")
    return label


@pytest.fixture
def mock_sync_status_label() -> MagicMock:
    """Create a mock QLabel for sync status display."""
    label = MagicMock()
    label.setText = MagicMock()
    label.text = MagicMock(return_value="")
    return label


@pytest.fixture
def mock_changes_view() -> MagicMock:
    """Create a mock ChangesView."""
    view = MagicMock()
    view.refresh = MagicMock()
    view._on_stage_all = MagicMock()
    view._on_unstage_all = MagicMock()
    view.commit_message = MagicMock()
    view.commit_message.setFocus = MagicMock()
    return view


@pytest.fixture
def mock_files_view() -> MagicMock:
    """Create a mock FilesView."""
    view = MagicMock()
    view.refresh = MagicMock()
    return view


@pytest.fixture
def mock_commit_view() -> MagicMock:
    """Create a mock CommitView."""
    view = MagicMock()
    view.refresh = MagicMock()
    view._unpushed_shas = set()
    return view


@pytest.fixture
def mock_branch_view() -> MagicMock:
    """Create a mock BranchView."""
    view = MagicMock()
    view.refresh = MagicMock()
    return view


@pytest.fixture
def mock_history_view() -> MagicMock:
    """Create a mock HistoryView."""
    view = MagicMock()
    view.refresh = MagicMock()
    return view


@pytest.fixture
def mock_tab_widget() -> MagicMock:
    """Create a mock QTabWidget."""
    widget = MagicMock()
    widget.setCurrentIndex = MagicMock()
    widget.currentIndex = MagicMock(return_value=0)
    return widget


@pytest.fixture
def mock_git_ops_controller() -> MagicMock:
    """Create a mock GitOperationsController for inter-controller calls."""
    controller = MagicMock()
    controller._do_push = MagicMock()
    controller.update_sync_status = MagicMock()
    return controller


@pytest.fixture
def mock_merge_rebase_controller() -> MagicMock:
    """Create a mock MergeRebaseController for inter-controller calls."""
    controller = MagicMock()
    controller.on_merge_branch = MagicMock()
    return controller


@pytest.fixture
def mock_remote_callbacks() -> MagicMock:
    """Create mock remote callbacks."""
    return MagicMock()


@pytest.fixture
def mock_main_window(
    mock_git_wrapper: MagicMock,
    mock_logger: MagicMock,
    mock_status_label: MagicMock,
    mock_sync_status_label: MagicMock,
    mock_changes_view: MagicMock,
    mock_files_view: MagicMock,
    mock_commit_view: MagicMock,
    mock_branch_view: MagicMock,
    mock_history_view: MagicMock,
    mock_tab_widget: MagicMock,
    mock_git_ops_controller: MagicMock,
    mock_merge_rebase_controller: MagicMock,
    mock_remote_callbacks: MagicMock,
) -> MagicMock:
    """
    Create a comprehensive mock MainWindow implementing MainWindowProtocol.

    This fixture provides all the attributes and methods that controllers
    expect from MainWindowProtocol.
    """
    window = MagicMock()

    # Core dependencies
    window._git_wrapper = mock_git_wrapper
    window._remote_callbacks = mock_remote_callbacks
    window._logger = mock_logger

    # UI elements for status updates
    window._status_label = mock_status_label
    window._sync_status_label = mock_sync_status_label

    # State
    window._selected_branch = None
    window._repository = MagicMock(has_remotes=True, current_branch="main")

    # UI widgets
    window._tab_widget = mock_tab_widget
    window._branch_view = mock_branch_view
    window._changes_view = mock_changes_view
    window._commit_view = mock_commit_view
    window._history_view = mock_history_view
    window._files_view = mock_files_view
    window._recent_projects_panel = MagicMock()

    # Controllers (for inter-controller communication)
    window._git_ops_controller = mock_git_ops_controller
    window._merge_rebase_controller = mock_merge_rebase_controller
    window._upstream_rebase_controller = MagicMock()

    # Methods from MainWindowProtocol
    window.repaint = MagicMock()
    window._on_refresh = MagicMock()
    window._load_branches = MagicMock()
    window._load_commits = MagicMock()
    window._update_repository_info = MagicMock()
    window._handle_credential_error = MagicMock()
    window._handle_ssh_passphrase_error = MagicMock()
    window._update_operation_menu_visibility = MagicMock()
    window._on_merge_branch = MagicMock()
    window._on_files_refreshed = MagicMock()

    # Qt widget methods
    window.sender = MagicMock(return_value=None)

    # i18n: tr() should return the string it receives (passthrough for tests)
    window.tr = MagicMock(side_effect=lambda s: s)

    return window


# =========================================================================
# Controller fixtures
# =========================================================================


@pytest.fixture
def branch_controller(mock_main_window: MagicMock) -> Any:
    """Create a BranchController with mock dependencies."""
    from pygitmerge.ui.controllers.branch_controller import BranchController

    return BranchController(mock_main_window)


@pytest.fixture
def commit_controller(mock_main_window: MagicMock) -> Any:
    """Create a CommitController with mock dependencies."""
    from pygitmerge.ui.controllers.commit_controller import CommitController

    return CommitController(mock_main_window)


@pytest.fixture
def git_operations_controller(mock_main_window: MagicMock) -> Any:
    """Create a GitOperationsController with mock dependencies."""
    from pygitmerge.ui.controllers.git_operations_controller import (
        GitOperationsController,
    )

    return GitOperationsController(mock_main_window)


@pytest.fixture
def file_operations_controller(mock_main_window: MagicMock) -> Any:
    """Create a FileOperationsController with mock dependencies."""
    from pygitmerge.ui.controllers.file_operations_controller import (
        FileOperationsController,
    )

    return FileOperationsController(mock_main_window)


@pytest.fixture
def merge_rebase_controller(mock_main_window: MagicMock) -> Any:
    """Create a MergeRebaseController with mock dependencies."""
    from pygitmerge.ui.controllers.merge_rebase_controller import (
        MergeRebaseController,
    )

    return MergeRebaseController(mock_main_window)


@pytest.fixture
def view_compare_controller(mock_main_window: MagicMock) -> Any:
    """Create a ViewCompareController with mock dependencies."""
    from pygitmerge.ui.controllers.view_compare_controller import (
        ViewCompareController,
    )

    return ViewCompareController(mock_main_window)


@pytest.fixture
def conflict_controller(mock_main_window: MagicMock) -> Any:
    """Create a ConflictController with mock dependencies."""
    from pygitmerge.ui.controllers.conflict_controller import ConflictController

    return ConflictController(mock_main_window)


@pytest.fixture
def cherry_pick_controller(mock_main_window: MagicMock) -> Any:
    """Create a CherryPickController with mock dependencies."""
    from pygitmerge.ui.controllers.cherry_pick_controller import CherryPickController

    return CherryPickController(mock_main_window)


@pytest.fixture
def tag_controller(mock_main_window: MagicMock) -> Any:
    """Create a TagController with mock dependencies."""
    from pygitmerge.ui.controllers.tag_controller import TagController

    return TagController(mock_main_window)


@pytest.fixture
def upstream_rebase_controller(mock_main_window: MagicMock) -> Any:
    """Create an UpstreamRebaseController with mock dependencies."""
    from pygitmerge.ui.controllers.upstream_rebase_controller import (
        UpstreamRebaseController,
    )

    return UpstreamRebaseController(mock_main_window)


@pytest.fixture
def checkout_controller(mock_main_window: MagicMock) -> Any:
    """Create a CheckoutController with mock dependencies."""
    from pygitmerge.ui.controllers.checkout_controller import CheckoutController

    return CheckoutController(mock_main_window)
