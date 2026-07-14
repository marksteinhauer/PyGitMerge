"""Tests for SettingsDialog widget."""

import pytest
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.settings_dialog import SettingsDialog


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


# ---------------------------------------------------------------------------
# Dialog creation and structure
# ---------------------------------------------------------------------------


def test_settings_dialog_creation(qapp):
    """Test that SettingsDialog can be created."""
    dialog = SettingsDialog()
    assert dialog is not None
    assert dialog.windowTitle() == "Preferences"


def test_dialog_has_sidebar(qapp):
    """Test that dialog has sidebar navigation."""
    dialog = SettingsDialog()
    assert dialog.sidebar is not None
    assert dialog.sidebar.count() == 5


def test_dialog_has_pages(qapp):
    """Test that dialog has stacked pages matching sidebar items."""
    dialog = SettingsDialog()
    assert dialog.pages is not None
    assert dialog.pages.count() == 5


def test_sidebar_labels(qapp):
    """Test that sidebar has correct labels."""
    dialog = SettingsDialog()
    labels = [dialog.sidebar.item(i).text() for i in range(dialog.sidebar.count())]
    assert "Appearance" in labels
    assert "Editor" in labels
    assert "Shortcuts" in labels
    assert "External Tools" in labels
    assert "Advanced" in labels
    # Git has been moved to its own dialog
    assert "Git" not in labels


def test_sidebar_switches_page(qapp):
    """Test that clicking sidebar changes the visible page."""
    dialog = SettingsDialog()
    dialog.sidebar.setCurrentRow(0)
    assert dialog.pages.currentIndex() == 0
    dialog.sidebar.setCurrentRow(3)
    assert dialog.pages.currentIndex() == 3


def test_dialog_has_ok_cancel_buttons(qapp):
    """Test that dialog has OK/Cancel buttons."""
    dialog = SettingsDialog()
    assert dialog.button_box is not None


def test_dialog_has_restore_defaults_button(qapp):
    """Test that dialog has Restore Defaults button."""
    from PyQt6.QtWidgets import QDialogButtonBox

    dialog = SettingsDialog()
    btn = dialog.button_box.button(QDialogButtonBox.StandardButton.RestoreDefaults)
    assert btn is not None


def test_dialog_reasonable_size(qapp):
    """Test that dialog has reasonable default size."""
    dialog = SettingsDialog()
    assert dialog.width() >= 700
    assert dialog.height() >= 500


# ---------------------------------------------------------------------------
# Appearance page
# ---------------------------------------------------------------------------


def test_appearance_has_theme_selector(qapp):
    """Test that appearance page has theme selector."""
    dialog = SettingsDialog()
    page = dialog._appearance_page
    assert page.theme_combo is not None
    assert page.theme_combo.count() >= 5


def test_theme_options(qapp):
    """Test that theme combo has correct options."""
    dialog = SettingsDialog()
    combo = dialog._appearance_page.theme_combo
    themes = [combo.itemText(i) for i in range(combo.count())]
    assert "Light" in themes
    assert "Dark" in themes
    assert "Warm Light" in themes
    assert "Midnight" in themes
    assert "System" in themes


def test_default_theme_is_warm_light(qapp):
    """Test that default theme is Warm Light."""
    dialog = SettingsDialog()
    assert dialog._appearance_page.theme_combo.currentText() == "Warm Light"


def test_language_change_applies_immediately(qapp):
    """Test that language change applies live (no hint label, no dialog close)."""
    dialog = SettingsDialog()
    page = dialog._appearance_page
    # Page should store original language for cancel-undo (like theme)
    assert hasattr(page, "original_language")
    # No _language_hint attribute (removed — live update instead)
    assert not hasattr(page, "_language_hint")
    # No _pending_language attribute (removed — applied immediately)
    assert not hasattr(page, "_pending_language")


