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
Conflict Resolution Dialog.

Opens the Merge Editor for conflict resolution.
"""

from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QMessageBox,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.merge_editor import MergeEditorDialog


class ConflictResolutionDialog(BaseDialog):
    """
    Dialog for resolving merge conflicts using the Merge Editor.

    Signals:
        conflict_resolved: Emitted when conflict is successfully resolved
    """

    conflict_resolved = pyqtSignal(Path)

    def __init__(
        self,
        git_wrapper: GitWrapper,
        file_path: Path,
        parent=None,
    ):
        self._git_wrapper = git_wrapper
        self._file_path = file_path
        self._merge_result = None

        super().__init__(parent, file=str(file_path))

        # Don't show this dialog - it's just a wrapper
        self.setWindowFlags(Qt.WindowType.Widget)

    def exec(self):
        """Override exec to open the merge editor."""
        # Open merge editor when exec() is called (after signals are connected)
        self._open_merge_editor()
        return self._merge_result or QDialog.DialogCode.Rejected

    def _open_merge_editor(self):
        """Open the Merge Editor."""
        try:
            # Get absolute file path
            abs_path = self._git_wrapper._repo_path / self._file_path

            if not abs_path.exists():
                QMessageBox.critical(
                    self.parent(),
                    self.tr("File Not Found"),
                    self.tr("Could not find file:\n{path}").format(path=abs_path),
                )
                self._merge_result = QDialog.DialogCode.Rejected
                return

            # Open Merge Editor
            dialog = MergeEditorDialog(self.parent())

            # Get incoming branch name from MERGE_HEAD
            incoming_branch = self._get_merge_branch_name()

            # Load conflict file - parses markers, sets branch names, and applies syntax highlighting.
            # Capture the original EOL style + trailing-newline state from the raw
            # bytes so the save can restore them instead of rewriting the whole
            # file to LF and dropping the final newline (BUG-M6).
            from pygitmerge.utils.text_io import detect_eol, has_final_newline

            _raw = abs_path.read_bytes()
            self._original_eol = detect_eol(_raw)
            self._original_final_newline = has_final_newline(_raw)
            content = _raw.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")

            # Try to get base version from Git for 4-way merge view
            base_content = ""
            try:
                conflict_content = self._git_wrapper.get_conflict_content(self._file_path)
                if conflict_content and conflict_content.base_content:
                    base_content = conflict_content.base_content
                    import logging

                    logging.getLogger(__name__).info(f"Got base content: {len(base_content)} chars")
                else:
                    import logging

                    logging.getLogger(__name__).info(
                        f"No base content available (conflict_content={conflict_content is not None})"
                    )
            except Exception as e:
                # Base version may not be available (e.g., file added in both branches)
                import logging

                logging.getLogger(__name__).warning(f"Could not get base content: {e}")

            dialog.load_conflict_file(
                content,
                incoming_name=incoming_branch,
                file_path=str(abs_path),
                base_content=base_content,
            )

            result = dialog.exec()

            if result == QDialog.DialogCode.Accepted:
                # Save the merged content, restoring the file's original EOL
                # style and trailing-newline state (BUG-M6).
                from pygitmerge.utils.text_io import encode_preserving_eol

                merged_content = dialog.get_result_text()
                abs_path.write_bytes(
                    encode_preserving_eol(
                        merged_content,
                        getattr(self, "_original_eol", "\n"),
                        getattr(self, "_original_final_newline", True),
                    )
                )

                # Stage the resolved file if the checkbox is checked
                staged = dialog.should_stage_after_save()
                if staged:
                    self._git_wrapper.stage_resolved_file(self._file_path)

                # Show reminder about completing the merge
                if staged:
                    QMessageBox.information(
                        self.parent(),
                        self.tr("Conflict Resolved"),
                        self.tr(
                            "Conflict resolved!\n\n"
                            "Don't forget to complete the merge with a commit."
                        ),
                    )
                else:
                    QMessageBox.information(
                        self.parent(),
                        self.tr("Conflict Resolved"),
                        self.tr(
                            "Conflict resolved!\n\n"
                            "Don't forget to stage the file and complete the merge with a commit."
                        ),
                    )

                self.conflict_resolved.emit(self._file_path)
                self._merge_result = QDialog.DialogCode.Accepted
            else:
                self._merge_result = QDialog.DialogCode.Rejected

        except Exception as e:
            QMessageBox.critical(
                self.parent(),
                self.tr("Error"),
                self.tr("Failed to open merge editor:\n\n{error}").format(error=e),
            )
            self._merge_result = QDialog.DialogCode.Rejected

    def _get_merge_branch_name(self) -> str:
        """Get the name of the branch being merged in."""
        try:
            git_dir = self._git_wrapper._repo_path / ".git"

            # Check MERGE_MSG for branch name
            merge_msg_file = git_dir / "MERGE_MSG"
            if merge_msg_file.exists():
                msg = merge_msg_file.read_text(encoding="utf-8")
                # Parse "Merge branch 'feature-branch'" or similar
                if "Merge branch '" in msg:
                    start = msg.index("Merge branch '") + len("Merge branch '")
                    end = msg.index("'", start)
                    return msg[start:end]
                # Parse "Merge remote-tracking branch 'origin/branch'"
                if "Merge remote-tracking branch '" in msg:
                    start = msg.index("Merge remote-tracking branch '") + len(
                        "Merge remote-tracking branch '"
                    )
                    end = msg.index("'", start)
                    return msg[start:end]

        except Exception:
            pass

        return ""

    def get_merged_content(self) -> str:
        """Get the current merged content (for compatibility)."""
        return ""
