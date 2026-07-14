"""
ScintillaEditor - QScintilla-based editor with diff highlighting support.

This editor provides:
- Built-in line numbers with phantom line support
- Scroll synchronization signals
- Diff markers (added, deleted, changed, phantom)
- Origin markers (from left, from right, manual)
- Character-level indicators for word diff
- Syntax highlighting with dark theme support
"""

from PyQt6.Qsci import QsciScintilla
from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtGui import QColor

from pygitmerge.ui.font_utils import get_editor_font
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors, is_dark_theme
from pygitmerge.ui.merge_editor_components.constants import (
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
)


class ScintillaEditor(QsciScintilla):
    """
    QScintilla-based editor with built-in line numbers and scroll sync support.

    Supports custom line number display for phantom line alignment.
    """

    scroll_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)

        # Get theme colors
        self._colors = get_diff_colors()

        # Custom line number map: display_row -> real_line_number (-1 for phantom)
        self._line_number_map: dict[int, int] = {}
        self._use_custom_line_numbers = False

        # Callback for getting line origin tooltip (set by parent)
        self._get_line_origin_tooltip = None

        self._setup_editor()
        self._setup_margins()
        self._setup_markers()
        self._setup_indicators()

        # Enable mouse tracking for tooltips
        self.setMouseTracking(True)

        # Connect scroll signal - emit first visible line for sync
        self.verticalScrollBar().valueChanged.connect(self._on_vscroll)

        # Listen for editor settings changes (font, tab width, etc.)
        from pygitmerge.utils.editor_settings import get_editor_settings

        get_editor_settings().settings_changed.connect(self.apply_editor_settings)

    def _on_vscroll(self):
        """Emit the first visible line number when scrolling."""
        self.scroll_changed.emit(self.firstVisibleLine())

    def apply_editor_settings(self) -> None:
        """Re-read font and tab settings from EditorSettings and apply them."""
        from pygitmerge.utils.editor_settings import get_editor_settings

        font = get_editor_font()
        self.setFont(font)
        self.setMarginsFont(font)
        es = get_editor_settings()
        self.setTabWidth(es.get_tab_width())
        # Also update the lexer font if a lexer is active
        lexer = self.lexer()
        if lexer is not None:
            lexer.setFont(font)

    def _setup_editor(self):
        """Configure basic editor settings."""
        # Font - use configured editor font
        font = get_editor_font()
        self.setFont(font)

        # Apply theme colors
        self.setPaper(self._colors.PAPER_BG)
        self.setCaretLineVisible(True)
        self.setCaretLineBackgroundColor(self._colors.CARET_LINE_BG)

        # Tab settings
        from pygitmerge.utils.editor_settings import get_editor_settings

        es = get_editor_settings()
        self.setTabWidth(es.get_tab_width())
        self.setIndentationsUseTabs(False)

    def _setup_margins(self):
        """Configure line number margin."""
        # Margin 0: Line numbers
        self.setMarginType(0, QsciScintilla.MarginType.NumberMargin)
        self.setMarginWidth(0, "00000")  # Width for 5 digits
        # Use same configured editor font for margins
        margin_font = get_editor_font()
        self.setMarginsFont(margin_font)
        self.setMarginsBackgroundColor(self._colors.MARGIN_BG)
        self.setMarginsForegroundColor(self._colors.MARGIN_FG)

        # Margin 1: Markers for diff highlighting (small strip)
        self.setMarginType(1, QsciScintilla.MarginType.SymbolMargin)
        self.setMarginWidth(1, 4)
        self.setMarginSensitivity(1, False)

    def _setup_markers(self):
        """Configure markers for diff highlighting."""
        # Added lines marker (green background)
        self.markerDefine(QsciScintilla.MarkerSymbol.Background, MARKER_ADDED)
        self.setMarkerBackgroundColor(self._colors.ADDED_BG, MARKER_ADDED)

        # Deleted lines marker (red background)
        self.markerDefine(QsciScintilla.MarkerSymbol.Background, MARKER_DELETED)
        self.setMarkerBackgroundColor(self._colors.DELETED_BG, MARKER_DELETED)

        # Changed lines marker (amber background)
        self.markerDefine(QsciScintilla.MarkerSymbol.Background, MARKER_CHANGED)
        self.setMarkerBackgroundColor(self._colors.CHANGED_BG, MARKER_CHANGED)

        # Phantom lines marker (gray background for padding)
        self.markerDefine(QsciScintilla.MarkerSymbol.Background, MARKER_PHANTOM)
        self.setMarkerBackgroundColor(self._colors.PHANTOM_BG, MARKER_PHANTOM)

        # Origin markers for result editor (show where content came from)
        self.markerDefine(QsciScintilla.MarkerSymbol.Background, MARKER_FROM_LEFT)
        self.setMarkerBackgroundColor(self._colors.ORIGIN_LEFT_BG, MARKER_FROM_LEFT)

        self.markerDefine(QsciScintilla.MarkerSymbol.Background, MARKER_FROM_RIGHT)
        self.setMarkerBackgroundColor(self._colors.ORIGIN_RIGHT_BG, MARKER_FROM_RIGHT)

        self.markerDefine(QsciScintilla.MarkerSymbol.Background, MARKER_MANUAL)
        self.setMarkerBackgroundColor(self._colors.ORIGIN_MANUAL_BG, MARKER_MANUAL)

    def set_scroll_value(self, line: int):
        """Set scroll position by first visible line number."""
        self.verticalScrollBar().blockSignals(True)
        self.setFirstVisibleLine(line)
        self.verticalScrollBar().blockSignals(False)

    def set_reference_background(self):
        """Set a subtle gray background to indicate read-only reference content."""
        self._is_reference_panel = True
        self._apply_reference_background_to_all_styles()

    def _apply_reference_background_to_all_styles(self):
        """Apply the reference background color to all Scintilla styles."""
        bg_color = self._colors.BASE_PAPER_BG

        # Convert QColor to BGR format for Scintilla (it uses BGR, not RGB)
        bgr_color = (bg_color.blue() << 16) | (bg_color.green() << 8) | bg_color.red()

        # Set background for ALL style numbers (0-255) including STYLE_DEFAULT (32)
        for style in range(256):
            self.SendScintilla(self.SCI_STYLESETBACK, style, bgr_color)

        # Also set via setPaper for QScintilla's own handling
        self.setPaper(bg_color)

        # Update margins background to match
        self.setMarginsBackgroundColor(bg_color)

    def _get_paper_color(self) -> QColor:
        """Get the appropriate paper (background) color for this editor."""
        if getattr(self, "_is_reference_panel", False):
            return self._colors.BASE_PAPER_BG
        return self._colors.PAPER_BG

    def clear_markers(self):
        """Clear all diff markers."""
        self.markerDeleteAll(MARKER_ADDED)
        self.markerDeleteAll(MARKER_DELETED)
        self.markerDeleteAll(MARKER_CHANGED)
        self.markerDeleteAll(MARKER_PHANTOM)

    def mark_line(self, line: int, marker_type: int):
        """Add a marker to a specific line (0-indexed)."""
        self.markerAdd(line, marker_type)

    def enable_custom_line_numbers(self, enabled: bool):
        """Enable or disable custom line number display for phantom line support."""
        self._use_custom_line_numbers = enabled
        if enabled:
            # Switch to text margin for custom line numbers
            self.setMarginType(0, QsciScintilla.MarginType.TextMargin)
            self.setMarginWidth(0, "00000 ")  # Width for 5 digits + space
        else:
            # Switch back to standard number margin
            self.setMarginType(0, QsciScintilla.MarginType.NumberMargin)
            self.setMarginWidth(0, "00000")
            self._line_number_map.clear()

    def set_line_number_map(self, line_map: dict[int, int]):
        """
        Set the custom line number map for phantom line support.

        Args:
            line_map: Dictionary mapping display_row -> real_line_number
                      Use -1 for phantom lines (no line number shown)
        """
        self._line_number_map = line_map
        if self._use_custom_line_numbers:
            self._update_custom_line_numbers()

    def _update_custom_line_numbers(self):
        """Update the text margin with custom line numbers."""
        if not self._use_custom_line_numbers:
            return

        # Clear all margin text first
        line_count = self.lines()
        for display_row in range(line_count):
            real_line = self._line_number_map.get(display_row, display_row)
            if real_line >= 0:
                # Real line: show number right-aligned
                self.setMarginText(display_row, f"{real_line + 1:>5} ", 0)
            else:
                # Phantom line: show empty space
                self.setMarginText(display_row, "      ", 0)

    def _setup_indicators(self):
        """Configure indicators for inline character-level diff highlighting."""
        # Added characters indicator (green text highlight)
        self.indicatorDefine(QsciScintilla.IndicatorStyle.TextColorIndicator, INDICATOR_CHAR_ADDED)
        self.setIndicatorForegroundColor(self._colors.CHAR_ADDED, INDICATOR_CHAR_ADDED)

        # Deleted characters indicator (red strike-through)
        self.indicatorDefine(QsciScintilla.IndicatorStyle.StrikeIndicator, INDICATOR_CHAR_DELETED)
        self.setIndicatorForegroundColor(self._colors.CHAR_DELETED, INDICATOR_CHAR_DELETED)

        # Changed characters indicator (amber box around)
        self.indicatorDefine(QsciScintilla.IndicatorStyle.BoxIndicator, INDICATOR_CHAR_CHANGED)
        self.setIndicatorForegroundColor(self._colors.CHAR_CHANGED, INDICATOR_CHAR_CHANGED)

    def clear_indicators(self):
        """Clear all character-level indicators from the document."""
        length = len(self.text())
        if length > 0:
            # Clear each indicator type
            self.SendScintilla(self.SCI_SETINDICATORCURRENT, INDICATOR_CHAR_ADDED)
            self.SendScintilla(self.SCI_INDICATORCLEARRANGE, 0, length)
            self.SendScintilla(self.SCI_SETINDICATORCURRENT, INDICATOR_CHAR_DELETED)
            self.SendScintilla(self.SCI_INDICATORCLEARRANGE, 0, length)
            self.SendScintilla(self.SCI_SETINDICATORCURRENT, INDICATOR_CHAR_CHANGED)
            self.SendScintilla(self.SCI_INDICATORCLEARRANGE, 0, length)

    def apply_indicator(self, indicator: int, start_pos: int, length: int):
        """Apply an indicator to a range of characters.

        Args:
            indicator: Indicator number (INDICATOR_CHAR_ADDED, etc.)
            start_pos: Starting character position (byte offset)
            length: Number of characters to highlight
        """
        if length > 0:
            self.SendScintilla(self.SCI_SETINDICATORCURRENT, indicator)
            self.SendScintilla(self.SCI_INDICATORFILLRANGE, start_pos, length)

    def set_lexer_for_file(self, file_path: str):
        """
        Set syntax highlighting lexer based on file extension.

        Args:
            file_path: Path to the file (used to determine extension)
        """
        import os

        ext = os.path.splitext(file_path)[1].lower()

        lexer_class = LEXER_MAP.get(ext)
        if lexer_class:
            lexer = lexer_class(self)
            # Use the same configured editor font as the editor
            font = get_editor_font()
            lexer.setFont(font)

            # Apply theme-aware colors to the lexer
            if is_dark_theme():
                self._apply_dark_lexer_colors(lexer)
            else:
                # Light theme - use lexer defaults with our paper color
                lexer.setPaper(self._get_paper_color())

            self.setLexer(lexer)
        else:
            # No lexer for this extension - use plain text
            self.setLexer(None)
            # Set default text color for plain text in dark mode
            if is_dark_theme():
                self.setColor(QColor("#D4D4D4"))

        # Re-apply reference background if this is a reference panel
        # (lexer setting can override the background colors)
        if getattr(self, "_is_reference_panel", False):
            self._apply_reference_background_to_all_styles()

    def _apply_dark_lexer_colors(self, lexer):
        """
        Apply dark theme colors to all styles of a lexer.

        QScintilla lexers have numbered styles (0-127). Each lexer uses
        different style numbers for different syntax elements.
        We iterate through all possible styles and set dark-friendly colors.
        """
        # Set paper (background) color for all styles - use reference bg if set
        paper_color = self._get_paper_color()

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
            "class": QColor("#4EC9B0"),  # Teal for classes
            "decorator": QColor("#DCDCAA"),  # Yellow for decorators
            "type": QColor("#4EC9B0"),  # Teal for types
        }

        # Set default colors for all styles (0-127)
        for style in range(128):
            try:
                lexer.setPaper(paper_color, style)
                lexer.setColor(default_text, style)
            except Exception:
                pass  # Some styles may not exist

        # Set the default paper color
        lexer.setDefaultPaper(paper_color)
        lexer.setDefaultColor(default_text)

        # Apply specific colors based on lexer type
        # NOTE: elif chain intentional — each lexer has unique Scintilla style numbers,
        # a dict/registry would be less readable here (reviewed 2026-02)
        lexer_name = type(lexer).__name__

        if "Python" in lexer_name:
            # QsciLexerPython style numbers
            lexer.setColor(dark_colors["comment"], 1)  # Comment
            lexer.setColor(dark_colors["number"], 2)  # Number
            lexer.setColor(dark_colors["string"], 3)  # Double-quoted string
            lexer.setColor(dark_colors["string"], 4)  # Single-quoted string
            lexer.setColor(dark_colors["keyword"], 5)  # Keyword
            lexer.setColor(dark_colors["string"], 6)  # Triple single-quoted string
            lexer.setColor(dark_colors["string"], 7)  # Triple double-quoted string
            lexer.setColor(dark_colors["function"], 8)  # Class name
            lexer.setColor(dark_colors["function"], 9)  # Function/method name
            lexer.setColor(dark_colors["operator"], 10)  # Operator
            lexer.setColor(dark_colors["identifier"], 11)  # Identifier
            lexer.setColor(dark_colors["comment"], 12)  # Comment block
            lexer.setColor(dark_colors["string"], 13)  # Unclosed string
            lexer.setColor(dark_colors["decorator"], 15)  # Decorator

        elif "JavaScript" in lexer_name or "Java" in lexer_name:
            # JavaScript/Java style numbers (similar to C++)
            lexer.setColor(dark_colors["comment"], 1)  # Comment
            lexer.setColor(dark_colors["comment"], 2)  # Line comment
            lexer.setColor(dark_colors["comment"], 3)  # Doc comment
            lexer.setColor(dark_colors["number"], 4)  # Number
            lexer.setColor(dark_colors["keyword"], 5)  # Keyword
            lexer.setColor(dark_colors["string"], 6)  # String
            lexer.setColor(dark_colors["string"], 7)  # Character
            lexer.setColor(dark_colors["operator"], 10)  # Operator
            lexer.setColor(dark_colors["identifier"], 11)  # Identifier

        elif "CPP" in lexer_name:
            # C/C++ style numbers
            lexer.setColor(dark_colors["comment"], 1)  # Comment
            lexer.setColor(dark_colors["comment"], 2)  # Line comment
            lexer.setColor(dark_colors["comment"], 3)  # Doc comment
            lexer.setColor(dark_colors["number"], 4)  # Number
            lexer.setColor(dark_colors["keyword"], 5)  # Keyword
            lexer.setColor(dark_colors["string"], 6)  # String
            lexer.setColor(dark_colors["string"], 7)  # Character
            lexer.setColor(dark_colors["operator"], 10)  # Operator
            lexer.setColor(dark_colors["identifier"], 11)  # Identifier
            lexer.setColor(QColor("#C586C0"), 9)  # Preprocessor (purple)

        elif "JSON" in lexer_name:
            # JSON style numbers
            lexer.setColor(default_text, 0)  # Default
            lexer.setColor(dark_colors["number"], 1)  # Number
            lexer.setColor(dark_colors["string"], 2)  # String
            lexer.setColor(dark_colors["string"], 3)  # Unclosed string
            lexer.setColor(dark_colors["keyword"], 4)  # Property
            lexer.setColor(dark_colors["string"], 5)  # Escape sequence
            lexer.setColor(dark_colors["comment"], 6)  # Line comment
            lexer.setColor(dark_colors["comment"], 7)  # Block comment
            lexer.setColor(dark_colors["operator"], 8)  # Operator
            lexer.setColor(QColor("#569CD6"), 9)  # IRI
            lexer.setColor(QColor("#569CD6"), 11)  # Keyword (true/false/null)

        elif "YAML" in lexer_name:
            # YAML style numbers
            lexer.setColor(default_text, 0)  # Default
            lexer.setColor(dark_colors["comment"], 1)  # Comment
            lexer.setColor(dark_colors["identifier"], 2)  # Identifier
            lexer.setColor(dark_colors["keyword"], 3)  # Keyword
            lexer.setColor(dark_colors["number"], 4)  # Number
            lexer.setColor(dark_colors["string"], 5)  # Reference
            lexer.setColor(dark_colors["string"], 6)  # Document delimiter
            lexer.setColor(dark_colors["string"], 7)  # Text block marker
            lexer.setColor(dark_colors["operator"], 9)  # Operator

        elif "HTML" in lexer_name or "XML" in lexer_name:
            # HTML/XML style numbers
            lexer.setColor(default_text, 0)  # Default
            lexer.setColor(dark_colors["keyword"], 1)  # Tag
            lexer.setColor(dark_colors["keyword"], 2)  # Unknown tag
            lexer.setColor(dark_colors["identifier"], 3)  # Attribute
            lexer.setColor(dark_colors["identifier"], 4)  # Unknown attribute
            lexer.setColor(dark_colors["number"], 5)  # Number
            lexer.setColor(dark_colors["string"], 6)  # Double-quoted string
            lexer.setColor(dark_colors["string"], 7)  # Single-quoted string
            lexer.setColor(dark_colors["comment"], 9)  # Comment

        elif "CSS" in lexer_name:
            # CSS style numbers
            lexer.setColor(default_text, 0)  # Default
            lexer.setColor(dark_colors["keyword"], 1)  # Tag
            lexer.setColor(dark_colors["class"], 2)  # Class selector
            lexer.setColor(dark_colors["identifier"], 3)  # Pseudo class
            lexer.setColor(dark_colors["identifier"], 6)  # Attribute
            lexer.setColor(dark_colors["string"], 13)  # Single-quoted string
            lexer.setColor(dark_colors["string"], 14)  # Double-quoted string
            lexer.setColor(dark_colors["comment"], 9)  # Comment

        elif "Bash" in lexer_name:
            # Bash style numbers
            lexer.setColor(default_text, 0)  # Default
            lexer.setColor(QColor("#FF79C6"), 1)  # Error (pink)
            lexer.setColor(dark_colors["comment"], 2)  # Comment
            lexer.setColor(dark_colors["number"], 3)  # Number
            lexer.setColor(dark_colors["keyword"], 4)  # Keyword
            lexer.setColor(dark_colors["string"], 5)  # String double-quoted
            lexer.setColor(dark_colors["string"], 6)  # String single-quoted
            lexer.setColor(dark_colors["operator"], 7)  # Operator
            lexer.setColor(dark_colors["identifier"], 8)  # Identifier
            lexer.setColor(QColor("#9CDCFE"), 9)  # Scalar (variable)
            lexer.setColor(dark_colors["string"], 12)  # Here doc delimiter
            lexer.setColor(dark_colors["string"], 13)  # Here doc

        elif "Markdown" in lexer_name:
            # Markdown style numbers
            lexer.setColor(default_text, 0)  # Default
            lexer.setColor(dark_colors["keyword"], 1)  # Header
            lexer.setColor(dark_colors["keyword"], 2)  # Header 2
            lexer.setColor(dark_colors["keyword"], 3)  # Header 3
            lexer.setColor(dark_colors["keyword"], 4)  # Header 4
            lexer.setColor(dark_colors["keyword"], 5)  # Header 5
            lexer.setColor(dark_colors["keyword"], 6)  # Header 6
            lexer.setColor(QColor("#CE9178"), 7)  # Pre-char
            lexer.setColor(dark_colors["string"], 17)  # Code block

    # -------------------------------------------------------------------------
    # Visual Feedback
    # -------------------------------------------------------------------------

    # Indicator for flash highlight (use a high number to avoid conflicts)
    INDICATOR_FLASH = 15

    def flash_lines(self, start_line: int, end_line: int, duration_ms: int = 300):
        """
        Flash highlight the specified lines briefly to show an action occurred.

        Args:
            start_line: First line to highlight (0-based)
            end_line: Last line (exclusive)
            duration_ms: How long to show the highlight
        """
        if start_line >= end_line or start_line < 0:
            return

        # Setup flash indicator
        self.indicatorDefine(QsciScintilla.IndicatorStyle.FullBoxIndicator, self.INDICATOR_FLASH)

        # Use a bright color that's visible in both themes
        if is_dark_theme():
            flash_color = QColor(100, 180, 100, 180)  # Semi-transparent green
        else:
            flash_color = QColor(180, 255, 180, 200)  # Light green

        self.setIndicatorForegroundColor(flash_color, self.INDICATOR_FLASH)
        self.SendScintilla(self.SCI_INDICSETALPHA, self.INDICATOR_FLASH, 100)
        self.SendScintilla(self.SCI_INDICSETOUTLINEALPHA, self.INDICATOR_FLASH, 200)

        # Apply indicator to the lines
        self.SendScintilla(self.SCI_SETINDICATORCURRENT, self.INDICATOR_FLASH)

        for line in range(start_line, min(end_line, self.lines())):
            start_pos = self.positionFromLineIndex(line, 0)
            end_pos = (
                self.positionFromLineIndex(line + 1, 0)
                if line + 1 < self.lines()
                else self.length()
            )
            length = end_pos - start_pos
            self.SendScintilla(self.SCI_INDICATORFILLRANGE, start_pos, length)

        # Schedule removal of the highlight
        QTimer.singleShot(duration_ms, lambda: self._clear_flash(start_line, end_line))

    def _clear_flash(self, start_line: int, end_line: int):
        """Remove the flash highlight from the specified lines."""
        self.SendScintilla(self.SCI_SETINDICATORCURRENT, self.INDICATOR_FLASH)

        for line in range(start_line, min(end_line, self.lines())):
            start_pos = self.positionFromLineIndex(line, 0)
            end_pos = (
                self.positionFromLineIndex(line + 1, 0)
                if line + 1 < self.lines()
                else self.length()
            )
            length = end_pos - start_pos
            self.SendScintilla(self.SCI_INDICATORCLEARRANGE, start_pos, length)

    # -------------------------------------------------------------------------
    # Tooltip Support
    # -------------------------------------------------------------------------

    def set_line_origin_tooltip_callback(self, callback):
        """Set callback function for getting line origin tooltip text.

        The callback should accept a display line number and return
        a tooltip string or None if no tooltip should be shown.

        Args:
            callback: Callable that takes display_line (int) and returns str or None
        """
        self._get_line_origin_tooltip = callback

    def event(self, event):
        """Handle events including tooltip requests."""
        from PyQt6.QtCore import QEvent
        from PyQt6.QtWidgets import QToolTip

        if event.type() == QEvent.Type.ToolTip:
            # Get line at cursor position
            pos = event.pos()
            line = self.lineAt(pos)

            if line >= 0 and self._get_line_origin_tooltip:
                tooltip_text = self._get_line_origin_tooltip(line)
                if tooltip_text:
                    QToolTip.showText(event.globalPos(), tooltip_text, self)
                    return True
                else:
                    QToolTip.hideText()

        return super().event(event)
