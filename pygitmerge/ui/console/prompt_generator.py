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
Git-Bash-style prompt generator.

Generates prompts with repository path, branch name, and status indicators.
"""

import subprocess
from pathlib import Path

from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs


class PromptGenerator:
    """Generate Git-Bash-style prompt with status indicators."""

    def __init__(self):
        self._repo_path: Path | None = None

    def set_repo_path(self, path: Path | None):
        """Set the repository path for prompt generation."""
        self._repo_path = path

    def generate(
        self, repo_path: Path | None = None, current_dir: Path | None = None
    ) -> list[tuple[str, str | None]]:
        """
        Generate prompt parts with colors.

        Args:
            repo_path: Optional repository path (overrides stored path)
            current_dir: Current working directory (within repo)

        Returns:
            List of (text, color) tuples where color is a hex string or None
        """
        path = repo_path or self._repo_path

        if not path:
            # No repository - show current directory if available
            if current_dir:
                return [(f"{current_dir.name} $ ", "#d4d4d4")]
            return [("$ ", "#d4d4d4")]

        parts = []

        # Path - show subdirectory if current_dir is different from repo root
        if current_dir and current_dir != path:
            # Calculate relative path from repo root
            try:
                rel_path = current_dir.relative_to(path)
                parts.append((f"~/{path.name}/{rel_path}", "#569cd6"))  # Blue
            except ValueError:
                # Fallback if relative_to fails
                parts.append((f"~/{path.name}", "#569cd6"))  # Blue
        else:
            parts.append((f"~/{path.name}", "#569cd6"))  # Blue

        parts.append((" ", None))

        # Branch and Status
        branch_info = self._get_branch_info(path)
        parts.append(("(", "#d4d4d4"))
        parts.append((branch_info["branch"], "#4ec9b0"))  # Cyan

        if branch_info["status"]:
            parts.append((" ", None))
            parts.append((branch_info["status"], "#cca700"))  # Yellow

        parts.append((")", "#d4d4d4"))
        parts.append((" $ ", "#d4d4d4"))

        return parts

    def _get_branch_info(self, repo_path: Path) -> dict:
        """
        Get branch name and status indicators.

        Args:
            repo_path: Path to repository

        Returns:
            Dict with 'branch' and 'status' keys
        """
        result = {"branch": "unknown", "status": ""}

        try:
            # Get branch name
            proc = subprocess.run(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )
            branch = proc.stdout.strip()

            if branch == "HEAD":
                # Detached HEAD state
                sha = subprocess.run(
                    ["git", "rev-parse", "--short", "HEAD"],
                    cwd=repo_path,
                    capture_output=True,
                    text=True,
                    timeout=2,
                    **get_subprocess_kwargs(),
                ).stdout.strip()
                result["branch"] = f"HEAD@{sha}"
            else:
                result["branch"] = branch

            # Get status indicators
            status_parts = []

            # Check for staged/unstaged changes
            proc = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=2,
                **get_subprocess_kwargs(),
            )

            has_staged = False
            has_unstaged = False

            for line in proc.stdout.splitlines():
                if len(line) >= 2:
                    if line[0] not in (" ", "?"):
                        has_staged = True
                    if line[1] not in (" ", "?"):
                        has_unstaged = True

            if has_unstaged:
                status_parts.append("*")
            if has_staged:
                status_parts.append("+")

            # Check ahead/behind
            try:
                ahead = subprocess.run(
                    ["git", "rev-list", "--count", "@{upstream}..HEAD"],
                    cwd=repo_path,
                    capture_output=True,
                    text=True,
                    timeout=2,
                    **get_subprocess_kwargs(),
                )
                behind = subprocess.run(
                    ["git", "rev-list", "--count", "HEAD..@{upstream}"],
                    cwd=repo_path,
                    capture_output=True,
                    text=True,
                    timeout=2,
                    **get_subprocess_kwargs(),
                )

                if ahead.returncode == 0 and int(ahead.stdout.strip()) > 0:
                    status_parts.append(f"↑{ahead.stdout.strip()}")
                if behind.returncode == 0 and int(behind.stdout.strip()) > 0:
                    status_parts.append(f"↓{behind.stdout.strip()}")
            except Exception:
                pass

            result["status"] = "".join(status_parts)

        except Exception:
            pass

        return result
