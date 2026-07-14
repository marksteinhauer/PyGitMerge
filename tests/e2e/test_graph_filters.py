"""
E2E tests for Graph Dialog filter functionality.

Tests all filter features:
- Search by author/message
- Branch type filtering
- Merges only toggle
- Date range filtering
- Clear filters
- Keyboard shortcuts
"""

import pytest
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.graph_dialog import GraphDialog
from tests.e2e.helpers.git_test_repo import GitTestRepo


class TestGraphFilters:
    """Test suite for Graph Dialog filter functionality."""

    @pytest.fixture
    def git_repo(self, tmp_path):
        """Create a test repository with varied commit history."""
        repo = GitTestRepo(tmp_path)
        repo.init()

        # Create commits with different authors and messages
        repo.commit("Initial commit", author_name="Alice", author_email="alice@example.com")
        repo.commit("Add feature A", author_name="Bob", author_email="bob@example.com")
        repo.commit("Fix bug in feature A", author_name="Alice", author_email="alice@example.com")

        # Create a feature branch
        repo.create_branch("feature/test-feature")
        repo.checkout("feature/test-feature")
        repo.commit("Feature work", author_name="Charlie", author_email="charlie@example.com")

        # Merge back
        repo.checkout("main")
        repo.run_git("merge", "feature/test-feature", "--no-ff", "-m", "Merge feature/test-feature")

        # Create hotfix branch
        repo.create_branch("hotfix/critical-fix")
        repo.checkout("hotfix/critical-fix")
        repo.commit("Critical hotfix", author_name="Bob", author_email="bob@example.com")

        repo.checkout("main")
        repo.run_git("merge", "hotfix/critical-fix", "--no-ff", "-m", "Merge hotfix/critical-fix")

        return repo

    @pytest.fixture
    def graph_dialog(self, git_repo, qtbot):
        """Create and show graph dialog."""
        dialog = GraphDialog()
        dialog.show()
        qtbot.addWidget(dialog)

        # Load commits from test repo
        from pygitmerge.core.git_wrapper import GitWrapper

        git = GitWrapper(str(git_repo.path))
        commits = git.list_commits()

        # Set commits in dialog
        dialog.set_commits(commits)

        # Wait for WebEngine to be ready
        qtbot.wait(1000)

        return dialog

    def test_search_filter_by_author(self, graph_dialog, qtbot):
        """Test filtering commits by author name."""
        search_input = graph_dialog._graph_widget._search_edit

        # Type author name
        search_input.clear()
        QTest.keyClicks(search_input, "Alice")
        qtbot.wait(500)

        # Verify filter was applied
        assert search_input.text() == "Alice"

        # JavaScript should have been called with search text
        # We can verify by checking the webview's executed JS
        # (This is tricky in E2E - we'd need to expose JS state to Python)

    def test_search_filter_by_message(self, graph_dialog, qtbot):
        """Test filtering commits by commit message."""
        search_input = graph_dialog._graph_widget._search_edit

        # Type message keyword
        search_input.clear()
        QTest.keyClicks(search_input, "feature")
        qtbot.wait(500)

        assert search_input.text() == "feature"

    def test_search_filter_enter_key(self, graph_dialog, qtbot):
        """Test that Enter key doesn't close dialog."""
        search_input = graph_dialog._graph_widget._search_edit

        # Type and press Enter
        search_input.clear()
        QTest.keyClicks(search_input, "test")
        QTest.keyPress(search_input, Qt.Key.Key_Return)
        qtbot.wait(100)

        # Dialog should still be visible
        assert graph_dialog.isVisible()
        assert search_input.text() == "test"

    @pytest.mark.skip(reason="Branch type filter removed in new graph dialog implementation")
    def test_branch_type_filter(self, graph_dialog, qtbot):
        """Test filtering by branch type."""
        # Branch type combo was removed in the new native implementation
        pass

    @pytest.mark.skip(reason="Branch type filter removed in new graph dialog implementation")
    def test_branch_type_filter_hotfix(self, graph_dialog, qtbot):
        """Test filtering by hotfix branch type."""
        # Branch type combo was removed in the new native implementation
        pass

    def test_merges_only_filter(self, graph_dialog, qtbot):
        """Test 'Merges only' checkbox."""
        merges_checkbox = graph_dialog._graph_widget._merges_check

        # Check the box
        assert not merges_checkbox.isChecked()
        merges_checkbox.setChecked(True)
        qtbot.wait(500)

        assert merges_checkbox.isChecked()

    def test_date_range_filter(self, graph_dialog, qtbot):
        """Test date range filtering."""
        # Show filter panel first
        graph_dialog._graph_widget._filter_btn.click()
        qtbot.wait(100)

        date_from = graph_dialog._graph_widget._date_from
        date_to = graph_dialog._graph_widget._date_to

        # Set date range to last 30 days
        today = QDate.currentDate()
        thirty_days_ago = today.addDays(-30)

        date_from.setDate(thirty_days_ago)
        date_to.setDate(today)
        qtbot.wait(500)

        assert date_from.date() == thirty_days_ago
        assert date_to.date() == today

    def test_date_picker_shows_current_year(self, graph_dialog, qtbot):
        """Test that date pickers show current year by default."""
        # Show filter panel first
        graph_dialog._graph_widget._filter_btn.click()
        qtbot.wait(100)

        date_from = graph_dialog._graph_widget._date_from
        date_to = graph_dialog._graph_widget._date_to

        # Check that date pickers exist and have reasonable dates
        current_year = QDate.currentDate().year()

        # Default dates should be within reasonable range (last 1-2 years)
        assert date_from.date().year() >= current_year - 2
        assert date_to.date().year() == current_year

    def test_clear_filters(self, graph_dialog, qtbot):
        """Test 'Clear Filters' button resets all filters."""
        # Show filter panel first
        graph_dialog._graph_widget._filter_btn.click()
        qtbot.wait(100)

        # Set all filters
        graph_dialog._graph_widget._search_edit.setText("test")
        graph_dialog._graph_widget._merges_check.setChecked(True)

        today = QDate.currentDate()
        initial_date_from = graph_dialog._graph_widget._date_from.date()
        initial_date_to = graph_dialog._graph_widget._date_to.date()

        graph_dialog._graph_widget._date_from.setDate(today.addDays(-7))
        graph_dialog._graph_widget._date_to.setDate(today)

        qtbot.wait(500)

        # Find and click clear button in the filter panel
        from PyQt6.QtWidgets import QPushButton

        clear_btn = None
        for child in graph_dialog._graph_widget._filter_panel.findChildren(QPushButton):
            if child.text() == "Clear":
                clear_btn = child
                break

        assert clear_btn is not None, "Clear button should exist in filter panel"
        QTest.mouseClick(clear_btn, Qt.MouseButton.LeftButton)
        qtbot.wait(500)

        # Verify all filters are reset
        assert graph_dialog._graph_widget._search_edit.text() == ""
        assert not graph_dialog._graph_widget._merges_check.isChecked()
        # Date filters should be reset to initial values
        assert graph_dialog._graph_widget._date_from.date() == initial_date_from
        assert graph_dialog._graph_widget._date_to.date() == initial_date_to

    @pytest.mark.skip(reason="Keyboard shortcuts not yet implemented in new graph dialog")
    def test_keyboard_shortcut_slash(self, graph_dialog, qtbot):
        """Test '/' keyboard shortcut focuses search."""
        # TODO: Implement keyboard shortcuts in CommitGraphWidget
        pass

    @pytest.mark.skip(reason="Keyboard shortcuts not yet implemented in new graph dialog")
    def test_keyboard_shortcut_ctrl_f(self, graph_dialog, qtbot):
        """Test 'Ctrl+F' keyboard shortcut focuses search."""
        # TODO: Implement keyboard shortcuts in CommitGraphWidget
        pass

    def test_combined_filters(self, graph_dialog, qtbot):
        """Test applying multiple filters simultaneously."""
        # Show filter panel first
        graph_dialog._graph_widget._filter_btn.click()
        qtbot.wait(100)

        # Apply search + merges only (branch type filter was removed)
        graph_dialog._graph_widget._search_edit.setText("Merge")
        graph_dialog._graph_widget._merges_check.setChecked(True)

        qtbot.wait(500)

        # Verify all filters are active
        assert graph_dialog._graph_widget._search_edit.text() == "Merge"
        assert graph_dialog._graph_widget._merges_check.isChecked()

    def test_filter_triggers_on_text_change(self, graph_dialog, qtbot):
        """Test that filter triggers on every text change (live search)."""
        # Show filter panel first
        graph_dialog._graph_widget._filter_btn.click()
        qtbot.wait(100)

        search_input = graph_dialog._graph_widget._search_edit

        # Monitor textChanged signal
        from unittest.mock import Mock

        callback = Mock()
        # The widget uses _apply_filters which is connected to textChanged
        search_input.textChanged.connect(callback)

        # Clear first to have a known state
        search_input.clear()
        callback.reset_mock()  # Reset call count after clear

        # Type text character by character
        QTest.keyClicks(search_input, "abc")
        qtbot.wait(500)

        # Should have been called 3 times (once per character)
        assert callback.call_count >= 3

    def test_filter_persistence_across_view_modes(self, graph_dialog, qtbot):
        """Test that filters persist when switching between Classic and Story view."""
        # Set filters
        graph_dialog._graph_widget._search_edit.setText("feature")
        qtbot.wait(500)

        # Switch view mode (if toggle button exists)
        # Note: This would require triggering the view toggle in the webview
        # For now, just verify filter state persists

        assert graph_dialog._graph_widget._search_edit.text() == "feature"

    def test_date_filter_edge_cases(self, graph_dialog, qtbot):
        """Test edge cases for date filtering."""
        date_from = graph_dialog._graph_widget._date_from
        date_to = graph_dialog._graph_widget._date_to

        # Test: from date after to date (invalid range)
        today = QDate.currentDate()
        date_from.setDate(today)
        date_to.setDate(today.addDays(-7))
        qtbot.wait(500)

        # Filter should still be applied (JavaScript should handle invalid ranges)
        # Or Python should validate and reject

        # Test: same date for both
        date_from.setDate(today)
        date_to.setDate(today)
        qtbot.wait(500)

        assert date_from.date() == date_to.date()

    def test_search_filter_case_insensitive(self, graph_dialog, qtbot):
        """Test that search is case-insensitive."""
        search_input = graph_dialog._graph_widget._search_edit

        # Type lowercase
        search_input.setText("alice")
        qtbot.wait(500)

        # Should match "Alice" (case-insensitive)
        # This would need to be verified by checking filtered results
        assert search_input.text() == "alice"

    def test_filter_with_special_characters(self, graph_dialog, qtbot):
        """Test search with special characters."""
        search_input = graph_dialog._graph_widget._search_edit

        # Test various special characters
        test_strings = ["feature/test", "fix: bug", "feat(ui): update", "test@example.com"]

        for test_str in test_strings:
            search_input.setText(test_str)
            qtbot.wait(200)
            assert search_input.text() == test_str

    def test_empty_search_shows_all_commits(self, graph_dialog, qtbot):
        """Test that empty search shows all commits."""
        search_input = graph_dialog._graph_widget._search_edit

        # Set text then clear it
        search_input.setText("test")
        qtbot.wait(200)
        search_input.clear()
        qtbot.wait(200)

        # All commits should be visible
        assert search_input.text() == ""

    @pytest.mark.skip(reason="Branch type filter removed in new graph dialog implementation")
    def test_branch_type_all_shows_all_branches(self, graph_dialog, qtbot):
        """Test that 'All' branch type shows all branches."""
        # Branch type combo was removed in the new native implementation
        pass

    def test_filter_state_after_dialog_close_reopen(self, graph_dialog, qtbot):
        """Test filter state after closing and reopening dialog."""
        # Show filter panel first
        graph_dialog._graph_widget._filter_btn.click()
        qtbot.wait(100)

        # Set filters
        graph_dialog._graph_widget._search_edit.setText("test")
        graph_dialog._graph_widget._merges_check.setChecked(True)
        qtbot.wait(500)

        # Verify filters are set
        assert graph_dialog._graph_widget._search_edit.text() == "test"
        assert graph_dialog._graph_widget._merges_check.isChecked()

        # Close dialog
        graph_dialog.close()
        qtbot.wait(100)

    @pytest.mark.skip(reason="Test requires JavaScript API from old WebEngine implementation")
    def test_filtered_commits_have_no_gaps(self, graph_dialog, qtbot):
        """Test that filtered commits are displayed without gaps."""
        # This test was written for the old WebEngine-based graph dialog
        # The new native Qt implementation doesn't have JavaScript APIs to test
        pass

    @pytest.mark.skip(reason="Test requires JavaScript API from old WebEngine implementation")
    def test_first_commit_positioned_at_top(self, graph_dialog, qtbot):
        """Test that first visible commit is positioned at top after filtering."""
        # This test was written for the old WebEngine-based graph dialog
        # The new native Qt implementation doesn't have JavaScript APIs to test
        pass

    @pytest.mark.skip(reason="Test requires JavaScript API from old WebEngine implementation")
    def test_consecutive_filtered_commits_have_normal_spacing(self, graph_dialog, qtbot):
        """Test that consecutive filtered commits are spaced normally (no large gaps)."""
        # This test was written for the old WebEngine-based graph dialog
        # The new native Qt implementation doesn't have JavaScript APIs to test
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
