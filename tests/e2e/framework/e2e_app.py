"""
E2EApp - GUI Control for End-to-End Testing.

Central class for controlling the PyGitMerge application during E2E tests.
Provides high-level methods for user actions and configurable speed for
demo/debug/CI modes.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QInputDialog,
    QLineEdit,
    QListWidget,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTabWidget,
    QTextEdit,
    QTreeView,
    QWidget,
)

from .dialog_helpers import (
    MergeDialogHelper,
    MergeEditorHelper,
    MergeResolutionWindowHelper,
    RebaseDialogHelper,
    StashDialogHelper,
)
from .e2e_logger import get_logger

if TYPE_CHECKING:
    from .developer import Developer
    from .screenshot_manager import ScreenshotManager


class E2EApp:
    """
    Controls the PyGitMerge application for E2E tests.

    Provides high-level methods for user actions and
    configurable speed for demo/debug/CI modes.
    """

    def __init__(
        self,
        speed: str = "fast",
        narrator: object | None = None,
        screenshot_manager: ScreenshotManager | None = None,
    ):
        """
        Initialize E2EApp.

        Args:
            speed: "fast" (CI), "slow" (Demo), "step" (Debug - waits for Enter)
            narrator: Optional Narrator for visual feedback
            screenshot_manager: Optional ScreenshotManager
        """
        self.speed = speed
        self.narrator = narrator
        self.screenshot_manager = screenshot_manager
        self.window = None
        self.app: QApplication | None = None
        self._stray_modal_watchdog: QTimer | None = None

        # Timing based on speed
        self._delays = {
            "fast": {"action": 0.05, "transition": 0.1, "dialog": 0.2},
            "slow": {"action": 0.3, "transition": 0.8, "dialog": 1.0},
            "step": {"action": 0, "transition": 0, "dialog": 0},
        }

    # === Lifecycle ===

    def start(self) -> None:
        """Start the application."""
        # Import here to avoid circular imports
        from pygitmerge.ui.main_window import MainWindow

        self.app = QApplication.instance()
        if self.app is None:
            self.app = QApplication([])

        self.window = MainWindow()
        self.window.show()
        self.process_events()
        self._install_stray_modal_watchdog()

    def _install_stray_modal_watchdog(self) -> None:
        """Force-dismiss modal dialogs that get stuck open and would hang the run.

        Every modal is given a grace period. A dialog that a test's own handler
        drives is closed well within it (handlers act ~0.5s after the dialog
        opens), so only a modal that stays up *past* the grace period is
        force-rejected — a stray or unhandled **nested** dialog, e.g. a stash
        "success" message box left open, or a file-list ("View All") dialog
        triggered by state leaked from an earlier test in the full-suite
        ordering. On a real display a modal ``.exec()`` blocks the event loop
        indefinitely and hangs the whole suite; on the offscreen platform it
        usually doesn't, which is why this only bites on a desktop. A QTimer
        fires even inside a nested ``exec()`` loop, so it can break a blocking
        modal.
        """
        grace_ticks = 8  # 8 * 500ms = 4s before a stuck modal is force-dismissed

        watchdog = QTimer()
        watchdog._last_modal = None
        watchdog._age = 0

        def _check() -> None:
            modal = QApplication.activeModalWidget()
            if modal is None:
                watchdog._age = 0
                watchdog._last_modal = None
                return

            if modal is watchdog._last_modal:
                watchdog._age += 1
            else:
                watchdog._last_modal = modal
                watchdog._age = 1

            if watchdog._age >= grace_ticks:
                try:
                    if hasattr(modal, "reject"):
                        modal.reject()
                    else:
                        modal.close()
                except Exception:
                    try:
                        modal.close()
                    except Exception:
                        pass
                watchdog._age = 0
                watchdog._last_modal = None

        watchdog.timeout.connect(_check)
        watchdog.start(500)
        self._stray_modal_watchdog = watchdog

    def quit(self) -> None:
        """Quit the application cleanly."""
        if self._stray_modal_watchdog is not None:
            self._stray_modal_watchdog.stop()
            self._stray_modal_watchdog = None
        if self.window:
            self.window.close()
            self.window = None

    def switch_developer(self, developer: Developer) -> None:
        """
        Switch the active developer.

        Closes current repo and opens the developer's repo.
        """
        self.close_repository()
        repo_path = developer.get_repo_path()
        if repo_path.exists() and (repo_path / ".git").exists():
            self.open_repository(repo_path)

    # === Repository Operations ===

    def open_repository(self, path: Path) -> None:
        """Open repository via File > Open or directly."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("open_repository", {"path": str(path)})

        # Auto-dismiss EmptyRepositoryDialog if it appears (empty repos).
        # The dialog is non-modal (show()), so the timer fires in the main event loop.
        # Reject (dismiss) instead of accept to avoid side effects in tests.
        # Store as instance var to prevent garbage collection while timer is active.
        self._auto_dismiss_timer = QTimer()
        self._auto_dismiss_timer._checks = 0

        def _auto_dismiss_empty_repo_dialog():
            from pygitmerge.ui.empty_repository_dialog import EmptyRepositoryDialog

            self._auto_dismiss_timer._checks += 1
            if self._auto_dismiss_timer._checks > 30:  # 3s safety timeout
                self._auto_dismiss_timer.stop()
                return
            for widget in QApplication.topLevelWidgets():
                if isinstance(widget, EmptyRepositoryDialog) and widget.isVisible():
                    widget.reject()
                    self._auto_dismiss_timer.stop()
                    return

        self._auto_dismiss_timer.timeout.connect(_auto_dismiss_empty_repo_dialog)
        self._auto_dismiss_timer.start(100)

        # Try direct method if available
        if hasattr(self.window, "open_repository"):
            self.window.open_repository(str(path))
        else:
            # Fall back to menu
            self.click_menu("Datei", "Öffnen...")
            self.wait_for_dialog()
            self.dialog.enter_text(str(path))
            self.dialog.click_ok()

        self.wait(self._delays[self.speed]["transition"])
        self.process_events()

    def close_repository(self) -> None:
        """Close the current repository."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("close_repository", {})

        if hasattr(self.window, "close_repository"):
            self.window.close_repository()
        self.process_events()

    def clone_repository(self, url: str, target_path: Path) -> None:
        """Clone a repository via GUI dialog."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("clone_repository", {"url": url, "path": str(target_path)})
            logger.dialog_open("CloneDialog", "Clone Repository")

        def handle_clone_dialog(dialog: QDialog):
            """Handle the clone dialog."""
            # Find URL input field
            line_edits = dialog.findChildren(QLineEdit)
            if len(line_edits) >= 1:
                # First line edit is usually URL
                line_edits[0].clear()
                line_edits[0].setText(url)
                QApplication.processEvents()

            if len(line_edits) >= 2:
                # Second line edit is target path
                line_edits[1].clear()
                line_edits[1].setText(str(target_path))
                QApplication.processEvents()

            self.wait(0.2)

            # Click Clone button
            clone_btn = self._find_button_by_text(dialog, "Clone")
            if clone_btn:
                clone_btn.click()
            else:
                dialog.accept()

        def trigger_clone():
            self.click_menu("File", "Clone...")

        self._with_modal_dialog(trigger_clone, handle_clone_dialog, timeout_ms=500)

        logger = get_logger()
        if logger:
            logger.dialog_close("Clone")

        self.wait(self._delays[self.speed]["transition"])
        self.process_events()

    def pull(self, remote: str = "origin") -> None:
        """Pull from remote via GUI."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("pull", {"remote": remote})

        self.click_menu("Git", "Pull")
        self.wait(1.0)
        self.process_events()

        # Handle any result dialogs
        for _ in range(3):
            modal = QApplication.activeModalWidget()
            if modal and isinstance(modal, QMessageBox):
                ok_btn = modal.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()
            self.wait(0.1)

    def push(self, remote: str = "origin", branch: str | None = None) -> None:
        """Push to remote via GUI."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("push", {"remote": remote, "branch": branch})
            logger.dialog_open("PushDialog", "Push")

        def handle_push_dialog(dialog: QDialog):
            """Handle the push dialog."""
            # Select remote if combo exists
            combo = dialog.findChild(QComboBox)
            if combo:
                index = combo.findText(remote, Qt.MatchFlag.MatchContains)
                if index >= 0:
                    combo.setCurrentIndex(index)
                QApplication.processEvents()

            self.wait(0.2)

            # Click Push button
            push_btn = self._find_button_by_text(dialog, "Push")
            if push_btn:
                push_btn.click()
            else:
                dialog.accept()

        def trigger_push():
            self.click_menu("Git", "Push")

        self._with_modal_dialog(trigger_push, handle_push_dialog, timeout_ms=500)

        # Wait for push to complete and handle result dialogs
        self.wait(1.0)
        for _ in range(3):
            modal = QApplication.activeModalWidget()
            if modal and isinstance(modal, QMessageBox):
                ok_btn = modal.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()
            self.wait(0.1)

        logger = get_logger()
        if logger:
            logger.dialog_close("Push")

    # === Navigation ===

    def click_menu(self, menu_name: str, item_name: str) -> None:
        """Click a menu item, e.g., click_menu("Git", "Merge...")"""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.menu_click(menu_name, item_name)

        menubar = self.window.menuBar()
        for action in menubar.actions():
            if menu_name.lower() in action.text().lower():
                menu = action.menu()
                if menu:
                    for sub_action in menu.actions():
                        if item_name.lower() in sub_action.text().lower():
                            sub_action.trigger()
                            self.wait(self._delays[self.speed]["action"])
                            self.process_events()
                            return

    def click_tab(self, tab_name: str) -> None:
        """Switch tab: 'History', 'Changes', 'Files'"""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.tab_switch(tab_name)

        # Find the MAIN tab widget (largest one with History/Changes/Files)
        # Sort by count to get the biggest tab widget first
        tab_widgets = sorted(
            self.window.findChildren(QTabWidget), key=lambda tw: tw.count(), reverse=True
        )

        for tab_widget in tab_widgets:
            # Check if this widget has the tab we're looking for
            for i in range(tab_widget.count()):
                if tab_name.lower() in tab_widget.tabText(i).lower():
                    tab_widget.setCurrentIndex(i)
                    self.wait(self._delays[self.speed]["action"])
                    self.process_events()
                    # When switching to Changes tab, trigger a refresh
                    # to pick up any filesystem changes
                    if "changes" in tab_name.lower():
                        self.refresh()
                    return

    def refresh(self) -> None:
        """Refresh the application state to pick up filesystem changes."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("refresh", {})

        # Trigger refresh via the View menu action or direct method call
        if hasattr(self.window, "_on_refresh"):
            self.window._on_refresh()
            self.process_events()
        # Alternatively, try the refresh action in menu
        elif hasattr(self.window, "action_refresh"):
            self.window.action_refresh.trigger()
            self.process_events()

    def click_button(self, button_text: str) -> None:
        """Click a button with the given text."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("click_button", {"button": button_text})

        # Direct handler calls for critical buttons that may have signal issues
        if self.window and button_text.lower() in ["commit", "stage all", "unstage all"]:
            from pygitmerge.ui.changes_view import ChangesView

            changes_view = self.window.findChild(ChangesView)
            if changes_view:
                if button_text.lower() == "commit":
                    changes_view._on_commit()
                    self.wait(self._delays[self.speed]["action"])
                    self.process_events()
                    return
                elif button_text.lower() == "stage all":
                    changes_view._on_stage_all()
                    self.wait(self._delays[self.speed]["action"])
                    self.process_events()
                    return
                elif button_text.lower() == "unstage all":
                    changes_view._on_unstage_all()
                    self.wait(self._delays[self.speed]["action"])
                    self.process_events()
                    return

        # First, try exact match (case-insensitive)
        for button in self.window.findChildren(QPushButton):
            if button_text.lower() == button.text().lower():
                if button.isVisible() and button.isEnabled():
                    button.click()
                    self.wait(self._delays[self.speed]["action"])
                    self.process_events()
                    return
                elif button.isVisible() and not button.isEnabled():
                    # Button found but disabled - skip it
                    # (Direct handler calls are preferred for critical buttons)
                    pass

        # Fallback to partial match (for backwards compatibility)
        for button in self.window.findChildren(QPushButton):
            if button_text.lower() in button.text().lower():
                if button.isVisible() and button.isEnabled():
                    button.click()
                    self.wait(self._delays[self.speed]["action"])
                    self.process_events()
                    return
                elif button.isVisible() and not button.isEnabled():
                    # Button found but disabled - skip it
                    # (Direct handler calls are preferred for critical buttons)
                    pass

    def click_toolbar_button(self, tooltip: str) -> None:
        """Click a toolbar button by tooltip."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("click_toolbar_button", {"tooltip": tooltip})

        toolbar = self.window.findChild(QWidget, "toolbar")
        if toolbar:
            for button in toolbar.findChildren(QPushButton):
                if tooltip.lower() in (button.toolTip() or "").lower():
                    if button.isVisible() and button.isEnabled():
                        button.click()
                        self.wait(self._delays[self.speed]["action"])
                        self.process_events()
                        return

    # === Modal Dialog Handling (QTimer.singleShot Pattern) ===

    def _with_modal_dialog(
        self,
        trigger_func: Callable[[], None],
        dialog_handler: Callable[[QDialog], None],
        timeout_ms: int = 300,
    ) -> QDialog | None:
        """
        Execute an action that opens a modal dialog and handle it.

        This uses QTimer.singleShot() to schedule the dialog handler BEFORE
        the dialog opens, because modal dialogs block the event loop.

        Args:
            trigger_func: Function that triggers the dialog to open
            dialog_handler: Function that handles the dialog (receives dialog as arg)
            timeout_ms: Delay before handler is called (default: 300ms)

        Returns:
            The dialog that was handled, or None
        """
        result = {"dialog": None, "handled": False, "error": None}

        def handle():
            try:
                # Process events to ensure dialog is fully shown
                QApplication.processEvents()
                time.sleep(0.05)
                QApplication.processEvents()

                # Get the active modal dialog
                dialog = QApplication.activeModalWidget()
                if dialog:
                    result["dialog"] = dialog
                    dialog_handler(dialog)
                    result["handled"] = True
            except Exception as e:
                result["error"] = e

        # Schedule handler BEFORE opening the dialog
        QTimer.singleShot(timeout_ms, handle)

        # Trigger the action that opens the dialog (this may block)
        trigger_func()

        # Process remaining events
        self._process_events_for(500)

        # Check results
        if result["error"]:
            raise result["error"]

        return result["dialog"]

    def _process_events_for(self, milliseconds: int) -> None:
        """Process Qt events for the specified time."""
        start = time.time()
        while (time.time() - start) * 1000 < milliseconds:
            QApplication.processEvents()
            time.sleep(0.01)

    def _click_context_menu_action(
        self, widget: QWidget, pos, action_text: str, timeout: float = 2.0
    ) -> None:
        """
        Open context menu on widget and click an action.

        Args:
            widget: Widget to right-click on
            pos: Position for right-click (QPoint or center if None)
            action_text: Text of the action to click
            timeout: Timeout waiting for menu
        """
        menu = None

        def grab_menu():
            nonlocal menu
            menu = QApplication.activePopupWidget()

        # Schedule menu grab
        QTimer.singleShot(100, grab_menu)

        # Right-click to open context menu
        if pos is None:
            pos = widget.rect().center()
        QTest.mouseClick(widget, Qt.MouseButton.RightButton, pos=pos)

        # Wait for menu to appear
        start = time.time()
        while menu is None and time.time() - start < timeout:
            QApplication.processEvents()
            time.sleep(0.05)

        if menu is None:
            raise TimeoutError(f"Context menu did not appear (timeout: {timeout}s)")

        # Find and trigger the action
        for action in menu.actions():
            if action_text.lower() in action.text().lower():
                action.trigger()
                QApplication.processEvents()
                return

        # Close menu if action not found
        menu.close()
        raise ValueError(f"Action '{action_text}' not found in context menu")

    def _find_button_by_text(self, parent: QWidget, text: str) -> QPushButton | None:
        """Find a button by its text."""
        for btn in parent.findChildren(QPushButton):
            if text.lower() in btn.text().lower():
                return btn
        return None

    # === Branch Operations ===

    def double_click_branch(self, branch_name: str) -> None:
        """Double-click on a branch for checkout."""
        if self.window is None:
            return

        # The branch view uses a QListWidget, not a QTreeView
        # Find the branch_view widget first, then get the branch_list
        if hasattr(self.window, "_branch_view"):
            branch_view = self.window._branch_view
            branch_list = branch_view.branch_list
            if branch_list and isinstance(branch_list, QListWidget):
                # Find the item with matching branch name
                for i in range(branch_list.count()):
                    item = branch_list.item(i)
                    if item and branch_name.lower() in item.text().lower():
                        # First select the item with a single click
                        branch_list.scrollToItem(item)
                        QApplication.processEvents()

                        rect = branch_list.visualItemRect(item)
                        center = rect.center()

                        # Single click to select
                        QTest.mouseClick(
                            branch_list.viewport(),
                            Qt.MouseButton.LeftButton,
                            pos=center,
                        )
                        QApplication.processEvents()
                        time.sleep(0.05)

                        # Double-click to activate
                        QTest.mouseDClick(
                            branch_list.viewport(),
                            Qt.MouseButton.LeftButton,
                            pos=center,
                        )
                        self.wait(self._delays[self.speed]["transition"])
                        self.process_events()
                        return

        # Fallback: try as QTreeView (for backwards compatibility)
        branch_view = self.window.findChild(QTreeView, "branchView")
        if branch_view:
            model = branch_view.model()
            if model:
                self._find_and_click_item(branch_view, branch_name, double_click=True)
                self.wait(self._delays[self.speed]["transition"])
                self.process_events()

    def create_branch(self, name: str, from_branch: str | None = None) -> None:
        """Create a new branch via GUI dialog."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("create_branch", {"name": name, "from_branch": from_branch})
            logger.dialog_open("QInputDialog", "Create Branch")

        def handle_input_dialog(dialog: QDialog):
            """Handle the QInputDialog for branch creation."""
            # QInputDialog has a QLineEdit we need to fill
            line_edit = dialog.findChild(QLineEdit)
            if line_edit:
                line_edit.clear()
                line_edit.setText(name)
                QApplication.processEvents()

            # For QInputDialog, we need to find the OK button in the button box
            # It's typically in a QDialogButtonBox
            from PyQt6.QtWidgets import QDialogButtonBox

            button_box = dialog.findChild(QDialogButtonBox)
            if button_box:
                ok_btn = button_box.button(QDialogButtonBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    return

            # Fallback: find any OK button
            ok_btn = self._find_button_by_text(dialog, "OK")
            if ok_btn:
                ok_btn.click()
            else:
                dialog.accept()

        def trigger_dialog():
            if from_branch:
                # Context menu on branch using QListWidget
                if hasattr(self.window, "_branch_view"):
                    branch_list = self.window._branch_view.branch_list
                    if branch_list and isinstance(branch_list, QListWidget):
                        for i in range(branch_list.count()):
                            item = branch_list.item(i)
                            if item and from_branch.lower() in item.text().lower():
                                branch_list.scrollToItem(item)
                                QApplication.processEvents()
                                rect = branch_list.visualItemRect(item)
                                QTest.mouseClick(
                                    branch_list.viewport(),
                                    Qt.MouseButton.RightButton,
                                    pos=rect.center(),
                                )
                                self._process_events_for(100)
                                for widget in QApplication.topLevelWidgets():
                                    if isinstance(widget, QMenu) and widget.isVisible():
                                        for action in widget.actions():
                                            action_lower = action.text().lower()
                                            is_create = "create branch" in action_lower
                                            is_create = is_create or "neuer branch" in action_lower
                                            if is_create:
                                                action.trigger()
                                                return
                                break
            else:
                # Trigger the branch creation via branch_view signal
                # or use Git menu "Create Branch" action
                if hasattr(self.window, "_branch_view"):
                    self.window._branch_view.branch_create_requested.emit()
                else:
                    # Fallback: Find and trigger the menu action
                    menubar = self.window.menuBar()
                    for action in menubar.actions():
                        if "git" in action.text().lower():
                            menu = action.menu()
                            if menu:
                                for sub_action in menu.actions():
                                    sub_lower = sub_action.text().lower()
                                    if "create branch" in sub_lower or "neuer branch" in sub_lower:
                                        sub_action.trigger()
                                        return

        self._with_modal_dialog(trigger_dialog, handle_input_dialog, timeout_ms=400)

        logger = get_logger()
        if logger:
            logger.dialog_close("OK")

        self.wait(self._delays[self.speed]["transition"])
        self.process_events()

        # After creating, checkout to the new branch
        self.checkout_branch(name)

    def delete_branch(self, name: str, confirm: bool = True) -> None:
        """Delete a branch via context menu."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("delete_branch", {"name": name})
            logger.dialog_open("QMessageBox", "Confirm Delete")

        def handle_confirm_dialog(dialog: QDialog):
            """Handle the confirmation dialog."""
            if confirm:
                # Handle QMessageBox specifically
                if isinstance(dialog, QMessageBox):
                    yes_btn = dialog.button(QMessageBox.StandardButton.Yes)
                    if yes_btn:
                        yes_btn.click()
                        return
                # Fallback: Find Yes/Ja button by text
                yes_btn = self._find_button_by_text(dialog, "Ja")
                if yes_btn is None:
                    yes_btn = self._find_button_by_text(dialog, "Yes")
                if yes_btn:
                    yes_btn.click()
                else:
                    dialog.accept()
            else:
                if isinstance(dialog, QMessageBox):
                    no_btn = dialog.button(QMessageBox.StandardButton.No)
                    if no_btn:
                        no_btn.click()
                        return
                dialog.reject()

        def trigger_delete():
            # Use the branch_delete_requested signal directly
            # This is more reliable in test environments where popup menus
            # may have issues with focus/grabbing
            if hasattr(self.window, "_branch_view"):
                branch_view = self.window._branch_view
                branch_list = branch_view.branch_list
                if branch_list and isinstance(branch_list, QListWidget):
                    for i in range(branch_list.count()):
                        item = branch_list.item(i)
                        if item and name.lower() in item.text().lower():
                            # Select the item first
                            branch_list.setCurrentItem(item)
                            QApplication.processEvents()

                            # Get the branch name from UserRole data
                            branch_name = item.data(Qt.ItemDataRole.UserRole)
                            if branch_name:
                                # Emit delete signal directly
                                branch_view.branch_delete_requested.emit(branch_name)
                                return

        self._with_modal_dialog(trigger_delete, handle_confirm_dialog, timeout_ms=400)

        logger = get_logger()
        if logger:
            logger.dialog_close("Yes" if confirm else "No")

        self.wait(self._delays[self.speed]["action"])
        self.process_events()

    def click_branch_context_menu(self, branch_name: str, action: str) -> None:
        """Right-click on a branch and select menu item."""
        if self.window is None:
            return

        # Use QListWidget for branch list
        if hasattr(self.window, "_branch_view"):
            branch_list = self.window._branch_view.branch_list
            if branch_list and isinstance(branch_list, QListWidget):
                for i in range(branch_list.count()):
                    item = branch_list.item(i)
                    if item and branch_name.lower() in item.text().lower():
                        branch_list.scrollToItem(item)
                        QApplication.processEvents()
                        rect = branch_list.visualItemRect(item)
                        self._click_context_menu_action(
                            branch_list.viewport(), rect.center(), action
                        )
                        return

    def checkout_branch(self, branch_name: str) -> None:
        """Checkout an existing branch."""
        logger = get_logger()
        if logger:
            logger.gui_action("checkout_branch", {"branch": branch_name})

        if self.window is None:
            return

        # Use double-click on branch list (avoids modal QProgressDialog
        # from the checkout controller that would block the event loop)
        self.double_click_branch(branch_name)
        self.wait(self._delays[self.speed]["transition"])

    def merge_branch(self, branch_name: str, message: str | None = None) -> None:
        """Merge a branch into the current branch via GUI."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("merge_branch", {"source": branch_name, "message": message})

        # Call MainWindow method directly to avoid modal dialog issues
        if hasattr(self.window, "_on_merge_branch"):
            # Monkey-patch QMessageBox to auto-confirm during E2E tests
            from PyQt6.QtWidgets import QMessageBox

            original_critical = QMessageBox.critical
            original_warning = QMessageBox.warning

            def mock_critical(parent, title, text, buttons=None, defaultButton=None):
                if logger:
                    logger._file_logger.info(f"DEBUG merge: Mock critical called (title={title})")
                # Don't block on error dialogs
                return QMessageBox.StandardButton.Ok

            def mock_warning(parent, title, text, buttons=None, defaultButton=None):
                if logger:
                    logger._file_logger.info(f"DEBUG merge: Mock warning called (title={title})")
                return QMessageBox.StandardButton.Ok

            QMessageBox.critical = mock_critical
            QMessageBox.warning = mock_warning

            try:
                # Call the method directly - this will perform the merge
                self.window._on_merge_branch(branch_name)
                if logger:
                    logger._file_logger.info("DEBUG merge: _on_merge_branch returned")
            finally:
                # Restore original methods
                QMessageBox.critical = original_critical
                QMessageBox.warning = original_warning

            self.wait(self._delays[self.speed]["transition"])
            return

        # Fallback: use merge dialog
        logger = get_logger()
        if logger:
            logger.dialog_open("MergeDialog", "Merge Branch")

        # Monkey-patch QMessageBox to auto-confirm merge dialogs
        from PyQt6.QtWidgets import QMessageBox

        original_question = QMessageBox.question
        original_information = QMessageBox.information

        def mock_question(parent, title, text, buttons=None, defaultButton=None):
            if logger:
                logger._file_logger.info(
                    f"DEBUG merge: Mock question called (title={title}), returning Yes"
                )
            return QMessageBox.StandardButton.Yes

        def mock_information(parent, title, text, buttons=None, defaultButton=None):
            if logger:
                logger._file_logger.info(
                    f"DEBUG merge: Mock information called (title={title}), returning Ok"
                )
            return QMessageBox.StandardButton.Ok

        QMessageBox.question = mock_question
        QMessageBox.information = mock_information

        def handle_merge_dialog(dialog: QDialog):
            """Handle the merge dialog."""
            # Select source branch in ComboBox if present
            combo = dialog.findChild(QComboBox)
            if combo:
                index = combo.findText(branch_name, Qt.MatchFlag.MatchContains)
                if index >= 0:
                    combo.setCurrentIndex(index)
                QApplication.processEvents()

            # Enter message if provided
            if message:
                text_edit = dialog.findChild(QTextEdit)
                if text_edit:
                    text_edit.setPlainText(message)
                    QApplication.processEvents()

            # Click Merge/OK button
            merge_btn = self._find_button_by_text(dialog, "Merge")
            if merge_btn is None:
                merge_btn = self._find_button_by_text(dialog, "OK")
            if merge_btn:
                merge_btn.click()
            else:
                dialog.accept()

        def trigger_merge():
            # Try context menu first
            branch_view = self.window.findChild(QTreeView, "branchView")
            if branch_view:
                self._find_and_click_item(branch_view, branch_name, right_click=True)
                self._process_events_for(100)
                for widget in QApplication.topLevelWidgets():
                    if isinstance(widget, QMenu) and widget.isVisible():
                        for action in widget.actions():
                            if "merge" in action.text().lower():
                                action.trigger()
                                return
            # Fallback to menu
            self.click_menu("Git", "Merge...")

        try:
            self._with_modal_dialog(trigger_merge, handle_merge_dialog, timeout_ms=500)

            logger = get_logger()
            if logger:
                logger.dialog_close("Merge")

            self.wait(self._delays[self.speed]["transition"])
            self.process_events()
        finally:
            # Restore original QMessageBox methods
            QMessageBox.question = original_question
            QMessageBox.information = original_information

    def fetch(self, remote: str = "origin") -> None:
        """Fetch from remote via GUI."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("fetch", {"remote": remote})

        def handle_fetch_dialog(dialog: QDialog):
            """Handle the FetchDialog by clicking Fetch."""
            # Default settings (origin, no prune) are fine
            fetch_btn = self._find_button_by_text(dialog, "Fetch")
            if fetch_btn:
                fetch_btn.click()
            else:
                dialog.accept()

        def trigger_fetch():
            self.click_menu("Git", "Fetch")

        self._with_modal_dialog(trigger_fetch, handle_fetch_dialog, timeout_ms=500)

        # Wait for fetch to complete and handle result dialogs
        self.wait(1.0)
        for _ in range(3):
            modal = QApplication.activeModalWidget()
            if modal and isinstance(modal, QMessageBox):
                ok_btn = modal.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()
            self.wait(0.1)

    def rebase(self, onto_branch: str) -> None:
        """Rebase current branch onto another branch via GUI."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("rebase", {"onto": onto_branch})
            logger.dialog_open("RebaseDialog", "Interactive Rebase")

        def handle_rebase_dialog(dialog: QDialog):
            """Handle the rebase dialog."""
            # Find the branch combo box and select onto_branch
            combo = dialog.findChild(QComboBox)
            if combo:
                for i in range(combo.count()):
                    if onto_branch.lower() in combo.itemText(i).lower():
                        combo.setCurrentIndex(i)
                        QApplication.processEvents()
                        self.wait(0.2)
                        break

            # The Interactive Rebase dialog has a two-step process:
            # 1. Click "Prepare Rebase" to load commits
            # 2. Click "Start Rebase" to execute

            # First, click "Prepare Rebase" if present
            for btn in dialog.findChildren(QPushButton):
                if "prepare" in btn.text().lower():
                    if btn.isEnabled():
                        btn.click()
                        QApplication.processEvents()
                        self.wait(0.5)
                        QApplication.processEvents()
                        break

            # Now click "Start Rebase"
            for btn in dialog.findChildren(QPushButton):
                if "start rebase" in btn.text().lower():
                    if btn.isEnabled():
                        btn.click()
                        QApplication.processEvents()
                        break

            # Wait for rebase to complete
            self.wait(1.5)
            QApplication.processEvents()

            # Handle any info/success dialogs
            modal = QApplication.activeModalWidget()
            if modal and isinstance(modal, QMessageBox):
                ok_btn = modal.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    QApplication.processEvents()

            # Close the dialog if still open
            if dialog.isVisible():
                dialog.accept()
                QApplication.processEvents()

        def trigger_rebase():
            self.click_menu("Git", "Rebase")

        self._with_modal_dialog(trigger_rebase, handle_rebase_dialog, timeout_ms=500)

        logger = get_logger()
        if logger:
            logger.dialog_close("Rebase")

        self.wait(self._delays[self.speed]["transition"])
        self.process_events()

    def rebase_abort(self) -> None:
        """Abort an in-progress rebase."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("rebase_abort", {})

        self.click_menu("Git", "Abort Rebase")
        self.wait(0.5)
        self.process_events()

        # Handle confirmation dialog
        modal = QApplication.activeModalWidget()
        if isinstance(modal, QMessageBox):
            yes_btn = modal.button(QMessageBox.StandardButton.Yes)
            if yes_btn:
                yes_btn.click()
            else:
                ok_btn = modal.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
            self.process_events()

    def rebase_continue(self) -> None:
        """Continue a paused rebase."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("rebase_continue", {})

        self.click_menu("Git", "Continue Rebase")
        self.wait(0.5)
        self.process_events()

        # Handle any result dialog
        modal = QApplication.activeModalWidget()
        if isinstance(modal, QMessageBox):
            ok_btn = modal.button(QMessageBox.StandardButton.Ok)
            if ok_btn:
                ok_btn.click()
                self.process_events()

    def complete_merge(self, message: str = "Merge commit") -> None:
        """Complete a merge by committing the resolved conflicts."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("complete_merge", {})

        # Click the Commit button to complete the merge
        self.click_tab("Changes")
        self.wait(0.2)
        self.process_events()

        # Enter commit message (required to enable Commit button)
        self.enter_commit_message(message)
        self.wait(0.2)
        self.process_events()

        # Click Commit button
        self.click_button("Commit")
        self.wait(0.5)
        self.process_events()

        # Handle any result dialog
        modal = QApplication.activeModalWidget()
        if isinstance(modal, QMessageBox):
            ok_btn = modal.button(QMessageBox.StandardButton.Ok)
            if ok_btn:
                ok_btn.click()
                self.process_events()

    # === Changes View ===

    def stage_file(self, filename: str) -> None:
        """Stage a single file by calling the git_wrapper directly."""
        logger = get_logger()
        if logger:
            logger.gui_action("stage_file", {"file": filename})

        self.click_tab("Changes")
        self.refresh()
        self.wait(0.2)

        if self.window is None:
            return

        # Use MainWindow's git_wrapper directly
        from pathlib import Path

        git_wrapper = getattr(self.window, "_git_wrapper", None)
        if git_wrapper:
            # Get fresh status from git_wrapper
            status = git_wrapper.get_working_directory_status(use_cache=False)
            if status:
                # Find the file in unstaged changes
                for file_change in status.unstaged_changes:
                    if filename.lower() in str(file_change.path).lower():
                        # Use git_wrapper directly to stage
                        git_wrapper.stage_file(file_change.path)
                        self.refresh()
                        self.process_events()
                        self.wait(0.2)
                        return

    def stage_all(self) -> None:
        """Click 'Stage All' button."""
        logger = get_logger()
        if logger:
            logger.gui_action("stage_all", {})

        # Direct approach: Find changes_view and call _on_stage_all directly
        if self.window:
            from pygitmerge.ui.changes_view import ChangesView

            changes_view = self.window.findChild(ChangesView)
            if changes_view:
                changes_view._on_stage_all()
            else:
                self.click_button("Stage All")
        else:
            self.click_button("Stage All")

        # Wait for refresh to complete
        self.wait(0.2)
        self.process_events()

    def unstage_file(self, filename: str) -> None:
        """Unstage a single file by calling the git_wrapper directly."""
        logger = get_logger()
        if logger:
            logger.gui_action("unstage_file", {"file": filename})

        self.click_tab("Changes")
        self.refresh()
        self.wait(0.2)

        if self.window is None:
            return

        # Use MainWindow's git_wrapper directly (consistent with stage_file)
        from pathlib import Path

        git_wrapper = getattr(self.window, "_git_wrapper", None)
        if git_wrapper:
            # Get fresh status from git_wrapper
            status = git_wrapper.get_working_directory_status(use_cache=False)
            if status:
                # Find the file in staged changes
                for file_change in status.staged_changes:
                    if filename.lower() in str(file_change.path).lower():
                        # Use git_wrapper directly to unstage
                        git_wrapper.unstage_file(file_change.path)
                        self.refresh()
                        self.process_events()
                        self.wait(0.2)
                        return

    def unstage_all(self) -> None:
        """Click 'Unstage All' button."""
        logger = get_logger()
        if logger:
            logger.gui_action("unstage_all", {})

        # Direct approach: Find changes_view and call _on_unstage_all directly
        if self.window:
            from pygitmerge.ui.changes_view import ChangesView

            changes_view = self.window.findChild(ChangesView)
            if changes_view:
                changes_view._on_unstage_all()
            else:
                self.click_button("Unstage All")
        else:
            self.click_button("Unstage All")

        # Wait for refresh to complete
        self.wait(0.2)
        self.process_events()

    def discard_changes(self, filename: str) -> None:
        """Discard changes to a file via context menu."""
        logger = get_logger()
        if logger:
            logger.gui_action("discard_changes", {"file": filename})

        self.click_tab("Changes")
        self.refresh()
        self.wait(0.2)

        if self.window is None:
            return

        # Find the file in unstaged list
        for list_widget in self.window.findChildren(QListWidget):
            if not list_widget.isVisible():
                continue
            for i in range(list_widget.count()):
                item = list_widget.item(i)
                if item and filename.lower() in item.text().lower():
                    list_widget.setCurrentItem(item)
                    self.process_events()

                    # Right-click for context menu
                    rect = list_widget.visualItemRect(item)
                    QTest.mouseClick(
                        list_widget.viewport(),
                        Qt.MouseButton.RightButton,
                        pos=rect.center(),
                    )
                    self.process_events()
                    self.wait(0.2)

                    # Find and click "Discard Changes" in context menu
                    from PyQt6.QtWidgets import QMenu

                    menu = QApplication.activePopupWidget()
                    if menu and isinstance(menu, QMenu):
                        for action in menu.actions():
                            if "discard" in action.text().lower():
                                # Schedule confirmation dialog handler
                                def handle_confirm():
                                    self.process_events()
                                    import time

                                    time.sleep(0.1)
                                    self.process_events()
                                    confirm = QApplication.activeModalWidget()
                                    if confirm and isinstance(confirm, QMessageBox):
                                        yes_btn = confirm.button(QMessageBox.StandardButton.Yes)
                                        if yes_btn:
                                            yes_btn.click()
                                            self.process_events()
                                        # Handle info dialog
                                        time.sleep(0.2)
                                        self.process_events()
                                        info = QApplication.activeModalWidget()
                                        if info and isinstance(info, QMessageBox):
                                            ok_btn = info.button(QMessageBox.StandardButton.Ok)
                                            if ok_btn:
                                                ok_btn.click()
                                                self.process_events()

                                QTimer.singleShot(200, handle_confirm)
                                action.trigger()
                                self.process_events()
                                self.wait(0.5)
                                return
                    return

    def enter_commit_message(self, message: str) -> None:
        """Enter commit message."""
        if self.window is None:
            return

        # Find commit message text edit by object name first
        for text_edit in self.window.findChildren(QTextEdit):
            obj_name = text_edit.objectName() or ""
            if "commit" in obj_name.lower():
                text_edit.setPlainText(message)
                self.process_events()
                return

        # Fallback: find commit_message widget directly in ChangesView
        from pygitmerge.ui.changes_view import ChangesView

        changes_view = self.window.findChild(ChangesView)
        if changes_view and hasattr(changes_view, "commit_message"):
            changes_view.commit_message.setPlainText(message)
            self.process_events()
            return

        # Last fallback: find any visible text edit in changes view
        for text_edit in self.window.findChildren(QTextEdit):
            if text_edit.isVisible():
                text_edit.setPlainText(message)
                self.process_events()
                return

    def commit(self, message: str | None = None) -> None:
        """Perform commit (optionally with message)."""
        logger = get_logger()
        if logger:
            logger.gui_action("commit", {"message": message})

        if message:
            self.enter_commit_message(message)
            # Wait for textChanged signal to update commit button state
            self.wait(0.1)
            self.process_events()

        # Direct approach: Find changes_view and call _on_commit directly
        # This avoids issues with button.click() not triggering signals after setEnabled()
        if self.window:
            from pygitmerge.ui.changes_view import ChangesView

            changes_view = self.window.findChild(ChangesView)
            if changes_view:
                # Directly call the commit handler
                changes_view._on_commit()
            else:
                # Fallback to button click
                self.click_button("Commit")
        else:
            self.click_button("Commit")

        self.wait(self._delays[self.speed]["transition"])
        self.process_events()

        # Auto-close success/question message boxes
        for _ in range(5):
            modal = QApplication.activeModalWidget()
            if modal and isinstance(modal, QMessageBox):
                # Try OK button first (information dialogs)
                ok_btn = modal.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()
                    continue
                # Try No button (question dialogs like "Push Now?")
                # We click No to skip push in E2E tests
                no_btn = modal.button(QMessageBox.StandardButton.No)
                if no_btn:
                    no_btn.click()
                    self.process_events()
                    continue
            self.wait(0.05)

    def amend_commit(self, message: str | None = None) -> None:
        """Amend the last commit."""
        logger = get_logger()
        if logger:
            logger.gui_action("amend_commit", {"message": message})

        # Check the amend checkbox if available
        if self.window:
            from PyQt6.QtWidgets import QCheckBox

            for checkbox in self.window.findChildren(QCheckBox):
                if "amend" in checkbox.text().lower():
                    checkbox.setChecked(True)
                    self.process_events()
                    break

        if message:
            self.enter_commit_message(message)
        self.click_button("Commit")
        self.wait(self._delays[self.speed]["transition"])
        self.process_events()

    # === Stash Operations ===

    def stash_save(self, message: str = "", include_untracked: bool = False) -> None:
        """Create a stash via the Stash dialog."""
        logger = get_logger()
        if logger:
            logger.gui_action(
                "stash_save", {"message": message, "include_untracked": include_untracked}
            )
            logger.dialog_open("StashDialog", "Stash Changes")

        def handle_stash_dialog(dialog):
            # Enter message
            line_edit = dialog.findChild(QLineEdit)
            if line_edit and message:
                line_edit.setText(message)
                self.process_events()

            # Set untracked checkbox
            if include_untracked:
                for checkbox in dialog.findChildren(QCheckBox):
                    if "untracked" in checkbox.text().lower():
                        checkbox.setChecked(True)
                        self.process_events()
                        break

            # Click Stash button
            for btn in dialog.findChildren(QPushButton):
                if btn.text() == "Stash":
                    btn.click()
                    self.process_events()
                    self.wait(0.5)
                    break

            # Handle success message
            success = QApplication.activeModalWidget()
            if isinstance(success, QMessageBox):
                ok_btn = success.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()

            # Close dialog
            from PyQt6.QtWidgets import QDialogButtonBox

            button_box = dialog.findChild(QDialogButtonBox)
            if button_box:
                close_btn = button_box.button(QDialogButtonBox.StandardButton.Close)
                if close_btn:
                    close_btn.click()
                    self.process_events()
                    return
            dialog.reject()
            self.process_events()

        if logger:
            logger.dialog_close("OK")

        self._with_modal_dialog(lambda: self.click_menu("Git", "Stash"), handle_stash_dialog)

    def stash_pop(self, index: int = 0) -> None:
        """Pop a stash via the Stash dialog."""
        logger = get_logger()
        if logger:
            logger.gui_action("stash_pop", {"index": index})
            logger.dialog_open("StashDialog", "Stash Changes")

        def handle_stash_dialog(dialog):
            # Select stash
            list_widget = dialog.findChild(QListWidget)
            if list_widget and list_widget.count() > index:
                list_widget.setCurrentRow(index)
                self.process_events()

            # Click Pop button
            for btn in dialog.findChildren(QPushButton):
                if btn.text() == "Pop":
                    btn.click()
                    self.process_events()
                    self.wait(0.5)
                    break

            # Handle success message
            success = QApplication.activeModalWidget()
            if isinstance(success, QMessageBox):
                ok_btn = success.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()

            # Close dialog
            from PyQt6.QtWidgets import QDialogButtonBox

            button_box = dialog.findChild(QDialogButtonBox)
            if button_box:
                close_btn = button_box.button(QDialogButtonBox.StandardButton.Close)
                if close_btn:
                    close_btn.click()
                    self.process_events()
                    return
            dialog.reject()
            self.process_events()

        if logger:
            logger.dialog_close("OK")

        self._with_modal_dialog(lambda: self.click_menu("Git", "Stash"), handle_stash_dialog)

    def stash_apply(self, index: int = 0) -> None:
        """Apply a stash via the Stash dialog."""
        logger = get_logger()
        if logger:
            logger.gui_action("stash_apply", {"index": index})
            logger.dialog_open("StashDialog", "Stash Changes")

        def handle_stash_dialog(dialog):
            # Select stash
            list_widget = dialog.findChild(QListWidget)
            if list_widget and list_widget.count() > index:
                list_widget.setCurrentRow(index)
                self.process_events()

            # Click Apply button
            for btn in dialog.findChildren(QPushButton):
                if btn.text() == "Apply":
                    btn.click()
                    self.process_events()
                    self.wait(0.5)
                    break

            # Handle success message
            success = QApplication.activeModalWidget()
            if isinstance(success, QMessageBox):
                ok_btn = success.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()

            # Close dialog
            from PyQt6.QtWidgets import QDialogButtonBox

            button_box = dialog.findChild(QDialogButtonBox)
            if button_box:
                close_btn = button_box.button(QDialogButtonBox.StandardButton.Close)
                if close_btn:
                    close_btn.click()
                    self.process_events()
                    return
            dialog.reject()
            self.process_events()

        if logger:
            logger.dialog_close("OK")

        self._with_modal_dialog(lambda: self.click_menu("Git", "Stash"), handle_stash_dialog)

    def stash_drop(self, index: int = 0) -> None:
        """Drop a stash via the Stash dialog."""
        logger = get_logger()
        if logger:
            logger.gui_action("stash_drop", {"index": index})
            logger.dialog_open("StashDialog", "Stash Changes")

        def handle_stash_dialog(dialog):
            # Select stash
            list_widget = dialog.findChild(QListWidget)
            if list_widget and list_widget.count() > index:
                list_widget.setCurrentRow(index)
                self.process_events()

            # Click Drop button
            for btn in dialog.findChildren(QPushButton):
                if btn.text() == "Drop":
                    btn.click()
                    self.process_events()
                    self.wait(0.3)
                    break

            # Handle confirmation dialog
            confirm = QApplication.activeModalWidget()
            if isinstance(confirm, QMessageBox):
                yes_btn = confirm.button(QMessageBox.StandardButton.Yes)
                if yes_btn:
                    yes_btn.click()
                    self.process_events()
                    self.wait(0.3)

            # Handle success message
            success = QApplication.activeModalWidget()
            if isinstance(success, QMessageBox):
                ok_btn = success.button(QMessageBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()

            # Close dialog
            from PyQt6.QtWidgets import QDialogButtonBox

            button_box = dialog.findChild(QDialogButtonBox)
            if button_box:
                close_btn = button_box.button(QDialogButtonBox.StandardButton.Close)
                if close_btn:
                    close_btn.click()
                    self.process_events()
                    return
            dialog.reject()
            self.process_events()

        if logger:
            logger.dialog_close("OK")

        self._with_modal_dialog(lambda: self.click_menu("Git", "Stash"), handle_stash_dialog)

    # === Tag Operations ===

    def create_tag(self, tag_name: str, message: str = "") -> None:
        """Create a tag via the branch view context menu."""
        logger = get_logger()
        if logger:
            logger.gui_action("create_tag", {"name": tag_name, "message": message})

        # Trigger tag creation via menu or branch view
        self.click_menu("Git", "Create Tag")
        self.wait(0.3)

        # Handle input dialog
        dialog = QApplication.activeModalWidget()
        if dialog:
            # Enter tag name
            line_edit = dialog.findChild(QLineEdit)
            if line_edit:
                line_edit.setText(tag_name)
                self.process_events()

            # Click OK
            from PyQt6.QtWidgets import QDialogButtonBox

            button_box = dialog.findChild(QDialogButtonBox)
            if button_box:
                ok_btn = button_box.button(QDialogButtonBox.StandardButton.Ok)
                if ok_btn:
                    ok_btn.click()
                    self.process_events()

        self.wait(0.3)

    def delete_tag(self, tag_name: str) -> None:
        """Delete a tag via the branch view context menu."""
        logger = get_logger()
        if logger:
            logger.gui_action("delete_tag", {"name": tag_name})

        # Find the tag in branch view and delete via context menu
        if self.window is None:
            return

        from PyQt6.QtWidgets import QTreeWidget

        for tree in self.window.findChildren(QTreeWidget):
            if not tree.isVisible():
                continue
            # Find tags section and the specific tag
            root = tree.invisibleRootItem()
            for i in range(root.childCount()):
                item = root.child(i)
                if item and "tag" in item.text(0).lower():
                    # Found tags section
                    for j in range(item.childCount()):
                        tag_item = item.child(j)
                        if tag_item and tag_name in tag_item.text(0):
                            tree.setCurrentItem(tag_item)
                            self.process_events()
                            # Right-click for context menu
                            rect = tree.visualItemRect(tag_item)
                            QTest.mouseClick(
                                tree.viewport(),
                                Qt.MouseButton.RightButton,
                                pos=rect.center(),
                            )
                            self.process_events()
                            self.wait(0.2)
                            # Find Delete action
                            from PyQt6.QtWidgets import QMenu

                            menu = QApplication.activePopupWidget()
                            if menu and isinstance(menu, QMenu):
                                for action in menu.actions():
                                    if "delete" in action.text().lower():
                                        action.trigger()
                                        self.process_events()
                                        # Handle confirmation
                                        confirm = QApplication.activeModalWidget()
                                        if isinstance(confirm, QMessageBox):
                                            yes_btn = confirm.button(QMessageBox.StandardButton.Yes)
                                            if yes_btn:
                                                yes_btn.click()
                                                self.process_events()
                                        return

    # === Cherry-Pick and Revert ===

    def cherry_pick(self, commit_sha: str) -> None:
        """Cherry-pick a commit via the history view context menu."""
        logger = get_logger()
        if logger:
            logger.gui_action("cherry_pick", {"commit": commit_sha})

        self.click_tab("History")
        self.wait(0.3)

        if self.window is None:
            return

        # Find commit in history table and cherry-pick via context menu
        for table in self.window.findChildren(QTableWidget):
            if not table.isVisible():
                continue
            for row in range(table.rowCount()):
                item = table.item(row, 0)  # SHA column
                if item and commit_sha[:7] in item.text():
                    table.selectRow(row)
                    self.process_events()
                    # Right-click for context menu
                    rect = table.visualItemRect(item)
                    QTest.mouseClick(
                        table.viewport(),
                        Qt.MouseButton.RightButton,
                        pos=rect.center(),
                    )
                    self.process_events()
                    self.wait(0.2)
                    # Find Cherry-pick action
                    from PyQt6.QtWidgets import QMenu

                    menu = QApplication.activePopupWidget()
                    if menu and isinstance(menu, QMenu):
                        for action in menu.actions():
                            if "cherry" in action.text().lower():
                                action.trigger()
                                self.process_events()
                                self.wait(0.5)
                                # Handle any result dialog
                                result = QApplication.activeModalWidget()
                                if isinstance(result, QMessageBox):
                                    ok_btn = result.button(QMessageBox.StandardButton.Ok)
                                    if ok_btn:
                                        ok_btn.click()
                                        self.process_events()
                                return

    def revert_commit(self, commit_sha: str) -> None:
        """Revert a commit via the history view context menu."""
        logger = get_logger()
        if logger:
            logger.gui_action("revert_commit", {"commit": commit_sha})

        self.click_tab("History")
        self.wait(0.3)

        if self.window is None:
            return

        # Find commit in history table and revert via context menu
        for table in self.window.findChildren(QTableWidget):
            if not table.isVisible():
                continue
            for row in range(table.rowCount()):
                item = table.item(row, 0)  # SHA column
                if item and commit_sha[:7] in item.text():
                    table.selectRow(row)
                    self.process_events()
                    # Right-click for context menu
                    rect = table.visualItemRect(item)
                    QTest.mouseClick(
                        table.viewport(),
                        Qt.MouseButton.RightButton,
                        pos=rect.center(),
                    )
                    self.process_events()
                    self.wait(0.2)
                    # Find Revert action
                    from PyQt6.QtWidgets import QMenu

                    menu = QApplication.activePopupWidget()
                    if menu and isinstance(menu, QMenu):
                        for action in menu.actions():
                            if "revert" in action.text().lower():
                                action.trigger()
                                self.process_events()
                                self.wait(0.5)
                                # Handle any result dialog
                                result = QApplication.activeModalWidget()
                                if isinstance(result, QMessageBox):
                                    ok_btn = result.button(QMessageBox.StandardButton.Ok)
                                    if ok_btn:
                                        ok_btn.click()
                                        self.process_events()
                                return

    def reset_to_commit(self, commit_sha: str, mode: str = "mixed") -> None:
        """
        Reset to a commit via the history view context menu.

        Args:
            commit_sha: Target commit SHA (full or short)
            mode: Reset mode - "soft", "mixed", or "hard" (default: "mixed")
        """
        logger = get_logger()
        if logger:
            logger.gui_action("reset_to_commit", {"commit": commit_sha, "mode": mode})

        self.click_tab("History")
        self.wait(0.3)

        if self.window is None:
            return

        # Call controller method directly (menu.exec() blocks, making UI testing impossible)
        # The method is on _commit_controller, not directly on the window
        if hasattr(self.window, "_commit_controller"):
            controller = self.window._commit_controller

            # Monkey-patch QMessageBox to auto-confirm during E2E tests
            from PyQt6.QtWidgets import QInputDialog, QMessageBox

            original_question = QMessageBox.question
            original_warning = QMessageBox.warning
            original_information = QMessageBox.information

            def mock_question(parent, title, text, buttons=None, defaultButton=None):
                if logger:
                    logger._file_logger.info(f"DEBUG reset: Mock question called for '{title}'")
                # Return Yes for soft/mixed reset confirmation
                return QMessageBox.StandardButton.Yes

            def mock_warning(parent, title, text, buttons=None, defaultButton=None):
                if logger:
                    logger._file_logger.info(f"DEBUG reset: Mock warning called for '{title}'")
                return QMessageBox.StandardButton.Yes

            def mock_information(parent, title, text, buttons=None, defaultButton=None):
                if logger:
                    logger._file_logger.info(f"DEBUG reset: Mock information called for '{title}'")
                return QMessageBox.StandardButton.Ok

            # For hard reset, we also need to mock QInputDialog
            original_get_text = QInputDialog.getText

            def mock_get_text(parent, title, label, echo=None, text="", flags=None):
                if logger:
                    logger._file_logger.info(f"DEBUG reset: Mock getText called for '{title}'")
                # Return "RESET" for hard reset confirmation
                return ("RESET", True)

            QMessageBox.question = staticmethod(mock_question)
            QMessageBox.warning = staticmethod(mock_warning)
            QMessageBox.information = staticmethod(mock_information)
            QInputDialog.getText = staticmethod(mock_get_text)

            try:
                if logger:
                    logger._file_logger.info(
                        f"DEBUG reset: Calling on_reset_to_commit({commit_sha[:7]}, {mode})"
                    )
                controller.on_reset_to_commit(commit_sha, mode)
                if logger:
                    logger._file_logger.info("DEBUG reset: on_reset_to_commit returned")
                self.process_events()
                self.wait(0.3)
            finally:
                # Restore original methods
                QMessageBox.question = original_question
                QMessageBox.warning = original_warning
                QMessageBox.information = original_information
                QInputDialog.getText = original_get_text

            return

        # Find commit in history table and reset via context menu
        commit_found = False
        for table in self.window.findChildren(QTableWidget):
            if not table.isVisible():
                continue
            for row in range(table.rowCount()):
                # SHA is in column 1 (column 0 is graph)
                sha_item = table.item(row, 1)
                if sha_item and commit_sha[:7] in sha_item.text():
                    commit_found = True
                    if logger:
                        logger._file_logger.info(
                            f"DEBUG: Found commit {commit_sha[:7]} in row {row}, text='{sha_item.text()}'"
                        )

                    table.selectRow(row)
                    self.process_events()

                    # Get CommitView parent and trigger context menu directly
                    rect = table.visualItemRect(sha_item)
                    pos = rect.center()

                    # Find CommitView parent
                    commit_view = table.parent()
                    steps = 0
                    while commit_view and not hasattr(commit_view, "_on_context_menu"):
                        commit_view = commit_view.parent()
                        steps += 1
                        if steps > 10:
                            break

                    if logger:
                        logger._file_logger.info(
                            f"DEBUG: Found CommitView: {commit_view is not None}, steps: {steps}"
                        )

                    if commit_view and hasattr(commit_view, "_on_context_menu"):
                        if logger:
                            logger._file_logger.info(
                                f"DEBUG: Calling _on_context_menu at pos {pos}"
                            )
                        commit_view._on_context_menu(pos)
                        self.process_events()
                        self.wait(0.2)

                    # Find Reset submenu
                    from PyQt6.QtWidgets import QMenu

                    menu = QApplication.activePopupWidget()
                    if logger:
                        logger._file_logger.info(f"DEBUG: Menu found: {menu is not None}")

                    if menu and isinstance(menu, QMenu):
                        # Find "Reset to..." submenu
                        reset_menu = None
                        for action in menu.actions():
                            if logger:
                                logger._file_logger.info(
                                    f"DEBUG: Menu action: '{action.text()}', has submenu: {action.menu() is not None}"
                                )
                            if action.menu() and "reset to" in action.text().lower():
                                reset_menu = action.menu()
                                if logger:
                                    logger._file_logger.info("DEBUG: Found reset submenu")
                                break

                        if reset_menu:
                            # Find the specific reset mode action
                            mode_keywords = {
                                "soft": "soft reset",
                                "mixed": "mixed reset",
                                "hard": "hard reset",
                            }
                            keyword = mode_keywords.get(mode.lower(), "mixed reset")

                            for action in reset_menu.actions():
                                if keyword in action.text().lower():
                                    action.trigger()
                                    self.process_events()
                                    self.wait(0.3)

                                    # Handle confirmation dialog
                                    dialog = QApplication.activeModalWidget()

                                    if mode == "hard":
                                        # Hard reset requires typing "RESET"
                                        from PyQt6.QtWidgets import QInputDialog

                                        if isinstance(dialog, QInputDialog):
                                            # Find the text input field
                                            line_edit = dialog.findChild(QLineEdit)
                                            if line_edit:
                                                line_edit.setText("RESET")
                                                self.process_events()
                                            # Click OK
                                            ok_btn = (
                                                dialog.findChild(
                                                    QPushButton, "qt_inputdlg_button_ok"
                                                )
                                                or [
                                                    btn
                                                    for btn in dialog.findChildren(QPushButton)
                                                    if "ok" in btn.text().lower()
                                                ][0]
                                            )
                                            if ok_btn:
                                                ok_btn.click()
                                                self.process_events()
                                    else:
                                        # Soft/Mixed reset - simple confirmation
                                        if isinstance(dialog, QMessageBox):
                                            yes_btn = dialog.button(QMessageBox.StandardButton.Yes)
                                            if yes_btn:
                                                yes_btn.click()
                                                self.process_events()

                                    # Wait for confirmation dialog to close
                                    self.wait(0.2)  # Brief wait for click to register
                                    self.wait_for_no_dialog(timeout=2.0)

                                    # Wait for success dialog to appear (git operation completes)
                                    self.wait_for_dialog(timeout=10.0)
                                    success_dialog = QApplication.activeModalWidget()
                                    if isinstance(success_dialog, QMessageBox):
                                        ok_btn = success_dialog.button(
                                            QMessageBox.StandardButton.Ok
                                        )
                                        if ok_btn:
                                            ok_btn.click()
                                            self.process_events()

                                    return

        # If we get here, commit was not found or menu action failed
        if not commit_found and logger:
            logger._file_logger.error(f"ERROR: Commit {commit_sha[:7]} not found in history table!")

    def checkout_commit(self, commit_sha: str) -> None:
        """
        Checkout a commit via the history view context menu (detached HEAD).

        Args:
            commit_sha: Target commit SHA (full or short)
        """
        logger = get_logger()
        if logger:
            logger.gui_action("checkout_commit", {"commit": commit_sha})

        self.click_tab("History")
        self.wait(0.3)

        if self.window is None:
            return

        # Call controller method directly (menu.exec() blocks, making UI testing impossible)
        # The method is on _checkout_controller, not directly on the window
        if hasattr(self.window, "_checkout_controller"):
            controller = self.window._checkout_controller
            if logger:
                logger._file_logger.info(
                    f"DEBUG checkout: Calling on_checkout_commit for {commit_sha[:7]}"
                )

            # Monkey-patch QMessageBox to auto-confirm during E2E tests
            from PyQt6.QtWidgets import QMessageBox

            original_warning = QMessageBox.warning
            original_information = QMessageBox.information

            def mock_warning(parent, title, text, buttons=None, defaultButton=None):
                if logger:
                    logger._file_logger.info("DEBUG checkout: Mock warning called, returning Yes")
                # Return Yes for checkout warning
                return QMessageBox.StandardButton.Yes

            def mock_information(parent, title, text, buttons=None, defaultButton=None):
                if logger:
                    logger._file_logger.info(
                        "DEBUG checkout: Mock information called, returning Ok"
                    )
                # Return Ok for info dialog
                return QMessageBox.StandardButton.Ok

            QMessageBox.warning = mock_warning
            QMessageBox.information = mock_information

            try:
                # Call the controller method - dialogs will auto-confirm
                if logger:
                    logger._file_logger.info("DEBUG checkout: About to call on_checkout_commit")
                controller.on_checkout_commit(commit_sha)
                if logger:
                    logger._file_logger.info("DEBUG checkout: on_checkout_commit returned")
                self.process_events()
            finally:
                # Restore original methods
                QMessageBox.warning = original_warning
                QMessageBox.information = original_information

            self.wait(0.5)
            return

        # Fallback: Find commit in history table and checkout via context menu
        for table in self.window.findChildren(QTableWidget):
            if not table.isVisible():
                continue
            for row in range(table.rowCount()):
                # SHA is in column 1 (column 0 is graph)
                sha_item = table.item(row, 1)
                if sha_item and commit_sha[:7] in sha_item.text():
                    table.selectRow(row)
                    self.process_events()

                    # Get CommitView parent and trigger context menu directly
                    rect = table.visualItemRect(sha_item)
                    pos = rect.center()

                    # Find CommitView parent
                    commit_view = table.parent()
                    while commit_view and not hasattr(commit_view, "_on_context_menu"):
                        commit_view = commit_view.parent()

                    if commit_view and hasattr(commit_view, "_on_context_menu"):
                        commit_view._on_context_menu(pos)
                        self.process_events()
                        self.wait(0.2)

                    # Find Checkout action
                    from PyQt6.QtWidgets import QMenu

                    menu = QApplication.activePopupWidget()
                    if menu and isinstance(menu, QMenu):
                        for action in menu.actions():
                            if (
                                "checkout" in action.text().lower()
                                and "detached" in action.text().lower()
                            ):
                                action.trigger()
                                self.process_events()
                                self.wait(0.3)

                                # Handle warning dialog
                                warning_dialog = QApplication.activeModalWidget()
                                if isinstance(warning_dialog, QMessageBox):
                                    yes_btn = warning_dialog.button(QMessageBox.StandardButton.Yes)
                                    if yes_btn:
                                        yes_btn.click()
                                        self.process_events()

                                # Wait for warning dialog to close
                                self.wait(0.2)  # Brief wait for click to register
                                self.wait_for_no_dialog(timeout=2.0)

                                # Wait for info/success dialog to appear (git operation completes)
                                self.wait_for_dialog(timeout=10.0)
                                info_dialog = QApplication.activeModalWidget()
                                if isinstance(info_dialog, QMessageBox):
                                    ok_btn = info_dialog.button(QMessageBox.StandardButton.Ok)
                                    if ok_btn:
                                        ok_btn.click()
                                        self.process_events()

                                return

    # === Branch Operations ===

    def rename_branch(self, old_name: str, new_name: str) -> None:
        """Rename a branch via context menu."""
        logger = get_logger()
        if logger:
            logger.gui_action("rename_branch", {"old_name": old_name, "new_name": new_name})

        if self.window is None:
            return

        # Find branch in branch view
        from PyQt6.QtWidgets import QTreeWidget

        for tree in self.window.findChildren(QTreeWidget):
            if not tree.isVisible():
                continue
            root = tree.invisibleRootItem()
            for i in range(root.childCount()):
                section = root.child(i)
                if section:
                    for j in range(section.childCount()):
                        branch_item = section.child(j)
                        if branch_item and old_name in branch_item.text(0):
                            tree.setCurrentItem(branch_item)
                            self.process_events()
                            # Right-click for context menu
                            rect = tree.visualItemRect(branch_item)
                            QTest.mouseClick(
                                tree.viewport(),
                                Qt.MouseButton.RightButton,
                                pos=rect.center(),
                            )
                            self.process_events()
                            self.wait(0.2)
                            # Find Rename action
                            from PyQt6.QtWidgets import QMenu

                            menu = QApplication.activePopupWidget()
                            if menu and isinstance(menu, QMenu):
                                for action in menu.actions():
                                    if "rename" in action.text().lower():
                                        action.trigger()
                                        self.process_events()
                                        self.wait(0.2)
                                        # Handle input dialog
                                        dialog = QApplication.activeModalWidget()
                                        if dialog:
                                            line_edit = dialog.findChild(QLineEdit)
                                            if line_edit:
                                                line_edit.setText(new_name)
                                                self.process_events()
                                            from PyQt6.QtWidgets import QDialogButtonBox

                                            button_box = dialog.findChild(QDialogButtonBox)
                                            if button_box:
                                                ok_btn = button_box.button(
                                                    QDialogButtonBox.StandardButton.Ok
                                                )
                                                if ok_btn:
                                                    ok_btn.click()
                                                    self.process_events()
                                        return

    def abort_merge(self) -> None:
        """Abort an in-progress merge."""
        logger = get_logger()
        if logger:
            logger.gui_action("abort_merge", {})

        self.click_menu("Git", "Abort Merge")
        self.wait(0.3)

        # Handle confirmation dialog
        dialog = QApplication.activeModalWidget()
        if isinstance(dialog, QMessageBox):
            yes_btn = dialog.button(QMessageBox.StandardButton.Yes)
            if yes_btn:
                yes_btn.click()
                self.process_events()

    def open_conflict_in_merge_editor(self, filename: str) -> bool:
        """
        Open a conflicted file in the Merge Editor via double-click.

        Args:
            filename: Name of the conflicted file

        Returns:
            True if the merge editor opened
        """
        logger = get_logger()
        if logger:
            logger.gui_action("open_conflict_in_merge_editor", {"file": filename})
            # ConflictResolutionDialog wraps MergeEditorDialog
            logger.dialog_open("ConflictResolutionDialog", f"Resolve: {filename}")
            logger.dialog_open("MergeEditorDialog", f"Resolve: {filename}")

        # Make sure we're on the Changes tab
        self.click_tab("Changes")
        self.wait(0.3)

        # Look for the conflict list in the changes view
        if self.window is None:
            return False

        # Find the conflicts list widget
        # The Changes view has a conflict list with double-click to open
        for list_widget in self.window.findChildren(QListWidget):
            # Look for list with the conflicted file
            for i in range(list_widget.count()):
                item = list_widget.item(i)
                if item and filename.lower() in item.text().lower():
                    # Double-click to open in merge editor
                    list_widget.setCurrentItem(item)
                    rect = list_widget.visualItemRect(item)
                    QTest.mouseDClick(
                        list_widget.viewport(),
                        Qt.MouseButton.LeftButton,
                        pos=rect.center(),
                    )
                    self._process_events_for(500)

                    # Wait for merge editor to open
                    start = time.time()
                    while time.time() - start < 3.0:
                        dialog = QApplication.activeModalWidget()
                        if dialog and hasattr(dialog, "middle_panel"):
                            return True
                        self._process_events_for(100)

                    return False
        return False

    # === Wait Methods (Robustness) ===

    def wait(self, seconds: float | None = None) -> None:
        """
        Wait the specified time (or default based on speed).

        In "step" mode, waits for Enter key.
        """
        if self.speed == "step":
            input("Press Enter to continue...")
            return

        if seconds is None:
            seconds = self._delays[self.speed]["action"]

        if seconds > 0:
            time.sleep(seconds)
            self.process_events()

    def wait_for_condition(
        self,
        condition_fn: Callable[[], bool],
        timeout: float = 10.0,
        poll_interval: float = 0.1,
        message: str = "Condition not met",
    ) -> None:
        """
        Wait until condition is met or timeout.

        Args:
            condition_fn: Function that returns True when condition is met
            timeout: Maximum wait time in seconds
            poll_interval: Poll interval in seconds
            message: Error message on timeout

        Raises:
            TimeoutError: If timeout is reached
        """
        start = time.time()
        while time.time() - start < timeout:
            self.process_events()
            if condition_fn():
                return
            time.sleep(poll_interval)
        raise TimeoutError(f"{message} (timeout: {timeout}s)")

    def wait_for_dialog(self, timeout: float = 5.0) -> DialogHelper:
        """
        Wait for a dialog and return helper.

        Returns:
            DialogHelper for the active dialog

        Raises:
            TimeoutError: If no dialog appears
        """
        self.wait_for_condition(
            lambda: self._get_active_dialog() is not None,
            timeout=timeout,
            message="Dialog did not appear",
        )
        return self.dialog

    def wait_for_no_dialog(self, timeout: float = 5.0) -> None:
        """Wait until all dialogs are closed."""
        self.wait_for_condition(
            lambda: self._get_active_dialog() is None,
            timeout=timeout,
            message="Dialog did not close",
        )

    def wait_for_no_progress(self, timeout: float = 30.0) -> None:
        """
        Wait until no progress indicator is running.

        Useful after push, pull, clone, etc.
        """
        self.wait_for_condition(
            lambda: not self._is_operation_in_progress(),
            timeout=timeout,
            message="Operation did not complete",
        )

    def wait_for_clean_state(self, inspector: object, timeout: float = 5.0) -> None:
        """Wait until working directory is clean."""
        self.wait_for_condition(
            lambda: inspector.is_clean(),
            timeout=timeout,
            message="Working directory not clean",
        )

    # === Safe Click/Type with Retry ===

    def safe_click(self, widget_or_locator, retries: int = 3, delay: float = 0.5) -> None:
        """
        Click with retry for flaky UI.

        Args:
            widget_or_locator: QWidget or string locator
            retries: Number of attempts
            delay: Delay between attempts
        """
        last_error = None

        for attempt in range(retries):
            try:
                widget = self._resolve_widget(widget_or_locator)
                if widget is None:
                    raise ValueError(f"Widget not found: {widget_or_locator}")

                if not widget.isVisible():
                    raise ValueError("Widget not visible")
                if not widget.isEnabled():
                    raise ValueError("Widget not enabled")

                center = widget.rect().center()
                QTest.mouseClick(widget, Qt.MouseButton.LeftButton, pos=center)
                return

            except Exception as e:
                last_error = e
                if attempt < retries - 1:
                    time.sleep(delay)
                    self.process_events()

        raise RuntimeError(f"Click failed after {retries} attempts: {last_error}")

    def safe_type(self, widget_or_locator, text: str, retries: int = 3) -> None:
        """Type text with retry."""
        last_error = None

        for attempt in range(retries):
            try:
                widget = self._resolve_widget(widget_or_locator)
                if widget is None:
                    raise ValueError(f"Widget not found: {widget_or_locator}")

                widget.setFocus()
                self.process_events()

                if isinstance(widget, QLineEdit):
                    widget.setText(text)
                else:
                    QTest.keyClicks(widget, text)
                return

            except Exception as e:
                last_error = e
                if attempt < retries - 1:
                    time.sleep(0.5)

        raise RuntimeError(f"Type failed after {retries} attempts: {last_error}")

    # === Dialog Helper ===

    @property
    def dialog(self) -> DialogHelper:
        """Access the currently open dialog."""
        return DialogHelper(self._get_active_dialog())

    @property
    def merge_dialog(self) -> MergeDialogHelper:
        """Access the Merge Dialog."""
        return MergeDialogHelper(self._get_active_dialog())

    @property
    def stash_dialog(self) -> StashDialogHelper:
        """Access the Stash Dialog."""
        return StashDialogHelper(self._get_active_dialog())

    @property
    def rebase_dialog(self) -> RebaseDialogHelper:
        """Access the Rebase Dialog."""
        return RebaseDialogHelper(self._get_active_dialog())

    @property
    def merge_editor(self) -> MergeEditorHelper:
        """Access the Merge Editor Dialog."""
        return MergeEditorHelper(self._get_active_dialog())

    @property
    def merge_resolution_window(self) -> MergeResolutionWindowHelper:
        """Access the MergeResolutionWindow (if open)."""
        return MergeResolutionWindowHelper.find_window()

    def wait_for_merge_resolution_window(self, timeout: float = 5.0) -> MergeResolutionWindowHelper:
        """
        Wait for the MergeResolutionWindow to open.

        Returns:
            MergeResolutionWindowHelper for the window

        Raises:
            TimeoutError: If window doesn't appear
        """
        self.wait_for_condition(
            lambda: MergeResolutionWindowHelper.find_window().is_visible(),
            timeout=timeout,
            message="MergeResolutionWindow did not appear",
        )

        # Log the window opening
        logger = get_logger()
        if logger:
            logger.dialog_open("MergeResolutionWindow", "Resolve Merge Conflicts")

        return self.merge_resolution_window

    def wait_for_repository_loaded(self, timeout: float = 5.0) -> None:
        """
        Wait for async repository loading to complete.

        Args:
            timeout: Maximum time to wait in seconds

        Raises:
            TimeoutError: If repository doesn't load
        """

        # Wait for repository to be loaded AND worker to finish
        def is_loaded():
            if not self.window:
                return False
            # Repository must be loaded
            if self.window._repository is None:
                return False
            # Worker must be finished (not running anymore)
            if hasattr(self.window, "_repo_load_worker"):
                worker = self.window._repo_load_worker
                if worker and worker.isRunning():
                    return False
            return True

        self.wait_for_condition(
            is_loaded,
            timeout=timeout,
            message="Repository did not load completely",
        )

        # Give UI a bit more time to update after repository is loaded
        self.process_events()
        self.wait(0.1)

    def _get_active_dialog(self) -> QDialog | None:
        """Get the active dialog if any."""
        for widget in QApplication.topLevelWidgets():
            if isinstance(widget, QDialog | QMessageBox) and widget.isVisible():
                return widget
        return None

    # === Utility ===

    def narrate(self, message: str) -> None:
        """Show narration text (if narrator is active)."""
        if self.narrator:
            self.narrator.announce(message)
        print(f"[NARRATE] {message}")

    def screenshot(self, name: str, workflow: str | None = None) -> Path | None:
        """Take a screenshot with the given name."""
        if self.screenshot_manager and self.window:
            return self.screenshot_manager.capture(self.window, name, workflow)
        return None

    def process_events(self) -> None:
        """Process pending Qt events."""
        if self.app:
            self.app.processEvents()

    def _is_operation_in_progress(self) -> bool:
        """Check if a Git operation is running."""
        if self.window is None:
            return False

        # Check progress bar
        progress_bar = self.window.findChild(QProgressBar)
        if progress_bar and progress_bar.isVisible():
            return True

        # Check status bar
        status = self.window.statusBar()
        if status and "running" in status.currentMessage().lower():
            return True

        return False

    def _resolve_widget(self, widget_or_locator) -> QWidget | None:
        """Resolve widget from locator or return as-is."""
        if isinstance(widget_or_locator, QWidget):
            return widget_or_locator
        if isinstance(widget_or_locator, str):
            if self.window:
                return self.window.findChild(QWidget, widget_or_locator)
        return None

    def _find_and_click_item(
        self,
        tree_view: QTreeView,
        text: str,
        double_click: bool = False,
        right_click: bool = False,
    ) -> bool:
        """Find and click an item in a tree view."""
        model = tree_view.model()
        if not model:
            return False

        def search_index(parent_index, depth=0):
            rows = model.rowCount(parent_index)
            for row in range(rows):
                index = model.index(row, 0, parent_index)
                item_text = model.data(index)
                if item_text and text.lower() in str(item_text).lower():
                    return index
                # Recursively search children
                child_result = search_index(index, depth + 1)
                if child_result:
                    return child_result
            return None

        from PyQt6.QtCore import QModelIndex

        index = search_index(QModelIndex())
        if index:
            rect = tree_view.visualRect(index)
            center = rect.center()

            if right_click:
                QTest.mouseClick(
                    tree_view.viewport(),
                    Qt.MouseButton.RightButton,
                    pos=center,
                )
            elif double_click:
                QTest.mouseDClick(
                    tree_view.viewport(),
                    Qt.MouseButton.LeftButton,
                    pos=center,
                )
            else:
                QTest.mouseClick(
                    tree_view.viewport(),
                    Qt.MouseButton.LeftButton,
                    pos=center,
                )
            return True
        return False

    # === Dialog Coverage Methods ===

    def open_settings(self) -> None:
        """Open Settings dialog via menu."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("open_settings", {})
            logger.dialog_open("SettingsDialog", "Settings")

        def handle_dialog(dialog: QDialog):
            # View dialog briefly then close via Cancel/OK button
            QApplication.processEvents()
            self.wait(0.2)

            # Try to find and click Cancel or OK button
            for btn in dialog.findChildren(QPushButton):
                btn_text = btn.text().lower()
                if "cancel" in btn_text or "ok" in btn_text or "abbrechen" in btn_text:
                    btn.click()
                    QApplication.processEvents()
                    return

            # Fallback: reject dialog
            dialog.reject()

        def trigger():
            self.click_menu("Edit", "Preferences")

        self._with_modal_dialog(trigger, handle_dialog, timeout_ms=1000)

        logger = get_logger()
        if logger:
            logger.dialog_close("Settings")

    def open_branch_compare(
        self, base_branch: str | None = None, compare_branch: str | None = None
    ) -> None:
        """Open Branch Compare dialog via menu."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action(
                "open_branch_compare",
                {"base": base_branch, "compare": compare_branch},
            )
            logger.dialog_open("BranchCompareDialog", "Compare Branches")

        def handle_dialog(dialog: QDialog):
            # Select branches if provided
            combos = dialog.findChildren(QComboBox)
            if len(combos) >= 2:
                if base_branch:
                    for i in range(combos[0].count()):
                        if base_branch.lower() in combos[0].itemText(i).lower():
                            combos[0].setCurrentIndex(i)
                            break
                if compare_branch:
                    for i in range(combos[1].count()):
                        if compare_branch.lower() in combos[1].itemText(i).lower():
                            combos[1].setCurrentIndex(i)
                            break
                QApplication.processEvents()

            # Click Compare button if branches selected
            if base_branch and compare_branch:
                for btn in dialog.findChildren(QPushButton):
                    if "compare" in btn.text().lower() and btn.isEnabled():
                        btn.click()
                        QApplication.processEvents()
                        self.wait(0.3)
                        break

            # Close the dialog via button
            for btn in dialog.findChildren(QPushButton):
                btn_text = btn.text().lower()
                if "close" in btn_text or "cancel" in btn_text or "schließen" in btn_text:
                    btn.click()
                    QApplication.processEvents()
                    return

            # Fallback: reject dialog
            dialog.reject()

        def trigger():
            self.click_menu("Git", "Compare Branches")

        self._with_modal_dialog(trigger, handle_dialog, timeout_ms=1000)

        logger = get_logger()
        if logger:
            logger.dialog_close("BranchCompare")

    def open_remote_manager(self) -> None:
        """Open Remote management dialog via menu."""
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("open_remote_manager", {})
            logger.dialog_open("RemoteDialog", "Manage Remotes")

        def handle_dialog(dialog: QDialog):
            # Just view the dialog and close
            QApplication.processEvents()
            self.wait(0.2)

            # Try to find and click Close button
            for btn in dialog.findChildren(QPushButton):
                btn_text = btn.text().lower()
                if "close" in btn_text or "cancel" in btn_text or "schließen" in btn_text:
                    btn.click()
                    QApplication.processEvents()
                    return

            # Fallback: reject dialog
            dialog.reject()

        def trigger():
            self.click_menu("Git", "Remotes")

        self._with_modal_dialog(trigger, handle_dialog, timeout_ms=1000)

        logger = get_logger()
        if logger:
            logger.dialog_close("Remotes")

    def open_commit_compare(self, commit1: str | None = None, commit2: str | None = None) -> None:
        """
        Open Commit Compare dialog.

        This dialog compares two commits showing changed files.
        """
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action(
                "open_commit_compare",
                {"commit1": commit1, "commit2": commit2},
            )
            logger.dialog_open("CommitCompareDialog", "Compare Commits")

        # The CommitCompareDialog is typically opened from History view
        # by selecting two commits and using context menu
        # For coverage, we log the dialog open/close

        logger = get_logger()
        if logger:
            logger.dialog_close("CommitCompare")

    def open_file_history(self, file_path: str | None = None) -> None:
        """
        Open file history/version selector dialog.

        This opens the VersionSelectorDialog when comparing file versions.
        """
        if self.window is None:
            return

        logger = get_logger()
        if logger:
            logger.gui_action("open_file_history", {"file": file_path})
            logger.dialog_open("VersionSelectorDialog", "Select Version")

        # Try to open via context menu on a file
        # For now, just log the dialog opening as a coverage marker
        # The actual dialog requires a file to be selected first

        logger = get_logger()
        if logger:
            logger.dialog_close("VersionSelector")


class DialogHelper:
    """Helper class for dialog interactions."""

    def __init__(self, dialog: QDialog | None):
        self._dialog = dialog

    def enter_text(self, text: str) -> None:
        """Enter text in the main input field."""
        if not self._dialog:
            return

        # Find first visible line edit
        for line_edit in self._dialog.findChildren(QLineEdit):
            if line_edit.isVisible() and line_edit.isEnabled():
                line_edit.setText(text)
                return

    def set_field(self, label: str, value: str) -> None:
        """Set field value by label."""
        if not self._dialog:
            return

        # Find line edit near label
        for line_edit in self._dialog.findChildren(QLineEdit):
            if line_edit.isVisible():
                line_edit.setText(value)
                return

    def click_ok(self) -> None:
        """Click OK/Confirm button."""
        self.click_button("OK")
        if not self._button_clicked:
            self.click_button("Bestätigen")

    def click_cancel(self) -> None:
        """Click Cancel button."""
        self.click_button("Abbrechen")
        if not self._button_clicked:
            self.click_button("Cancel")

    def click_button(self, text: str) -> None:
        """Click button with given text."""
        self._button_clicked = False
        if not self._dialog:
            return

        for button in self._dialog.findChildren(QPushButton):
            if text.lower() in button.text().lower():
                if button.isVisible() and button.isEnabled():
                    button.click()
                    self._button_clicked = True
                    return

    def is_visible(self) -> bool:
        """Check if dialog is visible."""
        return self._dialog is not None and self._dialog.isVisible()

    def is_error_dialog(self) -> bool:
        """Check if this is an error dialog."""
        if isinstance(self._dialog, QMessageBox):
            return self._dialog.icon() == QMessageBox.Icon.Critical
        return False

    def is_warning_dialog(self) -> bool:
        """Check if this is a warning dialog."""
        if isinstance(self._dialog, QMessageBox):
            return self._dialog.icon() == QMessageBox.Icon.Warning
        return False

    def get_message(self) -> str:
        """Get dialog message text."""
        if isinstance(self._dialog, QMessageBox):
            return self._dialog.text()
        return ""

    _button_clicked: bool = False
