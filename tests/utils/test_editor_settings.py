"""Tests for the editor settings utility."""

from unittest.mock import MagicMock, patch

from pygitmerge.utils.editor_settings import (
    DEFAULT_FONT_FAMILY,
    DEFAULT_FONT_SIZE,
    DEFAULT_SYNTAX_HIGHLIGHTING,
    DEFAULT_TAB_WIDTH,
    EditorSettings,
    get_editor_font,
    get_tab_width,
    is_syntax_highlighting_enabled,
)


class TestGetEditorFont:
    """Tests for get_editor_font function."""

    def test_get_editor_font_default(self):
        """Test getting default editor font."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            with patch("pygitmerge.utils.editor_settings._editor_settings", None):
                instance = MagicMock()
                mock_settings.return_value = instance
                instance.value.side_effect = lambda key, default=None: default

                font = get_editor_font()

                assert font.family() == "Monospace"
                assert font.pointSize() == 10

    def test_get_editor_font_custom(self):
        """Test getting custom editor font."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            with patch("pygitmerge.utils.editor_settings._editor_settings", None):
                instance = MagicMock()
                mock_settings.return_value = instance

                def mock_value(key, default=None):
                    if key == "editor/font_family":
                        return "Courier New"
                    elif key == "editor/font_size":
                        return 14
                    return default

                instance.value.side_effect = mock_value

                font = get_editor_font()

                assert font.family() == "Courier New"
                assert font.pointSize() == 14


class TestGetTabWidth:
    """Tests for get_tab_width function."""

    def test_get_tab_width_default(self):
        """Test getting default tab width."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            with patch("pygitmerge.utils.editor_settings._editor_settings", None):
                instance = MagicMock()
                mock_settings.return_value = instance
                instance.value.return_value = 4

                width = get_tab_width()

                assert width == 4

    def test_get_tab_width_custom(self):
        """Test getting custom tab width."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            with patch("pygitmerge.utils.editor_settings._editor_settings", None):
                instance = MagicMock()
                mock_settings.return_value = instance
                instance.value.return_value = 2

                width = get_tab_width()

                assert width == 2


class TestSyntaxHighlighting:
    """Tests for syntax highlighting setting."""

    def test_syntax_highlighting_enabled_default(self):
        """Test that syntax highlighting is enabled by default."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            with patch("pygitmerge.utils.editor_settings._editor_settings", None):
                instance = MagicMock()
                mock_settings.return_value = instance
                instance.value.return_value = True

                enabled = is_syntax_highlighting_enabled()

                assert enabled is True

    def test_syntax_highlighting_disabled(self):
        """Test syntax highlighting when disabled."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            with patch("pygitmerge.utils.editor_settings._editor_settings", None):
                instance = MagicMock()
                mock_settings.return_value = instance
                instance.value.return_value = False

                enabled = is_syntax_highlighting_enabled()

                assert enabled is False

    def test_syntax_highlighting_settings_key(self):
        """Test that correct settings key is used."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            with patch("pygitmerge.utils.editor_settings._editor_settings", None):
                instance = MagicMock()
                mock_settings.return_value = instance
                instance.value.return_value = True

                is_syntax_highlighting_enabled()

                # Check that the right key was accessed
                calls = [str(c) for c in instance.value.call_args_list]
                assert any("editor/syntax_highlighting" in c for c in calls)


class TestEditorSettings:
    """Tests for EditorSettings class."""

    def test_default_values(self):
        """Test that defaults are properly defined."""
        assert DEFAULT_FONT_FAMILY == "Monospace"
        assert DEFAULT_FONT_SIZE == 10
        assert DEFAULT_TAB_WIDTH == 4
        assert DEFAULT_SYNTAX_HIGHLIGHTING is True

    def test_get_set_font_family(self):
        """Test getting and setting font family."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = "Arial"

            settings = EditorSettings()
            assert settings.get_font_family() == "Arial"

            settings.set_font_family("Helvetica")
            instance.setValue.assert_called_with("editor/font_family", "Helvetica")

    def test_get_set_font_size(self):
        """Test getting and setting font size."""
        with patch("pygitmerge.utils.editor_settings.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = 12

            settings = EditorSettings()
            assert settings.get_font_size() == 12

            settings.set_font_size(14)
            instance.setValue.assert_called_with("editor/font_size", 14)
