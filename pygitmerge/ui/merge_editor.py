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
Merge Editor Dialog - Using QScintilla for professional code editing.

Features:
- 3 Editor panels (Incoming, Result, Current)
- Built-in line numbers via QScintilla margins
- Synchronized scrolling between all panels
- Diff highlighting with background colors
- Origin tracking for line sources (Phase 2)
- Detailed logging for debugging (Phase 7)
"""

import os

from PyQt6.QtCore import QPoint, QSettings, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

# AsyncDiffResult is a data class, AsyncDiffLoader needs Qt wrapper for signals
from pygitmerge.core.async_diff import AsyncDiffResult
from pygitmerge.core.conflict_analyzer import (
    ConflictAnalyzer,
    ConflictRegionData,
    ConflictSuggestion,
    SuggestionType,
)
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.merge_editor_components import (
    INDICATOR_CHAR_ADDED,
    INDICATOR_CHAR_CHANGED,
    INDICATOR_CHAR_DELETED,
    LEXER_MAP,
    MARKER_ADDED,
    MARKER_CHANGED,
    MARKER_DELETED,
    MARKER_FROM_LEFT,
    MARKER_FROM_RIGHT,
    MARKER_MANUAL,
    MARKER_PHANTOM,
    ORIGIN_BOTH,
    ORIGIN_LEFT,
    ORIGIN_MANUAL,
    ORIGIN_RIGHT,
    SETTINGS_SHOW_WORD_DIFF,
    SETTINGS_STAGE_AFTER_SAVE,
    ApplyHandler,
    BlockRestoreManager,
    ConflictMinimap,
    ConflictNavigator,
    ConflictRegion,
    ConflictResolutionManager,
    ContextMenuHandler,
    DarkDiffColors,
    DiffBlock,
    DiffBlockFinder,
    DiffColors,
    EditCommand,
    EditorPanel,
    InlineActionOverlay,
    LightDiffColors,
    LineOriginManager,
    LoadingOverlay,
    MultiFileManager,
    ScintillaEditor,
    ScrollSyncManager,
    SearchManager,
    UndoStack,
    ViewAlignmentManager,
    WordDiffHighlighter,
    WordMergeManager,
    create_toolbar,
    get_diff_colors,
    is_dark_theme,
    parse_conflict_file,
    setup_keyboard_shortcuts,
)
from pygitmerge.ui.workers import QtAsyncDiffLoader as AsyncDiffLoader
from pygitmerge.utils.logging_config import get_merge_editor_logger

# Module-level logger for Merge Editor
_log = get_merge_editor_logger()

# Re-export for backward compatibility
__all__ = [
    "MergeEditorDialog",
    "ScintillaEditor",
    "InlineActionOverlay",
    "EditorPanel",
    "ConflictMinimap",
    "DiffBlock",
    "EditCommand",
    "UndoStack",
    "ConflictRegion",
    "parse_conflict_file",
    "LightDiffColors",
    "DarkDiffColors",
    "DiffColors",
    "is_dark_theme",
    "get_diff_colors",
    "LEXER_MAP",
    "MARKER_ADDED",
    "MARKER_DELETED",
    "MARKER_CHANGED",
    "MARKER_PHANTOM",
    "MARKER_FROM_LEFT",
    "MARKER_FROM_RIGHT",
    "MARKER_MANUAL",
    "ORIGIN_LEFT",
    "ORIGIN_RIGHT",
    "ORIGIN_BOTH",
    "ORIGIN_MANUAL",
    "INDICATOR_CHAR_ADDED",
    "INDICATOR_CHAR_DELETED",
    "INDICATOR_CHAR_CHANGED",
    "SETTINGS_SHOW_WORD_DIFF",
    "SETTINGS_STAGE_AFTER_SAVE",
]


class MergeEditorDialog(BaseDialog):
    """
    Merge Editor Dialog.

    Structure:
    - Top: Toolbar with navigation and diff options
    - Middle: 3 Editor panels side by side (Incoming, Result, Current)
    - Bottom: Cancel and Save buttons
    """

    # Signal emitted when a file is resolved in multi-file mode
    file_resolved = pyqtSignal(int)  # index of resolved file

    def __init__(self, parent=None, multi_file_mode: bool = False):
        # Multi-file mode settings
        self._multi_file_mode = multi_file_mode
        self._conflict_files: list[tuple[str, str, str, str]] = []  # (path, content, base, branch)
        self._file_resolved: list[bool] = []
        self._current_file_index: int = -1
        self._file_resolutions: dict = {}  # Store resolutions by path

        # Word-merge mode flag (set to True when opened from Word-Level Merge Editor)
        self._is_word_merge_mode: bool = False

        super().__init__(parent, multi_file_mode=multi_file_mode)
        self.setModal(True)  # Prevent interaction with parent while dialog is open
        self.setObjectName("mergeEditor")

        _log.info("=" * 60)
        _log.info("MergeEditorDialog.__init__ started")
        _log.info(f"  multi_file_mode={multi_file_mode}")

        self.setWindowTitle(self.tr("Merge Editor"))
        self.resize(1400, 900)

        # Load persistent settings
        settings = QSettings()
        self._show_word_diff = settings.value(SETTINGS_SHOW_WORD_DIFF, False, type=bool)
        self._stage_after_save_default = settings.value(SETTINGS_STAGE_AFTER_SAVE, True, type=bool)
        # Diff algorithm: always start with myers (not persisted)
        self._diff_algorithm = "myers"

        # Store original texts for diff mapping
        self._incoming_lines: list[str] = []
        self._current_lines: list[str] = []

        # Store diff mappings between incoming/current and result
        self._incoming_to_result_map: list[DiffBlock] = []
        self._current_to_result_map: list[DiffBlock] = []

        # Conflict navigation
        self._conflict_regions: list[ConflictRegion] = []
        self._current_conflict_index: int = -1
        self._current_diff_block_index: int = 0  # For diff block navigation
        self._cached_navigation_blocks: list[DiffBlock] = []  # Cached for stable navigation

        # Undo/Redo stack
        self._undo_stack = UndoStack()

        # Line origin tracking for result editor
        # Maps line number (0-based) -> origin type (ORIGIN_LEFT, ORIGIN_RIGHT, etc.)
        self._line_origins: dict[int, str] = {}

        # Base panel (4-way merge) - lazy created
        self._base_content: str = ""
        self._show_base_panel: bool = False
        self.base_panel: EditorPanel | None = None

        # Smart Suggestions
        self._conflict_analyzer = ConflictAnalyzer()
        self._current_suggestion: ConflictSuggestion | None = None
        self.suggestion_banner: QFrame | None = None

        # File sidebar for multi-file mode (lazy created)
        self.file_sidebar: QWidget | None = None

        # Async diff loading support (Phase 5)
        self._async_loader = AsyncDiffLoader(self)
        self._async_loader.loading_started.connect(self._on_loading_started)
        self._async_loader.progress_changed.connect(self._on_loading_progress)
        self._async_loader.result_ready.connect(self._on_loading_complete)
        self._async_loader.loading_error.connect(self._on_loading_error)
        self._loading_overlay: LoadingOverlay | None = None

        # Search manager
        self._search_manager = SearchManager(self)

        # Manager classes (extracted functionality)
        self._word_merge_manager = WordMergeManager(self)
        self._diff_block_finder = DiffBlockFinder(self)
        self._conflict_navigator = ConflictNavigator(self)
        self._multi_file_manager = MultiFileManager(self)
        self._conflict_resolution_manager = ConflictResolutionManager(self)
        self._block_restore_manager = BlockRestoreManager(self)
        self._word_diff_highlighter = WordDiffHighlighter(self)
        self._context_menu_handler = ContextMenuHandler(self)
        self._apply_handler = ApplyHandler(self)
        self._view_alignment_manager = ViewAlignmentManager(self)
        self._line_origin_manager = LineOriginManager(self)

        _log.debug("Calling _setup_ui()")
        self._setup_ui()

        # Initialize scroll sync manager (after panels are created)
        _log.debug("Creating ScrollSyncManager")
        self._scroll_sync = ScrollSyncManager(
            left_panel=self.left_panel,
            middle_panel=self.middle_panel,
            right_panel=self.right_panel,
            on_viewport_changed=self._update_minimap_viewport,
        )
        _log.debug("Calling _setup_scroll_sync()")
        self._setup_scroll_sync()
        _log.debug("Calling _setup_apply_handlers()")
        self._setup_apply_handlers()
        _log.debug("Calling _setup_keyboard_shortcuts()")
        self._setup_keyboard_shortcuts()

        # Create file sidebar if in multi-file mode
        if self._multi_file_mode:
            _log.debug("Creating file sidebar for multi-file mode")
            self._create_file_sidebar()

        _log.info("MergeEditorDialog.__init__ completed")

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # Toolbar - delegated to toolbar_builder module
        self.toolbar = create_toolbar(self)
        layout.addWidget(self.toolbar)

        # Search bar (hidden by default, shown with Ctrl+F)
        self._search_bar = self._search_manager.create_search_bar()
        layout.addWidget(self._search_bar)
        self._search_bar.hide()

        # Middle: 3 Editor panels in a splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        self.left_panel = EditorPanel(self.tr("Incoming"))
        self.left_panel.set_read_only(True)
        self.left_panel.enable_apply_context_menu(True)  # Enable context menu
        self.left_panel.enable_inline_buttons(True)  # Enable inline action buttons

        self.middle_panel = EditorPanel(self.tr("Result"))
        # Middle panel is editable, no apply context menu or inline buttons
        # Set up tooltip callback for showing line origin on hover
        self.middle_panel.editor.set_line_origin_tooltip_callback(self._get_line_origin_tooltip)

        self.right_panel = EditorPanel(self.tr("Current"))
        self.right_panel.set_read_only(True)
        self.right_panel.enable_apply_context_menu(True)  # Enable context menu
        self.right_panel.enable_inline_buttons(True)  # Enable inline action buttons

        # Create a container for the middle panel with the minimap
        middle_container = QWidget()
        middle_layout = QHBoxLayout(middle_container)
        middle_layout.setContentsMargins(0, 0, 0, 0)
        middle_layout.setSpacing(2)
        middle_layout.addWidget(self.middle_panel)

        # Add minimap next to the middle panel
        self.minimap = ConflictMinimap()
        self.minimap.setToolTip(self.tr("Conflict overview - click to navigate"))
        self.minimap.line_clicked.connect(self._on_minimap_clicked)
        middle_layout.addWidget(self.minimap)

        self.splitter.addWidget(self.left_panel)
        self.splitter.addWidget(middle_container)
        self.splitter.addWidget(self.right_panel)

        # Equal sizes for all panels
        self.splitter.setSizes([400, 420, 400])

        layout.addWidget(self.splitter, 1)

        # Bottom: Button bar
        button_bar = QWidget()
        button_layout = QHBoxLayout(button_bar)
        button_layout.setContentsMargins(0, 4, 0, 0)

        self.cancel_btn = QPushButton(self.tr("Cancel"))
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)

        button_layout.addStretch()

        # Apply all buttons
        self.apply_all_left_btn = QPushButton(self.tr("Use All from Left"))
        self.apply_all_left_btn.clicked.connect(self._apply_all_left)
        button_layout.addWidget(self.apply_all_left_btn)

        self.apply_all_right_btn = QPushButton(self.tr("Use All from Right"))
        self.apply_all_right_btn.clicked.connect(self._apply_all_right)
        button_layout.addWidget(self.apply_all_right_btn)

        button_layout.addStretch()

        # Stage after save checkbox
        self.stage_after_save_cb = QCheckBox(self.tr("Stage after save"))
        self.stage_after_save_cb.setChecked(self._stage_after_save_default)
        self.stage_after_save_cb.setToolTip(
            self.tr(
                "When checked, the file will be automatically staged after saving,\n"
                "marking the conflict as resolved."
            )
        )
        self.stage_after_save_cb.toggled.connect(self._on_stage_after_save_changed)
        button_layout.addWidget(self.stage_after_save_cb)

        self.save_btn = QPushButton(self.tr("Save"))
        self.save_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.save_btn)

        layout.addWidget(button_bar)

    def _setup_scroll_sync(self):
        """Setup synchronized scrolling between all three panels."""
        self._scroll_sync.setup_connections()

    def _toggle_show_word_diff(self, enabled: bool):
        """Toggle inline word-level diff display and save preference."""
        self._show_word_diff = enabled
        # Save preference
        settings = QSettings()
        settings.setValue(SETTINGS_SHOW_WORD_DIFF, enabled)
        # Refresh highlighting to apply/remove word diff indicators
        self._refresh_highlighting()

    def _set_diff_algorithm(self, algorithm: str):
        """
        Change the diff algorithm used for comparison.

        Args:
            algorithm: One of "myers", "patience", or "histogram"
        """
        # Update UI
        algo_names = {"myers": "Myers", "patience": "Patience", "histogram": "Histogram"}
        self.diff_algo_btn.setText(
            self.tr("Algorithm: {name} ▼").format(name=algo_names.get(algorithm, algorithm))
        )

        # Update checkmarks
        for name, action in self._diff_algo_actions.items():
            action.setChecked(name == algorithm)

        # Store the algorithm preference (not persisted between sessions)
        self._diff_algorithm = algorithm

        # Reload the diff with new algorithm if we have content
        if hasattr(self, "_incoming_lines") and self._incoming_lines:
            self._reload_with_algorithm(algorithm)

    def _reload_with_algorithm(self, algorithm: str):
        """Reload the current content with a different diff algorithm."""
        from pygitmerge.core.diff_alignment import create_three_way_alignment

        # Get current result content (excluding phantoms)
        result_lines = self._get_real_result_lines()

        # Re-create alignment with new algorithm
        incoming_view, result_view, current_view = create_three_way_alignment(
            self._incoming_lines,
            result_lines,
            self._current_lines,
            algorithm=algorithm,
        )

        # Update views
        self._incoming_view = incoming_view
        self._result_view = result_view
        self._current_view = current_view

        # Refresh panels
        self.left_panel.set_aligned_content(incoming_view)
        self.middle_panel.set_aligned_content(result_view)
        self.right_panel.set_aligned_content(current_view)

        # Refresh highlighting
        self._apply_aligned_highlighting()

    def _toggle_base_panel(self, show: bool):
        """
        Toggle the Base panel visibility for 4-way merge view.

        When enabled, shows the common ancestor (base) version between
        Incoming and Result panels to help understand what changed.
        """
        self._show_base_panel = show
        self._scroll_sync.set_base_panel_visible(show)

        if show:
            # Create base panel if it doesn't exist yet
            if self.base_panel is None:
                self._create_base_panel()

            # Insert base panel after left panel (index 1)
            # Current order: [left, middle_container, right]
            # New order: [left, base, middle_container, right]
            self.splitter.insertWidget(1, self.base_panel)
            self.base_panel.show()

            # Set content if available
            if self._base_content:
                self.base_panel.set_text(self._base_content)
                # Apply syntax highlighting if file path was set
                if hasattr(self, "_file_path") and self._file_path:
                    self.base_panel.set_lexer_for_file(self._file_path)
                # Highlight differences from result
                result_lines = self.middle_panel.get_text().splitlines()
                self.base_panel.highlight_differences(
                    result_lines, is_incoming=False, show_word_diff=self._show_word_diff
                )

            # Adjust splitter sizes for 4 panels
            self.splitter.setSizes([300, 300, 340, 300])
        else:
            # Hide base panel
            if self.base_panel is not None:
                self.base_panel.hide()
                # Remove from splitter (widget stays hidden but detached)
                self.base_panel.setParent(None)

            # Restore 3-panel sizes
            self.splitter.setSizes([400, 420, 400])

    def _create_base_panel(self):
        """Create the Base panel for 4-way merge view (lazy initialization)."""
        self.base_panel = EditorPanel(self.tr("Base (Common Ancestor)"))
        self.base_panel.set_read_only(True)
        # Apply subtle gray background to indicate read-only reference
        self.base_panel.set_reference_style()
        # No context menu or inline buttons for base - it's read-only reference

        # Register with scroll sync manager and connect signals
        self._scroll_sync.set_base_panel(self.base_panel, visible=True)
        self._scroll_sync.setup_base_panel_connections()

    def _on_stage_after_save_changed(self, checked: bool):
        """Save the Stage after Save preference when user changes it."""
        settings = QSettings()
        settings.setValue(SETTINGS_STAGE_AFTER_SAVE, checked)

    def _apply_all_left(self):
        """Apply all changes from the left (Incoming) panel to the result."""
        # Use actual lines without phantom rows
        result_lines = self._get_real_result_lines()
        old_text = "\n".join(result_lines)
        new_text = "\n".join(self._incoming_lines)

        # Push to undo stack
        self._push_undo(old_text, new_text, self.tr("Use All from Left"))

        scroll_pos = self.middle_panel.editor.firstVisibleLine()

        # Set the text in middle panel
        self.middle_panel.set_text(new_text)

        # Set pending result lines for proper refresh
        self._pending_result_lines = list(self._incoming_lines)
        self._refresh_highlighting()
        self.middle_panel.editor.setFirstVisibleLine(scroll_pos)

    def _apply_all_right(self):
        """Apply all changes from the right (Current) panel to the result."""
        # Use actual lines without phantom rows
        result_lines = self._get_real_result_lines()
        old_text = "\n".join(result_lines)
        new_text = "\n".join(self._current_lines)

        # Push to undo stack
        self._push_undo(old_text, new_text, self.tr("Use All from Right"))

        scroll_pos = self.middle_panel.editor.firstVisibleLine()

        # Set the text in middle panel
        self.middle_panel.set_text(new_text)

        # Set pending result lines for proper refresh
        self._pending_result_lines = list(self._current_lines)
        self._refresh_highlighting()
        self.middle_panel.editor.setFirstVisibleLine(scroll_pos)

    def _apply_left_for_all_conflicts(self):
        """Apply left (incoming) version for all conflict regions."""
        if not self._conflict_regions:
            return

        # Store current result for undo
        old_text = self.middle_panel.get_text()

        # Process each conflict (use indices to track correctly)
        num_conflicts = len(self._conflict_regions)
        for i in range(num_conflicts):
            self._navigate_to_conflict(i)
            self._accept_left_for_current_conflict()

        # Get new text after all operations
        new_text = self.middle_panel.get_text()

        # Clear individual undo entries and create one combined entry
        # Remove entries created by _accept_left_for_current_conflict
        entries_to_remove = []
        for j in range(len(self._undo_stack._undo_stack) - 1, -1, -1):
            if j < len(self._undo_stack._undo_stack):
                cmd = self._undo_stack._undo_stack[j]
                if "Accept Left" in cmd.description:
                    entries_to_remove.append(j)
                else:
                    break

        for idx in entries_to_remove:
            if idx < len(self._undo_stack._undo_stack):
                self._undo_stack._undo_stack.pop(idx)

        # Add combined undo entry
        if old_text != new_text:
            self._push_undo(old_text, new_text, self.tr("Use Left for All Conflicts"))

        self._update_undo_redo_buttons()

    def _apply_right_for_all_conflicts(self):
        """Apply right (current) version for all conflict regions."""
        if not self._conflict_regions:
            return

        # Store current result for undo
        old_text = self.middle_panel.get_text()

        # Process each conflict (use indices to track correctly)
        num_conflicts = len(self._conflict_regions)
        for i in range(num_conflicts):
            self._navigate_to_conflict(i)
            self._accept_right_for_current_conflict()

        # Get new text after all operations
        new_text = self.middle_panel.get_text()

        # Clear individual undo entries and create one combined entry
        entries_to_remove = []
        for j in range(len(self._undo_stack._undo_stack) - 1, -1, -1):
            if j < len(self._undo_stack._undo_stack):
                cmd = self._undo_stack._undo_stack[j]
                if "Accept Right" in cmd.description:
                    entries_to_remove.append(j)
                else:
                    break

        for idx in entries_to_remove:
            if idx < len(self._undo_stack._undo_stack):
                self._undo_stack._undo_stack.pop(idx)

        # Add combined undo entry
        if old_text != new_text:
            self._push_undo(old_text, new_text, self.tr("Use Right for All Conflicts"))

        self._update_undo_redo_buttons()

    def _setup_apply_handlers(self):
        """Setup handlers for apply line/block from left and right panels."""
        # Left panel (Incoming) -> apply to middle (Result)
        self.left_panel.apply_line_requested.connect(
            lambda line, text: self._apply_line_from_panel("left", line, text)
        )
        self.left_panel.apply_block_requested.connect(
            lambda start, end, text: self._apply_block_from_panel("left", start, end, text)
        )

        # Right panel (Current) -> apply to middle (Result)
        self.right_panel.apply_line_requested.connect(
            lambda line, text: self._apply_line_from_panel("right", line, text)
        )
        self.right_panel.apply_block_requested.connect(
            lambda start, end, text: self._apply_block_from_panel("right", start, end, text)
        )

        # Connect word-merge signals from left and right panels
        self.left_panel.word_merge_requested.connect(
            lambda line: self._open_word_level_merge(line, source_panel="left")
        )
        self.right_panel.word_merge_requested.connect(
            lambda line: self._open_word_level_merge(line, source_panel="right")
        )

        # Setup context menu for middle panel (restore options + standard menu + word-merge)
        self.middle_panel.editor.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.middle_panel.editor.customContextMenuRequested.connect(self._show_result_context_menu)

        # Enable Drag & Drop: drag from left/right, drop on middle
        self.left_panel.enable_drag(True)
        self.right_panel.enable_drag(True)
        self.middle_panel.enable_drop(True)

        # Handle dropped content on middle panel
        self.middle_panel.content_dropped.connect(self._on_content_dropped)

        # Track cursor position in all editors for context-sensitive accept buttons
        self.left_panel.editor.cursorPositionChanged.connect(self._on_cursor_position_changed)
        self.middle_panel.editor.cursorPositionChanged.connect(self._on_cursor_position_changed)
        self.right_panel.editor.cursorPositionChanged.connect(self._on_cursor_position_changed)

    def _add_block_restore_actions(self, menu, line: int, add_separator: bool = True) -> bool:
        """Delegate to ContextMenuHandler."""
        return self._context_menu_handler.add_block_restore_actions(menu, line, add_separator)

    def _show_result_context_menu(self, pos: QPoint):
        """Delegate to ContextMenuHandler."""
        self._context_menu_handler.show_result_context_menu(pos)

    def _delete_result_line(self, display_line: int):
        """Delegate to ContextMenuHandler."""
        self._context_menu_handler.delete_result_line(display_line)

    # ==================== Word Merge Methods (delegated) ====================

    def _get_word_merge_line_info(
        self, display_line: int, source_panel: str
    ) -> tuple[int, str, str, str] | None:
        """Delegate to WordMergeManager."""
        return self._word_merge_manager.get_word_merge_line_info(display_line, source_panel)

    def _configure_word_merge_dialog(
        self,
        dialog,
        ours_content,
        theirs_content,
        ours_label,
        theirs_label,
        file_path,
        real_line,
        delimiter,
    ) -> None:
        """Delegate to WordMergeManager."""
        self._word_merge_manager.configure_word_merge_dialog(
            dialog,
            ours_content,
            theirs_content,
            ours_label,
            theirs_label,
            file_path,
            real_line,
            delimiter,
        )

    def _open_word_level_merge(self, display_line: int, source_panel: str = "result"):
        """Delegate to WordMergeManager."""
        self._word_merge_manager.open_word_level_merge(display_line, source_panel)

    def _apply_word_merge_result(self, real_line: int, merged_line: str):
        """Delegate to WordMergeManager."""
        self._word_merge_manager.apply_word_merge_result(real_line, merged_line)

    def _format_delimiter_for_display(self, delimiter: str) -> str:
        """Delegate to WordMergeManager."""
        return self._word_merge_manager.format_delimiter_for_display(delimiter)

    # ==================== Diff Block Finder Methods (delegated) ====================

    def _find_diff_block_at_line(self, display_line: int) -> DiffBlock | None:
        """Delegate to DiffBlockFinder."""
        return self._diff_block_finder.find_diff_block_at_line(display_line)

    def _find_contiguous_added_block(self, display_line: int) -> tuple[int, int]:
        """Delegate to DiffBlockFinder."""
        return self._diff_block_finder.find_contiguous_added_block(display_line)

    def _find_restorable_diff_block_at_line(
        self, display_line: int, source: str = "left"
    ) -> DiffBlock | None:
        """Delegate to DiffBlockFinder."""
        return self._diff_block_finder.find_restorable_diff_block_at_line(display_line, source)

    def _get_original_content_for_line(self, source: str, display_line: int) -> str | None:
        """Delegate to DiffBlockFinder."""
        return self._diff_block_finder.get_original_content_for_line(source, display_line)

    def _get_original_block_content(self, source: str, start: int, end: int) -> list[str]:
        """Delegate to DiffBlockFinder."""
        return self._diff_block_finder.get_original_block_content(source, start, end)

    def _get_block_content_by_real_lines(
        self, source: str, real_start: int, real_end: int
    ) -> list[str]:
        """Delegate to DiffBlockFinder."""
        return self._diff_block_finder.get_block_content_by_real_lines(source, real_start, real_end)

    def _delete_block_in_result(self, display_start: int, display_end: int):
        """Delegate to BlockRestoreManager."""
        self._block_restore_manager.delete_block_in_result(display_start, display_end)

    def _restore_block_from_real(
        self,
        source: str,
        display_start: int,
        display_end: int,
        source_start: int,
        source_end: int,
    ):
        """Delegate to BlockRestoreManager."""
        self._block_restore_manager.restore_block_from_real(
            source, display_start, display_end, source_start, source_end
        )

    def _restore_line_from(self, source: str, display_line: int):
        """Delegate to BlockRestoreManager."""
        self._block_restore_manager.restore_line_from(source, display_line)

    def _restore_block_from(self, source: str, start: int, end: int):
        """Delegate to BlockRestoreManager."""
        self._block_restore_manager.restore_block_from(source, start, end)

    def _find_insert_position(self, display_line: int, phantom_rows: set, line_map: dict) -> int:
        """Delegate to BlockRestoreManager."""
        return self._block_restore_manager.find_insert_position(
            display_line, phantom_rows, line_map
        )

    def _setup_keyboard_shortcuts(self) -> None:
        """Setup keyboard shortcuts - delegated to keyboard_shortcuts module."""
        setup_keyboard_shortcuts(self)

    # =========================================================================
    # Search/Find Functionality (Phase 6.4) - Delegated to SearchManager
    # =========================================================================

    def _toggle_search_bar(self) -> None:
        """Toggle the search bar visibility - delegated to SearchManager."""
        self._search_manager.toggle_search_bar()

    def _show_search_bar(self) -> None:
        """Show the search bar and focus the input - delegated to SearchManager."""
        self._search_manager.show_search_bar()

    def _hide_search_bar(self) -> None:
        """Hide the search bar and clear highlights - delegated to SearchManager."""
        self._search_manager.hide_search_bar()

    def _find_next(self) -> None:
        """Find the next match - delegated to SearchManager."""
        self._search_manager.find_next()

    def _find_prev(self) -> None:
        """Find the previous match - delegated to SearchManager."""
        self._search_manager.find_prev()

    # =========================================================================
    # Multi-File Support
    # =========================================================================

    # ==================== Multi-File Manager Methods (delegated) ====================

    def _create_file_sidebar(self):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.create_file_sidebar()

    def load_conflict_files(self, files: list[tuple[str, str, str, str]]):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.load_conflict_files(files)

    def _on_file_list_selection_changed(self, row: int):
        """Delegate to MultiFileManager."""
        self._multi_file_manager._on_file_list_selection_changed(row)

    def _save_current_file_resolution(self):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.save_current_file_resolution()

    def _mark_file_resolved(self, index: int):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.mark_file_resolved(index)

    def _update_file_progress(self):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.update_file_progress()

    def _update_file_navigation_buttons(self):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.update_file_navigation_buttons()

    def _next_file(self):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.next_file()

    def _prev_file(self):
        """Delegate to MultiFileManager."""
        self._multi_file_manager.prev_file()

    def get_all_resolutions(self) -> dict:
        """Delegate to MultiFileManager."""
        return self._multi_file_manager.get_all_resolutions()

    def are_all_files_resolved(self) -> bool:
        """Delegate to MultiFileManager."""
        return self._multi_file_manager.are_all_files_resolved()

    # ==================== Conflict Navigator Methods (delegated) ====================

    def _navigate_to_conflict(self, index: int):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.navigate_to_conflict(index)

    def _next_conflict(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.next_conflict()

    def _prev_conflict(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.prev_conflict()

    def _first_conflict(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.first_conflict()

    def _last_conflict(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.last_conflict()

    def _advance_to_next_diff_block(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.advance_to_next_diff_block()

    def _goto_line(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.goto_line()

    def _next_diff_hunk(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.next_diff_hunk()

    def _prev_diff_hunk(self):
        """Delegate to ConflictNavigator."""
        self._conflict_navigator.prev_diff_hunk()

    # ==================== Conflict Resolution Methods (delegated) ====================

    def _accept_left_for_current_conflict(self):
        """Delegate to ConflictResolutionManager."""
        self._conflict_resolution_manager.accept_left_for_current_conflict()

    def _accept_right_for_current_conflict(self):
        """Delegate to ConflictResolutionManager."""
        self._conflict_resolution_manager.accept_right_for_current_conflict()

    def _accept_both_for_current_conflict(self):
        """Delegate to ConflictResolutionManager."""
        self._conflict_resolution_manager.accept_both_for_current_conflict()

    def _focus_next_panel(self):
        """
        Cycle focus to the next editor panel.

        Focus order: Left -> Middle -> Right -> Left
        """
        current = self.focusWidget()
        panels = [self.left_panel.editor, self.middle_panel.editor, self.right_panel.editor]

        # Find which panel has focus
        try:
            current_idx = panels.index(current)
            next_idx = (current_idx + 1) % len(panels)
        except ValueError:
            # No panel has focus, start with middle (result)
            next_idx = 1

        panels[next_idx].setFocus()

    def _focus_prev_panel(self):
        """
        Cycle focus to the previous editor panel.

        Focus order: Right -> Middle -> Left -> Right
        """
        current = self.focusWidget()
        panels = [self.left_panel.editor, self.middle_panel.editor, self.right_panel.editor]

        # Find which panel has focus
        try:
            current_idx = panels.index(current)
            prev_idx = (current_idx - 1) % len(panels)
        except ValueError:
            # No panel has focus, start with middle (result)
            prev_idx = 1

        panels[prev_idx].setFocus()

    def _find_block_at_cursor_for_panel(self, source: str, result_line: int) -> DiffBlock | None:
        """
        Find the diff block in the source panel that corresponds to the given result line.

        The panel's _diff_blocks store:
        - other_start/other_end: line range in the result (middle panel)
        - this_start/this_end: line range in the source panel (left/right)

        Args:
            source: 'left' for incoming panel, 'right' for current panel
            result_line: Line number in the result panel

        Returns:
            The DiffBlock from the source panel that corresponds to this result line
        """
        if source == "left":
            panel = self.left_panel
        else:
            panel = self.right_panel

        # Find the diff block whose "other" range (result lines) contains the cursor
        for block in panel._diff_blocks:
            if block.other_start <= result_line < block.other_end:
                return block

        return None

    def _update_conflict_label(self):
        """Update the conflict/change counter label and navigation buttons."""
        # Use diff blocks from left panel for navigation count
        diff_blocks = self._get_navigation_diff_blocks()

        if not diff_blocks:
            self.conflict_label.setText(self.tr("No changes"))
            self.prev_conflict_btn.setEnabled(False)
            self.next_conflict_btn.setEnabled(False)
            self.accept_left_btn.setEnabled(False)
            self.accept_both_btn.setEnabled(False)
            self.accept_right_btn.setEnabled(False)
        else:
            current = self._current_diff_block_index + 1
            total = len(diff_blocks)
            self.conflict_label.setText(
                self.tr("Change {current} of {total}").format(current=current, total=total)
            )
            self.prev_conflict_btn.setEnabled(True)
            self.next_conflict_btn.setEnabled(True)
            # Accept buttons depend on cursor position within a diff block
            self._update_accept_button_states()

    def _on_cursor_position_changed(self, line: int, index: int) -> None:
        """Update accept button states when cursor moves in any editor."""
        self._update_accept_button_states()

    def get_active_cursor_line(self) -> int:
        """Get cursor line from the focused editor, falling back to middle panel."""
        focused = QApplication.focusWidget()
        if focused == self.left_panel.editor:
            return self.left_panel.editor.getCursorPosition()[0]
        elif focused == self.right_panel.editor:
            return self.right_panel.editor.getCursorPosition()[0]
        else:
            return self.middle_panel.editor.getCursorPosition()[0]

    def _update_accept_button_states(self) -> None:
        """Enable/disable accept buttons based on current cursor position."""
        if not self._cached_navigation_blocks:
            self.accept_left_btn.setEnabled(False)
            self.accept_both_btn.setEnabled(False)
            self.accept_right_btn.setEnabled(False)
            return

        if not hasattr(self, "_result_view") or self._result_view is None:
            return

        line = self.get_active_cursor_line()

        # Check if cursor is on a diff block in the result view
        diff_type_map = self._result_view.get_diff_type_map()
        diff_type = diff_type_map.get(line)
        is_on_block = diff_type in ("changed", "added", "phantom")

        self.accept_left_btn.setEnabled(is_on_block)
        self.accept_both_btn.setEnabled(is_on_block)
        self.accept_right_btn.setEnabled(is_on_block)

    def _get_navigation_diff_blocks(self) -> list:
        """
        Get cached diff blocks for navigation.

        Returns the cached list to ensure stable navigation even after changes.
        """
        return self._cached_navigation_blocks

    def _cache_navigation_diff_blocks(self) -> None:
        """
        Cache all diff blocks for navigation from all three views.

        Combines diff information from incoming, result, and current views
        to capture ALL changes that need user attention.

        Important: Different diff types (added, deleted, changed) are NOT merged
        into the same block, even if they are contiguous. This allows users to
        navigate to each distinct change separately.
        """
        self._cached_navigation_blocks = []

        # Collect diff line positions WITH their diff types
        # Key: line number, Value: diff type (we take the "most significant" type)
        diff_line_types: dict[int, str] = {}

        def merge_diff_type(line: int, new_type: str) -> None:
            """Merge diff types - prioritize: changed > deleted > added."""
            priority = {"changed": 3, "deleted": 2, "added": 1}
            existing = diff_line_types.get(line)
            if existing is None or priority.get(new_type, 0) > priority.get(existing, 0):
                diff_line_types[line] = new_type

        _log.info("_cache_navigation_diff_blocks: analyzing views")

        # Get diff lines from incoming view (left panel perspective)
        if hasattr(self, "_incoming_view") and self._incoming_view is not None:
            diff_type_map = self._incoming_view.get_diff_type_map()
            for line, diff_type in diff_type_map.items():
                if diff_type in ("added", "deleted", "changed"):
                    merge_diff_type(line, diff_type)

        # Get diff lines from result view (middle panel perspective)
        if hasattr(self, "_result_view") and self._result_view is not None:
            diff_type_map = self._result_view.get_diff_type_map()
            for line, diff_type in diff_type_map.items():
                if diff_type in ("added", "deleted", "changed"):
                    merge_diff_type(line, diff_type)

        # Get diff lines from current view (right panel perspective)
        if hasattr(self, "_current_view") and self._current_view is not None:
            diff_type_map = self._current_view.get_diff_type_map()
            for line, diff_type in diff_type_map.items():
                if diff_type in ("added", "deleted", "changed"):
                    merge_diff_type(line, diff_type)

        _log.info(f"_cache_navigation_diff_blocks: found {len(diff_line_types)} diff lines")

        if not diff_line_types:
            return

        # Build blocks - only merge contiguous lines with the SAME diff type
        sorted_lines = sorted(diff_line_types.keys())
        blocks = []
        current_block_start = sorted_lines[0]
        current_block_end = sorted_lines[0] + 1
        current_block_type = diff_line_types[sorted_lines[0]]

        for line in sorted_lines[1:]:
            line_type = diff_line_types[line]
            # Only extend block if contiguous AND same diff type
            if line == current_block_end and line_type == current_block_type:
                current_block_end = line + 1
            else:
                # Save current block and start new one
                blocks.append(
                    DiffBlock(
                        tag=current_block_type,
                        other_start=current_block_start,
                        other_end=current_block_end,
                        this_start=current_block_start,
                        this_end=current_block_end,
                    )
                )
                current_block_start = line
                current_block_end = line + 1
                current_block_type = line_type

        # Don't forget the last block
        blocks.append(
            DiffBlock(
                tag=current_block_type,
                other_start=current_block_start,
                other_end=current_block_end,
                this_start=current_block_start,
                this_end=current_block_end,
            )
        )

        _log.info(f"_cache_navigation_diff_blocks: created {len(blocks)} navigation blocks")
        for i, block in enumerate(blocks):
            _log.debug(f"  Block {i}: {block.tag} lines {block.other_start}-{block.other_end}")

        self._cached_navigation_blocks = blocks

    # =========================================================================
    # Smart Suggestions
    # =========================================================================

    def _analyze_current_conflict(self):
        """Analyze the current conflict and show suggestion if applicable."""
        if not self._conflict_regions or self._current_conflict_index < 0:
            self._hide_suggestion_banner()
            return

        region = self._conflict_regions[self._current_conflict_index]

        # Create ConflictRegionData for analyzer
        region_data = ConflictRegionData(
            current_lines=region.current_lines, incoming_lines=region.incoming_lines
        )

        # Get file extension for language-specific analysis
        file_ext = ""
        if hasattr(self, "_file_path") and self._file_path:
            file_ext = os.path.splitext(self._file_path)[1].lower()

        # Analyze the conflict
        suggestion = self._conflict_analyzer.analyze_conflict(
            region_data, conflict_index=self._current_conflict_index, file_extension=file_ext
        )

        if suggestion:
            self._current_suggestion = suggestion
            self._show_suggestion_banner(suggestion)
        else:
            self._current_suggestion = None
            self._hide_suggestion_banner()

    def _create_suggestion_banner(self):
        """Create the suggestion banner widget (lazy initialization)."""
        self.suggestion_banner = QFrame()
        self.suggestion_banner.setObjectName("suggestionBanner")

        # Style based on theme
        if is_dark_theme():
            self.suggestion_banner.setStyleSheet("""
                QFrame#suggestionBanner {
                    background-color: #3D3D00;
                    border: 1px solid #5A5A00;
                    border-radius: 4px;
                    padding: 4px;
                    margin: 2px;
                }
                QLabel { color: #E0E0E0; }
            """)
        else:
            self.suggestion_banner.setStyleSheet("""
                QFrame#suggestionBanner {
                    background-color: #FFF3CD;
                    border: 1px solid #FFECB5;
                    border-radius: 4px;
                    padding: 4px;
                    margin: 2px;
                }
            """)

        layout = QHBoxLayout(self.suggestion_banner)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # Icon/indicator
        self.suggestion_icon = QLabel("💡")
        layout.addWidget(self.suggestion_icon)

        # Description
        self.suggestion_label = QLabel()
        self.suggestion_label.setWordWrap(False)
        layout.addWidget(self.suggestion_label, 1)

        # Confidence indicator
        self.confidence_label = QLabel()
        self.confidence_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(self.confidence_label)

        # Accept button
        self.accept_suggestion_btn = QPushButton(self.tr("Accept"))
        self.accept_suggestion_btn.setToolTip(
            self.tr("Apply this suggestion to resolve the conflict")
        )
        self.accept_suggestion_btn.clicked.connect(self._apply_current_suggestion)
        layout.addWidget(self.accept_suggestion_btn)

        # Dismiss button
        self.dismiss_suggestion_btn = QPushButton(self.tr("Dismiss"))
        self.dismiss_suggestion_btn.setToolTip(self.tr("Hide this suggestion"))
        self.dismiss_suggestion_btn.clicked.connect(self._hide_suggestion_banner)
        layout.addWidget(self.dismiss_suggestion_btn)

        # Insert banner into layout (after toolbar)
        main_layout = self.layout()
        if main_layout:
            main_layout.insertWidget(1, self.suggestion_banner)

        self.suggestion_banner.hide()

    def _show_suggestion_banner(self, suggestion: ConflictSuggestion):
        """Show the suggestion banner with the given suggestion."""
        if self.suggestion_banner is None:
            self._create_suggestion_banner()

        # Update content
        self.suggestion_label.setText(suggestion.description)

        # Show confidence as percentage
        confidence_pct = int(suggestion.confidence * 100)
        self.confidence_label.setText(
            self.tr("({percent}% confident)").format(percent=confidence_pct)
        )

        # Update icon based on type
        icons = {
            SuggestionType.IDENTICAL: "🔄",
            SuggestionType.WHITESPACE: "📝",
            SuggestionType.IMPORTS: "📦",
            SuggestionType.COMMENT_ONLY: "💬",
            SuggestionType.EMPTY_SIDE: "🗑️",
        }
        self.suggestion_icon.setText(icons.get(suggestion.suggestion_type, "💡"))

        self.suggestion_banner.show()

    def _hide_suggestion_banner(self):
        """Hide the suggestion banner."""
        if self.suggestion_banner:
            self.suggestion_banner.hide()
        self._current_suggestion = None

    def _apply_current_suggestion(self):
        """Apply the current smart suggestion."""
        if not self._current_suggestion:
            return

        suggestion = self._current_suggestion
        region = self._conflict_regions[suggestion.conflict_index]

        # Get current result text
        old_text = self.middle_panel.get_text()
        lines = old_text.splitlines()

        # Replace the conflict region with the suggested resolution
        # The conflict region has start_line and end_line in the cleaned version
        new_lines = (
            lines[: region.start_line]
            + suggestion.suggested_resolution.splitlines()
            + lines[region.end_line + 1 :]
        )
        new_text = "\n".join(new_lines)

        # Push to undo stack
        self._push_undo(old_text, new_text, f"Smart suggestion: {suggestion.suggestion_type.value}")

        # Apply change
        self.middle_panel.set_text(new_text)

        # Refresh highlighting
        self._refresh_highlighting()

        # Hide banner
        self._hide_suggestion_banner()

        # Navigate to next conflict if available
        if self._current_conflict_index < len(self._conflict_regions) - 1:
            self._navigate_to_conflict(self._current_conflict_index + 1)

    def _update_minimap(self):
        """Update the minimap with current document state."""
        total_lines = len(self.middle_panel.get_text().splitlines())

        # Get diff blocks from the left panel (shows differences from result)
        diff_blocks = self.left_panel._diff_blocks

        self.minimap.set_document_info(
            total_lines=total_lines,
            conflict_regions=self._conflict_regions,
            diff_blocks=diff_blocks,
        )

        # Update viewport indicator
        self._update_minimap_viewport()

    def _update_minimap_viewport(self):
        """Update the minimap viewport indicator based on current scroll position."""
        first_visible = self.middle_panel.editor.firstVisibleLine()
        # Estimate visible lines based on editor height
        line_height = self.middle_panel.editor.textHeight(0)
        if line_height > 0:
            visible_lines = self.middle_panel.editor.height() // line_height
        else:
            visible_lines = 30  # Fallback estimate
        self.minimap.set_viewport(first_visible, visible_lines)

    def _on_minimap_clicked(self, line: int):
        """Handle click on the minimap to navigate to a line."""
        # Scroll all panels to the clicked line
        self.left_panel.set_scroll_value(line)
        self.middle_panel.set_scroll_value(line)
        self.right_panel.set_scroll_value(line)

        # Place cursor at the clicked line
        self.middle_panel.editor.setCursorPosition(line, 0)
        self.middle_panel.editor.setFocus()

    def _update_undo_redo_buttons(self):
        """Update the enabled state of undo/redo buttons."""
        self.undo_btn.setEnabled(self._undo_stack.can_undo())
        self.redo_btn.setEnabled(self._undo_stack.can_redo())

    def _get_color_legend_tooltip(self) -> str:
        """Generate the color legend tooltip HTML."""
        return (
            "<html><head><style>"
            "table { border-collapse: collapse; } td { padding: 4px 8px; }"
            "</style></head><body>"
            '<h3 style="margin: 0 0 8px 0;">' + self.tr("Color Legend") + "</h3><table>"
            '<tr><td style="background: #ffffb4; border: 1px solid #888;">&nbsp;&nbsp;&nbsp;&nbsp;</td>'
            "<td><b>" + self.tr("Yellow (Changed)") + "</b></td>"
            "<td>" + self.tr("Line was modified") + "</td></tr>"
            '<tr><td style="background: #c8ffc8; border: 1px solid #888;">&nbsp;&nbsp;&nbsp;&nbsp;</td>'
            "<td><b>" + self.tr("Green (Added)") + "</b></td>"
            "<td>" + self.tr("Line only exists here") + "</td></tr>"
            '<tr><td style="background: #ffc8c8; border: 1px solid #888;">&nbsp;&nbsp;&nbsp;&nbsp;</td>'
            "<td><b>" + self.tr("Red (Deleted)") + "</b></td>"
            "<td>" + self.tr("Line was deleted") + "</td></tr>"
            '<tr><td style="background: #e8e8e8; border: 1px solid #888;">&nbsp;&nbsp;&nbsp;&nbsp;</td>'
            "<td><b>" + self.tr("Gray (Phantom)") + "</b></td>"
            "<td>" + self.tr("Line is missing here (placeholder)") + "</td></tr>"
            "</table>"
            '<p style="margin: 8px 0 0 0; font-size: 10px; color: #666;">'
            "<b>"
            + self.tr("Panels:")
            + "</b> "
            + self.tr("Left = Incoming | Center = Result | Right = Current")
            + "</p></body></html>"
        )

    def _show_color_legend(self):
        """Show the color legend in a message box."""
        from PyQt6.QtWidgets import QMessageBox

        msg = QMessageBox(self)
        msg.setWindowTitle(self.tr("Color Legend"))
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setText(
            "<h3>" + self.tr("Color Legend") + "</h3>"
            '<table style="border-collapse: collapse;">'
            "<tr>"
            '    <td style="background: #ffffb4; border: 1px solid #888; width: 30px;">&nbsp;</td>'
            '    <td style="padding: 4px 8px;"><b>'
            + self.tr("Yellow (Changed)")
            + "</b> - "
            + self.tr("Line was modified")
            + "</td></tr><tr>"
            '    <td style="background: #c8ffc8; border: 1px solid #888;">&nbsp;</td>'
            '    <td style="padding: 4px 8px;"><b>'
            + self.tr("Green (Added)")
            + "</b> - "
            + self.tr("Line only exists here")
            + "</td></tr><tr>"
            '    <td style="background: #ffc8c8; border: 1px solid #888;">&nbsp;</td>'
            '    <td style="padding: 4px 8px;"><b>'
            + self.tr("Red (Deleted)")
            + "</b> - "
            + self.tr("Line was deleted")
            + "</td></tr><tr>"
            '    <td style="background: #e8e8e8; border: 1px solid #888;">&nbsp;</td>'
            '    <td style="padding: 4px 8px;"><b>'
            + self.tr("Gray (Phantom)")
            + "</b> - "
            + self.tr("Line is missing here (placeholder)")
            + "</td></tr></table>"
            '<p style="margin-top: 12px;">'
            "<b>"
            + self.tr("Panels:")
            + "</b><br>"
            + self.tr("Left = Incoming (their changes)")
            + "<br>"
            + self.tr("Center = Result")
            + "<br>"
            + self.tr("Right = Current (your version)")
            + "</p>"
        )
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

    def _push_undo(self, old_text: str, new_text: str, description: str):
        """Push an edit operation onto the undo stack."""
        if old_text != new_text:  # Only push if there's an actual change
            self._undo_stack.push(EditCommand(old_text, new_text, description))
            self._update_undo_redo_buttons()

    def _track_line_origins(self, start_line: int, line_count: int, origin: str):
        """Delegate to LineOriginManager."""
        self._line_origin_manager.track_line_origins(start_line, line_count, origin)

    def _apply_origin_markers(self):
        """Delegate to LineOriginManager."""
        self._line_origin_manager.apply_origin_markers()

    def clear_line_origins(self):
        """Delegate to LineOriginManager."""
        self._line_origin_manager.clear_line_origins()

    def get_line_origin(self, line: int) -> str | None:
        """Delegate to LineOriginManager."""
        return self._line_origin_manager.get_line_origin(line)

    def get_line_origins(self) -> dict[int, str]:
        """Delegate to LineOriginManager."""
        return self._line_origin_manager.get_line_origins()

    def _get_line_origin_tooltip(self, display_line: int) -> str | None:
        """Delegate to LineOriginManager."""
        return self._line_origin_manager.get_line_origin_tooltip(display_line)

    def _undo(self):
        """Undo the last edit operation."""
        cmd = self._undo_stack.undo()
        if cmd:
            _log.info("_undo() called")
            _log.debug(f"  old_text preview: {cmd.old_text[:100]!r}...")
            _log.debug(f"  description: {cmd.description}")

            # Restore the old text without pushing to undo stack
            scroll_pos = self.middle_panel.editor.firstVisibleLine()

            # CRITICAL: For aligned views, we must set pending_result_lines
            # so that _realign_views() uses the correct text, NOT the display text
            if hasattr(self, "_incoming_view") and self._incoming_view is not None:
                # Store the restored text as pending result lines
                self._pending_result_lines = cmd.old_text.splitlines()
                _log.debug(f"  Set pending_result_lines: {len(self._pending_result_lines)} lines")
                self._refresh_highlighting()
            else:
                # Legacy mode: set_text directly
                self.middle_panel.set_text(cmd.old_text)
                self._refresh_highlighting()

            self.middle_panel.editor.setFirstVisibleLine(scroll_pos)
            self._update_undo_redo_buttons()
            _log.info("_undo() completed")

    def _redo(self):
        """Redo the last undone operation."""
        cmd = self._undo_stack.redo()
        if cmd:
            _log.info("_redo() called")
            _log.debug(f"  new_text preview: {cmd.new_text[:100]!r}...")
            _log.debug(f"  description: {cmd.description}")

            # Apply the new text without pushing to undo stack
            scroll_pos = self.middle_panel.editor.firstVisibleLine()

            # CRITICAL: For aligned views, we must set pending_result_lines
            # so that _realign_views() uses the correct text, NOT the display text
            if hasattr(self, "_incoming_view") and self._incoming_view is not None:
                # Store the new text as pending result lines
                self._pending_result_lines = cmd.new_text.splitlines()
                _log.debug(f"  Set pending_result_lines: {len(self._pending_result_lines)} lines")
                self._refresh_highlighting()
            else:
                # Legacy mode: set_text directly
                self.middle_panel.set_text(cmd.new_text)
                self._refresh_highlighting()

            self.middle_panel.editor.setFirstVisibleLine(scroll_pos)
            self._update_undo_redo_buttons()
            _log.info("_redo() completed")

    def _apply_line_from_panel(self, source: str, line: int, text: str):
        """Delegate to ApplyHandler."""
        self._apply_handler.apply_line_from_panel(source, line, text)

    def _apply_block_from_panel(self, source: str, start: int, end: int, text: str):
        """Delegate to ApplyHandler."""
        self._apply_handler.apply_block_from_panel(source, start, end, text)

    def _on_content_dropped(self, text: str, target_line: int):
        """Delegate to ApplyHandler."""
        self._apply_handler.on_content_dropped(text, target_line)

    def _find_corresponding_line(self, source: str, display_line: int) -> int | None:
        """Delegate to ApplyHandler."""
        return self._apply_handler.find_corresponding_line(source, display_line)

    def _find_corresponding_block(
        self, source: str, start: int, end: int
    ) -> tuple[int | None, int | None]:
        """Delegate to ApplyHandler."""
        return self._apply_handler.find_corresponding_block(source, start, end)

    def _update_result_display(self, result_lines: list[str]) -> None:
        """Delegate to ApplyHandler."""
        self._apply_handler.update_result_display(result_lines)

    def _refresh_highlighting(self):
        """Refresh diff highlighting after changes to the result panel."""
        # Save scroll positions
        left_scroll = self.left_panel.editor.firstVisibleLine()
        middle_scroll = self.middle_panel.editor.firstVisibleLine()
        right_scroll = self.right_panel.editor.firstVisibleLine()

        # Check if we're using aligned views (for conflict files)
        if hasattr(self, "_incoming_view") and self._incoming_view is not None:
            # Re-create aligned views with new result content
            self._realign_views()
        else:
            # Legacy mode: use simple highlight_differences
            result_text = self.middle_panel.get_text()
            result_lines = result_text.splitlines()

            # Re-highlight all panels (pass show_word_diff setting)
            show_word_diff = self._show_word_diff
            self.left_panel.highlight_differences(
                result_lines, is_incoming=True, show_word_diff=show_word_diff
            )
            self.right_panel.highlight_differences(
                result_lines, is_incoming=False, show_word_diff=show_word_diff
            )
            self.middle_panel.highlight_differences(
                self._incoming_lines, is_incoming=False, show_word_diff=show_word_diff
            )

            # Update the diff mappings
            self._update_diff_mappings()

            # Update the minimap
            self._update_minimap()

        # Restore scroll positions
        self.left_panel.editor.setFirstVisibleLine(left_scroll)
        self.middle_panel.editor.setFirstVisibleLine(middle_scroll)
        self.right_panel.editor.setFirstVisibleLine(right_scroll)

    def _realign_views(self):
        """Delegate to ViewAlignmentManager."""
        self._view_alignment_manager.realign_views()

    def _extract_lines_from_view(
        self,
        display_start: int,
        display_end: int,
        phantom_rows: set[int],
        line_map: dict[int, int],
        source_lines: list[str],
    ) -> list[str]:
        """Delegate to ViewAlignmentManager."""
        return self._view_alignment_manager.extract_lines_from_view(
            display_start, display_end, phantom_rows, line_map, source_lines
        )

    def _get_real_result_lines(self) -> list[str]:
        """Delegate to ViewAlignmentManager."""
        return self._view_alignment_manager.get_real_result_lines()

    def _update_diff_mappings(self):
        """Delegate to ViewAlignmentManager."""
        self._view_alignment_manager.update_diff_mappings()

    def _update_diff_mappings_aligned(self, result_lines: list[str]):
        """Delegate to ViewAlignmentManager."""
        self._view_alignment_manager.update_diff_mappings_aligned(result_lines)

    def _compute_original_diff_mappings(self):
        """Delegate to ViewAlignmentManager."""
        self._view_alignment_manager.compute_original_diff_mappings()

    def set_branch_names(self, incoming: str, current: str):
        """Set the branch names for left and right panels."""
        self.left_panel.set_title(self.tr("Incoming ({branch})").format(branch=incoming))
        self.right_panel.set_title(self.tr("Current ({branch})").format(branch=current))

    def set_file_path(self, file_path: str):
        """
        Set the file path for syntax highlighting.

        Args:
            file_path: Path to the file being edited
        """
        self._file_path = file_path
        # Apply syntax highlighting to all panels
        self.left_panel.set_lexer_for_file(file_path)
        self.middle_panel.set_lexer_for_file(file_path)
        self.right_panel.set_lexer_for_file(file_path)

    def _init_merge_state(
        self,
        incoming_lines: list[str],
        current_lines: list[str],
        base_content: str,
        conflict_regions: list | None = None,
        file_path: str = "",
        incoming_label: str = "",
        current_label: str = "",
    ) -> None:
        """
        Initialize common merge state for both conflict files and direct file merges.

        Args:
            incoming_lines: Lines from the incoming (left) version
            current_lines: Lines from the current (right) version
            base_content: Content of the base version (empty string if none)
            conflict_regions: List of ConflictRegion objects (None for direct merges)
            file_path: Path to the file for syntax highlighting
            incoming_label: Label for the incoming panel
            current_label: Label for the current panel
        """
        # Store original lines for diff mapping
        self._incoming_lines = incoming_lines
        self._current_lines = current_lines

        # Store conflict regions for navigation
        self._conflict_regions = conflict_regions if conflict_regions else []
        self._current_conflict_index = 0 if conflict_regions else -1
        self._current_diff_block_index = 0

        # Store base content for 4-way merge view
        self._base_content = base_content
        self.show_base_action.setEnabled(bool(base_content))
        if not base_content and self._show_base_panel:
            self._toggle_base_panel(False)
            self.show_base_action.setChecked(False)

        # Store file path and apply syntax highlighting
        self._file_path = file_path
        if file_path:
            self.set_file_path(file_path)

        # Store labels for later use
        self._pending_incoming_label = incoming_label
        self._pending_current_label = current_label

    def _start_diff_loading(self, result_initial_lines: list[str]) -> None:
        """
        Start the diff calculation and loading process (async or sync).

        Args:
            result_initial_lines: Initial lines for the result panel
        """
        _log.info("  Starting diff calculation:")
        _log.info(f"    incoming_lines: {len(self._incoming_lines)}")
        _log.info(f"    current_lines: {len(self._current_lines)}")
        _log.info(f"    result_initial_lines: {len(result_initial_lines)}")
        _log.info(f"    diff_algorithm: {self._diff_algorithm}")

        # Check if we should use async loading (for large files)
        if self._async_loader.should_load_async(
            self._incoming_lines, result_initial_lines, self._current_lines
        ):
            _log.info("  Using ASYNC loading (large file)")
            self._async_loader.load_async(
                self._incoming_lines,
                result_initial_lines,
                self._current_lines,
                self._diff_algorithm,
            )
        else:
            _log.info("  Using SYNC loading (small file)")
            result = self._async_loader.load_sync(
                self._incoming_lines,
                result_initial_lines,
                self._current_lines,
                self._diff_algorithm,
            )
            _log.info("  Sync load completed, calling _apply_diff_result()")
            self._apply_diff_result(result)

    def load_conflict_file(
        self, content: str, incoming_name: str = "", file_path: str = "", base_content: str = ""
    ):
        """
        Load a file with conflict markers.

        Parses the content and shows:
        - Left panel: Incoming version (clean, no markers)
        - Middle panel: Current version as starting point for editing
        - Right panel: Current version (clean, no markers)
        - Base panel (optional): Common ancestor version

        Args:
            content: File content with conflict markers
            incoming_name: Name of the incoming branch (optional)
            file_path: Path to the file for syntax highlighting (optional)
            base_content: Content of the common ancestor/base version (optional)
        """
        _log.info("=" * 60)
        _log.info("load_conflict_file() called")
        _log.info(f"  file_path={file_path!r}")
        _log.info(f"  incoming_name={incoming_name!r}")
        _log.info(f"  content length={len(content)} chars")
        _log.info(f"  base_content length={len(base_content)} chars")
        _log.debug(f"  content preview: {content[:200]!r}...")

        (
            current_text,
            incoming_text,
            result_text,
            current_label,
            incoming_label,
            conflict_regions,
        ) = parse_conflict_file(content)

        _log.info("  parse_conflict_file() returned:")
        _log.info(
            f"    current_text: {len(current_text)} chars, {len(current_text.splitlines())} lines"
        )
        _log.info(
            f"    incoming_text: {len(incoming_text)} chars, {len(incoming_text.splitlines())} lines"
        )
        _log.info(f"    result_text: {len(result_text)} chars")
        _log.info(f"    current_label={current_label!r}")
        _log.info(f"    incoming_label={incoming_label!r}")
        _log.info(f"    conflict_regions: {len(conflict_regions)} conflicts")
        for i, cr in enumerate(conflict_regions):
            _log.debug(f"      conflict[{i}]: start_line={cr.start_line}, end_line={cr.end_line}")

        # Initialize common merge state
        self._init_merge_state(
            incoming_lines=incoming_text.splitlines(),
            current_lines=current_text.splitlines(),
            base_content=base_content,
            conflict_regions=conflict_regions,
            file_path=file_path,
            incoming_label=incoming_name if incoming_name else incoming_label,
            current_label=current_label,
        )

        # Start diff loading (result starts as current)
        self._start_diff_loading(current_text.splitlines())

    def load_from_files(
        self,
        left_path: str,
        right_path: str,
        base_path: str | None = None,
    ):
        """
        Load files directly from disk for merging (non-Git files).

        Unlike load_conflict_file(), this method loads plain files without
        git conflict markers and performs a 3-way merge.

        Args:
            left_path: Path to left file (incoming version)
            right_path: Path to right file (current version)
            base_path: Optional path to base file (common ancestor)
        """
        from pathlib import Path

        _log.info("=" * 60)
        _log.info("load_from_files() called")
        _log.info(f"  left_path={left_path!r}")
        _log.info(f"  right_path={right_path!r}")
        _log.info(f"  base_path={base_path!r}")

        # Read files
        left_file = Path(left_path)
        right_file = Path(right_path)

        if not left_file.exists():
            raise FileNotFoundError(f"Left file not found: {left_path}")
        if not right_file.exists():
            raise FileNotFoundError(f"Right file not found: {right_path}")

        incoming_text = left_file.read_text(encoding="utf-8")
        current_text = right_file.read_text(encoding="utf-8")
        base_content = ""

        if base_path:
            base_file = Path(base_path)
            if base_file.exists():
                base_content = base_file.read_text(encoding="utf-8")
            else:
                _log.warning(f"Base file not found, ignoring: {base_path}")

        _log.info(f"  incoming_text: {len(incoming_text)} chars")
        _log.info(f"  current_text: {len(current_text)} chars")
        _log.info(f"  base_content: {len(base_content)} chars")

        # Initialize common merge state
        left_name = Path(left_path).name
        right_name = Path(right_path).name
        self._init_merge_state(
            incoming_lines=incoming_text.splitlines(),
            current_lines=current_text.splitlines(),
            base_content=base_content,
            conflict_regions=None,  # No conflicts for direct file merge
            file_path=left_path,
            incoming_label=f"Left: {left_name}",
            current_label=f"Right: {right_name}",
        )

        # Start diff loading (result starts as current/right file)
        self._start_diff_loading(current_text.splitlines())

    def _apply_aligned_highlighting(self):
        """Apply diff highlighting using aligned views (phantom line aware)."""
        # Apply diff markers from aligned views
        self.left_panel.apply_diff_markers_from_alignment()
        self.right_panel.apply_diff_markers_from_alignment()
        self.middle_panel.apply_diff_markers_from_alignment()

        # Apply word-level diff highlighting if enabled
        if self._show_word_diff:
            self._apply_word_diff_for_aligned_views()

        # Initialize diff mappings (for Accept Left/Right functionality)
        self._update_diff_mappings()

        # Update the minimap
        self._update_minimap()

    def _apply_word_diff_for_aligned_views(self):
        """Delegate to WordDiffHighlighter."""
        self._word_diff_highlighter.apply_word_diff_for_aligned_views()

    def _apply_word_diff_to_line(self, panel, display_row: int, my_line: str, other_line: str):
        """Delegate to WordDiffHighlighter."""
        WordDiffHighlighter.apply_word_diff_to_line(panel.editor, display_row, my_line, other_line)

    # -------------------------------------------------------------------------
    # Async Loading Handlers (Phase 5 Performance)
    # -------------------------------------------------------------------------

    def _on_loading_started(self) -> None:
        """Handle async loading started - show loading overlay."""
        if self._loading_overlay is None:
            self._loading_overlay = LoadingOverlay(self)
        self._loading_overlay.set_progress(0, "Loading file...")
        self._loading_overlay.resize(self.size())
        self._loading_overlay.show()
        self._loading_overlay.raise_()

    def _on_loading_progress(self, progress: int, message: str) -> None:
        """Handle loading progress update."""
        if self._loading_overlay:
            self._loading_overlay.set_progress(progress, message)

    def _on_loading_complete(self, result: AsyncDiffResult) -> None:
        """Handle async loading completion."""
        _log.info(f"Async diff completed in {result.elapsed_ms:.1f}ms")

        # Hide loading overlay
        if self._loading_overlay:
            self._loading_overlay.hide()

        # Apply the result
        self._apply_diff_result(result)

    def _on_loading_error(self, error_msg: str) -> None:
        """Handle async loading error."""
        _log.error(f"Async diff error: {error_msg}")

        # Hide loading overlay
        if self._loading_overlay:
            self._loading_overlay.hide()

        # Show error to user
        QMessageBox.warning(
            self,
            self.tr("Loading Error"),
            self.tr("Failed to load file:\n{error}").format(error=error_msg),
        )

    def _apply_diff_result(self, result: AsyncDiffResult) -> None:
        """
        Apply diff computation result to the editor.

        Args:
            result: AsyncDiffResult from sync or async loading
        """
        _log.info("=" * 60)
        _log.info("_apply_diff_result() called")
        _log.info(f"  result.elapsed_ms={result.elapsed_ms:.1f}")
        _log.info(
            f"  incoming_view: {len(result.incoming_view.lines) if result.incoming_view else 0} lines"
        )
        _log.info(
            f"  result_view: {len(result.result_view.lines) if result.result_view else 0} lines"
        )
        _log.info(
            f"  current_view: {len(result.current_view.lines) if result.current_view else 0} lines"
        )

        # Store aligned views for potential realignment
        self._incoming_view = result.incoming_view
        self._result_view = result.result_view
        self._current_view = result.current_view

        # Store ORIGINAL views for Restore Block functionality
        self._original_incoming_view = result.incoming_view
        self._original_current_view = result.current_view

        _log.debug("Computing original diff mappings")
        # Store ORIGINAL diff mappings for Restore Block functionality
        self._compute_original_diff_mappings()

        _log.debug("Setting aligned content in panels")
        # Set aligned content in all panels
        self.left_panel.set_aligned_content(result.incoming_view)
        _log.debug("  left_panel set (incoming)")
        self.middle_panel.set_aligned_content(result.result_view)
        _log.debug("  middle_panel set (result)")
        self.right_panel.set_aligned_content(result.current_view)
        _log.debug("  right_panel set (current)")

        # Update base panel if visible
        if self._show_base_panel and self.base_panel is not None and self._base_content:
            _log.debug("Setting base panel content")
            self.base_panel.set_text(self._base_content)
            if hasattr(self, "_file_path") and self._file_path:
                self.base_panel.set_lexer_for_file(self._file_path)

        # Use stored labels
        incoming_label = getattr(self, "_pending_incoming_label", "Incoming")
        current_label = getattr(self, "_pending_current_label", "Current")
        _log.info(f"  Branch labels: incoming={incoming_label!r}, current={current_label!r}")
        self.set_branch_names(incoming_label, current_label)

        _log.debug("Applying aligned highlighting")
        # Apply diff highlighting using aligned views
        self._apply_aligned_highlighting()

        # Cache navigation diff blocks for stable navigation
        _log.debug("Caching navigation diff blocks")
        self._cache_navigation_diff_blocks()

        # Update conflict navigation UI
        _log.debug("Updating conflict label")
        self._update_conflict_label()

        # Navigate to first diff block if any
        diff_blocks = self._get_navigation_diff_blocks()
        if diff_blocks:
            _log.info(f"  Navigating to first diff block (of {len(diff_blocks)})")
            self._navigate_to_conflict(0)
        else:
            _log.info("  No diff blocks to navigate to")

        _log.info(
            f"_apply_diff_result() completed: {len(result.incoming_view.lines)} aligned lines"
        )

    def _apply_diff_highlighting(self):
        """Apply diff highlighting to show differences between versions (legacy mode)."""
        result_lines = self.middle_panel.get_text().splitlines()

        # Get show_word_diff setting
        show_word_diff = self._show_word_diff

        # Left panel (Incoming): highlight differences from result
        self.left_panel.highlight_differences(
            result_lines, is_incoming=True, show_word_diff=show_word_diff
        )

        # Right panel (Current): highlight differences from result
        self.right_panel.highlight_differences(
            result_lines, is_incoming=False, show_word_diff=show_word_diff
        )

        # Base panel: highlight differences from result (if visible)
        if self._show_base_panel and self.base_panel is not None:
            self.base_panel.highlight_differences(
                result_lines, is_incoming=False, show_word_diff=show_word_diff
            )

        # Middle panel (Result): highlight differences from incoming
        self.middle_panel.highlight_differences(
            self._incoming_lines, is_incoming=False, show_word_diff=show_word_diff
        )

        # Initialize diff mappings
        self._update_diff_mappings()

        # Update the minimap
        self._update_minimap()

    def get_result_text(self) -> str:
        """Get the merged result from the middle panel (without phantom lines)."""
        if hasattr(self, "_result_view") and self._result_view is not None:
            # Filter out phantom lines from the result
            result_lines = []
            display_lines = self.middle_panel.get_text().splitlines()
            for i, line in enumerate(display_lines):
                aligned_line = (
                    self._result_view.lines[i] if i < len(self._result_view.lines) else None
                )
                if aligned_line is None or not aligned_line.is_phantom:
                    result_lines.append(line)
            return "\n".join(result_lines)
        return self.middle_panel.get_text()

    def should_stage_after_save(self) -> bool:
        """Check if the file should be staged after saving."""
        return self.stage_after_save_cb.isChecked()

    def _validate_before_save(self) -> bool:
        """
        Check if the result still contains conflict markers.

        Returns:
            True if it's safe to save, False if user cancelled
        """
        result = self.middle_panel.get_text()

        markers_found = []
        for i, line in enumerate(result.splitlines(), 1):
            if line.startswith("<<<<<<<"):
                markers_found.append(self.tr("Line {line}: Conflict start marker").format(line=i))
            elif line == "=======":
                markers_found.append(self.tr("Line {line}: Conflict separator").format(line=i))
            elif line.startswith(">>>>>>>"):
                markers_found.append(self.tr("Line {line}: Conflict end marker").format(line=i))

        if markers_found:
            msg = self.tr("The result still contains conflict markers:") + "\n\n"
            msg += "\n".join(markers_found[:5])
            if len(markers_found) > 5:
                msg += self.tr("\n... and {count} more").format(count=len(markers_found) - 5)
            msg += self.tr("\n\nSave anyway?")

            reply = QMessageBox.warning(
                self,
                self.tr("Conflict Markers Detected"),
                msg,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            return reply == QMessageBox.StandardButton.Yes

        return True

    def accept(self):
        """Override accept to validate before saving."""
        if self._validate_before_save():
            super().accept()
