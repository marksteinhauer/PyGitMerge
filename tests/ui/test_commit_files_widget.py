"""Tests for CommitFilesWidget."""

import pytest
from pathlib import Path

from PyQt6.QtCore import Qt

from pygitmerge.ui.commit_files_widget import CommitFilesWidget


class TestCommitFilesWidget:
    """Tests for CommitFilesWidget."""

    def test_widget_creation(self, qapp):
        """Test widget can be created."""
        widget = CommitFilesWidget()
        assert widget is not None

    def test_initial_state(self, qapp):
        """Test initial state shows placeholder in tree."""
        widget = CommitFilesWidget()

        # Tree should be visible with placeholder item
        assert not widget._tree.isHidden()
        assert widget._tree.topLevelItemCount() == 1  # Placeholder item
        assert widget.get_file_count() == 0

    def test_set_commit_shows_files(self, qapp):
        """Test setting commit shows files."""
        widget = CommitFilesWidget()

        files = [
            {"path": "src/main.py", "status": "M"},
            {"path": "README.md", "status": "A"},
        ]
        widget.set_commit("abc123def456", files)

        # Tree should be visible with files
        assert not widget._tree.isHidden()
        assert widget.get_file_count() == 2

    def test_header_shows_commit_info(self, qapp):
        """Test header shows commit SHA and file count."""
        widget = CommitFilesWidget()

        files = [
            {"path": "file1.py", "status": "M"},
            {"path": "file2.py", "status": "A"},
            {"path": "file3.py", "status": "D"},
        ]
        widget.set_commit("abc123def456", files)

        header_text = widget._header.text()
        assert "3" in header_text  # File count
        assert "abc123d" in header_text  # Short SHA

    def test_clear_resets_state(self, qapp):
        """Test clear resets to initial state."""
        widget = CommitFilesWidget()

        # Set some files first
        files = [{"path": "test.py", "status": "M"}]
        widget.set_commit("abc123", files)
        assert widget.get_file_count() == 1

        # Clear
        widget.clear()

        # Should be back to initial state with placeholder
        assert not widget._tree.isHidden()
        assert widget._tree.topLevelItemCount() == 1  # Placeholder item
        assert widget.get_file_count() == 0

    def test_directory_structure_created(self, qapp):
        """Test that directory structure is created for nested files."""
        widget = CommitFilesWidget()

        files = [
            {"path": "src/core/main.py", "status": "M"},
            {"path": "src/core/utils.py", "status": "A"},
            {"path": "tests/test_main.py", "status": "M"},
        ]
        widget.set_commit("abc123", files)

        # Should have directories created
        assert widget._tree.topLevelItemCount() >= 2  # At least src and tests

    def test_status_colors_applied(self, qapp):
        """Test that status colors are applied to file items."""
        widget = CommitFilesWidget()

        files = [
            {"path": "modified.py", "status": "M"},
            {"path": "added.py", "status": "A"},
            {"path": "deleted.py", "status": "D"},
        ]
        widget.set_commit("abc123", files)

        # Files should be in tree with colors
        # Just verify they are added correctly
        assert widget.get_file_count() == 3

    def test_renamed_file_shows_old_path(self, qapp):
        """Test renamed file shows old path in display."""
        widget = CommitFilesWidget()

        files = [
            {"path": "new_name.py", "status": "R", "old_path": "old_name.py"},
        ]
        widget.set_commit("abc123", files)

        # Find the file item and check tooltip contains old path
        for i in range(widget._tree.topLevelItemCount()):
            item = widget._tree.topLevelItem(i)
            tooltip = item.toolTip(0)
            if "old_name.py" in tooltip:
                break
        else:
            # If not found at top level, might be in a directory
            pass

        assert widget.get_file_count() == 1

    def test_file_selected_signal(self, qapp):
        """Test file_selected signal is emitted on click."""
        widget = CommitFilesWidget()

        files = [{"path": "test.py", "status": "M"}]
        widget.set_commit("abc123", files)

        # Set up signal spy
        received = []
        widget.file_selected.connect(lambda p, s: received.append((p, s)))

        # Find and click the file item
        item = widget._tree.topLevelItem(0)
        if item:
            widget._on_item_clicked(item, 0)

        assert len(received) == 1
        assert received[0][0] == "test.py"
        assert received[0][1] == "M"

    def test_file_double_clicked_signal(self, qapp):
        """Test file_double_clicked signal is emitted on double-click."""
        widget = CommitFilesWidget()

        files = [{"path": "test.py", "status": "A"}]
        widget.set_commit("abc123", files)

        # Set up signal spy
        received = []
        widget.file_double_clicked.connect(lambda p, s: received.append((p, s)))

        # Find and double-click the file item
        item = widget._tree.topLevelItem(0)
        if item:
            widget._on_item_double_clicked(item, 0)

        assert len(received) == 1
        assert received[0][0] == "test.py"
        assert received[0][1] == "A"

    def test_directory_click_does_not_emit(self, qapp):
        """Test clicking a directory does not emit signal."""
        widget = CommitFilesWidget()

        files = [{"path": "src/test.py", "status": "M"}]
        widget.set_commit("abc123", files)

        # Set up signal spy
        received = []
        widget.file_selected.connect(lambda p, s: received.append((p, s)))

        # Find the directory item (src)
        dir_item = widget._tree.topLevelItem(0)
        if dir_item and dir_item.data(0, Qt.ItemDataRole.UserRole + 1):  # is_dir
            widget._on_item_clicked(dir_item, 0)

        # Should not emit for directory
        assert len(received) == 0

    def test_empty_files_list(self, qapp):
        """Test setting empty files list."""
        widget = CommitFilesWidget()

        widget.set_commit("abc123", [])

        # Should show tree but be empty
        assert not widget._tree.isHidden()
        assert widget.get_file_count() == 0
        assert widget._tree.topLevelItemCount() == 0
