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
Git Command Explanations for the Git Command Panel.

Provides translated explanations for Git commands to help users
understand what's happening behind the scenes.
"""

import logging
import shlex
from collections import Counter
from functools import partial

from PyQt6.QtCore import QCoreApplication

logger = logging.getLogger(__name__)
_git_logger = logging.getLogger("pygitmerge.git")


def _tr(source: str) -> str:
    """Translate a source string using the Qt translation system."""
    return QCoreApplication.translate("GitCommandExplainer", source)


# Mapping of internal operation names to real Git commands
# Format: internal_name -> (git_command, default_explanation)
INTERNAL_TO_GIT_COMMAND: dict[str, tuple[str, str]] = {
    # === Staging / Working Directory ===
    "stage": ("add", _tr("Adds changes to the staging area")),
    "stage_all": ("add .", _tr("Adds all changes to the staging area")),
    "stage_resolved": ("add", _tr("Marks conflict as resolved")),
    "unstage": ("restore --staged", _tr("Removes changes from the staging area")),
    "unstage_all": ("restore --staged .", _tr("Removes all changes from the staging area")),
    "discard": ("restore", _tr("Discards changes in the working directory")),
    "delete_untracked": ("clean", _tr("Deletes untracked file")),
    "restore": ("restore", _tr("Restores a file")),
    "restore_conflict": ("restore", _tr("Restores conflict state")),
    # === Checkout ===
    "checkout": ("checkout", _tr("Switches to a branch")),
    "checkout_commit": ("checkout", _tr("Switches to a commit")),
    "checkout_file": ("checkout", _tr("Restores a file")),
    # === Branch ===
    "branch_create": ("branch", _tr("Creates a new branch")),
    "branch_delete": ("branch", _tr("Deletes a branch")),
    "branch_rename": ("branch -m", _tr("Renames a branch")),
    "delete_remote_branch": ("push", _tr("Deletes a remote branch")),
    "rename_branch_with_remote": ("branch -m", _tr("Renames branch (with remote)")),
    "set_upstream": ("branch --set-upstream-to", _tr("Sets upstream branch")),
    "unset_upstream": ("branch --unset-upstream", _tr("Removes upstream branch")),
    "publish_branch": ("push -u", _tr("Publishes branch to remote")),
    # === Commit ===
    "commit": ("commit", _tr("Creates a new commit")),
    "reword_commit_message": ("commit --amend", _tr("Changes the commit message")),
    # === Merge ===
    "merge": ("merge", _tr("Merges branches together")),
    "merge_abort": ("merge --abort", _tr("Aborts the merge")),
    # === Rebase ===
    "rebase": ("rebase", _tr("Rebases the current branch")),
    "rebase_interactive": ("rebase -i", _tr("Starts interactive rebase")),
    "rebase_execute": ("rebase --continue", _tr("Executes rebase")),
    "rebase_continue": ("rebase --continue", _tr("Continues the rebase")),
    "rebase_abort": ("rebase --abort", _tr("Aborts the rebase")),
    "rebase_skip": ("rebase --skip", _tr("Skips the current commit")),
    # === Cherry-pick ===
    "cherry_pick": ("cherry-pick", _tr("Applies a commit")),
    "cherry_pick_continue": ("cherry-pick --continue", _tr("Continues cherry-pick")),
    "cherry_pick_abort": ("cherry-pick --abort", _tr("Aborts cherry-pick")),
    # === Revert ===
    "revert": ("revert", _tr("Reverts a commit")),
    "revert_abort": ("revert --abort", _tr("Aborts revert")),
    # === Reset ===
    "reset": ("reset", _tr("Resets changes")),
    # === Remote (fetch/push/pull) ===
    "fetch": ("fetch", _tr("Fetches changes from remote")),
    "fetch_all": ("fetch --all", _tr("Fetches changes from all remotes")),
    "push": ("push", _tr("Pushes commits to remote")),
    "pull": ("pull", _tr("Fetches and integrates changes")),
    "clone": ("clone", _tr("Clones a repository")),
    # === Tag ===
    "tag_create": ("tag", _tr("Creates a tag")),
    "tag_delete": ("tag -d", _tr("Deletes a tag")),
    "tag_delete_remote": ("push", _tr("Deletes a remote tag")),
    "fetch_tag": ("fetch", _tr("Fetches a tag from remote")),
    "push_tag": ("push", _tr("Pushes a tag to remote")),
    "push_all_tags": ("push --tags", _tr("Pushes all tags to remote")),
    # === Stash ===
    "stash_save": ("stash", _tr("Stashes changes temporarily")),
    "stash_apply": ("stash apply", _tr("Applies stashed changes (keeps stash)")),
    "stash_drop": ("stash drop", _tr("Drops a stash entry")),
    "stash_list": ("stash list", _tr("Lists all stash entries")),
    "stash_clear": ("stash clear", _tr("Clears all stash entries")),
    # === Internal / Read-only ===
    "status": ("status", _tr("Shows the working directory status")),
    "get_repository_info": ("rev-parse", _tr("Reads repository information")),
    "list_branches": ("branch", _tr("Lists all branches")),
    "list_tags": ("tag -l", _tr("Lists all tags")),
    "list_commits": ("log", _tr("Shows the commit history")),
    "list_remotes": ("remote -v", _tr("Lists all remotes")),
    "ahead_behind": ("rev-list --left-right --count", _tr("Checks ahead/behind status")),
    # === Legacy aliases (not emitted by decorators, kept for compatibility) ===
    "stage_file": ("add", _tr("Adds a file to the staging area")),
    "unstage_file": ("restore --staged", _tr("Removes a file from the staging area")),
    "discard_file": ("restore", _tr("Discards changes of a file")),
    "discard_all": ("restore .", _tr("Discards all changes")),
    "create_branch": ("branch", _tr("Creates a new branch")),
    "delete_branch": ("branch", _tr("Deletes a branch")),
    "rename_branch": ("branch -m", _tr("Renames a branch")),
    "checkout_branch": ("checkout", _tr("Switches to a branch")),
    "create_commit": ("commit", _tr("Creates a new commit")),
    "amend_commit": ("commit --amend", _tr("Amends the last commit")),
    "pull_remote": ("pull", _tr("Fetches and integrates changes from remote")),
    "push_remote": ("push", _tr("Pushes commits to remote")),
    "get_status": ("status", _tr("Shows the working directory status")),
    "get_branches": ("branch -a", _tr("Lists all branches")),
    "get_commits": ("log", _tr("Shows the commit history")),
    "get_remotes": ("remote -v", _tr("Lists all remote repositories")),
    "get_diff": ("diff", _tr("Shows differences")),
    "get_file_diff": ("diff", _tr("Shows changes of a file")),
    "stash_changes": ("stash", _tr("Stashes changes temporarily")),
    "stash_pop": ("stash pop", _tr("Applies stashed changes")),
    "start_merge": ("merge", _tr("Starts a merge")),
    "abort_merge": ("merge --abort", _tr("Aborts the merge")),
    "start_rebase": ("rebase", _tr("Starts a rebase")),
    "continue_rebase": ("rebase --continue", _tr("Continues the rebase")),
    "abort_rebase": ("rebase --abort", _tr("Aborts the rebase")),
    "skip_rebase": ("rebase --skip", _tr("Skips the current commit")),
    "resolve_conflict": ("add", _tr("Marks conflict as resolved")),
}


# Mapping of Git commands to explanations
GIT_COMMAND_EXPLANATIONS: dict[str, dict[str, str]] = {
    "status": {
        "short": _tr("Shows the working directory status"),
        "long": _tr(
            "Shows which files have been modified, added, or deleted.\n"
            "- Unstaged: Changes not yet marked for a commit\n"
            "- Staged: Changes that will be saved in the next commit\n"
            "- Untracked: New files that Git does not know about yet"
        ),
        "docs": "concepts/commits",
    },
    "checkout": {
        "short": _tr("Switches to a branch or commit"),
        "long": _tr(
            "Updates the working directory to the state of the target.\n"
            "- Branch: Switches the active development branch\n"
            "- Commit: Enters 'detached HEAD' state\n"
            "- File: Restores a file to a previous state"
        ),
        "docs": "concepts/branches",
    },
    "switch": {
        "short": _tr("Switches to another branch"),
        "long": _tr(
            "Modern replacement for 'git checkout' for switching branches.\n"
            "Safer than checkout, as it only works for branches\n"
            "and cannot accidentally overwrite files."
        ),
        "docs": "concepts/branches",
    },
    "add": {
        "short": _tr("Adds changes to the staging area"),
        "long": _tr(
            "Marks changes for the next commit.\n"
            "The staging area is like a preparation area:\n"
            "Here you collect all changes that should be\n"
            "saved together in one commit."
        ),
        "docs": "concepts/commits",
    },
    "commit": {
        "short": _tr("Saves the staged changes as a new commit"),
        "long": _tr(
            "Creates a snapshot of all changes in the staging area.\n"
            "Each commit has:\n"
            "- A unique ID (SHA)\n"
            "- An author and timestamp\n"
            "- A message describing the changes\n"
            "- A reference to the previous commit (parent)"
        ),
        "docs": "concepts/commits",
    },
    "merge": {
        "short": _tr("Merges two branches together"),
        "long": _tr(
            "Combines the changes from one branch into the current one.\n"
            "- Fast-Forward: If no conflicts, simply fast-forwards\n"
            "- Merge commit: For parallel changes, a new commit is created\n"
            "- Conflict: For contradictory changes, manual resolution is required"
        ),
        "docs": "concepts/merging",
    },
    "push": {
        "short": _tr("Pushes local commits to the remote repository"),
        "long": _tr(
            "Transfers your local commits to the server (e.g. GitHub).\n"
            "Other team members can then fetch these changes.\n"
            "Push only works if your local branch is based on the\n"
            "latest state of the remote branch."
        ),
        "docs": "concepts/remotes",
    },
    "pull": {
        "short": _tr("Fetches and integrates changes from remote"),
        "long": _tr(
            "Combines 'fetch' and 'merge' in one command:\n"
            "1. Fetches new commits from the server\n"
            "2. Integrates them into your local branch\n"
            "Conflicts must be resolved first if they occur."
        ),
        "docs": "concepts/remotes",
    },
    "fetch": {
        "short": _tr("Fetches changes from remote (without merging)"),
        "long": _tr(
            "Downloads new commits from the server without integrating them.\n"
            "Useful to see what others have changed\n"
            "before you decide whether to adopt the changes."
        ),
        "docs": "concepts/remotes",
    },
    "branch": {
        "short": _tr("Lists, creates, or deletes branches"),
        "long": _tr(
            "Branches are independent lines of development.\n"
            "- Create: Starts a new line of development\n"
            "- Delete: Removes a branch that is no longer needed\n"
            "- List: Shows all available branches"
        ),
        "docs": "concepts/branches",
    },
    "rebase": {
        "short": _tr("Reapplies commits on a new base"),
        "long": _tr(
            "Moves your commits to a new starting point.\n"
            "Unlike merge: Creates a linear history\n"
            "without merge commits. The commit IDs change in the process.\n"
            "Caution: Do not use on already pushed branches!"
        ),
        "docs": "concepts/rebasing",
    },
    "stash": {
        "short": _tr("Stashes changes temporarily"),
        "long": _tr(
            "Puts uncommitted changes on a stack.\n"
            "Useful when you:\n"
            "- Need to quickly switch branches\n"
            "- Want to try something without committing\n"
            "- Want to temporarily set aside changes"
        ),
        "docs": "features/stash",
    },
    "reset": {
        "short": _tr("Resets HEAD to a specific state"),
        "long": _tr(
            "Moves the branch pointer and optionally the working directory.\n"
            "- --soft: Only move HEAD, keep changes\n"
            "- --mixed: Reset HEAD + staging (default)\n"
            "- --hard: Reset everything (caution: data loss!)"
        ),
        "docs": "concepts/commits",
    },
    "diff": {
        "short": _tr("Shows differences between versions"),
        "long": _tr(
            "Compares files or commits with each other.\n"
            "Shows exactly which lines were added (+),\n"
            "removed (-), or modified."
        ),
        "docs": "features/changes-view",
    },
    "log": {
        "short": _tr("Shows the commit history"),
        "long": _tr(
            "Lists all commits in reverse chronological order.\n"
            "Shows SHA, author, date, and commit message."
        ),
        "docs": "features/commit-history",
    },
    "cherry-pick": {
        "short": _tr("Applies a single commit to the current branch"),
        "long": _tr(
            "Copies the changes of a specific commit.\n"
            "Useful for transferring individual fixes or features\n"
            "from one branch to another\n"
            "without merging the entire branch."
        ),
        "docs": "concepts/merging",
    },
    "clone": {
        "short": _tr("Creates a local copy of a repository"),
        "long": _tr(
            "Downloads a complete repository from the server.\n"
            "Contains the entire history and all branches.\n"
            "The first step to contribute to a project."
        ),
        "docs": "concepts/remotes",
    },
    "init": {
        "short": _tr("Creates a new Git repository"),
        "long": _tr(
            "Initializes a new, empty repository in the current directory.\n"
            "Creates the .git folder where Git stores all data."
        ),
        "docs": "concepts/what-is-git",
    },
    "remote": {
        "short": _tr("Manages remote repositories"),
        "long": _tr(
            "Shows, adds, or removes connections to remote servers.\n"
            "Remotes are references to copies of the repository on other servers."
        ),
        "docs": "concepts/remotes",
    },
    "restore": {
        "short": _tr("Restores files"),
        "long": _tr(
            "Modern replacement for 'git checkout' for restoring files.\n"
            "- Discards changes in the working directory\n"
            "- Can also remove from the staging area"
        ),
        "docs": "features/changes-view",
    },
    "rm": {
        "short": _tr("Removes files from the repository"),
        "long": _tr(
            "Deletes files and marks the deletion for the next commit.\n"
            "With --cached: Only removes from Git, keeps the file locally."
        ),
        "docs": "concepts/commits",
    },
    "mv": {
        "short": _tr("Moves or renames files"),
        "long": _tr(
            "Moves a file and informs Git about the change.\n"
            "Git can then track the file history even after renaming."
        ),
        "docs": "concepts/commits",
    },
    "tag": {
        "short": _tr("Creates or manages tags"),
        "long": _tr(
            "Tags mark important points in the history (e.g. releases).\n"
            "- Lightweight: Simple reference to a commit\n"
            "- Annotated: With message, author, and date"
        ),
        "docs": "concepts/commits",
    },
    "show": {
        "short": _tr("Shows information about an object"),
        "long": _tr(
            "Shows details about commits, tags, or other Git objects.\n"
            "For commits: Shows message, author, and the changes."
        ),
        "docs": "features/commit-history",
    },
    "blame": {
        "short": _tr("Shows who changed which line"),
        "long": _tr(
            "Annotates each line of a file with the last commit\n"
            "that changed that line. Useful for code reviews."
        ),
        "docs": "features/commit-history",
    },
    "bisect": {
        "short": _tr("Finds the commit that introduced a bug"),
        "long": _tr(
            "Binary search through the commit history.\n"
            "Git helps find the faulty commit in logarithmic time."
        ),
        "docs": "concepts/commits",
    },
    "reflog": {
        "short": _tr("Shows the history of all HEAD changes"),
        "long": _tr(
            "The safety net for Git! Shows all actions, including deleted commits.\n"
            "Useful for recovering accidentally lost work."
        ),
        "docs": "troubleshooting",
    },
    "clean": {
        "short": _tr("Removes untracked files"),
        "long": _tr(
            "Deletes files that are not managed by Git.\nCaution: This action cannot be undone!"
        ),
        "docs": "features/changes-view",
    },
    "config": {
        "short": _tr("Shows or sets Git configuration"),
        "long": _tr(
            "Configures Git settings such as name, email, or behavior.\n"
            "- --global: For all repositories of the user\n"
            "- --local: Only for the current repository"
        ),
        "docs": "getting-started",
    },
}


def translate_internal_command(command: str) -> tuple[str, str | None]:
    """
    Translate internal operation name to git command.

    Args:
        command: Internal command name (e.g., "stage_all")

    Returns:
        Tuple of (git_command, default_explanation) or (original, None) if not found
    """
    cmd_lower = command.lower().strip()

    # Check if it's an internal command
    if cmd_lower in INTERNAL_TO_GIT_COMMAND:
        git_cmd, explanation = INTERNAL_TO_GIT_COMMAND[cmd_lower]
        return git_cmd, explanation

    return command, None


def get_explanation(command: str, args: list[str] | None = None) -> dict[str, str]:
    """
    Return explanation for a Git command.

    Args:
        command: The Git command (e.g. "checkout", "commit") or internal name
        args: Optional list of arguments

    Returns:
        Dictionary with "short", "long", and "docs" keys
    """
    # First, check if this is an internal command and translate it
    git_cmd, internal_explanation = translate_internal_command(command)

    # Normalize command (remove 'git ' prefix if present)
    cmd = git_cmd.lower().strip()
    if cmd.startswith("git "):
        cmd = cmd[4:]

    # Extract main command from full command string
    parts = cmd.split()
    main_cmd = parts[0] if parts else cmd

    # Look up explanation
    if main_cmd in GIT_COMMAND_EXPLANATIONS:
        explanation = GIT_COMMAND_EXPLANATIONS[main_cmd].copy()

        # Customize short explanation based on args
        if args and main_cmd in ("checkout", "switch"):
            branch_name = _extract_branch_name(args)
            if branch_name:
                explanation["short"] = _tr("Switches to branch '{0}'").format(branch_name)

        elif args and main_cmd == "add":
            files = _extract_files(args)
            if len(files) == 1:
                explanation["short"] = _tr("Adds '{0}' to the staging area").format(files[0])
            elif len(files) > 1:
                explanation["short"] = _tr("Adds {0} files to the staging area").format(len(files))

        elif args and main_cmd == "commit":
            if "-m" in args:
                explanation["short"] = _tr("Creates a new commit")
            if "--amend" in args:
                explanation["short"] = _tr("Amends the last commit")

        elif args and main_cmd == "branch":
            if "-d" in args or "-D" in args:
                branch = _extract_branch_name(args)
                explanation["short"] = (
                    _tr("Deletes branch '{0}'").format(branch)
                    if branch
                    else _tr("Deletes a branch")
                )
            elif "-m" in args:
                explanation["short"] = _tr("Renames a branch")

        elif args and main_cmd == "push":
            remote = _extract_remote_name(args)
            explanation["short"] = _tr("Pushes commits to '{0}'").format(remote)

        elif args and main_cmd == "pull":
            remote = _extract_remote_name(args)
            explanation["short"] = _tr("Fetches changes from '{0}'").format(remote)

        elif args and main_cmd == "merge":
            branch = _extract_branch_name(args)
            if branch:
                explanation["short"] = _tr("Merges '{0}' into the current branch").format(branch)

        elif args and main_cmd == "rebase":
            branch = _extract_branch_name(args)
            if branch:
                explanation["short"] = _tr("Rebases onto '{0}'").format(branch)
            if "-i" in args or "--interactive" in args:
                explanation["short"] = _tr("Starts interactive rebase")

        elif args and main_cmd == "stash":
            if "pop" in args:
                explanation["short"] = _tr("Applies stashed changes and removes them")
            elif "apply" in args:
                explanation["short"] = _tr("Applies stashed changes")
            elif "drop" in args:
                explanation["short"] = _tr("Drops a stash entry")
            elif "list" in args:
                explanation["short"] = _tr("Lists all stash entries")

        elif args and main_cmd == "reset":
            if "--hard" in args:
                explanation["short"] = _tr("Resets all changes (HARD)")
            elif "--soft" in args:
                explanation["short"] = _tr("Resets HEAD (keeps changes)")

        return explanation

    # Unknown command - use internal explanation if available, else generic
    if internal_explanation:
        return {"short": internal_explanation, "long": internal_explanation, "docs": ""}

    return {
        "short": _tr("Executes 'git {0}'").format(main_cmd),
        "long": _tr("No detailed explanation available for 'git {0}'.").format(main_cmd),
        "docs": "",
    }


def _extract_branch_name(args: list[str]) -> str | None:
    """Extract branch name from args, skipping flags."""
    for arg in args:
        if not arg.startswith("-") and arg not in ("origin", "HEAD"):
            return arg
    return None


def _extract_remote_name(args: list[str]) -> str:
    """Extract meaningful remote name, filtering out internal object names."""
    EXCLUDED = {
        "GitCredentialCallbacks",
        "RemoteCallbacks",
        "Callbacks",
        "TransferProgress",
        "NoneType",
        "function",
        "method",
    }
    for arg in args:
        if arg and not arg.startswith("-") and arg not in EXCLUDED:
            return arg
    return "origin"  # Fallback


def _extract_files(args: list[str]) -> list[str]:
    """Extract file names from args."""
    files = []
    for arg in args:
        if not arg.startswith("-"):
            files.append(arg)
    return files


def _quote_arg(value: str) -> str:
    """Quote a CLI argument if it contains spaces or special characters."""
    if not value:
        return '""'
    # Quote if contains spaces, shell metacharacters, or is empty
    if " " in value or any(c in value for c in "\"'\\$`!#&|;()"):
        # Escape existing double quotes, then wrap in double quotes
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return value


def format_operation_to_cli_args(operation: str, args: dict) -> list[str]:
    """Convert internal operation args dict to proper CLI argument list.

    This produces arguments that, combined with the git command from
    translate_internal_command(), form a valid, copy-pasteable git CLI command.

    Args:
        operation: Internal operation name (e.g., "commit", "checkout")
        args: Dictionary of parameter names to values from the decorator

    Returns:
        List of properly formatted CLI arguments
    """
    # Blacklists (same as in _on_git_command_executed)
    EXCLUDED_KEYS = {
        "callbacks",
        "credential_callback",
        "progress_callback",
        "transfer_progress",
        "remote_callbacks",
        "self",
        "use_cache",
    }
    EXCLUDED_VALUES = {
        "GitCredentialCallbacks",
        "RemoteCallbacks",
        "Callbacks",
        "TransferProgress",
        "NoneType",
        "function",
        "method",
    }

    # Filter out excluded keys/values first
    filtered = {}
    for key, value in args.items():
        if key in EXCLUDED_KEYS:
            continue
        if isinstance(value, str) and value in EXCLUDED_VALUES:
            continue
        filtered[key] = value

    op = operation.lower().strip()

    # Look up formatter in registry
    formatter = _OPERATION_FORMATTERS.get(op)
    if formatter is not None:
        return formatter(filtered)

    # Operations that take no extra CLI args (subcommand already in INTERNAL_TO_GIT_COMMAND)
    if op in _NO_ARGS_OPS:
        return []

    # Fallback: generic formatting for unknown operations
    return _fmt_generic(filtered)


# --- Per-operation formatters ---


def _fmt_commit(args: dict) -> list[str]:
    result = []
    if args.get("amend"):
        result.append("--amend")
    message = args.get("message", "")
    if message:
        result.append("-m")
        result.append(_quote_arg(message))
    return result


def _fmt_checkout(args: dict) -> list[str]:
    name = args.get("name", args.get("branch", args.get("branch_name", "")))
    return [name] if name else []


def _fmt_checkout_file(args: dict) -> list[str]:
    result = []
    ref = args.get("ref", "HEAD")
    if ref and ref != "HEAD":
        result.append(ref)
    result.append("--")
    file_path = args.get("file_path", "")
    result.append(_quote_arg(str(file_path)) if file_path else "")
    return result


def _fmt_branch_create(args: dict) -> list[str]:
    result = []
    name = args.get("name", "")
    if name:
        result.append(name)
    start = args.get("start_point", "HEAD")
    if start and start != "HEAD":
        result.append(start)
    return result


def _fmt_branch_delete(args: dict) -> list[str]:
    result = []
    if args.get("force"):
        result.append("-D")
    else:
        result.append("-d")
    name = args.get("name", "")
    if name:
        result.append(name)
    return result


def _fmt_merge(args: dict) -> list[str]:
    result = []
    strategy = args.get("strategy", "")
    if strategy and strategy not in ("recursive", "ort"):
        result.append(f"--strategy={strategy}")
    if args.get("no_ff"):
        result.append("--no-ff")
    branch = args.get("branch", args.get("source_branch", ""))
    if branch:
        result.append(branch)
    return result


def _fmt_push(args: dict) -> list[str]:
    result = []
    if args.get("force"):
        result.append("--force")
    if args.get("set_upstream"):
        result.append("-u")
    remote = args.get("remote", args.get("remote_name", ""))
    if remote:
        result.append(remote)
    branch = args.get("branch", args.get("branch_name", ""))
    refspec = args.get("refspec", "")
    if refspec:
        result.append(refspec)
    elif branch:
        result.append(branch)
    return result


def _fmt_pull(args: dict) -> list[str]:
    result = []
    if args.get("rebase"):
        result.append("--rebase")
    remote = args.get("remote", args.get("remote_name", ""))
    if remote:
        result.append(remote)
    branch = args.get("branch", args.get("branch_name", ""))
    if branch:
        result.append(branch)
    return result


def _fmt_fetch(args: dict) -> list[str]:
    result = []
    if args.get("prune"):
        result.append("--prune")
    remote = args.get("remote", args.get("remote_name", ""))
    if remote:
        result.append(remote)
    return result


def _fmt_fetch_all(args: dict) -> list[str]:
    result = []
    if args.get("prune"):
        result.append("--prune")
    return result


def _fmt_stash_save(args: dict) -> list[str]:
    result = []
    if args.get("include_untracked"):
        result.append("--include-untracked")
    message = args.get("message", "")
    if message:
        result.append("-m")
        result.append(_quote_arg(message))
    return result


def _fmt_stash_index(args: dict) -> list[str]:
    index = args.get("index", 0)
    if isinstance(index, int):
        return [f"stash@{{{index}}}"]
    return []


def _fmt_tag_create(args: dict) -> list[str]:
    result = []
    if args.get("annotated"):
        result.append("-a")
    name = args.get("name", "")
    if name:
        result.append(name)
    message = args.get("message", "")
    if message:
        result.append("-m")
        result.append(_quote_arg(message))
    target = args.get("target", "HEAD")
    if target and target != "HEAD":
        result.append(target)
    return result


def _fmt_tag_delete(args: dict) -> list[str]:
    # Note: -d is already in INTERNAL_TO_GIT_COMMAND["tag_delete"] = "tag -d"
    result = []
    name = args.get("name", "")
    if name:
        result.append(name)
    return result


def _fmt_tag_delete_remote(args: dict) -> list[str]:
    result = []
    remote = args.get("remote", "origin")
    name = args.get("name", "")
    if remote:
        result.append(remote)
    if name:
        result.append(f":refs/tags/{name}")
    return result


def _fmt_push_tag(args: dict) -> list[str]:
    result = []
    remote = args.get("remote", "origin")
    name = args.get("name", "")
    if remote:
        result.append(remote)
    if name:
        result.append(name)
    return result


def _fmt_reset(args: dict) -> list[str]:
    result = []
    mode = args.get("mode", "mixed")
    if mode and mode != "mixed":
        result.append(f"--{mode}")
    sha = args.get("commit_sha", "")
    if sha:
        result.append(sha)
    return result


def _fmt_publish_branch(args: dict) -> list[str]:
    # Note: -u is already in INTERNAL_TO_GIT_COMMAND["publish_branch"] = "push -u"
    result = []
    remote = args.get("remote_name", args.get("remote", "origin"))
    branch = args.get("branch_name", args.get("branch", ""))
    if remote:
        result.append(remote)
    if branch:
        result.append(branch)
    return result


def _fmt_set_upstream(args: dict) -> list[str]:
    # Note: --set-upstream-to is already in INTERNAL_TO_GIT_COMMAND["set_upstream"]
    result = []
    upstream = args.get("upstream", "")
    if upstream:
        result.append(upstream)
    branch = args.get("branch_name", "")
    if branch:
        result.append(branch)
    return result


def _fmt_restore(args: dict) -> list[str]:
    result = []
    sha = args.get("commit_sha", "")
    if sha:
        result.append(f"--source={sha}")
    if args.get("stage"):
        result.append("--staged")
    file_path = args.get("file_path", "")
    if file_path:
        result.append("--")
        result.append(_quote_arg(str(file_path)))
    return result


def _fmt_reword(args: dict) -> list[str]:
    # Note: --amend is already in INTERNAL_TO_GIT_COMMAND["reword_commit_message"] = "commit --amend"
    result = ["-m"]
    message = args.get("new_message", "")
    if message:
        result.append(_quote_arg(message))
    return result


def _fmt_delete_remote_branch(args: dict) -> list[str]:
    result = []
    remote = args.get("remote_name", args.get("remote", "origin"))
    branch = args.get("branch_name", args.get("branch", ""))
    if remote:
        result.append(remote)
    if branch:
        result.append(f":{branch}")
    return result


def _fmt_positional(args: dict, keys: list[str]) -> list[str]:
    """Format args as positional arguments in the given key order."""
    result = []
    for key in keys:
        value = args.get(key, "")
        if value:
            result.append(_quote_arg(str(value)))
    return result


def _fmt_clone(args: dict) -> list[str]:
    result = []
    url = args.get("url", "")
    if url:
        result.append(_quote_arg(url))
    target = args.get("target_path", "")
    if target:
        result.append(_quote_arg(str(target)))
    return result


def _fmt_list_branches(args: dict) -> list[str]:
    local = args.get("local", True)
    remote = args.get("remote", False)
    if local and remote:
        return ["-a"]
    elif remote and not local:
        return ["-r"]
    return []


def _fmt_list_tags(args: dict) -> list[str]:
    return []


def _fmt_list_commits(args: dict) -> list[str]:
    result = []
    branch = args.get("branch", args.get("branch_name", ""))
    if branch:
        result.append(branch)
    count = args.get("max_count", args.get("count", 0))
    if count and isinstance(count, int):
        result.append(f"-{count}")
    return result


def _fmt_push_all_tags(args: dict) -> list[str]:
    result = []
    remote = args.get("remote", "origin")
    if remote:
        result.append(remote)
    return result


def _fmt_fetch_tag(args: dict) -> list[str]:
    result = []
    remote = args.get("remote", "origin")
    if remote:
        result.append(remote)
    name = args.get("name", "")
    if name:
        result.append(f"tag {name}")
    return result


def _fmt_unset_upstream(args: dict) -> list[str]:
    result = []
    branch = args.get("branch_name", "")
    if branch:
        result.append(branch)
    return result


def _fmt_ahead_behind(args: dict) -> list[str]:
    """Format ahead_behind: git rev-list --left-right --count needs a ref range."""
    branch = args.get("branch_name", "")
    if branch:
        return [f"{branch}...{branch}@{{upstream}}"]
    return ["HEAD...@{upstream}"]


def _fmt_generic(args: dict) -> list[str]:
    """Fallback: format args generically with best-effort CLI syntax."""
    result = []
    for key, value in args.items():
        if isinstance(value, bool):
            if value:
                result.append(f"--{key.replace('_', '-')}")
        elif isinstance(value, str) and value:
            result.append(_quote_arg(value))
        elif isinstance(value, int | float):
            result.append(str(value))
    return result


# --- Operation → formatter registry (replaces 38-elif chain) ---
# Each operation name maps to a callable(args: dict) -> list[str].
# For _fmt_positional, partial() binds the positional key names.
_OPERATION_FORMATTERS: dict[str, callable] = {
    # Commit
    "commit": _fmt_commit,
    # Checkout
    "checkout": _fmt_checkout,
    "checkout_branch": _fmt_checkout,
    "checkout_commit": partial(_fmt_positional, keys=["commit_sha"]),
    "checkout_file": _fmt_checkout_file,
    # Branch
    "branch_create": _fmt_branch_create,
    "create_branch": _fmt_branch_create,
    "branch_delete": _fmt_branch_delete,
    "delete_branch": _fmt_branch_delete,
    "branch_rename": partial(_fmt_positional, keys=["old_name", "new_name"]),
    "rename_branch": partial(_fmt_positional, keys=["old_name", "new_name"]),
    "rename_branch_with_remote": partial(_fmt_positional, keys=["old_name", "new_name"]),
    "publish_branch": _fmt_publish_branch,
    "set_upstream": _fmt_set_upstream,
    "unset_upstream": _fmt_unset_upstream,
    "delete_remote_branch": _fmt_delete_remote_branch,
    # Merge / Rebase
    "merge": _fmt_merge,
    "rebase": partial(_fmt_positional, keys=["onto"]),
    "start_rebase": partial(_fmt_positional, keys=["onto"]),
    "rebase_interactive": partial(_fmt_positional, keys=["onto"]),
    # Push / Pull / Fetch
    "push": _fmt_push,
    "push_remote": _fmt_push,
    "pull": _fmt_pull,
    "pull_remote": _fmt_pull,
    "fetch": _fmt_fetch,
    "fetch_all": _fmt_fetch_all,
    "fetch_tag": _fmt_fetch_tag,
    "push_all_tags": _fmt_push_all_tags,
    # Staging / Working Directory
    "stage": partial(_fmt_positional, keys=["file_path"]),
    "stage_file": partial(_fmt_positional, keys=["file_path"]),
    "unstage": partial(_fmt_positional, keys=["file_path"]),
    "unstage_file": partial(_fmt_positional, keys=["file_path"]),
    "discard": partial(_fmt_positional, keys=["file_path"]),
    "discard_changes": partial(_fmt_positional, keys=["file_path"]),
    "delete_untracked": partial(_fmt_positional, keys=["file_path"]),
    "stage_resolved": partial(_fmt_positional, keys=["file_path"]),
    "restore_conflict": partial(_fmt_positional, keys=["file_path"]),
    # Stash
    "stash_save": _fmt_stash_save,
    "stash_changes": _fmt_stash_save,
    "stash_apply": _fmt_stash_index,
    "stash_drop": _fmt_stash_index,
    # Cherry-pick / Revert
    "cherry_pick": partial(_fmt_positional, keys=["commit_sha"]),
    "revert": partial(_fmt_positional, keys=["commit_sha"]),
    # Tags
    "tag_create": _fmt_tag_create,
    "create_tag": _fmt_tag_create,
    "tag_delete": _fmt_tag_delete,
    "delete_tag": _fmt_tag_delete,
    "tag_delete_remote": _fmt_tag_delete_remote,
    "push_tag": _fmt_push_tag,
    # Reset / Restore
    "reset": _fmt_reset,
    "restore": _fmt_restore,
    "reword_commit_message": _fmt_reword,
    # Query / List
    "ahead_behind": _fmt_ahead_behind,
    "clone": _fmt_clone,
    "list_branches": _fmt_list_branches,
    "list_tags": _fmt_list_tags,
    "list_commits": _fmt_list_commits,
}

# Operations that take no extra CLI args (subcommand already in INTERNAL_TO_GIT_COMMAND)
_NO_ARGS_OPS: frozenset[str] = frozenset(
    {
        "merge_abort",
        "rebase_continue",
        "rebase_abort",
        "rebase_skip",
        "rebase_execute",
        "cherry_pick_abort",
        "cherry_pick_continue",
        "revert_abort",
        "stash_list",
        "stash_clear",
        "stage_all",
        "unstage_all",
        "status",
        "get_repository_info",
        "list_remotes",
    }
)


# Known valid git subcommands that PyGitMerge can generate
VALID_GIT_SUBCOMMANDS = frozenset(
    {
        "add",
        "branch",
        "checkout",
        "cherry-pick",
        "clean",
        "clone",
        "commit",
        "diff",
        "fetch",
        "log",
        "merge",
        "pull",
        "push",
        "rebase",
        "remote",
        "reset",
        "restore",
        "revert",
        "rev-list",
        "rev-parse",
        "stash",
        "status",
        "tag",
    }
)

# Check 6: Subcommands that require at least N positional (non-flag) arguments
_MIN_POSITIONAL_ARGS: dict[str, int] = {
    "rev-list": 1,  # needs commit refs
    "clone": 1,  # needs URL
    "cherry-pick": 1,  # needs commit SHA
    "revert": 1,  # needs commit SHA
    "clean": 1,  # needs file target
    "checkout": 1,  # needs branch/commit/file
    "merge": 1,  # needs branch
    "rebase": 1,  # needs upstream branch
    "restore": 1,  # needs file
}

# Flags that exempt a subcommand from its positional arg requirement
_EXEMPT_FLAGS: dict[str, frozenset[str]] = {
    "cherry-pick": frozenset({"--continue", "--abort"}),
    "revert": frozenset({"--abort", "--continue"}),
    "merge": frozenset({"--abort", "--continue"}),
    "rebase": frozenset({"--abort", "--continue", "--skip"}),
}

# Flag-conditional: when flag X is present for subcommand Y, need at least N positional args
_FLAG_NEEDS_ARGS: dict[str, dict[str, int]] = {
    "tag": {"-d": 1},
    "branch": {"-d": 1, "-D": 1, "-m": 1},
}

# Check 7: Flags that must be followed by a value token (not be the last token)
_FLAGS_REQUIRING_NEXT_VALUE = frozenset({"-m", "-b", "-C"})

# Check 8: Mutually exclusive flag groups per subcommand
_MUTUALLY_EXCLUSIVE_FLAGS: dict[str, list[frozenset[str]]] = {
    "reset": [frozenset({"--soft", "--hard", "--mixed"})],
    "branch": [frozenset({"-d", "-D"})],
}


def validate_git_command(command_str: str) -> list[str]:
    """Validate a git command string for CLI copy-paste execution.

    Pure function without side effects. Used at runtime (logging)
    and in tests (assertions).

    Checks:
        1. Shell quoting (shlex.split)
        2. Starts with 'git'
        3. Has subcommand
        4. Known subcommand
        5. No duplicate flags
        6. Required positional arguments present
        7. Flags have required following values
        8. No mutually exclusive flags

    Args:
        command_str: The full git command string, e.g. "git commit -m 'msg'"

    Returns:
        List of issues found. Empty list means the command is valid.
    """
    issues: list[str] = []

    # 1. Check shell quoting
    try:
        tokens = shlex.split(command_str)
    except ValueError as e:
        issues.append(_tr("Invalid shell quoting: {0}").format(e))
        return issues

    # 2. Must start with "git"
    if not tokens or tokens[0] != "git":
        issues.append(_tr("Command does not start with 'git'"))
        return issues

    # 3. Must have a subcommand
    if len(tokens) < 2:
        issues.append(_tr("No subcommand after 'git'"))
        return issues

    # 4. Subcommand must be a known git command
    subcmd = tokens[1]
    if subcmd not in VALID_GIT_SUBCOMMANDS:
        issues.append(_tr("Unknown git subcommand: '{0}'").format(subcmd))

    # 5. No duplicate flags (most common bug pattern)
    flags = [t for t in tokens if t.startswith("-")]
    counts = Counter(flags)
    for flag, count in counts.items():
        if count > 1:
            issues.append(_tr("Duplicate flag: {0} ({1}x)").format(flag, count))

    # --- Semantic checks (6-8) ---
    flag_set = set(flags)
    # Positional args: all tokens after git+subcmd that don't start with "-"
    positional = [t for t in tokens[2:] if not t.startswith("-")]

    # 6. Required positional arguments
    min_pos = _MIN_POSITIONAL_ARGS.get(subcmd, 0)
    if min_pos > 0:
        exempt = _EXEMPT_FLAGS.get(subcmd, frozenset())
        if not (flag_set & exempt):
            if len(positional) < min_pos:
                issues.append(
                    _tr(
                        "Missing arguments: '{0}' expects at least {1} argument(s), but {2} found"
                    ).format(subcmd, min_pos, len(positional))
                )

    # Flag-conditional positional requirements (e.g. "git tag -d" needs a name)
    flag_reqs = _FLAG_NEEDS_ARGS.get(subcmd, {})
    for req_flag, min_needed in flag_reqs.items():
        if req_flag in flag_set and len(positional) < min_needed:
            issues.append(
                _tr("Missing arguments: '{0} {1}' expects at least {2} argument(s)").format(
                    subcmd, req_flag, min_needed
                )
            )

    # 7. Flags that require a following value (must not be last token)
    for i, token in enumerate(tokens):
        if token in _FLAGS_REQUIRING_NEXT_VALUE:
            if i >= len(tokens) - 1:
                issues.append(_tr("Flag '{0}' without value").format(token))

    # 8. Mutually exclusive flags
    exclusive_groups = _MUTUALLY_EXCLUSIVE_FLAGS.get(subcmd, [])
    for group in exclusive_groups:
        present = flag_set & group
        if len(present) > 1:
            flags_str = ", ".join(sorted(present))
            issues.append(_tr("Conflicting flags: {0} (only one allowed)").format(flags_str))

    return issues


def format_command_with_args(command: str, args: list[str] | None = None) -> str:
    """
    Format a git command with its arguments for display.

    Translates internal operation names to real git commands.
    The resulting string is a valid, copy-pasteable git CLI command.

    Args:
        command: The git command or internal operation name
        args: Optional list of arguments (already formatted for CLI)

    Returns:
        Formatted string like 'git commit -m "fix bug"'
    """
    # Translate internal command to git command
    git_cmd, _ = translate_internal_command(command)

    # Build the full command
    if not git_cmd.startswith("git"):
        git_cmd = f"git {git_cmd}"

    result = f"{git_cmd} {' '.join(args)}" if args else git_cmd

    # Log every generated command to dedicated git log file
    _git_logger.debug("GIT-CMD: %s (op=%s)", result, command)

    # Validate the generated command
    issues = validate_git_command(result)
    if issues:
        _git_logger.warning(
            "INVALID GIT-CMD: '%s' (op=%s) → %s",
            result,
            command,
            "; ".join(issues),
        )

    return result
