# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Internationalization (i18n) support for PyGitMerge."""

import logging
from pathlib import Path

from PyQt6.QtCore import QLocale, QObject, QSettings, QTranslator, pyqtSignal
from PyQt6.QtWidgets import QApplication

# Supported languages with their display names
# Reduced to the languages that were robustly integrated and are actively
# maintained. The six languages added in one machine-translated batch
# (zh, hi, pt_BR, ru, ja, ar) were removed: they were unmaintained and, for
# RTL scripts (ar), the app has no right-to-left support at all, so shipping
# them was worse than not offering them. See the 2026-07-02 review.
SUPPORTED_LANGUAGES = {
    "en": "English",
    "de": "Deutsch",
    "es": "Español",
    "fr": "Français",
}

# Alias for compatibility
AVAILABLE_LANGUAGES = SUPPORTED_LANGUAGES

# Default language
DEFAULT_LANGUAGE = "en"

# Global translator instance
_translator: QTranslator | None = None
_current_language: str = DEFAULT_LANGUAGE


class LanguageManager(QObject):
    """Singleton manager for language changes with signal support."""

    language_changed = pyqtSignal(str)  # Emits language code

    _instance: "LanguageManager | None" = None

    @classmethod
    def instance(cls) -> "LanguageManager":
        """Get the singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def emit_language_changed(self, language_code: str) -> None:
        """Emit the language_changed signal."""
        self.language_changed.emit(language_code)


def get_language_manager() -> LanguageManager:
    """Get the global LanguageManager instance."""
    return LanguageManager.instance()


def get_translations_dir() -> Path:
    """Get the directory containing translation files."""
    return Path(__file__).parent.parent / "translations"


def get_available_languages() -> dict[str, str]:
    """
    Get available languages.

    Returns:
        Dictionary mapping language codes to display names
    """
    return SUPPORTED_LANGUAGES.copy()


def get_system_language() -> str:
    """
    Get the system's preferred language.

    Returns:
        Language code if supported, otherwise default language
    """
    system_locale = QLocale.system().name()  # e.g., "de_DE", "pt_BR"

    # Try full locale code first (needed for pt_BR etc.)
    if system_locale in SUPPORTED_LANGUAGES:
        return system_locale

    # Fall back to 2-char language code
    system_lang = system_locale[:2]
    if system_lang in SUPPORTED_LANGUAGES:
        return system_lang

    return DEFAULT_LANGUAGE


def get_current_language() -> str:
    """
    Get the currently active language code.

    Returns:
        Language code (e.g., 'en', 'de')
    """
    settings = QSettings("PyGitMerge", "PyGitMerge")
    saved = settings.value("language/current", DEFAULT_LANGUAGE)

    if saved and saved in SUPPORTED_LANGUAGES:
        return saved

    return DEFAULT_LANGUAGE


def get_saved_language() -> str:
    """
    Get the language saved in settings.

    Returns:
        Language code from settings, or system language, or default
    """
    settings = QSettings("PyGitMerge", "PyGitMerge")
    saved = settings.value("language/current", "")

    if saved and saved in SUPPORTED_LANGUAGES:
        return saved

    # Try to use system language
    return get_system_language()


def save_language(language_code: str) -> None:
    """
    Save language preference to settings.

    Args:
        language_code: Language code to save
    """
    if language_code in SUPPORTED_LANGUAGES:
        settings = QSettings("PyGitMerge", "PyGitMerge")
        settings.setValue("language/current", language_code)


def set_language(language_code: str, emit_signal: bool = True) -> bool:
    """
    Set the application language.

    Args:
        language_code: Language code (e.g., 'en', 'de')
        emit_signal: Whether to emit the language_changed signal (default True).
                     Set to False during initialization to avoid UI rebuild.

    Returns:
        True if language was set successfully
    """
    global _translator, _current_language

    old_language = _current_language

    app = QApplication.instance()
    if not app:
        return False

    # Remove existing translator
    if _translator:
        app.removeTranslator(_translator)
        _translator = None

    # English is the base language, no translation needed
    if language_code == "en":
        _current_language = "en"
        save_language("en")
        if emit_signal and old_language != "en":
            get_language_manager().emit_language_changed("en")
        return True

    # Load translation file
    translations_dir = get_translations_dir()
    translation_file = translations_dir / f"pygitmerge_{language_code}.qm"

    if not translation_file.exists():
        logging.warning(f"Translation file not found: {translation_file}")
        # Fall back to English
        _current_language = "en"
        save_language("en")
        return False

    _translator = QTranslator()
    if _translator.load(str(translation_file)):
        app.installTranslator(_translator)
        _current_language = language_code
        save_language(language_code)
        if emit_signal and old_language != language_code:
            get_language_manager().emit_language_changed(language_code)
        return True
    else:
        logging.error(f"Failed to load translation: {translation_file}")
        _translator = None
        _current_language = "en"
        return False


def initialize_language() -> None:
    """Initialize language from saved settings.

    Note: Does not emit language_changed signal to avoid UI rebuild during startup.
    """
    language = get_saved_language()
    set_language(language, emit_signal=False)


def tr(text: str, context: str = "PyGitMerge") -> str:
    """
    Translate a string.

    This is a convenience function for translation. In most cases,
    you should use self.tr() in QObject subclasses instead.

    Args:
        text: Text to translate
        context: Translation context

    Returns:
        Translated text
    """
    app = QApplication.instance()
    if app:
        return app.translate(context, text)
    return text
