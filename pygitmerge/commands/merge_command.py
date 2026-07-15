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
Merge command for handling merge operations.

Provides high-level merge workflow:
- Initiate merge
- Detect and resolve conflicts
- Auto-resolve trivial conflicts
- Complete merge
"""

from pathlib import Path

from pygitmerge.core.conflict_resolver import ConflictResolver
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.conflict import (
    ConflictContent,
    MergeResult,
    MergeState,
    ResolutionStrategy,
)


class MergeCommand:
    """
    High-level merge command orchestrating merge workflows.

    Responsibilities:
    - Orchestrate merge operations
    - Auto-resolve trivial conflicts
    - Track merge state
    - Provide merge completion workflow
    """

    def __init__(self, git_wrapper: GitWrapper):
        """
        Initialize merge command.

        Args:
            git_wrapper: GitWrapper instance for the repository
        """
        self._git = git_wrapper
        self._conflict_resolver = ConflictResolver()

    def start_merge(self, branch: str, auto_resolve: bool = True) -> MergeResult:
        """
        Start a merge operation.

        Args:
            branch: Branch name to merge
            auto_resolve: Auto-resolve trivial conflicts if True

        Returns:
            MergeResult with status and conflicts
        """
        # Perform merge
        result = self._git.merge(branch)

        # If there are conflicts and auto-resolve is enabled, try to resolve them
        if result.has_conflicts and auto_resolve:
            resolved_count = self._auto_resolve_conflicts()
            if resolved_count > 0:
                # Re-check merge state after auto-resolution
                state = self._git.get_merge_state()
                result.conflicts = state.conflicts

                # If all conflicts are resolved, can complete merge automatically
                if state.all_resolved:
                    commit_sha = self._git.complete_merge(
                        f"Merge branch '{branch}' (auto-resolved {resolved_count} conflicts)"
                    )
                    result.success = True
                    result.has_conflicts = False
                    result.merge_commit_sha = commit_sha
                    result.message = f"Merge completed (auto-resolved {resolved_count} conflicts)"

        return result

    def get_merge_state(self) -> MergeState:
        """
        Get current merge state.

        Returns:
            MergeState with status and conflicts
        """
        state = self._git.get_merge_state()

        # Enhance conflicts with parsed markers
        for conflict in state.conflicts:
            if conflict.file_path.exists():
                try:
                    # Read conflicted file
                    file_path = self._git.repo_path / conflict.file_path
                    content = file_path.read_text(encoding="utf-8")

                    # Parse conflict markers
                    markers = self._conflict_resolver.parse_file_conflicts(content)
                    conflict.markers = markers

                    # Check if all markers are resolved
                    if markers:
                        conflict.resolved = all(m.resolved for m in markers)
                except Exception:
                    pass

        return state

    def get_conflict_content(self, file_path: Path) -> ConflictContent:
        """
        Get conflict content for a file.

        Args:
            file_path: Path to conflicted file

        Returns:
            ConflictContent with base, ours, theirs versions
        """
        return self._git.get_conflict_content(file_path)

    def resolve_conflict_auto(self, file_path: Path) -> bool:
        """
        Auto-resolve a conflicted file if possible.

        Args:
            file_path: Path to conflicted file

        Returns:
            True if resolved, False if requires manual resolution
        """
        try:
            # Read conflicted file
            full_path = self._git.repo_path / file_path
            content = full_path.read_text(encoding="utf-8")

            # Auto-resolve trivial conflicts
            resolved_content, markers = self._conflict_resolver.auto_resolve(content)

            # Check if any conflicts were resolved
            resolved_markers = [m for m in markers if m.resolved]
            if resolved_markers:
                # Write back resolved content
                full_path.write_text(resolved_content, encoding="utf-8")

                # Check if all conflicts are resolved
                if self._conflict_resolver.has_conflicts(resolved_content):
                    return False  # Still has conflicts

                # Stage the resolved file
                self._git.stage_resolved_file(file_path)
                return True

            return False

        except Exception:
            return False

    def resolve_conflict_manual(
        self,
        file_path: Path,
        resolution: str,
        strategy: ResolutionStrategy = ResolutionStrategy.MANUAL,
    ) -> None:
        """
        Resolve a conflict with manual content.

        Args:
            file_path: Path to conflicted file
            resolution: Resolved content
            strategy: Resolution strategy used
        """
        self._git.resolve_conflict(file_path, resolution)

    def resolve_conflict_with_strategy(self, file_path: Path, strategy: ResolutionStrategy) -> None:
        """
        Resolve a conflict using a specific strategy.

        Args:
            file_path: Path to conflicted file
            strategy: Resolution strategy (TAKE_OURS, TAKE_THEIRS, TAKE_BOTH)
        """
        # Get conflict content
        conflict_content = self._git.get_conflict_content(file_path)

        # Determine resolved content based on strategy
        if strategy == ResolutionStrategy.TAKE_OURS:
            resolved = conflict_content.ours_content or ""
        elif strategy == ResolutionStrategy.TAKE_THEIRS:
            resolved = conflict_content.theirs_content or ""
        elif strategy == ResolutionStrategy.TAKE_BOTH:
            resolved = (
                (conflict_content.ours_content or "")
                + "\n"
                + (conflict_content.theirs_content or "")
            )
        else:
            raise ValueError(f"Strategy {strategy} requires manual resolution")

        # Apply resolution
        self._git.resolve_conflict(file_path, resolved)

    def abort_merge(self) -> None:
        """Abort an in-progress merge."""
        self._git.abort_merge()

    def complete_merge(self, message: str | None = None) -> str:
        """
        Complete a merge after all conflicts are resolved.

        Args:
            message: Optional commit message (auto-generated if None)

        Returns:
            Commit SHA

        Raises:
            GitOperationError: If merge cannot be completed
        """
        # Get merge state to construct message if needed
        if message is None:
            state = self._git.get_merge_state()
            if state.source_branch:
                message = (
                    f"Merge branch '{state.source_branch}' into {state.target_branch or 'HEAD'}"
                )
            else:
                message = "Merge commit"

        return self._git.complete_merge(message)

    def _auto_resolve_conflicts(self) -> int:
        """
        Auto-resolve all trivial conflicts.

        Returns:
            Number of conflicts resolved
        """
        resolved_count = 0

        try:
            # Get all conflicted files
            conflicted_files = self._git.get_conflicted_files()

            for file_path in conflicted_files:
                if self.resolve_conflict_auto(file_path):
                    resolved_count += 1

        except Exception:
            pass

        return resolved_count

    def is_merge_in_progress(self) -> bool:
        """
        Check if a merge is currently in progress.

        Returns:
            True if merge in progress
        """
        return self._git.is_merge_in_progress()

    def get_conflicted_files(self) -> list[Path]:
        """
        Get list of files with conflicts.

        Returns:
            List of conflicted file paths
        """
        return self._git.get_conflicted_files()
