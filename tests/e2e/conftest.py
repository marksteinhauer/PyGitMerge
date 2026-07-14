"""
E2E Test Configuration.

Provides fixtures and configuration for E2E testing.
"""

from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

import pytest

# IMPORTANT: QWebEngineWidgets must be imported BEFORE QApplication is created
# This is required for the WebView-based git graph visualization in tests
try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
except ImportError:
    pass  # WebEngine not available

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication, QDialog, QMessageBox

from .framework import (
    BASE_PATH,
    DEVELOPERS,
    REMOTE_URL,
    SCREENSHOTS_PATH,
    Developer,
    E2EApp,
    E2EReportGenerator,
    ScreenshotManager,
    get_logger,
    init_logger,
    reset_logger,
)

# Log directory
LOGS_PATH = BASE_PATH / "_logs"
DOCS_PATH = Path(__file__).parent.parent.parent / "docs"
SCENARIOS_PATH = Path(__file__).parent / "scenarios"


# Check if display is available for GUI tests
def _has_display() -> bool:
    """Check if a display is available for GUI tests."""
    # Check for X11 or Wayland display
    if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        return True
    # Check for virtual framebuffer
    if os.environ.get("QT_QPA_PLATFORM") == "offscreen":
        return True
    return False


HAS_DISPLAY = _has_display()


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "e2e_gui: marks tests as requiring GUI display")


def pytest_addoption(parser):
    """Add CLI options for E2E tests."""
    parser.addoption(
        "--e2e-speed",
        action="store",
        default="fast",
        choices=["fast", "slow", "step"],
        help="Test speed: fast (CI), slow (Demo), step (Debug)",
    )
    parser.addoption(
        "--e2e-narrate",
        action="store",
        default="console",
        choices=["off", "console", "overlay"],
        help="Narration mode",
    )
    parser.addoption(
        "--e2e-screenshots",
        action="store",
        default="on",
        choices=["off", "on", "each-action"],
        help="Screenshot mode",
    )


def pytest_collection_modifyitems(config, items):
    """Sort tests by workflow number and skip GUI tests if no display."""

    # Skip GUI tests if no display
    if not HAS_DISPLAY:
        skip_gui = pytest.mark.skip(reason="No display available for GUI tests")
        for item in items:
            if item.get_closest_marker("e2e_gui"):
                item.add_marker(skip_gui)

    # Skip remote-access tests unless an explicit remote repository is configured.
    # These tests clone/push against a real Git remote and can never pass without
    # one, so they are opt-in via the PYGITMERGE_E2E_REMOTE_URL environment
    # variable. Without it they skip cleanly for CI and external contributors.
    if not REMOTE_URL:
        skip_remote = pytest.mark.skip(
            reason="Remote tests require PYGITMERGE_E2E_REMOTE_URL to be set"
        )
        for item in items:
            if item.get_closest_marker("remote"):
                item.add_marker(skip_remote)

    def get_order(item):
        # Search for @pytest.mark.order(N)
        for marker in item.iter_markers(name="order"):
            return marker.args[0]

        # Fallback: parse from test name
        name = item.name
        if "_w" in name.lower():
            try:
                num = int(name.lower().split("_w")[1].split("_")[0])
                return num
            except (ValueError, IndexError):
                pass
        return 999

    items.sort(key=get_order)


@pytest.fixture(scope="session")
def e2e_config(request):
    """Get E2E configuration."""
    return {
        "speed": request.config.getoption("--e2e-speed"),
        "narrate": request.config.getoption("--e2e-narrate"),
        "screenshots": request.config.getoption("--e2e-screenshots"),
    }


@pytest.fixture(scope="session")
def e2e_logger():
    """E2E Logger for tracking GUI coverage across the session."""
    logger = init_logger(LOGS_PATH)
    yield logger
    reset_logger()


@pytest.fixture(scope="session")
def screenshot_manager(e2e_config):
    """Screenshot manager for the entire session."""
    if e2e_config["screenshots"] == "off":
        yield None
        return

    manager = ScreenshotManager(SCREENSHOTS_PATH, max_runs=5)
    manager.start_new_run()

    yield manager

    # Generate report
    manager.generate_report()


