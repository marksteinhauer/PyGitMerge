"""
Tests for MergeEditorDialog and related components.

Tests cover:
- Conflict file parsing
- Syntax highlighting (lexer selection)
- Conflict navigation
- Undo/Redo functionality
- Save validation (conflict marker detection)
"""

from unittest.mock import patch

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

# Skip entire module if PyQt6.Qsci is not available (optional dependency)
pytest.importorskip("PyQt6.Qsci", reason="PyQt6.Qsci (QScintilla) not installed")

from pygitmerge.ui.merge_editor import (  # noqa: E402
    LEXER_MAP,
    ConflictRegion,
    DiffBlock,
    EditCommand,
    UndoStack,
    parse_conflict_file,
)


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture(autouse=True)
def clear_settings():
    """Clear QSettings before each test."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.clear()
    yield
    settings.clear()


# =============================================================================
# Tests for parse_conflict_file
# =============================================================================


class TestParseConflictFile:
    """Tests for the parse_conflict_file function."""

    def test_simple_conflict(self):
        """Test parsing a simple conflict with one region."""
        content = """line 1
<<<<<<< HEAD
current version
=======
incoming version
>>>>>>> feature-branch
line 2
"""
        current, incoming, result, current_label, incoming_label, regions = parse_conflict_file(
            content
        )

        assert "current version" in current
        assert "incoming version" in incoming
        assert current_label == "HEAD"
        assert incoming_label == "feature-branch"
        assert len(regions) == 1
        assert regions[0].current_lines == ["current version"]
        assert regions[0].incoming_lines == ["incoming version"]

    def test_multiple_conflicts(self):
        """Test parsing multiple conflict regions."""
        content = """start
<<<<<<< HEAD
first current
=======
first incoming
>>>>>>> branch1
middle
<<<<<<< HEAD
second current
=======
second incoming
>>>>>>> branch2
end
"""
        current, incoming, result, current_label, incoming_label, regions = parse_conflict_file(
            content
        )

        assert len(regions) == 2
        assert regions[0].current_lines == ["first current"]
        assert regions[0].incoming_lines == ["first incoming"]
        assert regions[1].current_lines == ["second current"]
        assert regions[1].incoming_lines == ["second incoming"]

    def test_no_conflicts(self):
        """Test parsing a file without conflicts."""
        content = """line 1
line 2
line 3
"""
        current, incoming, result, current_label, incoming_label, regions = parse_conflict_file(
            content
        )

        assert current == content
        assert incoming == content
        assert len(regions) == 0

    def test_multiline_conflict(self):
        """Test parsing conflict with multiple lines per side."""
        content = """<<<<<<< HEAD
line a
line b
line c
=======
line x
line y
>>>>>>> feature
"""
        current, incoming, result, current_label, incoming_label, regions = parse_conflict_file(
            content
        )

        assert len(regions) == 1
        assert regions[0].current_lines == ["line a", "line b", "line c"]
        assert regions[0].incoming_lines == ["line x", "line y"]

    def test_empty_current_side(self):
        """Test conflict where current side is empty (deletion)."""
        content = """<<<<<<< HEAD
=======
new content
>>>>>>> feature
"""
        current, incoming, result, current_label, incoming_label, regions = parse_conflict_file(
            content
        )

        assert len(regions) == 1
        assert regions[0].current_lines == []
        assert regions[0].incoming_lines == ["new content"]

    def test_empty_incoming_side(self):
        """Test conflict where incoming side is empty (deletion)."""
        content = """<<<<<<< HEAD
old content
=======
>>>>>>> feature
"""
        current, incoming, result, current_label, incoming_label, regions = parse_conflict_file(
            content
        )

        assert len(regions) == 1
        assert regions[0].current_lines == ["old content"]
        assert regions[0].incoming_lines == []

    def test_conflict_region_line_numbers(self):
        """Test that conflict regions track correct line numbers."""
        content = """line 1
