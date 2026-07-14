"""File content view widget."""

import re
from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QColor, QKeySequence, QPalette, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QStyle,
    QTabWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.content_search import FileSearchResult
from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.diff_view_widget import DiffViewWidget
from pygitmerge.ui.font_utils import get_editor_font


def is_dark_theme() -> bool:
    """Detect if the system is using a dark theme."""
    app = QApplication.instance()
    if app:
        palette = app.palette()
        bg_color = palette.color(QPalette.ColorRole.Window)
        return bg_color.lightness() < 127
    return False


# Conflict marker patterns
# Git conflict markers must have specific format:
# <<<<<<< HEAD (or other ref) - must have text after the <<<<<<<
# =======
# >>>>>>> branch-name (or other ref) - must have text after the >>>>>>>
CONFLICT_START_PATTERN = re.compile(r"^<{7}\s+\S", re.MULTILINE)  # <<<<<<< + space + text
CONFLICT_SEP_PATTERN = re.compile(r"^={7}\s*$", re.MULTILINE)  # ======= alone on line
CONFLICT_END_PATTERN = re.compile(r"^>{7}\s+\S", re.MULTILINE)  # >>>>>>> + space + text

# Try to import QScintilla for syntax highlighting
try:
    from PyQt6.Qsci import (
        QsciLexerBash,
        QsciLexerCPP,
        QsciLexerCSS,
        QsciLexerHTML,
        QsciLexerJava,
        QsciLexerJavaScript,
        QsciLexerJSON,
        QsciLexerMarkdown,
        QsciLexerPython,
        QsciLexerSQL,
        QsciLexerYAML,
        QsciScintilla,
    )

    HAS_QSCINTILLA = True
except ImportError:
    HAS_QSCINTILLA = False
    QsciScintilla = None  # Fallback for type checking


