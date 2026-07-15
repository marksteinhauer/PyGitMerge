# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Error handling utilities for PyGitMerge.

Provides user-friendly error messages and recovery suggestions.
"""

import logging
from collections.abc import Callable
from functools import wraps
from typing import Any

from PyQt6.QtWidgets import QMessageBox, QWidget

from pygitmerge.core.exceptions import (
    BranchAlreadyExistsError,
    BranchNotFoundError,
    GitOperationError,
    InvalidConfigError,
    InvalidRepositoryError,
    MergeConflictError,
    NoMergeInProgressError,
    NoRebaseInProgressError,
    NothingToCommitError,
    PyGitMergeError,
    RebaseConflictError,
    RepositoryNotFoundError,
)

logger = logging.getLogger(__name__)


# User-friendly error messages with recovery suggestions
ERROR_MESSAGES = {
    RepositoryNotFoundError: {
        "title": "Repository Not Found",
        "message": "The specified path is not a Git repository.",
        "suggestion": "Please select a folder that contains a .git directory, or clone a repository first.",
    },
    InvalidRepositoryError: {
        "title": "Invalid Repository",
        "message": "The Git repository appears to be corrupted or invalid.",
        "suggestion": "Try running 'git fsck' in the repository to check for issues, "
        "or re-clone the repository.",
    },
    BranchNotFoundError: {
        "title": "Branch Not Found",
        "message": "The requested branch does not exist.",
        "suggestion": "Make sure you typed the branch name correctly. "
        "You can create a new branch using Git > New Branch.",
    },
    BranchAlreadyExistsError: {
        "title": "Branch Already Exists",
        "message": "A branch with this name already exists.",
        "suggestion": "Choose a different name for your new branch, "
        "or delete the existing branch first.",
    },
    MergeConflictError: {
        "title": "Merge Conflicts",
        "message": "The merge resulted in conflicts that need to be resolved.",
        "suggestion": "Use the Merge Resolution window to resolve conflicts, "
        "then complete the merge.",
    },
    NoMergeInProgressError: {
        "title": "No Merge In Progress",
        "message": "There is no merge operation currently in progress.",
        "suggestion": "Start a new merge using Git > Merge Branch.",
    },
    RebaseConflictError: {
        "title": "Rebase Conflicts",
        "message": "The rebase resulted in conflicts that need to be resolved.",
        "suggestion": "Resolve the conflicts, stage the changes, " "then continue the rebase.",
    },
    NoRebaseInProgressError: {
        "title": "No Rebase In Progress",
        "message": "There is no rebase operation currently in progress.",
        "suggestion": "Start a new rebase using Git > Rebase.",
    },
    NothingToCommitError: {
        "title": "Nothing to Commit",
        "message": "There are no staged changes to commit.",
        "suggestion": "Stage your changes first using the Changes view, "
        "then try committing again.",
    },
    InvalidConfigError: {
        "title": "Configuration Error",
        "message": "There is a problem with your Git configuration.",
        "suggestion": "Check your .gitconfig file or run 'git config --list' "
        "to review your settings.",
    },
}


def get_error_info(exception: Exception) -> dict:
    """
    Get user-friendly error information for an exception.

    Args:
        exception: The exception to get info for

    Returns:
        Dict with 'title', 'message', and 'suggestion' keys
    """
    exc_type = type(exception)

    # Check for exact type match
    if exc_type in ERROR_MESSAGES:
        info = ERROR_MESSAGES[exc_type].copy()
        # Add specific details from exception if available
        if hasattr(exception, "path"):
            info["message"] += f"\n\nPath: {exception.path}"
        if hasattr(exception, "branch_name"):
            info["message"] += f"\n\nBranch: {exception.branch_name}"
        if hasattr(exception, "conflicts") and exception.conflicts:
            info["message"] += f"\n\nConflicts: {len(exception.conflicts)} file(s)"
        return info

    # Check for base class matches
    for exc_class, info in ERROR_MESSAGES.items():
        if isinstance(exception, exc_class):
            return info.copy()

    # Default for GitOperationError
    if isinstance(exception, GitOperationError):
        return {
            "title": "Git Operation Failed",
            "message": str(exception),
            "suggestion": "Check the error message for details. "
            "If the problem persists, try running the git command manually.",
        }

    # Default for any PyGitMergeError
    if isinstance(exception, PyGitMergeError):
        return {
            "title": "Error",
            "message": str(exception),
            "suggestion": "Please try again or check the application logs for more details.",
        }

    # Default for unknown exceptions
    return {
        "title": "Unexpected Error",
        "message": f"An unexpected error occurred: {exception}",
        "suggestion": "Please report this issue with the error details.",
    }


def show_error(parent: QWidget | None, exception: Exception, log: bool = True) -> None:
    """
    Show a user-friendly error dialog for an exception.

    Args:
        parent: Parent widget for the dialog
        exception: The exception to show
        log: Whether to log the exception
    """
    if log:
        logger.exception("Error occurred", exc_info=exception)

    info = get_error_info(exception)

    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Icon.Warning)
    msg.setWindowTitle(info["title"])
    msg.setText(info["message"])
    msg.setInformativeText(info["suggestion"])
    msg.setDetailedText(str(exception))
    msg.exec()


def show_critical_error(parent: QWidget | None, exception: Exception, log: bool = True) -> None:
    """
    Show a critical error dialog that may require application restart.

    Args:
        parent: Parent widget for the dialog
        exception: The exception to show
        log: Whether to log the exception
    """
    if log:
        logger.critical("Critical error occurred", exc_info=exception)

    info = get_error_info(exception)

    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Icon.Critical)
    msg.setWindowTitle(f"Critical: {info['title']}")
    msg.setText(info["message"])
    msg.setInformativeText(
        "This error may require restarting the application.\n\n" + info["suggestion"]
    )
    msg.setDetailedText(str(exception))
    msg.exec()


def handle_errors(
    title: str = "Error",
    show_dialog: bool = True,
    parent_getter: Callable | None = None,
    log: bool = True,
):
    """
    Decorator for handling exceptions in methods.

    Args:
        title: Title for error dialog
        show_dialog: Whether to show error dialog
        parent_getter: Function to get parent widget (e.g., lambda self: self)
        log: Whether to log exceptions

    Example:
        @handle_errors(title="Load Failed", parent_getter=lambda self: self)
        def load_data(self):
            ...
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except PyGitMergeError as e:
                if log:
                    logger.exception(f"Error in {func.__name__}")
                if show_dialog:
                    parent = None
                    if parent_getter and args:
                        parent = parent_getter(args[0])
                    show_error(parent, e, log=False)
                return None
            except Exception as e:
                if log:
                    logger.exception(f"Unexpected error in {func.__name__}")
                if show_dialog:
                    parent = None
                    if parent_getter and args:
                        parent = parent_getter(args[0])
                    show_error(parent, e, log=False)
                return None

        return wrapper

    return decorator