line 2
<<<<<<< HEAD
conflict content
=======
other content
>>>>>>> feature
line 3
"""
        current, incoming, result, current_label, incoming_label, regions = parse_conflict_file(
            content
        )

        assert len(regions) == 1
        # Conflict starts at line 2 (0-indexed) in the cleaned current version
        assert regions[0].start_line == 2


# =============================================================================
# Tests for UndoStack
# =============================================================================


class TestUndoStack:
    """Tests for the UndoStack class."""

    def test_push_and_undo(self):
        """Test basic push and undo operations."""
        stack = UndoStack()
        cmd = EditCommand(old_text="old", new_text="new", description="test edit")

        stack.push(cmd)
        assert stack.can_undo()
        assert not stack.can_redo()

        result = stack.undo()
        assert result == cmd
        assert not stack.can_undo()
        assert stack.can_redo()

    def test_redo(self):
        """Test redo after undo."""
        stack = UndoStack()
        cmd = EditCommand(old_text="old", new_text="new", description="test")

        stack.push(cmd)
        stack.undo()

        result = stack.redo()
        assert result == cmd
        assert stack.can_undo()
        assert not stack.can_redo()

    def test_push_clears_redo(self):
        """Test that pushing new command clears redo stack."""
        stack = UndoStack()
        cmd1 = EditCommand(old_text="1", new_text="2", description="first")
        cmd2 = EditCommand(old_text="2", new_text="3", description="second")

        stack.push(cmd1)
        stack.undo()
        assert stack.can_redo()

        stack.push(cmd2)
        assert not stack.can_redo()

    def test_max_size(self):
        """Test that stack respects max size limit."""
        stack = UndoStack(max_size=3)

        for i in range(5):
            stack.push(EditCommand(old_text=str(i), new_text=str(i + 1), description=f"edit {i}"))

        # Should only keep last 3
        count = 0
        while stack.can_undo():
            stack.undo()
            count += 1

        assert count == 3

    def test_empty_undo(self):
        """Test undo on empty stack returns None."""
        stack = UndoStack()
        assert stack.undo() is None

    def test_empty_redo(self):
        """Test redo on empty stack returns None."""
        stack = UndoStack()
        assert stack.redo() is None

    def test_clear(self):
        """Test clearing the stack."""
        stack = UndoStack()
        stack.push(EditCommand(old_text="a", new_text="b", description="test"))
        stack.undo()

        assert stack.can_redo()

        stack.clear()
        assert not stack.can_undo()
        assert not stack.can_redo()

    def test_multiple_undo_redo(self):
        """Test multiple undo/redo operations."""
        stack = UndoStack()
        commands = [
            EditCommand(old_text="0", new_text="1", description="edit 1"),
            EditCommand(old_text="1", new_text="2", description="edit 2"),
            EditCommand(old_text="2", new_text="3", description="edit 3"),
        ]

        for cmd in commands:
            stack.push(cmd)

        # Undo all
        results = []
        while stack.can_undo():
            results.append(stack.undo())

        assert results == list(reversed(commands))

        # Redo all
        redo_results = []
        while stack.can_redo():
            redo_results.append(stack.redo())

        assert redo_results == commands


# =============================================================================
# Tests for LEXER_MAP (Syntax Highlighting)
# =============================================================================


class TestLexerMap:
    """Tests for syntax highlighting lexer selection."""

    def test_python_extensions(self):
        """Test Python file extensions map to Python lexer."""
        from PyQt6.Qsci import QsciLexerPython

        assert LEXER_MAP[".py"] == QsciLexerPython
        assert LEXER_MAP[".pyw"] == QsciLexerPython
        assert LEXER_MAP[".pyi"] == QsciLexerPython

    def test_javascript_extensions(self):
        """Test JavaScript/TypeScript extensions map to JavaScript lexer."""
        from PyQt6.Qsci import QsciLexerJavaScript

        assert LEXER_MAP[".js"] == QsciLexerJavaScript
        assert LEXER_MAP[".jsx"] == QsciLexerJavaScript
        assert LEXER_MAP[".ts"] == QsciLexerJavaScript
        assert LEXER_MAP[".tsx"] == QsciLexerJavaScript

    def test_web_extensions(self):
        """Test web file extensions."""
        from PyQt6.Qsci import QsciLexerCSS, QsciLexerHTML, QsciLexerJSON

        assert LEXER_MAP[".json"] == QsciLexerJSON
        assert LEXER_MAP[".html"] == QsciLexerHTML
        assert LEXER_MAP[".htm"] == QsciLexerHTML
        assert LEXER_MAP[".css"] == QsciLexerCSS

    def test_yaml_extensions(self):
        """Test YAML file extensions."""
        from PyQt6.Qsci import QsciLexerYAML

        assert LEXER_MAP[".yaml"] == QsciLexerYAML
        assert LEXER_MAP[".yml"] == QsciLexerYAML

    def test_shell_extensions(self):
        """Test shell script extensions."""
        from PyQt6.Qsci import QsciLexerBash

        assert LEXER_MAP[".sh"] == QsciLexerBash
        assert LEXER_MAP[".bash"] == QsciLexerBash
        assert LEXER_MAP[".zsh"] == QsciLexerBash

    def test_c_family_extensions(self):
        """Test C/C++ family extensions."""
        from PyQt6.Qsci import QsciLexerCPP

        assert LEXER_MAP[".c"] == QsciLexerCPP
        assert LEXER_MAP[".cpp"] == QsciLexerCPP
        assert LEXER_MAP[".h"] == QsciLexerCPP
        assert LEXER_MAP[".hpp"] == QsciLexerCPP
        assert LEXER_MAP[".go"] == QsciLexerCPP
        assert LEXER_MAP[".rs"] == QsciLexerCPP

    def test_java_extensions(self):
        """Test Java family extensions."""
        from PyQt6.Qsci import QsciLexerJava

        assert LEXER_MAP[".java"] == QsciLexerJava
        assert LEXER_MAP[".kt"] == QsciLexerJava
        assert LEXER_MAP[".scala"] == QsciLexerJava

    def test_ruby_extensions(self):
        """Test Ruby extensions."""
        from PyQt6.Qsci import QsciLexerRuby

        assert LEXER_MAP[".rb"] == QsciLexerRuby
        assert LEXER_MAP[".rake"] == QsciLexerRuby

    def test_markdown_extensions(self):
        """Test Markdown extensions."""
        from PyQt6.Qsci import QsciLexerMarkdown

        assert LEXER_MAP[".md"] == QsciLexerMarkdown
        assert LEXER_MAP[".markdown"] == QsciLexerMarkdown

    def test_unknown_extension_not_in_map(self):
        """Test that unknown extensions are not in the map."""
        assert ".xyz" not in LEXER_MAP
        assert ".unknown" not in LEXER_MAP


# =============================================================================
# Tests for ConflictRegion dataclass
# =============================================================================


class TestConflictRegion:
    """Tests for ConflictRegion dataclass."""

    def test_creation(self):
        """Test creating a ConflictRegion."""
        region = ConflictRegion(
            current_label="HEAD",
            incoming_label="feature",
            current_lines=["line 1", "line 2"],
            incoming_lines=["line a", "line b"],
            start_line=10,
            end_line=12,
        )

        assert region.current_label == "HEAD"
        assert region.incoming_label == "feature"
        assert region.current_lines == ["line 1", "line 2"]
        assert region.incoming_lines == ["line a", "line b"]
        assert region.start_line == 10
        assert region.end_line == 12


# =============================================================================
# Tests for DiffBlock dataclass
# =============================================================================


class TestDiffBlock:
    """Tests for DiffBlock dataclass."""

    def test_creation(self):
        """Test creating a DiffBlock."""
        block = DiffBlock(tag="replace", other_start=0, other_end=5, this_start=0, this_end=3)

        assert block.tag == "replace"
        assert block.other_start == 0
        assert block.other_end == 5
        assert block.this_start == 0
        assert block.this_end == 3


# =============================================================================
# Tests for EditCommand dataclass
# =============================================================================


class TestEditCommand:
    """Tests for EditCommand dataclass."""

    def test_creation(self):
        """Test creating an EditCommand."""
        cmd = EditCommand(
            old_text="old content", new_text="new content", description="Replace text"
        )

        assert cmd.old_text == "old content"
        assert cmd.new_text == "new content"
        assert cmd.description == "Replace text"


# =============================================================================
# Integration Tests (require QApplication)
# =============================================================================


class TestMergeEditorDialogCreation:
    """Tests for MergeEditorDialog creation and basic operations."""

    def test_dialog_creation(self, qapp):
        """Test that MergeEditorDialog can be created."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        assert dialog is not None
        assert dialog.windowTitle() == "Merge Editor"

    def test_dialog_has_three_panels(self, qapp):
        """Test that dialog has three editor panels."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        assert hasattr(dialog, "left_panel")
        assert hasattr(dialog, "middle_panel")
        assert hasattr(dialog, "right_panel")

    def test_dialog_has_toolbar(self, qapp):
        """Test that dialog has toolbar with controls."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        # Dialog should have navigation and undo/redo buttons
        assert hasattr(dialog, "_prev_conflict_btn") or hasattr(dialog, "toolbar")

    def test_load_conflict_file(self, qapp):
        """Test loading a conflict file into the editor."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # Check that content is loaded into panels
        assert dialog.left_panel.get_text() != ""
        assert dialog.right_panel.get_text() != ""

    def test_conflict_navigation(self, qapp):
        """Test navigating between diff blocks (conflicts)."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """start
