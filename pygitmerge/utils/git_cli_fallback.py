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
Git CLI Fallback for operations not supported by pygit2.

This module provides fallback implementations using the git command-line tool
for operations that pygit2 cannot perform, particularly SSH operations on Windows
where pygit2 is built without libssh2 support.
"""

import logging
import shutil
import subprocess
from pathlib import Path

import pygit2

logger = logging.getLogger(__name__)


def has_ssh_support() -> bool:
    """Check if pygit2 has SSH support.

    Returns:
        True if pygit2 was built with SSH support, False otherwise.
    """
    try:
        return bool(pygit2.features & pygit2.GIT_FEATURE_SSH)
    except Exception:
        return False


def is_ssh_url(url: str) -> bool:
    """Check if a URL is an SSH URL.

    Args:
        url: The repository URL to check.

    Returns:
        True if the URL uses SSH protocol.
    """
    if not url:
        return False

    # SCP-style: git@host:path
    if url.startswith("git@") and ":" in url:
        return True

    # SSH protocol URL: ssh://user@host/path
    return url.startswith("ssh://")


def needs_cli_fallback(url: str) -> bool:
    """Check if we need to use the Git CLI fallback for this URL.

    Args:
        url: The repository URL.

    Returns:
        True if CLI fallback is needed (SSH URL without pygit2 SSH support).
    """
    return is_ssh_url(url) and not has_ssh_support()


def get_git_executable() -> str | None:
    """Find the git executable.

    Returns:
        Path to git executable or None if not found.
    """
    return shutil.which("git")


def is_git_available() -> bool:
    """Check if git CLI is available.

    Returns:
        True if git command is available.
    """
    return get_git_executable() is not None


def run_git_command(
    args: list[str],
    cwd: Path | str | None = None,
    timeout: int = 300,
    capture_output: bool = True,
) -> subprocess.CompletedProcess:
    """Run a git command.

    Args:
        args: Git command arguments (without 'git' prefix).
        cwd: Working directory for the command.
        timeout: Command timeout in seconds.
        capture_output: Whether to capture stdout/stderr.

    Returns:
        CompletedProcess instance with return code and output.

    Raises:
        FileNotFoundError: If git is not installed.
        subprocess.TimeoutExpired: If command times out.
        subprocess.CalledProcessError: If command fails.
    """
    git_path = get_git_executable()
    if not git_path:
        raise FileNotFoundError(
            "Git is not installed. Please install Git for Windows from https://git-scm.com/"
        )

    cmd = [git_path] + args
    logger.debug(f"Running git command: {' '.join(cmd)}")

    import time

    from pygitmerge.utils.ssh_config import get_env_with_ssh
    from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

    start_time = time.time()

    result = subprocess.run(
        cmd,
        cwd=cwd,
        timeout=timeout,
        capture_output=capture_output,
        text=True,
        env=get_env_with_ssh(),
        **get_subprocess_kwargs(),
    )

    duration_ms = (time.time() - start_time) * 1000

    # Log to git.log
    from pygitmerge.utils.logging_config import log_git_operation

    command = args[0] if args else "unknown"
    cmd_args = {}
    if len(args) > 1:
        cmd_args["args"] = " ".join(args[1:])

    if result.returncode != 0:
        logger.warning(f"Git command failed: {result.stderr}")
        log_git_operation(
            command,
            cmd_args,
            error=Exception(result.stderr),
            duration_ms=duration_ms,
            source="SYSTEM",
        )
    else:
        log_git_operation(command, cmd_args, result="OK", duration_ms=duration_ms, source="SYSTEM")

    return result


def clone_repository(
    url: str,
    target_path: Path,
    branch: str | None = None,
    bare: bool = False,
) -> bool:
    """Clone a repository using git CLI.

    Args:
        url: Repository URL (SSH or HTTPS).
        target_path: Local path to clone into.
        branch: Optional branch to checkout.
        bare: Create a bare repository.

    Returns:
        True if clone was successful.

    Raises:
        FileNotFoundError: If git is not installed.
        RuntimeError: If clone fails.
    """
    args = ["clone"]

    if bare:
        args.append("--bare")

    if branch:
        args.extend(["--branch", branch])

    # Add progress flag for better UX
    args.append("--progress")

    args.extend([url, str(target_path)])

    logger.info(f"Cloning {url} to {target_path} using git CLI")

    result = run_git_command(args, timeout=600)  # 10 min timeout for large repos

    if result.returncode != 0:
        error_msg = result.stderr.strip() if result.stderr else "Unknown error"
        raise RuntimeError(f"Clone failed: {error_msg}")

    logger.info(f"Successfully cloned {url}")
    return True


def fetch(
    repo_path: Path,
    remote: str = "origin",
    prune: bool = False,
    tags: bool = True,
) -> bool:
    """Fetch from remote using git CLI.

    Args:
        repo_path: Path to the repository.
        remote: Remote name to fetch from.
        prune: Remove remote-tracking refs that no longer exist.
        tags: Fetch tags.

    Returns:
        True if fetch was successful.

    Raises:
        FileNotFoundError: If git is not installed.
        RuntimeError: If fetch fails.
    """
    args = ["fetch", remote]

    if prune:
        args.append("--prune")

    if tags:
        args.append("--tags")

    args.append("--progress")

    logger.info(f"Fetching from {remote} using git CLI")

    result = run_git_command(args, cwd=repo_path, timeout=300)

    if result.returncode != 0:
        error_msg = result.stderr.strip() if result.stderr else "Unknown error"
        raise RuntimeError(f"Fetch failed: {error_msg}")

    logger.info(f"Successfully fetched from {remote}")
    return True


def pull(
    repo_path: Path,
    remote: str = "origin",
    branch: str | None = None,
    rebase: bool = False,
) -> bool:
    """Pull from remote using git CLI.

    Args:
        repo_path: Path to the repository.
        remote: Remote name to pull from.
        branch: Branch to pull (uses current if None).
        rebase: Use rebase instead of merge.

    Returns:
        True if pull was successful.

    Raises:
        FileNotFoundError: If git is not installed.
        RuntimeError: If pull fails.
    """
    args = ["pull"]

    if rebase:
        args.append("--rebase")

    args.append("--progress")
    args.append(remote)

    if branch:
        args.append(branch)

    logger.info(f"Pulling from {remote} using git CLI")

    result = run_git_command(args, cwd=repo_path, timeout=300)

    if result.returncode != 0:
        error_msg = result.stderr.strip() if result.stderr else "Unknown error"
        # Check for common issues
        if "CONFLICT" in error_msg or "conflict" in result.stdout.lower():
            raise RuntimeError(f"Pull resulted in merge conflicts: {error_msg}")
        raise RuntimeError(f"Pull failed: {error_msg}")

    logger.info(f"Successfully pulled from {remote}")
    return True


def push(
    repo_path: Path,
    remote: str = "origin",
    branch: str | None = None,
    force: bool = False,
    set_upstream: bool = False,
    tags: bool = False,
) -> bool:
    """Push to remote using git CLI.

    Args:
        repo_path: Path to the repository.
        remote: Remote name to push to.
        branch: Branch to push (uses current if None).
        force: Force push.
        set_upstream: Set upstream tracking.
        tags: Push tags.

    Returns:
        True if push was successful.

    Raises:
        FileNotFoundError: If git is not installed.
        RuntimeError: If push fails.
    """
    args = ["push"]

    if force:
        args.append("--force")

    if set_upstream:
        args.append("--set-upstream")

    if tags:
        args.append("--tags")

    args.append("--progress")
    args.append(remote)

    if branch:
        args.append(branch)

    logger.info(f"Pushing to {remote} using git CLI")

    result = run_git_command(args, cwd=repo_path, timeout=300)

    if result.returncode != 0:
        error_msg = result.stderr.strip() if result.stderr else "Unknown error"
        # Check for common issues
        if "rejected" in error_msg.lower():
            raise RuntimeError(
                f"Push rejected. The remote has changes you don't have locally. "
                f"Try pulling first.\n\n{error_msg}"
            )
        if "permission denied" in error_msg.lower():
            raise RuntimeError(
                f"Permission denied. Check your SSH key or credentials.\n\n{error_msg}"
            )
        raise RuntimeError(f"Push failed: {error_msg}")

    logger.info(f"Successfully pushed to {remote}")
    return True


def get_remote_url(repo_path: Path, remote: str = "origin") -> str | None:
    """Get the URL of a remote.

    Args:
        repo_path: Path to the repository.
        remote: Remote name.

    Returns:
        Remote URL or None if not found.
    """
    try:
        result = run_git_command(["remote", "get-url", remote], cwd=repo_path)
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception as e:
        logger.debug(f"Could not get remote URL: {e}")
    return None
