"""Tests for GitSettingsDialog widget and git config helpers."""

from unittest.mock import patch

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from PyQt6.QtWidgets import QListWidget, QStackedWidget

from pygitmerge.ui.git_settings_dialog import (
    GitSettingsDialog,
    load_all_git_config,
    read_all_aliases,
    read_git_config,
    write_git_config,
)


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture(autouse=True)
def clear_settings():
    """Clear QSettings before each test."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.clear()
    yield
    settings.clear()


@pytest.fixture()
def empty_git_config():
    """Provide an empty git config dict for dialog construction."""
    return {
        "user_name": "",
        "user_email": "",
        "default_branch": "",
        "autocrlf": "",
        "pull_rebase": "",
        "push_default": "",
        "aliases": {},
    }


@pytest.fixture()
def sample_git_config():
    """Provide a sample git config dict for dialog construction."""
    return {
        "user_name": "John Doe",
        "user_email": "john@example.com",
        "default_branch": "main",
        "autocrlf": "true",
        "pull_rebase": "false",
        "push_default": "simple",
        "aliases": {"co": "checkout", "st": "status"},
    }


# ---------------------------------------------------------------------------
# Dialog creation and structure
# ---------------------------------------------------------------------------


def test_dialog_creation(qapp, empty_git_config):
    """Test that GitSettingsDialog can be created."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog is not None
    assert dialog.windowTitle() == "Git Configuration"


# ---------------------------------------------------------------------------
# Sidebar structure
# ---------------------------------------------------------------------------


def test_has_sidebar(qapp, empty_git_config):
    """Test that dialog has a sidebar (QListWidget)."""
    dialog = GitSettingsDialog(empty_git_config)
    assert isinstance(dialog.sidebar, QListWidget)
    assert dialog.sidebar.objectName() == "settingsSidebar"


def test_sidebar_has_five_items(qapp, empty_git_config):
    """Test that sidebar has exactly 5 items."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.sidebar.count() == 5


def test_sidebar_labels(qapp, empty_git_config):
    """Test that sidebar labels match expected page names."""
    dialog = GitSettingsDialog(empty_git_config)
    labels = [dialog.sidebar.item(i).text() for i in range(dialog.sidebar.count())]
    assert labels == ["General", "Identity", "Behavior", "Aliases", "SSH"]


def test_has_stacked_pages(qapp, empty_git_config):
    """Test that dialog has a QStackedWidget with 5 pages."""
    dialog = GitSettingsDialog(empty_git_config)
    assert isinstance(dialog.pages, QStackedWidget)
    assert dialog.pages.count() == 5


def test_sidebar_switches_page(qapp, empty_git_config):
    """Test that clicking sidebar items switches the page."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog.sidebar.setCurrentRow(1)
    assert dialog.pages.currentIndex() == 1
    dialog.sidebar.setCurrentRow(3)
    assert dialog.pages.currentIndex() == 3
    dialog.sidebar.setCurrentRow(0)
    assert dialog.pages.currentIndex() == 0


def test_dialog_has_ok_cancel_buttons(qapp, empty_git_config):
    """Test that dialog has OK/Cancel buttons."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.button_box is not None


def test_dialog_has_restore_defaults_button(qapp, empty_git_config):
    """Test that dialog has Restore Defaults button."""
    from PyQt6.QtWidgets import QDialogButtonBox

    dialog = GitSettingsDialog(empty_git_config)
    btn = dialog.button_box.button(QDialogButtonBox.StandardButton.RestoreDefaults)
    assert btn is not None


# ---------------------------------------------------------------------------
# Fields exist
# ---------------------------------------------------------------------------


def test_has_backend_selector(qapp, empty_git_config):
    """Test that dialog has git backend selector."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.git_backend_combo is not None


def test_has_user_name_field(qapp, empty_git_config):
    """Test that dialog has user.name field."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.git_user_name_edit is not None


def test_has_user_email_field(qapp, empty_git_config):
    """Test that dialog has user.email field."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.git_user_email_edit is not None


def test_has_default_branch(qapp, empty_git_config):
    """Test that dialog has default branch selector."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.default_branch_combo is not None
    assert dialog.default_branch_combo.isEditable()


def test_has_behavior_settings(qapp, empty_git_config):
    """Test that dialog has pull/push behavior settings."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.autocrlf_combo is not None
    assert dialog.pull_rebase_combo is not None
    assert dialog.push_default_combo is not None


def test_has_clone_dir(qapp, empty_git_config):
    """Test that dialog has clone directory field."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.default_clone_dir_edit is not None


def test_has_warn_uncommitted_checkbox(qapp, empty_git_config):
    """Test that dialog has warn uncommitted checkbox."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog.warn_uncommitted_checkbox is not None


