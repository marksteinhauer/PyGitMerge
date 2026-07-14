"""Widget components for the Merge Editor.

Contains InlineActionOverlay, EditorPanel, and ConflictMinimap classes.
"""

import difflib
import logging
import re

from PyQt6.QtCore import QMimeData, QPoint, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QDrag, QFont, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.font_utils import get_monospace_font
from pygitmerge.ui.merge_editor_components.colors import is_dark_theme
from pygitmerge.ui.merge_editor_components.constants import (
    INDICATOR_CHAR_ADDED,
    INDICATOR_CHAR_CHANGED,
    MARKER_ADDED,
    MARKER_CHANGED,
    MARKER_DELETED,
    MARKER_PHANTOM,
)
from pygitmerge.ui.merge_editor_components.models import ConflictRegion, DiffBlock
from pygitmerge.ui.merge_editor_components.scintilla_editor import ScintillaEditor

# Module-level logger
_log = logging.getLogger("pygitmerge.merge_editor.widgets")


class InlineActionOverlay(QWidget):
    """
    Overlay widget that shows action buttons when hovering over diff blocks.

    This widget floats over the editor and displays an "Apply" button
    at the start of a diff block when the mouse hovers over it.
    """

    apply_block_clicked = pyqtSignal(object)  # Emits DiffBlock

    def __init__(self, parent=None):
        super().__init__(parent)

        # Make the overlay transparent and non-blocking for mouse events
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setMouseTracking(True)

        # Current block being shown
        self._current_block: DiffBlock | None = None

        # Layout for the button
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(0)

        # Use button with theme-aware styling
        self.apply_btn = QToolButton()
        self.apply_btn.setText(self.tr("Use"))
        self.apply_btn.setToolTip(self.tr("Use this block in the result"))
        self._apply_button_style()
        self.apply_btn.clicked.connect(self._on_apply_clicked)
        layout.addWidget(self.apply_btn)

    def _apply_button_style(self):
        """Apply theme-aware button styling using CSS class."""
        # Use CSS class defined in theme QSS files
        self.apply_btn.setProperty("class", "apply-button")

        # Hide by default
        self.hide()

        # Timer for delayed hiding
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self._do_hide)

    def show_for_block(self, block: DiffBlock, position: QPoint):
        """Show the overlay at the given position for the specified block."""
        self._current_block = block
        self._hide_timer.stop()
        self.move(position)
        self.adjustSize()
        self.show()
        self.raise_()

    def schedule_hide(self, delay_ms: int = 300):
        """Schedule hiding after a delay (allows moving mouse to the button)."""
        self._hide_timer.start(delay_ms)

    def cancel_hide(self):
        """Cancel any scheduled hide."""
        self._hide_timer.stop()

    def _do_hide(self):
        """Actually hide the overlay."""
        self._current_block = None
        self.hide()

    def _on_apply_clicked(self):
        """Emit signal when apply button is clicked."""
        if self._current_block:
            self.apply_block_clicked.emit(self._current_block)
            self._do_hide()

    def enterEvent(self, event):
        """Cancel hide when mouse enters the overlay."""
        self.cancel_hide()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Schedule hide when mouse leaves the overlay."""
        self.schedule_hide()
        super().leaveEvent(event)


class EditorPanel(QWidget):
    """Editor panel with title and QScintilla editor."""

    scroll_changed = pyqtSignal(int)
    # Signal emitted when user wants to apply a line: (line_number, line_text)
    apply_line_requested = pyqtSignal(int, str)
    # Signal emitted when user wants to apply a block: (start_line, end_line, block_text)
    apply_block_requested = pyqtSignal(int, int, str)
    # Signal emitted when content is dropped: (text, target_line)
    content_dropped = pyqtSignal(str, int)
    # Signal emitted when user wants to open word-merge editor: (line_number)
    word_merge_requested = pyqtSignal(int)

    # Custom MIME type for merge editor drag/drop
    MIME_TYPE = "application/x-pygitmerge-block"

    def __init__(self, title: str = "", parent=None):
        super().__init__(parent)

        self._diff_blocks: list[DiffBlock] = []
        self._panel_lines: list[str] = []
        self._inline_buttons_enabled = False
        self._drag_enabled = False
        self._drop_enabled = False
        self._drag_start_pos: QPoint | None = None
        self._panel_id = title.lower()  # "incoming", "result", or "current"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # Title label
        self.title_label = QLabel(title)
        # Use configured editor font for title
        from pygitmerge.ui.font_utils import get_editor_font

        title_font = get_editor_font()
        title_font.setWeight(QFont.Weight.Bold)
        self.title_label.setFont(title_font)
        self.title_label.setStyleSheet("padding: 2px 4px;")
        layout.addWidget(self.title_label)

        # QScintilla editor
        self.editor = ScintillaEditor()
        self.editor.scroll_changed.connect(self.scroll_changed.emit)
        layout.addWidget(self.editor, 1)

        # Context menu is disabled by default (enabled for left/right panels only)
        self._context_menu_enabled = False

        # Inline action overlay (created lazily)
        self._action_overlay: InlineActionOverlay | None = None

        # Drop indicator line
        self._drop_indicator_line: int = -1

    def set_text(self, text: str):
        """Set editor text."""
        self.editor.setText(text)
        self._panel_lines = text.splitlines()

    def get_text(self) -> str:
        """Get editor text."""
        return self.editor.text()

    def set_aligned_content(self, aligned_view):
        """
        Set content with phantom line support.

        Args:
            aligned_view: AlignedView from diff_alignment module
        """
        from pygitmerge.core.diff_alignment import AlignedView

        _log.debug(f"EditorPanel.set_aligned_content() called, panel_id={self._panel_id}")

        if not isinstance(aligned_view, AlignedView):
            _log.error(f"Expected AlignedView, got {type(aligned_view)}")
            raise TypeError("Expected AlignedView instance")

        # Enable custom line numbers
        self.editor.enable_custom_line_numbers(True)

        # Set the display text (includes empty lines for phantoms)
        display_text = aligned_view.get_display_text()
        _log.debug(
            f"  display_text length={len(display_text)}, lines={len(display_text.splitlines())}"
        )
        self.editor.setText(display_text)
        self._panel_lines = display_text.splitlines()

        # Set line number map
        line_map = aligned_view.get_line_number_map()
        _log.debug(f"  line_number_map has {len(line_map)} entries")
        self.editor.set_line_number_map(line_map)

        # Apply phantom markers
        self.editor.clear_markers()
        phantom_rows = aligned_view.get_phantom_rows()
        _log.debug(f"  phantom_rows: {len(phantom_rows)} rows")
        for display_row in phantom_rows:
            self.editor.mark_line(display_row, MARKER_PHANTOM)

        # Store aligned view for later reference
        self._aligned_view = aligned_view
        _log.debug(f"  set_aligned_content completed for {self._panel_id}")

    def apply_diff_markers_from_alignment(self, skip_display_lines: set[int] | None = None):
        """Apply diff markers based on the stored aligned view.

        Args:
            skip_display_lines: Optional set of display line numbers to skip
                                (these will get origin markers instead of diff markers).
        """
        if not hasattr(self, "_aligned_view") or self._aligned_view is None:
            return

        # Clear previous diff blocks
        self._diff_blocks = []

        # Update panel lines from current content
        self._panel_lines = self.editor.text().splitlines()

        diff_type_map = self._aligned_view.get_diff_type_map()
        skip_lines = skip_display_lines or set()

        # Group consecutive diff lines into blocks
        current_block_start = None
        current_block_end = None
        current_block_type = None

        # Process all rows in order
        max_row = max(diff_type_map.keys()) if diff_type_map else 0

        for row in range(max_row + 1):
            diff_type = diff_type_map.get(row)

            # NOTE: elif chain intentional — interleaved with skip_lines logic and
            # block-building state machine, a dict wouldn't simplify (reviewed 2026-02)
            # Skip lines that have origin tracking (they'll get origin markers instead)
            if row in skip_lines:
                # Still track diff blocks for context menu, but don't apply visual marker
                pass
            # Apply visual markers
            elif diff_type == "added":
                self.editor.mark_line(row, MARKER_ADDED)
            elif diff_type == "deleted":
                self.editor.mark_line(row, MARKER_DELETED)
            elif diff_type == "changed":
                self.editor.mark_line(row, MARKER_CHANGED)
            elif diff_type == "phantom":
                self.editor.mark_line(row, MARKER_PHANTOM)

            # Build diff blocks for context menu (skip phantom lines)
            is_diff_line = diff_type in ("added", "deleted", "changed")

            if is_diff_line:
                if current_block_start is None:
                    # Start new block
                    current_block_start = row
                    current_block_end = row + 1
                    current_block_type = diff_type
                elif diff_type == current_block_type:
                    # Extend current block
                    current_block_end = row + 1
                else:
                    # Different type - close current block, start new one
                    self._diff_blocks.append(
                        DiffBlock(
                            tag=current_block_type,
                            other_start=current_block_start,
                            other_end=current_block_end,
                            this_start=current_block_start,
                            this_end=current_block_end,
                        )
                    )
                    current_block_start = row
                    current_block_end = row + 1
                    current_block_type = diff_type
            else:
                # Non-diff line - close current block if any
                if current_block_start is not None:
                    self._diff_blocks.append(
                        DiffBlock(
                            tag=current_block_type,
                            other_start=current_block_start,
                            other_end=current_block_end,
                            this_start=current_block_start,
                            this_end=current_block_end,
                        )
                    )
                    current_block_start = None
                    current_block_end = None
                    current_block_type = None

        # Close final block if any
        if current_block_start is not None:
            self._diff_blocks.append(
                DiffBlock(
                    tag=current_block_type,
                    other_start=current_block_start,
                    other_end=current_block_end,
                    this_start=current_block_start,
                    this_end=current_block_end,
                )
            )

    def set_title(self, title: str):
        """Set panel title."""
        self.title_label.setText(title)

    def set_scroll_value(self, value: int):
        """Set scroll position."""
        self.editor.set_scroll_value(value)

    def set_read_only(self, read_only: bool):
        """Set read-only mode."""
        self.editor.setReadOnly(read_only)

    def set_reference_style(self):
        """Apply a subtle gray background to indicate this is a read-only reference panel."""
        self.editor.set_reference_background()

    def set_lexer_for_file(self, file_path: str):
        """Set syntax highlighting based on file extension."""
        self.editor.set_lexer_for_file(file_path)

    def enable_apply_context_menu(self, enabled: bool):
        """Enable or disable the apply context menu for this panel."""
        self._context_menu_enabled = enabled
        if enabled:
            self.editor.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            self.editor.customContextMenuRequested.connect(self._show_context_menu)
        else:
            self.editor.setContextMenuPolicy(Qt.ContextMenuPolicy.DefaultContextMenu)

    def enable_inline_buttons(self, enabled: bool):
        """Enable or disable inline action buttons on diff blocks."""
        self._inline_buttons_enabled = enabled
        if enabled:
            # Enable mouse tracking on the editor
            self.editor.setMouseTracking(True)
            # Install event filter to track mouse movement
            self.editor.viewport().installEventFilter(self)
            # Create overlay if not exists
            if not self._action_overlay:
                self._action_overlay = InlineActionOverlay(self)
                self._action_overlay.apply_block_clicked.connect(self._on_overlay_apply)
        else:
            self.editor.setMouseTracking(False)
            if self._action_overlay:
                self._action_overlay.hide()

    def eventFilter(self, obj, event):
        """Handle mouse events for inline buttons and drag operations."""
        if obj == self.editor.viewport():
            # Use integer values to avoid enum recursion issues in Python 3.11+/PyQt6
            # QEvent.Type values: MouseButtonPress=2, MouseMove=5, MouseButtonRelease=3, Leave=11
            event_type = event.type().value

            if event_type == 2:  # MouseButtonPress
                if self._drag_enabled and event.button() == Qt.MouseButton.LeftButton:
                    self._drag_start_pos = event.pos()

            elif event_type == 5:  # MouseMove
                # Handle inline buttons
                if self._inline_buttons_enabled:
                    self._handle_mouse_move(event.pos())

                # Handle drag initiation
                if self._drag_enabled and self._drag_start_pos is not None:
                    if event.buttons() & Qt.MouseButton.LeftButton:
                        # Check if we've moved enough to start a drag
                        diff = event.pos() - self._drag_start_pos
                        if diff.manhattanLength() >= QApplication.startDragDistance():
                            # Find the block at the drag start position
                            line = self.editor.lineAt(self._drag_start_pos)
                            block = self._find_block_at_line(line)
                            if block:
                                self._drag_start_pos = None
                                self._start_drag(block)

            elif event_type == 3:  # MouseButtonRelease
                self._drag_start_pos = None

            elif event_type == 11:  # Leave
                if self._action_overlay:
                    self._action_overlay.schedule_hide()
                self._drag_start_pos = None

        return super().eventFilter(obj, event)

    def _handle_mouse_move(self, pos: QPoint):
        """Handle mouse movement over the editor to show inline buttons."""
        if not self._action_overlay or not self._diff_blocks:
            return

        # Get line number at mouse position
        line = self.editor.lineAt(pos)
        if line < 0:
            self._action_overlay.schedule_hide()
            return

        # Find if we're over a diff block
        block = self._find_block_at_line(line)
        if not block:
            self._action_overlay.schedule_hide()
            return

        # Show overlay at the start of the block
        # Position it at the right edge of the line number margin
        block_start_line = block.this_start
        line_y = self.editor.SendScintilla(
            self.editor.SCI_POINTYFROMPOSITION,
            0,
            self.editor.positionFromLineIndex(block_start_line, 0),
        )

        # Get margin width to position button after line numbers
        margin_width = self.editor.marginWidth(0) + self.editor.marginWidth(1)

        # Map position to the panel (not editor viewport)
        editor_pos = self.editor.mapTo(self, QPoint(margin_width + 5, line_y))
        self._action_overlay.show_for_block(block, editor_pos)

    def _on_overlay_apply(self, block: DiffBlock):
        """Handle apply button click from the overlay."""
        self._apply_block(block)

    def _show_context_menu(self, pos: QPoint):
        """Show context menu at the given position."""
        if not self._context_menu_enabled:
            return

        # Get line number at click position
        line = self.editor.lineAt(pos)
        if line < 0:
            return

        # Check if this line is in a diff block - only show menu on diff lines
        block = self._find_block_at_line(line)
        if not block:
            # Not on a diff line - don't show context menu
            return

        menu = QMenu(self)

        # Context-specific actions first
        # Apply Line action (only on diff lines)
        apply_line_action = menu.addAction(self.tr("Use This Line"))
        apply_line_action.triggered.connect(lambda: self._apply_line(line))

        # Use This Block action
        apply_block_action = menu.addAction(self.tr("Use This Block"))
        apply_block_action.triggered.connect(lambda: self._apply_block(block))

        # Word-Level Merge action (only if not in word-merge mode)
        # Find the MergeEditorDialog by walking up the parent hierarchy
        is_word_merge_mode = False
        widget = self
        while widget is not None:
            if hasattr(widget, "_is_word_merge_mode"):
                is_word_merge_mode = widget._is_word_merge_mode
                break
            widget = widget.parent()

        if not is_word_merge_mode:
            menu.addSeparator()
            word_merge_action = menu.addAction(self.tr("Open Word-Level Merge..."))
            word_merge_action.triggered.connect(lambda: self.word_merge_requested.emit(line))

        # Add standard menu items (Undo, Redo, Copy, Paste, etc.) at the end
        menu.addSeparator()
        standard_menu = self.editor.createStandardContextMenu()
        for action in standard_menu.actions():
            menu.addAction(action)

        menu.exec(self.editor.mapToGlobal(pos))

    def _find_block_at_line(self, line: int) -> DiffBlock | None:
        """Find the diff block that contains the given line."""
        for block in self._diff_blocks:
            if block.this_start <= line < block.this_end:
                return block
        return None

    def _apply_line(self, line: int):
        """Emit signal to apply a single line."""
        if 0 <= line < len(self._panel_lines):
            self.apply_line_requested.emit(line, self._panel_lines[line])

    def _apply_block(self, block: DiffBlock):
        """Emit signal to apply a block of lines."""
        # Get lines from the block range
        block_lines = self._panel_lines[block.this_start : block.this_end]

        # Filter out phantom (empty) lines if using aligned view
        if hasattr(self, "_aligned_view") and self._aligned_view is not None:
            phantom_rows = set(self._aligned_view.get_phantom_rows())
            real_lines = []
            for i, line in enumerate(block_lines):
                display_row = block.this_start + i
                if display_row not in phantom_rows:
                    real_lines.append(line)
            block_text = "\n".join(real_lines)
        else:
            block_text = "\n".join(block_lines)

        self.apply_block_requested.emit(block.this_start, block.this_end, block_text)

    def highlight_differences(
        self, other_lines: list[str], is_incoming: bool, show_word_diff: bool = True
    ):
        """
        Highlight differences compared to another version.

        Args:
            other_lines: Lines from the other version to compare against
            is_incoming: True if this panel shows incoming (use green), False for current (use red)
            show_word_diff: If True, show inline word-level differences
        """
        self.editor.clear_markers()
        self.editor.clear_indicators()
        self._diff_blocks = []

        my_text = self.editor.text()
        my_lines = my_text.splitlines()
        self._panel_lines = my_lines

        # Use difflib to find differences
        matcher = difflib.SequenceMatcher(None, other_lines, my_lines)

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                continue

            # Store the diff block for context menu
            self._diff_blocks.append(
                DiffBlock(tag=tag, other_start=i1, other_end=i2, this_start=j1, this_end=j2)
            )

            # Determine marker type based on operation and panel type
            if tag == "insert":
                marker = MARKER_ADDED if is_incoming else MARKER_DELETED
            elif tag == "delete":
                continue  # Don't highlight deletions in this panel
            elif tag == "replace":
                marker = MARKER_CHANGED
                # Apply word-level highlighting for replace blocks (if enabled)
                if show_word_diff:
                    self._highlight_char_diffs(other_lines, my_lines, i1, i2, j1, j2)
            else:
                continue

            # Mark lines j1 to j2 in this panel
            for line_num in range(j1, j2):
                if line_num < len(my_lines):
                    self.editor.mark_line(line_num, marker)

    def _highlight_char_diffs(
        self,
        other_lines: list[str],
        my_lines: list[str],
        other_start: int,
        other_end: int,
        my_start: int,
        my_end: int,
    ):
        """
        Apply character-level diff highlighting within a replace block.

        Compares lines pairwise and highlights the specific characters that differ.
        """
        # Get the lines from each side
        other_block = other_lines[other_start:other_end]
        my_block = my_lines[my_start:my_end]

        # Calculate byte offset for the start of my_start line
        base_offset = 0
        for i in range(my_start):
            if i < len(my_lines):
                base_offset += len(my_lines[i]) + 1  # +1 for newline

        # Compare line by line (as many pairs as we can)
        max_lines = max(len(other_block), len(my_block))

        current_offset = base_offset
        for i in range(max_lines):
            if i < len(my_block):
                my_line = my_block[i]
                other_line = other_block[i] if i < len(other_block) else ""

                # Find character-level differences within this line
                self._highlight_line_char_diffs(other_line, my_line, current_offset)

                current_offset += len(my_line) + 1  # +1 for newline

    def _highlight_line_char_diffs(self, other_line: str, my_line: str, line_start_offset: int):
        """
        Highlight word-level differences within a single line.

        Uses word-based comparison instead of character-based to produce
        more intuitive results (e.g., "True" vs "False" highlights the
        entire words, not just the differing characters).

        Args:
            other_line: The line from the other version
            my_line: The line in this panel
            line_start_offset: Byte offset where my_line starts in the document
        """
        if not my_line:
            return

        # Tokenize into words while preserving positions
        def tokenize_with_positions(line: str) -> list[tuple[str, int, int]]:
            """Split line into tokens (words/operators/whitespace) with positions."""
            tokens = []
            # Match words, whitespace, or individual punctuation/operators
            for match in re.finditer(r"\S+|\s+", line):
                tokens.append((match.group(), match.start(), match.end()))
            return tokens

        other_tokens = tokenize_with_positions(other_line)
        my_tokens = tokenize_with_positions(my_line)

        # Extract just the token strings for comparison
        other_words = [t[0] for t in other_tokens]
        my_words = [t[0] for t in my_tokens]

        # Compare at word level
        word_matcher = difflib.SequenceMatcher(None, other_words, my_words)

        # Collect change regions and merge adjacent ones (separated only by whitespace)
        change_regions: list[tuple[int, int, str]] = []  # (start_char, end_char, tag)

        for tag, _i1, _i2, j1, j2 in word_matcher.get_opcodes():
            if tag == "equal":
                continue

            # Get the character range for the affected tokens in my_line
            if j1 < len(my_tokens) and j2 > j1:
                start_char = my_tokens[j1][1]
                end_char = my_tokens[j2 - 1][2]
                change_regions.append((start_char, end_char, tag))

        # Merge adjacent change regions (separated only by whitespace)
        merged_regions: list[tuple[int, int, str]] = []
        for start_char, end_char, tag in change_regions:
            if merged_regions:
                prev_start, prev_end, prev_tag = merged_regions[-1]
                # Check if current region is adjacent (only whitespace between)
                between = my_line[prev_end:start_char]
                if between.strip() == "" and len(between) <= 3:
                    # Merge: extend previous region to include current
                    # Use 'replace' if either region is a replace, otherwise keep tag
                    merged_tag = "replace" if prev_tag == "replace" or tag == "replace" else tag
                    merged_regions[-1] = (prev_start, end_char, merged_tag)
                    continue
            merged_regions.append((start_char, end_char, tag))

        # Apply indicators for merged regions
        for start_char, end_char, tag in merged_regions:
            length = end_char - start_char
            start_pos = line_start_offset + start_char

            if tag == "insert":
                self.editor.apply_indicator(INDICATOR_CHAR_ADDED, start_pos, length)
            elif tag == "replace":
                self.editor.apply_indicator(INDICATOR_CHAR_CHANGED, start_pos, length)

    # -------------------------------------------------------------------------
    # Drag & Drop Support
    # -------------------------------------------------------------------------

    def enable_drag(self, enabled: bool):
        """Enable dragging diff blocks from this panel."""
        self._drag_enabled = enabled
        if enabled:
            self.editor.viewport().installEventFilter(self)

    def enable_drop(self, enabled: bool):
        """Enable dropping content into this panel."""
        self._drop_enabled = enabled
        if enabled:
            self.setAcceptDrops(True)
            self.editor.setAcceptDrops(True)
        else:
            self.setAcceptDrops(False)
            self.editor.setAcceptDrops(False)

    def _start_drag(self, block: DiffBlock):
        """Start a drag operation for the given diff block."""
        # Get the text for this block
        block_lines = self._panel_lines[block.this_start : block.this_end]

        # Filter out phantom lines if using aligned view
        if hasattr(self, "_aligned_view") and self._aligned_view is not None:
            phantom_rows = set(self._aligned_view.get_phantom_rows())
            real_lines = []
            for i, line in enumerate(block_lines):
                display_row = block.this_start + i
                if display_row not in phantom_rows:
                    real_lines.append(line)
            block_text = "\n".join(real_lines)
        else:
            block_text = "\n".join(block_lines)

        if not block_text.strip():
            return

        # Create drag object
        drag = QDrag(self)
        mime_data = QMimeData()

        # Set custom MIME type with source panel info
        mime_data.setData(
            self.MIME_TYPE, f"{self._panel_id}:{block.this_start}:{block.this_end}".encode()
        )
        mime_data.setText(block_text)

        drag.setMimeData(mime_data)

        # Create a visual representation
        pixmap = self._create_drag_pixmap(block_text)
        drag.setPixmap(pixmap)
        drag.setHotSpot(QPoint(10, 10))

        # Execute drag
        drag.exec(Qt.DropAction.CopyAction)

    def _create_drag_pixmap(self, text: str) -> QPixmap:
        """Create a pixmap showing the dragged text preview."""
        lines = text.splitlines()
        max_lines = min(5, len(lines))
        preview = "\n".join(lines[:max_lines])
        if len(lines) > max_lines:
            preview += f"\n... (+{len(lines) - max_lines} lines)"

        # Create pixmap with text
        # Platform-appropriate monospace font
        font = get_monospace_font(9)
        from PyQt6.QtGui import QFontMetrics

        fm = QFontMetrics(font)

        # Calculate size
        width = min(
            300, max(100, fm.horizontalAdvance(max(preview.splitlines(), key=len, default="")))
        )
        height = fm.height() * (max_lines + (1 if len(lines) > max_lines else 0)) + 10

        pixmap = QPixmap(width + 20, height + 10)

        # Fill with semi-transparent background
        if is_dark_theme():
            pixmap.fill(QColor(60, 60, 60, 230))
        else:
            pixmap.fill(QColor(255, 255, 220, 230))

        # Draw text
        painter = QPainter(pixmap)
        painter.setFont(font)
        if is_dark_theme():
            painter.setPen(QColor(220, 220, 220))
        else:
            painter.setPen(QColor(40, 40, 40))

        y = fm.ascent() + 5
        for line in preview.splitlines():
            painter.drawText(10, y, line[:50])  # Truncate long lines
            y += fm.height()

        # Draw border
        painter.setPen(QPen(QColor(100, 100, 100), 1))
        painter.drawRect(0, 0, pixmap.width() - 1, pixmap.height() - 1)

        painter.end()
        return pixmap

    def dragEnterEvent(self, event):
        """Handle drag enter - accept if it's our MIME type."""
        if not self._drop_enabled:
            event.ignore()
            return

        if event.mimeData().hasFormat(self.MIME_TYPE) or event.mimeData().hasText():
            event.acceptProposedAction()
            # Show drop indicator
            self._update_drop_indicator(event.position().toPoint())
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        """Handle drag move - update drop indicator."""
        if not self._drop_enabled:
            event.ignore()
            return

        if event.mimeData().hasFormat(self.MIME_TYPE) or event.mimeData().hasText():
            event.acceptProposedAction()
            self._update_drop_indicator(event.position().toPoint())
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        """Handle drag leave - clear drop indicator."""
        self._drop_indicator_line = -1
        self.editor.update()

    def dropEvent(self, event):
        """Handle drop - insert content at drop position."""
        if not self._drop_enabled:
            event.ignore()
            return

        mime_data = event.mimeData()
        text = mime_data.text() if mime_data.hasText() else ""

        if not text:
            event.ignore()
            return

        # Get drop line
        pos = event.position().toPoint()
        # Map to editor coordinates
        editor_pos = self.editor.mapFrom(self, pos)
        drop_line = self.editor.lineAt(editor_pos)

        if drop_line < 0:
            drop_line = self.editor.lines() - 1

        # Clear drop indicator
        self._drop_indicator_line = -1

        # Emit signal for the parent to handle
        self.content_dropped.emit(text, drop_line)
        event.acceptProposedAction()

    def _update_drop_indicator(self, pos: QPoint):
        """Update the visual drop indicator line."""
        # Map to editor coordinates
        editor_pos = self.editor.mapFrom(self, pos)
        line = self.editor.lineAt(editor_pos)

        if line >= 0 and line != self._drop_indicator_line:
            self._drop_indicator_line = line
            # Force repaint to show indicator
            self.editor.update()


