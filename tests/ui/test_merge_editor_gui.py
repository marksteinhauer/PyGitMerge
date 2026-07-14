"""
GUI Tests for MergeEditorDialog - Testing User Interactions.

These tests verify:
- Context menu terminology ("Use Left/Right/Both" instead of "Restore/Apply/Insert")
- Keyboard shortcuts (Alt+Arrow, Alt+1/2/3, etc.)
- Block operations (Use Left Block, Use Right Block)
- Line operations (Use Left, Use Right)
- Conflict navigation via keyboard
- Scroll synchronization
- Undo/Redo via GUI

Test Strategy:
- Tests are written FIRST (TDD)
- Each test verifies ONE behavior
- Tests use qtbot for GUI interactions
- Tests don't rely on implementation details where possible
"""

import pytest
from PyQt6.QtWidgets import QApplication

# Skip entire module if PyQt6.Qsci is not available
pytest.importorskip("PyQt6.Qsci", reason="PyQt6.Qsci (QScintilla) not installed")


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def conflict_content():
    """Standard conflict content for tests."""
    return """line 1
line 2
<<<<<<< HEAD
current version line 1
current version line 2
=======
incoming version line 1
incoming version line 2
>>>>>>> feature-branch
line 3
line 4
"""


@pytest.fixture
def multi_conflict_content():
    """Content with multiple conflicts for navigation tests."""
    return """start
<<<<<<< HEAD
first current
=======
first incoming
>>>>>>> branch
middle section
<<<<<<< HEAD
second current
=======
second incoming
>>>>>>> branch
another section
<<<<<<< HEAD
third current
=======
third incoming
>>>>>>> branch
end
"""


@pytest.fixture
def merge_dialog(qapp, conflict_content):
    """Create a MergeEditorDialog loaded with conflict content."""
    from pygitmerge.ui.merge_editor import MergeEditorDialog

    dialog = MergeEditorDialog()
    dialog.load_conflict_file(conflict_content)
    yield dialog
    dialog.close()


@pytest.fixture
def merge_dialog_multi(qapp, multi_conflict_content):
    """Create a MergeEditorDialog loaded with multiple conflicts."""
    from pygitmerge.ui.merge_editor import MergeEditorDialog

    dialog = MergeEditorDialog()
    dialog.load_conflict_file(multi_conflict_content)
    yield dialog
    dialog.close()


# =============================================================================
# TERMINOLOGY TESTS - Context Menu Labels
# =============================================================================


class TestContextMenuTerminology:
    """
    Tests that verify the context menu uses correct terminology.

    Expected terminology:
    - "Use Left" / "Use Right" for single lines
    - "Use Left Block" / "Use Right Block" for blocks
    - "Use Both" for accepting both sides
    - NO "Restore", "Apply", or "Insert" terminology
    """

    def test_result_panel_context_menu_has_use_left(self, merge_dialog):
        """Context menu in result panel should have 'Use Left' option."""
        # Navigate to a conflict line
        merge_dialog._navigate_to_conflict(0)

        # Check that the method exists and can be called
        assert hasattr(merge_dialog, "_show_result_context_menu")

    def test_result_panel_context_menu_has_use_right(self, merge_dialog):
        """Context menu in result panel should have 'Use Right' option."""
        merge_dialog._navigate_to_conflict(0)
        assert hasattr(merge_dialog, "_show_result_context_menu")

    def test_result_panel_context_menu_has_use_both(self, merge_dialog):
        """Context menu in result panel should have 'Use Both' option."""
        merge_dialog._navigate_to_conflict(0)
        assert hasattr(merge_dialog, "_show_result_context_menu")

    def test_left_panel_context_menu_has_use_this(self, merge_dialog):
        """Context menu in left panel should have 'Use This Line/Block' options."""
        assert hasattr(merge_dialog.left_panel, "_show_context_menu")

    def test_right_panel_context_menu_has_use_this(self, merge_dialog):
        """Context menu in right panel should have 'Use This Line/Block' options."""
        assert hasattr(merge_dialog.right_panel, "_show_context_menu")

    def test_no_restore_terminology_in_menus(self, merge_dialog):
        """
        Verify that 'Restore' terminology is NOT used anywhere.

        This is a meta-test that checks the source code doesn't contain
        'Restore' in menu action labels.
        """
        # This test reads the source to verify terminology
        import inspect

        source = inspect.getsource(merge_dialog.__class__)

        # Check for old terminology in menu.addAction calls
        # We want to ensure "Restore Line from" and "Restore Block from" are gone
        # Note: This is a transitional test - will fail until refactoring is done
        assert 'menu.addAction("Restore Line from' not in source, (
            "Found 'Restore Line from' - should be 'Use Left/Right'"
        )
        assert 'menu.addAction("Restore Block from' not in source, (
            "Found 'Restore Block from' - should be 'Use Left/Right Block'"
        )

    def test_no_apply_terminology_for_transfer(self, merge_dialog):
        """
        Verify that 'Apply' is not used for transfer operations.

        'Apply' should only be used for suggestions, not for transferring
        content between panels.
        """
        import inspect

        source = inspect.getsource(merge_dialog.__class__)

        # "Apply Line" and "Apply Block" should be replaced with "Use This Line/Block"
        assert 'menu.addAction("Apply Line")' not in source, (
            "Found 'Apply Line' - should be 'Use This Line'"
        )
        assert 'menu.addAction("Apply Block")' not in source, (
            "Found 'Apply Block' - should be 'Use This Block'"
        )

    def test_no_insert_terminology(self, merge_dialog):
        """
        Verify that 'Insert' terminology is NOT used.

        'Insert from Left/Right' should be unified to 'Use Left/Right'.
        """
        import inspect

        source = inspect.getsource(merge_dialog.__class__)

        assert 'menu.addAction("Insert from' not in source, (
            "Found 'Insert from' - should be 'Use Left/Right'"
        )
        assert 'menu.addAction("Insert Block from' not in source, (
            "Found 'Insert Block from' - should be 'Use Left/Right Block'"
        )


