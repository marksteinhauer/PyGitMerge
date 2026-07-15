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
View and compare controller.

Handles all file viewing, comparison, and diff operations.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QDialog, QMessageBox

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol

logger = logging.getLogger(__name__)


class ViewCompareController:
    """
    Controller for view and compare operations.

    Handles:
    - Commit comparisons
    - File diff viewing (at commits, HEAD, working dir)
    - File history
    - File/directory comparison dialogs
    - File merge operations
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    # =========================================================================
    # Commit Comparisons
    # =========================================================================

    def on_compare_commits(self, sha1: str, sha2: str) -> None:
        """
        Handle compare commits request.

        Args:
            sha1: First commit SHA
            sha2: Second commit SHA
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.commit_compare_dialog import CommitCompareDialog

        try:
            dialog = CommitCompareDialog(w._git_wrapper, sha1, sha2, parent=w)
            dialog.view_file_diff_requested.connect(self.on_view_file_diff_between_commits)
            dialog.exec()
        except Exception as e:
            w._logger.exception(f"Failed to compare commits {sha1[:7]} and {sha2[:7]}")
            QMessageBox.critical(
                w, w.tr("Error"), w.tr("Failed to compare commits:\n{error}").format(error=e)
            )

    def on_view_file_diff_between_commits(self, path: str, sha1: str, sha2: str) -> None:
        """
        Handle request to view file diff between two commits.

        Args:
            path: File path
            sha1: First commit SHA
            sha2: Second commit SHA
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog

        try:
            content1 = w._git_wrapper.get_file_content_at_commit(Path(path), sha1)
            content2 = w._git_wrapper.get_file_content_at_commit(Path(path), sha2)

            dialog = UnifiedDiffDialog(
                left_content=content1 or "",
                right_content=content2 or "",
                left_label=w.tr("Commit {sha}").format(sha=sha1[:7]),
                right_label=w.tr("Commit {sha}").format(sha=sha2[:7]),
                file_path=path,
                parent=w,
            )
            dialog.exec()
        except Exception as e:
            w._logger.exception(f"Failed to view file diff: {path}")
            QMessageBox.critical(
                w, w.tr("Error"), w.tr("Failed to view file diff:\n{error}").format(error=e)
            )

    def on_compare_branches(self) -> None:
        """Handle compare branches action (from menu)."""
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.branch_compare_dialog import BranchCompareDialog

        dialog = BranchCompareDialog(w._git_wrapper, w)
        if dialog.exec() == dialog.DialogCode.Accepted:
            compare_branch = dialog.get_compare_branch()
            if compare_branch:
                w._merge_rebase_controller.on_merge_branch(compare_branch)

    # =========================================================================
    # Commit File Viewing
    # =========================================================================

    def on_view_commit_file(self, file_path: str, status: str, commit_sha: str) -> None:
        """
        Handle request to view a file at a specific commit.

        Args:
            file_path: Path to the file
            status: File status (A/M/D/R)
            commit_sha: The commit SHA
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.commit_details_dialog import CommitDetailsDialog
        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog

        # Determine parent widget
        sender = w.sender()
        parent_widget = sender if isinstance(sender, CommitDetailsDialog) else w

        try:
            parent_sha = w._git_wrapper.get_commit_parent_sha(commit_sha)

            if status == "A":
                left_content = ""
                left_label = w.tr("(none)")
            elif parent_sha:
                left_content = w._git_wrapper.get_file_content_at_commit(
                    Path(file_path), parent_sha
                )
                left_label = w.tr("Before ({sha})").format(sha=parent_sha[:7])
            else:
                left_content = ""
                left_label = w.tr("(initial commit)")

            if status == "D":
                right_content = ""
                right_label = w.tr("(deleted)")
            else:
                right_content = w._git_wrapper.get_file_content_at_commit(
                    Path(file_path), commit_sha
                )
                right_label = w.tr("After ({sha})").format(sha=commit_sha[:7])

            dialog = UnifiedDiffDialog(
                left_content=left_content,
                right_content=right_content,
                left_label=left_label,
                right_label=right_label,
                file_path=file_path,
                parent=parent_widget,
            )
            dialog.exec()

        except Exception as e:
            w._logger.exception(f"Failed to view file {file_path} at commit {commit_sha}")
            QMessageBox.critical(
                parent_widget, w.tr("Error"), w.tr("Failed to view file:\n{error}").format(error=e)
            )

    def on_compare_commit_file(self, file_path: str, status: str, commit_sha: str) -> None:
        """
        Handle request to compare a file version with another commit.

        Args:
            file_path: Path to the file
            status: File status (A/M/D/R)
            commit_sha: The current commit SHA
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.commit_details_dialog import CommitDetailsDialog
        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog
        from pygitmerge.ui.version_selector_dialog import VersionSelectorDialog

        sender = w.sender()
        parent_widget = sender if isinstance(sender, CommitDetailsDialog) else w

        selector = VersionSelectorDialog(
            git_wrapper=w._git_wrapper,
            file_path=Path(file_path),
            parent=parent_widget,
        )

        if selector.exec() != VersionSelectorDialog.DialogCode.Accepted:
            return

        version = selector.get_selected_version()
        if not version:
            return

        version_type, version_value = version
        compare_sha = version_value

        if version_type == "branch":
            try:
                branches = w._git_wrapper.list_branches(local=True, remote=True)
                branch = next((b for b in branches if b.name == version_value), None)
                if branch:
                    compare_sha = branch.commit.sha
                else:
                    w._logger.error(f"Branch not found: {version_value}")
                    return
            except Exception as e:
                w._logger.error(f"Failed to get SHA for branch: {version_value} - {e}")
                return

        try:
            left_content = w._git_wrapper.get_file_content_at_commit(Path(file_path), compare_sha)
            right_content = w._git_wrapper.get_file_content_at_commit(Path(file_path), commit_sha)

            if version_type == "branch":
                left_label = w.tr("Branch: {name}").format(name=version_value)
            else:
                left_label = w.tr("Commit: {sha}").format(sha=compare_sha[:7])
            right_label = w.tr("Commit: {sha}").format(sha=commit_sha[:7])

            dialog = UnifiedDiffDialog(
                left_content=left_content,
                right_content=right_content,
                left_label=left_label,
                right_label=right_label,
                file_path=file_path,
                parent=parent_widget,
            )
            dialog.exec()

        except Exception as e:
            w._logger.exception(f"Failed to compare file {file_path}")
            QMessageBox.critical(
                parent_widget,
                w.tr("Error"),
                w.tr("Failed to compare file:\n{error}").format(error=e),
            )

    # =========================================================================
    # Working Directory Comparisons
    # =========================================================================

    def on_view_file_comparison(self, file_path: Path, status: str) -> None:
        """
        Handle request to view a file comparison for working directory changes.

        Args:
            file_path: Path to the file
            status: File status (M/A/D/R)
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog

        try:
            if status == "A":
                left_content = ""
                left_label = w.tr("(not in HEAD)")
            else:
                left_content = w._git_wrapper.get_file_content_at_head(file_path)
                left_label = "HEAD"

            if status == "D":
                right_content = ""
                right_label = w.tr("(deleted)")
            else:
                right_content = w._git_wrapper.get_file_content_working(file_path)
                right_label = w.tr("Working Directory")

            dialog = UnifiedDiffDialog(
                left_content=left_content,
                right_content=right_content,
                left_label=left_label,
                right_label=right_label,
                file_path=str(file_path),
                parent=w,
            )
            dialog.exec()

        except Exception as e:
            w._logger.exception(f"Failed to view file comparison for {file_path}")
            QMessageBox.critical(
                w, w.tr("Error"), w.tr("Failed to view file comparison:\n{error}").format(error=e)
            )

    def on_compare_file(self, file_path: Path, left_ref: str, right_ref: str) -> None:
        """
        Handle file comparison request from Changes view.

        Args:
            file_path: Path to file to compare
            left_ref: Left side reference ("HEAD", "STAGED", "WORKDIR")
            right_ref: Right side reference ("HEAD", "STAGED", "WORKDIR")
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog

        try:
            left_content, left_label = self._get_file_content_by_ref(file_path, left_ref)
            right_content, right_label = self._get_file_content_by_ref(file_path, right_ref)

            dialog = UnifiedDiffDialog(
                left_content=left_content,
                right_content=right_content,
                left_label=left_label,
                right_label=right_label,
                file_path=str(file_path),
                parent=w,
            )
            dialog.exec()

        except FileNotFoundError as e:
            QMessageBox.warning(
                w,
                w.tr("File Not Found"),
                w.tr("Could not find file in the specified version:\n{error}").format(error=e),
            )
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Comparison Error"),
                w.tr("Failed to compare file:\n{error}").format(error=e),
            )

    def _get_file_content_by_ref(self, file_path: Path, ref: str) -> tuple[str, str]:
        """Get file content and label for a reference."""
        w = self._window
        if ref == "HEAD":
            return w._git_wrapper.get_file_content_at_head(file_path), "HEAD"
        elif ref == "STAGED":
            return w._git_wrapper.get_file_content_staged(file_path), w.tr("Staged")
        else:  # WORKDIR
            return w._git_wrapper.get_file_content_working(file_path), w.tr("Working Directory")

    def on_compare_file_with_head(self, file_path: Path) -> None:
        """Handle compare file with HEAD request from Files view."""
        self.on_compare_file(file_path, "HEAD", "WORKDIR")

    def on_view_file_history(self, file_path: Path) -> None:
        """
        Handle view file history request from Files view.

        Args:
            file_path: Path to file to view history for
        """
        w = self._window
        if not w._git_wrapper:
            return

        try:
            from pygitmerge.ui.file_history_dialog import FileHistoryDialog

            repo_path = Path(w._git_wrapper.repo_path)

            if file_path.is_absolute():
                relative_path = file_path.relative_to(repo_path)
            else:
                relative_path = file_path

            dialog = FileHistoryDialog(
                file_path=relative_path,
                git_wrapper=w._git_wrapper,
                parent=w,
            )
            dialog.file_restored.connect(w._on_files_refreshed)
            dialog.exec()

        except Exception as e:
            logger.error(f"Failed to open file history dialog: {e}")
            QMessageBox.critical(
                w, w.tr("Error"), w.tr("Failed to open file history:\n\n{error}").format(error=e)
            )

    def on_compare_file_with_version(self, file_path: Path) -> None:
        """
        Handle compare file with branch/commit request from Files view.

        Args:
            file_path: Path to file to compare
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog
        from pygitmerge.ui.version_selector_dialog import VersionSelectorDialog

        selector = VersionSelectorDialog(w._git_wrapper, file_path, w)
        if selector.exec() != VersionSelectorDialog.DialogCode.Accepted:
            return

        version = selector.get_selected_version()
        if not version:
            return

        version_type, version_value = version

        try:
            if version_type == "branch":
                left_content = w._git_wrapper.get_file_content_at_branch(file_path, version_value)
                left_label = w.tr("Branch: {name}").format(name=version_value)
            else:
                left_content = w._git_wrapper.get_file_content_at_commit(file_path, version_value)
                left_label = w.tr("Commit: {sha}").format(sha=version_value[:8])

            right_content = w._git_wrapper.get_file_content_working(file_path)
            right_label = w.tr("Working Directory")

            dialog = UnifiedDiffDialog(
                left_content=left_content,
                right_content=right_content,
                left_label=left_label,
                right_label=right_label,
                file_path=str(file_path),
                parent=w,
            )
            dialog.exec()

        except FileNotFoundError as e:
            QMessageBox.warning(
                w,
                w.tr("File Not Found"),
                w.tr("Could not find file in the specified version:\n{error}").format(error=e),
            )
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Comparison Error"),
                w.tr("Failed to compare file:\n{error}").format(error=e),
            )

    # =========================================================================
    # Tools Menu - Compare/Merge Files
    # =========================================================================

    def on_compare_files(self) -> None:
        """Handle Compare Files action from Tools menu."""
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.file_compare_dialog import FileCompareDialog

        dialog = FileCompareDialog(w._git_wrapper, parent=w)
        if dialog.exec():
            left_path, right_path = dialog.get_file_paths()
            options = dialog.get_comparison_options()
            self._show_file_comparison(left_path, right_path, options)

    def on_compare_two_files(self, left_path: Path, right_path: Path) -> None:
        """
        Handle Compare Two Files action when 2 files are selected.

        Args:
            left_path: Left file path
            right_path: Right file path
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.file_compare_dialog import FileCompareDialog

        dialog = FileCompareDialog(
            w._git_wrapper, left_file=left_path, right_file=right_path, parent=w
        )
        if dialog.exec():
            left_path, right_path = dialog.get_file_paths()
            options = dialog.get_comparison_options()
            self._show_file_comparison(left_path, right_path, options)

    def on_compare_with_file(self, file_path: Path) -> None:
        """
        Handle Compare with Another File action from context menu.

        Args:
            file_path: Pre-filled left file path from context menu
        """
        w = self._window
        if not w._git_wrapper:
            return

        from pygitmerge.ui.file_compare_dialog import FileCompareDialog

        dialog = FileCompareDialog(w._git_wrapper, left_file=file_path, parent=w)
        if dialog.exec():
            left_path, right_path = dialog.get_file_paths()
            options = dialog.get_comparison_options()
            self._show_file_comparison(left_path, right_path, options)

    def _show_file_comparison(self, left_path: Path, right_path: Path, options: dict) -> None:
        """
        Show file comparison with preprocessing options.

        Args:
            left_path: Left file path
            right_path: Right file path
            options: Comparison options dict
        """
        w = self._window

        try:
            with open(left_path, encoding="utf-8") as f:
                left_content = f.read()
        except Exception as e:
            QMessageBox.warning(
                w,
                w.tr("Error Reading File"),
                w.tr("Could not read {path}:\n{error}").format(path=left_path, error=e),
            )
            return

        try:
            with open(right_path, encoding="utf-8") as f:
                right_content = f.read()
        except Exception as e:
            QMessageBox.warning(
                w,
                w.tr("Error Reading File"),
                w.tr("Could not read {path}:\n{error}").format(path=right_path, error=e),
            )
            return

        # Apply preprocessing if needed
        if any(
            [
                options.get("ignore_whitespace"),
                options.get("ignore_case"),
                options.get("ignore_comments"),
            ]
        ):
            from pygitmerge.core.diff_preprocessing import (
                detect_language_from_filename,
                preprocess_for_diff,
            )

            language = None
            if options.get("ignore_comments"):
                language = detect_language_from_filename(str(right_path))
                if not language and options.get("syntax_mode") != "Auto-detect":
                    language = options.get("syntax_mode", "").lower()

            left_content = preprocess_for_diff(
                left_content,
                ignore_whitespace=options.get("ignore_whitespace", False),
                ignore_case=options.get("ignore_case", False),
                ignore_comments=options.get("ignore_comments", False),
                language=language,
            )
            right_content = preprocess_for_diff(
                right_content,
                ignore_whitespace=options.get("ignore_whitespace", False),
                ignore_case=options.get("ignore_case", False),
                ignore_comments=options.get("ignore_comments", False),
                language=language,
            )

        from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog

        dialog = UnifiedDiffDialog(
            left_content=left_content,
            right_content=right_content,
            left_label=str(left_path.name),
            right_label=str(right_path.name),
            file_path=str(right_path),
            parent=w,
        )
        dialog.exec()

    def on_compare_directories(self) -> None:
        """Handle Compare Directories action."""
        w = self._window
        from pygitmerge.ui.directory_compare_dialog import DirectoryCompareDialog

        dialog = DirectoryCompareDialog(w._git_wrapper, parent=w)
        dialog.exec()

    # =========================================================================
    # File Merge Operations
    # =========================================================================

    def on_merge_files(self) -> None:
        """Handle Merge Files action from Tools menu."""
        w = self._window
        from pygitmerge.ui.file_merge_dialog import FileMergeDialog

        file_dialog = FileMergeDialog(w._git_wrapper, parent=w)
        if file_dialog.exec() != QDialog.DialogCode.Accepted:
            return

        left_path, right_path, base_path = file_dialog.get_file_paths()
        self._open_merge_editor(left_path, right_path, base_path)

    def on_merge_with_file(self, file_path: Path) -> None:
        """
        Handle Merge with Another File action from context menu.

        Args:
            file_path: Pre-filled left file path from context menu
        """
        w = self._window
        from pygitmerge.ui.file_merge_dialog import FileMergeDialog

        file_dialog = FileMergeDialog(w._git_wrapper, left_file=file_path, parent=w)
        if file_dialog.exec() != QDialog.DialogCode.Accepted:
            return

        left_path, right_path, base_path = file_dialog.get_file_paths()
        self._open_merge_editor(left_path, right_path, base_path)

    def on_merge_two_files(self, left_path: Path, right_path: Path) -> None:
        """
        Handle Merge Two Files action when 2 files are selected.

        Args:
            left_path: Left file path
            right_path: Right file path
        """
        w = self._window
        # Resolve to absolute paths
        if not left_path.is_absolute() and w._git_wrapper:
            left_path = Path(w._git_wrapper.repo_path) / left_path
        if not right_path.is_absolute() and w._git_wrapper:
            right_path = Path(w._git_wrapper.repo_path) / right_path

        self._open_merge_editor(left_path, right_path, None)

    def _open_merge_editor(self, left_path: Path, right_path: Path, base_path: Path | None) -> None:
        """
        Open merge editor with given files and handle result.

        Args:
            left_path: Left file path
            right_path: Right file path
            base_path: Optional base file path for 3-way merge
        """
        w = self._window
        from pygitmerge.ui.merge_editor import MergeEditorDialog
        from pygitmerge.ui.merge_result_dialog import MergeResultDialog

        merge_editor = MergeEditorDialog(parent=w)
        try:
            merge_editor.load_from_files(
                left_path=str(left_path),
                right_path=str(right_path),
                base_path=str(base_path) if base_path else None,
            )
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Load Error"),
                w.tr("Failed to load files for merging:\n\n{error}").format(error=e),
            )
            return

        if merge_editor.exec() != QDialog.DialogCode.Accepted:
            return

        result_content = merge_editor.get_result_text()

        result_dialog = MergeResultDialog(
            result_content=result_content,
            left_path=left_path,
            right_path=right_path,
            parent=w,
        )
        result_dialog.exec()
