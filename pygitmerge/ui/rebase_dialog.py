# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Interactive rebase dialog for PyGitMerge."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QCloseEvent, QDropEvent
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.rebase import (
    RebaseOperation,
    RebaseResult,
    RebaseState,
    RebaseTodoItem,
)
from pygitmerge.ui.base_dialog import BaseDialog


class RebaseTodoListWidget(QListWidget):
    """Custom list widget for rebase todo items with drag and drop."""

    item_operation_changed = pyqtSignal()  # Emitted when any operation changes

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setAlternatingRowColors(True)

    def dropEvent(self, event: QDropEvent) -> None:
        """Handle drop event for reordering."""
        super().dropEvent(event)
        self.item_operation_changed.emit()


class InteractiveRebaseDialog(BaseDialog):
    """Dialog for interactive rebase operations."""

    rebase_requested = pyqtSignal(list)  # Emits list of RebaseTodoItem

    def __init__(
        self,
        git_wrapper: GitWrapper,
        parent: QWidget | None = None,
    ):
        self._git_wrapper = git_wrapper
        self._todo_items: list[RebaseTodoItem] = []
        self._rebase_state: RebaseState | None = None

        super().__init__(parent)

        self._setup_ui()
        self._connect_signals()
        self._load_branches()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Interactive Rebase"))
        self.setMinimumSize(700, 600)
        self.resize(800, 650)

        main_layout = QVBoxLayout(self)

        # Top section: Branch selection
        branch_group = QGroupBox(self.tr("Rebase Configuration"))
        branch_layout = QFormLayout()

        self._onto_combo = QComboBox()
        self._onto_combo.setMinimumWidth(250)
        branch_layout.addRow(self.tr("Rebase onto:"), self._onto_combo)

        self._current_label = QLabel()
        self._current_label.setStyleSheet("font-style: italic;")
        branch_layout.addRow(self.tr("Current branch:"), self._current_label)

        branch_group.setLayout(branch_layout)
        main_layout.addWidget(branch_group)

        # Prepare button
        prepare_layout = QHBoxLayout()
        prepare_layout.addStretch()
        self._prepare_btn = QPushButton(self.tr("Prepare Rebase"))
        self._prepare_btn.setDefault(True)
        prepare_layout.addWidget(self._prepare_btn)
        prepare_layout.addStretch()
        main_layout.addLayout(prepare_layout)

        # Splitter for todo list and details
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Todo list section
        todo_widget = QWidget()
        todo_layout = QVBoxLayout(todo_widget)
        todo_layout.setContentsMargins(0, 0, 0, 0)

        todo_header_layout = QHBoxLayout()
        todo_label = QLabel(self.tr("Commits to Rebase (drag to reorder):"))
        todo_label.setStyleSheet("font-weight: bold;")
        todo_header_layout.addWidget(todo_label)

        self._commit_count_label = QLabel("")
        todo_header_layout.addWidget(self._commit_count_label)
        todo_header_layout.addStretch()

        # Quick action buttons
        self._pick_all_btn = QPushButton(self.tr("Pick All"))
        self._pick_all_btn.setEnabled(False)
        todo_header_layout.addWidget(self._pick_all_btn)

        self._squash_all_btn = QPushButton(self.tr("Squash All"))
        self._squash_all_btn.setEnabled(False)
        todo_header_layout.addWidget(self._squash_all_btn)

        todo_layout.addLayout(todo_header_layout)

        self._todo_list = RebaseTodoListWidget()
        todo_layout.addWidget(self._todo_list)

        splitter.addWidget(todo_widget)

        # Operation selection section
        operation_widget = QWidget()
        operation_layout = QVBoxLayout(operation_widget)
        operation_layout.setContentsMargins(0, 0, 0, 0)

        operation_header = QLabel(self.tr("Selected Commit Operation:"))
        operation_header.setStyleSheet("font-weight: bold;")
        operation_layout.addWidget(operation_header)

        # Operation buttons
        op_buttons_layout = QHBoxLayout()

        self._op_buttons = {}
        for op in RebaseOperation:
            label = f"{op.short_name} {op.value}"
            btn = QPushButton(label)
            btn.setToolTip(op.description)
            btn.setCheckable(True)
            btn.setEnabled(False)
            self._op_buttons[op] = btn
            op_buttons_layout.addWidget(btn)

        operation_layout.addLayout(op_buttons_layout)

        # Message edit for reword
        self._message_label = QLabel(self.tr("New commit message (for reword):"))
        self._message_label.setVisible(False)
        operation_layout.addWidget(self._message_label)

        self._message_edit = QTextEdit()
        self._message_edit.setMaximumHeight(80)
        self._message_edit.setVisible(False)
        operation_layout.addWidget(self._message_edit)

        splitter.addWidget(operation_widget)

        main_layout.addWidget(splitter, 1)

        # Status label
        self._status_label = QLabel("")
        self._status_label.setStyleSheet("color: palette(mid);")
        main_layout.addWidget(self._status_label)

        # Dialog buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._start_btn = QPushButton(self.tr("Start Rebase"))
        self._start_btn.setEnabled(False)
        button_layout.addWidget(self._start_btn)

        self._cancel_btn = QPushButton(self.tr("Cancel"))
        button_layout.addWidget(self._cancel_btn)

        main_layout.addLayout(button_layout)

    def _connect_signals(self) -> None:
        """Connect signal handlers."""
        self._prepare_btn.clicked.connect(self._on_prepare)
        self._start_btn.clicked.connect(self._on_start_rebase)
        self._cancel_btn.clicked.connect(self.reject)

        self._todo_list.itemSelectionChanged.connect(self._on_selection_changed)
        self._todo_list.item_operation_changed.connect(self._update_status)

        self._pick_all_btn.clicked.connect(self._on_pick_all)
        self._squash_all_btn.clicked.connect(self._on_squash_all)

        for op, btn in self._op_buttons.items():
            btn.clicked.connect(lambda checked, o=op: self._on_operation_selected(o))

        self._message_edit.textChanged.connect(self._on_message_changed)

    def _load_branches(self) -> None:
        """Load branches into combo box."""
        branches = self._git_wrapper.list_branches()
        head_branch = self._git_wrapper.get_head()
        current_name = head_branch.name if head_branch else None

        self._current_label.setText(current_name or self.tr("(detached HEAD)"))

        # Track added branch names to avoid duplicates
        added_names = set()

        # Add local branches (excluding current and special refs like HEAD)
        for branch in branches:
            name = branch.name
            # Skip current branch, HEAD, and duplicates
            if name != current_name and name != "HEAD" and name not in added_names:
                self._onto_combo.addItem(name)
                added_names.add(name)

        # Also add remote tracking branches (with origin/ prefix for clarity)
        remote_branches = self._git_wrapper.list_branches(local=False, remote=True)
        for branch in remote_branches:
            # Use full_name for remotes to show origin/branch format
            full_name = branch.full_name.replace("refs/remotes/", "")
            if full_name not in added_names and not full_name.endswith("/HEAD"):
                self._onto_combo.addItem(full_name)
                added_names.add(full_name)

    def _on_prepare(self) -> None:
        """Prepare the interactive rebase."""
        onto = self._onto_combo.currentText()
        if not onto:
            QMessageBox.warning(
                self,
                self.tr("No Target"),
                self.tr("Please select a branch to rebase onto."),
            )
            return

        try:
            self._rebase_state, self._todo_items = self._git_wrapper.rebase_interactive(onto)
            self._populate_todo_list()
            self._update_status()

            # Enable UI elements
            self._start_btn.setEnabled(len(self._todo_items) > 0)
            self._pick_all_btn.setEnabled(len(self._todo_items) > 0)
            self._squash_all_btn.setEnabled(len(self._todo_items) > 1)

            if len(self._todo_items) == 0:
                self._status_label.setText(self.tr("Nothing to rebase - branches are identical"))
            else:
                self._commit_count_label.setText(
                    self.tr("({count} commits)").format(count=len(self._todo_items))
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Prepare Failed"),
                self.tr("Failed to prepare rebase:\n{error}").format(error=e),
            )

    def _populate_todo_list(self) -> None:
        """Populate the todo list with commits."""
        self._todo_list.clear()

        for item in self._todo_items:
            list_item = QListWidgetItem()
            list_item.setText(item.display_line)
            list_item.setData(Qt.ItemDataRole.UserRole, item)
            list_item.setToolTip(
                f"SHA: {item.commit_sha}\n"
                f"Message: {item.message}\n\n"
                f"Operation: {item.operation.description}"
            )
            self._todo_list.addItem(list_item)

    def _on_selection_changed(self) -> None:
        """Handle selection change (supports multi-selection)."""
        selected_items = self._todo_list.selectedItems()

        if not selected_items:
            for btn in self._op_buttons.values():
                btn.setEnabled(False)
            self._message_label.setVisible(False)
            self._message_edit.setVisible(False)
            return

        # Enable operation buttons
        for btn in self._op_buttons.values():
            btn.setEnabled(True)

        # For single selection, show the current operation checked
        if len(selected_items) == 1:
            item: RebaseTodoItem = selected_items[0].data(Qt.ItemDataRole.UserRole)
            if item:
                # Update button states
                for op, btn in self._op_buttons.items():
                    btn.setChecked(op == item.operation)

                # Show/hide message edit for reword
                is_reword = item.operation == RebaseOperation.REWORD
                self._message_label.setVisible(is_reword)
                self._message_edit.setVisible(is_reword)
                if is_reword and item.new_message:
                    self._message_edit.setText(item.new_message)
                elif is_reword:
                    self._message_edit.setText(item.message)
        else:
            # Multiple selection - uncheck all buttons, hide reword edit
            for btn in self._op_buttons.values():
                btn.setChecked(False)
            self._message_label.setVisible(False)
            self._message_edit.setVisible(False)

    def _on_operation_selected(self, operation: RebaseOperation) -> None:
        """Handle operation selection for all selected items."""
        selected_items = self._todo_list.selectedItems()
        if not selected_items:
            return

        # Update all selected items
        for list_item in selected_items:
            item: RebaseTodoItem = list_item.data(Qt.ItemDataRole.UserRole)
            if item:
                # Update the item
                new_item = RebaseTodoItem(
                    operation=operation,
                    commit_sha=item.commit_sha,
                    short_sha=item.short_sha,
                    message=item.message,
                    new_message=item.new_message if operation == RebaseOperation.REWORD else None,
                )

                # Update the list item
                list_item.setData(Qt.ItemDataRole.UserRole, new_item)
                list_item.setText(new_item.display_line)

                # Update internal list
                row = self._todo_list.row(list_item)
                if 0 <= row < len(self._todo_items):
                    self._todo_items[row] = new_item

        # Update button states
        for op, btn in self._op_buttons.items():
            btn.setChecked(op == operation)

        # Show/hide message edit (only for single selection with reword)
        is_single_reword = len(selected_items) == 1 and operation == RebaseOperation.REWORD
        self._message_label.setVisible(is_single_reword)
        self._message_edit.setVisible(is_single_reword)
        if is_single_reword:
            item = selected_items[0].data(Qt.ItemDataRole.UserRole)
            if item:
                self._message_edit.setText(item.message)

        self._update_status()

    def _on_message_changed(self) -> None:
        """Handle message edit change."""
        current = self._todo_list.currentItem()
        if current is None:
            return

        item: RebaseTodoItem = current.data(Qt.ItemDataRole.UserRole)
        if item and item.operation == RebaseOperation.REWORD:
            new_message = self._message_edit.toPlainText()
            new_item = RebaseTodoItem(
                operation=item.operation,
                commit_sha=item.commit_sha,
                short_sha=item.short_sha,
                message=item.message,
                new_message=new_message,
            )
            current.setData(Qt.ItemDataRole.UserRole, new_item)

            row = self._todo_list.row(current)
            if 0 <= row < len(self._todo_items):
                self._todo_items[row] = new_item

    def _on_pick_all(self) -> None:
        """Set all commits to pick operation."""
        for i in range(self._todo_list.count()):
            list_item = self._todo_list.item(i)
            item: RebaseTodoItem = list_item.data(Qt.ItemDataRole.UserRole)
            new_item = RebaseTodoItem(
                operation=RebaseOperation.PICK,
                commit_sha=item.commit_sha,
                short_sha=item.short_sha,
                message=item.message,
            )
            list_item.setData(Qt.ItemDataRole.UserRole, new_item)
            list_item.setText(new_item.display_line)
            self._todo_items[i] = new_item

        self._update_status()

    def _on_squash_all(self) -> None:
        """Set all commits except first to squash operation."""
        for i in range(self._todo_list.count()):
            list_item = self._todo_list.item(i)
            item: RebaseTodoItem = list_item.data(Qt.ItemDataRole.UserRole)

            # First commit stays as pick, rest become squash
            op = RebaseOperation.PICK if i == 0 else RebaseOperation.SQUASH

            new_item = RebaseTodoItem(
                operation=op,
                commit_sha=item.commit_sha,
                short_sha=item.short_sha,
                message=item.message,
            )
            list_item.setData(Qt.ItemDataRole.UserRole, new_item)
            list_item.setText(new_item.display_line)
            self._todo_items[i] = new_item

        self._update_status()

    def _update_status(self) -> None:
        """Update the status label."""
        # Rebuild todo items from list (in case of reorder)
        self._todo_items = []
        for i in range(self._todo_list.count()):
            list_item = self._todo_list.item(i)
            item = list_item.data(Qt.ItemDataRole.UserRole)
            if item:
                self._todo_items.append(item)

        # Count operations
        op_counts = {}
        for item in self._todo_items:
            op_counts[item.operation] = op_counts.get(item.operation, 0) + 1

        # Calculate kept vs dropped
        drop_count = op_counts.get(RebaseOperation.DROP, 0)
        kept_count = len(self._todo_items) - drop_count

        parts = []
        for op, count in sorted(op_counts.items(), key=lambda x: x[0].value):
            if op == RebaseOperation.DROP:
                parts.append(self.tr("{count} drop (will be removed!)").format(count=count))
            else:
                parts.append(f"{count} {op.value}")

        if parts:
            status = self.tr("Keeping {kept} of {total} commits. ").format(
                kept=kept_count, total=len(self._todo_items)
            )
            status += self.tr("Operations: ") + ", ".join(parts)
            self._status_label.setText(status)
        else:
            self._status_label.setText("")

    def _on_start_rebase(self) -> None:
        """Start the interactive rebase."""
        if not self._todo_items:
            return

        # Count operations for confirmation message
        op_counts = {}
        for item in self._todo_items:
            op_counts[item.operation] = op_counts.get(item.operation, 0) + 1

        # Build detailed message
        details = []
        kept_count = 0
        for op, count in op_counts.items():
            if op == RebaseOperation.DROP:
                details.append(
                    self.tr("  - {count} commit(s) will be REMOVED (changes lost!)").format(
                        count=count
                    )
                )
            elif op == RebaseOperation.SQUASH:
                details.append(
                    self.tr("  - {count} commit(s) will be squashed into previous").format(
                        count=count
                    )
                )
                kept_count += count
            elif op == RebaseOperation.FIXUP:
                details.append(
                    self.tr("  - {count} commit(s) will be fixed up into previous").format(
                        count=count
                    )
                )
                kept_count += count
            else:
                kept_count += count

        drop_count = op_counts.get(RebaseOperation.DROP, 0)
        message = self.tr("Start interactive rebase?\n\n")
        message += self.tr("Total commits: {count}\n").format(count=len(self._todo_items))
        message += self.tr("Commits to keep: {count}\n").format(count=kept_count)
        if drop_count > 0:
            message += self.tr("Commits to DROP: {count} (changes will be lost!)\n").format(
                count=drop_count
            )
        message += "\n"
        if details:
            message += self.tr("Details:\n") + "\n".join(details) + "\n\n"
        message += self.tr("This operation will modify your branch history.")

        # Confirm with user
        reply = QMessageBox.question(
            self,
            self.tr("Confirm Rebase"),
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.rebase_requested.emit(self._todo_items)
            self.accept()

    def get_todo_items(self) -> list[RebaseTodoItem]:
        """Get the current todo items."""
        return self._todo_items

    def get_rebase_state(self) -> RebaseState | None:
        """Get the rebase state."""
        return self._rebase_state


class RebaseProgressDialog(BaseDialog):
    """Dialog showing rebase progress and handling conflicts."""

    def __init__(
        self,
        git_wrapper: GitWrapper,
        result: RebaseResult,
        parent: QWidget | None = None,
    ):
        self._git_wrapper = git_wrapper
        self._result = result

        # Extract conflict count from result
        conflict_count = len(result.conflicted_files) if result.has_conflicts else 0

        super().__init__(parent, conflict_count=conflict_count)

        self._setup_ui()
        self._connect_signals()
        self._update_display()

    def _setup_ui(self) -> None:
        """Set up the dialog UI."""
        self.setWindowTitle(self.tr("Rebase Progress"))
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout(self)

        # Progress section
        progress_group = QGroupBox(self.tr("Progress"))
        progress_layout = QVBoxLayout()

        self._progress_label = QLabel()
        self._progress_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        progress_layout.addWidget(self._progress_label)

        self._status_label = QLabel()
        progress_layout.addWidget(self._status_label)

        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)

        # Conflicts section (shown only if has conflicts)
        self._conflicts_group = QGroupBox(self.tr("Conflicted Files"))
        conflicts_layout = QVBoxLayout()

        self._conflicts_list = QListWidget()
        conflicts_layout.addWidget(self._conflicts_list)

        self._conflicts_group.setLayout(conflicts_layout)
        layout.addWidget(self._conflicts_group)

        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self._continue_btn = QPushButton(self.tr("Continue"))
        self._continue_btn.setEnabled(False)
        button_layout.addWidget(self._continue_btn)

        self._skip_btn = QPushButton(self.tr("Skip Commit"))
        self._skip_btn.setEnabled(False)
        button_layout.addWidget(self._skip_btn)

        self._abort_btn = QPushButton(self.tr("Abort Rebase"))
        button_layout.addWidget(self._abort_btn)

        self._close_btn = QPushButton(self.tr("Close"))
        self._close_btn.setVisible(False)
        button_layout.addWidget(self._close_btn)

        layout.addLayout(button_layout)

    def _connect_signals(self) -> None:
        """Connect signal handlers."""
        self._continue_btn.clicked.connect(self._on_continue)
        self._skip_btn.clicked.connect(self._on_skip)
        self._abort_btn.clicked.connect(self._on_abort)
        self._close_btn.clicked.connect(self.accept)

    def _update_display(self) -> None:
        """Update the display based on result."""
        self._progress_label.setText(self._result.summary)

        if self._result.completed:
            self._status_label.setText(self.tr("Rebase completed successfully!"))
            self._conflicts_group.setVisible(False)
            self._continue_btn.setVisible(False)
            self._skip_btn.setVisible(False)
            self._abort_btn.setVisible(False)
            self._close_btn.setVisible(True)
        elif self._result.has_conflicts:
            self._status_label.setText(
                self.tr("Resolve the conflicts and click Continue, or Skip this commit, or Abort.")
            )
            self._conflicts_group.setVisible(True)
            self._conflicts_list.clear()
            for file in self._result.conflicted_files:
                self._conflicts_list.addItem(file)
            self._continue_btn.setEnabled(True)
            self._skip_btn.setEnabled(True)
        else:
            self._status_label.setText(self._result.message)
            self._conflicts_group.setVisible(False)

    def _on_continue(self) -> None:
        """Continue the rebase."""
        try:
            self._result = self._git_wrapper.rebase_continue()
            self._update_display()
        except Exception as e:
            QMessageBox.warning(
                self,
                self.tr("Continue Failed"),
                self.tr("Failed to continue rebase:\n{error}").format(error=e),
            )

    def _on_skip(self) -> None:
        """Skip the current commit."""
        try:
            self._result = self._git_wrapper.rebase_skip()
            self._update_display()
        except Exception as e:
            QMessageBox.warning(
                self,
                self.tr("Skip Failed"),
                self.tr("Failed to skip commit:\n{error}").format(error=e),
            )

    def _on_abort(self) -> None:
        """Abort the rebase."""
        reply = QMessageBox.question(
            self,
            self.tr("Confirm Abort"),
            self.tr(
                "Are you sure you want to abort the rebase?\n\n"
                "This will restore your branch to its original state."
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._do_abort()

    def _do_abort(self) -> None:
        """Actually perform the abort."""
        try:
            self._git_wrapper.rebase_abort()
            self.reject()
        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Abort Failed"),
                self.tr("Failed to abort rebase:\n{error}").format(error=e),
            )

    def closeEvent(self, event: QCloseEvent) -> None:
        """Handle window close event."""
        # If rebase is completed, just close
        if self._result.completed:
            event.accept()
            return

        # If rebase is in progress, ask user what to do
        reply = QMessageBox.question(
            self,
            self.tr("Rebase in Progress"),
            self.tr(
                "A rebase is in progress. Do you want to abort it?\n\n"
                "Clicking 'Yes' will abort the rebase and restore your branch.\n"
                "Clicking 'No' will keep the dialog open."
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._do_abort()
            event.accept()
        else:
            event.ignore()

    def get_result(self) -> RebaseResult:
        """Get the current result."""
        return self._result
