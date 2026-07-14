"""
Tests for FetchDialog.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.fetch_dialog import FetchDialog


def test_fetch_dialog_creation(qapp, mock_repo: Path):
    """Test that FetchDialog can be created."""
    wrapper = GitWrapper(mock_repo)
    dialog = FetchDialog(wrapper)

    assert dialog is not None
    assert dialog.windowTitle() == "Fetch from Remote"


def test_fetch_dialog_default_settings(qapp, mock_repo: Path):
    """Test that default settings are origin-only, no prune."""
    wrapper = GitWrapper(mock_repo)
    dialog = FetchDialog(wrapper)

    settings = dialog.get_fetch_settings()
    assert settings["fetch_all"] is False
    assert settings["prune"] is False


def test_fetch_dialog_single_remote_no_combo(qapp, mock_repo: Path):
    """With one remote (or none) there is no remote picker, but the settings
    still name the remote to fetch (BUG-F1)."""
    wrapper = GitWrapper(mock_repo)
    # mock_repo has no remotes -> no combo, falls back to "origin".
    dialog = FetchDialog(wrapper)

    assert dialog._remote_combo is None
    settings = dialog.get_fetch_settings()
    assert settings["fetch_all"] is False
    assert settings["remote_name"] == "origin"


def test_fetch_dialog_prune_option(qapp, mock_repo: Path):
    """Test that prune checkbox works."""
    wrapper = GitWrapper(mock_repo)
    dialog = FetchDialog(wrapper)

    assert dialog._prune_check.isChecked() is False

    dialog._prune_check.setChecked(True)
    settings = dialog.get_fetch_settings()
    assert settings["prune"] is True


def _make_remote(name: str) -> MagicMock:
    """Create a mock remote object."""
    remote = MagicMock()
    remote.name = name
    return remote


def test_fetch_dialog_multiple_remotes_shows_combo(qapp, mock_repo: Path):
    """With multiple remotes a combo lists each one plus 'all'; the default is
    origin and it is returned by name (BUG-F1)."""
    wrapper = GitWrapper(mock_repo)

    remotes = [_make_remote("origin"), _make_remote("upstream")]
    with patch.object(wrapper, "list_remotes", return_value=remotes):
        dialog = FetchDialog(wrapper)

    assert dialog._remote_combo is not None
    # origin + upstream + "all remotes"
    assert dialog._remote_combo.count() == 3
    settings = dialog.get_fetch_settings()
    assert settings["fetch_all"] is False
    assert settings["remote_name"] == "origin"


def test_fetch_dialog_select_specific_remote(qapp, mock_repo: Path):
    """Selecting a specific non-origin remote returns that remote's name."""
    wrapper = GitWrapper(mock_repo)

    remotes = [_make_remote("origin"), _make_remote("upstream")]
    with patch.object(wrapper, "list_remotes", return_value=remotes):
        dialog = FetchDialog(wrapper)

    # Find and select the "upstream" entry by its userData.
    idx = next(
        i for i in range(dialog._remote_combo.count())
        if dialog._remote_combo.itemData(i) == "upstream"
    )
    dialog._remote_combo.setCurrentIndex(idx)
    settings = dialog.get_fetch_settings()
    assert settings["fetch_all"] is False
    assert settings["remote_name"] == "upstream"


def test_fetch_dialog_multiple_remotes_fetch_all(qapp, mock_repo: Path):
    """Test that selecting 'all remotes' works with multiple remotes."""
    wrapper = GitWrapper(mock_repo)

    remotes = [_make_remote("origin"), _make_remote("upstream")]
    with patch.object(wrapper, "list_remotes", return_value=remotes):
        dialog = FetchDialog(wrapper)

    # The last combo entry is the "all remotes" option.
    dialog._remote_combo.setCurrentIndex(dialog._remote_combo.count() - 1)
    settings = dialog.get_fetch_settings()
    assert settings["fetch_all"] is True
    assert settings["remote_name"] is None
