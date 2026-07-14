"""Tests for the i18n (internationalization) utility."""

from pathlib import Path
from unittest.mock import MagicMock, patch

from pygitmerge.utils.i18n import (
    DEFAULT_LANGUAGE,
    SUPPORTED_LANGUAGES,
    get_available_languages,
    get_current_language,
    get_system_language,
    get_translations_dir,
    set_language,
)


class TestSupportedLanguages:
    """Tests for supported languages configuration."""

    def test_english_is_supported(self):
        """Test that English is supported."""
        assert "en" in SUPPORTED_LANGUAGES
        assert SUPPORTED_LANGUAGES["en"] == "English"

    def test_german_is_supported(self):
        """Test that German is supported."""
        assert "de" in SUPPORTED_LANGUAGES
        assert SUPPORTED_LANGUAGES["de"] == "Deutsch"

    def test_default_language_is_english(self):
        """Test that default language is English."""
        assert DEFAULT_LANGUAGE == "en"


class TestGetTranslationsDir:
    """Tests for get_translations_dir function."""

    def test_translations_dir_exists(self):
        """Test that translations directory path is returned."""
        translations_dir = get_translations_dir()

        assert isinstance(translations_dir, Path)
        # The directory should be under the package
        assert "pygitmerge" in str(translations_dir) or "translations" in str(translations_dir)


class TestGetAvailableLanguages:
    """Tests for get_available_languages function."""

    def test_english_always_available(self):
        """Test that English is always available."""
        languages = get_available_languages()

        assert "en" in languages
        assert languages["en"] == "English"

    def test_returns_dict(self):
        """Test that function returns a dictionary."""
        languages = get_available_languages()

        assert isinstance(languages, dict)


class TestGetCurrentLanguage:
    """Tests for get_current_language function."""

    def test_get_current_language_default(self):
        """Test getting default language when not set."""
        with patch("pygitmerge.utils.i18n.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = "en"

            language = get_current_language()

            assert language == "en"

    def test_get_current_language_custom(self):
        """Test getting custom language."""
        with patch("pygitmerge.utils.i18n.QSettings") as mock_settings:
            instance = MagicMock()
            mock_settings.return_value = instance
            instance.value.return_value = "de"

            language = get_current_language()

            assert language == "de"


class TestSetLanguage:
    """Tests for set_language function."""

    def test_set_language_english(self):
        """Test setting language to English (no translator needed)."""
        with patch("pygitmerge.utils.i18n.QSettings") as mock_settings:
            with patch("pygitmerge.utils.i18n.QApplication") as mock_app:
                instance = MagicMock()
                mock_settings.return_value = instance
                mock_app.instance.return_value = MagicMock()

                result = set_language("en")

                assert result is True
                instance.setValue.assert_called_with("language/current", "en")

    def test_set_language_no_app(self):
        """Test setting language when no QApplication exists."""
        with patch("pygitmerge.utils.i18n.QSettings") as mock_settings:
            with patch("pygitmerge.utils.i18n.QApplication") as mock_app:
                mock_settings.return_value = MagicMock()
                mock_app.instance.return_value = None

                result = set_language("de")

                assert result is False


class TestGetSystemLanguage:
    """Tests for get_system_language function."""

    def test_get_system_language_supported(self):
        """Test getting system language when supported."""
        with patch("pygitmerge.utils.i18n.QLocale") as mock_locale:
            mock_locale.system.return_value.name.return_value = "de_DE"

            language = get_system_language()

            assert language == "de"

    def test_get_system_language_unsupported(self):
        """Test getting system language when not supported."""
        with patch("pygitmerge.utils.i18n.QLocale") as mock_locale:
            # Use a locale that is guaranteed never to be supported, so the test
            # stays correct regardless of which languages ship (it previously
            # used "ja_JP", which silently broke once Japanese was added).
            mock_locale.system.return_value.name.return_value = "xx_XX"

            language = get_system_language()

            # Should fall back to English
            assert language == "en"

    def test_get_system_language_extracts_code(self):
        """Test that language code is extracted correctly."""
        with patch("pygitmerge.utils.i18n.QLocale") as mock_locale:
            # Full locale string like "en_US"
            mock_locale.system.return_value.name.return_value = "en_US"

            language = get_system_language()

            assert language == "en"
