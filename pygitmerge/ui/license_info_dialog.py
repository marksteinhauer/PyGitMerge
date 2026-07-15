# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""License information dialog for PyGitMerge and its dependencies."""

import re
import sys
from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.merge_editor_components.colors import is_dark_theme


def _simple_markdown_to_html(md_content: str) -> str:
    """
    Simple markdown to HTML converter without external dependencies.

    Handles basic markdown formatting that's common in LICENSE.md:
    - Headers (# ## ###)
    - Bold (**text**)
    - Links ([text](url))
    - Horizontal rules (---)
    - Paragraphs
    - Lists (- item)
    - Emojis (preserved)

    Args:
        md_content: Markdown content

    Returns:
        HTML string (body only, without wrapper)
    """
    html_lines = []
    lines = md_content.split("\n")
    in_list = False

    for line in lines:
        stripped = line.strip()

        # Empty lines
        if not stripped:
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            html_lines.append("<br>")
            continue

        # Headers (# ## ###)
        if stripped.startswith("#"):
            if in_list:
                html_lines.append("</ul>")
                in_list = False

            # Count # symbols
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped.lstrip("#").strip()
            # Process inline formatting
            text = _process_inline_markdown(text)
            html_lines.append(f"<h{level}>{text}</h{level}>")
            continue

        # Horizontal rule
        if stripped.startswith("---") or stripped.startswith("***"):
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            html_lines.append("<hr>")
            continue

        # List items
        if stripped.startswith("- ") or stripped.startswith("* "):
            if not in_list:
                html_lines.append("<ul>")
                in_list = True
            text = stripped[2:].strip()
            text = _process_inline_markdown(text)
            html_lines.append(f"<li>{text}</li>")
            continue

        # Regular paragraph
        if in_list:
            html_lines.append("</ul>")
            in_list = False

        text = _process_inline_markdown(stripped)
        html_lines.append(f"<p>{text}</p>")

    # Close any open list
    if in_list:
        html_lines.append("</ul>")

    return "\n".join(html_lines)


def _process_inline_markdown(text: str) -> str:
    """
    Process inline markdown formatting (bold, links).

    Args:
        text: Text with inline markdown

    Returns:
        HTML with inline formatting
    """
    # Links: [text](url)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)

    # Bold: **text** or __text__
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"__([^_]+)__", r"<strong>\1</strong>", text)

    # Code: `text`
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)

    return text


def get_license_file() -> Path:
    """Get the license markdown file path.

    Works both in development and when packaged with PyInstaller.
    """
    if getattr(sys, "frozen", False):
        # Running as PyInstaller bundle
        base_path = Path(sys._MEIPASS)  # type: ignore[attr-defined]
        return base_path / "pygitmerge" / "docs" / "LICENSE.md"
    else:
        # Running in development
        return Path(__file__).parent.parent.parent / "docs" / "LICENSE.md"


def markdown_to_html(md_content: str) -> str:
    """
    Convert Markdown to styled HTML with theme-aware colors.

    Args:
        md_content: Markdown content

    Returns:
        HTML string with embedded styles
    """
    try:
        import markdown

        html_body = markdown.markdown(
            md_content,
            extensions=[
                "fenced_code",
                "tables",
                "toc",
                "admonition",
                "attr_list",
            ],
        )
    except ImportError:
        # Fallback: manual markdown conversion for better rendering
        html_body = _simple_markdown_to_html(md_content)

    # Theme-aware colors - follows THEME_GUIDELINES.md
    dark = is_dark_theme()

    if dark:
        # Dark theme colors
        text_color = "#c9d1d9"
        heading_color = "#f0f6fc"
        border_color = "#30363d"
        link_color = "#58a6ff"
        code_bg = "#161b22"
    else:
        # Light theme colors
        text_color = "#24292e"
        heading_color = "#1a1a1a"
        border_color = "#e1e4e8"
        link_color = "#0366d6"
        code_bg = "#f6f8fa"

    # Styled HTML document - Note: QTextBrowser has limited CSS support
    # We use simple styles that Qt's QTextBrowser understands
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: -apple-system, "Segoe UI", Arial, sans-serif;
                font-size: 11pt;
                line-height: 1.6;
                color: {text_color};
                margin: 0;
                padding: 20px;
            }}
            h1 {{
                font-size: 2.2em;
                font-weight: 600;
                color: {heading_color};
                border-bottom: 2px solid {border_color};
                padding-bottom: 0.4em;
                margin-top: 10px;
                margin-bottom: 16px;
            }}
            h2 {{
                font-size: 1.75em;
                font-weight: 600;
                color: {heading_color};
                border-bottom: 1px solid {border_color};
                padding-bottom: 0.35em;
                margin-top: 28px;
                margin-bottom: 14px;
            }}
            h3 {{
                font-size: 1.4em;
                font-weight: 600;
                color: {heading_color};
                margin-top: 22px;
                margin-bottom: 10px;
            }}
            p {{
                margin: 10px 0;
                line-height: 1.6;
            }}
            ul, ol {{
                margin: 10px 0;
                padding-left: 2.5em;
            }}
            li {{
                margin: 6px 0;
                line-height: 1.5;
            }}
            a {{
                color: {link_color};
                text-decoration: none;
            }}
            a:hover {{
                text-decoration: underline;
            }}
            hr {{
                height: 2px;
                background-color: {border_color};
                border: 0;
                margin: 28px 0;
            }}
            strong {{
                font-weight: 600;
                color: {heading_color};
            }}
            code {{
                font-family: "Courier New", Courier, monospace;
                font-size: 0.9em;
                background-color: {code_bg};
                padding: 2px 6px;
                border-radius: 3px;
            }}
            br {{
                margin: 4px 0;
            }}
        </style>
    </head>
    <body>
        {html_body}
    </body>
    </html>
    """


class LicenseInfoDialog(BaseDialog):
    """Dialog showing license information for PyGitMerge and all dependencies."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("License Information"))
        self.setModal(True)
        self.resize(800, 600)

        self._setup_ui()
        self._load_license_info()

    def _setup_ui(self):
        """Setup the user interface."""
        layout = QVBoxLayout(self)

        # Text browser for scrollable content
        self.text_browser = QTextBrowser()
        self.text_browser.setOpenExternalLinks(False)
        self.text_browser.setOpenLinks(False)
        self.text_browser.anchorClicked.connect(self._on_link_clicked)
        layout.addWidget(self.text_browser)

        # Button box
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        close_button = QPushButton(self.tr("Close"))
        close_button.clicked.connect(self.accept)
        close_button.setDefault(True)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

    def _load_license_info(self):
        """Load and display license information from markdown file."""
        license_file = get_license_file()

        if license_file.exists():
            try:
                content = license_file.read_text(encoding="utf-8")
                html = markdown_to_html(content)
                self.text_browser.setHtml(html)
            except Exception as e:
                self._show_error(self.tr("Error loading license information: {0}").format(e))
        else:
            self._show_error(f"License file not found: {license_file}")

    def _show_error(self, message: str):
        """Show error message."""
        html = markdown_to_html(f"""
# Error

{message}

Please report this issue at [GitHub](https://github.com/andreasfreyer/GITclient/issues).
""")
        self.text_browser.setHtml(html)

    def _on_link_clicked(self, url: QUrl):
        """Handle link click - open external links in browser."""
        url_str = url.toString()

        if url_str.startswith("http://") or url_str.startswith("https://"):
            # External link - open in browser
            QDesktopServices.openUrl(url)
