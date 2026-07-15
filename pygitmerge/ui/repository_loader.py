# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Background worker for loading repositories without blocking the GUI."""

import logging
import uuid
from dataclasses import dataclass
from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.changes import WorkingDirectoryStatus
from pygitmerge.models.repository import Branch, Commit, Repository, Tag

logger = logging.getLogger(__name__)


@dataclass
class RepositoryLoadResult:
    """Container for all data loaded from repository."""

    git_wrapper: GitWrapper
    repo_path: Path
    repository_info: Repository
    branches: list[Branch]
    tags: list[Tag]
    head_sha: str | None
    recent_commits: list[Commit]
    working_dir_status: WorkingDirectoryStatus
    selected_branch: str | None


class RepositoryLoadWorker(QThread):
    """
    Background worker for loading repository data.

    This worker performs all heavy Git operations in a background thread
    to keep the GUI responsive during repository opening.

    Signals:
        progress: Emitted during loading (message: str, percentage: int)
        finished_with_result: Emitted when loading completes successfully
        error_occurred: Emitted when an error occurs (error_message: str)
    """

    progress = pyqtSignal(str, int)  # message, percentage (0-100)
    finished_with_result = pyqtSignal(RepositoryLoadResult)
    error_occurred = pyqtSignal(str)

    def __init__(self, repo_path: Path, parent=None):
        """
        Initialize the worker.

        Args:
            repo_path: Path to the repository to load
            parent: Parent QObject
        """
        super().__init__(parent)
        self._repo_path = repo_path
        self._git_wrapper: GitWrapper | None = None
        self._session_id = str(uuid.uuid4())[:8]  # Short ID like "a3f2b8c1"

    def run(self):
        """Execute the repository loading in background thread."""
        import traceback

        from pygitmerge.utils.logging_config import PerfTimer, set_session_id

        try:
            # SESSION START marker
            logger.warning(f"=== SESSION START [{self._session_id}] ===")

            # Set session ID for this thread (all PerfTimers will auto-tag)
            set_session_id(self._session_id)

            # DEBUG: Track what triggers repository loads
            logger.warning("=== REPO LOAD TRIGGERED ===")
            logger.warning("".join(traceback.format_stack()[-6:-1]))

            logger.info(f"RepositoryLoadWorker: Starting load of {self._repo_path}")

            # Log session metadata for display purposes
            with PerfTimer("session_metadata") as timer:
                timer.add_detail("repo_path", str(self._repo_path))
                # We'll add branch later after we know it
                pass

            # Step 1: Create GitWrapper (10%)
            self.progress.emit(self.tr("Opening Git repository..."), 10)
            with PerfTimer("create_git_wrapper"):
                self._git_wrapper = GitWrapper(self._repo_path)

            # Step 2: Get repository info (20%)
            self.progress.emit(self.tr("Loading repository information..."), 20)
            with PerfTimer("get_repository_info"):
                repository_info = self._git_wrapper.get_repository_info()

            # Log branch information for session display
            with PerfTimer("session_metadata") as timer:
                if repository_info.current_branch:
                    timer.add_detail("branch", repository_info.current_branch.name)
                elif repository_info.head_detached:
                    timer.add_detail("branch", "HEAD (detached)")
                else:
                    timer.add_detail("branch", "unknown")

            # Step 3: Load branches (30%)
            self.progress.emit(self.tr("Loading branches..."), 30)
            with PerfTimer("list_branches") as timer:
                branches = self._git_wrapper.list_branches(local=True, remote=True)
                timer.add_detail("count", len(branches))

            # Determine default/selected branch (AFTER loading branches)
            selected_branch = self._get_default_branch(repository_info, branches)

            # Step 4: Load tags (40%)
            # PERFORMANCE: include_remote=False avoids network call (git ls-remote)
            # which saves 300-500ms on startup. Remote tag status will be loaded
            # on demand when user explicitly refreshes or interacts with tags.
            self.progress.emit(self.tr("Loading tags..."), 40)
            with PerfTimer("list_tags") as timer:
                tags = self._git_wrapper.list_tags(sort_by_date=True, include_remote=False)
                timer.add_detail("count", len(tags))

            # Get HEAD SHA for tag highlighting in detached state
            head_sha = None
            if repository_info.head_detached:
                head_sha = self._git_wrapper.get_head_sha()

            # Step 5: Load recent commits (50%)
            self.progress.emit(self.tr("Loading commits..."), 50)
            with PerfTimer("load_commits"):
                recent_commits = self._load_recent_commits(selected_branch)

            # Step 6: Load working directory status (60-90%)
            # This is the slowest operation, so we show intermediate progress
            self.progress.emit(self.tr("Loading file status (may take a moment)..."), 60)
            with PerfTimer("git_status") as timer:
                working_dir_status = self._git_wrapper.get_working_directory_status(
                    use_cache=False  # First load, no cache available
                )
                file_count = (
                    len(working_dir_status.unstaged_changes)
                    + len(working_dir_status.staged_changes)
                    + len(working_dir_status.untracked_files)
                )
                timer.add_detail("files", file_count)

            # Step 7: Finalize (95%)
            self.progress.emit(self.tr("Finalizing..."), 95)

            # Create result object
            result = RepositoryLoadResult(
                git_wrapper=self._git_wrapper,
                repo_path=self._repo_path,
                repository_info=repository_info,
                branches=branches,
                tags=tags,
                head_sha=head_sha,
                recent_commits=recent_commits,
                working_dir_status=working_dir_status,
                selected_branch=selected_branch,
            )

            # Complete (100%)
            self.progress.emit(self.tr("Done"), 100)
            logger.info("RepositoryLoadWorker: Load completed successfully")

            # SESSION END marker
            logger.warning(f"=== SESSION END [{self._session_id}] | Success ===")
            self.finished_with_result.emit(result)

        except Exception as e:
            logger.exception(f"RepositoryLoadWorker: Error loading repository: {e}")

            # SESSION END marker (failed)
            logger.warning(f"=== SESSION END [{self._session_id}] | Failed: {e} ===")

            error_msg = f"{type(e).__name__}: {e}"
            self.error_occurred.emit(error_msg)

    def _get_default_branch(
        self, repository_info: Repository, branches: list[Branch]
    ) -> str | None:
        """
        Determine the default branch to select.

        Args:
            repository_info: Repository information
            branches: List of available branches

        Returns:
            Branch name or None (only returns branches that actually exist)
        """
        if not self._git_wrapper or not branches:
            return None

        # If HEAD is detached, no branch is selected
        if repository_info.head_detached:
            return None

        # Get list of local branch names
        local_branch_names = {b.name for b in branches if not b.is_remote}

        # Use current branch if it exists in the loaded branches
        current_branch = repository_info.current_branch
        if current_branch and current_branch.name in local_branch_names:
            return current_branch.name

        # If current branch doesn't exist in local branches, return None
        # (This handles cases where current_branch is set but branch was deleted)
        if current_branch:
            logger.warning(
                f"Current branch '{current_branch.name}' not found in local branches, using None"
            )
            return None

        # Fallback: Try to find master or main branch
        for branch in branches:
            if not branch.is_remote and branch.name in ("master", "main"):
                return branch.name

        # If no master/main, use first local branch
        for branch in branches:
            if not branch.is_remote:
                return branch.name

        return None

    def _load_recent_commits(self, branch_name: str | None, limit: int = 100) -> list[Commit]:
        """
        Load recent commits for the given branch.

        Args:
            branch_name: Name of branch to load commits from
            limit: Maximum number of commits to load

        Returns:
            List of recent commits
        """
        if not self._git_wrapper:
            return []

        try:
            # If no branch selected, get commits from HEAD
            # Note: list_commits() accepts None for current branch, no need to pass "HEAD"
            # Use exclusive=True to match UI default "This Branch Only" filter
            commits = self._git_wrapper.list_commits(
                branch=branch_name, limit=limit, skip=0, exclusive=True
            )
            return commits
        except Exception as e:
            logger.warning(f"Failed to load commits: {e}")
            return []
