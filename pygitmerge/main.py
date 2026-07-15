# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Main entry point for PyGitMerge application.
"""

import configparser
import logging
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

from PyQt6.QtCore import QCoreApplication, QDir, QSettings, Qt
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication, QMessageBox

from pygitmerge.ui.main_window import MainWindow
from pygitmerge.ui.splash_screen import SplashScreen
from pygitmerge.utils.resources import get_resource_path


def load_stylesheet(theme: str) -> str:
    """
    Load the QSS stylesheet for the given theme.

    Args:
        theme: Theme name ("Light", "Dark", "Midnight", or "System")

    Returns:
        The stylesheet content as string, or empty string for System theme
    """
    theme_files = {
        "Dark": "theme_dark.qss",
        "Midnight": "theme_midnight.qss",
        "Light": "theme_light.qss",
        "Warm Light": "theme_warm_light.qss",
    }

    if theme in theme_files:
        qss_file = get_resource_path("styles") / theme_files[theme]
        if qss_file.exists():
            stylesheet = qss_file.read_text(encoding="utf-8")
            # Fix relative icon paths in QSS - Qt resolves url() relative to CWD,
            # not relative to the QSS file. Replace with absolute paths.
            icons_dir = get_resource_path("styles/icons")
            # Replace url(icons/...) with url(/absolute/path/to/icons/...)
            import re

            stylesheet = re.sub(r"url\(icons/", f"url({icons_dir.as_posix()}/", stylesheet)
            return stylesheet
        else:
            # Log warning if stylesheet not found (useful for debugging PyInstaller issues)
            logger = logging.getLogger(__name__)
            logger.warning(f"Stylesheet not found: {qss_file}")
    return ""  # System theme or missing file = no custom stylesheet


def setup_kde_window_rule(theme: str) -> None:
    """
    Create or update a KWin window rule for PyGitMerge titlebar color.

    On KDE Plasma, applications cannot directly set their titlebar color.
    Instead, we create a KWin window rule that assigns a specific color
    scheme to PyGitMerge windows.

    This function:
    1. Checks if BreezeDark.colors exists on the system
    2. Creates/updates a window rule in ~/.config/kwinrulesrc
    3. Signals KWin to reload rules (via qdbus)

    Args:
        theme: The theme setting ("System", "Light", "Dark", "Midnight")
    """
    if sys.platform != "linux":
        return

    # Check if we're on KDE
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "").lower()
    session = os.environ.get("DESKTOP_SESSION", "").lower()
    if not ("kde" in desktop or "plasma" in session):
        return

    logger = logging.getLogger(__name__)

    # Determine which color scheme to use
    # Both Dark and Midnight use dark titlebar
    if theme in ("Dark", "Midnight"):
        color_scheme = "BreezeDark"
    elif theme in ("Light", "Warm Light"):
        color_scheme = "BreezeLight"
    else:
        # System theme - remove our rule if it exists
        color_scheme = None

    kwinrules_path = Path.home() / ".config" / "kwinrulesrc"

    try:
        config = configparser.ConfigParser()
        config.optionxform = str  # Preserve case

        if kwinrules_path.exists():
            config.read(kwinrules_path)

        # Find existing PyGitMerge rule or determine next rule number
        pygitmerge_rule_num = None
        max_rule_num = 0

        for section in config.sections():
            if section.isdigit():
                rule_num = int(section)
                max_rule_num = max(max_rule_num, rule_num)
                # Check if this is our rule
                if config.get(section, "Description", fallback="") == "PyGitMerge Dark Titlebar":
                    pygitmerge_rule_num = rule_num

        if color_scheme is None:
            # Remove our rule if it exists
            if pygitmerge_rule_num is not None:
                section_name = str(pygitmerge_rule_num)
                config.remove_section(section_name)
                # Update count
                if "General" in config and "count" in config["General"]:
                    count = int(config["General"]["count"])
                    config["General"]["count"] = str(max(0, count - 1))
                logger.info("Removed KWin window rule for PyGitMerge")
        else:
            # Create or update rule
            if pygitmerge_rule_num is None:
                pygitmerge_rule_num = max_rule_num + 1
                # Update count
                if "General" not in config:
                    config["General"] = {}
                current_count = int(config.get("General", "count", fallback="0"))
                config["General"]["count"] = str(current_count + 1)

            section_name = str(pygitmerge_rule_num)
            if section_name not in config:
                config[section_name] = {}

            # Set rule properties
            config[section_name]["Description"] = "PyGitMerge Dark Titlebar"
            config[section_name]["decocolor"] = color_scheme
            config[section_name]["decocolorrule"] = "2"  # Force
            # Match both lowercase and capitalized WM_CLASS variants
            config[section_name]["wmclass"] = "pygitmerge"
            config[section_name]["wmclassmatch"] = "2"  # Substring match (more flexible)

            logger.info(f"Created/updated KWin window rule for {color_scheme}")

        # Write the config
        with open(kwinrules_path, "w", encoding="utf-8") as f:
            config.write(f, space_around_delimiters=False)

        # Signal KWin to reload rules
        # Try qdbus6 first (Plasma 6), then fall back to qdbus (Plasma 5)
        for qdbus_cmd in ["qdbus6", "qdbus"]:
            try:
                subprocess.run(
                    [qdbus_cmd, "org.kde.KWin", "/KWin", "reconfigure"],
                    capture_output=True,
                    timeout=5,
                )
                logger.info(f"Signaled KWin to reload window rules via {qdbus_cmd}")
                break
            except FileNotFoundError:
                continue
            except subprocess.TimeoutExpired:
                logger.debug(f"{qdbus_cmd} timed out")
                break

    except Exception as e:
        logger.warning(f"Could not setup KWin window rule: {e}")


def setup_platform_theme() -> None:
    """
    Configure platform theme BEFORE QApplication is created.

    On Linux, Qt6's setColorScheme() doesn't affect window decorations.
    We need to set QT_QPA_PLATFORMTHEME to integrate with the desktop.

    This must be called before QApplication() is instantiated.
    """
    # Only set if not already configured by user
    if "QT_QPA_PLATFORMTHEME" in os.environ:
        return

    if sys.platform == "linux":
        # Check for common Linux desktop environments
        desktop = os.environ.get("XDG_CURRENT_DESKTOP", "").lower()
        session = os.environ.get("DESKTOP_SESSION", "").lower()

        if "kde" in desktop or "plasma" in session:
            # KDE/Plasma: Do NOT set anything - Qt auto-detects KDE theme
            # Setting gtk3 would break KDE's native integration
            pass
        elif "gnome" in desktop or "gnome" in session or "ubuntu" in desktop:
            # GNOME: use gtk3 platform theme
            os.environ["QT_QPA_PLATFORMTHEME"] = "gtk3"
        elif "xfce" in desktop or "mate" in desktop or "cinnamon" in desktop:
            os.environ["QT_QPA_PLATFORMTHEME"] = "gtk3"
        # For other desktops, don't set anything - let Qt decide


def get_dark_palette() -> QPalette:
    """
    Create and return a dark color palette.

    Returns:
        QPalette configured for dark theme
    """
    palette = QPalette()

    # Window colors
    palette.setColor(QPalette.ColorRole.Window, QColor(30, 30, 30))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(212, 212, 212))

    # Base colors (for text editors, list views)
    palette.setColor(QPalette.ColorRole.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(35, 35, 35))

    # Text colors
    palette.setColor(QPalette.ColorRole.Text, QColor(212, 212, 212))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 255, 255))

    # Button colors
    palette.setColor(QPalette.ColorRole.Button, QColor(45, 45, 45))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(212, 212, 212))

    # Highlight colors
    palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))

    # Tooltip colors
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(45, 45, 45))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(212, 212, 212))

    # Link colors
    palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.LinkVisited, QColor(128, 100, 162))

    # Disabled colors
    palette.setColor(
        QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, QColor(128, 128, 128)
    )
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor(128, 128, 128))
    palette.setColor(
        QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor(128, 128, 128)
    )

    return palette


def get_dark_stylesheet() -> str:
    """
    Return the dark theme stylesheet for specific widgets.

    Returns:
        CSS stylesheet string for dark theme
    """
    return """
        QToolTip {
            color: #d4d4d4;
            background-color: #2d2d2d;
            border: 1px solid #3d3d3d;
        }
        QMenuBar {
            background-color: #2d2d2d;
            color: #d4d4d4;
        }
        QMenuBar::item:selected {
            background-color: #3d3d3d;
        }
        QMenu {
            background-color: #2d2d2d;
            color: #d4d4d4;
            border: 1px solid #3d3d3d;
        }
        QMenu::item:selected {
            background-color: #094771;
        }
        QScrollBar:vertical {
            background: #1e1e1e;
            width: 12px;
        }
        QScrollBar::handle:vertical {
            background: #5a5a5a;
            min-height: 20px;
            border-radius: 3px;
        }
        QScrollBar::handle:vertical:hover {
            background: #6a6a6a;
        }
        QScrollBar:horizontal {
            background: #1e1e1e;
            height: 12px;
        }
        QScrollBar::handle:horizontal {
            background: #5a5a5a;
            min-width: 20px;
            border-radius: 3px;
        }
        QScrollBar::handle:horizontal:hover {
            background: #6a6a6a;
        }
        QScrollBar::add-line, QScrollBar::sub-line {
            background: none;
            border: none;
        }
        QTabWidget::pane {
            border: 1px solid #3d3d3d;
        }
        QTabBar::tab {
            background-color: #2d2d2d;
            color: #d4d4d4;
            padding: 6px 12px;
            border: 1px solid #3d3d3d;
        }
        QTabBar::tab:selected {
            background-color: #1e1e1e;
            border-bottom: none;
        }
        QGroupBox {
            border: 1px solid #3d3d3d;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
        }
    """


def apply_theme_to_app(app: QApplication, theme: str) -> None:
    """
    Apply a specific theme to the application.

    This function can be called at any time to change the theme live.
    It updates the palette, stylesheet, and KWin window rules.

    Args:
        app: The QApplication instance
        theme: Theme name ("System", "Light", "Dark", "Midnight")
    """
    # Check if Qt 6.5+ ColorScheme API is available (works on Windows/macOS)
    style_hints = app.styleHints()
    has_color_scheme = hasattr(style_hints, "setColorScheme")

    # On KDE, create a window rule for titlebar color (works on both X11 and Wayland)
    setup_kde_window_rule(theme)

    if theme == "System":
        # Reset to system defaults
        app.setStyleSheet("")
        app.setPalette(app.style().standardPalette())
        if has_color_scheme and sys.platform != "linux":
            style_hints.setColorScheme(Qt.ColorScheme.Unknown)
        return

    # For manual Light/Dark/Midnight override, use Fusion style for cross-platform consistency
    app.setStyle("Fusion")

    # Load and apply the QSS stylesheet
    stylesheet = load_stylesheet(theme)

    if theme in ("Dark", "Midnight"):
        # Use Qt 6.5+ API if available - signals window manager for title bar
        if has_color_scheme and sys.platform != "linux":
            style_hints.setColorScheme(Qt.ColorScheme.Dark)
        app.setPalette(get_dark_palette())
        app.setStyleSheet(stylesheet if stylesheet else get_dark_stylesheet())

    elif theme in ("Light", "Warm Light"):
        # Use Qt 6.5+ API if available
        if has_color_scheme and sys.platform != "linux":
            style_hints.setColorScheme(Qt.ColorScheme.Light)
        app.setPalette(app.style().standardPalette())
        app.setStyleSheet(stylesheet)


def apply_theme(app: QApplication) -> None:
    """
    Apply the theme from settings to the application.

    Reads the theme setting from QSettings and applies the appropriate
    palette to the application.

    Theme options:
    - "System": No override, follows OS dark/light mode (default)
    - "Light": Forces light app content theme
    - "Dark": Forces true dark theme (pure black/gray)
    - "Midnight": Forces midnight blue theme (slate blue-gray tones)

    Platform behavior:
    - Windows 10/11: setColorScheme() affects title bar color
    - Linux KDE: Creates a KWin window rule for titlebar color scheme
    - Linux GNOME: Title bar follows OS theme
    - macOS: setColorScheme() affects title bar color
    """
    settings = QSettings("PyGitMerge", "PyGitMerge")
    theme = settings.value("appearance/theme", "Warm Light")
    apply_theme_to_app(app, theme)


# Setup logging - use comprehensive logging from utils
def setup_logging() -> None:
    """Setup application logging with comprehensive log files."""
    from pygitmerge.utils.logging_config import cleanup_old_logs
    from pygitmerge.utils.logging_config import setup_logging as setup_comprehensive_logging

    # Setup the comprehensive logging system (reads log level from settings)
    setup_comprehensive_logging()

    # Cleanup old logs (older than 30 days)
    cleanup_old_logs(max_age_days=30)


def exception_hook(exc_type, exc_value, exc_traceback):
    """Global exception handler for uncaught exceptions."""
    if issubclass(exc_type, KeyboardInterrupt):
        # Call default handler for keyboard interrupt
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    # Log the exception using comprehensive logging
    from pygitmerge.utils.logging_config import log_exception

    log_exception(
        "Uncaught exception in application", exc_value, context={"type": exc_type.__name__}
    )

    # Show error dialog
    error_msg = f"{exc_type.__name__}: {exc_value}\n\n"
    error_msg += "".join(traceback.format_tb(exc_traceback))

    app = QApplication.instance()
    if app:
        from pygitmerge.utils.logging_config import get_logs_dir

        logs_dir = get_logs_dir()

        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Icon.Critical)
        msg_box.setWindowTitle(QCoreApplication.translate("main", "PyGitMerge - Unexpected Error"))
        msg_box.setText(QCoreApplication.translate("main", "An unexpected error occurred:"))
        # Point users at the log files so bug reports can include them (BUG-P13).
        msg_box.setInformativeText(
            QCoreApplication.translate("main", "Log files are in:\n{path}").format(path=logs_dir)
        )
        msg_box.setDetailedText(error_msg)
        open_logs_btn = msg_box.addButton(
            QCoreApplication.translate("main", "Open Logs Folder"),
            QMessageBox.ButtonRole.ActionRole,
        )
        msg_box.addButton(QMessageBox.StandardButton.Ok)
        msg_box.exec()

        if msg_box.clickedButton() is open_logs_btn:
            from PyQt6.QtCore import QUrl
            from PyQt6.QtGui import QDesktopServices

            QDesktopServices.openUrl(QUrl.fromLocalFile(str(logs_dir)))


def main(repo_path: str | None = None) -> int:
    """
    Main application entry point.

    Args:
        repo_path: Optional path to repository to open

    Returns:
        Exit code (0 = success)
    """
    # Suppress Qt portal registration warning on Linux
    # Prevents "Failed to register with host portal" on systems with XDG portals/Snap
    # This is a harmless warning that doesn't affect functionality
    if not os.environ.get("QT_LOGGING_RULES"):
        os.environ["QT_LOGGING_RULES"] = "qt.qpa.services=false"

    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)

    # Install global exception handler
    sys.excepthook = exception_hook

    from pygitmerge import __version__

    logger.info(f"Starting PyGitMerge v{__version__}")

    try:
        # Setup platform theme before QApplication (required for Linux)
        setup_platform_theme()

        # Create Qt application
        app = QApplication(sys.argv)
        app.setApplicationName("PyGitMerge")
        app.setOrganizationName("PyGitMerge")
        app.setApplicationVersion(__version__)
        # Set desktop file name - this determines the WM_CLASS on Wayland
        # which is used by KWin window rules for titlebar color
        app.setDesktopFileName("pygitmerge")

        # Set application icon
        from PyQt6.QtGui import QIcon

        from pygitmerge.utils.resources import get_app_icon_path

        icon_path = get_app_icon_path()
        if icon_path.exists():
            app.setWindowIcon(QIcon(str(icon_path)))

        # Add styles directory to search paths for icons in QSS
        styles_dir = Path(__file__).parent / "styles"
        QDir.addSearchPath("icons", str(styles_dir / "icons"))

        # Apply theme from settings
        apply_theme(app)

        # Initialize language/translations
        from pygitmerge.utils.i18n import initialize_language

        initialize_language()
        logger.info("Initialized language settings")

        # Log the actual detected color scheme
        if hasattr(app.styleHints(), "colorScheme"):
            scheme = app.styleHints().colorScheme()
            logger.info(f"System color scheme: {scheme}")
        logger.info("Applied theme from settings")

        # Close PyInstaller splash screen EARLY if running as bundle
        try:
            import pyi_splash  # type: ignore[import-not-found]

            pyi_splash.close()
            logger.info("Closed PyInstaller splash screen early")
        except ImportError:
            pass  # Not running as PyInstaller bundle

        # Show splash screen with progress bar
        splash = SplashScreen()
        splash.show()
        splash.set_progress(10, "Initializing...")
        logger.info("Showing splash screen")
        splash_start_time = time.time()

        # Determine repository path
        repo: Path | None = None
        if repo_path:
            repo = Path(repo_path).resolve()
            logger.info(f"Opening repository from command line: {repo}")

        splash.set_progress(20, "Creating window...")

        # Create main window (fast - heavy components are deferred)
        logger.info("Creating main window")
        window = MainWindow(repo)

        splash.set_progress(50, "Loading components...")

        # Initialize heavy components while splash is visible
        logger.info("Initializing deferred components")
        window.initialize_deferred()

        splash.set_progress(80, "Almost ready...")

        # Ensure minimum splash display time (for branding on fast systems)
        min_splash_duration = 1.5  # seconds
        elapsed = time.time() - splash_start_time
        remaining = min_splash_duration - elapsed
        if remaining > 0:
            # Animate progress from 80 to 100 during remaining time
            steps = int(remaining / 0.05)  # 50ms per step
            for i in range(steps):
                progress = 80 + int(20 * (i + 1) / steps)
                splash.set_progress(progress, "Almost ready...")
                time.sleep(0.05)

        splash.set_progress(100, "Ready!")
        app.processEvents()

        # Show main window and close splash
        window.show()
        app.processEvents()
        splash.finish(window)
        logger.info("Closed splash screen")

        # Start event loop
        logger.info("Starting Qt event loop")
        exit_code = app.exec()
        logger.info(f"Application exited with code {exit_code}")
        return exit_code

    except Exception as e:
        logger.critical(f"Fatal error during startup: {e}", exc_info=True)

        # Show error message
        QMessageBox.critical(
            None,
            "PyGitMerge - Startup Error",
            f"Failed to start application:\n\n{type(e).__name__}: {e}\n\n"
            f"Check log files in: ~/.config/pygitmerge/logs/",
        )
        return 1


def cli_main() -> None:
    """CLI entry point with argument parsing."""
    import argparse

    parser = argparse.ArgumentParser(
        description="PyGitMerge - Professional Git Client with Advanced Merge/Rebase"
    )
    parser.add_argument(
        "repository",
        nargs="?",
        default=None,
        help="Path to Git repository (default: current directory)",
    )
    from pygitmerge import __version__

    parser.add_argument("--version", action="version", version=f"PyGitMerge {__version__}")

    args = parser.parse_args()

    sys.exit(main(args.repository))


if __name__ == "__main__":
    cli_main()