@pytest.fixture(scope="session")
def e2e(e2e_config, screenshot_manager, e2e_logger):
    """Main E2E app fixture."""
    # Save original settings and configure for testing
    settings = QSettings("PyGitMerge", "PyGitMerge")
    original_theme = settings.value("appearance/theme", "Warm Light")
    original_onboarding = settings.value("onboarding/tour_completed", False, type=bool)
    original_training = settings.value("training/repos_offered", False, type=bool)

    # Set theme to System for consistent testing
    settings.setValue("appearance/theme", "System")
    # Disable onboarding tour and training dialog - they interfere with E2E tests
    settings.setValue("onboarding/tour_completed", True)
    settings.setValue("training/repos_offered", True)
    settings.sync()

    app = E2EApp(
        speed=e2e_config["speed"],
        narrator=None,  # Could add narrator here
        screenshot_manager=screenshot_manager,
    )
    app.start()

    # Disable training dialog offer - it's modal and would block tests.
    # The QSettings flag alone is not reliable because per-test fixtures
    # change XDG_CONFIG_HOME, causing QSettings to read from a fresh location.
    if hasattr(app.window, "_offer_training_repos"):
        app.window._offer_training_repos = lambda: None

    app.process_events()

    yield app

    app.quit()

    # Restore original settings
    settings.setValue("appearance/theme", original_theme)
    settings.setValue("onboarding/tour_completed", original_onboarding)
    settings.setValue("training/repos_offered", original_training)
    settings.sync()  # Ensure settings are written to disk


# === Developer Fixtures ===


@pytest.fixture(scope="session")
def toni() -> Developer:
    """Toni (Senior Developer)."""
    return DEVELOPERS["toni"]


@pytest.fixture(scope="session")
def peter() -> Developer:
    """Peter (Junior Developer)."""
    return DEVELOPERS["peter"]


@pytest.fixture(scope="session")
def maria() -> Developer:
    """Maria (DevOps Engineer)."""
    return DEVELOPERS["maria"]


# === Test Isolation ===


@pytest.fixture(autouse=True)
def isolate_test_environment(tmp_path):
    """
    Each test gets an isolated environment.

    - Own HOME (for .gitconfig)
    - Own XDG_CONFIG_HOME (for app settings)
    - No interference with real user data
    """
    fake_home = tmp_path / "home"
    fake_home.mkdir()

    fake_config = tmp_path / "config"
    fake_config.mkdir()

    # Minimal Git configuration
    gitconfig = fake_home / ".gitconfig"
    gitconfig.write_text("""
[user]
    name = Test User
    email = test@example.com
[init]
    defaultBranch = main
[core]
    autocrlf = false
[safe]
    directory = *
""")

    # Save and set environment variables
    old_env = {
        "HOME": os.environ.get("HOME"),
        "XDG_CONFIG_HOME": os.environ.get("XDG_CONFIG_HOME"),
        "GIT_CONFIG_GLOBAL": os.environ.get("GIT_CONFIG_GLOBAL"),
    }

    os.environ["HOME"] = str(fake_home)
    os.environ["XDG_CONFIG_HOME"] = str(fake_config)
    os.environ["GIT_CONFIG_GLOBAL"] = str(gitconfig)

    # Disable onboarding tour and training dialog in the isolated environment
    # QSettings will use the new XDG_CONFIG_HOME after env vars are set
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("onboarding/tour_completed", True)
    settings.setValue("training/repos_offered", True)
    settings.sync()  # Ensure settings are written to disk

    yield

    # Restore
    for key, value in old_env.items():
        if value is not None:
            os.environ[key] = value
        elif key in os.environ:
            del os.environ[key]


@pytest.fixture(autouse=True)
def clean_qt_state(tmp_path):
    """
    Ensure Qt state is clean between tests.

    Note: We depend on tmp_path to ensure this fixture's cleanup runs BEFORE
    the tmp_path directory is deleted. This prevents race conditions where
    the async repository loader tries to access a deleted directory.
    """
    yield

    app = QApplication.instance()
    if app:
        from PyQt6.QtWidgets import QMainWindow
        from pygitmerge.ui.main_window import MainWindow

        # Wait for any ongoing repository load workers to finish
        # This prevents the temp directory from being deleted while the async worker is still running
        for widget in app.topLevelWidgets():
            if isinstance(widget, MainWindow):
                if hasattr(widget, "_repo_load_worker"):
                    worker = widget._repo_load_worker
                    if worker and worker.isRunning():
                        worker.wait(5000)  # Wait up to 5 seconds

        # Process pending Qt events to allow signal handlers to complete
        # This ensures _finalize_repository_load runs before temp directories are cleaned
        # We process events multiple times to handle any chained signals
        for _ in range(3):
            QApplication.processEvents()

        # Close all open dialogs and windows
        for widget in app.topLevelWidgets():
            if widget.isVisible():
                # Close message boxes (error dialogs, etc.)
                if isinstance(widget, QMessageBox):
                    widget.close()
                # Close dialogs
                elif isinstance(widget, QDialog):
                    widget.reject()
                # Close main windows (like MergeResolutionWindow)
                elif isinstance(widget, QMainWindow):
                    # Check if this is the MergeResolutionWindow
                    if "Resolve Merge Conflicts" in widget.windowTitle():
                        # Force close without confirmation
                        widget.close()
                        # If close() was blocked by closeEvent, hide it
                        if widget.isVisible():
                            widget.hide()
                        QApplication.processEvents()


