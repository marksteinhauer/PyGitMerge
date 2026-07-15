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
HelpDialog for displaying user documentation.

Renders Markdown documentation in a dialog with navigation sidebar.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt6 import sip
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices, QFont, QPixmap, QTextOption
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTextBrowser,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.card_viewer_dialog import CardViewerDialog
from pygitmerge.ui.merge_editor_components.colors import is_dark_theme


class _ImageViewerDialog(BaseDialog):
    """Simple image viewer dialog with resize support.

    Used by HelpDialog to display documentation screenshots.
    """

    def __init__(self, image_path: Path, parent=None):
        super().__init__(parent, use_overlay=False)
        self.setWindowTitle(image_path.stem.replace("_", " ").title())
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        self._label = QLabel()
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self._label.setMinimumSize(200, 150)

        self._original_pixmap = QPixmap(str(image_path))

        if not self._original_pixmap.isNull():
            # Set initial size based on image
            img_width = self._original_pixmap.width()
            img_height = self._original_pixmap.height()

            # Scale to reasonable initial size
            max_width, max_height = 900, 700
            if img_width > max_width or img_height > max_height:
                scale = min(max_width / img_width, max_height / img_height)
                initial_width = int(img_width * scale)
                initial_height = int(img_height * scale)
            else:
                initial_width = img_width
                initial_height = img_height

            self.resize(initial_width + 20, initial_height + 20)
            self._update_image()
        else:
            self._label.setText(self.tr("Could not load image."))
            self.resize(300, 100)

        layout.addWidget(self._label)

    def _update_image(self):
        """Update image to fit current window size."""
        if self._original_pixmap.isNull():
            return

        available_width = self.width() - 20
        available_height = self.height() - 20

        scaled = self._original_pixmap.scaled(
            available_width,
            available_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._label.setPixmap(scaled)

    def resizeEvent(self, event):
        """Handle resize to scale image smoothly."""
        super().resizeEvent(event)
        self._update_image()

    def keyPressEvent(self, event):
        """Handle Escape key to close."""
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


# Documentation structure for navigation
# Maps to actual files in docs/user/
DOC_STRUCTURE = {
    "Complete Tutorial": {"topic": "tutorial/index", "children": {}},
    "Getting Started": {"topic": "getting-started", "children": {}},
    "Git Concepts": {
        "topic": None,
        "children": {
            "What is Git?": {"topic": "concepts/what-is-git"},
            "Repositories": {"topic": "concepts/repositories"},
            "Branches": {"topic": "concepts/branches"},
            "Commits": {"topic": "concepts/commits"},
            "Merging": {"topic": "concepts/merging"},
            "Rebasing": {"topic": "concepts/rebasing"},
            "Force-Push": {"topic": "concepts/force-push"},
            "Conflicts": {"topic": "concepts/conflicts"},
            "Remotes": {"topic": "concepts/remotes"},
        },
    },
    "Features": {
        "topic": None,
        "children": {
            # Main views
            "Changes View": {"topic": "features/changes-view"},
            "Files View": {"topic": "features/files-view"},
            "History": {"topic": "features/history"},
            "Graph View": {"topic": "features/graph-dialog"},
            "Panels": {"topic": "features/panels"},
            # Merging & Conflicts
            "Merge Resolution": {"topic": "features/merge-resolution"},
            "Merge Editor": {"topic": "features/merge-editor"},
            "Word-Level Merge": {"topic": "features/word-level-merge"},
            "Merge Files": {"topic": "features/merge-files"},
            # Comparing
            "File Compare": {"topic": "features/file-compare"},
            "Directory Compare": {"topic": "features/directory-compare"},
            "File History": {"topic": "features/file-history"},
            # Branch & Tag Management
            "Branch Management": {"topic": "features/branches"},
            "Tags": {"topic": "features/tags"},
            "Checkout Commit": {"topic": "features/checkout-commit"},
            "Reset": {"topic": "features/reset"},
            # Remote & Stash
            "Remote Operations": {"topic": "features/remote-operations"},
            "Authentication": {"topic": "features/authentication"},
            "Stash": {"topic": "features/stash"},
            # Commits
            "Amend Commit": {"topic": "features/amend"},
            # Repositories & Tools
            "Repositories Panel": {"topic": "features/repositories-panel"},
            "Git Commands": {"topic": "features/git-commands"},
            "Shell": {"topic": "features/shell"},
            "Settings": {"topic": "features/settings"},
            "Git Configuration": {"topic": "features/git-settings"},
            "SSH Configuration": {"topic": "features/ssh-configuration"},
        },
    },
    "Best Practices": {
        "topic": "best-practices/index",
        "children": {
            "Branch Naming": {"topic": "best-practices/branch-naming"},
            "Commit Messages": {"topic": "best-practices/commit-messages"},
            "Merge vs. Rebase": {"topic": "best-practices/merge-vs-rebase"},
            "GitHub Flow": {"topic": "best-practices/workflows/github-flow"},
            "GitFlow": {"topic": "best-practices/workflows/gitflow"},
            "Trunk-Based": {"topic": "best-practices/workflows/trunk-based"},
            "Choosing a Workflow": {"topic": "best-practices/workflows/choosing"},
        },
    },
    "Glossary": {"topic": "glossary", "children": {}},
    "Keyboard Shortcuts": {"topic": "keyboard-shortcuts", "children": {}},
    "Troubleshooting": {"topic": "troubleshooting/common-issues", "children": {}},
}


def get_docs_dir() -> Path:
    """Get the user documentation directory for the current language.

    Works both in development and when packaged with PyInstaller.
    Returns language-specific directory (e.g., docs/user/de/).
    Falls back to English if language-specific docs don't exist.
    """
    from pygitmerge.utils.i18n import get_current_language

    language = get_current_language()

    if getattr(sys, "frozen", False):
        # Running as PyInstaller bundle
        base_path = Path(sys._MEIPASS)  # type: ignore[attr-defined]
        base_docs = base_path / "pygitmerge" / "docs" / "user"
    else:
        # Running in development
        base_docs = Path(__file__).parent.parent.parent / "docs" / "user"

    # Try language-specific directory
    lang_docs = base_docs / language
    if lang_docs.exists():
        return lang_docs

    # Fallback to English
    en_docs = base_docs / "en"
    if en_docs.exists():
        return en_docs

    # Ultimate fallback (pre-i18n structure)
    return base_docs


def markdown_to_html(md_content: str, base_path: Path = None) -> str:
    """
    Convert Markdown to styled HTML.

    Args:
        md_content: Markdown content
        base_path: Base path for resolving relative links and images

    Returns:
        HTML string with embedded styles
    """
    if base_path:
        md_content = _preprocess_images(md_content, base_path)

    html_body = _render_markdown(md_content)
    colors = _get_theme_colors()
    return _build_html_document(html_body, colors)


def _preprocess_images(md_content: str, base_path: Path) -> str:
    """Replace image markdown with clickable links (with English fallback for paths)."""
    import re

    en_base_path = _get_english_fallback_path(base_path)

    def replace_image_with_link(match: re.Match) -> str:
        alt_text = match.group(1)
        img_path = match.group(2)
        if img_path.startswith(("http://", "https://")):
            return match.group(0)
        abs_path = (base_path / img_path).resolve()
        if not abs_path.exists() and en_base_path:
            en_abs_path = (en_base_path / img_path).resolve()
            if en_abs_path.exists():
                abs_path = en_abs_path
        if abs_path.exists():
            display_text = alt_text if alt_text else "Screenshot"
            return f"[📷 {display_text}](image:{abs_path})"
        return f"*[Image: {alt_text or img_path}]*"

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", replace_image_with_link, md_content)


def _get_english_fallback_path(base_path: Path) -> Path | None:
    """Calculate English fallback path: docs/user/{lang}/... → docs/user/en/..."""
    try:
        parts = base_path.parts
        if "user" in parts:
            user_idx = parts.index("user")
            if user_idx + 1 < len(parts):
                en_parts = parts[: user_idx + 1] + ("en",) + parts[user_idx + 2 :]
                return Path(*en_parts)
    except (ValueError, IndexError):
        pass
    return None


def _render_markdown(md_content: str) -> str:
    """Convert markdown text to HTML body using the markdown library."""
    try:
        import markdown

        return markdown.markdown(
            md_content,
            extensions=["fenced_code", "tables", "toc", "admonition", "attr_list"],
        )
    except ImportError:
        return f"<pre>{md_content}</pre>"


def _get_theme_colors() -> dict[str, str]:
    """Return theme-aware color palette for the HTML document."""
    if is_dark_theme():
        return {
            "text": "#c9d1d9",
            "bg": "#0d1117",
            "border": "#30363d",
            "link": "#58a6ff",
            "code_bg": "#161b22",
            "code_inline_bg": "rgba(110, 118, 129, 0.4)",
            "blockquote": "#8b949e",
            "table_header_bg": "#161b22",
            "kbd_bg": "#1c2128",
            "kbd_border": "#444c56",
            "admonition_bg": "#161b22",
            "warning_bg": "#1c1917",
            "error_bg": "#1c1416",
        }
    return {
        "text": "#24292e",
        "bg": "#ffffff",
        "border": "#eaecef",
        "link": "#0366d6",
        "code_bg": "#f6f8fa",
        "code_inline_bg": "rgba(27, 31, 35, 0.05)",
        "blockquote": "#6a737d",
        "table_header_bg": "#f6f8fa",
        "kbd_bg": "#fafbfc",
        "kbd_border": "#d1d5da",
        "admonition_bg": "#f6f8fa",
        "warning_bg": "#fffbf0",
        "error_bg": "#fff5f5",
    }


def _build_html_document(html_body: str, c: dict[str, str]) -> str:
    """Wrap HTML body in a styled document. Uses simple inline styles for QTextBrowser."""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: Sans Serif; font-size: 10pt; line-height: 1.5;
                padding: 15px; margin: 0;
                color: {c["text"]}; background-color: {c["bg"]};
            }}
            h1 {{
                font-size: 2em; border-bottom: 1px solid {c["border"]};
                padding-bottom: 0.3em; margin-top: 0;
            }}
            h2 {{
                font-size: 1.5em; border-bottom: 1px solid {c["border"]};
                padding-bottom: 0.3em; margin-top: 24px;
            }}
            h3 {{ font-size: 1.25em; margin-top: 24px; }}
            code {{
                background-color: {c["code_inline_bg"]}; padding: 0.2em 0.4em;
                border-radius: 3px;
                font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
                font-size: 85%;
            }}
            pre {{
                background-color: {c["code_bg"]}; padding: 16px; border-radius: 6px;
                overflow-x: auto; line-height: 1.45; white-space: pre-wrap;
            }}
            pre code {{ background: none; padding: 0; font-size: 100%; }}
            a {{ color: {c["link"]}; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            blockquote {{
                margin: 0; padding: 0 1em; color: {c["blockquote"]};
                border-left: 0.25em solid {c["border"]};
            }}
            table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
            th, td {{ border: 1px solid {c["border"]}; padding: 6px 13px; }}
            th {{ background-color: {c["table_header_bg"]}; font-weight: 600; }}
            tr:nth-child(even) {{ background-color: {c["code_bg"]}; }}
            ul, ol {{ padding-left: 2em; }}
            li {{ margin: 0.25em 0; }}
            kbd {{
                background-color: {c["kbd_bg"]}; border: 1px solid {c["kbd_border"]};
                border-radius: 3px; box-shadow: inset 0 -1px 0 {c["kbd_border"]};
                display: inline-block; font-family: monospace;
                font-size: 11px; line-height: 10px; padding: 3px 5px;
                vertical-align: middle;
            }}
            .admonition {{
                padding: 15px; margin: 16px 0;
                border-left: 4px solid {c["link"]}; background-color: {c["admonition_bg"]};
                border-radius: 0 4px 4px 0;
            }}
            .admonition-title {{ font-weight: 700; margin-bottom: 5px; }}
            .admonition.tip, .admonition.hint {{ border-left-color: #28a745; }}
            .admonition.warning, .admonition.caution {{
                border-left-color: #ffc107; background-color: {c["warning_bg"]};
            }}
            .admonition.danger, .admonition.error {{
                border-left-color: #dc3545; background-color: {c["error_bg"]};
            }}
            .admonition.note, .admonition.info {{ border-left-color: #17a2b8; }}
            hr {{ border: 0; border-top: 1px solid {c["border"]}; margin: 24px 0; }}
            img {{ max-width: 100%; height: auto; margin: 0; padding: 0; }}
        </style>
    </head>
    <body>
        {html_body}
    </body>
    </html>
    """


class HelpDialog(BaseDialog):
    """
    Dialog for displaying help documentation.

    Features:
    - Navigation sidebar with documentation structure
    - Markdown rendering with syntax highlighting
    - Search functionality
    - Anchor navigation
    - Singleton pattern for reuse
    """

    _instance: HelpDialog | None = None

    @classmethod
    def _is_instance_valid(cls) -> bool:
        """Check if singleton instance is still valid (not deleted by Qt)."""
        if cls._instance is None:
            return False
        # Check if the C++ object has been deleted
        if sip.isdeleted(cls._instance):
            cls._instance = None
            return False
        return True

    @classmethod
    def show_topic(
        cls, topic: str, anchor: str | None = None, parent: QWidget | None = None
    ) -> HelpDialog:
        """
        Show help for a specific topic.

        Args:
            topic: Topic path (e.g., "features/merge-editor")
            anchor: Optional anchor within the topic
            parent: Parent widget

        Returns:
            HelpDialog instance
        """
        if not cls._is_instance_valid() or not cls._instance.isVisible():
            cls._instance = cls(parent)

        cls._instance.load_topic(topic, anchor)
        cls._instance.show()
        cls._instance.raise_()
        cls._instance.activateWindow()
        return cls._instance

    @classmethod
    def show_index(cls, parent: QWidget | None = None) -> HelpDialog:
        """Show the help index page."""
        return cls.show_topic("index", parent=parent)

    def __init__(self, parent: QWidget | None = None):
        """Initialize help dialog."""
        super().__init__(parent)

        self.setWindowTitle(self.tr("PyGitMerge Help"))
        self.resize(900, 600)
        self.setWindowFlags(
            self.windowFlags()
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowMinimizeButtonHint
        )

        self._current_topic: str | None = None
        self._setup_ui()
        self._populate_navigation()

    def _setup_ui(self) -> None:
        """Setup UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Main splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel: Navigation
        nav_widget = QWidget()
        nav_layout = QVBoxLayout(nav_widget)
        nav_layout.setContentsMargins(8, 8, 8, 8)

        # Search box
        search_layout = QHBoxLayout()
        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText(self.tr("Search..."))
        self._search_edit.textChanged.connect(self._on_search)
        search_layout.addWidget(self._search_edit)
        nav_layout.addLayout(search_layout)

        # Navigation tree
        self._nav_tree = QTreeWidget()
        self._nav_tree.setHeaderHidden(True)
        self._nav_tree.itemClicked.connect(self._on_nav_item_clicked)
        nav_layout.addWidget(self._nav_tree)

        splitter.addWidget(nav_widget)

        # Right panel: Content
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)

        # Content browser
        self._browser = QTextBrowser()
        self._browser.setOpenExternalLinks(False)
        self._browser.setOpenLinks(False)  # Prevent navigation, handle all links manually
        self._browser.anchorClicked.connect(self._on_link_clicked)
        self._browser.setFont(QFont("Sans Serif", 10))
        self._browser.setLineWrapMode(QTextBrowser.LineWrapMode.WidgetWidth)
        self._browser.setWordWrapMode(QTextOption.WrapMode.WordWrap)
        content_layout.addWidget(self._browser)

        splitter.addWidget(content_widget)

        # Set splitter sizes (30% nav, 70% content)
        splitter.setSizes([270, 630])

        layout.addWidget(splitter)

        # Bottom buttons
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(8, 8, 8, 8)

        # Git Cheat Sheet button
        cheatsheet_btn = QPushButton(self.tr("Git Cheat Sheet"))
        cheatsheet_btn.clicked.connect(self._open_git_cheatsheet)
        button_layout.addWidget(cheatsheet_btn)

        # Open in Browser button
        browser_btn = QPushButton(self.tr("Open in Browser"))
        browser_btn.setToolTip(
            self.tr("Open this page in your web browser (with full multimedia support)")
        )
        browser_btn.clicked.connect(self._open_in_browser)
        button_layout.addWidget(browser_btn)

        button_layout.addStretch()

        # Close button
        close_btn = QPushButton(self.tr("Close"))
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)

        layout.addLayout(button_layout)

    def _populate_navigation(self) -> None:
        """Populate navigation tree from DOC_STRUCTURE."""
        self._nav_tree.clear()

        # Home item
        home_item = QTreeWidgetItem([self.tr("Welcome")])
        home_item.setData(0, Qt.ItemDataRole.UserRole, "index")
        self._nav_tree.addTopLevelItem(home_item)

        # Add structure
        for section_name, section_data in DOC_STRUCTURE.items():
            section_item = QTreeWidgetItem([self.tr(section_name)])
            topic = section_data.get("topic")
            if topic:
                section_item.setData(0, Qt.ItemDataRole.UserRole, topic)

            # Add children
            children = section_data.get("children", {})
            for child_name, child_data in children.items():
                child_item = QTreeWidgetItem([self.tr(child_name)])
                child_item.setData(0, Qt.ItemDataRole.UserRole, child_data.get("topic"))
                section_item.addChild(child_item)

            self._nav_tree.addTopLevelItem(section_item)

        # Expand all
        self._nav_tree.expandAll()

    def _on_nav_item_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle navigation item click."""
        topic = item.data(0, Qt.ItemDataRole.UserRole)
        if topic:
            self.load_topic(topic)

    def _on_search(self, text: str) -> None:
        """Handle search text change."""
        # Simple search: highlight matching items
        for i in range(self._nav_tree.topLevelItemCount()):
            top_item = self._nav_tree.topLevelItem(i)
            self._filter_tree_item(top_item, text.lower())

    def _filter_tree_item(self, item: QTreeWidgetItem, search_text: str) -> bool:
        """
        Filter tree item based on search text.

        Returns True if item or any child matches.
        """
        if not search_text:
            item.setHidden(False)
            for i in range(item.childCount()):
                self._filter_tree_item(item.child(i), search_text)
            return True

        # Check this item
        item_text = item.text(0).lower()
        matches = search_text in item_text

        # Check children
        child_matches = False
        for i in range(item.childCount()):
            if self._filter_tree_item(item.child(i), search_text):
                child_matches = True

        # Show if this or any child matches
        item.setHidden(not (matches or child_matches))
        return matches or child_matches

    def load_topic(self, topic: str, anchor: str | None = None) -> None:
        """
        Load a documentation topic.

        Args:
            topic: Topic path (e.g., "features/merge-editor")
            anchor: Optional anchor to scroll to
        """
        self._current_topic = topic

        docs_dir = get_docs_dir()
        topic_path = docs_dir / f"{topic}.md"

        if topic_path.exists():
            try:
                content = topic_path.read_text(encoding="utf-8")
                html = markdown_to_html(content, topic_path.parent)
                self._browser.setHtml(html)

                if anchor:
                    self._browser.scrollToAnchor(anchor)

                # Update window title
                self.setWindowTitle(self.tr("PyGitMerge Help") + f" - {topic}")

                # Select corresponding nav item
                self._select_nav_item(topic)

            except Exception as e:
                self._show_error(self.tr("Error loading topic: {0}").format(e))
        else:
            self._show_not_found(topic)

    def _select_nav_item(self, topic: str) -> None:
        """Select the navigation item for a topic."""
        for i in range(self._nav_tree.topLevelItemCount()):
            top_item = self._nav_tree.topLevelItem(i)
            if top_item.data(0, Qt.ItemDataRole.UserRole) == topic:
                self._nav_tree.setCurrentItem(top_item)
                return

            for j in range(top_item.childCount()):
                child_item = top_item.child(j)
                if child_item.data(0, Qt.ItemDataRole.UserRole) == topic:
                    self._nav_tree.setCurrentItem(child_item)
                    return

    def _show_not_found(self, topic: str) -> None:
        """Show 'topic not found' message."""
        html = markdown_to_html(
            f"# {self.tr('Topic Not Found')}\n\n"
            + self.tr("The help topic **{topic}** could not be found.").format(topic=topic)
            + "\n\n"
            + self.tr("This documentation may not have been written yet.")
            + "\n\n"
            + f"## {self.tr('What you can do:')}\n\n"
            + f"- {self.tr('Try searching for a different topic')}\n"
            + f"- {self.tr('Check the navigation panel on the left')}\n"
            + f"- [{self.tr('Open an issue')}](https://github.com/pygitmerge/pygitmerge/issues)"
            + f" {self.tr('to request this documentation')}\n\n"
            + f"## {self.tr('Available Topics')}\n\n"
            + f"- {self.tr('Getting Started')}\n"
            + f"- {self.tr('Git Concepts (Branches, Commits, Merging, etc.)')}\n"
            + f"- {self.tr('Feature Guides (Changes View, Merge Editor, etc.)')}\n"
            + f"- {self.tr('Troubleshooting')}\n"
        )
        self._browser.setHtml(html)

    def _show_error(self, message: str) -> None:
        """Show error message."""
        html = markdown_to_html(
            f"# {self.tr('Error')}\n\n"
            + f"{message}\n\n"
            + f"{self.tr('Please try again or')} "
            + f"[{self.tr('report this issue')}]"
            + "(https://github.com/pygitmerge/pygitmerge/issues).\n"
        )
        self._browser.setHtml(html)

    def _on_link_clicked(self, url: QUrl) -> None:
        """Handle link click in content."""
        url_str = url.toString()

        if url_str.startswith("http://") or url_str.startswith("https://"):
            # External link - open in browser
            QDesktopServices.openUrl(url)
        elif url_str.startswith("card:"):
            # Card link - open card viewer (non-modal)
            card_id = url_str[5:]  # Remove "card:" prefix
            dialog = CardViewerDialog(card_id, self)
            dialog.show()
        elif url_str.startswith("image:"):
            # Image link - open image viewer dialog
            image_path = url_str[6:]  # Remove "image:" prefix
            self._show_image_dialog(image_path)
        elif url_str.startswith("#"):
            # Anchor link - scroll to anchor
            self._browser.scrollToAnchor(url_str[1:])
        else:
            # Internal link - load topic
            # Handle relative paths
            if self._current_topic:
                current_dir = Path(self._current_topic).parent
                new_topic = str(current_dir / url_str).replace(".md", "")
            else:
                new_topic = url_str.replace(".md", "")

            self.load_topic(new_topic)

    def _show_image_dialog(self, image_path: str) -> None:
        """Show an image in a separate viewer dialog.

        Args:
            image_path: Absolute path to the image file
        """
        path = Path(image_path)
        if not path.exists():
            return

        dialog = _ImageViewerDialog(path, self)
        dialog.show()

    def _open_git_cheatsheet(self) -> None:
        """Open Git cheat sheet in browser."""
        QDesktopServices.openUrl(QUrl("https://git-scm.com/cheat-sheet"))

    def _open_in_browser(self) -> None:
        """Open current topic in system browser (HTML version)."""
        from pygitmerge.utils.i18n import get_current_language

        site_dir = self._find_site_directory()
        if not site_dir:
            return

        # Get current language for language-specific path
        language = get_current_language()

        # Map topic to HTML file path
        # With mkdocs-static-i18n: en is at root, de/es are in subfolders
        if self._current_topic:
            topic_file = f"{self._current_topic}.html"
        else:
            topic_file = "index.html"

        # Try language-specific path first (for non-English)
        if language != "en":
            lang_file = site_dir / language / topic_file
            if lang_file.exists():
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(lang_file)))
                return

        # English or fallback to root
        html_file = site_dir / topic_file
        if html_file.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(html_file)))
        else:
            # Fallback to index
            index_file = site_dir / "index.html"
            if index_file.exists():
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(index_file)))

    def _find_site_directory(self) -> Path | None:
        """Find the MkDocs generated site directory."""
        possible_paths = [
            Path(__file__).parent.parent.parent / "site",
            Path.cwd() / "site",
        ]

        for path in possible_paths:
            if path.exists() and (path / "index.html").exists():
                return path

        return None

    def keyPressEvent(self, event) -> None:
        """Handle key press events."""
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)
