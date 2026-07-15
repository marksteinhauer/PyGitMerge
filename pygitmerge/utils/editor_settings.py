# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Editor settings management for PyGitMerge."""

from PyQt6.QtCore import QObject, QSettings, pyqtSignal
from PyQt6.QtGui import QFont

# Default editor settings
DEFAULT_FONT_FAMILY = "Monospace"
DEFAULT_FONT_SIZE = 10
DEFAULT_TAB_WIDTH = 4
DEFAULT_SHOW_LINE_NUMBERS = True
DEFAULT_SYNTAX_HIGHLIGHTING = True
DEFAULT_SHOW_WHITESPACE = False
DEFAULT_AUTO_INDENT = True


class _EditorSettingsNotifier(QObject):
    """Internal QObject that carries the settings_changed signal."""

    settings_changed = pyqtSignal()


class EditorSettings:
    """
    Manages editor settings with persistence.

    Settings are stored in QSettings and affect all code editors.
    Connect to ``settings_changed`` to be notified when any value changes.
    """

    def __init__(self):
        self._notifier = _EditorSettingsNotifier()

    @property
    def settings_changed(self):
        """Signal emitted when any editor setting changes."""
        return self._notifier.settings_changed

    @staticmethod
    def _s() -> QSettings:
        """Return a fresh QSettings instance (avoids C++ lifetime issues in tests)."""
        return QSettings()

    def get_font_family(self) -> str:
        """Get the editor font family."""
        return self._s().value("editor/font_family", DEFAULT_FONT_FAMILY)

    def set_font_family(self, family: str) -> None:
        """Set the editor font family."""
        self._s().setValue("editor/font_family", family)
        self._notifier.settings_changed.emit()

    def get_font_size(self) -> int:
        """Get the editor font size."""
        return int(self._s().value("editor/font_size", DEFAULT_FONT_SIZE))

    def set_font_size(self, size: int) -> None:
        """Set the editor font size."""
        self._s().setValue("editor/font_size", size)
        self._notifier.settings_changed.emit()

    def get_font(self) -> QFont:
        """Get the editor font as a QFont object."""
        font = QFont(self.get_font_family(), self.get_font_size())
        return font

    def set_font(self, font: QFont) -> None:
        """Set the editor font from a QFont object."""
        self.set_font_family(font.family())
        self.set_font_size(font.pointSize())

    def get_tab_width(self) -> int:
        """Get the tab width in spaces."""
        return int(self._s().value("editor/tab_width", DEFAULT_TAB_WIDTH))

    def set_tab_width(self, width: int) -> None:
        """Set the tab width in spaces."""
        self._s().setValue("editor/tab_width", width)
        self._notifier.settings_changed.emit()

    def get_show_line_numbers(self) -> bool:
        """Get whether line numbers are shown."""
        value = self._s().value("editor/show_line_numbers", DEFAULT_SHOW_LINE_NUMBERS)
        return value in (True, "true", "True", 1, "1")

    def set_show_line_numbers(self, show: bool) -> None:
        """Set whether line numbers are shown."""
        self._s().setValue("editor/show_line_numbers", show)
        self._notifier.settings_changed.emit()

    def get_syntax_highlighting(self) -> bool:
        """Get whether syntax highlighting is enabled."""
        value = self._s().value("editor/syntax_highlighting", DEFAULT_SYNTAX_HIGHLIGHTING)
        return value in (True, "true", "True", 1, "1")

    def set_syntax_highlighting(self, enabled: bool) -> None:
        """Set whether syntax highlighting is enabled."""
        self._s().setValue("editor/syntax_highlighting", enabled)
        self._notifier.settings_changed.emit()

    def get_show_whitespace(self) -> bool:
        """Get whether whitespace characters are shown."""
        value = self._s().value("editor/show_whitespace", DEFAULT_SHOW_WHITESPACE)
        return value in (True, "true", "True", 1, "1")

    def set_show_whitespace(self, show: bool) -> None:
        """Set whether whitespace characters are shown."""
        self._s().setValue("editor/show_whitespace", show)
        self._notifier.settings_changed.emit()

    def get_auto_indent(self) -> bool:
        """Get whether auto-indent is enabled."""
        value = self._s().value("editor/auto_indent", DEFAULT_AUTO_INDENT)
        return value in (True, "true", "True", 1, "1")

    def set_auto_indent(self, enabled: bool) -> None:
        """Set whether auto-indent is enabled."""
        self._s().setValue("editor/auto_indent", enabled)
        self._notifier.settings_changed.emit()

    def reset_to_defaults(self) -> None:
        """Reset all editor settings to defaults."""
        s = self._s()
        s.setValue("editor/font_family", DEFAULT_FONT_FAMILY)
        s.setValue("editor/font_size", DEFAULT_FONT_SIZE)
        s.setValue("editor/tab_width", DEFAULT_TAB_WIDTH)
        s.setValue("editor/show_line_numbers", DEFAULT_SHOW_LINE_NUMBERS)
        s.setValue("editor/syntax_highlighting", DEFAULT_SYNTAX_HIGHLIGHTING)
        s.setValue("editor/show_whitespace", DEFAULT_SHOW_WHITESPACE)
        s.setValue("editor/auto_indent", DEFAULT_AUTO_INDENT)
        self._notifier.settings_changed.emit()


# Global instance
_editor_settings: EditorSettings | None = None


def get_editor_settings() -> EditorSettings:
    """
    Get the global EditorSettings instance.

    Recreates the instance if the internal QObject notifier was destroyed
    (happens when QApplication is torn down between test runs).

    Returns:
        EditorSettings singleton
    """
    global _editor_settings
    if _editor_settings is not None:
        # Check if the internal QObject notifier is still alive
        try:
            _editor_settings._notifier.objectName()
        except RuntimeError:
            _editor_settings = None
    if _editor_settings is None:
        _editor_settings = EditorSettings()
    return _editor_settings


# Convenience functions
def get_editor_font() -> QFont:
    """Get the editor font."""
    return get_editor_settings().get_font()


def get_tab_width() -> int:
    """Get the tab width."""
    return get_editor_settings().get_tab_width()


def is_syntax_highlighting_enabled() -> bool:
    """Check if syntax highlighting is enabled."""
    return get_editor_settings().get_syntax_highlighting()


def is_line_numbers_enabled() -> bool:
    """Check if line numbers are enabled."""
    return get_editor_settings().get_show_line_numbers()
