"""
Tests for FileListWidget - especially index synchronization with sorted display.

These tests would have caught the bug where clicking on a file in the sorted
GUI list returned a different file because the internal _files list was unsorted.
"""

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from pygitmerge.models.changes import FileChange, FileStatus
from pygitmerge.ui.file_list_widget import FileListWidget


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def file_list_widget(qapp):
    """Create a FileListWidget for testing."""
    widget = FileListWidget(title="Test", list_type="unstaged")
    yield widget
    widget.deleteLater()


@pytest.fixture
def unsorted_files():
    """
    Create files in NON-alphabetical order.

    This is critical for testing the index mismatch bug:
    - Original order: z_file, a_file, m_file
    - Sorted (GUI) order: a_file, m_file, z_file

    If we click on a_file (GUI index 0), we should NOT get z_file (original index 0).
    """
    return [
        FileChange(path=Path("z_file.txt"), status=FileStatus.MODIFIED),
        FileChange(path=Path("a_file.txt"), status=FileStatus.ADDED),
        FileChange(path=Path("m_file.txt"), status=FileStatus.MODIFIED),
    ]


class TestFileListWidgetIndexSynchronization:
    """
    Tests for correct index synchronization between sorted GUI and data model.

    BUG CONTEXT: The GUI displays files sorted alphabetically, but the internal
    _files list keeps the original order. When using row indices to look up
    files, we must map from GUI position to the correct file, not use the
    index directly on the unsorted list.
    """

    def test_get_selected_file_returns_correct_file_after_sorting(
        self, file_list_widget, unsorted_files
    ):
        """
        Regression test: Clicking on a file in sorted list returns that file.

        Bug scenario:
        - Files added: z_file (idx 0), a_file (idx 1), m_file (idx 2)
        - GUI shows sorted: a_file (row 0), m_file (row 1), z_file (row 2)
        - User clicks a_file (row 0)
        - BUG: get_selected_file() returned _files[0] = z_file (WRONG!)
        - FIX: get_selected_file() should return a_file
        """
        file_list_widget.set_files(unsorted_files)

        # Select the first item in the GUI (should be a_file.txt after sorting)
        file_list_widget.setCurrentRow(0)

        selected = file_list_widget.get_selected_file()

        assert selected is not None
        assert selected.path == Path("a_file.txt"), (
            f"Expected a_file.txt (first in sorted order), got {selected.path}"
        )

    def test_get_selected_file_middle_item(self, file_list_widget, unsorted_files):
        """Test selecting middle item in sorted list."""
        file_list_widget.set_files(unsorted_files)

        # Select the second item (should be m_file.txt after sorting)
        file_list_widget.setCurrentRow(1)

        selected = file_list_widget.get_selected_file()

        assert selected is not None
        assert selected.path == Path("m_file.txt")

    def test_get_selected_file_last_item(self, file_list_widget, unsorted_files):
        """Test selecting last item in sorted list."""
        file_list_widget.set_files(unsorted_files)

        # Select the last item (should be z_file.txt after sorting)
        file_list_widget.setCurrentRow(2)

        selected = file_list_widget.get_selected_file()

        assert selected is not None
        assert selected.path == Path("z_file.txt")

    def test_get_selected_files_multiple_selection(self, file_list_widget, unsorted_files):
        """
        Regression test: Multi-selection returns correct files.

        Same bug as single selection, but for multiple items.
        """
        file_list_widget.set_files(unsorted_files)

        # Select first and last items
        file_list_widget.item(0).setSelected(True)
        file_list_widget.item(2).setSelected(True)

        selected = file_list_widget.get_selected_files()

        assert len(selected) == 2
        selected_paths = {f.path for f in selected}
        assert Path("a_file.txt") in selected_paths, "First sorted item should be selected"
        assert Path("z_file.txt") in selected_paths, "Last sorted item should be selected"

    def test_double_click_emits_correct_path(self, file_list_widget, unsorted_files):
        """
        Regression test: Double-click emits the path of the clicked file.

        Bug scenario: Double-clicking a_file.txt emitted z_file.txt path.
        """
        file_list_widget.set_files(unsorted_files)

        # Track emitted signal
        emitted_paths = []
        file_list_widget.file_double_clicked.connect(lambda p: emitted_paths.append(p))

        # Simulate double-click on first item (a_file.txt in sorted view)
        first_item = file_list_widget.item(0)
        file_list_widget._on_double_clicked(first_item)

        assert len(emitted_paths) == 1
        assert emitted_paths[0] == Path("a_file.txt"), (
            f"Double-click should emit a_file.txt, got {emitted_paths[0]}"
        )

    def test_double_click_on_middle_item(self, file_list_widget, unsorted_files):
        """Test double-click on middle item emits correct path."""
        file_list_widget.set_files(unsorted_files)

        emitted_paths = []
        file_list_widget.file_double_clicked.connect(lambda p: emitted_paths.append(p))

        # Double-click on second item (m_file.txt)
        middle_item = file_list_widget.item(1)
        file_list_widget._on_double_clicked(middle_item)

        assert emitted_paths[0] == Path("m_file.txt")