class SyntaxHighlightedEditor(QsciScintilla if HAS_QSCINTILLA else QPlainTextEdit):
    """
    Editor with syntax highlighting.

    Uses QScintilla if available, otherwise falls back to QPlainTextEdit.
    """

    # Signal emitted when modification state changes
    modification_changed = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._original_content = ""

        if HAS_QSCINTILLA:
            self._setup_scintilla()
        else:
            self._setup_plain_text()

        # Listen for editor settings changes
        from pygitmerge.utils.editor_settings import get_editor_settings

        get_editor_settings().settings_changed.connect(self.apply_editor_settings)

    def apply_editor_settings(self) -> None:
        """Re-read font settings from EditorSettings and apply them."""
        if not HAS_QSCINTILLA:
            return
        font = get_editor_font()
        self.setFont(font)
        self.setMarginsFont(font)
        lexer = self.lexer()
        if lexer is not None:
            lexer.setFont(font)

    def _setup_scintilla(self):
        """Configure QScintilla editor."""
        # Font - use configured editor font
        font = get_editor_font()
        self.setFont(font)

        # Margins
        self.setMarginType(0, QsciScintilla.MarginType.NumberMargin)
        self.setMarginWidth(0, "00000")
        self.setMarginsFont(font)

        # Apply theme-aware colors
        self._apply_scintilla_theme()

        # Editable by default now
        self.setReadOnly(False)

        # No wrap by default
        self.setWrapMode(QsciScintilla.WrapMode.WrapNone)

        # Track modifications
        self.modificationChanged.connect(self._on_modification_changed)

    def _apply_scintilla_theme(self):
        """Apply theme-aware colors to QScintilla editor."""
        if not HAS_QSCINTILLA:
            return

        dark = is_dark_theme()
        if dark:
            # Dark theme colors - matching theme_dark.qss (#1f2937 panel bg)
            self.setMarginsForegroundColor(QColor("#9ca3af"))
            self.setMarginsBackgroundColor(QColor("#1f2937"))
            self.setCaretLineVisible(True)
            self.setCaretLineBackgroundColor(QColor("#283141"))
            self.setColor(QColor("#d1d5db"))
            self.setPaper(QColor("#1f2937"))  # Match panel background
            self.setCaretForegroundColor(QColor("#d1d5db"))
        else:
            # Light theme colors
            self.setMarginsForegroundColor(QColor("#6b7280"))
            self.setMarginsBackgroundColor(QColor("#f9fafb"))
            self.setCaretLineVisible(True)
            self.setCaretLineBackgroundColor(QColor("#f3f4f6"))
            self.setColor(QColor("#374151"))
            self.setPaper(QColor("#ffffff"))
            self.setCaretForegroundColor(QColor("#374151"))

    def _setup_plain_text(self):
        """Configure plain text fallback."""
        # Font - use configured editor font
        font = get_editor_font()
        self.setFont(font)
        self.setReadOnly(False)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        # Track modifications
        self.modificationChanged.connect(self._on_modification_changed)

    def _on_modification_changed(self, modified: bool):
        """Handle modification state change."""
        self.modification_changed.emit(modified)

    def set_lexer_for_file(self, file_path: str):
        """Set syntax highlighting based on file extension."""
        if not HAS_QSCINTILLA:
            return

        ext = Path(file_path).suffix.lower()

        # Map extensions to lexers
        lexer_map = {
            ".py": QsciLexerPython,
            ".pyw": QsciLexerPython,
            ".js": QsciLexerJavaScript,
            ".ts": QsciLexerJavaScript,
            ".jsx": QsciLexerJavaScript,
            ".tsx": QsciLexerJavaScript,
            ".css": QsciLexerCSS,
            ".scss": QsciLexerCSS,
            ".html": QsciLexerHTML,
            ".htm": QsciLexerHTML,
            ".xml": QsciLexerHTML,
            ".json": QsciLexerJSON,
            ".sh": QsciLexerBash,
            ".bash": QsciLexerBash,
            ".zsh": QsciLexerBash,
            ".md": QsciLexerMarkdown,
            ".markdown": QsciLexerMarkdown,
            ".yml": QsciLexerYAML,
            ".yaml": QsciLexerYAML,
            ".sql": QsciLexerSQL,
            ".c": QsciLexerCPP,
            ".cpp": QsciLexerCPP,
            ".h": QsciLexerCPP,
            ".hpp": QsciLexerCPP,
            ".java": QsciLexerJava,
        }

        lexer_class = lexer_map.get(ext)
        if lexer_class:
            lexer = lexer_class(self)
            # Font - use configured editor font
            font = get_editor_font()
            lexer.setFont(font)

            # Apply theme colors to lexer BEFORE setting it
            dark = is_dark_theme()
            if dark:
                self._apply_dark_lexer_colors(lexer)
            else:
                # Light theme - use lexer defaults with our paper color
                lexer.setPaper(QColor("#ffffff"))
                lexer.setDefaultPaper(QColor("#ffffff"))

            self.setLexer(lexer)

            # Re-apply editor theme settings after lexer is set
            # (lexer may override some editor-level settings)
            self._apply_scintilla_theme()
        else:
            # Clear any previous lexer so its styles don't persist
            self.setLexer(None)
            self._apply_scintilla_theme()
            # Re-apply editor font (lexer removal resets the font)
            font = get_editor_font()
            self.setFont(font)

    def _apply_dark_lexer_colors(self, lexer):
        """
        Apply dark theme colors to all styles of a lexer.

        QScintilla lexers have numbered styles (0-127). Each lexer uses
        different style numbers for different syntax elements.
        We iterate through all possible styles and set dark-friendly colors.
        """
        # Background color
        paper_color = QColor("#1f2937")

        # Default text color for dark theme
        default_text = QColor("#D4D4D4")

        # VS Code-like dark theme color scheme
        dark_colors = {
            "keyword": QColor("#569CD6"),  # Blue for keywords
            "string": QColor("#CE9178"),  # Orange/brown for strings
            "comment": QColor("#6A9955"),  # Green for comments
            "number": QColor("#B5CEA8"),  # Light green for numbers
            "operator": QColor("#D4D4D4"),  # Default for operators
            "identifier": QColor("#9CDCFE"),  # Light blue for identifiers
            "function": QColor("#DCDCAA"),  # Yellow for functions
        }

        # Apply colors to all 128 possible styles
        for style_num in range(128):
            # Get style description to determine what kind of element it is
            description = lexer.description(style_num).lower()

            # Set paper color for all styles
            lexer.setPaper(paper_color, style_num)

            # Choose appropriate color based on description
            # NOTE: elif chain intentional — substring matching on style descriptions,
            # not a key-value mapping; a dict wouldn't simplify this (reviewed 2026-02)
            if "keyword" in description or "reserved" in description:
                lexer.setColor(dark_colors["keyword"], style_num)
            elif "string" in description or "char" in description:
                lexer.setColor(dark_colors["string"], style_num)
            elif "comment" in description:
                lexer.setColor(dark_colors["comment"], style_num)
            elif "number" in description:
                lexer.setColor(dark_colors["number"], style_num)
            elif "operator" in description:
                lexer.setColor(dark_colors["operator"], style_num)
            elif "function" in description or "method" in description:
                lexer.setColor(dark_colors["function"], style_num)
            elif "identifier" in description or "variable" in description:
                lexer.setColor(dark_colors["identifier"], style_num)
            else:
                # Default color for unknown styles
                lexer.setColor(default_text, style_num)

        # Set default colors for the lexer
        lexer.setDefaultPaper(paper_color)
        lexer.setDefaultColor(default_text)

    def set_content(self, content: str):
        """Set the editor content."""
        self._original_content = content
        if HAS_QSCINTILLA:
            self.setText(content)
            # Reset modification state
            self.setModified(False)
        else:
            self.setPlainText(content)
            self.document().setModified(False)

    def get_content(self) -> str:
        """Get current editor content."""
        if HAS_QSCINTILLA:
            return self.text()
        else:
            return self.toPlainText()

    def is_modified(self) -> bool:
        """Check if content has been modified."""
        if HAS_QSCINTILLA:
            return self.isModified()
        else:
            return self.document().isModified()

    def set_modified(self, modified: bool):
        """Set modification state."""
        if HAS_QSCINTILLA:
            self.setModified(modified)
        else:
            self.document().setModified(modified)

    def can_undo(self) -> bool:
        """Check if undo is available."""
        if HAS_QSCINTILLA:
            return self.isUndoAvailable()
        else:
            return self.document().isUndoAvailable()

    def can_redo(self) -> bool:
        """Check if redo is available."""
        if HAS_QSCINTILLA:
            return self.isRedoAvailable()
        else:
            return self.document().isRedoAvailable()

    def get_cursor_position(self) -> tuple[int, int, int]:
        """
        Get current cursor position and scroll position.

        Returns:
            Tuple of (line, column, first_visible_line)
        """
        if HAS_QSCINTILLA:
            line, col = self.getCursorPosition()
            first_visible = self.firstVisibleLine()
            return (line, col, first_visible)
        else:
            cursor = self.textCursor()
            line = cursor.blockNumber()
            col = cursor.columnNumber()
            scroll_value = self.verticalScrollBar().value()
            return (line, col, scroll_value)

    def set_cursor_position(self, line: int, col: int, first_visible: int):
        """
        Set cursor position and scroll position.

        Args:
            line: Line number
            col: Column number
            first_visible: First visible line or scroll value
        """
        if HAS_QSCINTILLA:
            # Set cursor position
            self.setCursorPosition(line, col)
            # Restore scroll position
            self.setFirstVisibleLine(first_visible)
        else:
            # Set cursor position
            cursor = self.textCursor()
            # Move to line
            cursor.movePosition(cursor.MoveOperation.Start)
            for _ in range(line):
                cursor.movePosition(cursor.MoveOperation.Down)
            # Move to column
            for _ in range(col):
                cursor.movePosition(cursor.MoveOperation.Right)
            self.setTextCursor(cursor)
            # Restore scroll position
            self.verticalScrollBar().setValue(first_visible)


