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
Git CLI Backend for PyGitMerge.

This module provides a Git CLI-based backend as an alternative to pygit2.
It uses the git command-line tool with stable, machine-readable output formats
(--porcelain, --format) for reliable parsing across platforms and Git versions.

Benefits over pygit2:
- Much faster on Windows (75x for status operations)
- Full SSH support via Git's native SSH handling
- Consistent behavior with user's Git configuration

Requirements:
- Git 2.11+ (for --porcelain=v2 support)
"""

import sys
from pathlib import Path

from pygitmerge.core.git_cli_executor import (
    MIN_GIT_VERSION,
    GitCommandExecutor,
    GitVersion,
    clear_last_command_output,
    get_last_command_output,
)
from pygitmerge.core.git_cli_parser import GitOutputParser

# Re-export for backward compatibility
__all__ = [
    "GitCliBackend",
    "GitVersion",
    "MIN_GIT_VERSION",
    "get_last_command_output",
    "clear_last_command_output",
    "is_git_cli_available",
    "get_default_backend",
    "get_configured_backend",
]


class GitCliBackend:
    """
    Git CLI Backend using subprocess calls to git.

    Facade that delegates command execution to GitCommandExecutor
    and output parsing to GitOutputParser.
    """

    def __init__(self, repo_path: Path):
        """
        Initialize Git CLI backend.

        Args:
            repo_path: Path to the Git repository

        Raises:
            FileNotFoundError: If git is not installed
            ValueError: If git version is too old
        """
        self._executor = GitCommandExecutor(repo_path)
        self._repo_path = self._executor.repo_path
        self._git_path = self._executor.git_path
        self._git_version = self._executor.git_version

    def _run_git(self, args, cwd=None, timeout=60, check=True):
        """Delegate to executor."""
        return self._executor.run_git(args, cwd=cwd, timeout=timeout, check=check)

    @staticmethod
    def is_available() -> bool:
        """Check if Git CLI is available."""
        return GitCommandExecutor.is_available()

    @staticmethod
    def get_version() -> GitVersion | None:
        """Get Git version without initializing a backend."""
        return GitCommandExecutor.get_version()

    # =========================================================================
    # Status Operations
    # =========================================================================

    def get_working_directory_status(self):
        """
        Get status of all files in working directory.

        Uses `git status --porcelain=v2` for stable, machine-readable output.

        Returns:
            WorkingDirectoryStatus with unstaged and staged files
        """
        from pygitmerge.models.changes import WorkingDirectoryStatus

        # core.quotepath=off makes git emit non-ASCII paths (umlauts etc.)
        # literally as UTF-8 instead of C-quoted escapes like "\303\244" — the
        # latter reached the UI verbatim for the German target audience (BUG-C6).
        result = self._run_git(
            [
                "-c",
                "core.quotepath=off",
                "status",
                "--porcelain=v2",
                "--untracked-files=all",
                "--ignored=no",
            ],
            check=False,
        )

        unstaged, staged, untracked, conflicted = [], [], [], []

        for line in result.stdout.splitlines():
            if not line:
                continue
            GitOutputParser.parse_status_line(line, unstaged, staged, untracked, conflicted)

        return WorkingDirectoryStatus(
            unstaged_changes=unstaged,
            staged_changes=staged,
            untracked_files=untracked,
            conflicted_files=conflicted,
        )

    # =========================================================================
    # Branch Operations
    # =========================================================================

    def get_current_branch(self) -> str | None:
        """Get the current branch name, or None if HEAD is detached."""
        result = self._run_git(["symbolic-ref", "--short", "HEAD"], check=False)
        if result.returncode == 0:
            return result.stdout.strip()
        return None

    def is_head_detached(self) -> bool:
        """Check if HEAD is detached."""
        result = self._run_git(["symbolic-ref", "HEAD"], check=False)
        return result.returncode != 0

    def list_branches(self, local: bool = True, remote: bool = False) -> list:
        """
        List branches.

        Args:
            local: Include local branches
            remote: Include remote branches

        Returns:
            List of Branch objects
        """
        branches = []
        current_branch = self.get_current_branch()

        refs = []
        if local:
            refs.append("refs/heads")
        if remote:
            refs.append("refs/remotes")

        if not refs:
            return branches

        # Format: refname|objectname|authorname|authoremail|authordate|...
        fmt = (
            "%(refname)|%(objectname)|%(authorname)|%(authoremail)|%(authordate:unix)|"
            "%(committername)|%(committeremail)|%(committerdate:unix)|%(subject)|"
            "%(upstream:short)|%(tree)|%(parent)"
        )

        result = self._run_git(["for-each-ref", f"--format={fmt}"] + refs, check=False)

        for line in result.stdout.splitlines():
            branch = GitOutputParser.parse_branch_ref_line(
                line, current_branch, ahead_behind_fn=self._get_ahead_behind
            )
            if branch:
                branches.append(branch)

        return branches

    def _get_ahead_behind(self, local_ref: str, remote_ref: str) -> tuple[int, int]:
        """Get ahead/behind counts between two refs."""
        result = self._run_git(
            ["rev-list", "--left-right", "--count", f"{local_ref}...{remote_ref}"],
            check=False,
        )
        if result.returncode == 0 and result.stdout.strip():
            parts = result.stdout.strip().split()
            if len(parts) == 2:
                return int(parts[0]), int(parts[1])
        return 0, 0

    # =========================================================================
    # Tag Operations
    # =========================================================================

    def list_tags(self) -> list:
        """List all tags."""
        fmt = "%(refname:short)|%(objectname:short)|%(*objectname:short)|%(creatordate:iso-strict)|%(subject)"

        result = self._run_git(["tag", f"--format={fmt}", "--sort=-creatordate"], check=False)
        return GitOutputParser.parse_tag_list(result.stdout)

    # =========================================================================
    # Commit Operations
    # =========================================================================

    def get_head_commit(self) -> str | None:
        """Get the HEAD commit SHA."""
        result = self._run_git(["rev-parse", "HEAD"], check=False)
        if result.returncode == 0:
            return result.stdout.strip()
        return None

    def get_commit_log(self, max_count: int = 100, skip: int = 0) -> list:
        """
        Get commit log.

        Args:
            max_count: Maximum number of commits to return
            skip: Number of commits to skip

        Returns:
            List of Commit objects
        """
        fmt = "%H%x00%T%x00%P%x00%an%x00%ae%x00%at%x00%cn%x00%ce%x00%ct%x00%s"

        result = self._run_git(
            ["log", f"--format={fmt}", f"-n{max_count}", f"--skip={skip}"],
            check=False,
        )

        return GitOutputParser.parse_commit_log(result.stdout)

    # =========================================================================
    # Diff Operations
    # =========================================================================

    def get_file_diff(self, file_path: Path, staged: bool = False) -> str:
        """Get diff for a specific file."""
        args = ["diff", "--no-color"]
        if staged:
            args.append("--cached")
        args.append("--")
        args.append(str(file_path))

        result = self._run_git(args, check=False)
        return result.stdout

    def get_diff(self, staged: bool = False) -> str:
        """Get diff for all files."""
        args = ["diff", "--no-color"]
        if staged:
            args.append("--cached")

        result = self._run_git(args, check=False)
        return result.stdout

    def get_diff_stats(self, staged: bool = False) -> list[tuple[str, int, int]]:
        """Get diff statistics (files changed, insertions, deletions)."""
        args = ["diff", "--numstat"]
        if staged:
            args.append("--cached")

        result = self._run_git(args, check=False)
        return GitOutputParser.parse_diff_stats(result.stdout)

    # =========================================================================
    # State Queries
    # =========================================================================

    def is_merge_in_progress(self) -> bool:
        """Check if a merge is in progress."""
        merge_head = self._repo_path / ".git" / "MERGE_HEAD"
        return merge_head.exists()

    def is_rebase_in_progress(self) -> bool:
        """Check if a rebase is in progress."""
        git_dir = self._repo_path / ".git"
        return (git_dir / "rebase-merge").exists() or (git_dir / "rebase-apply").exists()

    def is_cherry_pick_in_progress(self) -> bool:
        """Check if a cherry-pick is in progress."""
        return (self._repo_path / ".git" / "CHERRY_PICK_HEAD").exists()

    def is_revert_in_progress(self) -> bool:
        """Check if a revert is in progress."""
        return (self._repo_path / ".git" / "REVERT_HEAD").exists()

    # =========================================================================
    # Write Operations - Checkout
    # =========================================================================

    def checkout_branch(self, name: str) -> None:
        """Switch to a branch."""
        result = self._run_git(["checkout", name], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Checkout failed: {error_msg}")

    def checkout_commit(self, commit_sha: str) -> None:
        """Checkout a specific commit (detached HEAD)."""
        result = self._run_git(["checkout", commit_sha], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Checkout failed: {error_msg}")

    def checkout_file(self, file_path: Path, ref: str = "HEAD") -> None:
        """Checkout a specific file from a ref."""
        result = self._run_git(["checkout", ref, "--", str(file_path)], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Checkout file failed: {error_msg}")

    # =========================================================================
    # Write Operations - Branch
    # =========================================================================

    def create_branch(self, name: str, start_point: str = "HEAD") -> None:
        """Create a new branch."""
        result = self._run_git(["branch", name, start_point], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            if "already exists" in error_msg.lower():
                raise RuntimeError(f"Branch '{name}' already exists")
            raise RuntimeError(f"Create branch failed: {error_msg}")

    def delete_branch(self, name: str, force: bool = False) -> None:
        """Delete a branch."""
        args = ["branch", "-D" if force else "-d", name]
        result = self._run_git(args, check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            if "not found" in error_msg.lower():
                raise RuntimeError(f"Branch '{name}' not found")
            raise RuntimeError(f"Delete branch failed: {error_msg}")

    def rename_branch(self, old_name: str, new_name: str) -> None:
        """Rename a branch."""
        result = self._run_git(["branch", "-m", old_name, new_name], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Rename branch failed: {error_msg}")

    # =========================================================================
    # Write Operations - Staging
    # =========================================================================

    def stage_file(self, file_path: Path) -> None:
        """Stage a file for commit."""
        result = self._run_git(["add", "--", str(file_path)], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Stage file failed: {error_msg}")

    def stage_files(self, file_paths: list[Path]) -> None:
        """Stage multiple files for commit."""
        if not file_paths:
            return
        args = ["add", "--"] + [str(p) for p in file_paths]
        result = self._run_git(args, check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Stage files failed: {error_msg}")

    def stage_all(self) -> None:
        """Stage all changed files."""
        result = self._run_git(["add", "-A"], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Stage all failed: {error_msg}")

    def unstage_file(self, file_path: Path) -> None:
        """Unstage a file."""
        self._run_git(["reset", "HEAD", "--", str(file_path)], check=False)

    def unstage_all(self) -> None:
        """Unstage all staged files."""
        self._run_git(["reset", "HEAD"], check=False)

    def discard_changes(self, file_path: Path) -> None:
        """Discard changes to a file (restore to HEAD)."""
        result = self._run_git(["checkout", "HEAD", "--", str(file_path)], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Discard changes failed: {error_msg}")

    # =========================================================================
    # Write Operations - Commit
    # =========================================================================

    def commit(
        self,
        message: str,
        author: str = None,
        amend: bool = False,
        allow_empty: bool = False,
    ) -> str:
        """Create a commit. Returns SHA of created commit."""
        args = ["commit", "-m", message]
        if author:
            args.extend(["--author", author])
        if amend:
            args.append("--amend")
        if allow_empty:
            args.append("--allow-empty")

        result = self._run_git(args, check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else result.stdout.strip()
            if "nothing to commit" in error_msg.lower():
                raise RuntimeError("Nothing to commit")
            raise RuntimeError(f"Commit failed: {error_msg}")

        sha_result = self._run_git(["rev-parse", "HEAD"], check=False)
        return sha_result.stdout.strip() if sha_result.returncode == 0 else ""

    # =========================================================================
    # Write Operations - Merge
    # =========================================================================

    def merge(self, branch: str, message: str = None, no_ff: bool = False):
        """Merge a branch into the current branch."""
        from pygitmerge.models.conflict import MergeResult

        args = ["merge", branch]
        if message:
            args.extend(["-m", message])
        if no_ff:
            args.append("--no-ff")

        result = self._run_git(args, check=False)
        output = result.stdout + result.stderr

        if result.returncode == 0:
            is_ff = "Fast-forward" in output
            merge_sha = None
            if not is_ff:
                sha_result = self._run_git(["rev-parse", "HEAD"], check=False)
                merge_sha = sha_result.stdout.strip() if sha_result.returncode == 0 else None

            return MergeResult(
                success=True,
                is_fast_forward=is_ff,
                has_conflicts=False,
                conflicts=[],
                merge_commit_sha=merge_sha,
            )

        if "CONFLICT" in output or "Automatic merge failed" in output:
            conflicts = self._parse_merge_conflicts()
            return MergeResult(
                success=False,
                is_fast_forward=False,
                has_conflicts=True,
                conflicts=conflicts,
            )

        error_msg = result.stderr.strip() if result.stderr else result.stdout.strip()
        raise RuntimeError(f"Merge failed: {error_msg}")

    def _parse_merge_conflicts(self) -> list:
        """Parse merge conflicts from git status."""
        result = self._run_git(["status", "--porcelain=v1"], check=False)
        return GitOutputParser.parse_merge_conflict_lines(result.stdout)

    def merge_abort(self) -> None:
        """Abort an in-progress merge."""
        result = self._run_git(["merge", "--abort"], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Merge abort failed: {error_msg}")

    def merge_continue(self) -> str:
        """Continue a merge after resolving conflicts. Returns merge commit SHA."""
        result = self._run_git(["commit", "--no-edit"], check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else result.stdout.strip()
            raise RuntimeError(f"Merge continue failed: {error_msg}")

        sha_result = self._run_git(["rev-parse", "HEAD"], check=False)
        return sha_result.stdout.strip() if sha_result.returncode == 0 else ""

    # =========================================================================
    # Write Operations - Reset
    # =========================================================================

    def reset(self, ref: str = "HEAD", mode: str = "mixed") -> None:
        """Reset HEAD to a specific ref."""
        args = ["reset", f"--{mode}", ref]
        result = self._run_git(args, check=False)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Reset failed: {error_msg}")

    # =========================================================================
    # Remote Operations
    # =========================================================================

    def list_remotes(self) -> list[tuple[str, str]]:
        """List all remotes as (name, url) tuples."""
        result = self._run_git(["remote", "-v"], check=False)
        return GitOutputParser.parse_remote_list(result.stdout)

    def get_remote_url(self, remote: str = "origin") -> str | None:
        """Get the URL of a remote."""
        result = self._run_git(["remote", "get-url", remote], check=False)
        if result.returncode == 0:
            return result.stdout.strip()
        return None

    def fetch(
        self,
        remote: str = "origin",
        prune: bool = False,
        tags: bool = True,
        progress_callback: callable = None,
    ):
        """Fetch from a remote."""
        from pygitmerge.models.remote import FetchResult

        refs_before = self._get_remote_refs(remote)

        args = ["fetch", remote]
        if prune:
            args.append("--prune")
        if tags:
            args.append("--tags")

        result = self._run_git(args, check=False)

        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Fetch failed: {error_msg}")

        refs_after = self._get_remote_refs(remote)

        new_refs = [r for r in refs_after if r not in refs_before]
        deleted_refs = [r for r in refs_before if r not in refs_after]
        updated_refs = [
            r for r in refs_after if r in refs_before and refs_after[r] != refs_before[r]
        ]

        return FetchResult(
            remote=remote,
            new_refs=new_refs,
            deleted_refs=deleted_refs,
            updated_refs=updated_refs,
        )

    def _get_remote_refs(self, remote: str) -> dict[str, str]:
        """Get all refs for a remote as {ref_name: sha} dict."""
        result = self._run_git(
            ["for-each-ref", "--format=%(refname) %(objectname)", f"refs/remotes/{remote}"],
            check=False,
        )
        return GitOutputParser.parse_remote_refs(result.stdout)

    def push(
        self,
        remote: str = "origin",
        branch: str = None,
        force: bool = False,
        set_upstream: bool = False,
        tags: bool = False,
        progress_callback: callable = None,
    ):
        """Push to a remote."""
        from pygitmerge.models.remote import PushResult

        if branch is None:
            branch = self.get_current_branch()
            if branch is None:
                raise RuntimeError("Cannot push: HEAD is detached")

        local_sha = self._run_git(["rev-parse", f"refs/heads/{branch}"], check=False)
        old_sha = None
        new_sha = local_sha.stdout.strip() if local_sha.returncode == 0 else None

        remote_ref = self._run_git(
            ["rev-parse", f"refs/remotes/{remote}/{branch}"],
            check=False,
        )
        if remote_ref.returncode == 0:
            old_sha = remote_ref.stdout.strip()

        args = ["push"]
        if force:
            args.append("--force")
        if set_upstream:
            args.append("--set-upstream")
        if tags:
            args.append("--tags")
        args.append(remote)
        if branch:
            args.append(branch)

        result = self._run_git(args, check=False)

        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            if "rejected" in error_msg.lower():
                return PushResult(
                    remote=remote,
                    branch=branch,
                    rejected=True,
                    message=error_msg,
                )
            raise RuntimeError(f"Push failed: {error_msg}")

        up_to_date = "Everything up-to-date" in (result.stderr or "")

        return PushResult(
            remote=remote,
            branch=branch,
            old_sha=old_sha,
            new_sha=new_sha,
            up_to_date=up_to_date,
            message="Push successful" if not up_to_date else "Already up to date",
        )

    def pull(
        self,
        remote: str = "origin",
        branch: str = None,
        rebase: bool = False,
        progress_callback: callable = None,
    ):
        """Pull from a remote (fetch + merge/rebase)."""
        from pygitmerge.models.remote import PullResult

        if branch is None:
            branch = self.get_current_branch()
            if branch is None:
                raise RuntimeError("Cannot pull: HEAD is detached")

        fetch_result = self.fetch(remote, progress_callback=progress_callback)

        remote_ref = f"refs/remotes/{remote}/{branch}"
        local_ref = f"refs/heads/{branch}"

        remote_sha = self._run_git(["rev-parse", remote_ref], check=False)
        local_sha = self._run_git(["rev-parse", local_ref], check=False)

        if remote_sha.returncode != 0:
            return PullResult(fetch_result=fetch_result, up_to_date=True)

        if (
            remote_sha.returncode == 0
            and local_sha.returncode == 0
            and remote_sha.stdout.strip() == local_sha.stdout.strip()
        ):
            return PullResult(fetch_result=fetch_result, up_to_date=True)

        args = ["pull"]
        if rebase:
            args.append("--rebase")
        args.extend([remote, branch])

        result = self._run_git(args, check=False)

        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else result.stdout.strip()
            if "CONFLICT" in error_msg or "conflict" in error_msg.lower():
                conflicts = self._get_conflicted_files()
                return PullResult(fetch_result=fetch_result, conflicts=conflicts)
            raise RuntimeError(f"Pull failed: {error_msg}")

        output = result.stdout + result.stderr
        fast_forward = "Fast-forward" in output
        merge_commit = None

        if not fast_forward and not rebase:
            head_sha = self._run_git(["rev-parse", "HEAD"], check=False)
            if head_sha.returncode == 0:
                merge_commit = head_sha.stdout.strip()

        return PullResult(
            fetch_result=fetch_result,
            fast_forward=fast_forward,
            merge_commit=merge_commit,
        )

    def _get_conflicted_files(self) -> list[str]:
        """Get list of files with merge conflicts."""
        result = self._run_git(["diff", "--name-only", "--diff-filter=U"], check=False)
        if result.returncode == 0:
            return [f.strip() for f in result.stdout.splitlines() if f.strip()]
        return []

    @classmethod
    def clone(
        cls,
        url: str,
        target_path: Path,
        branch: str | None = None,
        bare: bool = False,
    ) -> "GitCliBackend":
        """Clone a repository."""
        import shutil
        import subprocess

        git_path = shutil.which("git")
        if not git_path:
            raise FileNotFoundError("Git is not installed")

        args = [git_path, "clone"]
        if bare:
            args.append("--bare")
        if branch:
            args.extend(["--branch", branch])
        args.extend([url, str(target_path)])

        from pygitmerge.utils.ssh_config import get_env_with_ssh
        from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=600,
            env=get_env_with_ssh(),
            **get_subprocess_kwargs(),
        )

        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            raise RuntimeError(f"Clone failed: {error_msg}")

        return cls(target_path)


# =============================================================================
# Module-level helpers
# =============================================================================


def is_git_cli_available() -> bool:
    """Check if Git CLI is available and meets minimum version."""
    version = GitCliBackend.get_version()
    if version is None:
        return False
    return version >= MIN_GIT_VERSION


def get_default_backend() -> str:
    """
    Get the default backend for the current platform.

    Returns:
        'cli' for Windows/macOS, 'pygit2' for Linux
    """
    if sys.platform == "win32" or sys.platform == "darwin":
        return "cli" if is_git_cli_available() else "pygit2"
    else:
        return "pygit2"


def get_configured_backend() -> str:
    """
    Get the backend configured in application settings.

    Returns:
        Backend name: 'cli', 'pygit2', or 'auto'
    """
    try:
        from PyQt6.QtCore import QSettings

        settings = QSettings("PyGitMerge", "PyGitMerge")
        setting_value = settings.value("advanced/git_backend", "Auto")

        if setting_value == "Git CLI":
            return "cli"
        elif setting_value == "pygit2":
            return "pygit2"
        else:
            return "auto"
    except ImportError:
        return "auto"
