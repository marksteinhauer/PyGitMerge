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
Git remote operations manager.

This module handles:
- Listing and managing remotes
- Fetching from remotes
- Pulling from remotes
- Tracking upstream information

Note: Push operations are handled by GitPushManager.
"""

from __future__ import annotations

import logging
import os
import subprocess
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError, SSHAuthenticationFailedError
from pygitmerge.core.git.push_manager import GitPushManager
from pygitmerge.core.git_cli_executor import store_command_output
from pygitmerge.models.remote import UpstreamRebaseInfo
from pygitmerge.models.repository import Remote
from pygitmerge.utils.ssh_config import get_env_with_ssh, is_ssh_auth_failure
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitRemoteManager:
    """
    Manages Git remote operations.

    This class handles all remote-related functionality including:
    - Listing configured remotes
    - Adding/removing/renaming remotes
    - Fetching from remotes
    - Pushing to remotes
    - Pulling from remotes
    - Tracking upstream branches

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the remote manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper
        self._push_manager = GitPushManager(wrapper)

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    @property
    def _repo_path(self):
        """Access the repository path."""
        return self._wrapper._repo_path

    # =========================================================================
    # Push Operations (delegated to GitPushManager)
    # =========================================================================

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

        Delegates to GitPushManager.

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
        return self._push_manager.push(
            remote_name=remote_name,
            branch=branch,
            force=force,
            set_upstream=set_upstream,
            callbacks=callbacks,
            up_to_sha=up_to_sha,
            push_tags=push_tags,
        )

    def list_remotes(self) -> list[Remote]:
        """
        List configured remotes.

        Returns:
            List of Remote objects
        """
        remotes = []
        try:
            for remote_name in self._repo.remotes.names():
                remote = self._repo.remotes[remote_name]
                remotes.append(
                    Remote(
                        name=remote.name,
                        url=remote.url,
                        fetch_url=remote.url,
                        push_url=remote.push_url or remote.url,
                    )
                )
        except Exception as e:
            raise GitOperationError("list_remotes", str(e))
        return remotes

    def add_remote(self, name: str, url: str) -> Remote:
        """
        Add a new remote.

        Args:
            name: Remote name (e.g., "origin")
            url: Remote URL

        Returns:
            Remote model for the created remote
        """
        try:
            remote = self._repo.remotes.create(name, url)
            return Remote(
                name=remote.name,
                url=remote.url,
                fetch_url=remote.url,
                push_url=remote.push_url or remote.url,
            )
        except Exception as e:
            raise GitOperationError("add_remote", str(e))

    def remove_remote(self, name: str) -> None:
        """
        Remove a remote.

        Args:
            name: Remote name to remove
        """
        try:
            self._repo.remotes.delete(name)
        except KeyError:
            raise GitOperationError("remove_remote", f"Remote '{name}' not found")
        except Exception as e:
            raise GitOperationError("remove_remote", str(e))

    def rename_remote(self, old_name: str, new_name: str) -> None:
        """
        Rename a remote.

        Args:
            old_name: Current remote name
            new_name: New remote name
        """
        try:
            # pygit2 doesn't have a direct rename, so we recreate
            remote = self._repo.remotes[old_name]
            url = remote.url
            push_url = remote.push_url
            self._repo.remotes.delete(old_name)
            self._repo.remotes.create(new_name, url)
            if push_url and push_url != url:
                self._repo.remotes.set_push_url(new_name, push_url)
        except KeyError:
            raise GitOperationError("rename_remote", f"Remote '{old_name}' not found")
        except Exception as e:
            raise GitOperationError("rename_remote", str(e))

    def fetch(
        self,
        remote_name: str = "origin",
        prune: bool = False,
        callbacks: pygit2.RemoteCallbacks | None = None,
    ):
        """
        Fetch from a remote.

        Args:
            remote_name: Name of remote to fetch from
            prune: Remove local refs that no longer exist on remote
            callbacks: Optional callbacks for credentials/progress

        Returns:
            FetchResult with updated refs information
        """
        from pygitmerge.models.remote import FetchResult

        try:
            remote = self._repo.remotes[remote_name]
        except KeyError:
            raise GitOperationError("fetch", f"Remote '{remote_name}' not found")

        remote_url = remote.url if remote else "unknown"
        logger.info(f"Fetching from {remote_name}: {remote_url}")

        try:
            # Snapshot remote-tracking refs (name -> target sha) before fetch.
            refs_before = self._snapshot_remote_refs(remote_name)

            # Perform fetch - use credential callbacks if not provided
            if callbacks is None:
                from pygitmerge.utils.credentials import get_remote_callbacks

                callbacks = get_remote_callbacks()

            # Map the bool to pygit2's tri-state enum. Passing a bool made the
            # checkbox unreliable (False == UNSPECIFIED == "let git config
            # decide"), so make the UI choice authoritative (BUG-F4).
            from pygit2.enums import FetchPrune

            prune_mode = FetchPrune.PRUNE if prune else FetchPrune.NO_PRUNE
            transfer_progress = remote.fetch(callbacks=callbacks, prune=prune_mode)

            refs_after = self._snapshot_remote_refs(remote_name)
            new_refs, updated_refs, deleted_refs = self._diff_ref_snapshots(
                refs_before, refs_after
            )

            # Auto-save working SSH key on success
            if hasattr(callbacks, "on_ssh_success"):
                callbacks.on_ssh_success()

            return FetchResult(
                remote=remote_name,
                new_refs=new_refs,
                updated_refs=updated_refs,
                deleted_refs=deleted_refs,
                total_objects=transfer_progress.total_objects if transfer_progress else 0,
                received_objects=transfer_progress.received_objects if transfer_progress else 0,
                indexed_objects=transfer_progress.indexed_objects if transfer_progress else 0,
            )

        except SSHAuthenticationFailedError:
            logger.warning(f"SSH auth exhausted for {remote_url}. Falling back to CLI backend.")
            return self._fetch_via_cli(remote_name, prune)
        except pygit2.GitError as e:
            error_msg = str(e)

            # Check for "unsupported URL protocol" error
            if "unsupported URL protocol" in error_msg:
                logger.warning(
                    f"pygit2 failed with 'unsupported URL protocol' for {remote_url}. "
                    f"Falling back to CLI backend."
                )
                return self._fetch_via_cli(remote_name, prune)

            # Check for Windows encoding error
            if "failed to convert string to wide form" in error_msg:
                logger.warning(
                    f"pygit2 failed with encoding error for {remote_url}. "
                    f"Falling back to CLI backend."
                )
                return self._fetch_via_cli(remote_name, prune)

            logger.error(f"Fetch failed for {remote_url}: {error_msg}")
            raise GitOperationError("fetch", error_msg)
        except Exception as e:
            logger.error(f"Fetch failed for {remote_url}: {e}")
            raise GitOperationError("fetch", str(e))

    def _snapshot_remote_refs(self, remote_name: str) -> dict[str, str]:
        """Map remote-tracking ref name -> target sha for one remote.

        Read fresh from the ref db each call so it also reflects changes made
        by an external `git fetch` (CLI fallback).
        """
        prefix = f"refs/remotes/{remote_name}/"
        snapshot: dict[str, str] = {}
        for ref_name in self._repo.references:
            if ref_name.startswith(prefix):
                try:
                    snapshot[ref_name] = str(self._repo.references[ref_name].target)
                except Exception:
                    continue
        return snapshot

    @staticmethod
    def _diff_ref_snapshots(
        before: dict[str, str], after: dict[str, str]
    ) -> tuple[list[str], list[str], list[str]]:
        """Return (new_refs, updated_refs, deleted_refs) between two snapshots.

        The old code compared ref *names* only, so the common case — an existing
        branch moving forward — was invisible and every normal fetch reported
        "Already up to date" (BUG-F2).
        """
        new_refs = [r for r in after if r not in before]
        deleted_refs = [r for r in before if r not in after]
        updated_refs = [r for r in after if r in before and after[r] != before[r]]
        return new_refs, updated_refs, deleted_refs

    def _fetch_via_cli(self, remote_name: str = "origin", prune: bool = False):
        """
        Fetch using Git CLI backend as fallback when pygit2 fails.

        Args:
            remote_name: Name of remote to fetch from
            prune: Remove local refs that no longer exist on remote

        Returns:
            FetchResult with the same ref-change information as the pygit2 path.
        """
        from pygitmerge.models.remote import FetchResult

        try:
            # Snapshot before via the ref db so we can report real ref changes
            # even though the fetch itself runs through the CLI (BUG-F2).
            refs_before = self._snapshot_remote_refs(remote_name)

            cmd = ["git", "fetch", remote_name]
            if prune:
                cmd.append("--prune")

            env = get_env_with_ssh({**os.environ, "GIT_TERMINAL_PROMPT": "0"})

            logger.info(f"Running CLI fetch: {' '.join(cmd)}")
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
                if is_ssh_auth_failure(error_msg):
                    raise SSHAuthenticationFailedError(
                        url=str(self._wrapper.get_remote_url(remote_name) or remote_name),
                        tried_methods=["cli"],
                    )
                raise GitOperationError("fetch", f"Git fetch failed: {error_msg}")

            self._wrapper._current_backend = "cli"
            store_command_output(result.stdout or "", result.stderr or "")

            refs_after = self._snapshot_remote_refs(remote_name)
            new_refs, updated_refs, deleted_refs = self._diff_ref_snapshots(
                refs_before, refs_after
            )

            logger.info(f"CLI fetch succeeded for {remote_name}")
            return FetchResult(
                remote=remote_name,
                new_refs=new_refs,
                updated_refs=updated_refs,
                deleted_refs=deleted_refs,
                total_objects=0,
                received_objects=0,
                indexed_objects=0,
            )

        except subprocess.TimeoutExpired:
            raise GitOperationError("fetch", "Fetch operation timed out after 5 minutes")
        except SSHAuthenticationFailedError:
            raise
        except GitOperationError:
            raise
        except Exception as e:
            logger.error(f"CLI fetch failed: {e}")
            raise GitOperationError("fetch", f"CLI fetch failed: {e}")

    def fetch_all(self, prune: bool = False, callbacks: pygit2.RemoteCallbacks | None = None):
        """
        Fetch from all remotes.

        Args:
            prune: Remove local refs that no longer exist on remotes
            callbacks: Optional callbacks for credentials/progress

        Returns:
            List of FetchResult for each remote. A remote that failed carries
            its error message in FetchResult.error instead of being silently
            turned into an empty "up to date" result (BUG-F3).
        """
        from pygitmerge.models.remote import FetchResult

        results = []
        for remote_name in self._repo.remotes.names():
            try:
                result = self.fetch(remote_name, prune=prune, callbacks=callbacks)
                results.append(result)
            except Exception as e:
                logger.warning(f"Fetch from '{remote_name}' failed: {e}")
                results.append(FetchResult(remote=remote_name, error=str(e)))
        return results

    # =========================================================================
    # Pull Operations
    # =========================================================================

    def pull(
        self,
        remote_name: str = "origin",
        branch: str | None = None,
        callbacks: pygit2.RemoteCallbacks | None = None,
    ):
        """
        Pull from a remote (fetch + merge).

        Args:
            remote_name: Name of remote to pull from
            branch: Remote branch name (defaults to current branch)
            callbacks: Optional callbacks for credentials/progress

        Returns:
            PullResult with operation status
        """
        from pygitmerge.models.remote import PullResult

        # Get branch to pull
        if branch is None:
            if self._repo.head_is_detached:
                raise GitOperationError("pull", "Cannot pull into detached HEAD")
            branch = self._repo.head.shorthand

        # Fetch first
        fetch_result = self.fetch(remote_name, callbacks=callbacks)

        # Get the remote branch ref
        remote_ref_name = f"refs/remotes/{remote_name}/{branch}"
        remote_ref = self._repo.references.get(remote_ref_name)

        if remote_ref is None:
            return PullResult(
                fetch_result=fetch_result,
                up_to_date=True,
            )

        remote_commit = self._repo.get(remote_ref.target)
        local_commit = self._repo.head.peel()

        # Check if already up to date
        if remote_commit.id == local_commit.id:
            return PullResult(
                fetch_result=fetch_result,
                up_to_date=True,
            )

        # Check if can fast-forward
        merge_result, _ = self._repo.merge_analysis(remote_commit.id)

        if merge_result & pygit2.GIT_MERGE_ANALYSIS_UP_TO_DATE:
            return PullResult(
                fetch_result=fetch_result,
                up_to_date=True,
            )

        if merge_result & pygit2.GIT_MERGE_ANALYSIS_FASTFORWARD:
            try:
                self._repo.checkout_tree(remote_commit)
                branch_ref = self._repo.references.get(f"refs/heads/{branch}")
                branch_ref.set_target(remote_commit.id)
                self._repo.head.set_target(remote_commit.id)

                return PullResult(
                    fetch_result=fetch_result,
                    fast_forward=True,
                )
            except Exception as e:
                raise GitOperationError("pull", f"Fast-forward failed: {e}")

        if merge_result & pygit2.GIT_MERGE_ANALYSIS_NORMAL:
            try:
                self._repo.merge(remote_commit.id)

                if self._repo.index.conflicts:
                    # index.conflicts yields (ancestor, ours, theirs) IndexEntry
                    # tuples; PullResult.conflicts expects file-path strings.
                    # Passing the raw tuples triggers a pydantic ValidationError
                    # that leaves the repo stuck mid-merge (BUG-C3).
                    conflicts = []
                    for ancestor, ours, theirs in self._repo.index.conflicts:
                        entry = ours or theirs or ancestor
                        if entry is not None:
                            conflicts.append(entry.path)
                    return PullResult(
                        fetch_result=fetch_result,
                        conflicts=conflicts,
                    )

                # No conflicts - create merge commit
                user = self._repo.default_signature
                tree = self._repo.index.write_tree()
                message = f"Merge branch '{branch}' of {remote_name}"
                merge_commit = self._repo.create_commit(
                    "HEAD",
                    user,
                    user,
                    message,
                    tree,
                    [local_commit.id, remote_commit.id],
                )
                self._repo.state_cleanup()

                return PullResult(
                    fetch_result=fetch_result,
                    merge_commit=str(merge_commit),
                )

            except Exception as e:
                raise GitOperationError("pull", f"Merge failed: {e}")

        raise GitOperationError("pull", "Unable to merge")

    def get_ahead_behind(self, branch_name: str | None = None) -> tuple:
        """
        Get ahead/behind counts for a branch relative to its upstream.

        Args:
            branch_name: Branch name (defaults to current branch)

        Returns:
            Tuple of (ahead, behind) counts
        """
        if branch_name is None:
            if self._repo.head_is_detached:
                return (0, 0)
            branch_name = self._repo.head.shorthand

        try:
            local_branch = self._repo.branches.get(branch_name)
            if local_branch is None:
                return (0, 0)

            upstream = local_branch.upstream
            if upstream is None:
                return (0, 0)

            local_oid = local_branch.target
            upstream_oid = upstream.target

            ahead, behind = self._repo.ahead_behind(local_oid, upstream_oid)
            return (ahead, behind)

        except Exception:
            return (0, 0)

    def get_unpushed_commits(self, branch_name: str | None = None) -> list[str]:
        """
        Get list of commit SHAs that haven't been pushed to upstream.

        For branches with upstream tracking, compares against the upstream.
        For branches without upstream, compares against the default remote branch
        (origin/master or origin/main) to show commits not yet in the main branch.

        Args:
            branch_name: Branch name (defaults to current branch)

        Returns:
            List of commit SHA strings that are ahead of upstream/default branch
        """
        if branch_name is None:
            if self._repo.head_is_detached or self._wrapper.is_head_unborn():
                return []
            try:
                branch_name = self._repo.head.shorthand
            except pygit2.GitError:
                return []

        try:
            local_branch = self._repo.branches.get(branch_name)
            if local_branch is None:
                return []

            local_oid = local_branch.target
            upstream_oid = None

            # Try to get upstream tracking branch
            upstream = local_branch.upstream
            if upstream is not None:
                upstream_oid = upstream.target
            else:
                # No upstream configured - try to find matching remote branch first
                # e.g., for "feature/rebase-test" look for "origin/feature/rebase-test"
                try:
                    remote_ref = self._repo.references.get(f"refs/remotes/origin/{branch_name}")
                    if remote_ref is not None:
                        upstream_oid = remote_ref.target
                except Exception:
                    pass

                # If no matching remote branch, fall back to default remote branch
                if upstream_oid is None:
                    for default_branch in ["origin/master", "origin/main"]:
                        try:
                            remote_ref = self._repo.references.get(f"refs/remotes/{default_branch}")
                            if remote_ref is not None:
                                upstream_oid = remote_ref.target
                                break
                        except Exception:
                            continue

            if upstream_oid is None:
                # No upstream and no default remote branch found
                return []

            ahead, _ = self._repo.ahead_behind(local_oid, upstream_oid)
            if ahead == 0:
                return []

            # Walk commits from local to find those not in upstream
            unpushed = []
            for commit in self._repo.walk(local_oid, pygit2.GIT_SORT_TOPOLOGICAL):
                if self._repo.descendant_of(upstream_oid, commit.id):
                    break
                if commit.id == upstream_oid:
                    break
                unpushed.append(str(commit.id))
                if len(unpushed) >= ahead:
                    break

            return unpushed

        except Exception:
            return []

    def detect_upstream_rebase(self, branch_name: str | None = None) -> UpstreamRebaseInfo | None:
        """
        Detect if upstream branch was force-pushed (rebased).

        This detects the situation where a colleague has rebased and force-pushed
        a branch, causing the local branch to become "orphaned" - its base commits
        no longer exist in the remote history.

        Detection algorithm:
        1. Check if branch is diverged (ahead > 0 AND behind > 0)
        2. Get local commits that are "ahead"
        3. Check if parent commits of local commits exist in remote history
        4. If any parent doesn't exist → force-push detected

        Args:
            branch_name: Branch to check (defaults to current branch)

        Returns:
            UpstreamRebaseInfo if force-push detected, None if normal divergence
            or not diverged at all
        """
        if branch_name is None:
            if self._repo.head_is_detached or self._wrapper.is_head_unborn():
                return None
            try:
                branch_name = self._repo.head.shorthand
            except pygit2.GitError:
                return None

        try:
            local_branch = self._repo.branches.get(branch_name)
            if local_branch is None:
                return None

            upstream = local_branch.upstream
            if upstream is None:
                return None

            local_oid = local_branch.target
            upstream_oid = upstream.target

            # Step 1: Check if diverged
            ahead, behind = self._repo.ahead_behind(local_oid, upstream_oid)

            # Not diverged or only one side has commits → not a rebase situation
            if ahead == 0 or behind == 0:
                return None

            # Step 2: Find merge base
            merge_base = self._repo.merge_base(local_oid, upstream_oid)

            if merge_base is None:
                # No common ancestor at all - definitely force-pushed
                return self._build_rebase_info(
                    branch_name=branch_name,
                    upstream_name=upstream.shorthand,
                    reason="no_common_ancestor",
                    local_oid=local_oid,
                    upstream_oid=upstream_oid,
                    ahead=ahead,
                    behind=behind,
                )

            # Step 3: Get local commits that are ahead and check their parents
            orphaned_commits = []
            for commit in self._repo.walk(local_oid, pygit2.GIT_SORT_TOPOLOGICAL):
                # Stop when we reach the merge base
                if commit.id == merge_base:
                    break
                if self._repo.descendant_of(upstream_oid, commit.id):
                    break

                orphaned_commits.append(commit)
                if len(orphaned_commits) >= ahead:
                    break

            # Step 4: Check if parent commits exist in remote history
            # If a parent of our local commits doesn't exist in remote → orphaned
            for commit in orphaned_commits:
                for parent in commit.parents:
                    # Skip if parent is the merge base (that's expected)
                    if parent.id == merge_base:
                        continue

                    # Check if this parent is an ancestor of upstream
                    # If not, the parent was likely part of commits that got rebased
                    try:
                        is_ancestor = self._repo.descendant_of(upstream_oid, parent.id)
                        if not is_ancestor and parent.id != upstream_oid:
                            # This parent doesn't exist in remote history
                            # → upstream was force-pushed
                            return self._build_rebase_info(
                                branch_name=branch_name,
                                upstream_name=upstream.shorthand,
                                reason="orphaned_parent",
                                local_oid=local_oid,
                                upstream_oid=upstream_oid,
                                ahead=ahead,
                                behind=behind,
                                orphaned_commits=orphaned_commits,
                            )
                    except Exception:
                        # If we can't determine ancestry, assume it's orphaned
                        return self._build_rebase_info(
                            branch_name=branch_name,
                            upstream_name=upstream.shorthand,
                            reason="orphaned_parent",
                            local_oid=local_oid,
                            upstream_oid=upstream_oid,
                            ahead=ahead,
                            behind=behind,
                            orphaned_commits=orphaned_commits,
                        )

            # All parent checks passed - this is normal divergence
            return None

        except Exception as e:
            logger.warning(f"Error detecting upstream rebase: {e}")
            return None

    def _build_rebase_info(
        self,
        branch_name: str,
        upstream_name: str,
        reason: str,
        local_oid: pygit2.Oid,
        upstream_oid: pygit2.Oid,
        ahead: int,
        behind: int,
        orphaned_commits: list | None = None,
    ) -> UpstreamRebaseInfo:
        """Build UpstreamRebaseInfo with commit details."""
        # Get orphaned commit details
        orphaned_list = []
        if orphaned_commits:
            for commit in orphaned_commits[:10]:  # Limit to 10 for display
                orphaned_list.append(
                    {
                        "sha": str(commit.id)[:7],
                        "message_short": commit.message.split("\n")[0][:60],
                    }
                )

        # Get new remote commit details
        new_remote_list = []
        try:
            for count, commit in enumerate(
                self._repo.walk(upstream_oid, pygit2.GIT_SORT_TOPOLOGICAL)
            ):
                if count >= min(behind, 10):  # Limit to 10 for display
                    break
                # Stop if we reach the merge base
                merge_base = self._repo.merge_base(local_oid, upstream_oid)
                if merge_base and commit.id == merge_base:
                    break
                new_remote_list.append(
                    {
                        "sha": str(commit.id)[:7],
                        "message_short": commit.message.split("\n")[0][:60],
                    }
                )
        except Exception:
            pass

        return UpstreamRebaseInfo(
            is_force_push=True,
            reason=reason,
            local_branch=branch_name,
            remote_branch=upstream_name,
            local_commits_ahead=ahead,
            remote_commits_ahead=behind,
            orphaned_commits=orphaned_list,
            new_remote_commits=new_remote_list,
        )
