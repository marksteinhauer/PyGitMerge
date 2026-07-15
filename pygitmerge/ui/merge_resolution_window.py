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
Merge resolution window combining conflict list and 3-way editor.
"""

import time
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.commands.merge_command import MergeCommand
from pygitmerge.ui.conflict_list_view import ConflictListView
from pygitmerge.ui.merge_editor import MergeEditorDialog
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors
from pygitmerge.ui.unified_diff_view import UnifiedDiffView
from pygitmerge.utils.logging_config import get_logger
from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

logger = get_logger(__name__)


class MergeResolutionWindow(QMainWindow):
    """
    Main window for resolving merge conflicts.

    Features:
    - Conflict list on the left
    - 3-way merge editor on the right
    - Complete merge button
    - Abort merge button
    - Progress tracking
    """

    # Signal emitted when merge is completed or aborted
    merge_completed = pyqtSignal()
    merge_aborted = pyqtSignal()
    # Signal emitted when a conflict is resolved (for GUI refresh)
    repository_changed = pyqtSignal()

    def __init__(self, merge_command: MergeCommand, parent=None):
        """
        Initialize merge resolution window.

        Args:
            merge_command: MergeCommand instance
            parent: Parent widget
        """
        super().__init__(parent)

        self._merge_command = merge_command
        self._is_closing = False  # Track if we're already closing
        self._open_time = time.time()

        self.setWindowTitle(self.tr("Resolve Merge Conflicts"))
        self.setMinimumSize(1200, 800)

        # Prevent this window from closing the entire application
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        # Delete the window when closed to prevent re-triggering closeEvent
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

        self._setup_ui()
        self._load_conflicts()

        logger.info("[WINDOW_OPEN] MergeResolutionWindow")

    def _setup_ui(self) -> None:
        """Setup UI components."""
        # Create toolbar
        self._create_toolbar()

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(8, 4, 8, 8)  # Reduce top margin
        layout.setSpacing(8)

        # Main splitter - conflict list (left) and editor (right)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left side - conflict list
        self.conflict_list = ConflictListView()
        self.conflict_list.conflict_selected.connect(self._on_conflict_double_clicked)
        # Also connect to selection changes for single-click preview
        self.conflict_list.conflict_table.itemSelectionChanged.connect(
            self._on_conflict_selection_changed
        )
        splitter.addWidget(self.conflict_list)

        # Right side - unified diff view
        self.diff_view = UnifiedDiffView(self._merge_command)
        # Connect "Open Merge Editor" button to open modal editor
        self.diff_view.open_editor_button.clicked.connect(self._on_open_merge_editor)
        splitter.addWidget(self.diff_view)

        # Set initial sizes (list 50%, editor 50%)
        splitter.setSizes([500, 500])

        layout.addWidget(splitter)

        # Bottom buttons
        button_layout = QHBoxLayout()

        self.abort_button = QPushButton(self.tr("Abort Merge"))
        self.abort_button.clicked.connect(self._on_abort_merge)
        button_layout.addWidget(self.abort_button)

        button_layout.addStretch()

        colors = get_diff_colors()
        self.complete_button = QPushButton(self.tr("Complete Merge"))
        self.complete_button.setEnabled(False)
        bg_color = colors.MERGE_COMPLETE_BUTTON_BG.name()
        fg_color = colors.MERGE_COMPLETE_BUTTON_FG.name()
        self.complete_button.setStyleSheet(
            f"font-weight: bold; padding: 8px 16px; background-color: {bg_color}; color: {fg_color};"
        )
        self.complete_button.clicked.connect(self._on_complete_merge)
        button_layout.addWidget(self.complete_button)

        layout.addLayout(button_layout)

    def _create_toolbar(self) -> None:
        """Create toolbar with actions."""
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        # Refresh action
        refresh_action = toolbar.addAction("🔄 " + self.tr("Refresh"))
        refresh_action.triggered.connect(self._load_conflicts)

        # Status label (doubles as spacer to push help button to the right)
        colors = get_diff_colors()
        bg_color = colors.MERGE_STATUS_PENDING_BG.name()
        self.status_frame = QFrame()
        self.status_frame.setStyleSheet(
            f"QFrame {{ background-color: {bg_color}; border-radius: 5px; }}"
        )
        self.status_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        status_frame_layout = QHBoxLayout(self.status_frame)
        status_frame_layout.setContentsMargins(10, 0, 10, 0)
        self.status_label = QLabel()
        self.status_label.setStyleSheet("font-size: 13px; background: transparent;")
        status_frame_layout.addWidget(self.status_label)
        toolbar.addWidget(self.status_frame)

        # Help button (consistent with rest of app)
        from pygitmerge.ui.help_button import HelpButton

        help_btn = HelpButton(
            "features/merge-resolution",
            tooltip=self.tr("Help for merge conflict resolution"),
            parent=self,
        )
        toolbar.addWidget(help_btn)

    def _load_conflicts(self) -> None:
        """Load conflicts from merge command."""
        try:
            state = self._merge_command.get_merge_state()

            self.conflict_list.set_conflicts(state.conflicts)
            self._update_status(state)

            # Check if all resolved
            if state.all_resolved:
                self.complete_button.setEnabled(True)
            else:
                self.complete_button.setEnabled(False)

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Loading Conflicts"),
                self.tr("Failed to load conflicts:\n\n{error}").format(error=str(e)),
            )

    def _update_status(self, state) -> None:
        """Update status label using centralized theme-aware colors."""
        colors = get_diff_colors()
        total = state.total_conflicts
        resolved = state.resolved_conflicts
        remaining = state.remaining_conflicts

        if state.all_resolved:
            status_text = self.tr("All conflicts resolved! ({total}/{total})").format(total=total)
            self.status_label.setText(
                f"<span style='color: green; font-weight: bold;'>✓ {status_text}</span>"
            )
            bg_color = colors.MERGE_STATUS_RESOLVED_BG.name()
            self.status_frame.setStyleSheet(
                f"QFrame {{ background-color: {bg_color}; border-radius: 5px; }}"
            )
        else:
            status_text = self.tr(
                "{resolved}/{total} conflicts resolved ({remaining} remaining)"
            ).format(resolved=resolved, total=total, remaining=remaining)
            self.status_label.setText(f"<b>{self.tr('Merge Status')}:</b> {status_text}")
            bg_color = colors.MERGE_STATUS_PENDING_BG.name()
            self.status_frame.setStyleSheet(
                f"QFrame {{ background-color: {bg_color}; border-radius: 5px; }}"
            )

    def _on_conflict_selection_changed(self) -> None:
        """Handle conflict selection change (single-click) - show diff preview."""
        conflict = self.conflict_list.get_selected_conflict()
        if conflict:
            self.diff_view.load_conflict(conflict.file_path)
        else:
            self.diff_view.clear()

    def _on_conflict_double_clicked(self, file_path: Path) -> None:
        """Handle conflict double-click - open modal merge editor."""
        self._open_modal_editor(file_path)

    def _on_open_merge_editor(self) -> None:
        """Handle 'Open Merge Editor' button click - open modal editor."""
        current_file = self.diff_view.current_file
        if current_file:
            self._open_modal_editor(current_file)

    def _open_modal_editor(self, file_path: Path) -> None:
        """
        Open modal merge editor for a conflict.

        Args:
            file_path: Path to conflicted file (may be relative to repo root)
        """
        try:
            # Resolve relative paths against repo root
            repo_path = Path(self._merge_command._git.repo_path)
            abs_file_path = file_path if file_path.is_absolute() else repo_path / file_path

            # Get conflict content
            conflict_content = self._merge_command.get_conflict_content(file_path)

            # Get merge state for branch name
            state = self._merge_command.get_merge_state()
            incoming_name = state.source_branch or "incoming"

            # Create modal dialog
            dialog = MergeEditorDialog(self)

            # Load conflict file
            dialog.load_conflict_file(
                content=conflict_content.conflicted_content,
                incoming_name=incoming_name,
                file_path=str(file_path),
                base_content=conflict_content.base_content or "",
            )

            # Show modal (blocks until closed)
            result = dialog.exec()

            # If saved (accepted), save resolution to disk and update status
            if result == QDialog.DialogCode.Accepted:
                # Get the resolved content from dialog
                resolved_content = dialog.get_result_text()

                # Write to file (use absolute path resolved against repo root)
                abs_file_path.write_text(resolved_content, encoding="utf-8")

                # Stage if requested
                if dialog.should_stage_after_save():
                    try:
                        # Stage the resolved file using git add
                        import subprocess

                        subprocess.run(
                            ["git", "add", str(file_path)],
                            cwd=self._merge_command._git.repo_path,
                            check=True,
                            capture_output=True,
                            **get_subprocess_kwargs(),
                        )
                    except Exception as stage_error:
                        # Don't fail if staging fails, just warn
                        QMessageBox.warning(
                            self,
                            self.tr("Staging Failed"),
                            self.tr("File saved but staging failed:\n\n{error}").format(
                                error=str(stage_error)
                            ),
                        )

                # Reload conflicts to update status
                self._on_conflict_resolved(file_path)

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Opening Merge Editor"),
                self.tr("Failed to open merge editor for {file_path}:\n\n{error}").format(
                    file_path=file_path, error=str(e)
                ),
            )

    def _on_conflict_resolved(self, file_path: Path) -> None:
        """Handle conflict resolution."""
        # Reload conflicts to update status
        self._load_conflicts()

        # Emit signal to notify parent to refresh entire GUI
        # (Files tab, Changes tab, etc.)
        self.repository_changed.emit()

    def _on_complete_merge(self) -> None:
        """Handle complete merge button."""
        # Verify all conflicts are resolved
        state = self._merge_command.get_merge_state()

        if not state.all_resolved:
            QMessageBox.warning(
                self,
                self.tr("Conflicts Remaining"),
                self.tr("Cannot complete merge: {count} conflict(s) remain unresolved.").format(
                    count=state.remaining_conflicts
                ),
            )
            return

        # Confirm completion
        reply = QMessageBox.question(
            self,
            self.tr("Complete Merge"),
            self.tr(
                "Complete merge by creating merge commit?\n\nMerging: {source} → {target}"
            ).format(source=state.source_branch, target=state.target_branch),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            # Complete merge
            commit_sha = self._merge_command.complete_merge()

            QMessageBox.information(
                self,
                self.tr("Merge Completed"),
                self.tr("Merge completed successfully!\n\nMerge commit: {commit}").format(
                    commit=commit_sha[:8]
                ),
            )

            # Close window first, then emit signal so the MainWindow
            # is active and visible when _on_refresh() repaints the UI
            self.close()
            self.merge_completed.emit()

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Completing Merge"),
                self.tr("Failed to complete merge:\n\n{error}").format(error=str(e)),
            )

    def _on_abort_merge(self) -> None:
        """Handle abort merge button."""
        reply = QMessageBox.question(
            self,
            self.tr("Abort Merge"),
            self.tr(
                "Abort merge and discard all changes?\n\n"
                "This will reset your working directory to the state before the merge."
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self._merge_command.abort_merge()

            QMessageBox.information(
                self,
                self.tr("Merge Aborted"),
                self.tr("Merge has been aborted. Your working directory has been reset."),
            )

            # Close window first, then emit signal so the MainWindow
            # is active and visible when _on_refresh() repaints the UI
            self.close()
            self.merge_aborted.emit()

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Aborting Merge"),
                self.tr("Failed to abort merge:\n\n{error}").format(error=str(e)),
            )

    def closeEvent(self, event):
        """Handle window close event."""
        # Prevent re-entry if already closing
        if self._is_closing:
            event.accept()
            return

        # If window is not visible, it's already closed
        if not self.isVisible():
            event.accept()
            return

        # Only show dialog for spontaneous closes (user-initiated, not programmatic)
        # When parent window closes, Qt closes children programmatically - don't show dialog again
        if event.spontaneous() and self._merge_command.is_merge_in_progress():
            reply = QMessageBox.question(
                self,
                self.tr("Merge In Progress"),
                self.tr(
                    "Merge is still in progress. Close window?\n\n"
                    "You can resume the merge resolution later."
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )

            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        # Mark as closing to prevent re-entry
        self._is_closing = True

        duration = time.time() - self._open_time
        logger.info(f"[WINDOW_CLOSE] MergeResolutionWindow | duration={duration:.2f}s")

        event.accept()
