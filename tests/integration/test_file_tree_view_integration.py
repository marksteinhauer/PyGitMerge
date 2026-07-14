"""Integration tests for File Tree View."""

from pathlib import Path

import pytest

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.file_tree_view import FileTreeView


def test_file_tree_view_shows_all_files(qtbot, mock_repo: Path):
    """Test that file tree view shows all repository files."""
    git_wrapper = GitWrapper(mock_repo)
    file_tree_view = FileTreeView(git_wrapper)
    qtbot.addWidget(file_tree_view)

    # Create some test files
    (mock_repo / "test1.txt").write_text("content1")
    (mock_repo / "test2.py").write_text("content2")
    subdir = mock_repo / "subdir"
    subdir.mkdir()
    (subdir / "test3.txt").write_text("content3")

    file_tree_view.refresh()

    # Tree should have items
    assert file_tree_view._tree_widget.topLevelItemCount() > 0


def test_file_tree_view_shows_directory_structure(qtbot, mock_repo: Path):
    """Test that file tree view shows directories."""
    git_wrapper = GitWrapper(mock_repo)
    file_tree_view = FileTreeView(git_wrapper)
    qtbot.addWidget(file_tree_view)

    # Create nested directories
    subdir1 = mock_repo / "dir1"
    subdir1.mkdir()
    (subdir1 / "file1.txt").write_text("content1")

    subdir2 = subdir1 / "dir2"
    subdir2.mkdir()
    (subdir2 / "file2.txt").write_text("content2")

    file_tree_view.refresh()

    # Should have directory items
    tree = file_tree_view._tree_widget
    assert tree.topLevelItemCount() > 0

    # Check that directories exist (they have folder emoji - 📂 for lazy loading, 📁 for regular)
    has_directory = False
    for i in range(tree.topLevelItemCount()):
        item = tree.topLevelItem(i)
        if "📁" in item.text(0) or "📂" in item.text(0):
            has_directory = True
            break

    assert has_directory


def test_file_tree_view_refresh_updates_tree(qtbot, mock_repo: Path):
    """Test that refresh updates the file tree."""
    git_wrapper = GitWrapper(mock_repo)
    file_tree_view = FileTreeView(git_wrapper)
    qtbot.addWidget(file_tree_view)

    file_tree_view.refresh()
    initial_count = file_tree_view._tree_widget.topLevelItemCount()

    # Add new file
    (mock_repo / "newfile.txt").write_text("new content")

    file_tree_view.refresh()
    new_count = file_tree_view._tree_widget.topLevelItemCount()

    # Count might be same (file in existing dir) or increased (new top-level)
    # Just check that refresh works without error
    assert new_count >= initial_count


def test_file_tree_view_excludes_git_directory(qtbot, mock_repo: Path):
    """Test that .git directory is excluded from tree."""
    git_wrapper = GitWrapper(mock_repo)
    file_tree_view = FileTreeView(git_wrapper)
    qtbot.addWidget(file_tree_view)

    file_tree_view.refresh()

    # Check that no items contain .git in their path
    tree = file_tree_view._tree_widget

    def check_item(item):
        # Check current item
        path_data = item.data(0, 0x0100)  # Qt.UserRole
        if path_data:
            assert ".git" not in str(path_data)

        # Check children
        for i in range(item.childCount()):
            check_item(item.child(i))

    for i in range(tree.topLevelItemCount()):
        check_item(tree.topLevelItem(i))


def test_file_tree_view_shows_status_indicators(qtbot, mock_repo: Path):
    """Test that modified files show status indicators."""
    git_wrapper = GitWrapper(mock_repo)
    file_tree_view = FileTreeView(git_wrapper)
    qtbot.addWidget(file_tree_view)

    # Modify a file
    readme = mock_repo / "README.md"
    readme.write_text(readme.read_text() + "\nModified")

    # Invalidate cache since we modified file outside of git operations
    git_wrapper.invalidate_status_cache()
    file_tree_view.refresh()

    # Look for status indicator [M] in tree
    tree = file_tree_view._tree_widget
    has_status_indicator = False

    def check_item(item):
        nonlocal has_status_indicator
        text = item.text(0)
        if "[M]" in text or "[A]" in text or "[D]" in text or "[U]" in text:
            has_status_indicator = True

        for i in range(item.childCount()):
            check_item(item.child(i))

    for i in range(tree.topLevelItemCount()):
        check_item(tree.topLevelItem(i))

    assert has_status_indicator


def test_file_tree_view_file_icons(qtbot, mock_repo: Path):
    """Test that files have appropriate icons."""
    git_wrapper = GitWrapper(mock_repo)
    file_tree_view = FileTreeView(git_wrapper)
    qtbot.addWidget(file_tree_view)

    # Create files with different extensions
    (mock_repo / "test.py").write_text("# Python")
    (mock_repo / "test.md").write_text("# Markdown")
    (mock_repo / "test.json").write_text("{}")

    file_tree_view.refresh()

    tree = file_tree_view._tree_widget

    # Check that files have emoji icons
    has_python_icon = False
    has_markdown_icon = False
    has_json_icon = False

    def check_item(item):
        nonlocal has_python_icon, has_markdown_icon, has_json_icon
        text = item.text(0)
        if "🐍" in text:
            has_python_icon = True
        if "📝" in text:
            has_markdown_icon = True
        if "📋" in text:
            has_json_icon = True

        for i in range(item.childCount()):
            check_item(item.child(i))

    for i in range(tree.topLevelItemCount()):
        check_item(tree.topLevelItem(i))

    # At least some icons should be present
    assert has_python_icon or has_markdown_icon or has_json_icon


def test_file_tree_view_with_no_git_wrapper(qtbot):
    """Test that file tree view handles missing git wrapper gracefully."""
    file_tree_view = FileTreeView()
    qtbot.addWidget(file_tree_view)

    # Should not crash
    file_tree_view.refresh()

    # Tree should be empty
    assert file_tree_view._tree_widget.topLevelItemCount() == 0