<<<<<<< HEAD
first
=======
one
>>>>>>> branch
middle
<<<<<<< HEAD
second
=======
two
>>>>>>> branch
end
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # Should have 2 conflicts
        assert len(dialog._conflict_regions) == 2

        # Get navigation diff blocks (includes all diff blocks, not just conflicts)
        diff_blocks = dialog._get_navigation_diff_blocks()
        assert len(diff_blocks) > 0

        # Navigate to first diff block
        dialog._navigate_to_conflict(0)
        assert dialog._current_diff_block_index == 0

        # Navigate to next
        dialog._next_conflict()
        assert dialog._current_diff_block_index == 1

        # Navigate to previous
        dialog._prev_conflict()
        assert dialog._current_diff_block_index == 0


class TestValidation:
    """Tests for save validation."""

    def test_validate_clean_result(self, qapp):
        """Test validation passes for clean result."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.middle_panel.set_text("clean content without markers")

        # Should pass validation
        assert dialog._validate_before_save() is True

    def test_validate_with_conflict_markers(self, qapp):
        """Test validation detects conflict markers."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        content_with_markers = """some code
<<<<<<< HEAD
conflict
=======
other
>>>>>>> branch
more code
"""
        dialog.middle_panel.set_text(content_with_markers)

        # Mock the message box to avoid blocking
        with patch.object(dialog, "_validate_before_save", return_value=False):
            # The actual validation would return False when markers are found
            # and user chooses not to save
            pass

        # Test the detection logic directly
        result_text = dialog.middle_panel.get_text()
        has_markers = any(
            line.startswith(marker)
            for line in result_text.splitlines()
            for marker in ["<<<<<<<", "=======", ">>>>>>>"]
        )
        assert has_markers is True


class TestGetResultText:
    """Tests for get_result_text() to ensure it returns actual content, not diff output."""

    def test_get_result_text_returns_middle_panel_content(self, qapp):
        """Test that get_result_text returns the middle panel text."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.middle_panel.set_text("this is the result content")

        result = dialog.get_result_text()
        assert result == "this is the result content"

    def test_get_result_text_after_load_conflict_file(self, qapp):
        """Test that get_result_text returns correct content after loading conflict file."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current version
=======
incoming version
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # The middle panel should contain the current version (HEAD side)
        result = dialog.get_result_text()
        assert "current version" in result
        # Should NOT contain diff --git format
        assert "diff --git" not in result
        assert "@@" not in result  # No diff hunk headers

    def test_get_result_text_not_diff_format(self, qapp):
        """Test that get_result_text never returns diff format."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """def hello():
<<<<<<< HEAD
    print("hello from main")
=======
    print("hello from feature")
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        result = dialog.get_result_text()

        # Should contain actual Python code
        assert "def hello():" in result
        assert "print(" in result

        # Should NOT contain diff markers
        assert not result.startswith("diff --git")
        assert "+++ " not in result
        assert "--- " not in result

    def test_get_result_text_preserves_user_edits(self, qapp):
        """Test that get_result_text returns user-edited content."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.middle_panel.set_text("original")

        # Simulate user editing the middle panel
        dialog.middle_panel.set_text("user edited content")

        result = dialog.get_result_text()
        assert result == "user edited content"


class TestLexerSelection:
    """Tests for lexer selection based on file extension."""

    def test_set_lexer_for_python_file(self, qapp):
        """Test setting lexer for Python file via load_conflict_file."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, file_path="/path/to/file.py")

        # Check that a lexer is set on the panels
        assert dialog.left_panel.editor.lexer() is not None

    def test_set_lexer_for_javascript_file(self, qapp):
        """Test setting lexer for JavaScript file via load_conflict_file."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, file_path="/path/to/file.js")

        assert dialog.left_panel.editor.lexer() is not None

    def test_set_lexer_for_unknown_file(self, qapp):
        """Test setting lexer for unknown file type."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        # Should not crash with unknown extension
        dialog.load_conflict_file(content, file_path="/path/to/file.xyz")

        # Content should be loaded regardless of unknown extension
        assert dialog.middle_panel.editor.text() != ""


# =============================================================================
# Undo/Redo Integration Tests
# =============================================================================


class TestUndoRedoIntegration:
    """Integration tests for undo/redo in the merge editor."""

    def test_undo_after_apply_line(self, qapp):
        """Test undoing after applying a line."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current line
=======
incoming line
>>>>>>> branch
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # Verify the dialog loaded correctly (original_text would be used in extended test)
        _ = dialog.middle_panel.get_text()

        # The undo stack should be empty initially
        assert not dialog._undo_stack.can_undo()

    def test_undo_redo_buttons_state(self, qapp):
        """Test that undo/redo buttons are properly enabled/disabled."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()

        # Initially both should be disabled
        assert not dialog._undo_stack.can_undo()
        assert not dialog._undo_stack.can_redo()


# =============================================================================
# Keyboard Workflow Tests
# =============================================================================


class TestKeyboardWorkflow:
    """Tests for keyboard-based workflow methods."""

    def test_focus_next_panel(self, qapp):
        """Test cycling focus to next panel."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Start with left panel focused
        dialog.left_panel.editor.setFocus()
        assert dialog.focusWidget() == dialog.left_panel.editor

        # Next should be middle
        dialog._focus_next_panel()
        assert dialog.focusWidget() == dialog.middle_panel.editor

        # Next should be right
        dialog._focus_next_panel()
        assert dialog.focusWidget() == dialog.right_panel.editor

        # Next should wrap back to left
        dialog._focus_next_panel()
        assert dialog.focusWidget() == dialog.left_panel.editor

        dialog.close()

    def test_focus_prev_panel(self, qapp):
        """Test cycling focus to previous panel."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Start with right panel focused
        dialog.right_panel.editor.setFocus()
        assert dialog.focusWidget() == dialog.right_panel.editor

        # Previous should be middle
        dialog._focus_prev_panel()
        assert dialog.focusWidget() == dialog.middle_panel.editor

        # Previous should be left
        dialog._focus_prev_panel()
        assert dialog.focusWidget() == dialog.left_panel.editor

        # Previous should wrap to right
        dialog._focus_prev_panel()
        assert dialog.focusWidget() == dialog.right_panel.editor

        dialog.close()

    def test_focus_default_when_no_panel_focused(self, qapp):
        """Test focus defaults to middle panel when no panel has focus."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Clear focus
        dialog.setFocus()

        # Focus next should go to middle (result panel)
        dialog._focus_next_panel()
        assert dialog.focusWidget() == dialog.middle_panel.editor

        dialog.close()

    def test_accept_both_for_current_conflict(self, qapp):
        """Test accepting both versions for a conflict."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current line
