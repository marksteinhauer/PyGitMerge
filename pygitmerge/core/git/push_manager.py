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
Git push operations manager.

This module handles:
- Pushing to remotes (pygit2 and CLI fallback)
- Handling push rejection and force push
"""

from __future__ import annotations

import logging
import os
import subprocess
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError, SSHAuthenticationFailedError
from pygitmerge.core.git_cli_executor import store_command_output
from pygitmerge.utils.ssh_config import get_env_with_ssh, is_ssh_auth_failure
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitPushManager:
    """
    Manages Git push operations.

    This class handles all push-related functionality including:
    - Pushing branches to remotes
    - Force push handling
    - Setting upstream tracking
    - Pushing tags
    - CLI fallback for unsupported protocols

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the push manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    @property
    def _repo_path(self):
        """Access the repository path."""
        return self._wrapper._repo_path

    def push(
        self,
        remote_name: str = "origin",
        branch: str | None = None,
        force: bool = False,
        set_upstream: bool = False,
        callbacks: pygit2.RemoteCallbacks | None = None,
        up_to_sha: str | None = None,
        push_tags: bool = False,
    ):
        """
        Push to a remote.

        Args:
            remote_name: Name of remote to push to
            branch: Branch name (defaults to current branch)
            force: Force push (overwrite remote)
            set_upstream: Set upstream tracking
            callbacks: Optional callbacks for credentials/progress
            up_to_sha: Optional SHA to push up to (for partial push)
            push_tags: Push all tags to the remote

        Returns:
            PushResult with operation status
        """
        from pygitmerge.models.remote import PushResult

        try:
            remote = self._repo.remotes[remote_name]
        except KeyError:
            raise GitOperationError("push", f"Remote '{remote_name}' not found")

        remote_url = remote.url if remote else "unknown"
        logger.info(f"Pushing to {remote_name}: {remote_url}")

        # Get branch to push
        if branch is None:
            if self._repo.head_is_detached:
                raise GitOperationError("push", "Cannot push detached HEAD")
            branch = self._repo.head.shorthand

        try:
            # Get current SHA
            local_ref = self._repo.references.get(f"refs/heads/{branch}")
            if local_ref is None:
                raise GitOperationError("push", f"Branch '{branch}' not found")

            new_sha = str(local_ref.target)

            # Get remote SHA if exists
            remote_ref_name = f"refs/remotes/{remote_name}/{branch}"
            remote_ref = self._repo.references.get(remote_ref_name)
            old_sha = str(remote_ref.target) if remote_ref else None

            # Check if up to date
            if old_sha == new_sha:
                return PushResult(
                    remote=remote_name,
                    branch=branch,
                    old_sha=old_sha,
                    new_sha=new_sha,
                    up_to_date=True,
                    message="Already up to date",
                )

            # Build refspec
            if up_to_sha:
                try:
                    commit = self._repo.revparse_single(up_to_sha)
                    refspec = f"{commit.id}:refs/heads/{branch}"
                    new_sha = str(commit.id)
                except KeyError:
                    raise GitOperationError("push", f"Commit '{up_to_sha}' not found")
            else:
                refspec = f"refs/heads/{branch}:refs/heads/{branch}"

            if force:
                refspec = f"+{refspec}"

            # Push - use credential callbacks if not provided
            if callbacks is None:
                from pygitmerge.utils.credentials import get_remote_callbacks

                callbacks = get_remote_callbacks()
            remote.push([refspec], callbacks=callbacks)

            # Set upstream if requested
            if set_upstream:
                local_branch = self._repo.branches.get(branch)
                if local_branch:
                    remote_branch = self._repo.branches.remote.get(f"{remote_name}/{branch}")
                    if remote_branch:
                        local_branch.upstream = remote_branch

            # Push tags if requested
            tags_pushed = 0
            if push_tags:
                tag_refspecs = []
                for ref_name in self._repo.references:
                    if ref_name.startswith("refs/tags/"):
                        tag_refspecs.append(f"{ref_name}:{ref_name}")
                if tag_refspecs:
                    remote.push(tag_refspecs, callbacks=callbacks)
                    tags_pushed = len(tag_refspecs)

            message = "Push successful"
            if tags_pushed > 0:
                message += f" ({tags_pushed} tag{'s' if tags_pushed != 1 else ''} pushed)"

            # Auto-save working SSH key on success
            if hasattr(callbacks, "on_ssh_success"):
                callbacks.on_ssh_success()

            return PushResult(
                remote=remote_name,
                branch=branch,
                old_sha=old_sha,
                new_sha=new_sha,
                message=message,
            )

        except SSHAuthenticationFailedError:
            logger.warning(f"SSH auth exhausted for {remote_url}. Falling back to CLI backend.")
            return self._push_via_cli(remote_name, branch, force, set_upstream)
        except pygit2.GitError as e:
            error_msg = str(e)

            if "non-fast-forward" in error_msg.lower():
                return PushResult(
                    remote=remote_name,
                    branch=branch,
                    rejected=True,
                    message="Push rejected: non-fast-forward update. Pull first or use force push.",
                )

            if "unsupported URL protocol" in error_msg:
                logger.warning(
                    f"pygit2 failed with 'unsupported URL protocol' for {remote_url}. "
                    f"Falling back to CLI backend."
                )
                return self._push_via_cli(remote_name, branch, force, set_upstream)

            if "failed to convert string to wide form" in error_msg:
                logger.warning(
                    f"pygit2 failed with encoding error for {remote_url}. "
                    f"Falling back to CLI backend."
                )
                return self._push_via_cli(remote_name, branch, force, set_upstream)

            logger.error(f"Push failed for {remote_url}: {error_msg}")
            raise GitOperationError("push", error_msg)
        except Exception as e:
            logger.error(f"Push failed for {remote_url}: {e}")
            raise GitOperationError("push", str(e))

    def _push_via_cli(
        self,
        remote_name: str = "origin",
        branch: str | None = None,
        force: bool = False,
        set_upstream: bool = False,
    ):
        """
        Push using Git CLI backend as fallback when pygit2 fails.

        Args:
            remote_name: Name of remote to push to
            branch: Branch name (defaults to current branch)
            force: Force push
            set_upstream: Set upstream tracking

        Returns:
            PushResult with operation status
        """
        from pygitmerge.models.remote import PushResult

        try:
            if branch is None:
                if self._repo.head_is_detached:
                    raise GitOperationError("push", "Cannot push detached HEAD")
                branch = self._repo.head.shorthand

            cmd = ["git", "push"]
            if set_upstream:
                cmd.append("-u")
            if force:
                cmd.append("--force")
            cmd.extend([remote_name, branch])

            env = get_env_with_ssh({**os.environ, "GIT_TERMINAL_PROMPT": "0"})

            logger.info(f"Running CLI push: {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                cwd=self._repo_path,
                capture_output=True,
                text=True,
                timeout=300,
                env=env,
                **get_subprocess_kwargs(),
            )

            if result.returncode != 0:
                error_msg = result.stderr.strip() or result.stdout.strip()

                if "non-fast-forward" in error_msg.lower() or "rejected" in error_msg.lower():
                    self._wrapper._current_backend = "cli"
                    store_command_output(result.stdout or "", result.stderr or "")
                    return PushResult(
                        remote=remote_name,
                        branch=branch,
                        rejected=True,
                        message="Push rejected: non-fast-forward update. Pull first or use force push.",
                    )

                # Check for SSH authentication failures
                if is_ssh_auth_failure(error_msg):
                    raise SSHAuthenticationFailedError(
                        url=str(self._wrapper.get_remote_url(remote_name) or remote_name),
                        tried_methods=["cli"],
                    )

                raise GitOperationError("push", f"Git push failed: {error_msg}")

            self._wrapper._current_backend = "cli"
            store_command_output(result.stdout or "", result.stderr or "")
            logger.info(f"CLI push succeeded for {remote_name}/{branch}")
            return PushResult(
                remote=remote_name,
                branch=branch,
                old_sha=None,
                new_sha=None,
                message="Push successful (via CLI backend)",
            )

        except subprocess.TimeoutExpired:
            raise GitOperationError("push", "Push operation timed out after 5 minutes")
        except Exception as e:
            logger.error(f"CLI push failed: {e}")
            raise GitOperationError("push", f"CLI push failed: {e}")
