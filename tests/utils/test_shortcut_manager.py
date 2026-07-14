"""Tests for the shortcut manager utility."""

from unittest.mock import MagicMock, patch

import pytest

from pygitmerge.utils.shortcut_manager import (
    DEFAULT_SHORTCUTS,
    ShortcutCategory,
    ShortcutDef,
    ShortcutManager,
    get_shortcut,
    get_shortcut_manager,
)


class TestShortcutDef:
    """Tests for ShortcutDef dataclass."""

    def test_create_shortcut_def(self):
        """Test creating a shortcut definition."""
        shortcut = ShortcutDef(
            id="test.action",
            name="Test Action",
            default_key="Ctrl+T",
            category=ShortcutCategory.FILE,
            description="A test shortcut",
        )

        assert shortcut.id == "test.action"
        assert shortcut.name == "Test Action"
        assert shortcut.default_key == "Ctrl+T"
        assert shortcut.category == ShortcutCategory.FILE
        assert shortcut.description == "A test shortcut"

    def test_shortcut_def_without_description(self):
        """Test creating a shortcut definition without description."""
        shortcut = ShortcutDef(
            id="test.action",
            name="Test Action",
            default_key="Ctrl+T",
            category=ShortcutCategory.EDIT,
        )

        assert shortcut.description == ""


class TestDefaultShortcuts:
    """Tests for default shortcuts configuration."""

    def test_default_shortcuts_exist(self):
        """Test that default shortcuts are defined."""
        assert len(DEFAULT_SHORTCUTS) > 0

    def test_file_shortcuts_exist(self):
        """Test that file menu shortcuts exist."""
        assert "file.open" in DEFAULT_SHORTCUTS
        assert "file.exit" in DEFAULT_SHORTCUTS

    def test_git_shortcuts_exist(self):
        """Test that git shortcuts exist."""
        assert "git.commit" in DEFAULT_SHORTCUTS
        assert "git.fetch" in DEFAULT_SHORTCUTS

    def test_merge_editor_shortcuts_exist(self):
        """Test that merge editor shortcuts exist."""
        assert "merge.next_conflict" in DEFAULT_SHORTCUTS
        assert "merge.accept_left" in DEFAULT_SHORTCUTS


class TestShortcutManager:
    """Tests for ShortcutManager class."""

    @pytest.fixture
    def mock_settings(self):
        """Create a mock QSettings."""
        with patch("pygitmerge.utils.shortcut_manager.QSettings") as mock:
            instance = MagicMock()
            mock.return_value = instance
            instance.value.return_value = None
            yield instance

    def test_get_default_shortcut(self, mock_settings):
        """Test getting a default shortcut."""
        manager = ShortcutManager()

        # Should return default when no custom value exists
        shortcut = manager.get_shortcut("file.open")
        assert shortcut == "Ctrl+O"

    def test_get_custom_shortcut(self, mock_settings):
        """Test getting a custom shortcut."""
        mock_settings.value.return_value = "Ctrl+Shift+O"

        manager = ShortcutManager()

        # Should return custom value
        shortcut = manager.get_shortcut("file.open")
        assert shortcut == "Ctrl+Shift+O"

    def test_get_nonexistent_shortcut(self, mock_settings):
        """Test getting a nonexistent shortcut."""
        manager = ShortcutManager()

        shortcut = manager.get_shortcut("nonexistent.shortcut")
        assert shortcut == ""

    def test_set_shortcut(self, mock_settings):
        """Test setting a custom shortcut."""
        manager = ShortcutManager()

        manager.set_shortcut("file.open", "Ctrl+Alt+O")

        # Should save to settings
        mock_settings.setValue.assert_called()

    def test_set_shortcut_to_default_removes_custom(self, mock_settings):
        """Test that setting to default value removes custom setting."""
        manager = ShortcutManager()

        # Set to default value
        manager.set_shortcut("file.open", "Ctrl+O")

        # Should remove the custom setting
        mock_settings.remove.assert_called()

    def test_reset_shortcut(self, mock_settings):
        """Test resetting a shortcut to default."""
        manager = ShortcutManager()

        manager.reset_shortcut("file.open")

        mock_settings.remove.assert_called_with("shortcuts/file.open")

    def test_reset_all_shortcuts(self, mock_settings):
        """Test resetting all shortcuts."""
        manager = ShortcutManager()

        manager.reset_all_shortcuts()

        # Should remove all custom shortcuts
        assert mock_settings.remove.call_count >= len(DEFAULT_SHORTCUTS)

    def test_get_all_shortcuts(self, mock_settings):
        """Test getting all shortcuts."""
        manager = ShortcutManager()

        shortcuts = manager.get_all_shortcuts()

        assert len(shortcuts) == len(DEFAULT_SHORTCUTS)
        for _shortcut_id, (defn, current) in shortcuts.items():
            assert isinstance(defn, ShortcutDef)
            assert isinstance(current, str)

    def test_get_shortcuts_by_category(self, mock_settings):
        """Test getting shortcuts organized by category."""
        manager = ShortcutManager()

        by_category = manager.get_shortcuts_by_category()

        # Should have some categories
        assert len(by_category) > 0

        # Each category should have shortcuts
        for category, shortcuts in by_category.items():
            assert isinstance(category, ShortcutCategory)
            assert len(shortcuts) > 0

    def test_is_key_used_detects_conflict(self, mock_settings):
        """Test detecting shortcut conflicts."""
        manager = ShortcutManager()

        # Ctrl+O is used by file.open
        conflict = manager.is_key_used("Ctrl+O")
        assert conflict == "file.open"

    def test_is_key_used_excludes_self(self, mock_settings):
        """Test that conflict check can exclude current shortcut."""
        manager = ShortcutManager()

        # Ctrl+O is used by file.open, but exclude it
        conflict = manager.is_key_used("Ctrl+O", exclude_id="file.open")
        assert conflict is None

    def test_is_key_used_no_conflict(self, mock_settings):
        """Test no conflict for unused key."""
        manager = ShortcutManager()

        conflict = manager.is_key_used("Ctrl+Alt+Shift+X")
        assert conflict is None


class TestConvenienceFunctions:
    """Tests for module-level convenience functions."""

    @patch("pygitmerge.utils.shortcut_manager._shortcut_manager", None)
    def test_get_shortcut_manager_creates_singleton(self):
        """Test that get_shortcut_manager creates a singleton."""
        with patch("pygitmerge.utils.shortcut_manager.QSettings"):
            manager1 = get_shortcut_manager()
            manager2 = get_shortcut_manager()

            assert manager1 is manager2

    def test_get_shortcut_convenience(self):
        """Test the get_shortcut convenience function."""
        with patch("pygitmerge.utils.shortcut_manager.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = None  # No custom shortcut

            with patch("pygitmerge.utils.shortcut_manager._shortcut_manager", None):
                shortcut = get_shortcut("file.open")
                assert shortcut == "Ctrl+O"