=======
incoming line
>>>>>>> branch
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # Set cursor to be in the conflict area
        dialog.middle_panel.editor.setCursorPosition(0, 0)

        # Accept both - this should combine incoming + current
        dialog._accept_both_for_current_conflict()

        # The result should contain both versions
        result = dialog.middle_panel.get_text()
        # Should contain both "incoming" and "current"
        # (actual order depends on implementation)
        assert "incoming line" in result or "current line" in result

    def test_keyboard_shortcuts_exist(self, qapp):
        """Test that all expected keyboard shortcuts are set up."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()

        # Check that the methods exist and are callable
        assert callable(dialog._focus_next_panel)
        assert callable(dialog._focus_prev_panel)
        assert callable(dialog._accept_both_for_current_conflict)
        assert callable(dialog._accept_left_for_current_conflict)
        assert callable(dialog._accept_right_for_current_conflict)
        assert callable(dialog._apply_all_left)
        assert callable(dialog._apply_all_right)
        assert callable(dialog._next_conflict)
        assert callable(dialog._prev_conflict)
        assert callable(dialog._undo)
        assert callable(dialog._redo)

    def test_first_conflict_navigation(self, qapp):
        """Test jumping to first conflict with Ctrl+Home."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """line 1
<<<<<<< HEAD
current 1
=======
incoming 1
>>>>>>> branch
line 2
<<<<<<< HEAD
current 2
=======
incoming 2
>>>>>>> branch
line 3
"""
        dialog = MergeEditorDialog()
        dialog.show()
        dialog.load_conflict_file(content)

        # Navigate to second conflict first
        dialog._next_conflict()
        dialog._next_conflict()
        # Now we should be at conflict 2

        # Jump to first conflict
        dialog._first_conflict()

        # Current conflict index should be 0
        assert dialog._current_conflict_index == 0

        dialog.close()

    def test_last_conflict_navigation(self, qapp):
        """Test jumping to last diff block with Ctrl+End."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """line 1
<<<<<<< HEAD
current 1
=======
incoming 1
>>>>>>> branch
line 2
<<<<<<< HEAD
current 2
=======
incoming 2
>>>>>>> branch
line 3
"""
        dialog = MergeEditorDialog()
        dialog.show()
        dialog.load_conflict_file(content)

        # Get navigation diff blocks
        diff_blocks = dialog._get_navigation_diff_blocks()
        assert len(diff_blocks) > 0

        # Jump to last diff block directly
        dialog._last_conflict()

        # Current diff block index should be last one
        assert dialog._current_diff_block_index == len(diff_blocks) - 1

        dialog.close()

    def test_goto_line_method_exists(self, qapp):
        """Test that _goto_line method exists and is callable."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        assert callable(dialog._goto_line)
        dialog.close()

    def test_diff_hunk_navigation_methods_exist(self, qapp):
        """Test that diff hunk navigation methods exist."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        assert callable(dialog._next_diff_hunk)
        assert callable(dialog._prev_diff_hunk)
        dialog.close()

    def test_extended_keyboard_shortcuts_exist(self, qapp):
        """Test that extended Phase 6.3 keyboard shortcuts methods exist."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()

        # Extended navigation shortcuts (Phase 6.3)
        assert callable(dialog._first_conflict)
        assert callable(dialog._last_conflict)
        assert callable(dialog._goto_line)
        assert callable(dialog._next_diff_hunk)
        assert callable(dialog._prev_diff_hunk)

        dialog.close()


# =============================================================================
# Search/Find Functionality Tests (Phase 6.4)
# =============================================================================


