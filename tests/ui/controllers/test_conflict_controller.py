"""Tests for ConflictController."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

if TYPE_CHECKING:
    from pygitmerge.ui.controllers.conflict_controller import ConflictController


# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------


class TestConflictControllerInit:
    """Tests for ConflictController initialization."""

    def test_init(self, conflict_controller: ConflictController, mock_main_window: MagicMock):
        assert conflict_controller._window is mock_main_window


# ---------------------------------------------------------------------------
# on_resolve_conflict
# ---------------------------------------------------------------------------


class TestOnResolveConflict:
    """Tests for on_resolve_conflict method."""

    def test_no_git_wrapper(
        self, conflict_controller: ConflictController, mock_main_window: MagicMock
    ):
        mock_main_window._git_wrapper = None
        conflict_controller.on_resolve_conflict("file.txt")
        mock_main_window._on_refresh.assert_not_called()

    @patch("pygitmerge.ui.conflict_resolution_dialog.ConflictResolutionDialog")
    def test_opens_dialog(
        self,
        mock_dialog_cls,
        conflict_controller: ConflictController,
        mock_main_window: MagicMock,
    ):
        mock_dialog = MagicMock()
        mock_dialog_cls.return_value = mock_dialog

        conflict_controller.on_resolve_conflict("src/main.py")

        mock_dialog_cls.assert_called_once()
        # First arg is git_wrapper, second is Path
        call_args = mock_dialog_cls.call_args
        assert call_args[0][0] is mock_main_window._git_wrapper
        assert call_args[0][1] == Path("src/main.py")
        mock_dialog.exec.assert_called_once()

    @patch("pygitmerge.ui.conflict_resolution_dialog.ConflictResolutionDialog")
    def test_converts_string_to_path(
        self,
        mock_dialog_cls,
        conflict_controller: ConflictController,
        mock_main_window: MagicMock,
    ):
        mock_dialog = MagicMock()
        mock_dialog_cls.return_value = mock_dialog

        conflict_controller.on_resolve_conflict("some/file.txt")

        call_args = mock_dialog_cls.call_args
        assert isinstance(call_args[0][1], Path)

    @patch("pygitmerge.ui.conflict_resolution_dialog.ConflictResolutionDialog")
    def test_accepts_path_object(
        self,
        mock_dialog_cls,
        conflict_controller: ConflictController,
        mock_main_window: MagicMock,
    ):
        mock_dialog = MagicMock()
        mock_dialog_cls.return_value = mock_dialog

        conflict_controller.on_resolve_conflict(Path("some/file.txt"))

        call_args = mock_dialog_cls.call_args
        assert call_args[0][1] == Path("some/file.txt")


# ---------------------------------------------------------------------------
# on_conflict_resolved
# ---------------------------------------------------------------------------


class TestOnConflictResolved:
    """Tests for on_conflict_resolved method."""

    def test_updates_status_and_refreshes(
        self, conflict_controller: ConflictController, mock_main_window: MagicMock
    ):
        conflict_controller.on_conflict_resolved("config.txt")

        mock_main_window._status_label.setText.assert_called_once()
        status_text = mock_main_window._status_label.setText.call_args[0][0]
        assert "config.txt" in status_text

        mock_main_window._on_refresh.assert_called_once()
        mock_main_window._files_view.refresh_current_file.assert_called_once()
        mock_main_window._update_operation_menu_visibility.assert_called_once()
