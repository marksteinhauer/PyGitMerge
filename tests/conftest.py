"""
Pytest configuration and fixtures.
"""

import os
import tempfile

# Isolate git configuration so the developer's / CI's / system's global git
# settings cannot leak into tests. Without this, things like url.insteadOf
# rewrites, core.autocrlf, commit hooks or init.defaultBranch make tests
# non-deterministic across machines (BUG-P9). Point the overrides at a real
# empty file (libgit2 ignores os.devnull) and set them BEFORE importing pygit2,
# since libgit2 resolves the global config path on first use.
_GIT_ISOLATION_DIR = os.path.join(tempfile.gettempdir(), "pygitmerge-git-isolation")
os.makedirs(_GIT_ISOLATION_DIR, exist_ok=True)
_EMPTY_GITCONFIG = os.path.join(_GIT_ISOLATION_DIR, "gitconfig")
if not os.path.exists(_EMPTY_GITCONFIG):
    open(_EMPTY_GITCONFIG, "w").close()
os.environ["GIT_CONFIG_GLOBAL"] = _EMPTY_GITCONFIG
os.environ["GIT_CONFIG_SYSTEM"] = _EMPTY_GITCONFIG
# libgit2 (pygit2) reads $HOME/.gitconfig directly and ignores
# GIT_CONFIG_GLOBAL, so also redirect HOME to a git-less directory. QSettings
# uses XDG_CONFIG_HOME (kept on the real config path) so app settings tests are
# unaffected.
os.environ.setdefault("XDG_CONFIG_HOME", os.path.join(os.path.expanduser("~"), ".config"))
os.environ["HOME"] = _GIT_ISOLATION_DIR
os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")

from collections.abc import Generator  # noqa: E402
from pathlib import Path  # noqa: E402
from unittest.mock import patch  # noqa: E402

import pygit2  # noqa: E402
import pytest  # noqa: E402

# IMPORTANT: QWebEngineWidgets must be imported BEFORE QApplication is created
# This is required for the WebView-based git graph visualization in tests
try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
except ImportError:
    pass  # WebEngine not available

from PyQt6.QtWidgets import QApplication, QDialog, QMessageBox


def wait_for_repository_load(window, timeout: float = 5.0) -> bool:
    """
    Wait for async repository loading to complete.

    Args:
        window: MainWindow instance
        timeout: Maximum time to wait in seconds

    Returns:
        True if repository loaded successfully, False if timeout
    """
    import time

    start = time.time()
    while time.time() - start < timeout:
        QApplication.processEvents()
        if window._repository is not None:
            # Give it a bit more time for UI to update
            for _ in range(10):
                QApplication.processEvents()
                time.sleep(0.01)
            return True
        time.sleep(0.05)
    return False


@pytest.fixture(autouse=True)
def mock_training_dialog():
    """
    Automatically reject the TrainingDialog to prevent it from blocking tests.

    The training dialog is modal (uses exec()) and would block the test process.
    This fixture makes it return Rejected immediately, as if the user clicked "Later".
    """
    with patch(
        "pygitmerge.ui.training_dialog.TrainingDialog.exec",
        return_value=QDialog.DialogCode.Rejected,
    ):
        yield


@pytest.fixture(autouse=True)
def mock_message_boxes():
    """
    Automatically mock all QMessageBox dialogs to prevent them from blocking tests.

    This fixture runs automatically for all tests (autouse=True).
    """
    with (
        patch.object(QMessageBox, "information", return_value=QMessageBox.StandardButton.Ok),
        patch.object(QMessageBox, "warning", return_value=QMessageBox.StandardButton.Ok),
        patch.object(QMessageBox, "critical", return_value=QMessageBox.StandardButton.Ok),
        patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes),
    ):
        yield


@pytest.fixture(autouse=True)
def mock_open_logs_folder():
    """
    Automatically mock _open_logs_folder to prevent opening file manager during tests.

    This prevents 'Open Logs Folder' from launching xdg-open/Dolphin.
    """
    with patch(
        "pygitmerge.ui.settings.advanced_page.AdvancedSettingsPage._open_logs_folder",
        return_value=None,
    ):
        yield


@pytest.fixture(autouse=True)
def _validate_git_commands_in_tests(monkeypatch):
    """Automatically validate ALL generated git commands during tests.

    Monkeypatches format_command_with_args() so that every generated
    git command is validated. If a command has issues (e.g. duplicate flags),
    the test fails immediately with a clear error message.

    This catches bugs like "git tag -d -d v1.0" across ALL tests,
    not just the dedicated CLI validity test.
    """
    from pygitmerge.ui import git_command_explainer

    original_fn = git_command_explainer.format_command_with_args

    def _validating_format(command, args=None):
        result = original_fn(command, args)
        issues = git_command_explainer.validate_git_command(result)
        if issues:
            raise AssertionError(
                f"Invalid git command generated!\n"
                f"  Operation: {command}\n"
                f"  Args:      {args}\n"
                f"  Command:   {result}\n"
                f"  Issues:    {'; '.join(issues)}"
            )
        return result

    monkeypatch.setattr(git_command_explainer, "format_command_with_args", _validating_format)


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_repo(temp_dir: Path) -> Path:
    """
    Create a mock Git repository for testing.

    Returns:
        Path to the repository
    """
    repo_path = temp_dir / "test_repo"
    repo_path.mkdir()

    # Initialize repository
    repo = pygit2.init_repository(str(repo_path), bare=False)

    # Configure user
    config = repo.config
    config["user.name"] = "Test User"
    config["user.email"] = "test@example.com"

    # Create initial commit
    index = repo.index
    readme_path = repo_path / "README.md"
    readme_path.write_text("# Test Repository\n")

    index.add("README.md")
    index.write()

    tree = index.write_tree()
    author = pygit2.Signature("Test User", "test@example.com")
    committer = author

    repo.create_commit("refs/heads/main", author, committer, "Initial commit", tree, [])

    # Set HEAD to main
    repo.set_head("refs/heads/main")

    return repo_path


@pytest.fixture
def mock_repo_with_branches(mock_repo: Path) -> Path:
    """
    Create a mock repository with multiple branches.

    Returns:
        Path to the repository
    """
    repo = pygit2.Repository(str(mock_repo))

    # Create feature branch
    main_branch = repo.branches.get("main")
    feature_branch = repo.branches.local.create("feature", repo[main_branch.target])

    # Switch to feature branch and make a commit
    repo.checkout(feature_branch)
    repo.set_head("refs/heads/feature")

    feature_file = mock_repo / "feature.txt"
    feature_file.write_text("Feature content\n")

    index = repo.index
    index.read()
    index.add("feature.txt")
    index.write()

    tree = index.write_tree()
    author = pygit2.Signature("Test User", "test@example.com")

    repo.create_commit(
        "refs/heads/feature",
        author,
        author,
        "Add feature",
        tree,
        [repo[feature_branch.target].id],
    )

    # Switch back to main
    repo.checkout(main_branch)
    repo.set_head("refs/heads/main")

    return mock_repo