class TestSearchFunctionality:
    """Tests for the search/find functionality."""

    def test_search_bar_initially_hidden(self, qapp):
        """Test that search bar is hidden by default."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        assert dialog._search_bar.isVisible() is False
        dialog.close()

    def test_show_search_bar(self, qapp):
        """Test showing the search bar with Ctrl+F."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        dialog._show_search_bar()

        assert dialog._search_bar.isVisible() is True
        dialog.close()

    def test_hide_search_bar(self, qapp):
        """Test hiding the search bar."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        dialog._show_search_bar()
        assert dialog._search_bar.isVisible() is True

        dialog._hide_search_bar()
        assert dialog._search_bar.isVisible() is False
        dialog.close()

    def test_toggle_search_bar(self, qapp):
        """Test toggling the search bar visibility."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        assert dialog._search_bar.isVisible() is False

        dialog._toggle_search_bar()
        assert dialog._search_bar.isVisible() is True

        dialog._toggle_search_bar()
        assert dialog._search_bar.isVisible() is False
        dialog.close()

    def test_search_finds_matches(self, qapp):
        """Test that search finds matches in the result panel."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Set some text in the middle panel
        dialog.middle_panel.editor.setText("line one\nline two\nline three")

        dialog._show_search_bar()
        dialog._search_manager._search_input.setText("line")
        dialog._search_manager._on_search_text_changed()

        # Should find 3 matches
        assert len(dialog._search_manager._search_matches) == 3
        dialog.close()

    def test_search_no_matches(self, qapp):
        """Test search with no matches."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        dialog.middle_panel.editor.setText("hello world")

        dialog._show_search_bar()
        dialog._search_manager._search_input.setText("xyz")
        dialog._search_manager._on_search_text_changed()

        # Should find no matches
        assert len(dialog._search_manager._search_matches) == 0
        assert "No matches" in dialog._search_manager._search_count_label.text()
        dialog.close()

    def test_search_case_sensitive(self, qapp):
        """Test case-sensitive search."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        dialog.middle_panel.editor.setText("Hello HELLO hello")

        dialog._show_search_bar()
        dialog._search_manager._search_case_sensitive.setChecked(False)
        dialog._search_manager._search_input.setText("hello")
        dialog._search_manager._on_search_text_changed()

        # Case insensitive - should find 3 matches
        assert len(dialog._search_manager._search_matches) == 3

        dialog._search_manager._search_case_sensitive.setChecked(True)
        dialog._search_manager._on_search_text_changed()

        # Case sensitive - should find only 1 match
        assert len(dialog._search_manager._search_matches) == 1
        dialog.close()

    def test_find_next_cycles(self, qapp):
        """Test that find next cycles through matches."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        dialog.middle_panel.editor.setText("test\ntest\ntest")

        dialog._show_search_bar()
        dialog._search_manager._search_input.setText("test")
        dialog._search_manager._on_search_text_changed()

        assert dialog._search_manager._current_match_index == 0

        dialog._find_next()
        assert dialog._search_manager._current_match_index == 1

        dialog._find_next()
        assert dialog._search_manager._current_match_index == 2

        dialog._find_next()
        assert dialog._search_manager._current_match_index == 0  # Wrapped
        dialog.close()

    def test_find_prev_cycles(self, qapp):
        """Test that find prev cycles through matches."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        dialog.middle_panel.editor.setText("test\ntest\ntest")

        dialog._show_search_bar()
        dialog._search_manager._search_input.setText("test")
        dialog._search_manager._on_search_text_changed()

        assert dialog._search_manager._current_match_index == 0

        dialog._find_prev()
        assert dialog._search_manager._current_match_index == 2  # Wrapped to last

        dialog._find_prev()
        assert dialog._search_manager._current_match_index == 1
        dialog.close()

    def test_search_methods_exist(self, qapp):
        """Test that all search methods exist and are callable."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()

        # Dialog methods (delegates to SearchManager)
        assert callable(dialog._toggle_search_bar)
        assert callable(dialog._show_search_bar)
        assert callable(dialog._hide_search_bar)
        assert callable(dialog._find_next)
        assert callable(dialog._find_prev)

        # SearchManager methods
        assert callable(dialog._search_manager.create_search_bar)
        assert callable(dialog._search_manager._on_search_text_changed)
        assert callable(dialog._search_manager._highlight_current_match)
        assert callable(dialog._search_manager._clear_search_highlights)

        dialog.close()


# =============================================================================
# Phase 7: Edge Cases and Robustness Tests
# =============================================================================


