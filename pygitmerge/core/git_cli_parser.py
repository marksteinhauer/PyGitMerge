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
Git CLI output parser.

Parses machine-readable git output formats (--porcelain, --format)
into structured data objects. All methods are pure functions with
no subprocess calls. Extracted from git_cli_backend.py for single
responsibility and easier testing.
"""

from datetime import datetime, timezone
from pathlib import Path


class GitOutputParser:
    """
    Parses git CLI output into structured data.

    All methods are static — no state, no subprocess calls.
    Input: raw stdout/stderr strings from git commands.
    Output: structured Python objects (lists, dicts, model instances).
    """

    @staticmethod
    def parse_status_line(
        line: str,
        unstaged: list,
        staged: list,
        untracked: list,
        conflicted: list,
    ) -> None:
        """Parse a single git status --porcelain=v2 line into categorized lists."""
        from pygitmerge.models.changes import FileChange, FileStatus

        # Untracked files: "? <path>"
        if line.startswith("?"):
            untracked.append(Path(line[2:]))
            return

        # Ignored files: "! <path>" (skip)
        if line.startswith("!"):
            return

        # Unmerged (conflicted): "u <xy> <sub> <m1> <m2> <m3> <mW> <h1> <h2> <h3> <path>"
        if line.startswith("u"):
            parts = line.split(" ", 10)
            if len(parts) >= 11:
                conflicted.append(
                    FileChange(path=Path(parts[10]), status=FileStatus.CONFLICTED, staged=False)
                )
            return

        # Changed entries: "1 <XY> ..." or "2 <XY> ..." (renamed/copied)
        if line.startswith("1") or line.startswith("2"):
            GitOutputParser.parse_changed_entry(line, unstaged, staged)

    @staticmethod
    def parse_changed_entry(line: str, unstaged: list, staged: list) -> None:
        """Parse a changed/renamed entry from git status --porcelain=v2.

        Ordinary "1" entries have 8 leading fields then the path. Rename/copy
        "2" entries carry an extra "<X><score>" field (e.g. "R100"), so the
        path is one field further right. Splitting a "2" line with the "1"
        field count put "R100 <newpath>" into the path (BUG-C6).
        """
        from pygitmerge.models.changes import FileChange

        # maxsplit so the final field is the (possibly tab-joined) path.
        field_count = 9 if line.startswith("2") else 8
        parts = line.split(" ", field_count)
        if len(parts) < field_count + 1:
            return

        xy = parts[1]  # Two-char status: index + worktree
        index_status, worktree_status = xy[0], xy[1]

        # For renamed files, path field is "newPath\torigPath".
        path_str = parts[field_count]
        if "\t" in path_str:
            path_str = path_str.split("\t")[0]
        path = Path(path_str)

        # Staged changes (index status)
        if index_status != ".":
            status = GitOutputParser.parse_status_char(index_status)
            if status:
                staged.append(FileChange(path=path, status=status, staged=True))

        # Unstaged changes (worktree status)
        if worktree_status != ".":
            status = GitOutputParser.parse_status_char(worktree_status)
            if status:
                unstaged.append(FileChange(path=path, status=status, staged=False))

    @staticmethod
    def parse_status_char(char: str):
        """Parse a single status character to FileStatus."""
        from pygitmerge.models.changes import FileStatus

        status_map = {
            "M": FileStatus.MODIFIED,
            "A": FileStatus.ADDED,
            "D": FileStatus.DELETED,
            "R": FileStatus.RENAMED,
            "C": FileStatus.RENAMED,  # Copied, treat as renamed
            "T": FileStatus.MODIFIED,  # Type changed
        }
        return status_map.get(char)

    @staticmethod
    def extract_branch_names(refname: str, is_remote: bool) -> tuple[str, str | None]:
        """Extract branch name and remote name from refname."""
        if is_remote:
            full_branch_name = refname[len("refs/remotes/") :]
            remote_parts = full_branch_name.split("/", 1)
            return (
                remote_parts[1] if len(remote_parts) > 1 else full_branch_name,
                remote_parts[0],
            )
        return refname[len("refs/heads/") :], None

    @staticmethod
    def parse_branch_ref_line(
        line: str,
        current_branch: str,
        ahead_behind_fn=None,
    ):
        """
        Parse a single branch reference line into a Branch object.

        Args:
            line: Pipe-delimited line from for-each-ref
            current_branch: Name of current branch (for is_head)
            ahead_behind_fn: Optional callable(local_ref, remote_ref) -> (ahead, behind)

        Returns:
            Branch object or None if line is invalid
        """
        from pygitmerge.models.repository import Author, Branch, Commit

        if not line.strip():
            return None

        parts = line.split("|", 11)
        if len(parts) < 12:
            return None

        refname, sha, author_name, author_email = parts[0], parts[1], parts[2], parts[3]
        author_timestamp = int(parts[4]) if parts[4] else 0
        committer_name, committer_email = parts[5], parts[6]
        committer_timestamp = int(parts[7]) if parts[7] else 0
        subject = parts[8]
        upstream = parts[9] if parts[9] else None
        tree_sha, parent_shas = parts[10], parts[11].split() if parts[11] else []

        # Extract branch name and remote
        is_remote = refname.startswith("refs/remotes/")
        branch_name, remote_name = GitOutputParser.extract_branch_names(refname, is_remote)

        # Create commit object
        commit = Commit(
            sha=sha,
            author=Author(
                name=author_name,
                email=author_email,
                timestamp=datetime.fromtimestamp(author_timestamp, tz=timezone.utc),
            ),
            committer=Author(
                name=committer_name,
                email=committer_email,
                timestamp=datetime.fromtimestamp(committer_timestamp, tz=timezone.utc),
            ),
            message=subject,
            parents=parent_shas,
            tree_sha=tree_sha,
        )

        # Get ahead/behind info
        ahead, behind = 0, 0
        if upstream and not is_remote and ahead_behind_fn:
            ahead, behind = ahead_behind_fn(refname, f"refs/remotes/{upstream}")

        return Branch(
            name=branch_name,
            full_name=refname,
            is_head=(branch_name == current_branch) and not is_remote,
            is_remote=is_remote,
            remote_name=remote_name,
            upstream=upstream,
            commit=commit,
            ahead=ahead,
            behind=behind,
        )

    @staticmethod
    def parse_commit_log(output: str) -> list:
        """
        Parse git log output with null-byte separated fields.

        Args:
            output: Raw stdout from git log --format="%H%x00%T%x00%P%x00..."

        Returns:
            List of Commit objects
        """
        from pygitmerge.models.repository import Author, Commit

        commits = []
        for line in output.splitlines():
            if not line.strip():
                continue

            parts = line.split("\x00")
            if len(parts) < 10:
                continue

            sha = parts[0]
            tree_sha = parts[1]
            parent_shas = parts[2].split() if parts[2] else []
            author_name = parts[3]
            author_email = parts[4]
            author_timestamp = int(parts[5]) if parts[5] else 0
            committer_name = parts[6]
            committer_email = parts[7]
            committer_timestamp = int(parts[8]) if parts[8] else 0
            message = parts[9]

            author_date = datetime.fromtimestamp(author_timestamp, tz=timezone.utc)
            committer_date = datetime.fromtimestamp(committer_timestamp, tz=timezone.utc)

            commits.append(
                Commit(
                    sha=sha,
                    author=Author(name=author_name, email=author_email, timestamp=author_date),
                    committer=Author(
                        name=committer_name, email=committer_email, timestamp=committer_date
                    ),
                    message=message,
                    parents=parent_shas,
                    tree_sha=tree_sha,
                )
            )

        return commits

    @staticmethod
    def parse_tag_list(output: str) -> list:
        """
        Parse git tag --format output.

        Args:
            output: Raw stdout from git tag --format="%(refname:short)|..."

        Returns:
            List of Tag objects
        """
        from pygitmerge.models.repository import Tag

        tags = []
        for line in output.splitlines():
            if not line.strip():
                continue

            parts = line.split("|", 4)
            if len(parts) < 5:
                continue

            name = parts[0]
            tag_sha = parts[1]
            # For annotated tags, *objectname is the commit; for lightweight, it's empty
            commit_sha = parts[2] if parts[2] else tag_sha
            # parts[3] is date_str (unused for now)
            message = parts[4] if len(parts) > 4 else ""

            tags.append(
                Tag(
                    name=name,
                    full_name=f"refs/tags/{name}",
                    sha=commit_sha,
                    message=message if message else None,
                    is_annotated=bool(parts[2]),
                    commit=None,  # Will be loaded on demand
                )
            )

        return tags

    @staticmethod
    def parse_diff_stats(output: str) -> list[tuple[str, int, int]]:
        """
        Parse git diff --numstat output.

        Args:
            output: Raw stdout from git diff --numstat

        Returns:
            List of (file_path, insertions, deletions) tuples
        """
        stats = []
        for line in output.splitlines():
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) >= 3:
                insertions = int(parts[0]) if parts[0] != "-" else 0
                deletions = int(parts[1]) if parts[1] != "-" else 0
                file_path = parts[2]
                stats.append((file_path, insertions, deletions))

        return stats

    @staticmethod
    def parse_merge_conflict_lines(output: str) -> list:
        """
        Parse merge conflicts from git status --porcelain=v1 output.

        Args:
            output: Raw stdout from git status --porcelain=v1

        Returns:
            List of Conflict objects
        """
        from pygitmerge.models.conflict import Conflict, ConflictType

        conflicts = []

        for line in output.splitlines():
            if not line or len(line) < 3:
                continue

            index_status = line[0]
            worktree_status = line[1]
            file_path = line[3:]

            # UU = both modified, AA = both added, DD = both deleted
            # DU = deleted by us, UD = deleted by them
            # AU = added by us, UA = added by them
            conflict_codes = {"UU", "AA", "DD", "DU", "UD", "AU", "UA"}
            status = f"{index_status}{worktree_status}"

            if status in conflict_codes:
                conflict_type = ConflictType.CONTENT  # Default
                if status == "DD":
                    conflict_type = ConflictType.DELETED_BY_BOTH
                elif status in ("DU", "UD"):
                    conflict_type = ConflictType.DELETED_BY_ONE

                conflicts.append(
                    Conflict(
                        path=Path(file_path),
                        conflict_type=conflict_type,
                    )
                )

        return conflicts

    @staticmethod
    def parse_remote_list(output: str) -> list[tuple[str, str]]:
        """
        Parse git remote -v output.

        Args:
            output: Raw stdout from git remote -v

        Returns:
            List of (name, url) tuples (deduplicated)
        """
        remotes = {}
        for line in output.splitlines():
            if not line.strip():
                continue
            # Format: origin	https://github.com/... (fetch)
            parts = line.split()
            if len(parts) >= 2:
                name = parts[0]
                url = parts[1]
                if name not in remotes:
                    remotes[name] = url
        return list(remotes.items())

    @staticmethod
    def parse_remote_refs(output: str) -> dict[str, str]:
        """
        Parse for-each-ref output into {ref_name: sha} dict.

        Args:
            output: Raw stdout from git for-each-ref --format="%(refname) %(objectname)"

        Returns:
            Dict mapping ref names to SHAs
        """
        refs = {}
        for line in output.splitlines():
            if not line.strip():
                continue
            parts = line.strip().split()
            if len(parts) == 2:
                refs[parts[0]] = parts[1]
        return refs
