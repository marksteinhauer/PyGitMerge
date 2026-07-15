# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Custom widgets for File History Explorer."""

from PyQt6.QtCore import QSize, pyqtSignal
from PyQt6.QtGui import QFont, QPalette
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.models.file_history import FileHistoryEntry
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors


class CommitTimelineItem(QWidget):
    """
    Custom widget for displaying a commit in the timeline.

    Shows:
    - Commit type icon + SHA
    - Commit message (with rename info if applicable)
    - Author and date
    - Stats (lines added/deleted)
    - Pin button
    - Compare button

    Signals:
        pin_clicked: Emitted when pin button clicked
        compare_clicked: Emitted when compare button clicked
        double_clicked: Emitted when item double-clicked
    """

    pin_clicked = pyqtSignal()
    compare_clicked = pyqtSignal()
    double_clicked = pyqtSignal()

    def __init__(self, entry: FileHistoryEntry, parent: QWidget | None = None):
        """
        Initialize timeline item widget.

        Args:
            entry: FileHistoryEntry to display
            parent: Optional parent widget
        """
        super().__init__(parent)
        self._entry = entry
        self._is_pinned = entry.is_pinned
        self._is_selected = False
        self._stats_label = None  # Will be set in _setup_ui

        self._setup_ui()
        self._update_pin_button()

    def _setup_ui(self) -> None:
        """Set up the widget UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)

        # Top row: Icon + SHA + Message + Buttons
        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        # Icon + SHA
        icon_sha_label = QLabel(f"{self._entry.commit_type.icon} {self._entry.short_sha}")
        icon_sha_label.setFont(self._get_monospace_font())
        icon_sha_label.setStyleSheet("font-weight: bold; font-size: 11pt; background: transparent;")
        top_row.addWidget(icon_sha_label)

        # Message (truncated if too long)
        message = self._entry.message_short
        if len(message) > 80:
            message = message[:77] + "..."

        # Add rename info if applicable
        if self._entry.was_renamed:
            message += f" [{self._entry.old_file_path.name} → {self._entry.file_path.name}]"

        message_label = QLabel(message)
        message_label.setWordWrap(False)
        message_label.setStyleSheet("background: transparent;")
        message_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        top_row.addWidget(message_label, stretch=1)

        # Pin button
        self._pin_button = QPushButton()
        self._pin_button.setFixedSize(32, 32)  # Larger size for emoji visibility
        self._pin_button.setToolTip(self.tr("Pin this version for quick comparison"))
        self._pin_button.clicked.connect(self._on_pin_clicked)
        # Ensure icon is visible with larger font
        button_font = QFont()
        button_font.setPointSize(14)
        self._pin_button.setFont(button_font)
        top_row.addWidget(self._pin_button)

        # Compare button (Delta symbol for difference)
        compare_button = QPushButton("Δ")
        compare_button.setFixedSize(32, 32)
        compare_button.setToolTip(self.tr("Compare with pinned version (pin a version first)"))
        compare_button.clicked.connect(self._on_compare_clicked)
        compare_button.setEnabled(False)  # Enabled by dialog when pinned version exists
        compare_button.setFont(button_font)  # Ensure icon is visible
        compare_button.setStyleSheet(
            "QPushButton { background-color: palette(button); border: 1px solid palette(mid); font-size: 16pt; padding: 2px; font-weight: bold; }"
        )
        self._compare_button = compare_button
        top_row.addWidget(compare_button)

        layout.addLayout(top_row)

        # Middle row: Branch + Timestamp
        middle_row = QHBoxLayout()
        middle_row.setSpacing(12)

        # Branch names (if available)
        if self._entry.branches:
            branch_icon = "🌿"  # Branch icon
            branches_text = self._entry.branches_display
            branch_label = QLabel(f"{branch_icon} {branches_text}")
            branch_label.setStyleSheet(
                "color: palette(mid); font-size: 9pt; background: transparent;"
            )
            middle_row.addWidget(branch_label)
        else:
            # No branches - show placeholder
            branch_label = QLabel(self.tr("🌿 (no branch)"))
            branch_label.setStyleSheet(
                "color: palette(mid); font-size: 9pt; background: transparent;"
            )
            middle_row.addWidget(branch_label)

        middle_row.addStretch()

        # Full timestamp
        timestamp_label = QLabel(f"📅 {self._entry.date_formatted}")
        timestamp_label.setStyleSheet(
            "color: palette(mid); font-size: 9pt; background: transparent;"
        )
        timestamp_label.setFont(self._get_monospace_font())
        middle_row.addWidget(timestamp_label)

        layout.addLayout(middle_row)

        # Bottom row: Author + Date + Stats
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(12)

        # Author
        author_label = QLabel(f"👤 {self._entry.author}")
        author_label.setStyleSheet("color: palette(mid); font-size: 9pt; background: transparent;")
        bottom_row.addWidget(author_label)

        # Date (relative)
        date_label = QLabel(f"🕐 {self._entry.relative_date}")
        date_label.setStyleSheet("color: palette(mid); font-size: 9pt; background: transparent;")
        bottom_row.addWidget(date_label)

        bottom_row.addStretch()

        # Stats
        self._stats_label = QLabel(f"+{self._entry.lines_added} / -{self._entry.lines_deleted}")
        self._stats_label.setStyleSheet(self._get_stats_style())
        self._stats_label.setFont(self._get_monospace_font())
        bottom_row.addWidget(self._stats_label)

        layout.addLayout(bottom_row)

        # Set size policy (increased height for 3 rows)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(90)
        self.setMaximumHeight(90)

    def sizeHint(self):
        """Return size hint for the widget."""
        return QSize(400, 90)

    def _get_stats_style(self) -> str:
        """Get color style for stats based on changes using central colors."""
        colors = get_diff_colors()

        if self._entry.lines_added > self._entry.lines_deleted:
            # More additions - greenish
            color = colors.STATS_ADDED_FG.name()
            return f"color: {color}; font-size: 9pt; font-weight: bold; background: transparent;"
        elif self._entry.lines_deleted > self._entry.lines_added:
            # More deletions - reddish
            color = colors.STATS_DELETED_FG.name()
            return f"color: {color}; font-size: 9pt; font-weight: bold; background: transparent;"
        else:
            # Balanced - use default palette text color
            return (
                "color: palette(text); font-size: 9pt; font-weight: bold; background: transparent;"
            )

    def _update_pin_button(self) -> None:
        """Update pin button appearance based on pinned state using central colors."""
        colors = get_diff_colors()

        if self._is_pinned:
            self._pin_button.setText("📌")
            self._pin_button.setToolTip(self.tr("Unpin this version"))
            bg = colors.PIN_ACTIVE_BG.name()
            border = colors.PIN_ACTIVE_BORDER.name()
            self._pin_button.setStyleSheet(
                f"QPushButton {{ background-color: {bg}; border: 1px solid {border}; font-size: 16pt; padding: 2px; }}"
            )
        else:
            self._pin_button.setText("📍")
            self._pin_button.setToolTip(self.tr("Pin this version for quick comparison"))
            # Use palette colors for unpinned state
            self._pin_button.setStyleSheet(
                "QPushButton { background-color: palette(button); border: 1px solid palette(mid); font-size: 16pt; padding: 2px; }"
            )

    def _on_pin_clicked(self) -> None:
        """Handle pin button click."""
        self.pin_clicked.emit()

    def _on_compare_clicked(self) -> None:
        """Handle compare button click."""
        self.compare_clicked.emit()

    def set_pinned(self, pinned: bool) -> None:
        """
        Set pinned state.

        Args:
            pinned: True if this version is pinned
        """
        self._is_pinned = pinned
        self._update_pin_button()

    def set_compare_enabled(self, enabled: bool) -> None:
        """
        Enable/disable compare button.

        Args:
            enabled: True if compare should be enabled
        """
        self._compare_button.setEnabled(enabled)

    def get_entry(self) -> FileHistoryEntry:
        """Get the FileHistoryEntry for this item."""
        return self._entry

    def mouseDoubleClickEvent(self, event) -> None:
        """Handle double-click - emit signal."""
        self.double_clicked.emit()
        super().mouseDoubleClickEvent(event)

    def changeEvent(self, event) -> None:
        """Handle change events, including palette changes for theme switching."""
        from PyQt6.QtCore import QEvent

        if event.type() == QEvent.Type.PaletteChange:
            # Theme changed - refresh colors
            self._update_background()
            self._update_pin_button()
            # Update stats label style
            if self._stats_label:
                self._stats_label.setStyleSheet(self._get_stats_style())
        super().changeEvent(event)

    def set_selected(self, selected: bool) -> None:
        """
        Set selection state (visual feedback).

        Args:
            selected: True if selected
        """
        self._is_selected = selected
        self._update_background()

    def _update_background(self) -> None:
        """Update background color based on state using central colors."""
        if self._is_pinned:
            # Pinned items have yellow/gold tint
            colors = get_diff_colors()
            bg = colors.PINNED_ITEM_BG.name()
            border = colors.PINNED_ITEM_BORDER.name()
            self.setStyleSheet(
                f"CommitTimelineItem {{ background-color: {bg}; border-left: 3px solid {border}; }}"
            )
        elif self._is_selected:
            # Selected items have blue tint using palette
            palette = self.palette()
            highlight = palette.color(QPalette.ColorRole.Highlight)
            highlight.setAlpha(30)
            self.setStyleSheet(
                f"CommitTimelineItem {{ background-color: rgba({highlight.red()}, {highlight.green()}, {highlight.blue()}, 0.12); }}"
            )
        else:
            self.setStyleSheet("")

    @staticmethod
    def _get_monospace_font() -> QFont:
        """Get monospace font."""
        font = QFont("Monospace")
        font.setStyleHint(QFont.StyleHint.TypeWriter)
        font.setPointSize(10)
        return font


class FileHistoryToolbar(QWidget):
    """
    Toolbar widget for file history filters.

    This is a placeholder for future enhancement.
    Currently, filters are directly in FileHistoryDialog toolbar.
    """

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        # Reserved for future use
        pass