class ConflictMinimap(QFrame):
    """
    A vertical minimap showing an overview of conflicts in the document.

    Displays the entire document as a thin strip with conflict regions
    highlighted. Clicking on a region scrolls the editor to that position.
    """

    # Signal emitted when user clicks on the minimap to navigate
    line_clicked = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)

        self._total_lines = 0
        self._conflict_regions: list[ConflictRegion] = []
        self._diff_blocks: list[DiffBlock] = []
        self._viewport_start = 0
        self._viewport_end = 0

        # Get theme-aware colors
        self._update_colors()

        # Fixed width for the minimap
        self.setFixedWidth(20)
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Sunken)
        self.setLineWidth(1)

        # Enable mouse tracking for hover effects
        self.setMouseTracking(True)

    def _update_colors(self):
        """Update colors based on current theme."""
        dark = is_dark_theme()
        if dark:
            # Dark theme colors with alpha for transparency
            self.CONFLICT_COLOR = QColor(255, 150, 80, 220)  # Orange for conflicts
            self.DIFF_ADDED_COLOR = QColor(80, 160, 80, 200)  # Dark green for additions
            self.DIFF_DELETED_COLOR = QColor(160, 80, 80, 200)  # Dark red for deletions
            self.DIFF_CHANGED_COLOR = QColor(160, 160, 80, 200)  # Dark yellow for changes
            self.VIEWPORT_COLOR = QColor(200, 200, 200, 60)  # Light overlay for visible area
            self.BACKGROUND_COLOR = QColor(30, 30, 30)  # Dark background
        else:
            # Light theme colors
            self.CONFLICT_COLOR = QColor(255, 180, 100, 200)  # Orange for conflicts
            self.DIFF_ADDED_COLOR = QColor(150, 230, 150, 180)  # Green for additions
            self.DIFF_DELETED_COLOR = QColor(230, 150, 150, 180)  # Red for deletions
            self.DIFF_CHANGED_COLOR = QColor(255, 255, 150, 180)  # Yellow for changes
            self.VIEWPORT_COLOR = QColor(100, 100, 100, 60)  # Gray overlay for visible area
            self.BACKGROUND_COLOR = QColor(245, 245, 245)  # Light gray background

    def set_document_info(
        self, total_lines: int, conflict_regions: list[ConflictRegion], diff_blocks: list[DiffBlock]
    ):
        """Update the minimap with document information."""
        self._total_lines = max(1, total_lines)
        self._conflict_regions = conflict_regions
        self._diff_blocks = diff_blocks
        self.update()

    def set_viewport(self, first_visible_line: int, visible_lines: int):
        """Update the viewport indicator showing the currently visible area."""
        self._viewport_start = first_visible_line
        self._viewport_end = first_visible_line + visible_lines
        self.update()

    def paintEvent(self, event):
        """Draw the minimap."""
        super().paintEvent(event)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Get drawing area (inside frame)
        rect = self.contentsRect()
        x = rect.x()
        y = rect.y()
        width = rect.width()
        height = rect.height()

        # Fill background
        painter.fillRect(rect, self.BACKGROUND_COLOR)

        if self._total_lines == 0:
            return

        # Calculate scaling factor (pixels per line)
        scale = height / self._total_lines

        # Draw diff blocks first (behind conflicts)
        for block in self._diff_blocks:
            block_y = y + int(block.this_start * scale)
            block_height = max(2, int((block.this_end - block.this_start) * scale))

            if block.tag == "insert":
                color = self.DIFF_ADDED_COLOR
            elif block.tag == "delete":
                color = self.DIFF_DELETED_COLOR
            elif block.tag == "replace":
                color = self.DIFF_CHANGED_COLOR
            else:
                continue

            painter.fillRect(x, block_y, width, block_height, color)

        # Draw conflict regions (on top of diffs)
        for region in self._conflict_regions:
            region_y = y + int(region.start_line * scale)
            region_height = max(3, int((region.end_line - region.start_line + 1) * scale))

            painter.fillRect(x, region_y, width, region_height, self.CONFLICT_COLOR)

            # Draw a small triangle marker on the left edge
            painter.setPen(QPen(QColor(200, 100, 0), 1))
            painter.drawLine(x, region_y, x + 4, region_y + 2)
            painter.drawLine(x + 4, region_y + 2, x, region_y + 4)

        # Draw viewport indicator
        if self._viewport_end > self._viewport_start:
            viewport_y = y + int(self._viewport_start * scale)
            viewport_height = max(4, int((self._viewport_end - self._viewport_start) * scale))

            # Semi-transparent overlay
            painter.fillRect(x, viewport_y, width, viewport_height, self.VIEWPORT_COLOR)

            # Border around viewport
            painter.setPen(QPen(QColor(80, 80, 80), 1))
            painter.drawRect(x, viewport_y, width - 1, viewport_height)

    def mousePressEvent(self, event):
        """Handle click to navigate to position."""
        if event.button() == Qt.MouseButton.LeftButton and self._total_lines > 0:
            # Calculate which line was clicked
            rect = self.contentsRect()
            relative_y = event.pos().y() - rect.y()
            scale = rect.height() / self._total_lines
            clicked_line = int(relative_y / scale)

            # Clamp to valid range
            clicked_line = max(0, min(clicked_line, self._total_lines - 1))

            self.line_clicked.emit(clicked_line)

    def sizeHint(self):
        """Preferred size."""
        return QSize(20, 200)


