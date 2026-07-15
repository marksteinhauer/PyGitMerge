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
Git CLI command executor.

Handles subprocess execution, environment setup, error handling,
and logging for git CLI commands. Extracted from git_cli_backend.py
for single responsibility.
"""

import logging
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import NamedTuple

logger = logging.getLogger(__name__)

# Thread-local storage for command output (used by git_wrapper decorator)
_thread_local = threading.local()


def get_last_command_output() -> tuple[str, str]:
    """Get stdout/stderr from last git command in this thread."""
    return getattr(_thread_local, "stdout", ""), getattr(_thread_local, "stderr", "")


def clear_last_command_output():
    """Clear stored command output."""
    _thread_local.stdout = ""
    _thread_local.stderr = ""


def store_command_output(stdout: str, stderr: str):
    """Store command output for retrieval by log_git_operation decorator.

    Use this in CLI fallback methods that call subprocess.run directly
    instead of going through GitCLIExecutor.
    """
    _thread_local.stdout = stdout or ""
    _thread_local.stderr = stderr or ""


# Minimum Git version for porcelain v2 format
MIN_GIT_VERSION = (2, 11, 0)

# Global cache for Git version (won't change during runtime)
_git_version_cache: "GitVersion | None" = None
_git_version_cache_lock = threading.Lock()


class GitVersion(NamedTuple):
    """Git version tuple."""

    major: int
    minor: int
    patch: int

    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"


class GitCommandExecutor:
    """
    Executes git CLI commands via subprocess.

    Handles:
    - Environment setup (UTF-8, no pager)
    - Platform-specific subprocess configuration
    - Timing and logging of operations
    - Thread-local output storage
    """

    def __init__(self, repo_path: Path):
        """
        Initialize executor.

        Args:
            repo_path: Path to the Git repository

        Raises:
            FileNotFoundError: If git is not installed
            ValueError: If git version is too old
        """
        self._repo_path = Path(repo_path).resolve()
        self._git_path = self._find_git()
        self._git_version = self._get_git_version()

        if self._git_version < MIN_GIT_VERSION:
            raise ValueError(
                f"Git version {self._git_version} is too old. "
                f"Minimum required: {'.'.join(map(str, MIN_GIT_VERSION))}"
            )

        logger.debug(f"GitCommandExecutor initialized: git {self._git_version} at {self._git_path}")

    @property
    def repo_path(self) -> Path:
        """Get the repository path."""
        return self._repo_path

    @property
    def git_path(self) -> str:
        """Get the git executable path."""
        return self._git_path

    @property
    def git_version(self) -> "GitVersion":
        """Get the git version."""
        return self._git_version

    @staticmethod
    def is_available() -> bool:
        """Check if Git CLI is available."""
        return shutil.which("git") is not None

    @staticmethod
    def get_version() -> GitVersion | None:
        """
        Get Git version without initializing an executor.

        Uses global cache to avoid repeated subprocess calls.
        Git version won't change during runtime, so caching is safe.
        """
        global _git_version_cache

        # Check cache first (fast path without lock for common case)
        if _git_version_cache is not None:
            return _git_version_cache

        # Acquire lock to check/populate cache
        with _git_version_cache_lock:
            # Double-check after acquiring lock (another thread may have populated it)
            if _git_version_cache is not None:
                return _git_version_cache

            # Cache miss - fetch version
            git_path = shutil.which("git")
            if not git_path:
                return None

            try:
                from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

                result = subprocess.run(
                    [git_path, "--version"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    **get_subprocess_kwargs(),
                )
                if result.returncode == 0:
                    # Parse "git version 2.43.0" or "git version 2.43.0.windows.1"
                    match = re.search(r"(\d+)\.(\d+)\.(\d+)", result.stdout)
                    if match:
                        version = GitVersion(
                            int(match.group(1)), int(match.group(2)), int(match.group(3))
                        )
                        _git_version_cache = version  # Cache the result
                        return version
            except Exception:
                pass
            return None

    def _find_git(self) -> str:
        """Find git executable."""
        git_path = shutil.which("git")
        if not git_path:
            raise FileNotFoundError(
                "Git is not installed. Please install Git from https://git-scm.com/"
            )
        return git_path

    def _get_git_version(self) -> GitVersion:
        """
        Get Git version.

        Uses cached version from get_version() to avoid repeated subprocess calls.
        """
        version = self.get_version()
        if version is None:
            raise ValueError("Could not determine Git version")
        return version

    def run_git(
        self,
        args: list[str],
        cwd: Path | None = None,
        timeout: int = 60,
        check: bool = True,
    ) -> subprocess.CompletedProcess:
        """
        Run a git command.

        Args:
            args: Git command arguments (without 'git' prefix)
            cwd: Working directory (defaults to repo_path)
            timeout: Command timeout in seconds
            check: Raise exception on non-zero exit code

        Returns:
            CompletedProcess with stdout/stderr

        Raises:
            subprocess.CalledProcessError: If check=True and command fails
            subprocess.TimeoutExpired: If command times out
        """
        if cwd is None:
            cwd = self._repo_path

        cmd = [self._git_path] + args

        # Force UTF-8 encoding and disable localization for consistent output
        env = os.environ.copy()
        env["LC_ALL"] = "C.UTF-8"
        env["LANG"] = "C.UTF-8"
        # Disable Git's pager
        env["GIT_PAGER"] = ""

        logger.debug(f"Running: git {' '.join(args)}")

        # Get platform-specific kwargs (CREATE_NO_WINDOW on Windows)
        from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

        subprocess_kwargs = get_subprocess_kwargs()

        start_time = time.time()

        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=env,
            **subprocess_kwargs,
        )

        duration_ms = (time.time() - start_time) * 1000

        # Store output in thread-local for git_wrapper decorator to access
        _thread_local.stdout = result.stdout or ""
        _thread_local.stderr = result.stderr or ""

        # Log to git.log with SYSTEM source
        from pygitmerge.utils.logging_config import log_git_operation

        # Extract command name (first arg) and rest as dict
        command = args[0] if args else "unknown"
        cmd_args = {}
        if len(args) > 1:
            # Simple format: just join remaining args as single string
            cmd_args["args"] = " ".join(args[1:])

        if result.returncode != 0 and check:
            log_git_operation(
                command,
                cmd_args,
                error=Exception(result.stderr),
                duration_ms=duration_ms,
                source="SYSTEM",
            )
            logger.warning(f"Git command failed: {result.stderr}")
            raise subprocess.CalledProcessError(
                result.returncode, cmd, result.stdout, result.stderr
            )
        else:
            log_git_operation(
                command, cmd_args, result="OK", duration_ms=duration_ms, source="SYSTEM"
            )

        return result