# === Utility Fixtures ===


@pytest.fixture(autouse=True)
def workflow_boundary(request):
    """Mark workflow boundaries and log test lifecycle."""
    test_name = request.node.name
    print(f"\n=== START: {test_name} ===")

    # Log test start
    logger = get_logger()
    if logger:
        logger.test_start(test_name)

    yield

    # Log test end
    if logger:
        logger.test_end("PASSED")  # Will be overwritten by failure hook if needed

    print(f"=== END: {test_name} ===\n")


def pytest_runtest_makereport(item, call):
    """Error handling: Take screenshot on failure and log."""
    if call.when == "call" and call.excinfo is not None:
        # Test failed
        e2e = item.funcargs.get("e2e")
        screenshot = item.funcargs.get("screenshot_manager")

        if e2e and screenshot and e2e.window:
            screenshot.capture(e2e.window, f"FAILED_{item.name}", "failures")

        # Log test failure - override the "PASSED" that was logged
        logger = get_logger()
        if logger:
            # The test_end already logged PASSED, log a warning
            logger.warning(f"Test {item.name} FAILED: {call.excinfo.typename}")


# === Session-level reporting ===

# Store test results for report generation
_test_results = {
    "timestamp": None,
    "passed": 0,
    "failed": 0,
    "skipped": 0,
    "duration": 0.0,
    "workflows": {},
}
_session_start_time = None


def pytest_sessionstart(session):
    """Called at start of test session."""
    global _session_start_time
    _session_start_time = datetime.now()
    _test_results["timestamp"] = _session_start_time.isoformat()


def pytest_runtest_logreport(report):
    """Called for each test phase (setup, call, teardown)."""
    if report.when == "call":
        # Extract workflow from test name
        wf_match = re.search(r"test_w(\d+)", report.nodeid.lower())
        wf_id = f"W{wf_match.group(1)}" if wf_match else "Other"

        if wf_id not in _test_results["workflows"]:
            _test_results["workflows"][wf_id] = {"count": 0, "passed": 0, "failed": 0}

        _test_results["workflows"][wf_id]["count"] += 1

        if report.passed:
            _test_results["passed"] += 1
            _test_results["workflows"][wf_id]["passed"] += 1
        elif report.failed:
            _test_results["failed"] += 1
            _test_results["workflows"][wf_id]["failed"] += 1
        elif report.skipped:
            _test_results["skipped"] += 1


def pytest_sessionfinish(session, exitstatus):
    """Called at end of test session - generate report."""
    global _session_start_time

    # Calculate duration
    if _session_start_time:
        _test_results["duration"] = (datetime.now() - _session_start_time).total_seconds()

    # Only generate report if we ran E2E tests
    if _test_results["passed"] + _test_results["failed"] == 0:
        return

    # Get logger data
    logger = get_logger()
    logger_data = None
    if logger:
        logger_data = {
            "run_id": logger.run_id,
            "coverage": {
                "gui_actions": logger._action_counts,
                "dialogs_opened": logger._dialog_counts,
                "tabs_visited": logger._tab_counts,
                "menu_items_clicked": logger._menu_clicks,
                "warnings": logger._warnings,
            },
        }

    # Find test files
    test_files = list(SCENARIOS_PATH.glob("test_*.py"))

    # Generate report
    try:
        generator = E2EReportGenerator(LOGS_PATH, DOCS_PATH)
        report_path = generator.generate_report(
            _test_results,
            logger_data=logger_data,
            test_files=test_files,
        )
        print(f"\n📊 E2E Test Report generated: {report_path}")
    except Exception as e:
        print(f"\n⚠️ Failed to generate E2E report: {e}")