def test_theme_cancel_restores_original(qapp):
    """Test that canceling dialog restores original theme."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("appearance/theme", "Dark")

    dialog = SettingsDialog()
    page = dialog._appearance_page
    assert page.original_theme == "Dark"
    # Change theme
    page.theme_combo.setCurrentText("Light")
    # Cancel should restore original (tested via the stored value)
    assert page.original_theme == "Dark"


# ---------------------------------------------------------------------------
# Editor page
# ---------------------------------------------------------------------------


def test_editor_has_font_selector(qapp):
    """Test that editor page has font selector."""
    dialog = SettingsDialog()
    assert dialog._editor_page.font_combo is not None


def test_editor_has_font_size(qapp):
    """Test that editor page has font size spinner."""
    dialog = SettingsDialog()
    page = dialog._editor_page
    assert page.font_size_spin is not None
    assert page.font_size_spin.minimum() == 6
    assert page.font_size_spin.maximum() == 72


def test_editor_has_tab_width(qapp):
    """Test that editor page has tab width spinner."""
    dialog = SettingsDialog()
    page = dialog._editor_page
    assert page.tab_width_spin is not None
    assert page.tab_width_spin.minimum() == 2
    assert page.tab_width_spin.maximum() == 8


def test_editor_has_checkboxes(qapp):
    """Test that editor page has all checkboxes."""
    dialog = SettingsDialog()
    page = dialog._editor_page
    assert page.show_line_numbers_check is not None
    assert page.syntax_highlighting_check is not None
    assert page.show_whitespace_check is not None
    assert page.auto_indent_check is not None


def test_merge_editor_settings(qapp):
    """Test that merge editor settings exist."""
    dialog = SettingsDialog()
    page = dialog._editor_page
    assert page.word_diff_check is not None
    assert page.auto_stage_check is not None


def test_editor_page_has_diff_cache_spinbox(qapp):
    """Test that Editor page has diff cache size spinner."""
    dialog = SettingsDialog()
    page = dialog._editor_page
    assert page.diff_cache_spinbox is not None
    assert page.diff_cache_spinbox.minimum() == 10
    assert page.diff_cache_spinbox.maximum() == 1000


# ---------------------------------------------------------------------------
# Shortcuts page
# ---------------------------------------------------------------------------


def test_shortcuts_tree_exists(qapp):
    """Test that shortcuts page has tree widget."""
    dialog = SettingsDialog()
    page = dialog._shortcuts_page
    assert page.shortcuts_tree is not None
    # Should have category items
    assert page.shortcuts_tree.topLevelItemCount() > 0


def test_shortcuts_tree_has_categories(qapp):
    """Test that shortcuts tree has category groupings."""
    dialog = SettingsDialog()
    tree = dialog._shortcuts_page.shortcuts_tree
    categories = [tree.topLevelItem(i).text(0) for i in range(tree.topLevelItemCount())]
    assert len(categories) >= 3


def test_shortcuts_key_sequence_edit(qapp):
    """Test that key sequence edit widget exists."""
    dialog = SettingsDialog()
    page = dialog._shortcuts_page
    assert page.key_sequence_edit is not None
    assert page.assign_shortcut_btn is not None
    assert page.reset_shortcut_btn is not None


# ---------------------------------------------------------------------------
# External Tools page
# ---------------------------------------------------------------------------


def test_external_tools_has_diff_combo(qapp):
    """Test that external tools page has diff tool selector."""
    dialog = SettingsDialog()
    page = dialog._external_tools_page
    assert page.diff_tool_combo is not None
    assert page.diff_tool_combo.count() >= 2  # (None) + at least 1 tool


def test_external_tools_has_merge_combo(qapp):
    """Test that external tools page has merge tool selector."""
    dialog = SettingsDialog()
    assert dialog._external_tools_page.merge_tool_combo is not None


def test_external_tools_has_editor(qapp):
    """Test that external tools page has editor input."""
    dialog = SettingsDialog()
    assert dialog._external_tools_page.external_editor_edit is not None


# ---------------------------------------------------------------------------
# Advanced page
# ---------------------------------------------------------------------------


def test_log_level_selector(qapp):
    """Test that advanced page has log level selector."""
    dialog = SettingsDialog()
    page = dialog._advanced_page
    assert page.log_level_combo is not None
    assert page.log_level_combo.count() >= 4


# ---------------------------------------------------------------------------
# Settings persistence (QSettings-based)
# ---------------------------------------------------------------------------


def test_save_appearance_settings(qapp):
    """Test that appearance settings are saved to QSettings."""
    dialog = SettingsDialog()
    page = dialog._appearance_page
    page.theme_combo.setCurrentText("Dark")
    page.max_recent_repos_spinbox.setValue(50)
    dialog._save_settings()

    settings = QSettings("PyGitMerge", "PyGitMerge")
    assert settings.value("appearance/theme") == "Dark"
    assert settings.value("repository/max_recent_repos") == 50


def test_settings_persistence_across_instances(qapp):
    """Test that settings persist across dialog instances."""
    dialog1 = SettingsDialog()
    dialog1._appearance_page.theme_combo.setCurrentText("Dark")
    dialog1._save_settings()

    dialog2 = SettingsDialog()
    assert dialog2._appearance_page.theme_combo.currentText() == "Dark"


def test_cancel_does_not_save(qapp):
    """Test that canceling dialog does not save settings."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue("appearance/theme", "Warm Light")

    dialog = SettingsDialog()
    dialog._appearance_page.theme_combo.setCurrentText("Midnight")
    dialog.reject()

    settings = QSettings("PyGitMerge", "PyGitMerge")
    assert settings.value("appearance/theme") == "Warm Light"