def test_has_alias_table(qapp, empty_git_config):
    """Test that dialog has alias table."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog._alias_table is not None
    assert dialog._alias_table.columnCount() == 2


def test_has_alias_buttons(qapp, empty_git_config):
    """Test that dialog has Add/Remove alias buttons."""
    dialog = GitSettingsDialog(empty_git_config)
    assert dialog._add_alias_btn is not None
    assert dialog._remove_alias_btn is not None


# ---------------------------------------------------------------------------
# Pre-loaded data population
# ---------------------------------------------------------------------------


def test_populates_identity(qapp, sample_git_config):
    """Test that dialog populates identity from pre-loaded config."""
    dialog = GitSettingsDialog(sample_git_config)
    assert dialog.git_user_name_edit.text() == "John Doe"
    assert dialog.git_user_email_edit.text() == "john@example.com"


def test_populates_aliases(qapp, sample_git_config):
    """Test that dialog populates alias table from pre-loaded config."""
    dialog = GitSettingsDialog(sample_git_config)
    assert dialog._alias_table.rowCount() == 2


def test_populates_behavior_combos(qapp, sample_git_config):
    """Test that dialog populates pull/push combos from pre-loaded config."""
    dialog = GitSettingsDialog(sample_git_config)
    assert dialog.autocrlf_combo.currentData() == "true"
    assert dialog.pull_rebase_combo.currentData() == "false"
    assert dialog.push_default_combo.currentData() == "simple"


# ---------------------------------------------------------------------------
# Save settings
# ---------------------------------------------------------------------------


@patch("pygitmerge.ui.git_settings_dialog.write_git_config")
@patch("pygitmerge.ui.git_settings_dialog.read_all_aliases", return_value={})
def test_save_writes_git_config(mock_aliases, mock_write, qapp, empty_git_config):
    """Test that saving writes to git config."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog.git_user_name_edit.setText("Test User")
    dialog.git_user_email_edit.setText("test@example.com")
    dialog._save_settings()

    mock_write.assert_any_call("user.name", "Test User")
    mock_write.assert_any_call("user.email", "test@example.com")


def test_save_writes_qsettings(qapp, empty_git_config):
    """Test that saving writes app settings to QSettings."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog.default_clone_dir_edit.setText("/tmp/clones")
    dialog.warn_uncommitted_checkbox.setChecked(False)
    dialog.git_backend_combo.setCurrentText("pygit2")
    dialog._save_settings()

    settings = QSettings("PyGitMerge", "PyGitMerge")
    assert settings.value("repository/default_clone_dir") == "/tmp/clones"
    assert settings.value("warnings/warn_uncommitted_on_checkout", type=bool) is False
    assert settings.value("advanced/git_backend") == "pygit2"


# ---------------------------------------------------------------------------
# Aliases
# ---------------------------------------------------------------------------


def test_add_alias_inserts_row(qapp, empty_git_config):
    """Test that clicking Add inserts a new empty row."""
    dialog = GitSettingsDialog(empty_git_config)
    initial_rows = dialog._alias_table.rowCount()
    dialog._on_add_alias()
    assert dialog._alias_table.rowCount() == initial_rows + 1


def test_remove_alias_removes_row(qapp, empty_git_config):
    """Test that clicking Remove deletes the selected row."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog._on_add_alias()
    dialog._alias_table.setCurrentCell(0, 0)
    dialog._on_remove_alias()
    assert dialog._alias_table.rowCount() == 0


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def test_email_validation_valid(qapp, empty_git_config):
    """Test that valid email does not set red border."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog._validate_email("user@example.com")
    assert "red" not in dialog.git_user_email_edit.styleSheet()


def test_email_validation_invalid(qapp, empty_git_config):
    """Test that invalid email sets red border."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog._validate_email("not-an-email")
    assert "red" in dialog.git_user_email_edit.styleSheet()


def test_email_validation_empty_is_valid(qapp, empty_git_config):
    """Test that empty email is considered valid."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog._validate_email("")
    assert "red" not in dialog.git_user_email_edit.styleSheet()


def test_clone_dir_validation_invalid(qapp, empty_git_config):
    """Test that non-existent path sets red border."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog._validate_clone_dir("/nonexistent/path/that/does/not/exist")
    assert "red" in dialog.default_clone_dir_edit.styleSheet()


