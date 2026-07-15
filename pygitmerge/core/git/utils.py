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
Git utility functions and decorators.

This module contains shared utilities used across GitWrapper and its managers:
- Operation logging decorator
- Synthetic output generation for pygit2 operations
- Internal command detection
"""

from __future__ import annotations

import functools
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def is_internal_command(op_name: str) -> bool:
    """
    Determine if a command is internal (background) or user-initiated.

    Internal commands are typically read-only operations for UI updates.
    User commands are explicit actions that modify the repository state.

    Args:
        op_name: Operation name

    Returns:
        True if internal, False if user-initiated
    """
    # Internal commands: read-only operations for UI/status updates
    internal_prefixes = ("get_", "list_", "is_", "has_", "check_", "find_")
    internal_names = {
        "status",
        "diff",
        "log",
        "branches",
        "remotes",
        "tags",
        "stash_list",
        "ahead_behind",
    }

    # Check prefixes
    if any(op_name.startswith(prefix) for prefix in internal_prefixes):
        return True

    # Check exact names
    return op_name in internal_names


def generate_pygit2_output(op_name: str, log_args: dict, result: any) -> str:
    """
    Generate synthetic stdout for successful pygit2 operations.

    Since pygit2 is a library (not subprocess), there's no actual stdout/stderr.
    This function generates human-readable output messages for the Git Commands Panel.

    Note: op_name comes from @log_git_operation decorator, NOT from the function name.
    E.g., stage_file() uses @log_git_operation("stage") → op_name = "stage".

    Args:
        op_name: Operation name (from decorator)
        log_args: Logged arguments
        result: Operation result

    Returns:
        Synthetic stdout message
    """
    # Checkout operations
    if op_name in ("checkout", "checkout_branch"):
        branch = log_args.get("name", "branch")
        return f"Switched to branch '{branch}'"

    if op_name == "checkout_commit":
        commit = log_args.get("commit_sha", "commit")[:7]
        return f"HEAD is now at {commit}"

    if op_name == "checkout_file":
        ref = log_args.get("ref", "HEAD")
        file_path = log_args.get("file_path", "")
        if file_path:
            return f"Updated '{file_path}' from {ref}"
        return f"Updated 1 path from {ref}"

    # Branch operations
    if op_name in ("branch_create", "create_branch"):
        name = log_args.get("name", "branch")
        start = log_args.get("start_point", "HEAD")
        if start and start != "HEAD":
            return f"Branch '{name}' created from '{start}'"
        return f"Branch '{name}' created"

    if op_name in ("branch_delete", "delete_branch"):
        name = log_args.get("name", "branch")
        return f"Deleted branch '{name}'"

    if op_name in ("branch_rename", "rename_branch"):
        old = log_args.get("old_name", "old")
        new = log_args.get("new_name", "new")
        return f"Renamed branch '{old}' to '{new}'"

    if op_name == "rename_branch_with_remote":
        old = log_args.get("old_name", "old")
        new = log_args.get("new_name", "new")
        return f"Renamed branch '{old}' to '{new}' (local and remote)"

    if op_name == "delete_remote_branch":
        branch = log_args.get("branch_name", log_args.get("branch", "branch"))
        remote = log_args.get("remote_name", log_args.get("remote", "origin"))
        return f"Deleted remote branch '{remote}/{branch}'"

    if op_name == "publish_branch":
        branch = log_args.get("branch_name", log_args.get("branch", "branch"))
        remote = log_args.get("remote_name", log_args.get("remote", "origin"))
        return f"Branch '{branch}' published to '{remote}'"

    if op_name == "set_upstream":
        branch = log_args.get("branch_name", "branch")
        upstream = log_args.get("upstream", "")
        return f"Branch '{branch}' set up to track '{upstream}'"

    if op_name == "unset_upstream":
        branch = log_args.get("branch_name", "branch")
        return f"Removed upstream tracking for '{branch}'"

    # Staging operations (op_name from decorators: "stage", "unstage", "stage_all", etc.)
    if op_name in ("stage", "stage_file"):
        file_path = log_args.get("file_path", "")
        if file_path:
            return f"Changes to '{file_path}' staged for commit"
        return "Changes staged for commit"

    if op_name == "stage_all":
        return "All changes staged for commit"

    if op_name in ("unstage", "unstage_file"):
        file_path = log_args.get("file_path", "")
        if file_path:
            return f"'{file_path}' unstaged"
        return "Changes unstaged"

    if op_name == "unstage_all":
        return "All changes unstaged"

    if op_name in ("discard", "discard_changes"):
        file_path = log_args.get("file_path", "")
        if file_path:
            return f"Changes to '{file_path}' discarded"
        return "Changes discarded"

    if op_name == "delete_untracked":
        file_path = log_args.get("file_path", "")
        if file_path:
            return f"Deleted untracked file '{file_path}'"
        return "Deleted untracked file"

    if op_name == "stage_resolved":
        file_path = log_args.get("file_path", "")
        if file_path:
            return f"Marked '{file_path}' as resolved"
        return "Conflict marked as resolved"

    if op_name == "restore_conflict":
        file_path = log_args.get("file_path", "")
        if file_path:
            return f"Restored conflict markers in '{file_path}'"
        return "Conflict markers restored"

    # Commit operations
    if op_name == "commit":
        msg = log_args.get("message", "")
        if log_args.get("amend"):
            if result and isinstance(result, str):
                return f"[{result[:7]}] Amended commit"
            return "Amended last commit"
        if result and isinstance(result, str):
            sha = result[:7]
            return f"[{sha}] Commit created"
        return "Commit created"

    if op_name == "reword_commit_message":
        return "Commit message updated"

    # Merge operations
    if op_name == "merge":
        branch = log_args.get("branch", "branch")
        if result and hasattr(result, "is_fast_forward") and result.is_fast_forward:
            return f"Fast-forward merge from '{branch}'"
        return f"Merged branch '{branch}'"

    if op_name == "merge_abort":
        return "Merge aborted"

    # Rebase operations
    if op_name in ("rebase", "start_rebase"):
        onto = log_args.get("onto", "")
        if onto:
            return f"Rebasing onto '{onto}'"
        return "Rebase started"

    if op_name == "rebase_continue":
        return "Rebase continued"

    if op_name == "rebase_abort":
        return "Rebase aborted"

    if op_name == "rebase_skip":
        return "Skipped current commit during rebase"

    if op_name in ("rebase_interactive", "rebase_execute"):
        return "Interactive rebase in progress"

    # Cherry-pick operations
    if op_name == "cherry_pick":
        sha = log_args.get("commit_sha", "commit")[:7]
        return f"Cherry-picked commit {sha}"

    if op_name == "cherry_pick_continue":
        return "Cherry-pick continued"

    if op_name == "cherry_pick_abort":
        return "Cherry-pick aborted"

    # Revert operations
    if op_name == "revert":
        sha = log_args.get("commit_sha", "commit")[:7]
        return f"Reverted commit {sha}"

    if op_name == "revert_abort":
        return "Revert aborted"

    # Stash operations
    if op_name == "stash_save":
        msg = log_args.get("message", "")
        if msg:
            return f"Saved working directory: {msg}"
        return "Saved working directory and index state"

    if op_name == "stash_apply":
        index = log_args.get("index", 0)
        return f"Applied stash@{{{index}}}"

    if op_name == "stash_drop":
        index = log_args.get("index", 0)
        return f"Dropped stash@{{{index}}}"

    if op_name == "stash_clear":
        return "All stashes cleared"

    if op_name == "stash_list":
        if result and isinstance(result, str) and "items" in result:
            return result
        return "Listed stashes"

    # Tag operations
    if op_name in ("tag_create", "create_tag"):
        name = log_args.get("name", "tag")
        return f"Created tag '{name}'"

    if op_name in ("tag_delete", "delete_tag"):
        name = log_args.get("name", "tag")
        return f"Deleted tag '{name}'"

    if op_name == "tag_delete_remote":
        name = log_args.get("name", "tag")
        remote = log_args.get("remote", "origin")
        return f"Deleted tag '{name}' from '{remote}'"

    if op_name in ("push_tag", "fetch_tag"):
        name = log_args.get("name", "tag")
        remote = log_args.get("remote", "origin")
        action = "Pushed" if "push" in op_name else "Fetched"
        return f"{action} tag '{name}' to/from '{remote}'"

    if op_name == "push_all_tags":
        remote = log_args.get("remote", "origin")
        if result and isinstance(result, int):
            return f"Pushed {result} tags to '{remote}'"
        return f"Pushed all tags to '{remote}'"

    # Remote operations
    if op_name == "fetch":
        remote = log_args.get("remote", "origin")
        return f"Fetched from '{remote}'"

    if op_name == "fetch_all":
        return "Fetched from all remotes"

    if op_name == "pull":
        remote = log_args.get("remote", "origin")
        return f"Pulled from '{remote}'"

    if op_name == "push":
        remote = log_args.get("remote", "origin")
        branch = log_args.get("branch", "")
        if branch:
            return f"Pushed to '{remote}/{branch}'"
        return f"Pushed to '{remote}'"

    # Reset
    if op_name == "reset":
        mode = log_args.get("mode", "mixed")
        sha = log_args.get("commit_sha", "")[:7] if log_args.get("commit_sha") else ""
        if sha:
            return f"Reset ({mode}) to {sha}"
        return f"Reset ({mode})"

    # Restore
    if op_name == "restore":
        file_path = log_args.get("file_path", "")
        sha = log_args.get("commit_sha", "")[:7] if log_args.get("commit_sha") else ""
        if file_path and sha:
            return f"Restored '{file_path}' from {sha}"
        return "File restored"

    # Clone
    if op_name == "clone":
        url = log_args.get("url", "")
        target = log_args.get("target_path", "")
        if url:
            return f"Cloned '{url}' into '{target}'"
        return "Repository cloned"

    # Revert abort
    if op_name == "revert_abort":
        return "Revert aborted"

    # Status
    if op_name in ("status", "get_working_directory_status"):
        try:
            if result and hasattr(result, "unstaged_changes"):
                parts = []
                changed = len(result.unstaged_changes)
                staged = len(result.staged_changes)
                untracked = len(result.untracked_files)
                conflicts = len(result.conflicted_files)
                if staged > 0:
                    parts.append(f"{staged} staged")
                if changed > 0:
                    parts.append(f"{changed} modified")
                if untracked > 0:
                    parts.append(f"{untracked} untracked")
                if conflicts > 0:
                    parts.append(f"{conflicts} conflicted")
                if parts:
                    return "Status: " + ", ".join(parts)
                return "Status: working tree clean"
        except Exception:
            pass
        return "Status: checked"

    # --- Internal / read-only operations ---

    # Branches
    if op_name == "list_branches":
        if result and isinstance(result, list):
            return f"{len(result)} branch(es)"
        return "Branches listed"

    # Tags
    if op_name == "list_tags":
        if result and isinstance(result, list):
            return f"{len(result)} tag(s)"
        return "Tags listed"

    # Commits
    if op_name == "list_commits":
        if result and isinstance(result, list):
            return f"{len(result)} commit(s)"
        return "Commits listed"

    # Remotes
    if op_name == "list_remotes":
        if result and isinstance(result, list):
            names = [getattr(r, "name", str(r)) for r in result]
            return ", ".join(names) if names else "No remotes"
        return "Remotes listed"

    # Ahead/Behind
    if op_name == "ahead_behind":
        if result and isinstance(result, tuple) and len(result) == 2:
            ahead, behind = result
            return f"ahead {ahead}, behind {behind}"
        return "Ahead/behind checked"

    # Repository info
    if op_name == "get_repository_info":
        if result and hasattr(result, "current_branch"):
            return f"Branch: {result.current_branch}"
        return "Repository info loaded"

    # Generic fallback
    return ""


def log_git_operation(
    operation_name: str = None, invalidates_status: bool = True, invalidates_tags: bool = False
):
    """
    Decorator to log Git operations with timing and error tracking.

    Also emits events to the Git Command Panel for UI display.
    Optionally invalidates the status cache and/or tags cache after the operation.

    Args:
        operation_name: Optional name for the operation (defaults to function name)
        invalidates_status: Whether this operation invalidates the status cache (default: True)
        invalidates_tags: Whether this operation invalidates the tags cache (default: False)
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Import here to avoid circular imports
            from pygitmerge.core.git_events import emit_git_command
            from pygitmerge.utils.logging_config import log_git_operation as log_op

            op_name = operation_name or func.__name__

            # Prepare args for logging (skip 'self')
            log_args = {}
            if len(args) > 1:
                # Get function parameter names
                import inspect

                sig = inspect.signature(func)
                param_names = list(sig.parameters.keys())[1:]  # Skip 'self'
                for i, arg in enumerate(args[1:]):
                    if i < len(param_names):
                        # Convert Path objects to strings for logging
                        if isinstance(arg, Path):
                            log_args[param_names[i]] = str(arg)
                        elif isinstance(arg, str | int | bool | float):
                            log_args[param_names[i]] = arg
                        else:
                            log_args[param_names[i]] = type(arg).__name__

            # Add relevant kwargs
            for k, v in kwargs.items():
                if isinstance(v, Path):
                    log_args[k] = str(v)
                elif isinstance(v, str | int | bool | float):
                    log_args[k] = v
                elif v is not None:
                    log_args[k] = type(v).__name__

            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.time() - start_time) * 1000

                # Invalidate status cache if this operation modifies working directory state
                if invalidates_status and args and hasattr(args[0], "invalidate_status_cache"):
                    args[0].invalidate_status_cache()

                # Invalidate tags cache if this operation modifies tags
                if invalidates_tags and args and hasattr(args[0], "_invalidate_tags_cache"):
                    args[0]._invalidate_tags_cache()

                # Summarize result for logging
                result_summary = None
                if result is not None:
                    if isinstance(result, bool):
                        result_summary = str(result)
                    elif isinstance(result, list | tuple):
                        result_summary = f"{len(result)} items"
                    elif hasattr(result, "__class__"):
                        result_summary = result.__class__.__name__

                log_op(
                    op_name,
                    args=log_args,
                    result=result_summary,
                    duration_ms=duration_ms,
                    source="USER",
                )

                # Emit event for Git Command Panel
                # Check if instance has _current_backend attribute
                backend = "pygit2"
                if args and hasattr(args[0], "_current_backend"):
                    backend = args[0]._current_backend
                    # Reset to configured default after reading
                    default_backend = getattr(args[0], "_default_backend", "pygit2")
                    args[0]._current_backend = default_backend

                # Get stdout/stderr from CLI backend if available
                stdout, stderr = "", ""
                if backend == "cli":
                    try:
                        from pygitmerge.core.git_cli_backend import (
                            clear_last_command_output,
                            get_last_command_output,
                        )

                        stdout, stderr = get_last_command_output()
                        clear_last_command_output()

                        # Replace machine-readable CLI output with human-readable format
                        # for status commands (they use --porcelain=v2 internally)
                        if op_name in ("status", "get_working_directory_status") and stdout:
                            # Parse porcelain output to count changes
                            lines = stdout.strip().split("\n")
                            changed_files = sum(
                                1
                                for line in lines
                                if line.startswith("1 ") or line.startswith("2 ")
                            )
                            untracked_files = sum(1 for line in lines if line.startswith("? "))

                            # Generate human-readable summary
                            parts = []
                            if changed_files > 0:
                                parts.append(
                                    f"{changed_files} geänderte Datei{'en' if changed_files != 1 else ''}"
                                )
                            if untracked_files > 0:
                                parts.append(
                                    f"{untracked_files} unversionierte Datei{'en' if untracked_files != 1 else ''}"
                                )

                            if parts:
                                stdout = "Status: " + ", ".join(parts)
                            else:
                                stdout = "Status: Arbeitsverzeichnis sauber (keine Änderungen)"
                    except ImportError:
                        pass

                # Generate synthetic output if no CLI output was captured.
                # This handles two cases:
                # 1. backend == "pygit2" (always needs synthetic output)
                # 2. backend == "cli" but the operation used pygit2 internally
                #    (e.g. commit, stage via pygit2 when default backend is CLI)
                if not stdout:
                    stdout = generate_pygit2_output(op_name, log_args, result)

                # Determine source (user vs internal)
                source = "internal" if is_internal_command(op_name) else "user"

                emit_git_command(
                    op_name,
                    log_args,
                    duration_ms,
                    success=True,
                    backend=backend,
                    stdout=stdout,
                    stderr=stderr,
                    source=source,
                )

                return result

            except Exception as e:
                duration_ms = (time.time() - start_time) * 1000

                # Also invalidate cache on error - state might have partially changed
                if invalidates_status and args and hasattr(args[0], "invalidate_status_cache"):
                    args[0].invalidate_status_cache()

                # Invalidate tags cache on error too
                if invalidates_tags and args and hasattr(args[0], "_invalidate_tags_cache"):
                    args[0]._invalidate_tags_cache()

                log_op(op_name, args=log_args, error=e, duration_ms=duration_ms, source="USER")

                # Emit event for Git Command Panel (with error)
                # Check if instance has _current_backend attribute
                backend = "pygit2"
                if args and hasattr(args[0], "_current_backend"):
                    backend = args[0]._current_backend
                    # Reset to configured default after reading
                    default_backend = getattr(args[0], "_default_backend", "pygit2")
                    args[0]._current_backend = default_backend

                # Get stdout/stderr from CLI backend if available
                stdout, stderr = "", ""
                if backend == "cli":
                    try:
                        from pygitmerge.core.git_cli_backend import (
                            clear_last_command_output,
                            get_last_command_output,
                        )

                        stdout, stderr = get_last_command_output()
                        clear_last_command_output()
                    except ImportError:
                        pass

                # For pygit2 (or CLI without stderr), use exception message as stderr
                if not stderr:
                    stderr = str(e)

                # Determine source (user vs internal)
                source = "internal" if is_internal_command(op_name) else "user"

                emit_git_command(
                    op_name,
                    log_args,
                    duration_ms,
                    success=False,
                    backend=backend,
                    stdout=stdout,
                    stderr=stderr,
                    source=source,
                )

                raise

        return wrapper

    return decorator
