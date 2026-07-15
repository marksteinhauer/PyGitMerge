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
File operations controller.

Handles file staging, unstaging, discarding, stashing, and deletion.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtWidgets import QMessageBox

from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.protocols import MainWindowProtocol


class FileOperationsController:
    """
    Controller for file operations.

    Handles:
    - Stage/unstage all files
    - Stash single file
    - Discard changes (single and bulk)
    - Delete file
    - Open file in editor
    - File/folder creation and save events
    """

    def __init__(self, window: MainWindowProtocol):
        """
        Initialize the controller.

        Args:
            window: Object implementing MainWindowProtocol
        """
        self._window = window

    def on_stage_all(self) -> None:
        """Handle stage all action."""
        w = self._window
        if w._git_wrapper:
            w._changes_controller.on_stage_all()

    def on_unstage_all(self) -> None:
        """Handle unstage all action."""
        w = self._window
        if w._git_wrapper:
            w._changes_controller.on_unstage_all()

    def on_stash_file(self, file_path: Path) -> None:
        """
        Handle stash file request from Files or Changes view.

        Args:
            file_path: Path to file to stash
        """
        w = self._window
        if not w._git_wrapper:
            return

        import subprocess

        from PyQt6.QtWidgets import QInputDialog

        # Ask for stash message
        message, ok = QInputDialog.getText(
            w,
            w.tr("Stash File"),
            w.tr("Enter a message for stashing '{name}':").format(name=file_path.name),
            text=f"WIP: {file_path.name}",
        )

        if not ok:
            return

        try:
            # Use git stash push with specific file path
            cmd = [
                "git",
                "stash",
                "push",
                "-m",
                message or f"Stash: {file_path.name}",
                "--",
                str(file_path),
            ]

            result = subprocess.run(
                cmd,
                cwd=str(w._git_wrapper.repo_path),
                capture_output=True,
                text=True,
                **get_subprocess_kwargs(),
            )

            if result.returncode != 0:
                if (
                    "No local changes to save" in result.stderr
                    or "No local changes to save" in result.stdout
                ):
                    QMessageBox.information(
                        w,
                        w.tr("Nothing to Stash"),
                        w.tr("No changes to stash for '{name}'.").format(name=file_path.name),
                    )
                    return
                raise Exception(result.stderr or result.stdout)

            # Refresh views
            w._changes_view.refresh()
            w._files_view.refresh()
            stash_msg = message or f"Stash: {file_path.name}"
            QMessageBox.information(
                w,
                w.tr("Stash Created"),
                w.tr("Changes to '{name}' have been stashed.\n\nMessage: {message}").format(
                    name=file_path.name, message=stash_msg
                ),
            )

        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Stash Failed"),
                w.tr("Failed to stash file:\n{error}").format(error=e),
            )

    def on_open_in_editor(self, file_path: Path | str) -> None:
        """
        Open file in default external editor.

        Args:
            file_path: Path to the file (can be str or Path object)
        """
        import platform
        import subprocess

        w = self._window
        if not w._git_wrapper:
            return

        # Convert to Path if string
        if isinstance(file_path, str):
            file_path = Path(file_path)

        # Get absolute path
        abs_path = w._git_wrapper.repo_path / file_path

        if not abs_path.exists():
            QMessageBox.warning(
                w,
                w.tr("File Not Found"),
                w.tr("The file '{path}' does not exist in the working directory.").format(
                    path=file_path
                ),
            )
            return

        try:
            system = platform.system()
            if system == "Linux":
                subprocess.Popen(["xdg-open", str(abs_path)])
            elif system == "Darwin":  # macOS
                subprocess.Popen(["open", str(abs_path)])
            elif system == "Windows":
                subprocess.Popen(["start", "", str(abs_path)], shell=True)
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Open in Editor Failed"),
                w.tr("Failed to open file in editor:\n{error}").format(error=e),
            )

    def on_file_or_folder_created(self, path: Path) -> None:
        """
        Handle file or folder creation from Files view.

        Refreshes the Changes view to show the new untracked file/folder.

        Args:
            path: Path to the created file or folder (relative to repo root)
        """
        w = self._window
        # Refresh Changes view to show new untracked files
        w._changes_view.refresh()

    def on_file_saved(self, path: Path) -> None:
        """
        Handle file save from Files view.

        Refreshes both Files and Changes views to update file status and detect
        any conflict markers that may have been added/removed.

        Args:
            path: Path to the saved file (relative to repo root)
        """
        w = self._window
        # Refresh Files view to update [M] status indicator in tree
        w._files_view.refresh()
        # Refresh Changes view to update status and detect conflict markers
        w._changes_view.refresh()

    def on_discard_changes(self, file_change) -> None:
        """
        Discard changes to a specific file, restoring it to HEAD or deleting if untracked.

        Args:
            file_change: FileChange object or Path (legacy) to discard
        """
        from pygitmerge.models.changes import FileChange, FileStatus

        w = self._window
        if not w._git_wrapper:
            return

        # Handle both FileChange and Path (legacy) inputs
        if isinstance(file_change, FileChange):
            file_path = file_change.path
            is_untracked = file_change.status == FileStatus.UNTRACKED
        else:
            # Legacy: assume it's a Path for a modified file
            file_path = file_change
            is_untracked = False

        # Confirm with user (type-aware message)
        if is_untracked:
            msg = w.tr(
                "Are you sure you want to delete the untracked file '{name}'?\n\n"
                "This action cannot be undone."
            ).format(name=file_path.name)
        else:
            msg = w.tr(
                "Are you sure you want to discard all changes to '{name}'?\n\n"
                "This action cannot be undone."
            ).format(name=file_path.name)

        reply = QMessageBox.question(
            w,
            w.tr("Discard Changes"),
            msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            if is_untracked:
                w._git_wrapper.delete_untracked_file(file_path)
            else:
                w._git_wrapper.discard_changes(file_path)
            # Refresh both Files and Changes views
            w._files_view.refresh()
            w._changes_view.refresh()

        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Discard Changes Failed"),
                w.tr("Failed to discard changes:\n{error}").format(error=e),
            )

    def on_discard_changes_bulk(self, file_changes: list) -> None:
        """
        Discard changes to multiple files without per-file confirmation.

        Used when user has already confirmed via dialog with
        "Discard all without further confirmation" checkbox.

        Args:
            file_changes: List of FileChange objects or Paths (legacy)
        """
        from pygitmerge.models.changes import FileChange, FileStatus

        w = self._window
        if not w._git_wrapper or not file_changes:
            return

        failed_files = []
        success_count = 0

        # Discard all files without individual confirmation
        for item in file_changes:
            # Handle both FileChange and Path (legacy) inputs
            if isinstance(item, FileChange):
                file_path = item.path
                is_untracked = item.status == FileStatus.UNTRACKED
            else:
                # Legacy: assume it's a Path for a modified file
                file_path = item
                is_untracked = False

            try:
                if is_untracked:
                    w._git_wrapper.delete_untracked_file(file_path)
                else:
                    w._git_wrapper.discard_changes(file_path)
                success_count += 1
            except Exception as e:
                failed_files.append((file_path, str(e)))

        # Refresh both Files and Changes views
        w._files_view.refresh()
        w._changes_view.refresh()

        # Show error dialog only if there were failures
        if failed_files:
            error_list = "\n".join([f"  • {p.name}: {e}" for p, e in failed_files[:5]])
            if len(failed_files) > 5:
                error_list += w.tr("\n  ... and {count} more errors").format(
                    count=len(failed_files) - 5
                )

            QMessageBox.warning(
                w,
                w.tr("Discard Completed with Errors"),
                w.tr(
                    "Successfully discarded {success} of {total} file(s).\n\n"
                    "Failed files:\n{errors}"
                ).format(success=success_count, total=len(file_changes), errors=error_list),
            )

    def on_delete_file(self, file_path: Path) -> None:
        """
        Delete a file from the working directory.

        Args:
            file_path: Path to the file to delete (relative to repo root)
        """
        w = self._window
        if not w._git_wrapper:
            return

        abs_path = w._git_wrapper.repo_path / file_path

        # Confirm with user
        reply = QMessageBox.question(
            w,
            w.tr("Delete File"),
            w.tr(
                "Are you sure you want to delete '{path}'?\n\nThis action cannot be undone."
            ).format(path=file_path),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            # Delete the file from filesystem
            if abs_path.exists():
                abs_path.unlink()
            else:
                QMessageBox.warning(
                    w,
                    w.tr("File Not Found"),
                    w.tr("The file '{path}' does not exist.").format(path=file_path),
                )
                return

            # Refresh both Files and Changes views
            w._files_view.refresh()
            w._changes_view.refresh()

            QMessageBox.information(
                w,
                w.tr("File Deleted"),
                w.tr("'{name}' has been deleted.").format(name=file_path.name),
            )

        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Delete Failed"),
                w.tr("Failed to delete file:\n{error}").format(error=e),
            )

    def on_rename_file(self, file_path: Path) -> None:
        """
        Rename a file in the working directory.

        Args:
            file_path: Path to the file to rename (relative to repo root)
        """
        from PyQt6.QtWidgets import QInputDialog

        w = self._window
        if not w._git_wrapper:
            return

        abs_path = w._git_wrapper.repo_path / file_path

        if not abs_path.exists():
            QMessageBox.warning(
                w,
                w.tr("File Not Found"),
                w.tr("The file '{path}' does not exist.").format(path=file_path),
            )
            return

        # Ask for new name
        new_name, ok = QInputDialog.getText(
            w,
            w.tr("Rename File"),
            w.tr("Enter new name for '{name}':").format(name=file_path.name),
            text=file_path.name,
        )

        if not ok or not new_name or new_name == file_path.name:
            return

        # Validate new name
        if "/" in new_name or "\\" in new_name:
            QMessageBox.warning(
                w,
                w.tr("Invalid Name"),
                w.tr("File name cannot contain path separators."),
            )
            return

        new_path = abs_path.parent / new_name

        if new_path.exists():
            QMessageBox.warning(
                w,
                w.tr("File Exists"),
                w.tr("A file named '{name}' already exists.").format(name=new_name),
            )
            return

        try:
            abs_path.rename(new_path)

            # Refresh both Files and Changes views
            w._files_view.refresh()
            w._changes_view.refresh()

        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Rename Failed"),
                w.tr("Failed to rename file:\n{error}").format(error=e),
            )

    def on_reveal_in_file_manager(self, file_path: Path) -> None:
        """
        Open the containing folder in the system file manager.

        Args:
            file_path: Path to the file (relative to repo root)
        """
        import platform
        import subprocess

        w = self._window
        if not w._git_wrapper:
            return

        abs_path = w._git_wrapper.repo_path / file_path
        folder_path = abs_path.parent if abs_path.is_file() else abs_path

        if not folder_path.exists():
            QMessageBox.warning(
                w,
                w.tr("Folder Not Found"),
                w.tr("The folder '{path}' does not exist.").format(path=folder_path),
            )
            return

        try:
            system = platform.system()
            if system == "Linux":
                # Try to select the file if possible (works with some file managers)
                if abs_path.is_file():
                    # Try dbus method first (works with Nautilus, Dolphin, etc.)
                    try:
                        subprocess.Popen(
                            [
                                "dbus-send",
                                "--session",
                                "--print-reply",
                                "--dest=org.freedesktop.FileManager1",
                                "/org/freedesktop/FileManager1",
                                "org.freedesktop.FileManager1.ShowItems",
                                f"array:string:file://{abs_path}",
                                "string:",
                            ],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                        )
                    except Exception:
                        # Fallback to just opening the folder
                        subprocess.Popen(["xdg-open", str(folder_path)])
                else:
                    subprocess.Popen(["xdg-open", str(folder_path)])
            elif system == "Darwin":  # macOS
                if abs_path.is_file():
                    subprocess.Popen(["open", "-R", str(abs_path)])
                else:
                    subprocess.Popen(["open", str(folder_path)])
            elif system == "Windows":
                if abs_path.is_file():
                    subprocess.Popen(["explorer", "/select,", str(abs_path)])
                else:
                    subprocess.Popen(["explorer", str(folder_path)])
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Open Failed"),
                w.tr("Failed to open file manager:\n{error}").format(error=e),
            )

    # --- Drag & Drop file import ---

    def on_files_dropped(self, source_paths: list, target_dir) -> None:
        """Handle files dropped from OS file manager into the file tree.

        Orchestrates: enumerate → confirm dialog → copy → refresh.
        """
        w = self._window
        if not w._git_wrapper:
            return

        repo_root = w._git_wrapper.repo_path
        target_dir = Path(target_dir) if not isinstance(target_dir, Path) else target_dir
        paths = [Path(p) if not isinstance(p, Path) else p for p in source_paths]

        entries = self._enumerate_import_entries(paths, target_dir, repo_root)
        if entries is None:
            return

        files_to_copy = self._show_import_dialog(entries, target_dir)
        if not files_to_copy:
            return

        success, failures = self._execute_import(files_to_copy, repo_root)
        self._refresh_after_import()
        self._show_import_result(success, len(files_to_copy), failures, target_dir)

    def _enumerate_import_entries(
        self, paths: list, target_dir: Path, repo_root: Path
    ) -> list | None:
        """Enumerate files for import, showing error on failure."""
        from pygitmerge.core.file_import import enumerate_import_files

        w = self._window
        try:
            entries = enumerate_import_files(paths, target_dir, repo_root)
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Import Failed"),
                w.tr("Failed to scan files for import:\n{error}").format(error=e),
            )
            return None

        if not entries:
            QMessageBox.information(w, w.tr("Nothing to Import"), w.tr("No files found to import."))
            return None

        return entries

    def _show_import_dialog(self, entries: list, target_dir: Path) -> list:
        """Show import confirmation dialog. Returns files to copy or empty list."""
        from pygitmerge.ui.drop_import_dialog import (
            ConflictResolution,
            DropImportConfirmationDialog,
        )

        dialog = DropImportConfirmationDialog(
            files=entries, target_dir=target_dir, parent=self._window
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return []
        if dialog.resolution == ConflictResolution.CANCELLED:
            return []
        return dialog.get_files_to_copy()

    def _execute_import(self, files_to_copy: list, repo_root: Path) -> tuple[int, list]:
        """Execute the file copy operation."""
        from pygitmerge.core.file_import import copy_import_files

        w = self._window
        try:
            return copy_import_files(files=files_to_copy, repo_root=repo_root)
        except Exception as e:
            QMessageBox.critical(
                w,
                w.tr("Import Failed"),
                w.tr("Failed to import files:\n{error}").format(error=e),
            )
            return 0, []

    def _refresh_after_import(self) -> None:
        """Refresh file tree and changes view after import."""
        w = self._window
        w._files_view.refresh()
        w._changes_view.refresh()

    def _show_import_result(
        self, success: int, total: int, failures: list, target_dir: Path
    ) -> None:
        """Show import result message to the user."""
        w = self._window
        target_text = str(target_dir) if str(target_dir) != "." else w.tr("repository root")

        if failures:
            error_lines = "\n".join(f"  - {p}: {e}" for p, e in failures[:10])
            if len(failures) > 10:
                error_lines += w.tr("\n  ... and {count} more errors").format(
                    count=len(failures) - 10
                )
            QMessageBox.warning(
                w,
                w.tr("Import Completed with Errors"),
                w.tr("Imported {success} of {total} file(s).\n\nFailed files:\n{errors}").format(
                    success=success, total=total, errors=error_lines
                ),
            )
        else:
            QMessageBox.information(
                w,
                w.tr("Import Complete"),
                w.tr("Successfully imported {count} file(s) into '{target}'.").format(
                    count=success, target=target_text
                ),
            )