class FileContentView(QWidget):
    """
    Widget for displaying file content and diff in tabs.

    Shows two tabs:
    - Tab 1: File content with syntax highlighting and editor toolbar
    - Tab 2: Diff view showing changes

    Also detects conflict markers and shows a warning banner.
    """

    # Signal emitted when user wants to resolve conflicts in merge editor
    resolve_conflict_requested = pyqtSignal(Path)
    # Signal emitted when file is saved
    file_saved = pyqtSignal(Path)

    def __init__(self, parent=None):
        """Initialize file content view."""
        super().__init__(parent)

        self._git_wrapper: GitWrapper | None = None
        self._current_file: Path | None = None
        self._repo_root: Path | None = None
        self._is_changed = False
        self._has_conflict_markers = False

        # Search match highlighting
        self._search_results: FileSearchResult | None = None
        self._current_match_index = 0
        self._match_indicator_ids: list[int] = []  # For Scintilla indicators

        self._setup_ui()
        self._setup_shortcuts()

    def _setup_ui(self):
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Conflict warning banner (hidden by default)
        self._conflict_banner = self._create_conflict_banner()
        self._conflict_banner.setVisible(False)
        layout.addWidget(self._conflict_banner)

        # Search matches navigation bar (hidden by default)
        self._search_matches_bar = self._create_search_matches_bar()
        self._search_matches_bar.setVisible(False)
        layout.addWidget(self._search_matches_bar)

        # Tab widget
        self._tabs = QTabWidget()

        # Tab 1: Content viewer with toolbar
        content_tab = QWidget()
        content_layout = QVBoxLayout(content_tab)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Editor toolbar
        self._editor_toolbar = self._create_editor_toolbar()
        content_layout.addWidget(self._editor_toolbar)

        # Content viewer with syntax highlighting
        self._content_viewer = SyntaxHighlightedEditor()
        self._content_viewer.modification_changed.connect(self._on_modification_changed)
        content_layout.addWidget(self._content_viewer)

        self._tabs.addTab(content_tab, self.tr("Content"))

        # Tab 2: Diff viewer
        self._diff_viewer = DiffViewWidget()
        self._tabs.addTab(self._diff_viewer, self.tr("Diff"))

        layout.addWidget(self._tabs)

        # Initially disable tabs until a file is selected
        self._tabs.setTabEnabled(0, False)
        self._tabs.setTabEnabled(1, False)
        self._content_viewer.setEnabled(False)

    def _create_editor_toolbar(self) -> QToolBar:
        """Create the editor toolbar with Save, Undo, Redo buttons."""
        toolbar = QToolBar()
        toolbar.setObjectName("fileEditorToolbar")
        toolbar.setMovable(False)
        # Styles are now defined in central QSS files

        # Get theme-appropriate icons
        dark = is_dark_theme()

        # Undo button with icon
        self._undo_btn = QPushButton()
        self._undo_btn.setText(self.tr(" Undo"))
        self._undo_btn.setIcon(self._get_toolbar_icon("undo", dark))
        self._undo_btn.setToolTip(self.tr("Undo (Ctrl+Z)"))
        self._undo_btn.setEnabled(False)
        self._undo_btn.clicked.connect(self._on_undo)
        toolbar.addWidget(self._undo_btn)

        # Redo button with icon
        self._redo_btn = QPushButton()
        self._redo_btn.setText(self.tr(" Redo"))
        self._redo_btn.setIcon(self._get_toolbar_icon("redo", dark))
        self._redo_btn.setToolTip(self.tr("Redo (Ctrl+Y)"))
        self._redo_btn.setEnabled(False)
        self._redo_btn.clicked.connect(self._on_redo)
        toolbar.addWidget(self._redo_btn)

        # Separator
        toolbar.addSeparator()

        # Save button with icon
        self._save_btn = QPushButton()
        self._save_btn.setText(self.tr(" Save"))
        self._save_btn.setIcon(self._get_toolbar_icon("save", dark))
        self._save_btn.setToolTip(self.tr("Save (Ctrl+S)"))
        self._save_btn.setEnabled(False)
        self._save_btn.clicked.connect(self._on_save)
        toolbar.addWidget(self._save_btn)

        # Discard button with icon
        self._discard_btn = QPushButton()
        self._discard_btn.setText(self.tr(" Discard"))
        self._discard_btn.setIcon(self._get_toolbar_icon("discard", dark))
        self._discard_btn.setToolTip(self.tr("Discard changes (Escape)"))
        self._discard_btn.setEnabled(False)
        self._discard_btn.clicked.connect(self._on_discard)
        toolbar.addWidget(self._discard_btn)

        # Spacer
        spacer = QWidget()
        from PyQt6.QtWidgets import QSizePolicy

        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)

        # File path label
        self._file_label = QLabel("")
        toolbar.addWidget(self._file_label)

        return toolbar

    def _get_toolbar_icon(self, name: str, dark: bool):
        """
        Get a theme-appropriate icon for toolbar buttons.

        Uses QStyle standard icons which adapt to the system theme.

        Args:
            name: Icon name (undo, redo, save, discard)
            dark: Whether dark theme is active

        Returns:
            QIcon for the button
        """
        from PyQt6.QtGui import QIcon

        style = QApplication.style()

        # Map button names to QStyle standard pixmaps
        icon_map = {
            "undo": QStyle.StandardPixmap.SP_ArrowBack,
            "redo": QStyle.StandardPixmap.SP_ArrowForward,
            "save": QStyle.StandardPixmap.SP_DialogSaveButton,
            "discard": QStyle.StandardPixmap.SP_DialogDiscardButton,
        }

        if name in icon_map:
            return style.standardIcon(icon_map[name])

        # Fallback: return empty icon
        return QIcon()

    def _apply_toolbar_theme(self, toolbar: QToolBar):
        """Apply theme-aware styles to the editor toolbar.

        Styles are now defined in the central QSS files (theme_light.qss, theme_dark.qss).
        This method is kept for compatibility but no longer sets inline styles.
        """
        # Styles are applied via central QSS files using #fileEditorToolbar selector
        pass

    def _setup_shortcuts(self):
        """Setup keyboard shortcuts."""
        from PyQt6.QtCore import Qt

        # Ctrl+S for Save
        save_shortcut = QShortcut(QKeySequence.StandardKey.Save, self)
        save_shortcut.activated.connect(self._on_save)

        # Ctrl+Z for Undo
        undo_shortcut = QShortcut(QKeySequence.StandardKey.Undo, self)
        undo_shortcut.activated.connect(self._on_undo)

        # Ctrl+Y for Redo
        redo_shortcut = QShortcut(QKeySequence.StandardKey.Redo, self)
        redo_shortcut.activated.connect(self._on_redo)

        # F3 for next match
        next_match_shortcut = QShortcut(QKeySequence(Qt.Key.Key_F3), self)
        next_match_shortcut.activated.connect(self._on_next_match)

        # Shift+F3 for previous match
        prev_match_shortcut = QShortcut(QKeySequence(Qt.Modifier.SHIFT | Qt.Key.Key_F3), self)
        prev_match_shortcut.activated.connect(self._on_prev_match)

    def _on_modification_changed(self, modified: bool):
        """Handle editor modification state change."""
        self._save_btn.setEnabled(modified)
        self._discard_btn.setEnabled(modified)
        self._update_undo_redo_state()

        # Update tab title to show modification indicator
        if modified:
            self._tabs.setTabText(0, self.tr("Content *"))
        else:
            self._tabs.setTabText(0, self.tr("Content"))

    def _update_undo_redo_state(self):
        """Update undo/redo button states."""
        self._undo_btn.setEnabled(self._content_viewer.can_undo())
        self._redo_btn.setEnabled(self._content_viewer.can_redo())

    def _on_undo(self):
        """Handle undo action."""
        self._content_viewer.undo()
        self._update_undo_redo_state()

    def _on_redo(self):
        """Handle redo action."""
        self._content_viewer.redo()
        self._update_undo_redo_state()

    def _on_save(self):
        """Handle save action."""
        if not self._current_file or not self._repo_root:
            return

        # Get content from editor
        content = self._content_viewer.get_content()

        # Safety check: prevent saving binary file info messages
        if (
            content.startswith("Binary file")
            or content.startswith("Image")
            or content.startswith("PDF Document")
        ):
            QMessageBox.warning(
                self,
                self.tr("Binary File"),
                self.tr("Binary files cannot be saved in the text editor."),
            )
            return

        try:
            # Get full path
            full_path = self._repo_root / self._current_file

            # Write to file
            full_path.write_text(content, encoding="utf-8")

            # Reset modification state
            self._content_viewer.set_modified(False)
            self._save_btn.setEnabled(False)
            self._tabs.setTabText(0, self.tr("Content"))

            # Emit signal
            self.file_saved.emit(self._current_file)

        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Save Error"),
                self.tr("The file could not be saved:\n{error}").format(error=e),
            )

    def _on_discard(self):
        """Handle discard action - reload original file content."""
        if not self._current_file:
            return

        # Confirm discard if there are changes
        if self._content_viewer.is_modified():
            reply = QMessageBox.question(
                self,
                self.tr("Discard Changes?"),
                self.tr("Do you really want to discard the changes?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

        # Reload the file
        self.show_file(self._current_file, self._is_changed)

    def _create_conflict_banner(self) -> QFrame:
        """Create the conflict warning banner widget."""
        banner = QFrame()
        banner.setStyleSheet("""
            QFrame {
                background-color: #FFF3CD;
                border: 1px solid #FFECB5;
                border-radius: 4px;
                padding: 4px;
            }
            QLabel {
                color: #856404;
                font-weight: bold;
            }
            QPushButton {
                background-color: #FFC107;
                border: 1px solid #D39E00;
                border-radius: 3px;
                padding: 4px 12px;
                color: #212529;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E0A800;
            }
        """)

        layout = QHBoxLayout(banner)
        layout.setContentsMargins(8, 4, 8, 4)

        # Warning icon and message
        warning_label = QLabel(
            self.tr(
                "This file contains unresolved conflict markers! "
                "The file may have been committed with conflicts."
            )
        )
        warning_label.setWordWrap(True)
        layout.addWidget(warning_label, 1)

        # Resolve button
        resolve_btn = QPushButton(self.tr("Resolve Conflict..."))
        resolve_btn.setToolTip(self.tr("Opens the merge editor to resolve the conflicts"))
        resolve_btn.clicked.connect(self._on_resolve_conflict_clicked)
        layout.addWidget(resolve_btn)

        return banner

    def _create_search_matches_bar(self) -> QFrame:
        """Create the search matches navigation bar."""
        bar = QFrame()
        bar.setStyleSheet("""
            QFrame {
                background-color: #E3F2FD;
                border: 1px solid #BBDEFB;
                border-radius: 4px;
                padding: 2px;
            }
            QLabel {
                color: #1565C0;
            }
            QPushButton {
                background-color: #2196F3;
                border: 1px solid #1976D2;
                border-radius: 3px;
                padding: 2px 8px;
                color: white;
                min-width: 24px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #BDBDBD;
                border-color: #9E9E9E;
            }
        """)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(8, 2, 8, 2)
        layout.setSpacing(8)

        # Search icon and match count label
        self._match_count_label = QLabel()
        layout.addWidget(self._match_count_label)

        layout.addStretch()

        # Previous button
        self._prev_match_btn = QPushButton("◀")
        self._prev_match_btn.setToolTip(self.tr("Previous match (Shift+F3)"))
        self._prev_match_btn.clicked.connect(self._on_prev_match)
        layout.addWidget(self._prev_match_btn)

        # Current match position
        self._match_position_label = QLabel()
        layout.addWidget(self._match_position_label)

        # Next button
        self._next_match_btn = QPushButton("▶")
        self._next_match_btn.setToolTip(self.tr("Next match (F3)"))
        self._next_match_btn.clicked.connect(self._on_next_match)
        layout.addWidget(self._next_match_btn)

        return bar

    def _on_resolve_conflict_clicked(self):
        """Handle resolve conflict button click."""
        if self._current_file:
            self.resolve_conflict_requested.emit(self._current_file)

    def _on_prev_match(self):
        """Navigate to previous match."""
        if not self._search_results or not self._search_results.matches:
            return
        self._current_match_index = (self._current_match_index - 1) % len(
            self._search_results.matches
        )
        self._goto_current_match()

    def _on_next_match(self):
        """Navigate to next match."""
        if not self._search_results or not self._search_results.matches:
            return
        self._current_match_index = (self._current_match_index + 1) % len(
            self._search_results.matches
        )
        self._goto_current_match()

    def _goto_current_match(self):
        """Go to the current match and highlight it."""
        if not self._search_results or not self._search_results.matches:
            return

        match = self._search_results.matches[self._current_match_index]

        # Update position label
        self._match_position_label.setText(
            f"{self._current_match_index + 1}/{len(self._search_results.matches)}"
        )

        # Go to line in editor (line numbers are 1-based, editor uses 0-based)
        line = match.line_number - 1
        col = match.match_start

        if HAS_QSCINTILLA:
            self._content_viewer.setCursorPosition(line, col)
            # Ensure line is visible
            self._content_viewer.ensureLineVisible(line)
            # Select the match
            self._content_viewer.setSelection(line, match.match_start, line, match.match_end)
        else:
            # QPlainTextEdit fallback
            cursor = self._content_viewer.textCursor()
            cursor.movePosition(cursor.MoveOperation.Start)
            for _ in range(line):
                cursor.movePosition(cursor.MoveOperation.Down)
            for _ in range(match.match_start):
                cursor.movePosition(cursor.MoveOperation.Right)
            # Select the match
            for _ in range(match.match_end - match.match_start):
                cursor.movePosition(cursor.MoveOperation.Right, cursor.MoveMode.KeepAnchor)
            self._content_viewer.setTextCursor(cursor)
            self._content_viewer.ensureCursorVisible()

    def set_search_results(self, results: FileSearchResult | None):
        """
        Set search results for the current file.

        Args:
            results: Search results with matches, or None to clear
        """
        self._search_results = results
        self._current_match_index = 0

        if results and results.matches:
            # Show the search bar
            self._search_matches_bar.setVisible(True)
            self._match_count_label.setText(
                self.tr("{count} matches found").format(count=len(results.matches))
            )
            self._match_position_label.setText(f"1/{len(results.matches)}")

            # Enable/disable navigation buttons
            has_multiple = len(results.matches) > 1
            self._prev_match_btn.setEnabled(has_multiple)
            self._next_match_btn.setEnabled(has_multiple)

            # Go to first match
            self._goto_current_match()

            # Apply highlighting to all matches
            self._highlight_all_matches()
        else:
            # Hide the search bar
            self._search_matches_bar.setVisible(False)
            self._clear_match_highlights()

    def _highlight_all_matches(self):
        """Highlight all matches in the editor."""
        if not self._search_results or not self._search_results.matches:
            return

        if HAS_QSCINTILLA:
            # Use Scintilla indicators for highlighting
            # Indicator 0 is used for search matches
            self._content_viewer.indicatorDefine(QsciScintilla.IndicatorStyle.BoxIndicator, 0)
            self._content_viewer.setIndicatorForegroundColor(QColor("#FFD700"), 0)  # Gold
            self._content_viewer.setIndicatorDrawUnder(True, 0)

            for match in self._search_results.matches:
                line = match.line_number - 1
                # Calculate position
                pos_start = self._content_viewer.positionFromLineIndex(line, match.match_start)
                pos_end = self._content_viewer.positionFromLineIndex(line, match.match_end)
                length = pos_end - pos_start
                # Fill indicator
                self._content_viewer.SendScintilla(QsciScintilla.SCI_SETINDICATORCURRENT, 0)
                self._content_viewer.SendScintilla(
                    QsciScintilla.SCI_INDICATORFILLRANGE, pos_start, length
                )
        # QPlainTextEdit doesn't have a good way to highlight without modifying text

    def _clear_match_highlights(self):
        """Clear all match highlighting."""
        if HAS_QSCINTILLA and self._content_viewer:
            # Clear indicator 0
            text_length = self._content_viewer.length()
            self._content_viewer.SendScintilla(QsciScintilla.SCI_SETINDICATORCURRENT, 0)
            self._content_viewer.SendScintilla(
                QsciScintilla.SCI_INDICATORCLEARRANGE, 0, text_length
            )

    def clear_search_results(self):
        """Clear search results and hide the navigation bar."""
        self.set_search_results(None)

    def set_git_wrapper(self, git_wrapper: GitWrapper):
        """Set git wrapper."""
        self._git_wrapper = git_wrapper
        # Store repo root for file saving
        if git_wrapper:
            info = git_wrapper.get_repository_info()
            self._repo_root = info.work_dir

    def show_file(
        self,
        file_path: Path,
        is_changed: bool,
        search_results: FileSearchResult | None = None,
    ):
        """
        Show file content and diff.

        Args:
            file_path: Path to file (relative to repository root)
            is_changed: Whether file has changes
            search_results: Optional search results for highlighting matches
        """
        if not self._git_wrapper:
            return

        self._current_file = file_path
        self._is_changed = is_changed

        # Clear previous search results first
        self.clear_search_results()

        # Enable editor and tabs when file is selected
        self._content_viewer.setEnabled(True)
        self._tabs.setTabEnabled(0, True)  # Enable Inhalt tab

        # Update file label in toolbar
        self._file_label.setText(str(file_path))

        try:
            # Always load content for Tab 1
            self._load_content(file_path)

            # Apply search results if provided (after content is loaded)
            if search_results:
                self.set_search_results(search_results)

            # Load diff for Tab 2 if file is changed
            if is_changed:
                self._load_diff(file_path)
                # Enable Diff tab
                self._tabs.setTabEnabled(1, True)
            else:
                # Clear diff and disable tab for unchanged files
                self._diff_viewer.clear()
                self._tabs.setTabEnabled(1, False)
                # Switch to content tab only if diff tab was selected but is now disabled
                if self._tabs.currentIndex() == 1:
                    self._tabs.setCurrentIndex(0)

        except FileNotFoundError:
            self._content_viewer.set_content(
                self.tr("File not found: {path}").format(path=file_path)
            )
            self._diff_viewer.clear()
            self._tabs.setTabEnabled(1, False)
            if self._tabs.currentIndex() == 1:
                self._tabs.setCurrentIndex(0)
        except Exception as e:
            self._content_viewer.set_content(self.tr("Error loading file: {error}").format(error=e))
            self._diff_viewer.clear()
            self._tabs.setTabEnabled(1, False)
            if self._tabs.currentIndex() == 1:
                self._tabs.setCurrentIndex(0)

    def _load_content(self, file_path: Path):
        """Load file content into Tab 1."""
        try:
            content = self._git_wrapper.get_file_content(file_path, ref="WORKDIR")

            # Check if file is binary
            if content == "<binary file>":
                # Get file info for display
                full_path = self._repo_root / file_path if self._repo_root else Path(file_path)
                file_size = full_path.stat().st_size if full_path.exists() else 0

                # Format file size
                if file_size < 1024:
                    size_str = f"{file_size} B"
                elif file_size < 1024 * 1024:
                    size_str = f"{file_size / 1024:.1f} KB"
                else:
                    size_str = f"{file_size / (1024 * 1024):.1f} MB"

                # Get file type from extension
                from pygitmerge.utils.file_utils import get_binary_file_type

                file_type = self.tr(get_binary_file_type(file_path.suffix))

                # Display user-friendly message
                info_message = self.tr(
                    "{file_type}\n\n"
                    "Size: {size}\n\n"
                    "This file cannot be edited in the text editor.\n"
                    "Binary files are not supported for editing."
                ).format(file_type=file_type, size=size_str)
                self._content_viewer.set_content(info_message)

                # Make editor read-only for binary files
                if HAS_QSCINTILLA:
                    self._content_viewer.setReadOnly(True)
                else:
                    self._content_viewer.setReadOnly(True)

                # Disable save/discard buttons
                self._save_btn.setEnabled(False)
                self._discard_btn.setEnabled(False)

                # No conflict markers in binary files
                self._has_conflict_markers = False
                self._conflict_banner.setVisible(False)
                return

            # Text file - normal processing
            self._content_viewer.set_content(content)

            # Make editor editable for text files
            if HAS_QSCINTILLA:
                self._content_viewer.setReadOnly(False)
            else:
                self._content_viewer.setReadOnly(False)

            # Apply syntax highlighting based on file extension
            self._content_viewer.set_lexer_for_file(str(file_path))

            # Check for conflict markers
            self._has_conflict_markers = self._detect_conflict_markers(content)
            self._conflict_banner.setVisible(self._has_conflict_markers)

        except Exception as e:
            self._content_viewer.set_content(self.tr("Error reading file: {error}").format(error=e))
            self._has_conflict_markers = False
            self._conflict_banner.setVisible(False)

    def _detect_conflict_markers(self, content: str) -> bool:
        """
        Detect if content contains Git conflict markers.

        Looks for the standard Git conflict marker patterns:
        - <<<<<<< HEAD (start of conflict, must have ref name)
        - ======= (separator between versions)
        - >>>>>>> branch (end of conflict, must have ref name)

        Returns:
            True if all three markers are found (indicating a real conflict)
        """
        # All three markers must be present for a valid conflict
        has_start = bool(CONFLICT_START_PATTERN.search(content))
        has_separator = bool(CONFLICT_SEP_PATTERN.search(content))
        has_end = bool(CONFLICT_END_PATTERN.search(content))

        return has_start and has_separator and has_end

    def _load_diff(self, file_path: Path):
        """Load diff into Tab 2."""
        try:
            diff = self._git_wrapper.get_file_diff(file_path, staged=False)
            if not diff:
                # Try staged diff
                diff = self._git_wrapper.get_file_diff(file_path, staged=True)

            if diff:
                self._diff_viewer.set_diff(diff)
            else:
                self._diff_viewer.clear()
        except Exception:
            self._diff_viewer.clear()

    def clear(self):
        """Clear the view."""
        self._content_viewer.set_content("")
        self._diff_viewer.clear()
        self._current_file = None
        self._is_changed = False
        self._has_conflict_markers = False
        self._conflict_banner.setVisible(False)
        self._tabs.setTabEnabled(0, False)  # Disable Content tab
        self._tabs.setTabEnabled(1, False)  # Disable Diff tab
        self._tabs.setCurrentIndex(0)
        self._tabs.setTabText(0, self.tr("Content"))
        self._file_label.setText(self.tr("No file selected"))
        self._save_btn.setEnabled(False)
        self._discard_btn.setEnabled(False)
        self._undo_btn.setEnabled(False)
        self._redo_btn.setEnabled(False)
        self._content_viewer.setEnabled(False)

    def clear_content(self):
        """
        Clear the content view when a folder is selected.

        This is called when the user clicks on a folder in the file tree
        to prevent showing stale file content for a folder.
        """
        self.clear()

    def has_conflict_markers(self) -> bool:
        """Return whether the current file has conflict markers."""
        return self._has_conflict_markers

    def refresh_current_file(self):
        """
        Reload the currently displayed file to reflect any changes.

        Preserves cursor position and scroll position across reload.
        Updates file status from git to reflect current state.
        """
        if self._current_file is None or not self._git_wrapper:
            return

        # Save cursor position and scroll position before reload
        cursor_pos = self._content_viewer.get_cursor_position()

        # Get current file status from git
        try:
            status = self._git_wrapper.get_working_directory_status(use_cache=True)
            is_changed = False

            # Check if file is in unstaged or staged changes
            for change in status.unstaged_changes + status.staged_changes:
                if change.path == self._current_file:
                    is_changed = True
                    break

            # Check if file is untracked (also counts as changed)
            if not is_changed:
                for untracked in status.untracked_files:
                    if untracked == self._current_file:
                        is_changed = True
                        break

            # Reload the file (updates status, checks for conflict markers, etc.)
            self.show_file(self._current_file, is_changed)

        except Exception:
            # If getting status fails, use cached is_changed value
            self.show_file(self._current_file, self._is_changed)

        # Restore cursor position and scroll position after reload
        # Use try-except in case file size changed dramatically
        try:
            self._content_viewer.set_cursor_position(*cursor_pos)
        except Exception:
            # If restoration fails (e.g., line no longer exists), silently ignore
            pass