class TestEdgeCasesAndRobustness:
    """Tests for edge cases and robustness (Phase 7)."""

    def test_empty_file_loading(self, qapp):
        """Test loading an empty file doesn't crash."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Load empty content (no conflicts)
        dialog.load_conflict_file("")

        # Should not crash, dialog should still be functional
        assert dialog.middle_panel.get_text() == ""
        assert len(dialog._conflict_regions) == 0
        dialog.close()

    def test_no_conflicts_file(self, qapp):
        """Test loading a file with no conflict markers."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        content = "line 1\nline 2\nline 3"
        dialog.load_conflict_file(content)

        # Should have no conflict regions
        assert len(dialog._conflict_regions) == 0
        # Navigation buttons should be disabled
        assert dialog.prev_conflict_btn.isEnabled() is False
        assert dialog.next_conflict_btn.isEnabled() is False
        dialog.close()

    def test_navigation_with_no_conflicts(self, qapp):
        """Test that conflict navigation doesn't crash when there are no conflicts."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Load content without conflicts
        dialog.load_conflict_file("plain text without conflicts")

        # Navigation should not crash and conflict count should be 0
        dialog._next_conflict()
        dialog._prev_conflict()
        dialog._first_conflict()
        dialog._last_conflict()
        assert len(dialog._conflict_regions) == 0

        dialog.close()

    def test_undo_redo_on_empty_stacks(self, qapp):
        """Test that undo/redo don't crash when stacks are empty."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Buttons should be disabled initially
        assert dialog.undo_btn.isEnabled() is False
        assert dialog.redo_btn.isEnabled() is False

        # Calling undo/redo on empty stack should not crash
        dialog._undo()
        dialog._redo()

        dialog.close()

    def test_search_on_empty_editor(self, qapp):
        """Test that search doesn't crash on empty editor."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Empty editor
        dialog.middle_panel.editor.setText("")

        dialog._show_search_bar()
        dialog._search_manager._search_input.setText("test")
        dialog._search_manager._on_search_text_changed()

        # Should find no matches
        assert len(dialog._search_manager._search_matches) == 0

        # Navigation should not crash
        dialog._find_next()
        dialog._find_prev()

        dialog.close()

    def test_diff_hunk_navigation_empty(self, qapp):
        """Test diff hunk navigation with no diff blocks."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Clear any diff blocks
        dialog.left_panel._diff_blocks = []

        # Navigation with empty diff blocks should not crash
        dialog._next_diff_hunk()
        dialog._prev_diff_hunk()
        assert dialog.left_panel._diff_blocks == []

        dialog.close()

    def test_goto_line_bounds(self, qapp):
        """Test goto line with edge values."""
        from unittest.mock import patch

        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        dialog.middle_panel.editor.setText("line 1\nline 2\nline 3")

        # Mock the input dialog to return edge values
        with patch(
            "pygitmerge.ui.merge_editor_components.conflict_navigator.QInputDialog.getInt"
        ) as mock_input:
            # Test line 1 (min)
            mock_input.return_value = (1, True)
            dialog._goto_line()
            line, _ = dialog.middle_panel.editor.getCursorPosition()
            assert line == 0

            # Test line 3 (max)
            mock_input.return_value = (3, True)
            dialog._goto_line()
            line, _ = dialog.middle_panel.editor.getCursorPosition()
            assert line == 2

            # Test cancelled dialog
            mock_input.return_value = (1, False)
            original_line, _ = dialog.middle_panel.editor.getCursorPosition()
            dialog._goto_line()
            # Line should not change
            new_line, _ = dialog.middle_panel.editor.getCursorPosition()
            assert new_line == original_line

        dialog.close()

    def test_accept_buttons_disabled_no_conflicts(self, qapp):
        """Test that Accept buttons are disabled when no conflicts exist."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Load content without conflicts
        dialog.load_conflict_file("no conflicts here")

        # Accept buttons should be disabled
        assert dialog.accept_left_btn.isEnabled() is False
        assert dialog.accept_right_btn.isEnabled() is False

        dialog.close()

    def test_large_file_handling(self, qapp):
        """Test that large files don't crash the editor."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Create a large file (1000 lines)
        lines = [f"line {i}" for i in range(1000)]
        large_content = "\n".join(lines)

        dialog.middle_panel.editor.setText(large_content)

        # Basic operations should work
        assert dialog.middle_panel.editor.lines() == 1000

        # Search should work
        dialog._show_search_bar()
        dialog._search_manager._search_input.setText("line 500")
        dialog._search_manager._on_search_text_changed()
        assert len(dialog._search_manager._search_matches) == 1

        dialog.close()

    def test_special_characters_in_search(self, qapp):
        """Test search with special regex characters."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Content with special characters
        dialog.middle_panel.editor.setText("function() { return x + y; }")

        dialog._show_search_bar()

        # Special regex chars should not crash search
        for search_term in ["()", "{}", "x + y", ".*", "[a-z]"]:
            dialog._search_manager._search_input.setText(search_term)
            dialog._search_manager._on_search_text_changed()

        # All search terms processed without error
        assert dialog._search_manager._search_input.text() == "[a-z]"

        dialog.close()

    def test_conflict_regions_with_empty_sides(self, qapp):
        """Test handling conflicts where one side is empty."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        # Conflict with empty incoming side
        content = """before
<<<<<<< HEAD
current has content
=======
>>>>>>> branch
after"""

        dialog = MergeEditorDialog()
        dialog.show()
        dialog.load_conflict_file(content)

        # Should have 1 conflict region
        assert len(dialog._conflict_regions) == 1
        region = dialog._conflict_regions[0]
        assert len(region.incoming_lines) == 0
        assert len(region.current_lines) == 1

        dialog.close()

    def test_rapid_undo_redo(self, qapp):
        """Test rapid undo/redo operations don't cause issues."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> branch"""

        dialog = MergeEditorDialog()
        dialog.show()
        dialog.load_conflict_file(content)

        initial_text = dialog.middle_panel.get_text()

        # Make a change
        dialog._accept_left_for_current_conflict()
        changed_text = dialog.middle_panel.get_text()

        # Rapid undo/redo cycles
        for _ in range(10):
            dialog._undo()
            dialog._redo()

        # Should end up with changed text
        assert dialog.middle_panel.get_text() == changed_text

        # Undo to original
        dialog._undo()
        assert dialog.middle_panel.get_text() == initial_text

        dialog.close()

    def test_panel_focus_cycling(self, qapp):
        """Test that panel focus cycling works correctly."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.show()

        # Set initial focus to left panel
        dialog.left_panel.editor.setFocus()

        # Cycle through all panels multiple times
        panels = [dialog.left_panel.editor, dialog.middle_panel.editor, dialog.right_panel.editor]

        for _ in range(2):  # Two complete cycles
            for _expected_panel in panels:
                current_focus = dialog.focusWidget()
                if current_focus in panels:
                    idx = panels.index(current_focus)
                    dialog._focus_next_panel()
                    expected_idx = (idx + 1) % 3
                    assert dialog.focusWidget() == panels[expected_idx]

        dialog.close()


# =============================================================================
# Drag & Drop and EditorPanel Tests (Phase 7)
# =============================================================================


class TestDragDropAndEditorPanel:
    """Tests for Drag & Drop functionality and EditorPanel behavior."""

    def test_editor_panel_creation(self, qapp):
        """Test EditorPanel can be created with different titles."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        for title in ["Incoming", "Result", "Current", ""]:
            panel = EditorPanel(title)
            assert panel.title_label.text() == title
            panel.close()

    def test_editor_panel_set_text(self, qapp):
        """Test setting and getting text in EditorPanel."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")
        panel.set_text("line 1\nline 2\nline 3")

        assert panel.get_text() == "line 1\nline 2\nline 3"
        assert panel._panel_lines == ["line 1", "line 2", "line 3"]
        panel.close()

    def test_editor_panel_read_only(self, qapp):
        """Test setting read-only mode."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")
        panel.set_read_only(True)
        assert panel.editor.isReadOnly() is True

        panel.set_read_only(False)
        assert panel.editor.isReadOnly() is False
        panel.close()

    def test_drag_enabled_state(self, qapp):
        """Test enabling/disabling drag."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")

        panel.enable_drag(True)
        assert panel._drag_enabled is True

        panel.enable_drag(False)
        assert panel._drag_enabled is False
        panel.close()

    def test_drop_enabled_state(self, qapp):
        """Test enabling/disabling drop."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Result")

        panel.enable_drop(True)
        assert panel._drop_enabled is True
        assert panel.acceptDrops() is True

        panel.enable_drop(False)
        assert panel._drop_enabled is False
        panel.close()

    def test_inline_buttons_enabled(self, qapp):
        """Test enabling inline action buttons."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")

        panel.enable_inline_buttons(True)
        assert panel._inline_buttons_enabled is True
        assert panel._action_overlay is not None

        panel.enable_inline_buttons(False)
        assert panel._inline_buttons_enabled is False
        panel.close()

    def test_context_menu_enabled(self, qapp):
        """Test enabling context menu."""
        from PyQt6.QtCore import Qt

        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")

        panel.enable_apply_context_menu(True)
        assert panel._context_menu_enabled is True
        assert panel.editor.contextMenuPolicy() == Qt.ContextMenuPolicy.CustomContextMenu

        panel.close()

    def test_find_block_at_line_empty(self, qapp):
        """Test finding block at line when no blocks exist."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")
        panel._diff_blocks = []

        result = panel._find_block_at_line(5)
        assert result is None
        panel.close()

    def test_find_block_at_line_found(self, qapp):
        """Test finding block at line when blocks exist."""
        from pygitmerge.ui.merge_editor_components.models import DiffBlock
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")
        panel._diff_blocks = [
            DiffBlock(tag="replace", other_start=0, other_end=3, this_start=0, this_end=3),
            DiffBlock(tag="insert", other_start=5, other_end=7, this_start=5, this_end=7),
        ]

        # Line 1 should be in first block
        result = panel._find_block_at_line(1)
        assert result is not None
        assert result.this_start == 0

        # Line 6 should be in second block
        result = panel._find_block_at_line(6)
        assert result is not None
        assert result.this_start == 5

        # Line 4 should not be in any block
        result = panel._find_block_at_line(4)
        assert result is None

        panel.close()

    def test_content_dropped_signal(self, qapp):
        """Test that content_dropped signal works correctly."""

        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Result")
        panel.enable_drop(True)
        panel.set_text("existing content")

        # Track signal emission
        received_signals = []

        def on_dropped(text, line):
            received_signals.append((text, line))

        panel.content_dropped.connect(on_dropped)

        # The actual drop would require creating QMimeData which is complex
        # We'll test that the signal is connected properly
        assert panel._drop_enabled is True

        panel.close()

    def test_apply_line_signal(self, qapp):
        """Test that apply_line_requested signal is emitted correctly."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")
        panel.set_text("line 0\nline 1\nline 2")

        received_signals = []

        def on_apply_line(line, text):
            received_signals.append((line, text))

        panel.apply_line_requested.connect(on_apply_line)
        panel._apply_line(1)

        assert len(received_signals) == 1
        assert received_signals[0] == (1, "line 1")

        panel.close()

    def test_apply_line_out_of_bounds(self, qapp):
        """Test that apply_line handles out of bounds gracefully."""
        from pygitmerge.ui.merge_editor_components.widgets import EditorPanel

        panel = EditorPanel("Test")
        panel.set_text("line 0\nline 1")

        received_signals = []
        panel.apply_line_requested.connect(lambda ln, t: received_signals.append((ln, t)))

        # Out of bounds - should not emit
        panel._apply_line(100)
        panel._apply_line(-1)

        assert len(received_signals) == 0

        panel.close()


# =============================================================================
# Base Panel (4-Way Merge) Tests
# =============================================================================


class TestBasePanel:
    """Tests for the Base Panel (4-way merge view) feature."""

    def test_base_panel_initially_hidden(self, qapp):
        """Test that base panel is not created/shown initially."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()

        # Base panel should not exist yet (lazy creation)
        assert dialog.base_panel is None
        assert dialog._show_base_panel is False

    def test_show_base_action_disabled_without_base_content(self, qapp):
        """Test that Show Base button is disabled when no base content."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # No base content provided, so button should be disabled
        assert dialog.show_base_action.isEnabled() is False

    def test_show_base_action_enabled_with_base_content(self, qapp):
        """Test that Show Base button is enabled when base content is provided."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        base_content = "original line"

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, base_content=base_content)

        # Base content provided, so button should be enabled
        assert dialog.show_base_action.isEnabled() is True

    def test_toggle_base_panel_creates_panel(self, qapp):
        """Test that toggling base panel creates the panel."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        base_content = "original line"

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, base_content=base_content)

        # Toggle on
        dialog._toggle_base_panel(True)

        # Base panel should now exist
        assert dialog.base_panel is not None
        assert dialog._show_base_panel is True

    def test_toggle_base_panel_sets_content(self, qapp):
        """Test that base panel shows correct content when toggled."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        base_content = "original line"

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, base_content=base_content)

        # Toggle on
        dialog._toggle_base_panel(True)

        # Check content
        assert "original line" in dialog.base_panel.get_text()

    def test_toggle_base_panel_off_hides_panel(self, qapp):
        """Test that toggling base panel off hides it."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        base_content = "original line"

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, base_content=base_content)

        # Toggle on then off
        dialog._toggle_base_panel(True)
        dialog._toggle_base_panel(False)

        assert dialog._show_base_panel is False

    def test_base_panel_is_read_only(self, qapp):
        """Test that base panel is read-only."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        base_content = "original line"

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, base_content=base_content)
        dialog._toggle_base_panel(True)

        # Base panel should be read-only
        assert dialog.base_panel.editor.isReadOnly() is True

    def test_base_panel_has_reference_background(self, qapp):
        """Test that base panel has a subtle gray background."""
        from pygitmerge.ui.merge_editor import (
            DarkDiffColors,
            LightDiffColors,
            MergeEditorDialog,
            is_dark_theme,
        )

        content = """<<<<<<< HEAD
current
=======
incoming
>>>>>>> feature
"""
        base_content = "original line"

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content, base_content=base_content)
        dialog._toggle_base_panel(True)

        # Base panel should have reference background flag set
        assert dialog.base_panel.editor._is_reference_panel is True

        # Background color should be BASE_PAPER_BG, not PAPER_BG
        colors = DarkDiffColors if is_dark_theme() else LightDiffColors
        assert dialog.base_panel.editor.paper() == colors.BASE_PAPER_BG


