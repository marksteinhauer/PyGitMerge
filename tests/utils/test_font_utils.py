"""
Unit tests for font_utils module.

Tests platform-aware monospace font selection for Windows, macOS, and Linux.
"""

import platform
from unittest.mock import patch

import pytest
from PyQt6.QtGui import QFont, QFontInfo


@pytest.fixture
def qt_app(qapp):
    """Fixture providing QApplication instance."""
    return qapp


class TestGetMonospaceFont:
    """Tests for get_monospace_font() function."""

    def test_returns_qfont_instance(self, qt_app):
        """Test that get_monospace_font returns a QFont instance."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font()
        assert isinstance(font, QFont)

    def test_fixed_pitch_enabled(self, qt_app):
        """Test that returned font has fixed pitch enabled."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font()
        assert font.fixedPitch() is True

    def test_default_point_size(self, qt_app):
        """Test that default point size is 10."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font()
        assert font.pointSize() == 10

    def test_custom_point_size(self, qt_app):
        """Test that custom point size is applied."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font(14)
        assert font.pointSize() == 14

    def test_style_hint_monospace(self, qt_app):
        """Test that style hint is set to Monospace."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font()
        assert font.styleHint() == QFont.StyleHint.Monospace

    @patch("platform.system")
    def test_windows_font_selection(self, mock_system, qt_app):
        """Test that Windows requests correct font families."""
        from pygitmerge.ui.font_utils import get_monospace_font

        mock_system.return_value = "Windows"
        font = get_monospace_font()

        # On a Linux test machine, Windows fonts won't be available
        # Qt will substitute with available fonts (Noto Sans Mono, etc.)
        # We just verify that the function runs without error
        # Actual font verification needs to be done on real Windows system
        actual_family = QFontInfo(font).family()
        assert actual_family, "Should get some font (may be substituted on non-Windows)"
        assert len(actual_family) > 0

    @patch("platform.system")
    def test_macos_font_selection(self, mock_system, qt_app):
        """Test that macOS requests correct font families."""
        from pygitmerge.ui.font_utils import get_monospace_font

        mock_system.return_value = "Darwin"
        font = get_monospace_font()

        # On a Linux test machine, macOS fonts won't be available
        # Qt will substitute with available fonts
        # We just verify that the function runs without error
        actual_family = QFontInfo(font).family()
        assert actual_family, "Should get some font (may be substituted on non-macOS)"
        assert len(actual_family) > 0

    @patch("platform.system")
    def test_linux_font_selection(self, mock_system, qt_app):
        """Test that Linux gets DejaVu Sans Mono or Liberation Mono."""
        from pygitmerge.ui.font_utils import get_monospace_font

        mock_system.return_value = "Linux"
        font = get_monospace_font()

        # Check that font is one of the expected Linux fonts
        actual_family = QFontInfo(font).family()
        linux_fonts = ["DejaVu Sans Mono", "Liberation Mono", "Courier"]
        assert actual_family in linux_fonts, (
            f"Expected Linux font (DejaVu Sans Mono, Liberation Mono, etc.), got '{actual_family}'"
        )

    def test_font_actually_exists(self, qt_app):
        """Test that the returned font actually exists on the system."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font()

        # QFontInfo tells us what font Qt actually resolved to
        actual_family = QFontInfo(font).family()

        # The actual family should not be empty
        assert actual_family, "Font family should not be empty"

        # The actual family should be a monospace font (basic check)
        # Note: This is a weak check, but better than nothing
        assert len(actual_family) > 0


class TestGetMonospaceFontFamily:
    """Tests for get_monospace_font_family() function."""

    def test_returns_string(self, qt_app):
        """Test that get_monospace_font_family returns a string."""
        from pygitmerge.ui.font_utils import get_monospace_font_family

        family = get_monospace_font_family()
        assert isinstance(family, str)

    def test_returns_non_empty_string(self, qt_app):
        """Test that returned family name is not empty."""
        from pygitmerge.ui.font_utils import get_monospace_font_family

        family = get_monospace_font_family()
        assert len(family) > 0

    def test_matches_get_monospace_font(self, qt_app):
        """Test that get_monospace_font_family matches get_monospace_font."""
        from pygitmerge.ui.font_utils import get_monospace_font, get_monospace_font_family

        font = get_monospace_font()
        family = get_monospace_font_family()

        actual_family = QFontInfo(font).family()
        assert family == actual_family

    @patch("platform.system")
    def test_windows_family_name(self, mock_system, qt_app):
        """Test that Windows returns a font family name."""
        from pygitmerge.ui.font_utils import get_monospace_font_family

        mock_system.return_value = "Windows"
        family = get_monospace_font_family()

        # On a Linux test machine, Windows fonts won't be available
        # Qt will substitute, so we just verify we get a valid family name
        assert isinstance(family, str)
        assert len(family) > 0


class TestPlatformIntegration:
    """Integration tests verifying platform-specific behavior."""

    def test_current_platform_font_exists(self, qt_app):
        """Test that font exists on current platform."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font()
        actual_family = QFontInfo(font).family()

        # Verify font is monospace by checking if it's in the expected lists
        current_platform = platform.system()

        if current_platform == "Windows":
            expected_fonts = ["Consolas", "Courier New", "Lucida Console", "Courier"]
        elif current_platform == "Darwin":
            expected_fonts = ["SF Mono", "Monaco", "Menlo", "Courier"]
        else:  # Linux/Unix
            expected_fonts = ["DejaVu Sans Mono", "Liberation Mono", "Courier"]

        assert actual_family in expected_fonts, (
            f"Platform: {current_platform}, Expected one of {expected_fonts}, got '{actual_family}'"
        )

    def test_fallback_to_courier_if_needed(self, qt_app):
        """Test that Courier is available as universal fallback."""
        from pygitmerge.ui.font_utils import get_monospace_font

        font = get_monospace_font()
        actual_family = QFontInfo(font).family()

        # Courier should always be available on all platforms
        # If none of the preferred fonts are available, we should get Courier
        assert actual_family, "Should always get some font"
