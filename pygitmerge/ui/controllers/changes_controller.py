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
Changes controller.

Handles staging, unstaging, committing, conflict restore, gitignore,
file content viewing, and timestamp revert operations for the Changes view.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QMessageBox

from pygitmerge.core.exceptions import GitOperationError, NothingToCommitError
from pygitmerge.models.changes import FileChange, FileStatus
from pygitmerge.ui.dialogs import show_operation_error
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class ChangesController:
    """
    Controller for Changes view business logic.

    Handles:
    - Stage/unstage operations (single, selected, all, bulk)
    - Commit creation (normal and amend)
    - Conflict restore
    - Add to .gitignore
    - View file content
    - Timestamp revert (single and bulk)
    """

    def __init__(self, window: MainWindowProtocol):
        self._window = window

    # ------------------------------------------------------------------
    # Staging
    # ------------------------------------------------------------------

    def on_stage_file(self, file_path: Path) -> None:
        """Stage a single file, warning about conflict markers during merge."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        # Check for conflict markers before staging
        if gw.is_merge_in_progress():
            if gw.file_has_conflict_markers(file_path):
                reply = QMessageBox.warning(
                    w,
                    w.tr("Conflict Markers Detected"),
                    w.tr(
                        "The file '{path}' still contains conflict markers.\n\n"
                        "Staging this file will mark the conflict as 'resolved', "
                        "but the conflict markers will still be in the file!\n\n"
                        "Are you sure you want to stage this file?"
                    ).format(path=file_path),
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

        try:
            gw.stage_file(file_path)
            w._changes_view.refresh()
        except GitOperationError as e:
            QMessageBox.warning(
                w, w.tr("Error"), w.tr("Failed to stage file:\n{error}").format(error=e)
            )

    def on_stage_selected(self) -> None:
        """Stage selected files from the unstaged list."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        view = w._changes_view
        selected_files = view.unstaged_list.get_selected_files()
        if not selected_files:
            return

        # Check for conflict markers in any selected file during merge
        if gw.is_merge_in_progress():
            files_with_markers = [
                f.path for f in selected_files if gw.file_has_conflict_markers(f.path)
            ]
            if files_with_markers:
                file_list = "\n".join(f"  - {f}" for f in files_with_markers)
                reply = QMessageBox.warning(
                    w,
                    w.tr("Conflict Markers Detected"),
                    w.tr(
                        "The following files still contain conflict markers:\n\n{files}\n\n"
                        "Staging these files will mark the conflicts as 'resolved', "
                        "but the conflict markers will still be in the files!\n\n"
                        "Are you sure you want to stage these files?"
                    ).format(files=file_list),
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

        try:
            for file_change in selected_files:
                gw.stage_file(file_change.path)
            view.refresh()
        except GitOperationError as e:
            QMessageBox.warning(
                w, w.tr("Error"), w.tr("Failed to stage files:\n{error}").format(error=e)
            )

    def on_stage_all(self) -> None:
        """Stage all files, warning about conflict markers during merge."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        view = w._changes_view
        status = view._status

        # Check for conflict markers in any file during merge
        # IMPORTANT: This includes conflicted_files, not just unstaged_changes!
        # git add (stage_all) will also stage conflicted files, marking them as "resolved"
        if gw.is_merge_in_progress() and status:
            # Collect all files that would be staged
            all_files = (
                status.unstaged_changes
                + status.conflicted_files  # IMPORTANT: Include conflicts!
                + [
                    FileChange(path=p, status=FileStatus.UNTRACKED, staged=False)
                    for p in status.untracked_files
                ]
            )
            files_with_markers = [f.path for f in all_files if gw.file_has_conflict_markers(f.path)]
            if files_with_markers:
                file_list = "\n".join(f"  - {f}" for f in files_with_markers)
                reply = QMessageBox.warning(
                    w,
                    w.tr("Conflict Markers Detected"),
                    w.tr(
                        "The following files still contain conflict markers:\n\n{files}\n\n"
                        "Staging these files will mark the conflicts as 'resolved', "
                        "but the conflict markers will still be in the files!\n\n"
                        "Are you sure you want to stage all files?"
                    ).format(files=file_list),
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

        try:
            gw.stage_all()
            view.refresh()
        except GitOperationError as e:
            QMessageBox.warning(
                w,
                w.tr("Error"),
                w.tr("Failed to stage all files:\n{error}").format(error=e),
            )

    def on_stage_files(self, file_paths: list[Path]) -> None:
        """Stage multiple files (from FileListDialog)."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        try:
            for path in file_paths:
                gw.stage_file(path)
            w._changes_view.refresh()
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Stage Failed"),
                w.tr("Failed to stage files:\n\n{error}").format(error=e),
            )

    # ------------------------------------------------------------------
    # Unstaging
    # ------------------------------------------------------------------

    def on_unstage_file(self, file_path: Path) -> None:
        """Unstage a single file."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        try:
            gw.unstage_file(file_path)
            w._changes_view.refresh()
        except GitOperationError as e:
            QMessageBox.warning(
                w, w.tr("Error"), w.tr("Failed to unstage file:\n{error}").format(error=e)
            )

    def on_unstage_selected(self) -> None:
        """Unstage selected files from the staged list."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        view = w._changes_view
        selected_files = view.staged_list.get_selected_files()
        if not selected_files:
            return

        try:
            for file_change in selected_files:
                gw.unstage_file(file_change.path)
            view.refresh()
        except GitOperationError as e:
            QMessageBox.warning(
                w, w.tr("Error"), w.tr("Failed to unstage files:\n{error}").format(error=e)
            )

    def on_unstage_all(self) -> None:
        """Unstage all files."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        try:
            gw.unstage_all()
            w._changes_view.refresh()
        except GitOperationError as e:
            QMessageBox.warning(
                w,
                w.tr("Error"),
                w.tr("Failed to unstage all files:\n{error}").format(error=e),
            )

    def on_unstage_files(self, file_paths: list[Path]) -> None:
        """Unstage multiple files (from FileListDialog)."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        try:
            for path in file_paths:
                gw.unstage_file(path)
            w._changes_view.refresh()
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Unstage Failed"),
                w.tr("Failed to unstage files:\n\n{error}").format(error=e),
            )

    # ------------------------------------------------------------------
    # Commit
    # ------------------------------------------------------------------

    def on_commit(self) -> None:
        """Create a commit."""
        self._create_commit(amend=False)

    def on_amend(self) -> None:
        """Amend the last commit (with confirmation)."""
        w = self._window
        reply = QMessageBox.question(
            w,
            w.tr("Amend Commit"),
            w.tr("Are you sure you want to amend the last commit?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._create_commit(amend=True)

    def _create_commit(self, amend: bool = False) -> None:
        """Create a commit (normal or amend)."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        view = w._changes_view
        message = view.commit_message.toPlainText().strip()
        if not message and not amend:
            QMessageBox.warning(w, w.tr("Error"), w.tr("Please enter a commit message."))
            return

        try:
            commit_sha = gw.create_commit(message, amend=amend)
            view.commit_message.clear()
            view.refresh()
            # Emit signal - CommitController will handle success dialog and push offer
            view.commit_created.emit(commit_sha)

        except NothingToCommitError:
            QMessageBox.warning(
                w,
                w.tr("Error"),
                w.tr("Nothing to commit. Please stage some changes first."),
            )

        except GitOperationError as e:
            show_operation_error(w, "create commit", e)

    # ------------------------------------------------------------------
    # Conflict
    # ------------------------------------------------------------------

    def should_show_restore_conflict(self, file_path: Path) -> bool:
        """
        Check if 'Restore Conflict' should be shown for a file.

        Returns True if a merge is in progress AND the file is tracked by Git.
        """
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return False

        if not gw.is_merge_in_progress():
            return False

        # Check if file is tracked (quick check using git ls-files)
        try:
            result = subprocess.run(
                ["git", "ls-files", "--", str(file_path)],
                cwd=str(gw.repo_path),
                capture_output=True,
                text=True,
                **get_subprocess_kwargs(),
            )
            return bool(result.stdout.strip())
        except Exception:
            return False

    def on_restore_conflict(self, file_path: Path) -> None:
        """Restore a file to its conflict state."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        reply = QMessageBox.question(
            w,
            w.tr("Restore Conflict State"),
            w.tr(
                "This will restore '{path}' to its conflict state.\n\n"
                "The file will be moved back to the 'Conflicts' section "
                "so you can properly resolve it.\n\n"
                "Continue?"
            ).format(path=file_path),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            gw.restore_conflict(file_path)
            w._changes_view.refresh()

            # Check if the file actually has conflict markers now
            if gw.file_has_conflict_markers(file_path):
                QMessageBox.information(
                    w,
                    w.tr("Conflict Restored"),
                    w.tr(
                        "'{path}' has been restored to its conflict state.\n\n"
                        "You can now resolve it using the merge editor."
                    ).format(path=file_path),
                )
            else:
                QMessageBox.warning(
                    w,
                    w.tr("No Conflict Available"),
                    w.tr(
                        "'{path}' could not be restored to a conflict state.\n\n"
                        "This can happen if:\n"
                        "- The file was only added/modified on one side of the merge\n"
                        "- The file did not have conflicting changes\n"
                        "- The file is new and has no merge base"
                    ).format(path=file_path),
                )

        except GitOperationError as e:
            show_operation_error(w, "restore conflict state", e)

    # ------------------------------------------------------------------
    # File Operations
    # ------------------------------------------------------------------

    def on_add_to_gitignore(self, file_path: Path) -> None:
        """Add file or pattern to .gitignore."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        from PyQt6.QtWidgets import QInputDialog

        # Offer different patterns
        patterns = [
            str(file_path),  # Exact file
            f"*{file_path.suffix}" if file_path.suffix else str(file_path),  # Extension
            f"{file_path.parent}/*"
            if file_path.parent != Path(".")
            else str(file_path),  # Directory
        ]

        # Remove duplicates while preserving order
        patterns = list(dict.fromkeys(patterns))

        pattern, ok = QInputDialog.getItem(
            w,
            w.tr("Add to .gitignore"),
            w.tr("Select pattern to ignore '{path}':").format(path=file_path),
            patterns,
            0,
            True,  # editable
        )

        if not ok or not pattern:
            return

        # Write to .gitignore
        gitignore_path = gw.repo_path / ".gitignore"
        try:
            existing_content = ""
            if gitignore_path.exists():
                existing_content = gitignore_path.read_text(encoding="utf-8")

            # Check if pattern already exists
            if pattern in existing_content.splitlines():
                QMessageBox.information(
                    w,
                    w.tr("Already Ignored"),
                    w.tr("The pattern '{pattern}' is already in .gitignore.").format(
                        pattern=pattern
                    ),
                )
                return

            # Append pattern
            with open(gitignore_path, "a", encoding="utf-8") as f:
                if existing_content and not existing_content.endswith("\n"):
                    f.write("\n")
                f.write(f"{pattern}\n")

            w._changes_view.refresh()
            QMessageBox.information(
                w,
                w.tr("Pattern Added"),
                w.tr("Added '{pattern}' to .gitignore.").format(pattern=pattern),
            )

        except Exception as e:
            show_operation_error(w, "update .gitignore", e)

    def on_view_file_content(self, file_path: Path, version: str) -> None:
        """
        Open a dialog showing the plain file content from the specified version.

        Args:
            file_path: Path to the file
            version: Version to show - "HEAD", "STAGED", or "WORKDIR"
        """
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        from pygitmerge.ui.file_content_dialog import FileContentDialog

        dialog = FileContentDialog(git_wrapper=gw, file_path=file_path, version=version, parent=w)
        dialog.exec()

    # ------------------------------------------------------------------
    # Timestamp
    # ------------------------------------------------------------------

    def on_revert_timestamp(self, file_path: Path) -> None:
        """Revert timestamp for a single file (restore from HEAD)."""
        w = self._window
        gw = w._git_wrapper
        if not gw:
            return

        try:
            gw.checkout_file(file_path)
            w._changes_view.refresh()
        except GitOperationError as e:
            show_operation_error(w, f"revert timestamp for {file_path}", e)

    def on_revert_all_timestamp(self, file_paths: list[Path]) -> None:
        """Revert timestamp for multiple files (bulk operation)."""
        w = self._window
        gw = w._git_wrapper
        if not gw or not file_paths:
            return

        # Show confirmation dialog
        from pygitmerge.ui.revert_timestamp_dialog import RevertTimestampDialog

        dialog = RevertTimestampDialog(file_paths, parent=w)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        selected_files = dialog.get_selected_files()
        if not selected_files:
            return

        # Revert all selected files
        failed_files = []
        for file_path in selected_files:
            try:
                gw.checkout_file(file_path)
            except GitOperationError as e:
                failed_files.append((file_path, str(e)))

        # Show results
        if failed_files:
            error_parts = [w.tr("Failed to revert timestamp for some files:") + "\n\n"]
            for fp, error in failed_files[:5]:  # Show max 5 errors
                error_parts.append(f"  {fp}: {error}\n")
            if len(failed_files) > 5:
                error_parts.append(
                    w.tr("\n... and {count} more").format(count=len(failed_files) - 5)
                )
            error_msg = "".join(error_parts)
            QMessageBox.warning(w, w.tr("Revert Timestamp Failed"), error_msg)
        else:
            w._changes_view.refresh()