def test_clone_dir_validation_empty_is_valid(qapp, empty_git_config):
    """Test that empty clone dir is considered valid."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog._validate_clone_dir("")
    assert "red" not in dialog.default_clone_dir_edit.styleSheet()


# ---------------------------------------------------------------------------
# Restore Defaults
# ---------------------------------------------------------------------------


def test_restore_defaults(qapp, sample_git_config):
    """Test restoring defaults resets behavior combos."""
    dialog = GitSettingsDialog(sample_git_config)
    dialog._restore_defaults()

    assert dialog.git_backend_combo.currentText() == "Auto"
    assert dialog.default_branch_combo.currentText() == "main"
    assert dialog.autocrlf_combo.currentIndex() == 0
    assert dialog.pull_rebase_combo.currentIndex() == 0
    assert dialog.push_default_combo.currentIndex() == 0
    assert dialog.default_clone_dir_edit.text() == ""
    assert dialog.warn_uncommitted_checkbox.isChecked()


# ---------------------------------------------------------------------------
# Bold-marker (changed value indicators)
# ---------------------------------------------------------------------------


def test_bold_marker_default_values_not_bold(qapp, empty_git_config):
    """Test that default values have non-bold labels."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog._restore_defaults()
    # Backend label should not be bold (default = "Auto")
    label = dialog._backend_form.labelForField(dialog.git_backend_combo)
    assert label is not None
    assert not label.font().bold()


def test_bold_marker_changed_backend(qapp, empty_git_config):
    """Test that non-default backend gets a bold label."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog.git_backend_combo.setCurrentText("pygit2")
    label = dialog._backend_form.labelForField(dialog.git_backend_combo)
    assert label is not None
    assert label.font().bold()


def test_bold_marker_warn_uncommitted_off(qapp, empty_git_config):
    """Test that unchecking warn-uncommitted makes its label bold."""
    dialog = GitSettingsDialog(empty_git_config)
    dialog.warn_uncommitted_checkbox.setChecked(False)
    assert dialog.warn_uncommitted_checkbox.font().bold()


# ---------------------------------------------------------------------------
# Git config helper functions
# ---------------------------------------------------------------------------


@patch("pygitmerge.ui.git_settings_dialog.subprocess.run")
def test_read_git_config(mock_run):
    """Test reading git config values."""
    mock_run.return_value = type("Result", (), {"returncode": 0, "stdout": "John Doe\n"})()
    assert read_git_config("user.name") == "John Doe"


@patch("pygitmerge.ui.git_settings_dialog.subprocess.run")
def test_read_git_config_not_set(mock_run):
    """Test reading unset git config returns empty string."""
    mock_run.return_value = type("Result", (), {"returncode": 1, "stdout": ""})()
    assert read_git_config("some.key") == ""


@patch("pygitmerge.ui.git_settings_dialog.subprocess.run")
def test_read_git_config_no_git(mock_run):
    """Test reading git config when git is not installed."""
    mock_run.side_effect = FileNotFoundError
    assert read_git_config("user.name") == ""


@patch("pygitmerge.ui.git_settings_dialog.subprocess.run")
def test_write_git_config(mock_run):
    """Test writing git config values."""
    mock_run.return_value = type("Result", (), {"returncode": 0})()
    assert write_git_config("user.name", "Jane Doe") is True


@patch("pygitmerge.ui.git_settings_dialog.subprocess.run")
def test_write_git_config_unset(mock_run):
    """Test unsetting git config values."""
    mock_run.return_value = type("Result", (), {"returncode": 0})()
    assert write_git_config("some.key", "") is True


@patch("pygitmerge.ui.git_settings_dialog.subprocess.run")
def test_read_all_aliases(mock_run):
    """Test reading aliases from git config."""
    mock_run.return_value = type(
        "Result", (), {"returncode": 0, "stdout": "alias.co checkout\nalias.st status\n"}
    )()
    aliases = read_all_aliases()
    assert aliases == {"co": "checkout", "st": "status"}


@patch("pygitmerge.ui.git_settings_dialog.subprocess.run")
def test_load_all_git_config(mock_run):
    """Test load_all_git_config aggregates all config reads."""
    call_map = {
        ("user.name",): "John Doe",
        ("user.email",): "john@example.com",
        ("init.defaultBranch",): "main",
        ("core.autocrlf",): "true",
        ("pull.rebase",): "",
        ("push.default",): "simple",
    }

    def side_effect(cmd, **kwargs):
        # Handle alias read (--get-regexp)
        if "--get-regexp" in cmd:
            return type("Result", (), {"returncode": 0, "stdout": "alias.co checkout\n"})()
        # Handle individual key reads (--get)
        key = cmd[-1]
        stdout = call_map.get((key,), "")
        rc = 0 if stdout else 1
        return type("Result", (), {"returncode": rc, "stdout": stdout + "\n"})()

    mock_run.side_effect = side_effect

    config = load_all_git_config()
    assert config["user_name"] == "John Doe"
    assert config["user_email"] == "john@example.com"
    assert config["default_branch"] == "main"
    assert config["autocrlf"] == "true"
    assert config["push_default"] == "simple"
    assert config["aliases"] == {"co": "checkout"}