class LoadingOverlay(QWidget):
    """
    Semi-transparent loading overlay with progress indicator.

    Displayed over the merge editor while async diff computation is in progress.
    Shows a spinner and progress message.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        # Make overlay cover parent
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setAutoFillBackground(False)

        # Progress tracking
        self._progress = 0
        self._message = self.tr("Loading...")
        self._spinner_angle = 0

        # Setup UI
        self._setup_ui()

        # Animation timer for spinner
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate_spinner)

    def _setup_ui(self):
        """Setup the overlay UI."""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Container for centered content
        container = QFrame()
        container.setObjectName("loadingContainer")
        container.setFixedSize(280, 120)

        container_layout = QVBoxLayout(container)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.setSpacing(12)

        # Message label
        self._message_label = QLabel(self._message)
        self._message_label.setObjectName("loadingMessage")
        self._message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(self._message_label)

        # Progress label
        self._progress_label = QLabel("0%")
        self._progress_label.setObjectName("loadingProgress")
        self._progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(self._progress_label)

        layout.addWidget(container)

        # Apply styles
        self._apply_styles()

    def _apply_styles(self):
        """Apply theme-aware styles."""
        dark = is_dark_theme()

        if dark:
            bg_color = "rgba(30, 30, 30, 220)"
            container_bg = "#2d2d2d"
            container_border = "#555555"
            text_color = "#e0e0e0"
            progress_color = "#4a9eff"
        else:
            bg_color = "rgba(255, 255, 255, 220)"
            container_bg = "#ffffff"
            container_border = "#cccccc"
            text_color = "#333333"
            progress_color = "#0066cc"

        self.setStyleSheet(f"""
            LoadingOverlay {{
                background-color: {bg_color};
            }}
            #loadingContainer {{
                background-color: {container_bg};
                border: 2px solid {container_border};
                border-radius: 8px;
            }}
            #loadingMessage {{
                color: {text_color};
                font-size: 13px;
                font-weight: bold;
            }}
            #loadingProgress {{
                color: {progress_color};
                font-size: 18px;
                font-weight: bold;
            }}
        """)

    def set_progress(self, progress: int, message: str = "") -> None:
        """
        Update progress display.

        Args:
            progress: Progress percentage (0-100)
            message: Optional status message
        """
        self._progress = max(0, min(100, progress))
        if message:
            self._message = message

        self._message_label.setText(self._message)
        self._progress_label.setText(f"{self._progress}%")
        self.update()

    def showEvent(self, event):
        """Start animation when shown."""
        super().showEvent(event)
        self._timer.start(50)  # 20 FPS

    def hideEvent(self, event):
        """Stop animation when hidden."""
        super().hideEvent(event)
        self._timer.stop()

    def _animate_spinner(self):
        """Animate the spinner."""
        self._spinner_angle = (self._spinner_angle + 10) % 360
        self.update()

    def paintEvent(self, event):
        """Draw the overlay with optional spinner."""
        super().paintEvent(event)

        # Draw spinner arc
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Center of widget
        center = self.rect().center()

        # Draw spinner
        spinner_rect = self.rect()
        spinner_rect.setSize(QSize(40, 40))
        spinner_rect.moveCenter(QPoint(center.x(), center.y() - 60))

        # Spinner color
        dark = is_dark_theme()
        color = QColor("#4a9eff") if dark else QColor("#0066cc")

        pen = QPen(color, 3)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)

        # Draw arc (spinning effect)
        painter.drawArc(spinner_rect, self._spinner_angle * 16, 270 * 16)

    def resizeEvent(self, event):
        """Resize to cover parent."""
        super().resizeEvent(event)
        if self.parent():
            self.setGeometry(self.parent().rect())
