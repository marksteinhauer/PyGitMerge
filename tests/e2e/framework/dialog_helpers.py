"""
Dialog Helpers for E2E Tests.

Provides helper classes for interacting with specific PyGitMerge dialogs
during E2E testing.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTextEdit,
)

from .e2e_logger import get_logger

if TYPE_CHECKING:
    pass


class DialogHelperBase:
    """Base class for dialog helpers."""

    def __init__(self, dialog: QDialog | None):
        self._dialog = dialog

    def is_visible(self) -> bool:
        """Check if the dialog is visible."""
        return self._dialog is not None and self._dialog.isVisible()

    def _find_button(self, text: str) -> QPushButton | None:
        """Find a button by text."""
        if not self._dialog:
            return None
        for btn in self._dialog.findChildren(QPushButton):
            if text.lower() in btn.text().lower():
                return btn
        return None

    def _click_button(self, text: str) -> bool:
        """Click a button by text."""
        btn = self._find_button(text)
        if btn and btn.isEnabled():
            btn.click()
            QApplication.processEvents()
            return True
        return False

    def _log_dialog_action(self, action: str, params: dict | None = None):
        """Log a dialog action."""
        logger = get_logger()
        if logger:
            logger.dialog_input(action, str(params) if params else "")


class MergeDialogHelper(DialogHelperBase):
    """Helper for the Merge Dialog."""

    def select_branch(self, branch_name: str) -> bool:
        """Select a branch in the combo box."""
        if not self._dialog:
            return False

        combo = self._dialog.findChild(QComboBox)
        if combo:
            index = combo.findText(branch_name, Qt.MatchFlag.MatchContains)
            if index >= 0:
                combo.setCurrentIndex(index)
                self._log_dialog_action("select_branch", {"branch": branch_name})
                QApplication.processEvents()
                return True
        return False

    def click_merge(self) -> bool:
        """Click the Merge button."""
        return self._click_button("Merge")

    def click_cancel(self) -> bool:
        """Click the Cancel button."""
        return self._click_button("Cancel") or self._click_button("Abbrechen")


class StashDialogHelper(DialogHelperBase):
    """Helper for the Stash Dialog."""

    def enter_message(self, message: str) -> bool:
        """Enter a stash message."""
        if not self._dialog:
            return False

        # Find the message line edit (first QLineEdit in the dialog)
        line_edit = self._dialog.findChild(QLineEdit)
        if line_edit:
            line_edit.setText(message)
            self._log_dialog_action("enter_message", {"message": message})
            QApplication.processEvents()
            return True
        return False

    def set_include_untracked(self, include: bool) -> bool:
        """Set the include untracked checkbox."""
        if not self._dialog:
            return False

        checkbox = self._dialog.findChild(QCheckBox)
        if checkbox and "untracked" in checkbox.text().lower():
            checkbox.setChecked(include)
            QApplication.processEvents()
            return True
        return False

    def select_stash(self, index: int) -> bool:
        """Select a stash by index."""
        if not self._dialog:
            return False

        list_widget = self._dialog.findChild(QListWidget)
        if list_widget and list_widget.count() > index:
            list_widget.setCurrentRow(index)
            self._log_dialog_action("select_stash", {"index": index})
            QApplication.processEvents()
            return True
        return False

    def click_stash(self) -> bool:
        """Click the Stash button (create new stash)."""
        return self._click_button("Stash")

    def click_apply(self) -> bool:
        """Click the Apply button."""
        return self._click_button("Apply")

    def click_pop(self) -> bool:
        """Click the Pop button."""
        return self._click_button("Pop")

    def click_drop(self) -> bool:
        """Click the Drop button."""
        return self._click_button("Drop")

    def click_close(self) -> bool:
        """Click the Close button."""
        return self._click_button("Close") or self._click_button("Schließen")


class RebaseDialogHelper(DialogHelperBase):
    """Helper for the Rebase Dialog."""

    def select_onto_branch(self, branch_name: str) -> bool:
        """Select the branch to rebase onto."""
        if not self._dialog:
            return False

        combo = self._dialog.findChild(QComboBox)
        if combo:
            index = combo.findText(branch_name, Qt.MatchFlag.MatchContains)
            if index >= 0:
                combo.setCurrentIndex(index)
                self._log_dialog_action("select_onto_branch", {"branch": branch_name})
                QApplication.processEvents()
                return True
        return False

    def click_start_rebase(self) -> bool:
        """Click the Start Rebase button."""
        return self._click_button("Rebase") or self._click_button("Start")

    def click_cancel(self) -> bool:
        """Click the Cancel button."""
        return self._click_button("Cancel") or self._click_button("Abbrechen")


class MergeEditorHelper(DialogHelperBase):
    """
    Helper for the 3-Panel Merge Editor.

    The Merge Editor has:
    - Left panel: Incoming version (read-only)
    - Middle panel: Result (editable)
    - Right panel: Current version (read-only)
    - Toolbar with navigation and accept buttons
    """

    def get_conflict_count(self) -> int:
        """Get the number of conflicts."""
        if not self._dialog:
            return 0

        # Parse the conflict label text "Conflict X of Y"
        if hasattr(self._dialog, "conflict_label"):
            text = self._dialog.conflict_label.text()
            if "of" in text:
                try:
                    parts = text.split("of")
                    return int(parts[1].strip())
                except (ValueError, IndexError):
                    pass
        return 0

    def next_conflict(self) -> bool:
        """Navigate to the next conflict."""
        return self._click_button("Next")

    def prev_conflict(self) -> bool:
        """Navigate to the previous conflict."""
        return self._click_button("Prev")

    def accept_left(self) -> bool:
        """Accept the left (incoming) version for current conflict."""
        self._log_dialog_action("accept_left", {})
        return self._click_button("Accept Left")

    def accept_right(self) -> bool:
        """Accept the right (current) version for current conflict."""
        self._log_dialog_action("accept_right", {})
        return self._click_button("Accept Right")

    def undo(self) -> bool:
        """Undo last action."""
        return self._click_button("Undo")

    def redo(self) -> bool:
        """Redo last undone action."""
        return self._click_button("Redo")

    def save_and_close(self) -> bool:
        """Save and close the editor (accept)."""
        self._log_dialog_action("save_and_close", {})
        if self._dialog:
            self._dialog.accept()
            QApplication.processEvents()
            return True
        return False

    def cancel(self) -> bool:
        """Cancel and close the editor."""
        if self._dialog:
            self._dialog.reject()
            QApplication.processEvents()
            return True
        return False

    def get_result_text(self) -> str:
        """Get the merged result text."""
        if self._dialog and hasattr(self._dialog, "get_result_text"):
            return self._dialog.get_result_text()
        return ""

    def set_result_text(self, text: str) -> bool:
        """Set the result text directly (for manual editing)."""
        if self._dialog and hasattr(self._dialog, "middle_panel"):
            self._dialog.middle_panel.set_text(text)
            QApplication.processEvents()
            return True
        return False


class ConflictResolutionDialogHelper(DialogHelperBase):
    """
    Helper for the Conflict Resolution Dialog.

    This dialog wraps the MergeEditor for conflict resolution.
    """

    def get_merge_editor(self) -> MergeEditorHelper:
        """Get helper for the inner merge editor."""
        # The ConflictResolutionDialog opens a MergeEditorDialog internally
        # We need to find the active modal dialog which should be the MergeEditor
        for widget in QApplication.topLevelWidgets():
            if widget.isVisible() and hasattr(widget, "middle_panel"):
                return MergeEditorHelper(widget)
        return MergeEditorHelper(None)


class MergeResolutionWindowHelper:
    """
    Helper for the MergeResolutionWindow (QMainWindow).

    This is the main window for resolving merge conflicts with:
    - Conflict list (QTableWidget) on the left
    - ThreeWayMergeEditor on the right
    - Complete Merge / Abort Merge buttons
    """

    def __init__(self, window: QMainWindow | None):
        self._window = window

    @staticmethod
    def find_window() -> MergeResolutionWindowHelper:
        """Find the MergeResolutionWindow among top-level widgets."""
        for widget in QApplication.topLevelWidgets():
            if (
                isinstance(widget, QMainWindow)
                and widget.isVisible()
                and "Resolve Merge Conflicts" in widget.windowTitle()
            ):
                return MergeResolutionWindowHelper(widget)
        return MergeResolutionWindowHelper(None)

    def is_visible(self) -> bool:
        """Check if the window is visible."""
        return self._window is not None and self._window.isVisible()

    def _find_button(self, text: str) -> QPushButton | None:
        """Find a button by text."""
        if not self._window:
            return None
        for btn in self._window.findChildren(QPushButton):
            if text.lower() in btn.text().lower():
                return btn
        return None

    def _click_button(self, text: str) -> bool:
        """Click a button by text."""
        btn = self._find_button(text)
        if btn:
            if btn.isEnabled():
                btn.click()
                QApplication.processEvents()
                return True
            else:
                # Button found but disabled - log it
                print(f"[MergeResolutionWindowHelper] Button '{text}' found but DISABLED")
                return False
        else:
            # Button not found - list available buttons for debugging
            if self._window:
                buttons = [b.text() for b in self._window.findChildren(QPushButton)]
                print(
                    f"[MergeResolutionWindowHelper] Button '{text}' NOT FOUND. Available: {buttons}"
                )
            return False

    def select_conflict(self, filename: str) -> bool:
        """
        Select a conflict from the conflict list by filename.

        Args:
            filename: Name of the conflicted file

        Returns:
            True if the conflict was found and selected
        """
        if not self._window:
            return False

        # Find the ConflictListView widget
        from pygitmerge.ui.conflict_list_view import ConflictListView

        conflict_list_view = self._window.findChild(ConflictListView)
        if not conflict_list_view:
            # Fallback: try to find QTableWidget directly
            conflict_table = self._window.findChild(QTableWidget)
            if not conflict_table:
                return False

            # Search for the file in the table
            for row in range(conflict_table.rowCount()):
                item = conflict_table.item(row, 0)  # File column
                if item and filename.lower() in item.text().lower():
                    # Select the row
                    conflict_table.selectRow(row)
                    QApplication.processEvents()

                    # Double-click to trigger itemDoubleClicked signal
                    rect = conflict_table.visualItemRect(item)
                    QTest.mouseDClick(
                        conflict_table.viewport(),
                        Qt.MouseButton.LeftButton,
                        pos=rect.center(),
                    )
                    QApplication.processEvents()
                    return True
            return False

        # Use ConflictListView API directly
        conflict_table = conflict_list_view.conflict_table

        # Search for the file in the table
        for row in range(conflict_table.rowCount()):
            item = conflict_table.item(row, 0)  # File column
            if item and filename.lower() in item.text().lower():
                # Select the row
                conflict_table.selectRow(row)
                QApplication.processEvents()

                # Get the conflict object
                conflict = conflict_list_view.get_selected_conflict()
                if conflict:
                    # Emit the signal (for UI update)
                    conflict_list_view.conflict_selected.emit(conflict.file_path)
                    QApplication.processEvents()

                    # Also directly load the conflict in the editor
                    # This ensures the editor gets the data even if signal handling fails
                    from pygitmerge.ui.three_way_merge_editor import ThreeWayMergeEditor

                    editor = self._window.findChild(ThreeWayMergeEditor)
                    if editor:
                        print(
                            f"[select_conflict] Directly calling editor.load_conflict({conflict.file_path})"
                        )
                        editor.load_conflict(conflict.file_path)
                        QApplication.processEvents()

                    # Wait a moment for the editor to load
                    time.sleep(0.5)
                    QApplication.processEvents()

                    logger = get_logger()
                    if logger:
                        logger.dialog_input("select_conflict", filename)

                    return True

        return False

    def click_view_resolve(self) -> bool:
        """Click the View/Resolve button."""
        return self._click_button("View/Resolve")

    def take_ours(self) -> bool:
        """Click Take Ours button to use current branch version."""
        logger = get_logger()
        if logger:
            logger.dialog_input("take_ours", "")
        return self._click_button("Take Ours")

    def take_theirs(self) -> bool:
        """Click Take Theirs button to use incoming branch version."""
        logger = get_logger()
        if logger:
            logger.dialog_input("take_theirs", "")
        return self._click_button("Take Theirs")

    def take_both(self) -> bool:
        """Click Take Both button to combine both versions."""
        logger = get_logger()
        if logger:
            logger.dialog_input("take_both", "")
        return self._click_button("Take Both")

    def save_resolution(self, auto_confirm: bool = True) -> bool:
        """
        Click Save Resolution button and handle dialogs.

        Args:
            auto_confirm: If True, automatically handle confirmation dialogs

        Returns:
            True if resolution was saved successfully
        """
        logger = get_logger()
        if logger:
            logger.dialog_input("save_resolution", "")

        if not self._click_button("Save Resolution"):
            return False

        if not auto_confirm:
            return True

        # Handle dialogs that may appear:
        # 1. "Conflict Markers Present" warning (if markers still in result)
        # 2. "Conflict Resolved" success message
        for _ in range(3):
            time.sleep(0.3)
            QApplication.processEvents()

            dialog = QApplication.activeModalWidget()
            if not isinstance(dialog, QMessageBox):
                break

            text = dialog.text().lower()

            if "conflict markers" in text:
                # Still has markers - click Yes to save anyway
                yes_btn = dialog.button(QMessageBox.StandardButton.Yes)
                if yes_btn:
                    yes_btn.click()
                    QApplication.processEvents()
                    continue

            elif "conflict resolved" in text or "successfully" in text:
                # Success message - click OK
                ok_btn = dialog.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    QApplication.processEvents()
                return True

            else:
                # Unknown dialog - try to dismiss
                for btn_type in [QMessageBox.StandardButton.Ok, QMessageBox.StandardButton.Yes]:
                    btn = dialog.button(btn_type)
                    if btn:
                        btn.click()
                        QApplication.processEvents()
                        break

        return True

    def complete_merge(self, auto_confirm: bool = True) -> bool:
        """
        Click Complete Merge button and handle confirmation dialogs.

        Args:
            auto_confirm: If True, automatically click Yes on confirmation dialogs

        Returns:
            True if merge was completed successfully
        """
        logger = get_logger()
        if logger:
            logger.dialog_input("complete_merge", "")

        if not self._click_button("Complete Merge"):
            return False

        if not auto_confirm:
            return True

        # Handle confirmation dialogs that may appear
        # 1. "Conflicts Remaining" warning (if not all resolved)
        # 2. "Complete Merge" confirmation
        # 3. "Merge Completed" success message
        for _ in range(5):  # Handle up to 5 dialogs
            time.sleep(0.3)
            QApplication.processEvents()

            dialog = QApplication.activeModalWidget()
            if not isinstance(dialog, QMessageBox):
                break

            # Check dialog type and respond appropriately
            text = dialog.text().lower()

            if "conflicts remaining" in text or "cannot complete" in text:
                # Warning: conflicts not resolved - click OK and return False
                ok_btn = dialog.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    QApplication.processEvents()
                return False

            elif "complete merge" in text or "creating merge commit" in text:
                # Confirmation: proceed with merge
                yes_btn = dialog.button(QMessageBox.StandardButton.Yes)
                if yes_btn:
                    yes_btn.click()
                    QApplication.processEvents()
                    continue

            elif "merge completed" in text or "successfully" in text:
                # Success message - click OK
                ok_btn = dialog.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    QApplication.processEvents()
                return True

            else:
                # Unknown dialog - try to dismiss with OK or Yes
                for btn_type in [QMessageBox.StandardButton.Ok, QMessageBox.StandardButton.Yes]:
                    btn = dialog.button(btn_type)
                    if btn:
                        btn.click()
                        QApplication.processEvents()
                        break

        return True

    def abort_merge(self) -> bool:
        """Click Abort Merge button."""
        logger = get_logger()
        if logger:
            logger.dialog_input("abort_merge", "")
        return self._click_button("Abort Merge")

    def close_window(self, confirm_close: bool = True) -> bool:
        """
        Close the MergeResolutionWindow.

        Args:
            confirm_close: If True, click Yes on the "Merge In Progress" dialog

        Returns:
            True if the window was closed
        """
        if not self._window:
            return False

        # Check if the window still exists (C++ object may have been deleted)
        try:
            if not self._window.isVisible():
                return True  # Already closed
        except RuntimeError:
            # C++ object has been deleted
            return True

        # Close the window - this may trigger "Merge In Progress" dialog
        try:
            self._window.close()
            QApplication.processEvents()
        except RuntimeError:
            # Window was deleted during close
            return True

        # Handle the confirmation dialog if it appears
        start = time.time()
        while time.time() - start < 2.0:
            dialog = QApplication.activeModalWidget()
            if isinstance(dialog, QMessageBox):
                if confirm_close:
                    yes_btn = dialog.button(QMessageBox.StandardButton.Yes)
                    if yes_btn:
                        yes_btn.click()
                        QApplication.processEvents()
                        return True
                else:
                    no_btn = dialog.button(QMessageBox.StandardButton.No)
                    if no_btn:
                        no_btn.click()
                        QApplication.processEvents()
                        return False
            QApplication.processEvents()
            time.sleep(0.1)

        # Check if window still exists before checking visibility
        try:
            return not self._window.isVisible()
        except RuntimeError:
            # C++ object has been deleted
            return True

    def get_status_text(self) -> str:
        """Get the status label text."""
        if not self._window:
            return ""

        # Find status label
        from PyQt6.QtWidgets import QLabel

        for label in self._window.findChildren(QLabel):
            text = label.text()
            if "Merge Status" in text or "conflicts" in text.lower():
                return text

        return ""

    def is_all_resolved(self) -> bool:
        """Check if all conflicts are resolved."""
        status = self.get_status_text()
        return "All conflicts resolved" in status or "✓" in status

    def get_result_text(self) -> str:
        """Get the text from the result editor."""
        if not self._window:
            return ""

        # Find the result text edit (editable QTextEdit)
        for text_edit in self._window.findChildren(QTextEdit):
            if not text_edit.isReadOnly():
                return text_edit.toPlainText()

        return ""

    def set_result_text(self, text: str) -> bool:
        """Set the text in the result editor."""
        if not self._window:
            return False

        # Find the result text edit (editable QTextEdit)
        for text_edit in self._window.findChildren(QTextEdit):
            if not text_edit.isReadOnly():
                text_edit.setPlainText(text)
                QApplication.processEvents()
                return True

        return False


class UpstreamRebaseDialogHelper(DialogHelperBase):
    """
    Helper for the Upstream Rebase Resolution Dialog.

    This dialog appears when PyGitMerge detects that an upstream branch
    was force-pushed (rebased), and provides options to resolve the situation.
    """

    def get_local_commits_count(self) -> int:
        """Get the number of local commits that are affected."""
        if not self._dialog:
            return 0
        # Parse from the dialog labels
        from PyQt6.QtWidgets import QLabel

        for label in self._dialog.findChildren(QLabel):
            text = label.text()
            if "local commits" in text.lower():
                import re

                match = re.search(r"\((\d+)\)", text)
                if match:
                    return int(match.group(1))
        return 0

    def get_remote_commits_count(self) -> int:
        """Get the number of new remote commits."""
        if not self._dialog:
            return 0
        from PyQt6.QtWidgets import QLabel

        for label in self._dialog.findChildren(QLabel):
            text = label.text()
            if "remote commits" in text.lower():
                import re

                match = re.search(r"\((\d+)\)", text)
                if match:
                    return int(match.group(1))
        return 0

    def select_accept_remote(self) -> bool:
        """Select the 'Accept remote version' option."""
        if not self._dialog:
            return False
        from PyQt6.QtWidgets import QRadioButton

        for radio in self._dialog.findChildren(QRadioButton):
            if "accept remote" in radio.text().lower():
                radio.setChecked(True)
                self._log_dialog_action("select_option", {"option": "accept_remote"})
                QApplication.processEvents()
                return True
        return False

    def select_rebase_onto_remote(self) -> bool:
        """Select the 'Rebase local commits onto new remote' option."""
        if not self._dialog:
            return False
        from PyQt6.QtWidgets import QRadioButton

        for radio in self._dialog.findChildren(QRadioButton):
            if "rebase local" in radio.text().lower():
                radio.setChecked(True)
                self._log_dialog_action("select_option", {"option": "rebase_onto_remote"})
                QApplication.processEvents()
                return True
        return False

    def select_backup_and_accept(self) -> bool:
        """Select the 'Create backup, then accept remote' option (safest)."""
        if not self._dialog:
            return False
        from PyQt6.QtWidgets import QRadioButton

        for radio in self._dialog.findChildren(QRadioButton):
            if "backup" in radio.text().lower() and "accept" in radio.text().lower():
                radio.setChecked(True)
                self._log_dialog_action("select_option", {"option": "backup_and_accept"})
                QApplication.processEvents()
                return True
        return False

    def set_create_backup(self, create: bool) -> bool:
        """Set the 'Automatically create backup' checkbox."""
        if not self._dialog:
            return False
        checkbox = self._dialog.findChild(QCheckBox)
        if checkbox and "backup" in checkbox.text().lower():
            checkbox.setChecked(create)
            self._log_dialog_action("set_backup", {"create": create})
            QApplication.processEvents()
            return True
        return False

    def is_backup_enabled(self) -> bool:
        """Check if the backup checkbox is checked."""
        if not self._dialog:
            return False
        checkbox = self._dialog.findChild(QCheckBox)
        if checkbox and "backup" in checkbox.text().lower():
            return checkbox.isChecked()
        return False

    def click_resolve(self) -> bool:
        """Click the Resolve button."""
        self._log_dialog_action("click_resolve", {})
        return self._click_button("Resolve")

    def click_cancel(self) -> bool:
        """Click the Cancel button."""
        self._log_dialog_action("click_cancel", {})
        return self._click_button("Cancel")

    def get_selected_option(self) -> str | None:
        """Get the currently selected resolution option."""
        if not self._dialog:
            return None
        from PyQt6.QtWidgets import QRadioButton

        for radio in self._dialog.findChildren(QRadioButton):
            if radio.isChecked():
                text = radio.text().lower()
                if "accept remote" in text and "backup" not in text:
                    return "accept_remote"
                elif "rebase" in text:
                    return "rebase_onto_remote"
                elif "backup" in text:
                    return "backup_and_accept"
        return None


def get_dialog_helper(dialog_type: str, dialog: QDialog | None = None) -> DialogHelperBase:
    """
    Factory function to get the appropriate dialog helper.

    Args:
        dialog_type: Type of dialog (MergeDialog, StashDialog, etc.)
        dialog: The dialog instance, or None to find active dialog

    Returns:
        The appropriate dialog helper
    """
    if dialog is None:
        # Find the active modal dialog
        dialog = QApplication.activeModalWidget()

    helpers = {
        "MergeDialog": MergeDialogHelper,
        "StashDialog": StashDialogHelper,
        "RebaseDialog": RebaseDialogHelper,
        "MergeEditorDialog": MergeEditorHelper,
        "MergeEditor": MergeEditorHelper,
        "ConflictResolutionDialog": ConflictResolutionDialogHelper,
        "UpstreamRebaseDialog": UpstreamRebaseDialogHelper,
    }

    helper_class = helpers.get(dialog_type, DialogHelperBase)
    return helper_class(dialog)