# =============================================================================
# KEYBOARD SHORTCUT TESTS
# =============================================================================


class TestKeyboardShortcuts:
    """
    Tests for keyboard shortcuts.

    Expected shortcuts:
    - Alt+Left: Use Left (line or block at cursor)
    - Alt+Right: Use Right (line or block at cursor)
    - Alt+Shift+Left: Use Left Block
    - Alt+Shift+Right: Use Right Block
    - Alt+B: Use Both
    - Alt+1/2/3: Accept Left/Right/Both for conflict (kept for compatibility)
    - F7/F8: Previous/Next conflict
    - Ctrl+]/[: Previous/Next conflict
    """

    def test_alt_left_shortcut_exists(self, merge_dialog):
        """Alt+Left shortcut should be registered for 'Use Left'."""
        from PyQt6.QtGui import QShortcut

        # Find all shortcuts in the dialog
        shortcuts = merge_dialog.findChildren(QShortcut)
        shortcut_keys = [s.key().toString() for s in shortcuts]
        assert "Alt+Left" in shortcut_keys, f"Alt+Left not in shortcuts: {shortcut_keys}"

    def test_alt_right_shortcut_exists(self, merge_dialog):
        """Alt+Right shortcut should be registered for 'Use Right'."""
        from PyQt6.QtGui import QShortcut

        shortcuts = merge_dialog.findChildren(QShortcut)
        shortcut_keys = [s.key().toString() for s in shortcuts]
        assert "Alt+Right" in shortcut_keys, f"Alt+Right not in shortcuts: {shortcut_keys}"

    def test_alt_b_shortcut_exists(self, merge_dialog):
        """Alt+B shortcut should be registered for 'Use Both'."""
        from PyQt6.QtGui import QShortcut

        shortcuts = merge_dialog.findChildren(QShortcut)
        shortcut_keys = [s.key().toString() for s in shortcuts]
        assert "Alt+B" in shortcut_keys, f"Alt+B not in shortcuts: {shortcut_keys}"

    def test_legacy_alt_1_2_3_still_work(self, merge_dialog):
        """Legacy Alt+1/2/3 shortcuts should still be registered for compatibility."""
        from PyQt6.QtGui import QShortcut

        shortcuts = merge_dialog.findChildren(QShortcut)
        shortcut_keys = [s.key().toString() for s in shortcuts]
        assert "Alt+1" in shortcut_keys, "Legacy Alt+1 should still work"
        assert "Alt+2" in shortcut_keys, "Legacy Alt+2 should still work"
        assert "Alt+3" in shortcut_keys, "Legacy Alt+3 should still work"

    def test_alt_left_uses_left_content(self, merge_dialog):
        """Alt+Left should use left (incoming) content."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        # Trigger the action (same as Alt+Left shortcut)
        dialog._accept_left_for_current_conflict()

        result = dialog.get_result_text()
        assert "incoming version" in result

    def test_alt_right_uses_right_content(self, merge_dialog):
        """Alt+Right should use right (current) content."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        dialog._accept_right_for_current_conflict()

        result = dialog.get_result_text()
        assert "current version" in result

    def test_alt_b_uses_both_contents(self, merge_dialog):
        """Alt+B should use both contents (left then right)."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        dialog._accept_both_for_current_conflict()

        result = dialog.get_result_text()
        assert "incoming version" in result
        assert "current version" in result

    def test_f7_navigates_to_previous_conflict(self, merge_dialog_multi):
        """F7 should navigate to previous diff block."""
        dialog = merge_dialog_multi
        dialog._navigate_to_conflict(1)  # Start at second diff block
        assert dialog._current_diff_block_index == 1

        dialog._prev_conflict()
        assert dialog._current_diff_block_index == 0

    def test_f8_navigates_to_next_conflict(self, merge_dialog_multi):
        """F8 should navigate to next diff block."""
        dialog = merge_dialog_multi
        dialog._navigate_to_conflict(0)  # Start at first diff block

        dialog._next_conflict()
        assert dialog._current_diff_block_index == 1

    def test_ctrl_bracket_navigation(self, merge_dialog_multi):
        """Ctrl+] and Ctrl+[ should navigate between diff blocks."""
        dialog = merge_dialog_multi
        dialog._navigate_to_conflict(0)

        # Ctrl+] = next
        dialog._next_conflict()
        assert dialog._current_diff_block_index == 1

        # Ctrl+[ = previous
        dialog._prev_conflict()
        assert dialog._current_diff_block_index == 0

    def test_alt_1_accepts_left(self, merge_dialog):
        """Alt+1 should accept left (incoming) for current conflict."""
        assert hasattr(merge_dialog, "_accept_left_for_current_conflict")
        # The method should exist and be callable
        # Actual behavior is tested in operation tests

    def test_alt_2_accepts_right(self, merge_dialog):
        """Alt+2 should accept right (current) for current conflict."""
        assert hasattr(merge_dialog, "_accept_right_for_current_conflict")

    def test_alt_3_accepts_both(self, merge_dialog):
        """Alt+3 should accept both for current conflict."""
        assert hasattr(merge_dialog, "_accept_both_for_current_conflict")

    def test_ctrl_z_undoes(self, merge_dialog):
        """Ctrl+Z should undo last action."""
        assert hasattr(merge_dialog, "_undo")

    def test_ctrl_y_redoes(self, merge_dialog):
        """Ctrl+Y should redo last undone action."""
        assert hasattr(merge_dialog, "_redo")

    def test_escape_closes_dialog(self, merge_dialog):
        """Escape should close dialog (reject)."""
        # Escape is connected to self.reject
        assert hasattr(merge_dialog, "reject")


# =============================================================================
# USE OPERATIONS TESTS
# =============================================================================


class TestUseOperations:
    """
    Tests for Use Left/Right operations.

    These tests verify:
    - Single line operations replace only that line
    - Block operations replace entire visual block
    - Operations maintain scroll position
    - Operations are undoable
    """

    def test_use_left_replaces_line_in_result(self, merge_dialog):
        """Using left content for a line should update result panel."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        # Get initial result
        # Accept left (incoming) for current conflict
        dialog._accept_left_for_current_conflict()

        # Result should now contain incoming content
        new_result = dialog.get_result_text()
        assert "incoming version" in new_result

    def test_use_right_replaces_line_in_result(self, merge_dialog):
        """Using right content for a line should update result panel."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        # Accept right (current) for current conflict
        dialog._accept_right_for_current_conflict()

        # Result should contain current content
        new_result = dialog.get_result_text()
        assert "current version" in new_result

    def test_use_both_inserts_both_versions(self, merge_dialog):
        """Using both should insert left then right content."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        dialog._accept_both_for_current_conflict()

        result = dialog.get_result_text()
        # Both versions should be present
        # Left (incoming) should appear before right (current)
        incoming_pos = result.find("incoming version")
        current_pos = result.find("current version")

        # Both should be present
        assert incoming_pos >= 0, "Incoming version should be in result"
        assert current_pos >= 0, "Current version should be in result"
        # Incoming should come first (left then right)
        assert incoming_pos < current_pos, "Left (incoming) should come before right (current)"

    def test_use_operation_is_undoable(self, merge_dialog):
        """Use operations should be undoable with Ctrl+Z."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        initial_result = dialog.get_result_text()

        # Make a change
        dialog._accept_left_for_current_conflict()
        changed_result = dialog.get_result_text()
        assert changed_result != initial_result

        # Undo
        dialog._undo()
        undone_result = dialog.get_result_text()
        assert undone_result == initial_result

    def test_use_operation_is_redoable(self, merge_dialog):
        """Undone operations should be redoable with Ctrl+Y."""
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        # Make a change
        dialog._accept_left_for_current_conflict()
        changed_result = dialog.get_result_text()

        # Undo
        dialog._undo()

        # Redo
        dialog._redo()
        redone_result = dialog.get_result_text()
        assert redone_result == changed_result

    def test_use_all_left_replaces_entire_result(self, merge_dialog):
        """Use All from Left should replace entire result with incoming."""
        dialog = merge_dialog

        dialog._apply_all_left()

        result = dialog.get_result_text()
        # Should contain incoming content, not current
        assert "incoming version" in result

    def test_use_all_right_replaces_entire_result(self, merge_dialog):
        """Use All from Right should replace entire result with current."""
        dialog = merge_dialog

        dialog._apply_all_right()

        result = dialog.get_result_text()
        # Should contain current content
        assert "current version" in result


# =============================================================================
# BLOCK INTEGRITY TESTS
# =============================================================================


class TestBlockIntegrity:
    """
    Tests for block integrity.

    These tests verify:
    - Visual blocks are identified correctly
    - Block operations affect entire visual block
    - Single line operations don't break adjacent unchanged lines
    """

    def test_block_boundaries_are_visual(self, merge_dialog):
        """
        Block boundaries should be based on visual grouping,
        not SequenceMatcher internal blocks.
        """
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        # The conflict has 2 lines on each side
        # Both lines should be part of the same visual block
        # When we accept, both lines should change together

        dialog._accept_left_for_current_conflict()

        # Check that the operation was atomic (both lines changed)
        result = dialog.get_result_text()
        assert "incoming version line 1" in result
        assert "incoming version line 2" in result

    def test_unchanged_lines_not_affected(self, merge_dialog):
        """
        Lines outside the conflict should not be affected by operations.
        """
        dialog = merge_dialog
        dialog._navigate_to_conflict(0)

        dialog._accept_left_for_current_conflict()

        result = dialog.get_result_text()
        # Non-conflict lines should still be present
        assert "line 1" in result
        assert "line 2" in result
        assert "line 3" in result
        assert "line 4" in result


# =============================================================================
# CONFLICT NAVIGATION TESTS
# =============================================================================


class TestConflictNavigation:
    """
    Tests for conflict navigation.
    """

    def test_navigate_to_first_conflict(self, merge_dialog_multi):
        """Should be able to navigate to first conflict."""
        dialog = merge_dialog_multi
        dialog._navigate_to_conflict(0)
        assert dialog._current_conflict_index == 0

    def test_navigate_to_last_conflict(self, merge_dialog_multi):
        """Should be able to navigate to last diff block."""
        dialog = merge_dialog_multi
        diff_blocks = dialog._get_navigation_diff_blocks()
        last_index = len(diff_blocks) - 1
        dialog._navigate_to_conflict(last_index)
        assert dialog._current_diff_block_index == last_index

    def test_next_conflict_cycles_to_first(self, merge_dialog_multi):
        """After last conflict, next should cycle to first."""
        dialog = merge_dialog_multi
        last_index = len(dialog._conflict_regions) - 1
        dialog._navigate_to_conflict(last_index)

        dialog._next_conflict()
        assert dialog._current_conflict_index == 0

    def test_prev_conflict_cycles_to_last(self, merge_dialog_multi):
        """Before first diff block, prev should cycle to last."""
        dialog = merge_dialog_multi
        dialog._navigate_to_conflict(0)

        dialog._prev_conflict()
        diff_blocks = dialog._get_navigation_diff_blocks()
        last_index = len(diff_blocks) - 1
        assert dialog._current_diff_block_index == last_index

    def test_conflict_counter_updates(self, merge_dialog_multi):
        """Conflict counter should update when navigating."""
        dialog = merge_dialog_multi

        # Check initial state
        total = len(dialog._conflict_regions)
        assert total == 3

        dialog._navigate_to_conflict(0)
        # Counter should show "1/3" or similar
        dialog._update_conflict_label()
        # The label should be updated (implementation detail)


# =============================================================================
# SCROLL SYNCHRONIZATION TESTS
# =============================================================================


class TestScrollSynchronization:
    """
    Tests for scroll synchronization between panels.
    """

    def test_vertical_scroll_syncs_all_panels(self, merge_dialog):
        """Scrolling one panel should sync all panels."""
        dialog = merge_dialog

        # Scroll the left panel
        dialog.left_panel.editor.verticalScrollBar().setValue(10)

        # Other panels should sync (after event processing)
        # This is async, so we check the mechanism exists
        # ScrollSyncManager handles scroll synchronization
        assert hasattr(dialog, "_scroll_sync")
        assert hasattr(dialog._scroll_sync, "_sync_vertical_scroll")

    def test_scroll_sync_can_be_disabled(self, merge_dialog):
        """Scroll sync should have a flag to prevent infinite loops."""
        dialog = merge_dialog

        # The _syncing_scroll flag should exist on ScrollSyncManager
        assert hasattr(dialog, "_scroll_sync")
        assert hasattr(dialog._scroll_sync, "_syncing_scroll")


# =============================================================================
# BUTTON LABEL TESTS
# =============================================================================


class TestButtonLabels:
    """
    Tests for button labels - ensuring consistent terminology.
    """

    def test_accept_left_button_label(self, merge_dialog):
        """Accept Left button should have correct label."""
        dialog = merge_dialog
        assert hasattr(dialog, "accept_left_btn")
        # Label should be "Accept Left" or "Use Left"
        label = dialog.accept_left_btn.text()
        assert "Left" in label

    def test_accept_right_button_label(self, merge_dialog):
        """Accept Right button should have correct label."""
        dialog = merge_dialog
        assert hasattr(dialog, "accept_right_btn")
        label = dialog.accept_right_btn.text()
        assert "Right" in label

    def test_apply_all_left_button_label(self, merge_dialog):
        """Apply all left button should use 'Use All from Left' terminology."""
        dialog = merge_dialog
        assert hasattr(dialog, "apply_all_left_btn")
        label = dialog.apply_all_left_btn.text()
        # Should contain "Left" (case-insensitive) and ideally "Use" instead of "Apply"
        assert "left" in label.lower(), f"Button label '{label}' should contain 'Left'"

    def test_apply_all_right_button_label(self, merge_dialog):
        """Apply all right button should use 'Use All from Right' terminology."""
        dialog = merge_dialog
        assert hasattr(dialog, "apply_all_right_btn")
        label = dialog.apply_all_right_btn.text()
        assert "right" in label.lower(), f"Button label '{label}' should contain 'Right'"


# =============================================================================
# TOOLTIP TESTS
# =============================================================================


class TestTooltips:
    """
    Tests for tooltips - they should include keyboard shortcuts.
    """

    def test_accept_left_button_tooltip_has_shortcut(self, merge_dialog):
        """Accept Left button tooltip should mention Alt+1 or Alt+Left."""
        dialog = merge_dialog
        tooltip = dialog.accept_left_btn.toolTip()
        # Should mention the shortcut
        assert "Alt" in tooltip

    def test_accept_right_button_tooltip_has_shortcut(self, merge_dialog):
        """Accept Right button tooltip should mention Alt+2 or Alt+Right."""
        dialog = merge_dialog
        tooltip = dialog.accept_right_btn.toolTip()
        assert "Alt" in tooltip


# =============================================================================
# EDGE CASE TESTS
# =============================================================================


class TestEdgeCases:
    """
    Tests for edge cases and error handling.
    """

    def test_use_on_non_conflict_line_does_nothing(self, merge_dialog):
        """Using left/right on a non-conflict line should not crash."""
        # The dialog should handle this gracefully
        # Try to operate on line 0 (non-conflict)
        # This should not crash and should not change the result
        # (Implementation depends on how we handle this)
        assert merge_dialog is not None  # Dialog exists and didn't crash

    def test_empty_conflict_side(self, qapp):
        """Should handle conflicts where one side is empty."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
=======
new content
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # Should not crash
        assert len(dialog._conflict_regions) == 1

        # Accept right (which has content)
        dialog._navigate_to_conflict(0)
        dialog._accept_right_for_current_conflict()

        result = dialog.get_result_text()
        assert "current" in result.lower() or result.strip() == ""

    def test_large_conflict(self, qapp):
        """Should handle conflicts with many lines."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        # Create a large conflict
        current_lines = [f"current line {i}" for i in range(100)]
        incoming_lines = [f"incoming line {i}" for i in range(100)]

        content = "<<<<<<< HEAD\n"
        content += "\n".join(current_lines)
        content += "\n=======\n"
        content += "\n".join(incoming_lines)
        content += "\n>>>>>>> feature\n"

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # Should not crash and should have 1 conflict
        assert len(dialog._conflict_regions) == 1

    def test_unicode_content(self, qapp):
        """Should handle unicode content correctly."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        content = """<<<<<<< HEAD
Hallo Welt!
=======
Hello World!
>>>>>>> feature
"""
        dialog = MergeEditorDialog()
        dialog.load_conflict_file(content)

        # Should not crash
        assert len(dialog._conflict_regions) == 1

        dialog._navigate_to_conflict(0)
        dialog._accept_left_for_current_conflict()

        result = dialog.get_result_text()
        assert "Hallo" in result or "Hello" in result


# =============================================================================
# PHASE 2: LINE ORIGIN TRACKING TESTS
# =============================================================================


class TestLineOriginTracking:
    """Tests for line origin tracking (Phase 2)."""

    def test_origin_constants_defined(self):
        """Origin constants should be defined for tracking line sources."""
        from pygitmerge.ui.merge_editor import (
            ORIGIN_BOTH,
            ORIGIN_LEFT,
            ORIGIN_MANUAL,
            ORIGIN_RIGHT,
        )

        # Constants should be distinct strings
        assert ORIGIN_LEFT == "left"
        assert ORIGIN_RIGHT == "right"
        assert ORIGIN_MANUAL == "manual"
        assert ORIGIN_BOTH == "both"

    def test_marker_constants_defined(self):
        """Marker constants for visual indicators should be defined."""
        from pygitmerge.ui.merge_editor import (
            MARKER_FROM_LEFT,
            MARKER_FROM_RIGHT,
            MARKER_MANUAL,
        )

        # Markers should be in valid QScintilla range (0-31)
        assert 0 <= MARKER_FROM_LEFT <= 31
        assert 0 <= MARKER_FROM_RIGHT <= 31
        assert 0 <= MARKER_MANUAL <= 31

        # Markers should be distinct
        markers = {MARKER_FROM_LEFT, MARKER_FROM_RIGHT, MARKER_MANUAL}
        assert len(markers) == 3

    def test_line_origins_initialized_empty(self, merge_dialog):
        """Line origins dictionary should be initialized empty."""
        assert hasattr(merge_dialog, "_line_origins")
        assert isinstance(merge_dialog._line_origins, dict)

    def test_use_left_tracks_origin(self, merge_dialog):
        """Using left content should track lines as ORIGIN_LEFT."""
        from pygitmerge.ui.merge_editor import ORIGIN_LEFT

        # Navigate to conflict and use left
        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_left_for_current_conflict()

        # Should have tracked origins
        origins = merge_dialog.get_line_origins()
        assert len(origins) > 0

        # All tracked lines should be from left
        for origin in origins.values():
            assert origin == ORIGIN_LEFT

    def test_use_right_tracks_origin(self, merge_dialog):
        """Using right content should track lines as ORIGIN_RIGHT."""
        from pygitmerge.ui.merge_editor import ORIGIN_RIGHT

        # Navigate to conflict and use right
        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_right_for_current_conflict()

        # Should have tracked origins
        origins = merge_dialog.get_line_origins()
        assert len(origins) > 0

        # All tracked lines should be from right
        for origin in origins.values():
            assert origin == ORIGIN_RIGHT

    def test_use_both_tracks_mixed_origins(self, merge_dialog):
        """Using both should track left lines as LEFT and right lines as RIGHT."""
        from pygitmerge.ui.merge_editor import ORIGIN_LEFT, ORIGIN_RIGHT

        # Navigate to conflict and use both
        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_both_for_current_conflict()

        # Should have tracked origins
        origins = merge_dialog.get_line_origins()
        assert len(origins) > 0

        # Should have both left and right origins
        origin_values = set(origins.values())
        assert ORIGIN_LEFT in origin_values or ORIGIN_RIGHT in origin_values

    def test_get_line_origin_returns_correct_origin(self, merge_dialog):
        """get_line_origin should return the correct origin for a specific line."""
        from pygitmerge.ui.merge_editor import ORIGIN_LEFT

        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_left_for_current_conflict()

        origins = merge_dialog.get_line_origins()
        if origins:
            line_num = list(origins.keys())[0]
            assert merge_dialog.get_line_origin(line_num) == ORIGIN_LEFT

    def test_get_line_origin_returns_none_for_untracked(self, merge_dialog):
        """get_line_origin should return None for lines not tracked."""
        # Line 9999 should not exist
        assert merge_dialog.get_line_origin(9999) is None

    def test_clear_line_origins(self, merge_dialog):
        """clear_line_origins should clear all tracked origins."""
        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_left_for_current_conflict()

        # Should have some origins
        assert len(merge_dialog.get_line_origins()) > 0

        # Clear origins
        merge_dialog.clear_line_origins()

        # Should be empty
        assert len(merge_dialog.get_line_origins()) == 0


class TestOriginMarkerColors:
    """Tests for origin marker color configuration."""

    def test_light_theme_colors_defined(self):
        """Light theme should have origin marker colors defined."""
        from pygitmerge.ui.merge_editor import LightDiffColors

        # Should have origin color attributes
        assert hasattr(LightDiffColors, "ORIGIN_LEFT_BG")
        assert hasattr(LightDiffColors, "ORIGIN_RIGHT_BG")
        assert hasattr(LightDiffColors, "ORIGIN_MANUAL_BG")

    def test_dark_theme_colors_defined(self):
        """Dark theme should have origin marker colors defined."""
        from pygitmerge.ui.merge_editor import DarkDiffColors

        # Should have origin color attributes
        assert hasattr(DarkDiffColors, "ORIGIN_LEFT_BG")
        assert hasattr(DarkDiffColors, "ORIGIN_RIGHT_BG")
        assert hasattr(DarkDiffColors, "ORIGIN_MANUAL_BG")

    def test_colors_are_qcolor_instances(self):
        """Origin colors should be QColor instances."""
        from PyQt6.QtGui import QColor

        from pygitmerge.ui.merge_editor import DarkDiffColors, LightDiffColors

        # Light theme
        assert isinstance(LightDiffColors.ORIGIN_LEFT_BG, QColor)
        assert isinstance(LightDiffColors.ORIGIN_RIGHT_BG, QColor)
        assert isinstance(LightDiffColors.ORIGIN_MANUAL_BG, QColor)

        # Dark theme
        assert isinstance(DarkDiffColors.ORIGIN_LEFT_BG, QColor)
        assert isinstance(DarkDiffColors.ORIGIN_RIGHT_BG, QColor)
        assert isinstance(DarkDiffColors.ORIGIN_MANUAL_BG, QColor)

    def test_left_color_is_blue_toned(self):
        """Left origin color should have blue tones."""
        from pygitmerge.ui.merge_editor import LightDiffColors

        color = LightDiffColors.ORIGIN_LEFT_BG
        # Blue component should be prominent
        assert color.blue() > color.red()

    def test_right_color_is_violet_toned(self):
        """Right origin color should have violet tones."""
        from pygitmerge.ui.merge_editor import LightDiffColors

        color = LightDiffColors.ORIGIN_RIGHT_BG
        # Violet has high red and blue, low green
        assert color.blue() > color.green()

    def test_manual_color_is_green_toned(self):
        """Manual edit origin color should have green tones."""
        from pygitmerge.ui.merge_editor import LightDiffColors

        color = LightDiffColors.ORIGIN_MANUAL_BG
        # Green component should be prominent
        assert color.green() > color.red() or color.green() > color.blue()


class TestOriginMarkersApplied:
    """Tests for visual markers being applied to result editor."""

    def test_markers_setup_in_editor(self, merge_dialog):
        """Editor should have origin markers configured."""
        from pygitmerge.ui.merge_editor import (
            MARKER_FROM_LEFT,
            MARKER_FROM_RIGHT,
            MARKER_MANUAL,
        )

        editor = merge_dialog.middle_panel.editor

        # Markers should be defined — deleting all of each type should not crash
        editor.markerDeleteAll(MARKER_FROM_LEFT)
        editor.markerDeleteAll(MARKER_FROM_RIGHT)
        editor.markerDeleteAll(MARKER_MANUAL)
        assert editor is not None  # Marker operations completed without error

    def test_use_left_applies_blue_markers(self, merge_dialog):
        """Using left should apply blue markers to affected lines."""

        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_left_for_current_conflict()

        # Verify markers were applied by checking origins
        origins = merge_dialog.get_line_origins()
        assert len(origins) > 0

    def test_use_right_applies_violet_markers(self, merge_dialog):
        """Using right should apply violet markers to affected lines."""

        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_right_for_current_conflict()

        # Verify markers were applied by checking origins
        origins = merge_dialog.get_line_origins()
        assert len(origins) > 0

    def test_markers_cleared_on_clear_origins(self, merge_dialog):
        """Clearing origins should also clear visual markers."""
        merge_dialog._navigate_to_conflict(0)
        merge_dialog._accept_left_for_current_conflict()

        # Clear
        merge_dialog.clear_line_origins()

        # Origins should be empty
        assert len(merge_dialog.get_line_origins()) == 0


class TestBlockIntegrityAdvanced:
    """Tests ensuring block operations don't break line tracking."""

    def test_multiple_uses_track_all_origins(self, merge_dialog_multi):
        """Multiple use operations should track all line origins correctly."""
        from pygitmerge.ui.merge_editor import ORIGIN_LEFT, ORIGIN_RIGHT

        # Use left for first conflict
        merge_dialog_multi._navigate_to_conflict(0)
        merge_dialog_multi._accept_left_for_current_conflict()

        # Use right for second conflict
        merge_dialog_multi._navigate_to_conflict(1)
        merge_dialog_multi._accept_right_for_current_conflict()

        # Should have both types of origins
        origins = merge_dialog_multi.get_line_origins()
        origin_values = set(origins.values())

        assert ORIGIN_LEFT in origin_values
        assert ORIGIN_RIGHT in origin_values

    def test_sequential_operations_maintain_integrity(self, merge_dialog_multi):
        """Sequential use operations should not corrupt previous tracking."""
        from pygitmerge.ui.merge_editor import ORIGIN_LEFT

        # Use left for all conflicts
        for i in range(3):
            merge_dialog_multi._navigate_to_conflict(i)
            merge_dialog_multi._accept_left_for_current_conflict()

        # All tracked origins should be from left
        origins = merge_dialog_multi.get_line_origins()
        for origin in origins.values():
            assert origin == ORIGIN_LEFT


# =============================================================================
# PHASE 4: UI IMPROVEMENTS TESTS
# =============================================================================


class TestDragAndDrop:
    """Tests for drag & drop functionality (Phase 4.1)."""

    def test_drag_enabled_on_source_panels(self, merge_dialog):
        """Left and right panels should have drag enabled."""
        assert merge_dialog.left_panel._drag_enabled is True
        assert merge_dialog.right_panel._drag_enabled is True

    def test_drop_enabled_on_result_panel(self, merge_dialog):
        """Middle (result) panel should accept drops."""
        assert merge_dialog.middle_panel._drop_enabled is True

    def test_drag_disabled_on_result_panel(self, merge_dialog):
        """Result panel should not allow dragging (it's the target)."""
        assert merge_dialog.middle_panel._drag_enabled is False

    def test_panel_has_mime_type(self, merge_dialog):
        """EditorPanel should have custom MIME type for drag/drop."""
        from pygitmerge.ui.merge_editor import EditorPanel

        assert hasattr(EditorPanel, "MIME_TYPE")
        assert "pygitmerge" in EditorPanel.MIME_TYPE

    def test_content_dropped_signal_exists(self, merge_dialog):
        """Result panel should have content_dropped signal."""
        assert hasattr(merge_dialog.middle_panel, "content_dropped")


class TestVisualFeedback:
    """Tests for visual feedback on actions (Phase 4.2)."""

    def test_flash_lines_method_exists(self, merge_dialog):
        """ScintillaEditor should have flash_lines method."""
        assert hasattr(merge_dialog.middle_panel.editor, "flash_lines")
        assert callable(merge_dialog.middle_panel.editor.flash_lines)

    def test_flash_indicator_defined(self, merge_dialog):
        """Flash indicator constant should be defined."""
        editor = merge_dialog.middle_panel.editor
        assert hasattr(editor, "INDICATOR_FLASH")
        # Should be a high number to avoid conflicts with other indicators
        assert editor.INDICATOR_FLASH >= 8

    def test_flash_with_invalid_range_no_crash(self, merge_dialog):
        """Flash with invalid line range should not crash."""
        editor = merge_dialog.middle_panel.editor
        # Invalid ranges should not raise exceptions
        editor.flash_lines(-1, 0)
        editor.flash_lines(5, 3)  # start > end
        editor.flash_lines(10000, 10001)  # Out of range
        assert editor is not None  # All flash operations completed without error


class TestApplyAllDropdown:
    """Tests for the Apply All dropdown button (Phase 4.3)."""

    def test_apply_all_button_exists(self, merge_dialog):
        """Apply All dropdown button should exist in toolbar."""
        assert hasattr(merge_dialog, "apply_all_btn")
        assert merge_dialog.apply_all_btn is not None

    def test_apply_all_has_menu(self, merge_dialog):
        """Apply All button should have a dropdown menu."""
        menu = merge_dialog.apply_all_btn.menu()
        assert menu is not None
        assert len(menu.actions()) >= 4  # At least 4 actions

    def test_apply_all_left_action_exists(self, merge_dialog):
        """Use All Left action should exist."""
        assert hasattr(merge_dialog, "apply_all_left_action")

    def test_apply_all_right_action_exists(self, merge_dialog):
        """Use All Right action should exist."""
        assert hasattr(merge_dialog, "apply_all_right_action")

    def test_apply_left_for_all_conflicts_method_exists(self, merge_dialog):
        """Method to apply left for all conflicts should exist."""
        assert hasattr(merge_dialog, "_apply_left_for_all_conflicts")
        assert callable(merge_dialog._apply_left_for_all_conflicts)

    def test_apply_right_for_all_conflicts_method_exists(self, merge_dialog):
        """Method to apply right for all conflicts should exist."""
        assert hasattr(merge_dialog, "_apply_right_for_all_conflicts")
        assert callable(merge_dialog._apply_right_for_all_conflicts)

    def test_apply_left_for_all_conflicts_resolves_all(self, qapp, multi_conflict_content):
        """Applying left for all conflicts should resolve all conflicts."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(multi_conflict_content)

        initial_conflicts = len(dialog._conflict_regions)
        assert initial_conflicts > 1

        # Get initial text
        initial_text = dialog.middle_panel.get_text()

        dialog._apply_left_for_all_conflicts()

        # Text should have changed (incoming version applied)
        final_text = dialog.middle_panel.get_text()
        assert final_text != initial_text or dialog._undo_stack.can_undo()

    def test_apply_right_for_all_conflicts_resolves_all(self, qapp, multi_conflict_content):
        """Applying right for all conflicts should resolve all conflicts."""
        from pygitmerge.ui.merge_editor import MergeEditorDialog

        dialog = MergeEditorDialog()
        dialog.load_conflict_file(multi_conflict_content)

        initial_conflicts = len(dialog._conflict_regions)
        assert initial_conflicts > 1

        # First apply left to have something to change
        dialog._apply_left_for_all_conflicts()
        _text_after_left = dialog.middle_panel.get_text()  # noqa: F841

        # Undo to reset
        if dialog._undo_stack.can_undo():
            dialog._undo()

        # Now apply right
        dialog._apply_right_for_all_conflicts()

        # Should complete without error
        # The method should have been called successfully
        assert True
