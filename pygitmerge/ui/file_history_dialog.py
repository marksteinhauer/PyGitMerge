# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""File History Explorer Dialog - View complete file history with filters and comparisons."""

import logging
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QProgressDialog,
    QPushButton,
    QSplitter,
    QTextEdit,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.file_history_manager import FileHistoryManager
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.file_history import (
    CommitType,
    FileHistoryEntry,
    FileHistoryFilters,
)
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.file_history_widgets import CommitTimelineItem
from pygitmerge.ui.help_button import HelpButtonSmall
from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog
from pygitmerge.ui.unified_diff_view import UnifiedDiffHighlighter

logger = logging.getLogger(__name__)


class FileHistoryDialog(BaseDialog):
    """
    Dialog for exploring complete file history with advanced filtering.

    Features:
    - Timeline view of all file changes
    - Advanced filters (date, author, message, commit type)
    - Rename tracking across commits
    - Side-by-side diff preview
    - Pin versions for quick comparison
    - Restore file to any historical version

    Signals:
        history_loaded(int): Emitted when history loaded (arg: commit count)
        commit_selected(str): Emitted when user selects commit (arg: SHA)
        file_restored(str): Emitted when file restored to version (arg: SHA)
    """

    history_loaded = pyqtSignal(int)
    commit_selected = pyqtSignal(str)
    file_restored = pyqtSignal(str)

    def __init__(
        self,
        file_path: Path,
        git_wrapper: GitWrapper,
        parent: QWidget | None = None,
    ):
        """
        Initialize File History Explorer dialog.

        Args:
            file_path: Path to file (relative to repository root)
            git_wrapper: GitWrapper instance for Git operations
            parent: Optional parent widget
        """
        self._file_path = file_path
        self._git = git_wrapper
        self._manager = FileHistoryManager(git_wrapper)

        # Data
        self._entries: list[FileHistoryEntry] = []
        self._pinned_entry: FileHistoryEntry | None = None

        # Track current comparison shown in diff preview
        self._comparison_left_entry: FileHistoryEntry | None = None
        self._comparison_right_entry: FileHistoryEntry | None = None
        self._comparison_left_label: str = ""
        self._comparison_right_label: str = ""

        # Loading state
        self._loading_cancelled = False

        # UI Components (will be created in _setup_ui)
        self._timeline_list: QListWidget | None = None
        self._diff_preview: QTextEdit | None = None
        self._diff_highlighter = None  # Syntax highlighter for diff preview
        self._search_box: QLineEdit | None = None
        self._date_from: QDateEdit | None = None
        self._date_to: QDateEdit | None = None
        self._author_combo: QComboBox | None = None
        self._type_combo: QComboBox | None = None
        self._follow_renames_cb: QCheckBox | None = None
        self._status_label: QLabel | None = None
        # Header action buttons
        self._diff_dialog_btn: QPushButton | None = None
        self._compare_btn: QPushButton | None = None
        self._restore_btn: QPushButton | None = None

        super().__init__(parent, file_path=str(file_path))

        self._setup_ui()
        self._load_history()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(
            self.tr("File History - {filename}").format(filename=self._file_path.name)
        )
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)

        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Toolbar with filters
        toolbar = self._create_toolbar()
        layout.addWidget(toolbar)

        # Main content area: Timeline (left) | Diff Preview (right)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Timeline view
        timeline_widget = self._create_timeline_view()
        splitter.addWidget(timeline_widget)

        # Diff preview pane
        diff_widget = self._create_diff_preview()
        splitter.addWidget(diff_widget)

        # Set initial splitter sizes (35% timeline, 65% diff)
        splitter.setSizes([350, 650])

        layout.addWidget(splitter)

        # Status bar at bottom
        status_bar = self._create_status_bar()
        layout.addWidget(status_bar)

    def _create_toolbar(self) -> QToolBar:
        """Create filter toolbar."""
        toolbar = QToolBar(self.tr("Filters"))
        toolbar.setMovable(False)

        # Search box
        toolbar.addWidget(QLabel(self.tr("Search:")))
        self._search_box = QLineEdit()
        self._search_box.setPlaceholderText(self.tr("Filter by commit message..."))
        self._search_box.setMaximumWidth(200)
        self._search_box.textChanged.connect(self._on_filter_changed)
        toolbar.addWidget(self._search_box)

        toolbar.addSeparator()

        # Author filter
        toolbar.addWidget(QLabel(self.tr("Author:")))
        self._author_combo = QComboBox()
        self._author_combo.addItem(self.tr("All Authors"))
        self._author_combo.setMaximumWidth(150)
        self._author_combo.currentTextChanged.connect(self._on_filter_changed)
        toolbar.addWidget(self._author_combo)

        toolbar.addSeparator()

        # Commit type filter
        toolbar.addWidget(QLabel(self.tr("Type:")))
        self._type_combo = QComboBox()
        self._type_combo.addItem(self.tr("All Types"))
        for ctype in CommitType:
            self._type_combo.addItem(f"{ctype.icon} {ctype.display_name}", ctype)
        self._type_combo.setMaximumWidth(150)
        self._type_combo.currentIndexChanged.connect(self._on_filter_changed)
        toolbar.addWidget(self._type_combo)

        toolbar.addSeparator()

        # Follow renames checkbox
        self._follow_renames_cb = QCheckBox(self.tr("Follow renames"))
        self._follow_renames_cb.setChecked(True)
        self._follow_renames_cb.setToolTip(self.tr("Track file across renames (git log --follow)"))
        self._follow_renames_cb.stateChanged.connect(self._on_follow_renames_changed)
        toolbar.addWidget(self._follow_renames_cb)

        toolbar.addSeparator()

        # Clear filters button
        clear_btn = QPushButton(self.tr("Clear Filters"))
        clear_btn.setToolTip(self.tr("Reset all filters to defaults"))
        clear_btn.clicked.connect(self._on_clear_filters)
        toolbar.addWidget(clear_btn)

        toolbar.addSeparator()

        # Help button
        help_btn = HelpButtonSmall(
            "features/file-history", tooltip=self.tr("Help: File History Explorer")
        )
        toolbar.addWidget(help_btn)

        return toolbar

    def _create_timeline_view(self) -> QWidget:
        """Create timeline view widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Header
        header_label = QLabel(self.tr("Commit Timeline"))
        header_label.setStyleSheet("font-weight: bold; font-size: 12pt; padding: 5px;")
        layout.addWidget(header_label)

        # Timeline list
        self._timeline_list = QListWidget()
        self._timeline_list.setAlternatingRowColors(True)
        self._timeline_list.currentItemChanged.connect(self._on_commit_selected)
        layout.addWidget(self._timeline_list)

        return widget

    def _create_diff_preview(self) -> QWidget:
        """Create diff preview widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Header with actions
        header_layout = QHBoxLayout()
        header_label = QLabel(self.tr("Diff Preview"))
        header_label.setStyleSheet("font-weight: bold; font-size: 12pt; padding: 5px;")
        header_layout.addWidget(header_label)

        header_layout.addStretch()

        # Action buttons
        self._diff_dialog_btn = QPushButton(self.tr("📊 Side-by-Side Diff"))
        self._diff_dialog_btn.setToolTip(
            self.tr("Open side-by-side diff dialog for detailed comparison")
        )
        self._diff_dialog_btn.clicked.connect(self._on_open_diff_dialog)
        self._diff_dialog_btn.setEnabled(False)  # Disabled until commit selected
        header_layout.addWidget(self._diff_dialog_btn)

        self._compare_btn = QPushButton(self.tr("Compare with Pinned"))
        self._compare_btn.setToolTip(self.tr("Compare with pinned version"))
        self._compare_btn.clicked.connect(self._on_compare_with_pinned)
        self._compare_btn.setEnabled(False)  # Disabled until version pinned
        header_layout.addWidget(self._compare_btn)

        self._restore_btn = QPushButton(self.tr("Restore This Version"))
        self._restore_btn.setToolTip(self.tr("Restore file to this version"))
        self._restore_btn.clicked.connect(self._on_restore_version)
        self._restore_btn.setEnabled(False)  # Disabled until commit selected
        header_layout.addWidget(self._restore_btn)

        layout.addLayout(header_layout)

        # Diff text editor
        self._diff_preview = QTextEdit()
        self._diff_preview.setReadOnly(True)
        self._diff_preview.setFont(self._get_monospace_font())
        self._diff_preview.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)

        # Apply unified diff syntax highlighter
        self._diff_highlighter = UnifiedDiffHighlighter(self._diff_preview.document())

        layout.addWidget(self._diff_preview)

        return widget

    def _create_status_bar(self) -> QWidget:
        """Create status bar widget (theme-aware)."""
        widget = QWidget()
        widget.setObjectName("statusBar")
        widget.setStyleSheet(
            "QWidget#statusBar { background-color: palette(window); border-top: 1px solid palette(mid); }"
        )
        widget.setMaximumHeight(30)  # Keep status bar compact

        layout = QHBoxLayout(widget)
        layout.setContentsMargins(8, 3, 8, 3)  # Reduced margins for compact look
        layout.setSpacing(4)

        self._status_label = QLabel(self.tr("Loading file history..."))
        self._status_label.setStyleSheet("font-size: 9pt; color: palette(window-text);")
        layout.addWidget(self._status_label)
        layout.addStretch()

        return widget

    def _load_history(self) -> None:
        """Load file history from git with progress dialog."""
        # Reset cancellation flag
        self._loading_cancelled = False

        # Create progress dialog
        progress = QProgressDialog(
            self.tr("Loading commit history for {filename}...").format(
                filename=self._file_path.name
            ),
            self.tr("Cancel"),
            0,
            0,  # Indeterminate progress (no max value)
            self,
        )
        progress.setWindowTitle(self.tr("Loading History"))
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(500)  # Only show if loading takes > 500ms
        progress.setAutoClose(True)
        progress.setAutoReset(False)

        # Connect cancel signal
        progress.canceled.connect(self._on_loading_cancelled)

        try:
            # Show progress dialog and process events to make it visible
            progress.setValue(0)
            QApplication.processEvents()

            # Build filters from UI
            filters = self._build_filters()

            # Load history using manager (this is the blocking call)
            self._entries = self._manager.load_history(self._file_path, filters)

            # Check if user cancelled during loading
            if self._loading_cancelled:
                logger.info("File history loading cancelled by user")
                self._status_label.setText(self.tr("Loading cancelled"))
                progress.close()
                return

            # Populate UI
            self._populate_timeline()
            self._populate_author_filter()

            # Update status
            self._update_status()

            # Emit signal
            self.history_loaded.emit(len(self._entries))

        except Exception as e:
            self._status_label.setText(self.tr("Error loading history: {error}").format(error=e))
            logger.error(f"Failed to load file history for {self._file_path}: {e}")
        finally:
            # Always close progress dialog
            progress.close()

    def _on_loading_cancelled(self) -> None:
        """Handle user cancelling the history load."""
        self._loading_cancelled = True
        logger.info("User requested to cancel file history loading")

    def _populate_timeline(self) -> None:
        """Populate timeline list with commit entries."""
        if self._timeline_list is None:
            logger.warning("Timeline list is None, cannot populate")
            return

        self._timeline_list.clear()
        logger.info(f"Populating timeline with {len(self._entries)} entries")

        for i, entry in enumerate(self._entries):
            # Create custom widget for this entry
            widget = CommitTimelineItem(entry)
            widget.pin_clicked.connect(lambda e=entry: self._on_pin_clicked(e))
            widget.compare_clicked.connect(lambda e=entry: self._on_compare_clicked(e))
            widget.double_clicked.connect(lambda e=entry: self._on_entry_double_clicked(e))

            # Enable compare button if we have a pinned entry
            widget.set_compare_enabled(self._pinned_entry is not None)

            # Create list item and set widget
            item = QListWidgetItem(self._timeline_list)
            size_hint = widget.sizeHint()
            logger.debug(
                f"Entry {i}: {entry.short_sha}, widget sizeHint: {size_hint.width()}x{size_hint.height()}"
            )
            item.setSizeHint(size_hint)
            item.setData(Qt.ItemDataRole.UserRole, entry)

            self._timeline_list.addItem(item)
            self._timeline_list.setItemWidget(item, widget)

        logger.info(f"Timeline populated: {self._timeline_list.count()} items")

        # Auto-select first commit to show diff
        if self._timeline_list.count() > 0:
            self._timeline_list.setCurrentRow(0)

    def _format_timeline_item(self, entry: FileHistoryEntry) -> str:
        """Format timeline item text."""
        # Icon + SHA + Message
        icon = entry.commit_type.icon
        sha = entry.short_sha
        msg = entry.message_short

        # Add rename info if applicable
        if entry.was_renamed:
            msg += f" [{entry.old_file_path.name} → {entry.file_path.name}]"

        # Add stats
        stats = f"+{entry.lines_added}/-{entry.lines_deleted}"

        return f"{icon} {sha}  {msg}  ({stats})"

    def _populate_author_filter(self) -> None:
        """Populate author filter combo with unique authors."""
        if not self._author_combo:
            return

        authors = sorted({entry.author for entry in self._entries})
        current = self._author_combo.currentText()

        # Block signals to prevent recursion when updating combo box
        self._author_combo.blockSignals(True)

        self._author_combo.clear()
        self._author_combo.addItem(self.tr("All Authors"))
        self._author_combo.addItems(authors)

        # Restore selection if it still exists
        index = self._author_combo.findText(current)
        if index >= 0:
            self._author_combo.setCurrentIndex(index)

        # Re-enable signals
        self._author_combo.blockSignals(False)

    def _build_filters(self) -> FileHistoryFilters:
        """Build FileHistoryFilters from current UI state."""
        # Get selected commit type
        commit_types = None
        if self._type_combo and self._type_combo.currentIndex() > 0:
            ctype = self._type_combo.currentData()
            if ctype:
                commit_types = [ctype]

        # Get selected author
        author = None
        if self._author_combo and self._author_combo.currentIndex() > 0:
            author = self._author_combo.currentText()

        # Get search text
        message_filter = None
        if self._search_box and self._search_box.text():
            message_filter = self._search_box.text()

        return FileHistoryFilters(
            follow_renames=self._follow_renames_cb.isChecked() if self._follow_renames_cb else True,
            author=author,
            message_filter=message_filter,
            commit_types=commit_types,
            limit=1000,  # High limit for comprehensive history
        )

    def _update_status(self) -> None:
        """Update status bar with current info."""
        if not self._status_label:
            return

        count = len(self._entries)
        if count == 0:
            self._status_label.setText(self.tr("No commits found"))
        elif count == 1:
            self._status_label.setText(self.tr("1 commit"))
        else:
            # Show date range if entries exist
            oldest = self._entries[-1].date_formatted if self._entries else ""
            newest = self._entries[0].date_formatted if self._entries else ""
            self._status_label.setText(
                self.tr("{count} commits | {oldest} to {newest}").format(
                    count=count, oldest=oldest, newest=newest
                )
            )

    def _on_commit_selected(self, current, previous) -> None:
        """Handle commit selection in timeline."""
        if not current:
            # No selection - disable buttons
            self._update_header_buttons()
            return

        entry: FileHistoryEntry = current.data(Qt.ItemDataRole.UserRole)
        if not entry:
            self._update_header_buttons()
            return

        # Emit signal
        self.commit_selected.emit(entry.sha)

        # Load diff preview
        self._show_diff_preview(entry)

        # Update button states
        self._update_header_buttons()

    def _show_diff_preview(self, entry: FileHistoryEntry) -> None:
        """Show diff for selected commit."""
        if not self._diff_preview:
            return

        try:
            diff_text = self._manager.get_diff_for_entry(entry)
            self._diff_preview.setPlainText(diff_text)

            # Track comparison: entry vs. its parent
            parent_sha = self._git.get_commit_parent_sha(entry.sha)
            if parent_sha:
                # Create a pseudo-entry for parent (we don't have full FileHistoryEntry)
                self._comparison_right_entry = entry
                self._comparison_left_entry = None  # We don't have full parent entry
                self._comparison_left_label = self.tr("Parent ({sha})").format(sha=parent_sha[:7])
                self._comparison_right_label = self.tr("This Commit ({sha})").format(
                    sha=entry.short_sha
                )
            else:
                # Root commit: no parent
                self._comparison_right_entry = entry
                self._comparison_left_entry = None
                self._comparison_left_label = self.tr("Parent (none - root commit)")
                self._comparison_right_label = self.tr("This Commit ({sha})").format(
                    sha=entry.short_sha
                )

        except Exception as e:
            self._diff_preview.setPlainText(self.tr("Error loading diff: {error}").format(error=e))

    def _on_filter_changed(self) -> None:
        """Handle filter changes - reload history."""
        self._load_history()

    def _on_follow_renames_changed(self, state: int) -> None:
        """Handle follow renames checkbox change."""
        self._load_history()

    def _on_clear_filters(self) -> None:
        """Clear all filters and reload."""
        # Block signals to prevent multiple _load_history() calls
        if self._search_box:
            self._search_box.blockSignals(True)
            self._search_box.clear()
            self._search_box.blockSignals(False)

        if self._author_combo:
            self._author_combo.blockSignals(True)
            self._author_combo.setCurrentIndex(0)
            self._author_combo.blockSignals(False)

        if self._type_combo:
            self._type_combo.blockSignals(True)
            self._type_combo.setCurrentIndex(0)
            self._type_combo.blockSignals(False)

        if self._follow_renames_cb:
            self._follow_renames_cb.blockSignals(True)
            self._follow_renames_cb.setChecked(True)
            self._follow_renames_cb.blockSignals(False)

        # Now load history once
        self._load_history()

    def _on_pin_clicked(self, entry: FileHistoryEntry) -> None:
        """Handle pin button click."""
        if self._pinned_entry == entry:
            # Unpin
            self._pinned_entry = None
            logger.info(f"Unpinned version {entry.short_sha}")
        else:
            # Pin this version (unpin previous if any)
            if self._pinned_entry:
                logger.info(f"Unpinned version {self._pinned_entry.short_sha}")
            self._pinned_entry = entry
            logger.info(f"Pinned version {entry.short_sha}")

        # Update all timeline widgets
        self._update_timeline_widgets()

    def _on_compare_clicked(self, entry: FileHistoryEntry) -> None:
        """Handle compare button click - compare with pinned version."""
        if not self._pinned_entry:
            return

        try:
            # Get diff between pinned and this version
            diff_text = self._manager.compare_commits(
                self._pinned_entry.sha, entry.sha, self._file_path
            )

            # Update diff preview with comparison
            if self._diff_preview:
                header = (
                    self.tr("Comparing:\n")
                    + self.tr("  FROM: {sha} {message}\n").format(
                        sha=self._pinned_entry.short_sha, message=self._pinned_entry.message_short
                    )
                    + self.tr("  TO:   {sha} {message}\n\n").format(
                        sha=entry.short_sha, message=entry.message_short
                    )
                )
                self._diff_preview.setPlainText(header + diff_text)

            # Track comparison: pinned entry vs. selected entry
            self._comparison_left_entry = self._pinned_entry
            self._comparison_right_entry = entry
            self._comparison_left_label = self.tr("Pinned ({sha})").format(
                sha=self._pinned_entry.short_sha
            )
            self._comparison_right_label = self.tr("Selected ({sha})").format(sha=entry.short_sha)

            logger.info(f"Compared {self._pinned_entry.short_sha} with {entry.short_sha}")

        except Exception as e:
            if self._diff_preview:
                self._diff_preview.setPlainText(
                    self.tr("Error comparing commits: {error}").format(error=e)
                )
            logger.error(f"Failed to compare commits: {e}")

    def _on_entry_double_clicked(self, entry: FileHistoryEntry) -> None:
        """Handle double-click on timeline entry."""
        # Select the item in the list
        for i in range(self._timeline_list.count()):
            item = self._timeline_list.item(i)
            if item and item.data(Qt.ItemDataRole.UserRole) == entry:
                self._timeline_list.setCurrentItem(item)
                break

    def _update_timeline_widgets(self) -> None:
        """Update all timeline widgets (pin states, compare button states)."""
        if self._timeline_list is None:
            return

        has_pinned = self._pinned_entry is not None

        for i in range(self._timeline_list.count()):
            item = self._timeline_list.item(i)
            if not item:
                continue

            widget = self._timeline_list.itemWidget(item)
            if not isinstance(widget, CommitTimelineItem):
                continue

            entry = widget.get_entry()

            # Update pin state
            is_pinned = has_pinned and entry == self._pinned_entry
            widget.set_pinned(is_pinned)

            # Enable compare button if we have a pinned entry and this is not the pinned one
            can_compare = has_pinned and entry != self._pinned_entry
            widget.set_compare_enabled(can_compare)

        # Also update header buttons
        self._update_header_buttons()

    def _update_header_buttons(self) -> None:
        """Update header action button states based on current selection and pinned state."""
        # Check if we have a commit selected
        has_selection = False
        if self._timeline_list:
            current_item = self._timeline_list.currentItem()
            if current_item:
                entry = current_item.data(Qt.ItemDataRole.UserRole)
                has_selection = entry is not None

        # Check if we have a pinned entry and it's different from current
        has_pinned = self._pinned_entry is not None
        can_compare = False
        if has_pinned and has_selection and self._timeline_list:
            current_item = self._timeline_list.currentItem()
            if current_item:
                current_entry = current_item.data(Qt.ItemDataRole.UserRole)
                can_compare = current_entry != self._pinned_entry

        # Update button states
        if self._diff_dialog_btn:
            self._diff_dialog_btn.setEnabled(has_selection)
        if self._restore_btn:
            self._restore_btn.setEnabled(has_selection)
        if self._compare_btn:
            self._compare_btn.setEnabled(can_compare)

    def _on_compare_with_pinned(self) -> None:
        """Compare current selection with pinned version (toolbar button)."""
        if self._timeline_list is None or self._pinned_entry is None:
            return

        current_item = self._timeline_list.currentItem()
        if not current_item:
            return

        entry: FileHistoryEntry = current_item.data(Qt.ItemDataRole.UserRole)
        if not entry or entry == self._pinned_entry:
            return

        # Trigger comparison
        self._on_compare_clicked(entry)

    def _on_open_diff_dialog(self) -> None:
        """Open side-by-side diff dialog showing the same comparison as diff preview."""
        if self._timeline_list is None:
            return

        current_item = self._timeline_list.currentItem()
        if not current_item:
            QMessageBox.warning(
                self,
                self.tr("No Selection"),
                self.tr("Please select a commit to view in diff dialog."),
            )
            return

        # Check if we have a tracked comparison from diff preview
        if not self._comparison_right_entry:
            QMessageBox.warning(
                self,
                self.tr("No Comparison"),
                self.tr("No comparison available. Please select a commit first."),
            )
            return

        try:
            # Use the same comparison as shown in diff preview
            right_entry = self._comparison_right_entry

            # Get left content
            if self._comparison_left_entry:
                # Comparing with a pinned entry or another specific commit
                try:
                    left_content = self._git.get_file_content(
                        self._comparison_left_entry.file_path, self._comparison_left_entry.sha
                    )
                except Exception:
                    # File doesn't exist in left commit (e.g., file was created in right commit)
                    left_content = ""
            else:
                # Comparing with parent (we only have parent SHA in label)
                # Extract parent SHA from label like "Parent (abc1234)"
                if "none" in self._comparison_left_label.lower():
                    # Root commit: no parent
                    left_content = ""
                else:
                    # Get parent SHA for the right entry
                    parent_sha = self._git.get_commit_parent_sha(right_entry.sha)
                    if parent_sha:
                        try:
                            left_content = self._git.get_file_content(
                                right_entry.file_path, parent_sha
                            )
                        except Exception:
                            # File doesn't exist in parent commit (e.g., file was created in this commit)
                            left_content = ""
                    else:
                        left_content = ""

            # Get right content
            right_content = self._git.get_file_content(right_entry.file_path, right_entry.sha)

            # Open UnifiedDiffDialog with the same comparison as diff preview
            dialog = UnifiedDiffDialog(
                left_content=left_content,
                right_content=right_content,
                left_label=self._comparison_left_label,
                right_label=self._comparison_right_label,
                file_path=str(right_entry.file_path),
                parent=self,
            )
            dialog.exec()

            logger.info(
                f"Opened diff dialog: {self._comparison_left_label} vs {self._comparison_right_label}"
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Error Opening Diff Dialog"),
                self.tr("Failed to open diff dialog:\n\n{error}").format(error=e),
            )
            logger.error(f"Failed to open diff dialog: {e}")

    def _on_restore_version(self) -> None:
        """Restore file to selected version."""
        if self._timeline_list is None:
            return

        current_item = self._timeline_list.currentItem()
        if not current_item:
            QMessageBox.warning(
                self, self.tr("No Selection"), self.tr("Please select a commit version to restore.")
            )
            return

        entry: FileHistoryEntry = current_item.data(Qt.ItemDataRole.UserRole)
        if not entry:
            return

        # Show confirmation dialog
        result = self._show_restore_confirmation(entry)
        if result != QMessageBox.StandardButton.Yes:
            return

        try:
            # Restore file using manager (staged by default)
            self._manager.restore_file_to_commit(entry.sha, self._file_path, stage=True)

            # Show success message
            QMessageBox.information(
                self,
                self.tr("File Restored"),
                self.tr(
                    "File '{filename}' has been restored to version {sha}.\n\n"
                    "The file has been staged and is ready to commit.\n"
                    "Current working directory now contains the restored version."
                ).format(filename=self._file_path.name, sha=entry.short_sha),
            )

            # Emit signal
            self.file_restored.emit(entry.sha)

            logger.info(f"Restored {self._file_path} to commit {entry.short_sha}")

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Restore Failed"),
                self.tr("Failed to restore file to version {sha}:\n\n{error}").format(
                    sha=entry.short_sha, error=e
                ),
            )
            logger.error(f"Failed to restore file: {e}")

    def _show_restore_confirmation(self, entry: FileHistoryEntry) -> QMessageBox.StandardButton:
        """
        Show confirmation dialog for restore operation.

        Args:
            entry: FileHistoryEntry to restore

        Returns:
            User's response (Yes or No)
        """
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle(self.tr("Confirm File Restore"))
        msg.setText(
            self.tr("Restore '{filename}' to version {sha}?").format(
                filename=self._file_path.name, sha=entry.short_sha
            )
        )

        details = (
            self.tr("<b>Commit:</b> {sha}<br>").format(sha=entry.sha)
            + self.tr("<b>Message:</b> {message}<br>").format(message=entry.message_short)
            + self.tr("<b>Author:</b> {author}<br>").format(author=entry.author)
            + self.tr("<b>Date:</b> {date}<br><br>").format(date=entry.date_formatted)
            + self.tr(
                "<b>⚠️ Warning:</b> This will overwrite the current file in your working directory.<br>"
            )
            + self.tr("The restored file will be <b>staged</b> and ready to commit.")
        )
        msg.setInformativeText(details)

        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)

        return msg.exec()

    def changeEvent(self, event) -> None:
        """Handle change events, including palette changes for theme switching."""
        from PyQt6.QtCore import QEvent

        if event.type() == QEvent.Type.PaletteChange:
            # Theme changed - refresh highlighter colors
            if self._diff_highlighter:
                self._diff_highlighter.refresh_colors()
        super().changeEvent(event)

    @staticmethod
    def _get_monospace_font():
        """Get monospace font for diff display."""
        from PyQt6.QtGui import QFont

        font = QFont("Monospace")
        font.setStyleHint(QFont.StyleHint.TypeWriter)
        font.setPointSize(10)
        return font


# Import logger after class definition to avoid circular imports
from pygitmerge.utils.logging_config import get_logger  # noqa: E402

logger = get_logger(__name__)
