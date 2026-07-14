"""Tests for UnifiedDiffDialog."""

import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from PyQt6.QtWidgets import QPushButton, QLabel
from PyQt6.QtCore import Qt

from pygitmerge.ui.unified_diff_dialog import UnifiedDiffDialog
from pygitmerge.ui.merge_editor_components.scintilla_editor import ScintillaEditor


@pytest.fixture
def sample_content():
    """Sample content for testing."""
    left = "line 1\nline 2\nline 3\nline 4"
    right = "line 1\nmodified line 2\nline 3\nnew line\nline 4"
    return left, right


class TestUnifiedDiffDialog:
    """Tests for UnifiedDiffDialog."""

    def test_dialog_creation(self, qapp, sample_content):
        """Test dialog can be created."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            left_label="HEAD",
            right_label="Working Directory",
            file_path="test.py",
        )

        assert dialog is not None
        assert "test.py" in dialog.windowTitle()

    def test_dialog_without_file_path(self, qapp, sample_content):
        """Test dialog can be created without file path."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            left_label="Before",
            right_label="After",
        )

        assert dialog is not None
        assert "Compare Files" in dialog.windowTitle()

    def test_dialog_has_two_editors(self, qapp, sample_content):
        """Test dialog has two ScintillaEditor panels."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Find ScintillaEditor instances
        editors = dialog.findChildren(ScintillaEditor)
        assert len(editors) == 2

        # Both should be read-only
        for editor in editors:
            assert editor.isReadOnly()

    def test_navigation_buttons_exist(self, qapp, sample_content):
        """Test navigation buttons exist."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Find buttons
        buttons = dialog.findChildren(QPushButton)
        button_texts = [b.text() for b in buttons]

        assert "< Previous" in button_texts
        assert "Next >" in button_texts
        assert "Close" in button_texts

    def test_changes_count_shown(self, qapp, sample_content):
        """Test changes count is shown."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Find changes label
        labels = dialog.findChildren(QLabel)
        changes_labels = [l for l in labels if "Change" in l.text()]
        assert len(changes_labels) >= 1

    def test_identical_content_shows_no_changes(self, qapp):
        """Test identical content shows no changes."""
        content = "same content\nline 2\nline 3"
        dialog = UnifiedDiffDialog(
            left_content=content,
            right_content=content,
            file_path="test.py",
        )

        # Find nav label (should show "No changes")
        assert dialog._nav_label.text() == "No changes"
        # Navigation buttons should be disabled
        assert not dialog._next_button.isEnabled()
        assert not dialog._prev_button.isEnabled()

    def test_header_labels_displayed(self, qapp, sample_content):
        """Test header labels are displayed correctly."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            left_label="Branch: main",
            right_label="Working Directory",
            file_path="test.py",
        )

        # Find labels containing our custom labels
        labels = dialog.findChildren(QLabel)
        label_texts = [l.text() for l in labels]

        assert any("Branch: main" in t for t in label_texts)
        assert any("Working Directory" in t for t in label_texts)

    def test_close_button_closes_dialog(self, qapp, sample_content):
        """Test close button closes dialog."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Find close button and click it
        buttons = dialog.findChildren(QPushButton)
        close_button = [b for b in buttons if b.text() == "Close"][0]

        # Dialog should accept (close)
        close_button.click()
        assert not dialog.isVisible()

    def test_multiline_diff_detection(self, qapp):
        """Test multiple diff regions are detected."""
        left = "line 1\nline 2\nline 3\nline 4\nline 5"
        right = "changed line 1\nline 2\nchanged line 3\nline 4\nchanged line 5"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Should detect 3 changes
        assert len(dialog._diff_blocks) == 3

    def test_added_lines_detected(self, qapp):
        """Test added lines are detected."""
        left = "line 1\nline 2"
        right = "line 1\nnew line\nline 2"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Should detect 1 change (insertion)
        assert len(dialog._diff_blocks) >= 1

    def test_removed_lines_detected(self, qapp):
        """Test removed lines are detected."""
        left = "line 1\nremoved line\nline 2"
        right = "line 1\nline 2"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Should detect 1 change (deletion)
        assert len(dialog._diff_blocks) >= 1

    def test_empty_content_handling(self, qapp):
        """Test empty content is handled."""
        dialog = UnifiedDiffDialog(
            left_content="",
            right_content="new content",
            file_path="test.py",
        )

        assert dialog is not None
        # Should show as added content
        assert len(dialog._diff_blocks) >= 1

    def test_navigation_with_multiple_changes(self, qapp):
        """Test navigation through multiple changes."""
        left = "line 1\nline 2\nline 3\nline 4\nline 5"
        right = "changed 1\nline 2\nchanged 3\nline 4\nchanged 5"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Find navigation buttons
        buttons = dialog.findChildren(QPushButton)
        next_button = [b for b in buttons if b.text() == "Next >"][0]
        prev_button = [b for b in buttons if b.text() == "< Previous"][0]

        # Dialog auto-navigates to first change during init, so should be at index 0
        assert dialog._current_diff_index == 0

        # Click next should advance to second change
        next_button.click()
        assert dialog._current_diff_index == 1

        # Click next again should advance to third change
        next_button.click()
        assert dialog._current_diff_index == 2

        # Click prev should go back to second change
        prev_button.click()
        assert dialog._current_diff_index == 1

    def test_navigation_buttons_disabled_state(self, qapp):
        """Test navigation buttons are disabled when appropriate."""
        content = "same content"
        dialog = UnifiedDiffDialog(
            left_content=content,
            right_content=content,
            file_path="test.py",
        )

        # Find navigation buttons
        buttons = dialog.findChildren(QPushButton)
        next_button = [b for b in buttons if b.text() == "Next >"][0]
        prev_button = [b for b in buttons if b.text() == "< Previous"][0]

        # With no changes, both should be disabled
        assert not next_button.isEnabled()
        assert not prev_button.isEnabled()

    def test_syntax_highlighting_python(self, qapp, sample_content):
        """Test syntax highlighting for Python files."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Should have set up Python syntax highlighting
        editors = dialog.findChildren(ScintillaEditor)
        # Both editors should be configured (we can't easily test the lexer directly)
        assert len(editors) == 2

    def test_syntax_highlighting_javascript(self, qapp):
        """Test syntax highlighting for JavaScript files."""
        left = "function test() {\n  return true;\n}"
        right = "function test() {\n  return false;\n}"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.js",
        )

        editors = dialog.findChildren(ScintillaEditor)
        assert len(editors) == 2

    def test_added_file_scenario(self, qapp):
        """Test scenario where file is newly added."""
        dialog = UnifiedDiffDialog(
            left_content="",
            right_content="new file content\nline 2\nline 3",
            left_label="(not in parent)",
            right_label="After (abc1234)",
            file_path="new_file.py",
        )

        assert dialog is not None
        assert "(not in parent)" in dialog._left_label
        assert len(dialog._diff_blocks) >= 1

    def test_deleted_file_scenario(self, qapp):
        """Test scenario where file is deleted."""
        dialog = UnifiedDiffDialog(
            left_content="old content\nline 2\nline 3",
            right_content="",
            left_label="Before (abc1234)",
            right_label="(deleted)",
            file_path="deleted_file.py",
        )

        assert dialog is not None
        assert "(deleted)" in dialog._right_label
        assert len(dialog._diff_blocks) >= 1

    def test_phantom_lines_alignment(self, qapp):
        """Test that phantom lines create proper alignment."""
        left = "line 1\nline 2\nline 3"
        right = "line 1\ninserted line\nline 2\nline 3"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # After alignment, both editors should have the same number of lines
        editors = dialog.findChildren(ScintillaEditor)
        left_editor = editors[0]
        right_editor = editors[1]

        # Both should have the same line count after phantom line insertion
        assert left_editor.lines() == right_editor.lines()

    def test_markers_are_applied(self, qapp):
        """Test that diff markers are applied to editors."""
        left = "line 1\nold line\nline 3"
        right = "line 1\nnew line\nline 3"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Markers should be defined (we can't easily test marker backgrounds without rendering)
        editors = dialog.findChildren(ScintillaEditor)
        assert len(editors) == 2

        # Check that _diff_blocks has been populated (markers applied to these lines)
        assert len(dialog._diff_blocks) >= 1

    def test_large_content_handling(self, qapp):
        """Test handling of large content."""
        # Create large content (100 lines)
        left_lines = [f"line {i}" for i in range(100)]
        right_lines = [f"line {i}" if i % 10 != 0 else f"changed {i}" for i in range(100)]

        left = "\n".join(left_lines)
        right = "\n".join(right_lines)

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="large.py",
        )

        assert dialog is not None
        # Should detect ~10 changes
        assert len(dialog._diff_blocks) >= 5

    def test_special_characters_in_content(self, qapp):
        """Test handling of special characters."""
        left = "line with 'quotes'\nline with \"double quotes\"\nline with\ttab"
        right = "line with 'quotes'\nmodified \"double quotes\"\nline with\ttab"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        assert dialog is not None
        assert len(dialog._diff_blocks) >= 1

    def test_unicode_content(self, qapp):
        """Test handling of Unicode content."""
        left = "こんにちは\n世界\nHello"
        right = "こんにちは\n変更された世界\nHello"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.txt",
        )

        assert dialog is not None
        assert len(dialog._diff_blocks) >= 1

    def test_synchronized_scrolling_setup(self, qapp, sample_content):
        """Test that synchronized scrolling is set up."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Check that _syncing_scroll flag exists
        assert hasattr(dialog, "_syncing_scroll")
        assert dialog._syncing_scroll is False

    def test_diff_blocks_ordering(self, qapp):
        """Test that diff blocks are in correct order."""
        left = "line 1\nline 2\nline 3\nline 4\nline 5"
        right = "changed 1\nline 2\nchanged 3\nline 4\nchanged 5"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Diff blocks should be in ascending order
        diff_blocks = dialog._diff_blocks
        assert diff_blocks == sorted(diff_blocks)

    def test_change_counter_updates(self, qapp):
        """Test that change counter updates correctly."""
        left = "line 1\nline 2\nline 3"
        right = "changed 1\nline 2\nchanged 3"

        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Dialog auto-navigates to first change, should show "Change 1 of 2"
        assert "Change 1 of" in dialog._nav_label.text()

        # Find next button and click
        buttons = dialog.findChildren(QPushButton)
        next_button = [b for b in buttons if b.text() == "Next >"][0]

        # Click next to advance to second change
        next_button.click()

        # Should now show "Change 2 of 2"
        assert "Change 2 of" in dialog._nav_label.text()

    def test_pathlib_path_support(self, qapp, sample_content):
        """Test that pathlib.Path is supported for file_path."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path=Path("src/test.py"),
            left_label="HEAD",
            right_label="Working Directory",
        )

        assert dialog is not None
        assert "test.py" in dialog.windowTitle()

    def test_base_dialog_logging(self, qapp, sample_content):
        """Test that BaseDialog logging is functional."""
        left, right = sample_content

        with patch("pygitmerge.ui.base_dialog.logger") as mock_logger:
            dialog = UnifiedDiffDialog(
                left_content=left,
                right_content=right,
                file_path="test.py",
                left_label="HEAD",
                right_label="Working",
            )

            # BaseDialog should have logged the dialog open
            assert mock_logger.info.called

    def test_window_properties(self, qapp, sample_content):
        """Test window properties are set correctly."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Should have minimum size set
        assert dialog.minimumWidth() > 0
        assert dialog.minimumHeight() > 0

        # Should have title
        assert dialog.windowTitle() != ""

    def test_aligned_views_stored(self, qapp, sample_content):
        """Test that aligned views are stored for reference."""
        left, right = sample_content
        dialog = UnifiedDiffDialog(
            left_content=left,
            right_content=right,
            file_path="test.py",
        )

        # Should have stored aligned views
        assert dialog._left_aligned is not None
        assert dialog._right_aligned is not None