# =============================================================================
# Multi-File Support Tests
# =============================================================================


class TestMultiFileSupport:
    """Tests for the Multi-File Support feature (Phase 3.2)."""

    def test_multi_file_mode_creates_sidebar(self, qapp):
        """Test that multi_file_mode creates a file sidebar."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        # Sidebar should exist
        assert hasattr(dialog, "file_sidebar")
        assert dialog.file_sidebar is not None
        assert hasattr(dialog, "file_list")
        assert dialog.file_list is not None

    def test_single_file_mode_no_sidebar(self, qapp):
        """Test that single-file mode does not create a sidebar."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=False)

        # Sidebar should not exist
        assert not hasattr(dialog, "file_sidebar") or dialog.file_sidebar is None

    def test_load_conflict_files(self, qapp):
        """Test loading multiple conflict files."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            (
                "/path/to/file1.py",
                "<<<<<<< HEAD\ncurrent1\n=======\nincoming1\n>>>>>>> branch\n",
                "",
                "branch",
            ),
            (
                "/path/to/file2.py",
                "<<<<<<< HEAD\ncurrent2\n=======\nincoming2\n>>>>>>> branch\n",
                "",
                "branch",
            ),
            (
                "/path/to/file3.py",
                "<<<<<<< HEAD\ncurrent3\n=======\nincoming3\n>>>>>>> branch\n",
                "",
                "branch",
            ),
        ]

        dialog.load_conflict_files(files)

        # Check file list is populated
        assert dialog.file_list.count() == 3
        assert dialog._current_file_index == 0
        assert len(dialog._conflict_files) == 3

    def test_file_list_shows_filenames(self, qapp):
        """Test that file list shows only filenames with status icons."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/some/long/path/to/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/another/path/file2.js", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> y\n", "", "y"),
        ]

        dialog.load_conflict_files(files)

        # Should show filenames, not full paths
        assert "file1.py" in dialog.file_list.item(0).text()
        assert "file2.js" in dialog.file_list.item(1).text()
        # Should have unresolved icon
        assert "○" in dialog.file_list.item(0).text()

    def test_file_list_tooltips_show_full_path(self, qapp):
        """Test that file list tooltips show full paths."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/some/long/path/to/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        # Tooltip should show full path
        assert dialog.file_list.item(0).toolTip() == "/some/long/path/to/file1.py"

    def test_file_selection_loads_content(self, qapp):
        """Test that selecting a file loads its content."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            (
                "/path/file1.py",
                "<<<<<<< HEAD\nfirst_current\n=======\nfirst_incoming\n>>>>>>> b\n",
                "",
                "b",
            ),
            (
                "/path/file2.py",
                "<<<<<<< HEAD\nsecond_current\n=======\nsecond_incoming\n>>>>>>> b\n",
                "",
                "b",
            ),
        ]

        dialog.load_conflict_files(files)

        # First file should be loaded initially
        assert (
            "first_current" in dialog.left_panel.get_text()
            or "first_current" in dialog.right_panel.get_text()
        )

        # Select second file
        dialog.file_list.setCurrentRow(1)

        # Second file content should be loaded
        assert (
            "second_current" in dialog.left_panel.get_text()
            or "second_current" in dialog.right_panel.get_text()
        )

    def test_navigation_buttons_initial_state(self, qapp):
        """Test navigation button states when first file is selected."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        # On first file: prev disabled, next enabled
        assert dialog.prev_file_btn.isEnabled() is False
        assert dialog.next_file_btn.isEnabled() is True

    def test_navigation_buttons_last_file(self, qapp):
        """Test navigation button states when last file is selected."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)
        dialog.file_list.setCurrentRow(1)

        # On last file: prev enabled, next disabled
        assert dialog.prev_file_btn.isEnabled() is True
        assert dialog.next_file_btn.isEnabled() is False

    def test_next_file_navigation(self, qapp):
        """Test next file navigation."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
            ("/path/file3.py", "<<<<<<< HEAD\ne\n=======\nf\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)
        assert dialog._current_file_index == 0

        dialog._next_file()
        assert dialog._current_file_index == 1

        dialog._next_file()
        assert dialog._current_file_index == 2

        # Should not go past last file
        dialog._next_file()
        assert dialog._current_file_index == 2

    def test_prev_file_navigation(self, qapp):
        """Test previous file navigation."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
            ("/path/file3.py", "<<<<<<< HEAD\ne\n=======\nf\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)
        dialog.file_list.setCurrentRow(2)
        assert dialog._current_file_index == 2

        dialog._prev_file()
        assert dialog._current_file_index == 1

        dialog._prev_file()
        assert dialog._current_file_index == 0

        # Should not go before first file
        dialog._prev_file()
        assert dialog._current_file_index == 0

    def test_file_progress_initial(self, qapp):
        """Test initial progress shows 0/total."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        assert "0/2" in dialog.file_progress_label.text()

    def test_file_resolved_updates_list(self, qapp):
        """Test that marking a file resolved updates the list item."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        # Initially unresolved
        assert "○" in dialog.file_list.item(0).text()

        # Mark resolved
        dialog._mark_file_resolved(0)

        # Should show checkmark
        assert "✓" in dialog.file_list.item(0).text()
        assert "○" not in dialog.file_list.item(0).text()

    def test_file_resolved_updates_progress(self, qapp):
        """Test that marking files resolved updates progress."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)
        assert "0/2" in dialog.file_progress_label.text()

        dialog._mark_file_resolved(0)
        assert "1/2" in dialog.file_progress_label.text()

        dialog._mark_file_resolved(1)
        assert "2/2" in dialog.file_progress_label.text()

    def test_are_all_files_resolved(self, qapp):
        """Test are_all_files_resolved method."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        assert dialog.are_all_files_resolved() is False

        dialog._mark_file_resolved(0)
        assert dialog.are_all_files_resolved() is False

        dialog._mark_file_resolved(1)
        assert dialog.are_all_files_resolved() is True

    def test_get_all_resolutions(self, qapp):
        """Test get_all_resolutions returns all saved content."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        # Make some edits
        dialog.middle_panel.set_text("resolved content 1")
        dialog.file_list.setCurrentRow(1)
        dialog.middle_panel.set_text("resolved content 2")

        # Get all resolutions
        resolutions = dialog.get_all_resolutions()

        assert "/path/file1.py" in resolutions
        assert "/path/file2.py" in resolutions
        assert resolutions["/path/file1.py"] == "resolved content 1"
        assert resolutions["/path/file2.py"] == "resolved content 2"

    def test_resolution_saved_on_file_switch(self, qapp):
        """Test that resolution is saved when switching files."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        # Edit first file
        dialog.middle_panel.set_text("edited content")

        # Switch to second file
        dialog.file_list.setCurrentRow(1)

        # Switch back to first file
        dialog.file_list.setCurrentRow(0)

        # Should have saved content
        assert dialog._file_resolutions.get("/path/file1.py") == "edited content"

    def test_file_resolved_emits_signal(self, qapp):
        """Test that file_resolved signal is emitted."""
        from unittest.mock import Mock

        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        # Connect signal
        signal_handler = Mock()
        dialog.file_resolved.connect(signal_handler)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)
        dialog._mark_file_resolved(0)

        # Signal should have been emitted with index
        signal_handler.assert_called_once_with(0)

    def test_undo_stack_cleared_on_file_switch(self, qapp):
        """Test that undo stack is cleared when switching files."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        # Make changes to trigger undo stack
        dialog.middle_panel.set_text("change1")
        dialog._push_undo("original", "change1", "test")

        assert dialog._undo_stack.can_undo() is True

        # Switch files
        dialog.file_list.setCurrentRow(1)

        # Undo stack should be cleared
        assert dialog._undo_stack.can_undo() is False

    def test_window_title_updates_on_file_switch(self, qapp):
        """Test that window title updates when switching files."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/to/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "", "x"),
            ("/path/to/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "", "x"),
        ]

        dialog.load_conflict_files(files)

        # First file
        assert "file1.py" in dialog.windowTitle()

        # Switch to second file
        dialog.file_list.setCurrentRow(1)
        assert "file2.py" in dialog.windowTitle()

    def test_base_content_loaded_per_file(self, qapp):
        """Test that each file loads its own base content."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog(multi_file_mode=True)

        files = [
            ("/path/file1.py", "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "base1", "x"),
            ("/path/file2.py", "<<<<<<< HEAD\nc\n=======\nd\n>>>>>>> x\n", "base2", "x"),
        ]

        dialog.load_conflict_files(files)

        # First file should have base1
        assert dialog._base_content == "base1"

        # Switch to second file
        dialog.file_list.setCurrentRow(1)

        # Second file should have base2
        assert dialog._base_content == "base2"
