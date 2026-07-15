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
Git tag operations manager.

This module handles:
- Listing tags (local and remote)
- Creating and deleting tags
- Pushing and fetching tags
- Tag caching for performance
"""

from __future__ import annotations

import logging
import subprocess
import time
from datetime import datetime, timezone
from typing import TYPE_CHECKING

import pygit2

from pygitmerge.core.exceptions import GitOperationError
from pygitmerge.models.repository import Author, Tag
from pygitmerge.utils.ssh_config import get_env_with_ssh
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.core.git_wrapper import GitWrapper

logger = logging.getLogger(__name__)


class GitTagManager:
    """
    Manages Git tag operations.

    This class handles all tag-related functionality including:
    - Listing local and remote tags
    - Creating and deleting tags (local and remote)
    - Pushing and fetching tags
    - Caching for performance optimization

    The manager receives a reference to the GitWrapper to access the repository
    and helper methods.
    """

    def __init__(self, wrapper: GitWrapper) -> None:
        """
        Initialize the tag manager.

        Args:
            wrapper: Parent GitWrapper instance
        """
        self._wrapper = wrapper

        # Tags cache - invalidated by push/pull/fetch/tag operations
        # Tags change infrequently, so we can cache them for longer
        self._tags_cache: list | None = None
        self._tags_cache_time = 0.0
        self._tags_cache_ttl = 300.0  # 5 minutes - tags rarely change
        self._tags_cache_includes_remote = False  # Whether cache includes remote tags
        self._remote_tags_cache: dict | None = None
        self._remote_tags_cache_time = 0.0

    @property
    def _repo(self) -> pygit2.Repository:
        """Access the underlying pygit2 repository."""
        return self._wrapper._repo

    def invalidate_cache(self) -> None:
        """Invalidate the tags cache."""
        self._tags_cache = None
        self._tags_cache_time = 0.0
        self._tags_cache_includes_remote = False
        self._remote_tags_cache = None
        self._remote_tags_cache_time = 0.0

    def get_remote_tag_names(self, remote: str = "origin") -> set[str]:
        """
        Get the set of tag names that exist on the remote.

        Args:
            remote: Remote name (default: origin)

        Returns:
            Set of tag names on the remote
        """
        remote_tags_dict = self.get_remote_tags(remote)
        return set(remote_tags_dict.keys())

    def get_remote_tags(self, remote: str = "origin", use_cache: bool = True) -> dict[str, str]:
        """
        Get remote tags with their commit SHAs.

        PERFORMANCE: This method makes a network call and can be slow.
        Results are cached for 5 minutes by default.

        Args:
            remote: Remote name (default: origin)
            use_cache: Whether to use cached result (default: True)

        Returns:
            Dict mapping tag names to commit SHAs
        """
        # Check cache first
        if use_cache and self._remote_tags_cache is not None:
            cache_age = time.time() - self._remote_tags_cache_time
            if cache_age < self._tags_cache_ttl:
                logger.debug(
                    f"Using cached remote tags (age: {cache_age:.1f}s, "
                    f"{len(self._remote_tags_cache)} tags)"
                )
                return self._remote_tags_cache

        remote_tags: dict[str, str] = {}
        try:
            # Use git ls-remote to get remote tags
            result = subprocess.run(
                ["git", "ls-remote", "--tags", remote],
                capture_output=True,
                text=True,
                cwd=self._repo.workdir or self._repo.path,
                timeout=30,
                env=get_env_with_ssh(),
                **get_subprocess_kwargs(),
            )
            if result.returncode == 0:
                for line in result.stdout.strip().split("\n"):
                    if line and "\t" in line:
                        sha, ref = line.split("\t")
                        # refs/tags/v1.0.0 -> v1.0.0
                        # Prefer ^{} entries (dereferenced tags pointing to commits)
                        if ref.startswith("refs/tags/"):
                            if ref.endswith("^{}"):
                                # Dereferenced tag - points directly to commit
                                tag_name = ref[len("refs/tags/") : -3]
                                remote_tags[tag_name] = sha
                            elif ref[len("refs/tags/") :] not in remote_tags:
                                # Lightweight tag or annotated without ^{} entry yet
                                tag_name = ref[len("refs/tags/") :]
                                remote_tags[tag_name] = sha
        except Exception as e:
            logger.debug(f"Could not get remote tags: {e}")

        # Cache the result (even if empty or failed)
        self._remote_tags_cache = remote_tags
        self._remote_tags_cache_time = time.time()
        logger.debug(f"Cached remote tags: {len(remote_tags)} tags")

        return remote_tags

    def list_tags(
        self,
        sort_by_date: bool = False,
        use_cache: bool = True,
        include_remote: bool = True,
    ) -> list[Tag]:
        """
        List all tags in the repository.

        PERFORMANCE: Tags are cached for 5 minutes. Use use_cache=False to force refresh.
        By default, tags are sorted alphabetically (fast).
        Set sort_by_date=True for chronological sorting (slower, requires
        loading each commit to get its timestamp).

        IMPORTANT: include_remote=True makes a network call (git ls-remote) which can
        take 300-500ms. Set include_remote=False for fast startup (local tags only).

        Args:
            sort_by_date: If True, sort by commit date (newest first).
                         If False (default), sort alphabetically (reverse, so v2 > v1).
            use_cache: Whether to use cached tags (default: True)
            include_remote: If True (default), include remote-only tags and mark
                           local tags with is_on_remote status. If False, only return
                           local tags (much faster, no network call).

        Returns:
            List of Tag objects (local only if include_remote=False)
        """
        from pygitmerge.utils.logging_config import PerfTimer

        # Check cache first (we cache the unsorted tag list)
        # Cache is valid if:
        # 1. use_cache=True and cache exists and is not expired
        # 2. If include_remote=True is requested, cache must include remote tags
        #    (i.e., we can use a remote-inclusive cache for local-only requests,
        #    but not vice versa)
        cache_valid = (
            use_cache
            and self._tags_cache is not None
            and (time.time() - self._tags_cache_time) < self._tags_cache_ttl
            and (not include_remote or self._tags_cache_includes_remote)
        )

        if cache_valid:
            cache_age = time.time() - self._tags_cache_time
            logger.debug(
                f"Using cached tags (age: {cache_age:.1f}s, {len(self._tags_cache)} tags, "
                f"includes_remote={self._tags_cache_includes_remote})"
            )
            # Make a copy to avoid modifying cached data during sorting
            tags = list(self._tags_cache)
            # If local-only was requested but cache has remote, filter them out
            if not include_remote and self._tags_cache_includes_remote:
                tags = [t for t in tags if t.is_local]
            # Apply sorting and return
            if sort_by_date:
                tags = self._sort_tags_by_date(tags)
            else:
                tags.sort(key=lambda t: t.name, reverse=True)
            return tags

        # Cache miss - load tags from repository
        tags = []
        try:
            # Get remote tags with SHAs (only if include_remote=True)
            # This is the slow part - it makes a network call (git ls-remote)
            remote_tags = self.get_remote_tags() if include_remote else {}
            local_tag_names = set()

            with PerfTimer("list_tags_collect") as timer:
                # Collect local tags
                for ref_name in self._repo.references:
                    if ref_name.startswith("refs/tags/"):
                        ref = self._repo.references.get(ref_name)
                        if ref:
                            tag = self._ref_to_tag(ref)
                            if tag:
                                # Mark if tag exists on remote (only if we checked)
                                tag.is_on_remote = (
                                    tag.name in remote_tags if include_remote else None
                                )
                                tag.is_local = True
                                tags.append(tag)
                                local_tag_names.add(tag.name)

                # Add remote-only tags (only if include_remote=True)
                if include_remote:
                    for tag_name, sha in remote_tags.items():
                        if tag_name not in local_tag_names:
                            # Create a remote-only tag entry
                            tag = Tag(
                                name=tag_name,
                                full_name=f"refs/tags/{tag_name}",
                                sha=sha,
                                is_annotated=False,  # Unknown without fetching
                                message=None,
                                tagger=None,
                                commit=None,  # Not available locally
                                is_on_remote=True,
                                is_local=False,
                            )
                            tags.append(tag)

                timer.add_detail("count", len(tags))

            # Cache the unsorted list (before sorting)
            self._tags_cache = list(tags)  # Store a copy
            self._tags_cache_time = time.time()
            self._tags_cache_includes_remote = include_remote
            logger.debug(f"Cached tags: {len(tags)} tags (includes_remote={include_remote})")

            if sort_by_date:
                tags = self._sort_tags_by_date(tags)
            else:
                # Fast path: alphabetical sort (reverse so v2.0 > v1.0)
                tags.sort(key=lambda t: t.name, reverse=True)

        except Exception as e:
            raise GitOperationError("list_tags", str(e))
        return tags

    def _sort_tags_by_date(self, tags: list[Tag]) -> list[Tag]:
        """Sort tags by commit date (newest first)."""
        tags_with_time = []
        for tag in tags:
            if not tag.is_local:
                # Remote-only tags: can't get timestamp without fetching
                commit_time = 0
            else:
                try:
                    commit = self._repo.get(pygit2.Oid(hex=tag.sha))
                    if isinstance(commit, pygit2.Commit):
                        commit_time = commit.commit_time
                    else:
                        # Try to peel to commit
                        commit = self._repo.get(pygit2.Oid(hex=tag.sha)).peel(pygit2.Commit)
                        commit_time = commit.commit_time
                except Exception:
                    commit_time = 0
            tags_with_time.append((tag, commit_time))
        tags_with_time.sort(key=lambda t: t[1], reverse=True)
        return [t[0] for t in tags_with_time]

    def _ref_to_tag(self, ref: pygit2.Reference) -> Tag | None:
        """
        Convert a pygit2 reference to a Tag model.

        Args:
            ref: The reference object

        Returns:
            Tag model or None if not a valid tag
        """
        try:
            tag_name = ref.shorthand
            full_name = ref.name
            target = ref.peel()

            # Check if this is an annotated tag
            tag_obj = None
            try:
                # Try to get the tag object (for annotated tags)
                raw_obj = self._repo.get(ref.target)
                if isinstance(raw_obj, pygit2.Tag):
                    tag_obj = raw_obj
            except Exception:
                pass

            # Get the commit SHA and commit object (might need to peel through tag object)
            commit_model = None
            if isinstance(target, pygit2.Commit):
                commit_sha = str(target.id)
                commit_model = self._wrapper._commit_to_model(target)
            else:
                commit_sha = str(ref.target)

            if tag_obj:
                # Annotated tag
                tagger = None
                if tag_obj.tagger:
                    tagger = Author(
                        name=tag_obj.tagger.name,
                        email=tag_obj.tagger.email,
                        timestamp=datetime.fromtimestamp(tag_obj.tagger.time, tz=timezone.utc),
                    )
                return Tag(
                    name=tag_name,
                    full_name=full_name,
                    sha=commit_sha,
                    is_annotated=True,
                    message=tag_obj.message,
                    tagger=tagger,
                    commit=commit_model,
                )
            else:
                # Lightweight tag
                return Tag(
                    name=tag_name,
                    full_name=full_name,
                    sha=commit_sha,
                    is_annotated=False,
                    commit=commit_model,
                )
        except Exception:
            return None

    def create_tag(
        self, name: str, target: str = "HEAD", message: str | None = None, annotated: bool = True
    ) -> Tag:
        """
        Create a new tag.

        Args:
            name: Tag name
            target: Commit reference to tag (default: HEAD)
            message: Tag message (for annotated tags)
            annotated: Create annotated tag (default: True)

        Returns:
            Created Tag object

        Raises:
            GitOperationError: If tag creation fails or tag already exists
        """
        # Check if tag already exists
        tag_ref = f"refs/tags/{name}"
        if tag_ref in list(self._repo.references):
            raise GitOperationError("create_tag", f"Tag '{name}' already exists")

        try:
            commit = self._wrapper._resolve_commit(target)

            if annotated and message:
                # Create annotated tag
                signature = self._repo.default_signature
                self._repo.create_tag(name, commit.id, pygit2.GIT_OBJECT_COMMIT, signature, message)
            else:
                # Create lightweight tag
                self._repo.references.create(tag_ref, commit.id)

            # Invalidate cache
            self.invalidate_cache()

            # Return the created tag
            ref = self._repo.references.get(tag_ref)
            return self._ref_to_tag(ref)

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("create_tag", str(e))

    def delete_tag(self, name: str) -> None:
        """
        Delete a tag.

        Args:
            name: Tag name

        Raises:
            GitOperationError: If tag doesn't exist or deletion fails
        """
        tag_ref = f"refs/tags/{name}"
        if tag_ref not in list(self._repo.references):
            raise GitOperationError("delete_tag", f"Tag '{name}' not found")

        try:
            self._repo.references.delete(tag_ref)
            self.invalidate_cache()
        except Exception as e:
            raise GitOperationError("delete_tag", str(e))

    def delete_tag_from_remote(self, name: str, remote: str = "origin") -> None:
        """
        Delete a tag from the remote repository.

        Args:
            name: Tag name
            remote: Remote name (default: origin)

        Raises:
            GitOperationError: If deletion fails
        """
        try:
            # Use git push --delete to remove tag from remote
            result = subprocess.run(
                ["git", "push", remote, "--delete", f"refs/tags/{name}"],
                capture_output=True,
                text=True,
                cwd=self._repo.workdir or self._repo.path,
                timeout=60,
                env=get_env_with_ssh(),
                **get_subprocess_kwargs(),
            )
            if result.returncode != 0:
                raise GitOperationError(
                    "delete_tag_from_remote",
                    result.stderr.strip() or f"Failed to delete tag '{name}' from {remote}",
                )
            logger.info(f"Deleted tag '{name}' from remote '{remote}'")
            self.invalidate_cache()
        except subprocess.TimeoutExpired:
            raise GitOperationError("delete_tag_from_remote", "Operation timed out")
        except Exception as e:
            if isinstance(e, GitOperationError):
                raise
            raise GitOperationError("delete_tag_from_remote", str(e))

    def fetch_tag(self, name: str, remote: str = "origin") -> None:
        """
        Fetch a specific tag from the remote repository.

        Args:
            name: Tag name to fetch
            remote: Remote name (default: origin)

        Raises:
            GitOperationError: If fetch fails
        """
        try:
            # Use git fetch to retrieve the tag
            result = subprocess.run(
                ["git", "fetch", remote, f"refs/tags/{name}:refs/tags/{name}"],
                capture_output=True,
                text=True,
                cwd=self._repo.workdir or self._repo.path,
                timeout=60,
                env=get_env_with_ssh(),
                **get_subprocess_kwargs(),
            )
            if result.returncode != 0:
                raise GitOperationError(
                    "fetch_tag",
                    result.stderr.strip() or f"Failed to fetch tag '{name}' from {remote}",
                )
            logger.info(f"Fetched tag '{name}' from remote '{remote}'")
            self.invalidate_cache()
        except subprocess.TimeoutExpired:
            raise GitOperationError("fetch_tag", "Operation timed out")
        except Exception as e:
            if isinstance(e, GitOperationError):
                raise
            raise GitOperationError("fetch_tag", str(e))

    def push_tag(
        self,
        name: str,
        remote_name: str = "origin",
        callbacks: pygit2.RemoteCallbacks | None = None,
    ) -> None:
        """
        Push a single tag to a remote.

        Args:
            name: Tag name to push
            remote_name: Name of remote to push to
            callbacks: Optional callbacks for credentials/progress

        Raises:
            GitOperationError: If tag doesn't exist or push fails
        """
        tag_ref = f"refs/tags/{name}"
        if tag_ref not in list(self._repo.references):
            raise GitOperationError("push_tag", f"Tag '{name}' not found")

        try:
            remote = self._repo.remotes[remote_name]
        except KeyError:
            raise GitOperationError("push_tag", f"Remote '{remote_name}' not found")

        try:
            if callbacks is None:
                from pygitmerge.utils.credentials import get_remote_callbacks

                callbacks = get_remote_callbacks()

            refspec = f"{tag_ref}:{tag_ref}"
            remote.push([refspec], callbacks=callbacks)
            self.invalidate_cache()
        except pygit2.GitError as e:
            raise GitOperationError("push_tag", str(e))
        except Exception as e:
            raise GitOperationError("push_tag", str(e))

    def push_all_tags(self, remote: str = "origin") -> int:
        """
        Push all tags to the remote repository.

        Args:
            remote: Remote name (default: origin)

        Returns:
            Number of tags pushed

        Raises:
            GitOperationError: If push fails
        """
        try:
            # Use git push --tags to push all tags
            result = subprocess.run(
                ["git", "push", remote, "--tags"],
                capture_output=True,
                text=True,
                cwd=self._repo.workdir or self._repo.path,
                timeout=120,
                env=get_env_with_ssh(),
                **get_subprocess_kwargs(),
            )
            if result.returncode != 0:
                raise GitOperationError(
                    "push_all_tags",
                    result.stderr.strip() or "Failed to push tags",
                )

            # Count pushed tags from output (rough estimate)
            output = result.stderr + result.stdout
            pushed_count = output.count("[new tag]")
            logger.info(f"Pushed tags to remote '{remote}'")
            self.invalidate_cache()
            return pushed_count
        except subprocess.TimeoutExpired:
            raise GitOperationError("push_all_tags", "Operation timed out")
        except Exception as e:
            if isinstance(e, GitOperationError):
                raise
            raise GitOperationError("push_all_tags", str(e))

    def get_tag(self, name: str) -> Tag | None:
        """
        Get a tag by name.

        Args:
            name: Tag name

        Returns:
            Tag object or None if not found
        """
        tag_ref = f"refs/tags/{name}"
        try:
            ref = self._repo.references.get(tag_ref)
            if ref:
                return self._ref_to_tag(ref)
        except Exception:
            pass
        return None

    def checkout_tag(self, name: str) -> None:
        """
        Checkout a tag (results in detached HEAD).

        Args:
            name: Tag name

        Raises:
            GitOperationError: If tag doesn't exist or checkout fails
        """
        tag_ref = f"refs/tags/{name}"
        try:
            ref = self._repo.references.get(tag_ref)
            if not ref:
                raise GitOperationError("checkout_tag", f"Tag '{name}' not found")

            # Get the commit the tag points to
            target = ref.peel(pygit2.Commit)

            # Checkout the commit (detached HEAD)
            self._repo.checkout_tree(target)
            self._repo.set_head(target.id)

        except GitOperationError:
            raise
        except Exception as e:
            raise GitOperationError("checkout_tag", str(e))