class ErrorContext:
    """
    Context manager for error handling with automatic recovery suggestions.

    Example:
        with ErrorContext(self, "Loading commits"):
            commits = git_wrapper.list_commits()
    """

    def __init__(
        self,
        parent: QWidget | None,
        operation: str,
        show_dialog: bool = True,
        reraise: bool = False,
    ):
        self.parent = parent
        self.operation = operation
        self.show_dialog = show_dialog
        self.reraise = reraise
        self.exception: Exception | None = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_val is not None:
            self.exception = exc_val
            logger.exception(f"Error during {self.operation}")

            if self.show_dialog:
                show_error(self.parent, exc_val, log=False)

            if self.reraise:
                return False  # Re-raise exception

            return True  # Suppress exception
        return False


def confirm_destructive_action(
    parent: QWidget | None, title: str, message: str, details: str = ""
) -> bool:
    """
    Show a confirmation dialog for destructive actions.

    Args:
        parent: Parent widget
        title: Dialog title
        message: Main message
        details: Additional details

    Returns:
        True if user confirmed, False otherwise
    """
    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Icon.Warning)
    msg.setWindowTitle(title)
    msg.setText(message)
    if details:
        msg.setInformativeText(details)
    msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    msg.setDefaultButton(QMessageBox.StandardButton.No)

    return msg.exec() == QMessageBox.StandardButton.Yes
