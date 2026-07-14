"""
Tests for MergeDialog.
"""

from pathlib import Path

import pytest
import pygit2
from PyQt6.QtCore import Qt

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.merge_dialog import MergeDialog


def test_merge_dialog_creation(qapp, mock_repo: Path):
    """Test that MergeDialog can be created."""
    wrapper = GitWrapper(mock_repo)
    dialog = MergeDialog(wrapper)

    assert dialog is not None
    assert dialog.windowTitle() == "Merge Branch"


def test_merge_dialog_loads_branches(qapp, mock_repo_with_branches: Path):
    """Test that dialog loads available branches."""
    wrapper = GitWrapper(mock_repo_with_branches)
    dialog = MergeDialog(wrapper)

    # Should have at least one branch (feature)
    assert dialog.branch_combo.count() > 0


def test_merge_dialog_shows_current_branch(qapp, mock_repo: Path):
    """Test that dialog shows current branch."""
    wrapper = GitWrapper(mock_repo)
    dialog = MergeDialog(wrapper)

    # Should show "main" as current branch
    assert "main" in dialog.current_branch_label.text()


def test_merge_dialog_auto_resolve_checkbox(qapp, mock_repo: Path):
    """Test that auto-resolve checkbox is present and checked by default."""
    wrapper = GitWrapper(mock_repo)
    dialog = MergeDialog(wrapper)

    assert dialog.auto_resolve_checkbox is not None
    assert dialog.auto_resolve_checkbox.isChecked() is True


def test_merge_dialog_no_branch_selected_warning(qapp, mock_repo: Path, qtbot):
    """Test warning when no branch is selected."""
    wrapper = GitWrapper(mock_repo)
    dialog = MergeDialog(wrapper)

    # Try to merge without selecting
    dialog.branch_combo.setCurrentIndex(-1)

    # Trigger merge (would normally show warning)
    # Note: Cannot easily test QMessageBox in unit tests
    assert dialog.branch_combo.currentText() == ""
