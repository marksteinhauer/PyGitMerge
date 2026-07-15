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
Comprehensive logging configuration for PyGitMerge.

Provides structured logging with:
- Main log: All application events (log_YYYY_MM_DD.log)
- Error log: Exceptions and errors only (log_YYYY_MM_DD_error.log)
- Git log: All Git operations (log_YYYY_MM_DD_git.log)

Logs are stored in platform-appropriate locations:
- Windows: %LOCALAPPDATA%/PyGitMerge/logs
- Linux/macOS: ~/.config/pygitmerge/logs
"""

import logging
import os
import sys
import threading
from datetime import datetime
from pathlib import Path

# Module-level loggers
_main_logger: logging.Logger | None = None
_git_logger: logging.Logger | None = None
_error_logger: logging.Logger | None = None
_logs_dir: Path | None = None

# Thread-local storage for session tracking
_thread_local = threading.local()


def get_logs_dir() -> Path:
    """Get the logs directory path.

    Uses platform-appropriate location:
    - Windows: %LOCALAPPDATA%/PyGitMerge/logs
    - Linux/macOS: ~/.config/pygitmerge/logs
    """
    global _logs_dir
    if _logs_dir is None:
        if sys.platform == "win32":
            # Windows: Use LOCALAPPDATA
            base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
            _logs_dir = base / "PyGitMerge" / "logs"
        else:
            # Linux/macOS: Use XDG config directory
            _logs_dir = Path.home() / ".config" / "pygitmerge" / "logs"
        _logs_dir.mkdir(parents=True, exist_ok=True)
    return _logs_dir


def get_date_stamp() -> str:
    """Get current date stamp for log filenames."""
    return datetime.now().strftime("%Y_%m_%d")


def get_saved_log_level() -> int:
    """
    Get the log level from saved settings.

    Returns:
        Log level integer (e.g., logging.DEBUG, logging.INFO)
    """
    try:
        from PyQt6.QtCore import QSettings

        settings = QSettings("PyGitMerge", "PyGitMerge")
        level_name = settings.value("advanced/log_level", "INFO")

        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR,
        }
        return level_map.get(level_name, logging.INFO)
    except Exception:
        return logging.INFO


def setup_logging(log_level: int | None = None) -> None:
    """
    Setup comprehensive logging with multiple log files.

    Creates three log files:
    - log_YYYY_MM_DD.log: All application events
    - log_YYYY_MM_DD_error.log: Errors and exceptions only
    - log_YYYY_MM_DD_git.log: Git operations

    Args:
        log_level: Minimum log level. If None, reads from settings (default: INFO)
    """
    global _main_logger, _git_logger, _error_logger

    # Use saved setting if no level specified
    if log_level is None:
        log_level = get_saved_log_level()

    logs_dir = get_logs_dir()
    date_stamp = get_date_stamp()

    # Log file paths
    main_log_file = logs_dir / f"log_{date_stamp}.log"
    error_log_file = logs_dir / f"log_{date_stamp}_error.log"
    git_log_file = logs_dir / f"log_{date_stamp}_git.log"

    # Detailed format for file logging
    detailed_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(funcName)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Simple format for console
    console_format = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

    # Git-specific format (includes command details)
    git_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # =========================================================================
    # Main Logger (pygitmerge.*)
    # =========================================================================
    root_logger = logging.getLogger("pygitmerge")
    root_logger.setLevel(log_level)
    root_logger.handlers.clear()

    # Main log file handler (all levels)
    main_file_handler = logging.FileHandler(main_log_file, encoding="utf-8")
    main_file_handler.setLevel(log_level)
    main_file_handler.setFormatter(detailed_format)
    root_logger.addHandler(main_file_handler)

    # Console handler (INFO and above)
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_format)
    root_logger.addHandler(console_handler)

    # Error file handler (WARNING and above)
    error_file_handler = logging.FileHandler(error_log_file, encoding="utf-8")
    error_file_handler.setLevel(logging.WARNING)
    error_file_handler.setFormatter(detailed_format)
    root_logger.addHandler(error_file_handler)

    _main_logger = root_logger

    # =========================================================================
    # Git Logger (pygitmerge.git)
    # =========================================================================
    git_logger = logging.getLogger("pygitmerge.git")
    git_logger.setLevel(logging.DEBUG)
    git_logger.propagate = True  # Also log to main logger

    # Git-specific file handler
    git_file_handler = logging.FileHandler(git_log_file, encoding="utf-8")
    git_file_handler.setLevel(logging.DEBUG)
    git_file_handler.setFormatter(git_format)
    git_logger.addHandler(git_file_handler)

    _git_logger = git_logger

    # =========================================================================
    # Error Logger (pygitmerge.error)
    # =========================================================================
    error_logger = logging.getLogger("pygitmerge.error")
    error_logger.setLevel(logging.WARNING)
    error_logger.propagate = True  # Also log to main logger

    _error_logger = error_logger

    # =========================================================================
    # Merge Editor Logger (pygitmerge.merge_editor)
    # =========================================================================
    merge_log_file = logs_dir / f"log_{date_stamp}_merge_editor.log"
    merge_editor_logger = logging.getLogger("pygitmerge.merge_editor")
    merge_editor_logger.setLevel(logging.DEBUG)
    merge_editor_logger.propagate = True  # Also log to main logger

    # Merge Editor specific file handler (DEBUG level for detailed tracing)
    merge_file_handler = logging.FileHandler(merge_log_file, encoding="utf-8")
    merge_file_handler.setLevel(logging.DEBUG)
    merge_file_handler.setFormatter(detailed_format)
    merge_editor_logger.addHandler(merge_file_handler)

    # =========================================================================
    # Performance Logger (pygitmerge.perf)
    # =========================================================================
    perf_log_file = logs_dir / f"log_{date_stamp}_perf.log"
    perf_logger = logging.getLogger("pygitmerge.perf")
    perf_logger.setLevel(logging.DEBUG)
    perf_logger.propagate = True  # Also log to main logger

    # Performance-specific file handler
    perf_format = logging.Formatter("%(asctime)s.%(msecs)03d | %(message)s", datefmt="%H:%M:%S")
    perf_file_handler = logging.FileHandler(perf_log_file, encoding="utf-8")
    perf_file_handler.setLevel(logging.DEBUG)
    perf_file_handler.setFormatter(perf_format)
    perf_logger.addHandler(perf_file_handler)

    # Log startup
    root_logger.info("=" * 80)
    root_logger.info("PyGitMerge Logging Started")
    root_logger.info(f"Log directory: {logs_dir}")
    root_logger.info(f"Main log: {main_log_file.name}")
    root_logger.info(f"Error log: {error_log_file.name}")
    root_logger.info(f"Git log: {git_log_file.name}")
    root_logger.info(f"Merge Editor log: {merge_log_file.name}")
    root_logger.info(f"Performance log: {perf_log_file.name}")
    root_logger.info("=" * 80)


def get_logger(name: str = "pygitmerge") -> logging.Logger:
    """
    Get a logger instance.

    Args:
        name: Logger name (will be prefixed with 'pygitmerge.' if not already)

    Returns:
        Logger instance
    """
    if not name.startswith("pygitmerge"):
        name = f"pygitmerge.{name}"
    return logging.getLogger(name)


def get_git_logger() -> logging.Logger:
    """Get the Git operations logger."""
    return logging.getLogger("pygitmerge.git")


def get_error_logger() -> logging.Logger:
    """Get the error logger."""
    return logging.getLogger("pygitmerge.error")


def get_merge_editor_logger() -> logging.Logger:
    """Get the Merge Editor logger for detailed debugging."""
    return logging.getLogger("pygitmerge.merge_editor")


def log_git_operation(
    operation: str,
    args: dict | None = None,
    result: str | None = None,
    error: Exception | None = None,
    duration_ms: float | None = None,
    source: str = "USER",
) -> None:
    """
    Log a Git operation with details.

    Args:
        operation: Name of the Git operation (e.g., "commit", "merge", "checkout")
        args: Operation arguments/parameters
        result: Operation result summary
        error: Exception if operation failed
        duration_ms: Operation duration in milliseconds
        source: Source of the operation - "USER" for user-initiated, "SYSTEM" for automatic
    """
    git_logger = get_git_logger()

    # Build log message with source indicator
    msg_parts = [f"[{source:6s}]", f"GIT {operation.upper()}"]

    if args:
        args_str = ", ".join(f"{k}={v}" for k, v in args.items())
        msg_parts.append(f"args=({args_str})")

    if duration_ms is not None:
        msg_parts.append(f"duration={duration_ms:.1f}ms")

    if error:
        msg_parts.append(f"ERROR: {error}")
        git_logger.error(" | ".join(msg_parts), exc_info=True)
    elif result:
        msg_parts.append(f"result={result}")
        git_logger.info(" | ".join(msg_parts))
    else:
        git_logger.info(" | ".join(msg_parts))


def log_exception(message: str, exc: Exception, context: dict | None = None) -> None:
    """
    Log an exception with context.

    Args:
        message: Description of where/why the exception occurred
        exc: The exception
        context: Additional context information
    """
    error_logger = get_error_logger()

    # Build context string
    context_str = ""
    if context:
        context_str = " | Context: " + ", ".join(f"{k}={v}" for k, v in context.items())

    full_message = f"{message}{context_str}"

    # Log to error logger (will also propagate to main)
    error_logger.error(full_message, exc_info=True)


def log_user_action(action: str, details: dict | None = None) -> None:
    """
    Log a user action for debugging user-reported issues.

    Args:
        action: Description of the user action
        details: Additional details
    """
    logger = get_logger("user_action")

    if details:
        details_str = ", ".join(f"{k}={v}" for k, v in details.items())
        logger.info(f"USER ACTION: {action} | {details_str}")
    else:
        logger.info(f"USER ACTION: {action}")


def log_state(component: str, state: dict) -> None:
    """
    Log application state for debugging.

    Args:
        component: Component name (e.g., "MainWindow", "MergeEditor")
        state: State dictionary
    """
    logger = get_logger("state")
    state_str = ", ".join(f"{k}={v}" for k, v in state.items())
    logger.debug(f"STATE [{component}]: {state_str}")


def get_perf_logger() -> logging.Logger:
    """Get the performance logger for timing analysis."""
    return logging.getLogger("pygitmerge.perf")


def set_session_id(session_id: str) -> None:
    """
    Set session ID for current thread.

    Args:
        session_id: Unique session identifier
    """
    _thread_local.session_id = session_id


def get_session_id() -> str | None:
    """
    Get session ID for current thread.

    Returns:
        Session ID if set, otherwise None
    """
    return getattr(_thread_local, "session_id", None)


def log_perf(operation: str, duration_ms: float, details: dict | None = None) -> None:
    """
    Log a performance measurement.

    Args:
        operation: Name of the operation being timed
        duration_ms: Duration in milliseconds
        details: Additional details (counts, sizes, etc.)
    """
    perf_logger = get_perf_logger()

    msg_parts = [f"PERF {operation}: {duration_ms:.1f}ms"]

    if details:
        details_str = ", ".join(f"{k}={v}" for k, v in details.items())
        msg_parts.append(details_str)

    # Use WARNING level so it always appears in logs regardless of log level setting
    perf_logger.warning(" | ".join(msg_parts))


class PerfTimer:
    """
    Context manager for performance timing with automatic call-site tracking.

    Usage:
        with PerfTimer("list_tags") as timer:
            tags = wrapper.list_tags()
            timer.add_detail("count", len(tags))

        # Or without context manager:
        timer = PerfTimer("operation")
        timer.start()
        # ... do work ...
        timer.stop()
        timer.log()

    Automatically tracks caller location (file, function, line) for better debugging.
    """

    def __init__(self, operation: str, auto_log: bool = True, track_caller: bool = True):
        self.operation = operation
        self.auto_log = auto_log
        self.track_caller = track_caller
        self.details: dict = {}
        self._start_time: float | None = None
        self._duration_ms: float | None = None
        self._caller_info: str | None = None

        # Automatically capture caller info
        if track_caller:
            self._capture_caller()

    def _capture_caller(self) -> None:
        """Capture the calling location (file, function, line) for debugging."""
        import inspect

        try:
            # Get the call stack
            # Skip: [0]=_capture_caller, [1]=__init__, [2]=actual caller
            stack = inspect.stack()
            if len(stack) > 2:
                caller_frame = stack[2]
                filename = caller_frame.filename
                function = caller_frame.function
                lineno = caller_frame.lineno

                # Extract just the module path (remove full path for readability)
                # e.g., "/path/to/pygitmerge/ui/main_window.py" -> "ui.main_window"
                if "pygitmerge" in filename:
                    parts = filename.split("pygitmerge")[-1].strip("/\\").replace("\\", "/")
                    module = parts.replace("/", ".").replace(".py", "")
                else:
                    # Fallback: use basename
                    import os

                    module = os.path.basename(filename).replace(".py", "")

                self._caller_info = f"{module}.{function}:{lineno}"
        except Exception:
            # If caller tracking fails, don't crash - just skip it
            self._caller_info = None

    def start(self) -> "PerfTimer":
        """Start the timer."""
        import time

        self._start_time = time.perf_counter()
        return self

    def stop(self) -> float:
        """Stop the timer and return duration in ms."""
        import time

        if self._start_time is not None:
            self._duration_ms = (time.perf_counter() - self._start_time) * 1000
        return self._duration_ms or 0

    def add_detail(self, key: str, value) -> None:
        """Add a detail to be logged."""
        self.details[key] = value

    @property
    def duration_ms(self) -> float:
        """Get duration in milliseconds."""
        return self._duration_ms or 0

    def log(self) -> None:
        """Log the performance measurement with caller info."""
        if self._duration_ms is not None:
            # Include caller info in details if available
            details = dict(self.details) if self.details else {}
            if self._caller_info:
                details["caller"] = self._caller_info
            log_perf(self.operation, self._duration_ms, details if details else None)

    def __enter__(self) -> "PerfTimer":
        self.start()

        # Auto-add session_id if available
        session_id = get_session_id()
        if session_id and "session" not in self.details:
            self.details["session"] = session_id

        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.stop()
        if self.auto_log:
            self.log()
        return None


def cleanup_old_logs(max_age_days: int = 30) -> None:
    """
    Remove log files older than max_age_days.

    Args:
        max_age_days: Maximum age of log files to keep
    """
    logs_dir = get_logs_dir()
    logger = get_logger()

    if not logs_dir.exists():
        return

    now = datetime.now()
    removed_count = 0

    for log_file in logs_dir.glob("log_*.log"):
        try:
            # Extract date from filename
            parts = log_file.stem.split("_")
            if len(parts) >= 4:
                year, month, day = int(parts[1]), int(parts[2]), int(parts[3])
                file_date = datetime(year, month, day)
                age = (now - file_date).days

                if age > max_age_days:
                    log_file.unlink()
                    removed_count += 1
        except (ValueError, IndexError):
            continue

    if removed_count > 0:
        logger.info(f"Cleaned up {removed_count} old log files (older than {max_age_days} days)")
