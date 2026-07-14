"""
Tests for ConflictListView.
"""

from pathlib import Path

import pytest

from pygitmerge.ui.conflict_list_view import ConflictListView
from pygitmerge.models.conflict import Conflict, ConflictType


def test_conflict_list_view_creation(qapp):
    """Test that ConflictListView can be created."""
    view = ConflictListView()

    assert view is not None
    assert view.conflict_table.columnCount() == 3


def test_set_conflicts(qapp):
    """Test setting conflicts."""
    view = ConflictListView()

    conflicts = [
        Conflict(file_path=Path("file1.txt"), conflict_type=ConflictType.CONTENT),
        Conflict(file_path=Path("file2.txt"), conflict_type=ConflictType.BOTH_ADDED),
    ]

    view.set_conflicts(conflicts)

    assert view.conflict_table.rowCount() == 2


def test_conflict_list_displays_file_path(qapp):
    """Test that file paths are displayed."""
    view = ConflictListView()

    conflicts = [
        Conflict(file_path=Path("test.txt"), conflict_type=ConflictType.CONTENT),
    ]

    view.set_conflicts(conflicts)

    item = view.conflict_table.item(0, 0)
    assert item.text() == "test.txt"


def test_conflict_list_displays_status(qapp):
    """Test that conflict status is displayed."""
    view = ConflictListView()

    conflicts = [
        Conflict(file_path=Path("resolved.txt"), conflict_type=ConflictType.CONTENT, resolved=True),
        Conflict(file_path=Path("unresolved.txt"), conflict_type=ConflictType.CONTENT, resolved=False),
    ]

    view.set_conflicts(conflicts)

    resolved_item = view.conflict_table.item(0, 2)
    unresolved_item = view.conflict_table.item(1, 2)

    assert "Resolved" in resolved_item.text()
    assert "Unresolved" in unresolved_item.text()


def test_get_selected_conflict(qapp):
    """Test getting selected conflict."""
    view = ConflictListView()

    conflicts = [
        Conflict(file_path=Path("file1.txt"), conflict_type=ConflictType.CONTENT),
        Conflict(file_path=Path("file2.txt"), conflict_type=ConflictType.CONTENT),
    ]

    view.set_conflicts(conflicts)

    # Select first row
    view.conflict_table.selectRow(0)

    selected = view.get_selected_conflict()
    assert selected is not None
    assert selected.file_path == Path("file1.txt")


def test_clear_conflicts(qapp):
    """Test clearing conflicts."""
    view = ConflictListView()

    conflicts = [
        Conflict(file_path=Path("file1.txt"), conflict_type=ConflictType.CONTENT),
    ]

    view.set_conflicts(conflicts)
    assert view.conflict_table.rowCount() == 1

    view.clear()
    assert view.conflict_table.rowCount() == 0


def test_view_button_disabled_when_no_selection(qapp):
    """Test that view button is disabled when nothing is selected."""
    view = ConflictListView()

    conflicts = [
        Conflict(file_path=Path("file1.txt"), conflict_type=ConflictType.CONTENT),
    ]

    view.set_conflicts(conflicts)

    # No selection
    assert view.view_button.isEnabled() is False


def test_view_button_enabled_when_selected(qapp):
    """Test that view button is enabled when conflict is selected."""
    view = ConflictListView()

    conflicts = [
        Conflict(file_path=Path("file1.txt"), conflict_type=ConflictType.CONTENT),
    ]

    view.set_conflicts(conflicts)
    view.conflict_table.selectRow(0)

    assert view.view_button.isEnabled() is True
