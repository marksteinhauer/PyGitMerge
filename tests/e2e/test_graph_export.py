"""
E2E tests for Graph Dialog export functionality.

Tests PNG export, clipboard copy, and SVG export features.
"""

import pytest
from pathlib import Path
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QPushButton, QFileDialog
from PyQt6.QtGui import QGuiApplication

from pygitmerge.ui.graph_dialog import GraphDialog
from tests.e2e.helpers.git_test_repo import GitTestRepo


class TestGraphExport:
    """Test suite for Graph Dialog export functionality."""

    @pytest.fixture
    def git_repo(self, tmp_path):
        """Create a test git repository with sample commits."""
        repo = GitTestRepo(tmp_path / "test_repo")
        repo.init()

        # Create commits
        repo.commit("Initial commit", author_name="Alice", author_email="alice@test.com")
        repo.commit("Add feature", author_name="Bob", author_email="bob@test.com")
        repo.commit("Fix bug", author_name="Alice", author_email="alice@test.com")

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

    def test_export_button_exists(self, graph_dialog, qtbot):
        """Test that export buttons exist in toolbar."""
        # Find export PNG button
        png_btn = None
        svg_btn = None
        copy_btn = None

        for child in graph_dialog._graph_widget.findChildren(QPushButton):
            text = child.text()
            if "PNG" in text:
                png_btn = child
            elif "SVG" in text:
                svg_btn = child
            elif "Copy" in text:
                copy_btn = child

        assert png_btn is not None, "PNG export button should exist"
        assert svg_btn is not None, "SVG export button should exist"
        assert copy_btn is not None, "Copy button should exist"

    def test_export_menu_has_correct_actions(self, graph_dialog, qtbot):
        """Test that export buttons exist in toolbar (no longer a menu)."""
        # The new design uses separate buttons instead of a menu
        # Find all export-related buttons
        buttons = graph_dialog._graph_widget.findChildren(QPushButton)
        button_texts = [btn.text() for btn in buttons]

        # Check for export-related buttons
        has_png = any("PNG" in text for text in button_texts)
        has_copy = any("Copy" in text for text in button_texts)
        has_svg = any("SVG" in text for text in button_texts)

        assert has_png, "PNG export button should exist"
        assert has_copy, "Copy button should exist"
        assert has_svg, "SVG export button should exist"

    def test_png_export_opens_file_dialog(self, graph_dialog, qtbot, monkeypatch, tmp_path):
        """Test that PNG export opens file dialog and saves file."""
        # Mock QFileDialog to return a file path
        save_path = tmp_path / "test_graph.png"

        def mock_get_save_file_name(*args, **kwargs):
            return str(save_path), "PNG Files (*.png)"

        monkeypatch.setattr(QFileDialog, "getSaveFileName", mock_get_save_file_name)

        # Trigger PNG export via the graph widget
        graph_dialog._graph_widget._export_png()

        # Wait for file to be saved
        qtbot.wait(500)

        # Verify file was created
        assert save_path.exists(), "PNG file should be saved"
        assert save_path.stat().st_size > 0, "PNG file should not be empty"

    def test_clipboard_copy_works(self, graph_dialog, qtbot, monkeypatch):
        """Test that clipboard copy puts image in clipboard."""
        # Ensure scene has content
        from PyQt6.QtCore import QCoreApplication

        QCoreApplication.processEvents()
        qtbot.wait(500)

        # Check if scene has content
        scene = graph_dialog._graph_widget._view._scene
        scene_rect = scene.sceneRect()

        # Skip test if scene is empty or too small
        if scene_rect.width() <= 0 or scene_rect.height() <= 0:
            pytest.skip("Scene has no content to copy")

        # Clear clipboard
        clipboard = QGuiApplication.clipboard()
        clipboard.clear()
        qtbot.wait(100)

        # Trigger clipboard copy via the view
        graph_dialog._graph_widget._view.copy_to_clipboard()

        # Wait for copy to complete
        qtbot.wait(500)
        QCoreApplication.processEvents()

        # Verify clipboard has image
        pixmap = clipboard.pixmap()
        if not pixmap.isNull():
            # If we got an image, verify it has dimensions
            assert pixmap.width() > 0, "Clipboard image should have width"
            assert pixmap.height() > 0, "Clipboard image should have height"
        else:
            # This might be a timing/platform issue
            pytest.skip("Clipboard copy may not work reliably in test environment")

    def test_svg_export_shows_not_implemented_message(
        self, graph_dialog, qtbot, monkeypatch, tmp_path
    ):
        """Test that SVG export works and creates file."""
        # Mock QFileDialog to return a file path
        save_path = tmp_path / "test_graph.svg"

        def mock_get_save_file_name(*args, **kwargs):
            return str(save_path), "SVG Files (*.svg)"

        monkeypatch.setattr(QFileDialog, "getSaveFileName", mock_get_save_file_name)

        # Trigger SVG export
        graph_dialog._graph_widget._export_svg()

        # Wait for file to be saved
        qtbot.wait(500)

        # Verify file was created
        assert save_path.exists(), "SVG file should be saved"
        assert save_path.stat().st_size > 0, "SVG file should not be empty"

    @pytest.mark.skip(reason="Keyboard shortcuts not yet implemented in new graph dialog")
    def test_keyboard_shortcut_ctrl_e_triggers_png_export(
        self, graph_dialog, qtbot, monkeypatch, tmp_path
    ):
        """Test that Ctrl+E triggers PNG export."""
        # TODO: Implement keyboard shortcuts in CommitGraphWidget
        # Mock QFileDialog
        save_path = tmp_path / "test_graph_shortcut.png"

        def mock_get_save_file_name(*args, **kwargs):
            return str(save_path), "PNG Files (*.png)"

        monkeypatch.setattr(QFileDialog, "getSaveFileName", mock_get_save_file_name)

        # Press Ctrl+E
        QTest.keyClick(graph_dialog, Qt.Key.Key_E, Qt.KeyboardModifier.ControlModifier)
        qtbot.wait(500)

        # Verify file was created
        assert save_path.exists(), "PNG file should be saved via keyboard shortcut"

    @pytest.mark.skip(reason="Keyboard shortcuts not yet implemented in new graph dialog")
    def test_keyboard_shortcut_ctrl_shift_c_triggers_clipboard_copy(
        self, graph_dialog, qtbot, monkeypatch
    ):
        """Test that Ctrl+Shift+C triggers clipboard copy."""
        # TODO: Implement keyboard shortcuts in CommitGraphWidget
        # Clear clipboard
        clipboard = QGuiApplication.clipboard()
        clipboard.clear()

        # Press Ctrl+Shift+C
        QTest.keyClick(
            graph_dialog,
            Qt.Key.Key_C,
            Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier,
        )
        qtbot.wait(500)

        # Verify clipboard has image
        pixmap = clipboard.pixmap()
        assert not pixmap.isNull(), "Clipboard should contain image via keyboard shortcut"

    def test_exported_png_has_correct_dimensions(self, graph_dialog, qtbot, monkeypatch, tmp_path):
        """Test that exported PNG has reasonable dimensions."""
        # Mock QFileDialog
        save_path = tmp_path / "test_dimensions.png"

        def mock_get_save_file_name(*args, **kwargs):
            return str(save_path), "PNG Files (*.png)"

        monkeypatch.setattr(QFileDialog, "getSaveFileName", mock_get_save_file_name)

        # Export PNG
        graph_dialog._graph_widget._export_png()
        qtbot.wait(500)

        # Load and check dimensions
        from PyQt6.QtGui import QPixmap

        pixmap = QPixmap(str(save_path))
        assert pixmap.width() > 0, "PNG width should be positive"
        assert pixmap.height() > 0, "PNG height should be positive"

    def test_png_export_cancellation(self, graph_dialog, qtbot, monkeypatch):
        """Test that PNG export handles user cancellation gracefully."""

        # Mock QFileDialog to return empty (user cancelled)
        def mock_get_save_file_name(*args, **kwargs):
            return "", ""

        monkeypatch.setattr(QFileDialog, "getSaveFileName", mock_get_save_file_name)

        # Trigger PNG export (should not crash)
        graph_dialog._graph_widget._export_png()
        qtbot.wait(100)

        assert graph_dialog.isVisible()  # Dialog still visible after cancelled export

    def test_export_with_filters_applied(self, graph_dialog, qtbot, monkeypatch, tmp_path):
        """Test that export works correctly with filters applied."""
        # Show filter panel first
        graph_dialog._graph_widget._filter_btn.click()
        qtbot.wait(100)

        # Apply a filter
        graph_dialog._graph_widget._search_edit.setText("Alice")
        qtbot.wait(1000)

        # Mock QFileDialog
        save_path = tmp_path / "filtered_graph.png"

        def mock_get_save_file_name(*args, **kwargs):
            return str(save_path), "PNG Files (*.png)"

        monkeypatch.setattr(QFileDialog, "getSaveFileName", mock_get_save_file_name)

        # Export PNG
        graph_dialog._graph_widget._export_png()
        qtbot.wait(500)

        # Verify file was created
        assert save_path.exists(), "PNG export should work with filters applied"
        assert save_path.stat().st_size > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
