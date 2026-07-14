"""
GitInspector - External Git State Verification.

CRITICAL: This class uses ONLY the git CLI via subprocess.
It must NEVER use pygit2, the PyGitMerge application, or any other
library that might interpret Git state differently.

Purpose: Ensure that GUI displays match the actual repository state.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

from .e2e_logger import get_logger


class GitInspector:
    """
    Independent verification of Git repository state.

    Uses exclusively the git CLI to verify that the GUI shows
    accurate information about the repository.
    """

    def __init__(self, repo_path: Path):
        """
        Initialize GitInspector for a repository.

        Args:
            repo_path: Path to the Git repository
        """
        self.repo_path = Path(repo_path)

    def _log_verify(
        self,
        method: str,
        params: dict,
        expected: Any,
        actual: Any,
        passed: bool | None = None,
    ) -> None:
        """Log a verification result to the E2E logger."""
        logger = get_logger()
        if logger:
            logger.verify(method, params, expected, actual, passed)

    def _git(self, *args: str, check: bool = True) -> str:
        """
        Execute a git command and return stdout.

        Args:
            *args: Git command arguments
            check: Whether to raise on non-zero exit

        Returns:
            stdout as string (stripped)
        """
        result = subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=check,
        )
        # Use rstrip() to preserve leading spaces which are significant
        # for commands like 'git status --porcelain'
        return result.stdout.rstrip()

    # === Branch Verification ===

    def get_current_branch(self) -> str:
        """Get the name of the current branch."""
        result = self._git("rev-parse", "--abbrev-ref", "HEAD")
        self._log_verify("get_current_branch", {}, None, result)
        return result

    def get_current_commit_sha(self) -> str:
        """Get the SHA of the current HEAD commit."""
        return self._git("rev-parse", "HEAD")

    def get_all_local_branches(self) -> list[str]:
        """Get list of all local branches."""
        output = self._git("branch", "--format=%(refname:short)")
        return [b for b in output.splitlines() if b]

    def get_all_remote_branches(self) -> list[str]:
        """Get list of all remote branches."""
        output = self._git("branch", "-r", "--format=%(refname:short)")
        return [b for b in output.splitlines() if b]

    def branch_exists(self, name: str) -> bool:
        """Check if a local branch exists."""
        result = name in self.get_all_local_branches()
        self._log_verify("branch_exists", {"branch": name}, True, result)
        return result

    def remote_branch_exists(self, name: str, remote: str = "origin") -> bool:
        """Check if a remote branch exists."""
        full_name = f"{remote}/{name}"
        return full_name in self.get_all_remote_branches()

    def get_branch_commit(self, branch: str) -> str:
        """Get the SHA of the HEAD commit of a branch."""
        return self._git("rev-parse", branch)

    def branches_are_equal(self, branch1: str, branch2: str) -> bool:
        """Check if two branches point to the same commit."""
        return self.get_branch_commit(branch1) == self.get_branch_commit(branch2)

    def is_head_detached(self) -> bool:
        """Check if HEAD is detached (not on any branch)."""
        current_branch = self._git("rev-parse", "--abbrev-ref", "HEAD")
        result = current_branch == "HEAD"
        self._log_verify("is_head_detached", {}, None, result)
        return result

    def is_detached_head(self) -> bool:
        """Alias for is_head_detached() for compatibility."""
        return self.is_head_detached()

    def get_local_branches(self) -> list[str]:
        """Alias for get_all_local_branches() for compatibility."""
        return self.get_all_local_branches()

    def get_conflicted_files(self) -> list[str]:
        """Alias for get_conflict_files() for compatibility."""
        return self.get_conflict_files()

    # === Commit Verification ===

    def get_head_commit(self) -> dict:
        """
        Get details of the HEAD commit.

        Returns:
            Dict with keys: sha, author_name, author_email, subject, body
        """
        log = self._git("log", "-1", "--format=%H|%an|%ae|%s|%b")
        parts = log.split("|", 4)
        return {
            "sha": parts[0],
            "author_name": parts[1],
            "author_email": parts[2],
            "subject": parts[3],
            "body": parts[4] if len(parts) > 4 else "",
        }

    def get_commit_count(self, ref: str = "HEAD") -> int:
        """Get the number of commits up to the given ref."""
        return int(self._git("rev-list", "--count", ref))

    def commit_exists_with_message(self, message_contains: str, branch: str = "--all") -> bool:
        """Check if a commit with the given message exists."""
        log = self._git("log", "--oneline", branch)
        result = message_contains.lower() in log.lower()
        self._log_verify("commit_exists_with_message", {"message": message_contains}, True, result)
        return result

    def get_commits_between(self, base: str, head: str) -> list[dict]:
        """
        Get commits that are in head but not in base.

        Returns:
            List of dicts with keys: sha, message
        """
        output = self._git("log", "--oneline", f"{base}..{head}")
        commits = []
        for line in output.splitlines():
            if line:
                parts = line.split(" ", 1)
                commits.append(
                    {
                        "sha": parts[0],
                        "message": parts[1] if len(parts) > 1 else "",
                    }
                )
        return commits

    def get_commit_by_message(self, message_contains: str) -> str | None:
        """Get SHA of the first commit with matching message."""
        output = self._git("log", "--oneline", "--all")
        for line in output.splitlines():
            if message_contains.lower() in line.lower():
                return line.split(" ", 1)[0]
        return None

    # === File Verification ===

    def file_exists(self, path: str) -> bool:
        """Check if file exists in working directory."""
        return (self.repo_path / path).exists()

    def file_exists_in_commit(self, path: str, commit: str = "HEAD") -> bool:
        """Check if file exists in a given commit."""
        try:
            self._git("cat-file", "-e", f"{commit}:{path}")
            return True
        except subprocess.CalledProcessError:
            return False

    def get_file_content(self, path: str) -> str:
        """Read file content from working directory."""
        return (self.repo_path / path).read_text()

    def get_file_content_at_commit(self, path: str, commit: str = "HEAD") -> str:
        """Read file content from a given commit."""
        return self._git("show", f"{commit}:{path}")

    def file_contains(self, path: str, text: str) -> bool:
        """Check if file contains specific text."""
        if not self.file_exists(path):
            return False
        return text in self.get_file_content(path)

    def get_tracked_files(self) -> list[str]:
        """Get list of all tracked files."""
        return self._git("ls-files").splitlines()

    # === Working Directory Status ===

    def get_status(self) -> dict:
        """
        Get parsed status of the working directory.

        Returns:
            Dict with keys: staged, unstaged, untracked, conflicts, clean
        """
        output = self._git("status", "--porcelain")
        staged = []
        unstaged = []
        untracked = []
        conflicts = []

        for line in output.splitlines():
            if not line:
                continue
            index_status = line[0]
            work_status = line[1]
            filename = line[3:]

            # Conflict detection
            if (
                index_status == "U"
                or work_status == "U"
                or (index_status == "A" and work_status == "A")
            ):
                conflicts.append(filename)
            elif index_status == "?":
                untracked.append(filename)
            else:
                if index_status != " ":
                    staged.append(filename)
                if work_status != " ":
                    unstaged.append(filename)

        return {
            "staged": staged,
            "unstaged": unstaged,
            "untracked": untracked,
            "conflicts": conflicts,
            "clean": len(output) == 0,
        }

    def is_clean(self) -> bool:
        """Check if working directory is clean."""
        result = self.get_status()["clean"]
        self._log_verify("is_clean", {}, True, result)
        return result

    def has_staged_changes(self) -> bool:
        """Check if there are staged changes."""
        return len(self.get_status()["staged"]) > 0

    def has_unstaged_changes(self) -> bool:
        """Check if there are unstaged changes."""
        return len(self.get_status()["unstaged"]) > 0

    def has_conflicts(self) -> bool:
        """Check if there are merge conflicts."""
        result = len(self.get_status()["conflicts"]) > 0
        self._log_verify("has_conflicts", {}, None, result)
        return result

    def get_conflict_files(self) -> list[str]:
        """Get list of files with conflicts."""
        return self.get_status()["conflicts"]

    # === Merge/Rebase Status ===

    def is_merge_in_progress(self) -> bool:
        """Check if a merge is in progress."""
        result = (self.repo_path / ".git" / "MERGE_HEAD").exists()
        self._log_verify("is_merge_in_progress", {}, None, result)
        return result

    def is_rebase_in_progress(self) -> bool:
        """Check if a rebase is in progress."""
        rebase_merge = self.repo_path / ".git" / "rebase-merge"
        rebase_apply = self.repo_path / ".git" / "rebase-apply"
        result = rebase_merge.exists() or rebase_apply.exists()
        self._log_verify("is_rebase_in_progress", {}, None, result)
        return result

    def is_cherry_pick_in_progress(self) -> bool:
        """Check if a cherry-pick is in progress."""
        return (self.repo_path / ".git" / "CHERRY_PICK_HEAD").exists()

    def get_merge_head(self) -> str | None:
        """Get MERGE_HEAD if a merge is in progress."""
        merge_head = self.repo_path / ".git" / "MERGE_HEAD"
        if merge_head.exists():
            return merge_head.read_text().strip()
        return None

    # === Remote Verification ===

    def get_remotes(self) -> list[str]:
        """Get list of configured remotes."""
        output = self._git("remote")
        return [r for r in output.splitlines() if r]

    def get_remote_url(self, name: str = "origin") -> str:
        """Get URL of a remote."""
        return self._git("remote", "get-url", name)

    def fetch(self, remote: str = "origin") -> None:
        """Fetch from remote (for comparison with remote)."""
        self._git("fetch", remote)

    def get_ahead_behind(self, branch: str = None, remote: str = "origin") -> tuple[int, int]:
        """
        Get (ahead, behind) count for branch vs. remote.

        Returns:
            (ahead, behind) - number of commits local vs. remote
        """
        branch = branch or self.get_current_branch()
        try:
            output = self._git(
                "rev-list",
                "--left-right",
                "--count",
                f"{branch}...{remote}/{branch}",
            )
            parts = output.split()
            return (int(parts[0]), int(parts[1]))
        except subprocess.CalledProcessError:
            return (0, 0)

    def is_ahead_of_remote(self, branch: str = None) -> bool:
        """Check if branch has commits not in remote."""
        ahead, _ = self.get_ahead_behind(branch)
        return ahead > 0

    def is_behind_remote(self, branch: str = None) -> bool:
        """Check if remote has commits not in local."""
        _, behind = self.get_ahead_behind(branch)
        return behind > 0

    # === Stash Verification ===

    def get_stash_list(self) -> list[dict]:
        """Get list of stashes."""
        output = self._git("stash", "list", "--format=%gd|%s", check=False)
        stashes = []
        for line in output.splitlines():
            if line and "|" in line:
                ref, message = line.split("|", 1)
                stashes.append({"ref": ref, "message": message})
        return stashes

    def get_stash_count(self) -> int:
        """Get number of stashes."""
        return len(self.get_stash_list())

    def has_stashes(self) -> bool:
        """Check if there are stashes."""
        return self.get_stash_count() > 0

    def list_stashes(self) -> list[dict]:
        """Alias for get_stash_list()."""
        return self.get_stash_list()

    # === Tag Verification ===

    def get_tags(self) -> list[str]:
        """Get list of all tags."""
        output = self._git("tag")
        return [t for t in output.splitlines() if t]

    def tag_exists(self, name: str) -> bool:
        """Check if a tag exists."""
        return name in self.get_tags()

    def get_tag_commit(self, tag: str) -> str:
        """Get SHA of the commit a tag points to."""
        return self._git("rev-list", "-n", "1", tag)

    # === Diff Verification ===

    def get_diff_stat(self, ref1: str, ref2: str) -> dict:
        """
        Get diff statistics between two refs.

        Returns:
            Dict with keys: files_changed, insertions, deletions
        """
        output = self._git("diff", "--stat", ref1, ref2)
        lines = output.splitlines()
        if not lines:
            return {"files_changed": 0, "insertions": 0, "deletions": 0}

        # Parse: "3 files changed, 45 insertions(+), 12 deletions(-)"
        summary = lines[-1]
        files = re.search(r"(\d+) files? changed", summary)
        insertions = re.search(r"(\d+) insertions?", summary)
        deletions = re.search(r"(\d+) deletions?", summary)

        return {
            "files_changed": int(files.group(1)) if files else 0,
            "insertions": int(insertions.group(1)) if insertions else 0,
            "deletions": int(deletions.group(1)) if deletions else 0,
        }

    def get_changed_files(self, ref1: str, ref2: str) -> list[str]:
        """Get list of changed files between two refs."""
        output = self._git("diff", "--name-only", ref1, ref2)
        return [f for f in output.splitlines() if f]
