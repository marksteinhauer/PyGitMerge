# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Dialog for viewing plain file content."""

from pathlib import Path

from PyQt6.Qsci import QsciScintilla
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.merge_editor import LEXER_MAP


class FileContentDialog(BaseDialog):
    """
    Dialog for viewing plain file content from different versions.

    Shows file content from HEAD, Staged, or Working Directory
    without any diff formatting.
    """

    def __init__(
        self, git_wrapper: GitWrapper, file_path: Path, version: str = "HEAD", parent=None
    ):
        """
        Initialize file content dialog.

        Args:
            git_wrapper: GitWrapper instance
            file_path: Path to file (relative to repo root)
            version: Version to show - "HEAD", "STAGED", or "WORKDIR"
            parent: Parent widget
        """
        self._git_wrapper = git_wrapper
        self._file_path = file_path
        self._version = version

        super().__init__(parent, file=str(file_path), version=version)

        self._setup_ui()
        self._load_content()

    def _setup_ui(self):
        """Setup UI components."""
        # Window setup
        version_labels = {
            "HEAD": self.tr("HEAD (Last Commit)"),
            "STAGED": self.tr("Staged"),
            "WORKDIR": self.tr("Working Directory"),
        }
        version_label = version_labels.get(self._version, self._version)
        self.setWindowTitle(f"{self._file_path.name} - {version_label}")
        self.resize(800, 600)

        layout = QVBoxLayout(self)

        # Header
        header_layout = QHBoxLayout()

        file_label = QLabel(f"<b>{self._file_path}</b>")
        header_layout.addWidget(file_label)

        version_badge = QLabel(f"[{version_label}]")
        version_badge.setStyleSheet("""
            QLabel {
                background-color: #0366d6;
                color: white;
                padding: 2px 8px;
                border-radius: 3px;
                font-weight: bold;
            }
        """)
        header_layout.addWidget(version_badge)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # Editor (read-only)
        self._editor = QsciScintilla()
        self._editor.setReadOnly(True)
        self._editor.setUtf8(True)

        # Font - use configured editor font
        from pygitmerge.ui.font_utils import get_editor_font

        font = get_editor_font()
        self._editor.setFont(font)

        # Line numbers
        self._editor.setMarginType(0, QsciScintilla.MarginType.NumberMargin)
        self._editor.setMarginWidth(0, "00000")
        self._editor.setMarginsForegroundColor(Qt.GlobalColor.gray)

        # Syntax highlighting based on file extension
        self._apply_lexer()

        layout.addWidget(self._editor)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        close_btn = QPushButton(self.tr("Close"))
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)

        layout.addLayout(button_layout)

    def _apply_lexer(self):
        """Apply syntax highlighting based on file extension."""
        ext = self._file_path.suffix.lower()
        if ext in LEXER_MAP:
            lexer_class = LEXER_MAP[ext]
            lexer = lexer_class(self._editor)
            self._editor.setLexer(lexer)

    def _load_content(self):
        """Load file content from the specified version."""
        try:
            if self._version == "HEAD":
                content = self._git_wrapper.get_file_content(self._file_path, "HEAD")
            elif self._version == "STAGED":
                content = self._git_wrapper.get_file_content_staged(self._file_path)
            elif self._version == "WORKDIR":
                content = self._git_wrapper.get_file_content(self._file_path, "WORKDIR")
            else:
                # Try to use version as a ref (branch name, commit SHA)
                content = self._git_wrapper.get_file_content(self._file_path, self._version)

            # Check if file is binary
            if content == "<binary file>":
                # Get file type from extension
                from pygitmerge.utils.file_utils import get_binary_file_type

                file_type = self.tr(get_binary_file_type(self._file_path.suffix))

                content = (
                    f"{file_type}\n\n"
                    + self.tr("This is a binary file and cannot be displayed as text.")
                    + "\n"
                    + self.tr("Binary files are not supported in the text viewer.")
                )

            self._editor.setText(content)

        except FileNotFoundError:
            self._editor.setText(
                self.tr("File not found in {version}: {path}").format(
                    version=self._version, path=self._file_path
                )
            )
        except Exception as e:
            self._editor.setText(self.tr("Error loading file: {error}").format(error=e))
