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
Git clone utilities.

This module provides standalone functions for cloning repositories.
Used by GitWrapper.clone() static method.
"""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError, SSHAuthenticationFailedError
from pygitmerge.utils.ssh_config import get_env_with_ssh, is_ssh_auth_failure
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


def clone_repository(
    url: str,
    target_path: Path,
    bare: bool = False,
    checkout_branch: str | None = None,
    callbacks: pygit2.RemoteCallbacks | None = None,
    ssh_env: dict | None = None,
) -> GitWrapper:
    """
    Clone a repository from a URL.

    Args:
        url: Remote repository URL (HTTPS or SSH)
        target_path: Local path to clone into
        bare: Create a bare repository
        checkout_branch: Branch to checkout after clone
        callbacks: Optional callbacks for credentials/progress

    Returns:
        GitWrapper instance for the cloned repository

    Raises:
        GitOperationError: If clone fails
    """
    from pygitmerge.core.git_wrapper import GitWrapper
    from pygitmerge.utils.credentials import get_remote_callbacks

    target_path = Path(target_path).resolve()

    # Log the URL for debugging
    logger.info(f"Cloning repository from {url} to {target_path}")

    if target_path.exists() and any(target_path.iterdir()):
        raise GitOperationError("clone", f"Target directory is not empty: {target_path}")

    # Use default credential callbacks if none provided
    if callbacks is None:
        callbacks = get_remote_callbacks()

    try:
        # Prepare clone options
        if checkout_branch:
            pygit2.clone_repository(
                url,
                str(target_path),
                bare=bare,
                checkout_branch=checkout_branch,
                callbacks=callbacks,
            )
        else:
            pygit2.clone_repository(
                url,
                str(target_path),
                bare=bare,
                callbacks=callbacks,
            )

        # Auto-save working SSH key on success
        if hasattr(callbacks, "on_ssh_success"):
            callbacks.on_ssh_success()

        return GitWrapper(target_path)

    except SSHAuthenticationFailedError:
        logger.warning(f"SSH auth exhausted for {url}, falling back to git CLI")
        return clone_with_cli(url, target_path, bare, checkout_branch, ssh_env=ssh_env)
    except pygit2.GitError as e:
        error_msg = str(e)

        # Check for unsupported protocol - fallback to git CLI
        if "unsupported" in error_msg.lower() and "protocol" in error_msg.lower():
            logger.warning(f"pygit2 doesn't support protocol for {url}, falling back to git CLI")
            return clone_with_cli(url, target_path, bare, checkout_branch, ssh_env=ssh_env)

        if "authentication" in error_msg.lower() or "credential" in error_msg.lower():
            raise GitOperationError(
                "clone", f"Authentication failed. Check your credentials.\n{error_msg}"
            )
        elif "not found" in error_msg.lower() or "404" in error_msg:
            raise GitOperationError("clone", f"Repository not found: {url}")
        else:
            raise GitOperationError("clone", error_msg)
    except Exception as e:
        raise GitOperationError("clone", str(e))


def clone_with_cli(
    url: str,
    target_path: Path,
    bare: bool = False,
    checkout_branch: str | None = None,
    ssh_env: dict | None = None,
) -> GitWrapper:
    """
    Clone a repository using git CLI as fallback.

    Args:
        url: Remote repository URL
        target_path: Local path to clone into
        bare: Create a bare repository
        checkout_branch: Branch to checkout after clone
        ssh_env: Pre-resolved SSH environment dict (thread-safe).
                 If None, calls get_env_with_ssh() directly.

    Returns:
        GitWrapper instance for the cloned repository

    Raises:
        GitOperationError: If clone fails
    """
    import os

    from pygitmerge.core.git_wrapper import GitWrapper

    # Build git clone command
    cmd = ["git", "clone"]

    if bare:
        cmd.append("--bare")

    if checkout_branch:
        cmd.extend(["--branch", checkout_branch])

    cmd.extend([url, str(target_path)])

    if ssh_env is None:
        ssh_env = get_env_with_ssh({**os.environ, "GIT_TERMINAL_PROMPT": "0"})

    try:
        subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            timeout=600,
            env=ssh_env,
            **get_subprocess_kwargs(),
        )

        logger.info(f"Successfully cloned {url} using git CLI")
        return GitWrapper(target_path)

    except subprocess.TimeoutExpired:
        raise GitOperationError(
            "clone",
            "Clone timed out after 10 minutes. Check your network connection.",
        )
    except subprocess.CalledProcessError as e:
        error_msg = (e.stderr or e.stdout or "").strip()
        if is_ssh_auth_failure(error_msg):
            raise SSHAuthenticationFailedError(url=url, tried_methods=["cli"])
        raise GitOperationError("clone", f"Git CLI clone failed: {error_msg}")
    except GitOperationError:
        raise
    except Exception as e:
        raise GitOperationError("clone", f"Git CLI clone failed: {str(e)}")
