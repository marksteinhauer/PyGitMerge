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
Git Command Panel widget for displaying executed Git commands.

Shows all Git operations in real-time with explanations to help
users understand what's happening behind the scenes.
"""

from datetime import datetime

from PyQt6.QtCore import QPointF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import (
    QAction,
    QFont,
    QKeySequence,
)
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QStyledItemDelegate,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.collapsible_splitter import CollapsibleSplitter
from pygitmerge.ui.git_command_explainer import (
    format_command_with_args,
    get_explanation,
    validate_git_command,
)
from pygitmerge.utils.logging_config import get_logger

logger = get_logger(__name__)


class CommandListWidget(QListWidget):
    """Custom QListWidget with keyboard navigation."""

    def keyPressEvent(self, event):
        """Handle keyboard events for navigation."""
        from PyQt6.QtCore import Qt

        # Enter key: Focus output panel or expand selection
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # Selection change already triggers output display via signal
            # Just accept the event
            event.accept()
            return

        # Escape: Clear selection
        if event.key() == Qt.Key.Key_Escape:
            self.clearSelection()
            event.accept()
            return

        # Default behavior (arrow keys, etc.)
        super().keyPressEvent(event)


class OutputTextEdit(QPlainTextEdit):
    """Custom QPlainTextEdit with enhanced copy behavior."""

    def keyPressEvent(self, event):
        """Handle keyboard events with custom Ctrl+C behavior."""
        # Ctrl+C: Copy selection or entire text if nothing is selected
        if event.matches(QKeySequence.StandardKey.Copy):
            cursor = self.textCursor()
            if cursor.hasSelection():
                text = cursor.selectedText()
            else:
                text = self.toPlainText()

            if text:
                clipboard = QApplication.clipboard()
                clipboard.setText(text)
            event.accept()
            return

        # Default behavior for all other keys
        super().keyPressEvent(event)


class CommandData:
    """Data class for storing command information."""

    def __init__(
        self,
        command: str,
        args: list[str] | None,
        duration_ms: float,
        success: bool,
        backend: str = "pygit2",
        stdout: str = "",
        stderr: str = "",
        exit_code: int = 0,
        source: str = "user",
    ):
        self.command = command
        self.args = args
        self.duration_ms = duration_ms
        self.success = success
        self.backend = backend
        self.stdout = stdout
        self.stderr = stderr
        self.exit_code = exit_code
        self.source = source  # "user" or "internal"
        self.timestamp = datetime.now()
        self.full_command = format_command_with_args(command, args)
        self.cli_issues = validate_git_command(self.full_command)
        self.cli_valid = len(self.cli_issues) == 0


class MultiLineDelegate(QStyledItemDelegate):
    """Custom delegate to render multi-line text in QListWidget items.

    Modern design principles:
    - Command line is prominent (normal weight, readable)
    - Explanation is subtle (smaller, muted color, no decorations)
    - Clean visual hierarchy without unnecessary symbols
    - Consistent spacing and alignment
    """

    def paint(self, painter, option, index):
        """Paint the item with modern two-line layout."""
        try:
            text = index.data(Qt.ItemDataRole.DisplayRole)
            if not text:
                return

            painter.save()

            from PyQt6.QtGui import QColor
            from PyQt6.QtWidgets import QStyle

            is_selected = option.state & QStyle.StateFlag.State_Selected
            # Get command data to check for errors, warnings and source
            cmd_data = index.data(Qt.ItemDataRole.UserRole)
            is_error = cmd_data and not cmd_data.success
            is_cli_invalid = cmd_data and not cmd_data.cli_valid
            is_internal = cmd_data and cmd_data.source == "internal"

            # Background with error/warning highlighting
            if is_cli_invalid and not is_error and not is_selected:
                # Orange tint background for CLI validation warnings
                warn_bg = QColor(217, 119, 6, 25)  # amber-600 with low alpha
                painter.fillRect(option.rect, warn_bg)
                # Left border for warnings
                border_color = QColor(217, 119, 6)  # amber-600
                painter.fillRect(
                    option.rect.x(), option.rect.y(), 3, option.rect.height(), border_color
                )
            elif is_error and not is_selected:
                # Red tint background for errors
                error_bg = QColor(220, 38, 38, 25)  # rgba(220, 38, 38, 0.1)
                painter.fillRect(option.rect, error_bg)
                # Left border for errors
                border_color = QColor(220, 38, 38)  # #dc2626
                painter.fillRect(
                    option.rect.x(), option.rect.y(), 3, option.rect.height(), border_color
                )
            elif is_selected:
                painter.fillRect(option.rect, option.palette.highlight())

            # Split into command line and explanation
            lines = text.split("\n")
            cmd_line = lines[0] if lines else ""
            explanation = lines[1] if len(lines) > 1 else ""

            # Extract CLI indicator if present (ends with " CLI")
            cli_indicator = ""
            if cmd_line.endswith(" CLI"):
                cmd_line = cmd_line[:-4]  # Remove " CLI"
                cli_indicator = " CLI"

            # Detect dark mode from background
            bg_color = option.palette.window().color()
            is_dark = bg_color.lightness() < 128

            # Color scheme - all as QColor objects for consistency
            if is_selected:
                cmd_color = option.palette.highlightedText().color()
                exp_color = cmd_color
                cli_color = cmd_color
            elif is_error:
                # Red colors for errors
                cmd_color = QColor("#dc2626")  # Red for command text
                exp_color = QColor("#6a6a6a" if is_dark else "#888888")  # Keep explanation muted
                cli_color = QColor("#dc2626")  # Red for CLI indicator
            elif is_internal:
                # Muted colors for internal commands
                if is_dark:
                    cmd_color = QColor("#707070")  # Darker gray for internal commands
                    exp_color = QColor("#505050")  # Even more muted
                    cli_color = QColor("#505050")
                else:
                    cmd_color = QColor("#999999")  # Light gray for internal commands
                    exp_color = QColor("#bbbbbb")  # Very muted
                    cli_color = QColor("#bbbbbb")
            else:
                if is_dark:
                    cmd_color = QColor("#e0e0e0")  # Light gray for commands
                    exp_color = QColor("#6a6a6a")  # Muted gray for explanation
                    cli_color = QColor("#6a6a6a")  # Same as explanation - subtle
                else:
                    cmd_color = QColor("#1a1a1a")  # Near black for commands
                    exp_color = QColor("#888888")  # Medium gray for explanation
                    cli_color = QColor("#888888")  # Same as explanation - subtle

            # Use direct text drawing for precise, consistent positioning
            # This avoids HTML rendering inconsistencies

            # Set up fonts
            cmd_font = QFont("SF Mono, Consolas, Monaco, monospace")
            cmd_font.setPointSize(10)

            cli_font = QFont("SF Mono, Consolas, Monaco, monospace")
            cli_font.setPointSize(9)

            exp_font = QFont("SF Mono, Consolas, Monaco, monospace")
            exp_font.setPointSize(9)

            # Calculate positions - absolute control over spacing
            x_offset = option.rect.x() + 6
            cmd_y = option.rect.y() + 14  # Command line Y position (4px top padding)
            exp_y = option.rect.y() + 30  # Explanation line Y position (4px gap between lines)
            exp_x_indent = 60  # Indent for explanation

            # Draw command line
            painter.setFont(cmd_font)
            painter.setPen(cmd_color)
            painter.drawText(QPointF(x_offset, cmd_y), cmd_line)

            # Draw CLI indicator if present
            if cli_indicator:
                painter.setFont(cli_font)
                painter.setPen(cli_color)
                # Calculate position after command text
                painter.setFont(cmd_font)
                cmd_width = painter.fontMetrics().horizontalAdvance(cmd_line)
                painter.setFont(cli_font)
                painter.drawText(QPointF(x_offset + cmd_width, cmd_y), cli_indicator)

            # Draw explanation
            painter.setFont(exp_font)
            painter.setPen(exp_color)
            painter.drawText(QPointF(x_offset + exp_x_indent, exp_y), explanation)

            painter.restore()
        except Exception as e:
            logger.error(f"Exception in paint: {e}")
            if painter.isActive():
                painter.restore()
            super().paint(painter, option, index)

    def sizeHint(self, option, index):
        """Return size hint for two-line modern layout."""
        return QSize(0, 38)


class GitCommandPanel(QWidget):
    """
    Panel widget showing executed Git commands with explanations.

    This is a fixed panel (not a dock widget) that integrates with
    QSplitter for resizing. Uses IDE-style architecture.

    Features:
    - Live display of all Git operations
    - Inline explanations for each command
    - Timestamp and duration
    - Status indicators (success/error)
    - Clear button
    - Auto-scroll to newest entry
    - Multi-select and copy commands to clipboard
    """

    # Signal emitted when panel visibility changes
    visibility_changed = pyqtSignal(bool)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self.setObjectName("gitCommandPanel")
        self.setMinimumHeight(80)

        self._command_data: list[CommandData] = []
        self._max_entries = 100
        self._show_internal = False  # Toggle for showing internal commands
        self._filter_text = ""  # Filter text for searching commands
        self._newest_first = True  # Sort order: newest first (default)

        self._setup_ui()
        self._setup_context_menu()
        # Styles are now applied via central QSS (pygitmerge/styles/theme_*.qss)

    def _setup_ui(self) -> None:
        """Setup the UI components."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header bar
        header = QFrame()
        header.setObjectName("commandPanelHeader")
        header.setFixedHeight(28)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 0, 8, 0)
        header_layout.setSpacing(8)

        # Title
        header_label = QLabel(self.tr("Git Commands"))
        header_label.setObjectName("headerLabel")
        header_label.setStyleSheet("background: transparent;")
        header_layout.addWidget(header_label)

        # Command count
        self._count_label = QLabel(self.tr("{count} commands").format(count=0))
        self._count_label.setObjectName("countLabel")
        self._count_label.setStyleSheet("background: transparent;")
        header_layout.addWidget(self._count_label)

        header_layout.addStretch()

        # Filter input
        self._filter_input = QLineEdit()
        self._filter_input.setObjectName("filterInput")
        self._filter_input.setPlaceholderText(self.tr("Filter..."))
        self._filter_input.setFixedWidth(120)
        self._filter_input.setFixedHeight(28)
        self._filter_input.setClearButtonEnabled(True)
        self._filter_input.textChanged.connect(self._on_filter_changed)
        header_layout.addWidget(self._filter_input, 0, Qt.AlignmentFlag.AlignVCenter)

        # Internal commands toggle
        self._internal_checkbox = QPushButton(
            self.tr("Internal ✓") if self._show_internal else self.tr("Internal")
        )
        self._internal_checkbox.setObjectName("internalToggle")
        self._internal_checkbox.setCheckable(True)
        self._internal_checkbox.setChecked(self._show_internal)
        self._internal_checkbox.setFixedSize(85, 28)
        self._internal_checkbox.setToolTip(self.tr("Show internal PyGitMerge commands"))
        self._internal_checkbox.clicked.connect(self._on_internal_toggle)
        header_layout.addWidget(self._internal_checkbox, 0, Qt.AlignmentFlag.AlignVCenter)

        # Sort order toggle button
        self._sort_btn = QPushButton(self.tr("Sort ▼"))
        self._sort_btn.setObjectName("sortButton")
        self._sort_btn.setCheckable(True)
        self._sort_btn.setChecked(not self._newest_first)
        self._sort_btn.setToolTip(self.tr("Newest first (current)"))
        self._sort_btn.clicked.connect(self._on_sort_toggle)
        header_layout.addWidget(self._sort_btn, 0, Qt.AlignmentFlag.AlignVCenter)

        # Clear button
        self._clear_btn = QPushButton(self.tr("Clear"))
        self._clear_btn.setObjectName("clearButton")
        self._clear_btn.setFixedSize(85, 28)
        self._clear_btn.clicked.connect(self.clear_commands)
        header_layout.addWidget(self._clear_btn, 0, Qt.AlignmentFlag.AlignVCenter)

        main_layout.addWidget(header)

        # Create splitter for command list and output panel
        splitter = CollapsibleSplitter(Qt.Orientation.Horizontal, self)
        splitter.setObjectName("commandSplitter")

        # Command list (left panel)
        self._command_list = CommandListWidget()
        self._command_list.setObjectName("commandList")
        self._command_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._command_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._command_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._command_list.setSpacing(0)  # No gap between items
        self._command_list.setUniformItemSizes(True)

        # Set custom delegate for multi-line text rendering
        self._command_list.setItemDelegate(MultiLineDelegate(self._command_list))

        # Connect selection changed to show output
        self._command_list.itemSelectionChanged.connect(self._on_selection_changed)

        # Output panel (right panel) - wrapped in container with footer
        output_container = QWidget()
        output_container.setObjectName("outputContainer")
        output_layout = QVBoxLayout(output_container)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(0)

        self._output_panel = OutputTextEdit()
        self._output_panel.setObjectName("commandOutputPanel")
        self._output_panel.setReadOnly(True)
        self._output_panel.setPlaceholderText(self.tr("Select a command to view stdout/stderr..."))
        # Monospace font for output
        font = self._output_panel.font()
        font.setFamily("Consolas, Monaco, monospace")
        font.setPointSize(9)
        self._output_panel.setFont(font)

        # Add context menu for output panel
        self._output_panel.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._output_panel.customContextMenuRequested.connect(self._show_output_context_menu)

        output_layout.addWidget(self._output_panel)

        # Footer with Copy/Save buttons
        footer = QFrame()
        footer.setObjectName("outputFooter")
        footer.setFixedHeight(32)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(8, 4, 8, 4)
        footer_layout.setSpacing(8)

        footer_layout.addStretch()

        # Copy button
        self._copy_output_btn = QPushButton(self.tr("Copy"))
        self._copy_output_btn.setObjectName("copyOutputButton")
        self._copy_output_btn.setToolTip(self.tr("Copy output to clipboard (Ctrl+C)"))
        self._copy_output_btn.clicked.connect(self._copy_output)
        footer_layout.addWidget(self._copy_output_btn)

        # Save button
        self._save_output_btn = QPushButton(self.tr("Save Log"))
        self._save_output_btn.setObjectName("saveOutputButton")
        self._save_output_btn.setToolTip(self.tr("Save output to file"))
        self._save_output_btn.clicked.connect(self._save_output)
        footer_layout.addWidget(self._save_output_btn)

        output_layout.addWidget(footer)

        # Add panels to splitter
        splitter.addWidget(self._command_list)
        splitter.addWidget(output_container)

        # Set initial sizes (70% command list, 30% output)
        splitter.setSizes([700, 300])

        # Make output panel collapsible
        splitter.setCollapsible(1, True)

        main_layout.addWidget(splitter)

    def _setup_context_menu(self) -> None:
        """Setup context menu for copying commands."""
        self._command_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._command_list.customContextMenuRequested.connect(self._show_context_menu)

        # Note: Ctrl+C shortcut removed from command list to avoid conflict
        # Commands can be copied via context menu (right-click)
        # Ctrl+C now only works in the output panel

    def _show_context_menu(self, position) -> None:
        """Show context menu at position."""
        menu = QMenu(self)

        copy_action = QAction(self.tr("Copy (Ctrl+C)"), self)
        copy_action.triggered.connect(self._copy_selected_commands)
        copy_action.setEnabled(len(self._command_list.selectedItems()) > 0)
        menu.addAction(copy_action)

        select_all_action = QAction(self.tr("Select All (Ctrl+A)"), self)
        select_all_action.triggered.connect(self._command_list.selectAll)
        menu.addAction(select_all_action)

        menu.addSeparator()

        clear_action = QAction(self.tr("Clear"), self)
        clear_action.triggered.connect(self.clear_commands)
        menu.addAction(clear_action)

        menu.exec(self._command_list.mapToGlobal(position))

    def _copy_selected_commands(self) -> None:
        """Copy selected commands to clipboard (only the git commands, no timestamps)."""
        selected_items = self._command_list.selectedItems()
        if not selected_items:
            return

        commands = []
        for item in selected_items:
            data = item.data(Qt.ItemDataRole.UserRole)
            if data:
                commands.append(data.full_command)

        if commands:
            clipboard = QApplication.clipboard()
            clipboard.setText("\n".join(commands))

    def _on_internal_toggle(self, checked: bool) -> None:
        """Handle internal commands toggle."""
        self._show_internal = checked
        # Update button text with checkmark symbol
        self._internal_checkbox.setText(self.tr("Internal ✓") if checked else self.tr("Internal"))
        self._refresh_display()

    def _on_filter_changed(self, text: str) -> None:
        """Handle filter text change."""
        self._filter_text = text.lower()
        self._refresh_display()

    def _on_sort_toggle(self) -> None:
        """Toggle sort order between newest-first and oldest-first."""
        self._newest_first = not self._newest_first
        # Update button text and icon
        self._sort_btn.setText(self.tr("Sort ▼") if self._newest_first else self.tr("Sort ▲"))
        self._sort_btn.setChecked(not self._newest_first)
        self._sort_btn.setToolTip(
            self.tr("Newest first (current)")
            if self._newest_first
            else self.tr("Oldest first (current)")
        )
        self._refresh_display()

    def _refresh_display(self) -> None:
        """Refresh the command list display based on filters."""
        self._command_list.clear()

        # Iterate in correct order based on sort setting
        data_list = reversed(self._command_data) if self._newest_first else self._command_data

        for data in data_list:
            # Filter: skip internal commands if toggle is off
            if data.source == "internal" and not self._show_internal:
                continue

            # Filter: search in command and args
            if self._filter_text:
                search_text = f"{data.command} {' '.join(data.args or [])}".lower()
                if self._filter_text not in search_text:
                    continue

            # Format display text
            timestamp = data.timestamp.strftime("%H:%M:%S")
            status_icon = "✓" if data.success else "✗"
            backend_indicator = " CLI" if data.backend == "cli" else ""
            duration_text = (
                f" ({self._format_duration(data.duration_ms)})" if data.duration_ms > 0 else ""
            )
            explanation = get_explanation(data.command, data.args)

            display_text = f"{timestamp}  {data.full_command}{duration_text}  {status_icon}{backend_indicator}\n{explanation['short']}"

            # Create list item
            item = QListWidgetItem(display_text)
            item.setData(Qt.ItemDataRole.UserRole, data)
            item.setSizeHint(QSize(0, 38))

            if explanation.get("long"):
                item.setToolTip(explanation["long"])

            self._command_list.addItem(item)

        # Update count label
        self._update_count_label()

        # Auto-scroll to newest entry
        if self.isVisible():
            if self._newest_first:
                self._command_list.scrollToTop()
            else:
                self._command_list.scrollToBottom()

    def _copy_output(self) -> None:
        """Copy the current output panel content to clipboard."""
        text = self._output_panel.toPlainText()
        if text:
            clipboard = QApplication.clipboard()
            clipboard.setText(text)

    def _copy_output_selection(self) -> None:
        """Copy selected text from output panel, or all text if nothing is selected."""
        cursor = self._output_panel.textCursor()
        if cursor.hasSelection():
            text = cursor.selectedText()
        else:
            text = self._output_panel.toPlainText()

        if text:
            clipboard = QApplication.clipboard()
            clipboard.setText(text)

    def _show_output_context_menu(self, position) -> None:
        """Show context menu for output panel."""
        menu = QMenu(self)

        has_text = bool(self._output_panel.toPlainText())

        # Copy (selected text or all)
        copy_action = QAction(self.tr("Copy (Ctrl+C)"), self)
        copy_action.triggered.connect(self._copy_output_selection)
        copy_action.setEnabled(has_text)
        menu.addAction(copy_action)

        # Select All
        select_all_action = QAction(self.tr("Select All (Ctrl+A)"), self)
        select_all_action.triggered.connect(self._output_panel.selectAll)
        select_all_action.setEnabled(has_text)
        menu.addAction(select_all_action)

        menu.addSeparator()

        # Save to file
        save_action = QAction(self.tr("Save to File..."), self)
        save_action.triggered.connect(self._save_output)
        save_action.setEnabled(has_text)
        menu.addAction(save_action)

        menu.exec(self._output_panel.mapToGlobal(position))

    def _save_output(self) -> None:
        """Save the current output panel content to a file."""
        text = self._output_panel.toPlainText()
        if not text:
            return

        # File dialog for save location
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr("Save Command Output"),
            "git_command_output.txt",
            self.tr("Text Files (*.txt);;Log Files (*.log);;All Files (*.*)"),
        )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(text)
                logger.info(f"Saved command output to {file_path}")
            except Exception as e:
                logger.error(f"Failed to save command output: {e}")

    def showEvent(self, event) -> None:
        """Handle show event."""
        super().showEvent(event)
        self.visibility_changed.emit(True)

    def hideEvent(self, event) -> None:
        """Handle hide event."""
        super().hideEvent(event)
        self.visibility_changed.emit(False)

    def _on_selection_changed(self) -> None:
        """Handle command selection change to display output."""
        selected_items = self._command_list.selectedItems()
        if not selected_items:
            self._output_panel.clear()
            return

        # Show output of first selected item
        item = selected_items[0]
        data = item.data(Qt.ItemDataRole.UserRole)
        if not data:
            return

        # Build output text - OUTPUT FIRST, then metadata
        output_parts = []

        # stdout (if present)
        if data.stdout:
            output_parts.append(self.tr("STDOUT:"))
            output_parts.append(data.stdout)
            output_parts.append("")

        # stderr (if present)
        if data.stderr:
            output_parts.append(self.tr("STDERR:"))
            output_parts.append(data.stderr)
            output_parts.append("")

        # If no output
        if not data.stdout and not data.stderr:
            output_parts.append(self.tr("(No output captured)"))
            output_parts.append("")

        # Separator
        output_parts.append("=" * 30)

        # Command metadata at the bottom
        output_parts.append(self.tr("Command: {command}").format(command=data.full_command))
        output_parts.append(
            self.tr("Duration: {duration}").format(duration=self._format_duration(data.duration_ms))
        )
        output_parts.append(
            self.tr("Success: {status}").format(
                status=self.tr("Yes") if data.success else self.tr("No")
            )
        )
        output_parts.append(self.tr("Backend: {backend}").format(backend=data.backend))
        output_parts.append(
            self.tr("Timestamp: {timestamp}").format(
                timestamp=data.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            )
        )

        self._output_panel.setPlainText("\n".join(output_parts))

        # Set focus to output panel so Ctrl+C copies the output, not the command
        self._output_panel.setFocus()

    @staticmethod
    def _format_duration(duration_ms: float) -> str:
        """Format duration for display.

        Returns:
            Formatted duration string (e.g. "42ms", "1.2s")
        """
        if duration_ms < 1000:
            return f"{duration_ms:.0f}ms"
        else:
            return f"{duration_ms / 1000:.1f}s"

    def add_command(self, data: CommandData) -> None:
        """Add a new command entry to the panel.

        Args:
            data: CommandData instance with all command information.
        """
        # Remove oldest entries if at max
        removed_any = False
        while len(self._command_data) >= self._max_entries:
            self._command_data.pop(0)
            removed_any = True

        self._command_data.append(data)

        # If we removed entries, refresh the entire display to keep sync
        if removed_any:
            self._refresh_display()
            return

        # Filter: skip internal commands if toggle is off
        if data.source == "internal" and not self._show_internal:
            self._update_count_label()  # Still update count
            return  # Don't add to visual list, but keep in data

        # Filter: search in command and args
        if self._filter_text:
            search_text = f"{data.command} {' '.join(data.args or [])}".lower()
            if self._filter_text not in search_text:
                self._update_count_label()  # Still update count
                return  # Don't add to visual list, but keep in data

        # Format display text
        timestamp = data.timestamp.strftime("%H:%M:%S")
        status_icon = "✓" if data.success else "✗"
        if not data.cli_valid:
            status_icon = "⚠"
        backend_indicator = " CLI" if data.backend == "cli" else ""
        duration_text = (
            f" ({self._format_duration(data.duration_ms)})" if data.duration_ms > 0 else ""
        )
        explanation = get_explanation(data.command, data.args)

        display_text = f"{timestamp}  {data.full_command}{duration_text}  {status_icon}{backend_indicator}\n{explanation['short']}"

        # Create list item
        item = QListWidgetItem(display_text)
        item.setData(Qt.ItemDataRole.UserRole, data)

        # Set item height for modern two-line layout
        item.setSizeHint(QSize(0, 38))

        # Set tooltip - CLI validation warning takes priority
        if not data.cli_valid:
            issues_text = "\n".join(f"  - {issue}" for issue in data.cli_issues)
            item.setToolTip(
                self.tr("This command cannot be executed directly in the CLI:")
                + f"\n{issues_text}\n\n"
                + f"{explanation.get('long', '')}"
            )
        elif explanation.get("long"):
            item.setToolTip(explanation["long"])

        # Add item to list (at top if newest_first, at bottom otherwise)
        if self._newest_first:
            self._command_list.insertItem(0, item)
        else:
            self._command_list.addItem(item)

        # Update count
        self._update_count_label()

        # Auto-select and scroll to newest entry
        # Clear previous selection to ensure only the new entry is selected
        self._command_list.clearSelection()

        if self._newest_first:
            # Newest first: new item is at index 0 (top)
            self._command_list.setCurrentRow(0)
            if self.isVisible():
                self._command_list.scrollToTop()
        else:
            # Oldest first: new item is at last index (bottom)
            last_index = self._command_list.count() - 1
            self._command_list.setCurrentRow(last_index)
            if self.isVisible():
                self._command_list.scrollToBottom()

    def clear_commands(self) -> None:
        """Clear all command entries."""
        self._command_list.clear()
        self._command_data.clear()
        self._update_count_label()

    def set_max_entries(self, max_entries: int) -> None:
        """Set the maximum number of command entries to keep."""
        self._max_entries = max_entries

    def _update_count_label(self) -> None:
        """Update the command count label."""
        count = len(self._command_data)
        self._count_label.setText(self.tr("{count} command(s)").format(count=count))


# Backwards compatibility alias
GitCommandDockWidget = GitCommandPanel
