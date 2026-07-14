"""
E2E Testing Framework components.

This module provides the core framework classes for E2E testing:
- E2EApp: Main application controller
- GitInspector: External Git state verification
- Developer: Developer persona management
- ScreenshotManager: Screenshot capture and cleanup
- E2ELogger: Structured logging for GUI coverage tracking
- Dialog Helpers: Helpers for interacting with specific dialogs
- Narrator: Visual feedback during tests
"""

from .developer import BASE_PATH, DEVELOPERS, REMOTE_URL, SCREENSHOTS_PATH, Developer
from .dialog_helpers import (
    ConflictResolutionDialogHelper,
    MergeDialogHelper,
    MergeEditorHelper,
    MergeResolutionWindowHelper,
    RebaseDialogHelper,
    StashDialogHelper,
    UpstreamRebaseDialogHelper,
    get_dialog_helper,
)
from .e2e_app import E2EApp
from .e2e_logger import E2ELogger, get_logger, init_logger, reset_logger
from .git_inspector import GitInspector
from .report_generator import E2EReportGenerator, generate_report_from_session
from .screenshot_manager import ScreenshotManager

__all__ = [
    "E2EApp",
    "GitInspector",
    "Developer",
    "DEVELOPERS",
    "BASE_PATH",
    "REMOTE_URL",
    "SCREENSHOTS_PATH",
    "ScreenshotManager",
    "E2ELogger",
    "get_logger",
    "init_logger",
    "reset_logger",
    "MergeDialogHelper",
    "StashDialogHelper",
    "RebaseDialogHelper",
    "MergeEditorHelper",
    "ConflictResolutionDialogHelper",
    "MergeResolutionWindowHelper",
    "UpstreamRebaseDialogHelper",
    "get_dialog_helper",
    "E2EReportGenerator",
    "generate_report_from_session",
]