class TestFileListWidgetWithMoreFiles:
    """Test with more files to ensure sorting edge cases work."""

    def test_many_files_selection_correct(self, file_list_widget):
        """Test with many files in random order."""
        files = [
            FileChange(path=Path("zebra.py"), status=FileStatus.MODIFIED),
            FileChange(path=Path("apple.py"), status=FileStatus.ADDED),
            FileChange(path=Path("banana.py"), status=FileStatus.MODIFIED),
            FileChange(path=Path("cherry.py"), status=FileStatus.DELETED),
            FileChange(path=Path("date.py"), status=FileStatus.MODIFIED),
        ]
        file_list_widget.set_files(files)

        # Sorted order: apple, banana, cherry, date, zebra
        # Select cherry (index 2 in sorted view)
        file_list_widget.setCurrentRow(2)

        selected = file_list_widget.get_selected_file()
        assert selected.path == Path("cherry.py")

    def test_case_insensitive_sorting(self, file_list_widget):
        """Test that sorting is case-insensitive."""
        files = [
            FileChange(path=Path("Zebra.py"), status=FileStatus.MODIFIED),
            FileChange(path=Path("apple.py"), status=FileStatus.ADDED),
            FileChange(path=Path("BANANA.py"), status=FileStatus.MODIFIED),
        ]
        file_list_widget.set_files(files)

        # Sorted order (case-insensitive): apple, BANANA, Zebra
        file_list_widget.setCurrentRow(0)
        assert file_list_widget.get_selected_file().path == Path("apple.py")

        file_list_widget.setCurrentRow(1)
        assert file_list_widget.get_selected_file().path == Path("BANANA.py")

        file_list_widget.setCurrentRow(2)
        assert file_list_widget.get_selected_file().path == Path("Zebra.py")


class TestFileListWidgetSignals:
    """Test signal emissions with correct file data."""

    def test_selection_changed_emits_correct_path(self, file_list_widget, unsorted_files):
        """Test that selection change emits the correct file path."""
        file_list_widget.set_files(unsorted_files)

        emitted_paths = []
        file_list_widget.file_selected.connect(lambda p: emitted_paths.append(p))

        # Select first item (a_file.txt in sorted view)
        file_list_widget.setCurrentRow(0)

        assert len(emitted_paths) == 1
        assert emitted_paths[0] == Path("a_file.txt")

    def test_multi_selection_emits_correct_paths(self, file_list_widget, unsorted_files):
        """Test that multi-selection emits correct file paths."""
        file_list_widget.set_files(unsorted_files)

        emitted_lists = []
        file_list_widget.files_selected.connect(lambda paths: emitted_lists.append(paths))

        # Select multiple items
        file_list_widget.item(0).setSelected(True)
        file_list_widget.item(1).setSelected(True)

        # Should have emitted the correct paths
        assert len(emitted_lists) > 0
        last_emission = emitted_lists[-1]
        assert Path("a_file.txt") in last_emission
        assert Path("m_file.txt") in last_emission