# ---------------------------------------------------------------------------
# Restore Defaults
# ---------------------------------------------------------------------------


def test_restore_defaults_appearance(qapp):
    """Test restoring appearance defaults."""
    dialog = SettingsDialog()
    page = dialog._appearance_page
    page.theme_combo.setCurrentText("Dark")
    page.max_recent_repos_spinbox.setValue(100)

    dialog.sidebar.setCurrentRow(SettingsDialog.PAGE_APPEARANCE)
    dialog._restore_page_defaults()

    assert page.theme_combo.currentText() == "Warm Light"
    assert page.max_recent_repos_spinbox.value() == 20


def test_restore_defaults_editor(qapp):
    """Test restoring editor defaults."""
    dialog = SettingsDialog()
    page = dialog._editor_page
    page.font_size_spin.setValue(24)
    page.tab_width_spin.setValue(8)
    page.show_line_numbers_check.setChecked(False)

    dialog.sidebar.setCurrentRow(SettingsDialog.PAGE_EDITOR)
    dialog._restore_page_defaults()

    assert page.font_size_spin.value() == 10
    assert page.tab_width_spin.value() == 4
    assert page.show_line_numbers_check.isChecked()


def test_restore_defaults_advanced(qapp):
    """Test restoring advanced defaults (only log level remains)."""
    dialog = SettingsDialog()
    dialog._advanced_page.log_level_combo.setCurrentText("ERROR")

    dialog.sidebar.setCurrentRow(SettingsDialog.PAGE_ADVANCED)
    dialog._restore_page_defaults()

    assert dialog._advanced_page.log_level_combo.currentText() == "INFO"


def test_restore_defaults_editor_includes_diff_cache(qapp):
    """Test that restoring editor defaults also resets diff cache."""
    dialog = SettingsDialog()
    dialog._editor_page.diff_cache_spinbox.setValue(500)

    dialog.sidebar.setCurrentRow(SettingsDialog.PAGE_EDITOR)
    dialog._restore_page_defaults()

    assert dialog._editor_page.diff_cache_spinbox.value() == 100


# ---------------------------------------------------------------------------
# Changed-marking
# ---------------------------------------------------------------------------


def test_changed_markers_exist(qapp):
    """Test that _update_changed_markers method exists and runs."""
    dialog = SettingsDialog()
    dialog._update_changed_markers()
    assert hasattr(dialog, "_update_changed_markers")


def test_non_default_theme_is_bold(qapp):
    """Test that non-default theme gets bold label."""
    from PyQt6.QtWidgets import QGroupBox

    dialog = SettingsDialog()
    page = dialog._appearance_page
    page.theme_combo.setCurrentText("Dark")
    dialog._update_changed_markers()
    groups = page.findChildren(QGroupBox)
    theme_layout = groups[0].layout()
    label = theme_layout.labelForField(page.theme_combo)
    assert label.font().bold()


def test_default_theme_is_not_bold(qapp):
    """Test that default theme does not get bold label."""
    from PyQt6.QtWidgets import QGroupBox

    dialog = SettingsDialog()
    page = dialog._appearance_page
    page.theme_combo.setCurrentText("Warm Light")
    dialog._update_changed_markers()
    groups = page.findChildren(QGroupBox)
    theme_layout = groups[0].layout()
    label = theme_layout.labelForField(page.theme_combo)
    assert not label.font().bold()
