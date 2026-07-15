# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Editor dialog for vi/vim/nano commands."""

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QStyle,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.file_content_view import SyntaxHighlightedEditor, is_dark_theme


class EditorDialog(BaseDialog):
    """
    Dialog for editing files.

    Uses SyntaxHighlightedEditor for:
    - Syntax highlighting based on file extension
    - Line numbers
    - Theme-aware colors
    - Undo/Redo support
    """

    def __init__(self, filepath: Path, parent=None):
        """
        Args:
            filepath: Path to the file
            parent: Parent widget
        """
        super().__init__(parent, use_overlay=False)

        self._filepath = filepath
        self._is_new_file = not filepath.exists()

        self.setWindowTitle(self.tr("Edit: {name}").format(name=filepath.name))
        self.setMinimumSize(500, 350)
        self.resize(750, 500)

        self._setup_ui()
        self._setup_shortcuts()
        self._load_content()
        self._update_button_states()

    @property
    def _is_modified(self) -> bool:
        """Compatibility property for tests."""
        return self._editor.is_modified()

    def _setup_ui(self):
        """Setup the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Toolbar
        toolbar = self._create_toolbar()
        layout.addWidget(toolbar)

        # Editor-Widget mit Syntax-Highlighting
        self._editor = SyntaxHighlightedEditor(self)
        self._editor.set_lexer_for_file(str(self._filepath))
        self._editor.modification_changed.connect(self._on_modification_changed)

        # Connect undo/redo availability signals
        if hasattr(self._editor, "modificationChanged"):
            # QScintilla
            self._editor.textChanged.connect(self._update_button_states)
        else:
            # QPlainTextEdit fallback
            self._editor.undoAvailable.connect(lambda _: self._update_button_states())
            self._editor.redoAvailable.connect(lambda _: self._update_button_states())

        layout.addWidget(self._editor, 1)

        # Footer with file path
        footer = self._create_footer()
        layout.addWidget(footer)

    def _create_toolbar(self) -> QToolBar:
        """Create the editor toolbar."""
        toolbar = QToolBar()
        toolbar.setMovable(False)

        dark = is_dark_theme()

        # Undo button with icon
        self._undo_btn = QPushButton()
        self._undo_btn.setText(" " + self.tr("Undo"))
        self._undo_btn.setIcon(self._get_toolbar_icon("undo", dark))
        self._undo_btn.setToolTip(self.tr("Undo (Ctrl+Z)"))
        self._undo_btn.setEnabled(False)
        self._undo_btn.clicked.connect(self._on_undo)
        toolbar.addWidget(self._undo_btn)

        # Redo button with icon
        self._redo_btn = QPushButton()
        self._redo_btn.setText(" " + self.tr("Redo"))
        self._redo_btn.setIcon(self._get_toolbar_icon("redo", dark))
        self._redo_btn.setToolTip(self.tr("Redo (Ctrl+Y)"))
        self._redo_btn.setEnabled(False)
        self._redo_btn.clicked.connect(self._on_redo)
        toolbar.addWidget(self._redo_btn)

        # Status label (new file indicator)
        if self._is_new_file:
            toolbar.addSeparator()
            new_label = QLabel(" " + self.tr("(New File)"))
            new_label.setStyleSheet("color: #22c55e; font-style: italic;")
            toolbar.addWidget(new_label)

        # Flexible spacer
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        spacer.setStyleSheet("background: transparent;")
        toolbar.addWidget(spacer)

        # Cancel button with icon
        cancel_btn = QPushButton()
        cancel_btn.setText(" " + self.tr("Cancel"))
        cancel_btn.setIcon(self._get_toolbar_icon("discard", dark))
        cancel_btn.setToolTip(self.tr("Close (Escape)"))
        cancel_btn.clicked.connect(self.reject)
        toolbar.addWidget(cancel_btn)

        # Save button with icon (rightmost)
        self._save_btn = QPushButton()
        self._save_btn.setText(" " + self.tr("Save"))
        self._save_btn.setIcon(self._get_toolbar_icon("save", dark))
        self._save_btn.setToolTip(self.tr("Save and close (Ctrl+S)"))
        self._save_btn.clicked.connect(self._save)
        toolbar.addWidget(self._save_btn)

        return toolbar

    def _get_toolbar_icon(self, name: str, dark: bool):
        """Get a theme-appropriate icon for toolbar buttons."""
        from PyQt6.QtGui import QIcon

        style = QApplication.style()

        icon_map = {
            "undo": QStyle.StandardPixmap.SP_ArrowBack,
            "redo": QStyle.StandardPixmap.SP_ArrowForward,
            "save": QStyle.StandardPixmap.SP_DialogSaveButton,
            "discard": QStyle.StandardPixmap.SP_DialogDiscardButton,
        }

        if name in icon_map:
            return style.standardIcon(icon_map[name])

        return QIcon()

    def _create_footer(self) -> QLabel:
        """Create the footer with file path."""
        footer = QLabel(f"  {self._filepath}")
        footer.setStyleSheet("""
            QLabel {
                color: #6b7280;
                font-size: 9pt;
                padding: 4px 8px;
                background: transparent;
                border-top: 1px solid #e5e7eb;
            }
        """)
        footer.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        return footer

    def _setup_shortcuts(self):
        """Setup keyboard shortcuts."""
        # Ctrl+S: Save
        save_shortcut = QShortcut(QKeySequence.StandardKey.Save, self)
        save_shortcut.activated.connect(self._save_file)

        # Ctrl+Z: Undo
        undo_shortcut = QShortcut(QKeySequence.StandardKey.Undo, self)
        undo_shortcut.activated.connect(self._on_undo)

        # Ctrl+Y: Redo
        redo_shortcut = QShortcut(QKeySequence.StandardKey.Redo, self)
        redo_shortcut.activated.connect(self._on_redo)

        # Escape: Close
        esc_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc_shortcut.activated.connect(self.reject)

    def _load_content(self):
        """Load file content into editor."""
        if self._is_new_file:
            self._editor.set_content("")
        else:
            try:
                content = self._filepath.read_text(encoding="utf-8")
                self._editor.set_content(content)
            except Exception as e:
                QMessageBox.warning(
                    self, self.tr("Error"), self.tr("File could not be read:") + f"\n{e}"
                )
                self._editor.set_content("")

    def _on_undo(self):
        """Handle undo action."""
        if hasattr(self._editor, "undo"):
            self._editor.undo()
        self._update_button_states()

    def _on_redo(self):
        """Handle redo action."""
        if hasattr(self._editor, "redo"):
            self._editor.redo()
        self._update_button_states()

    def _update_button_states(self):
        """Update undo/redo button enabled states."""
        if hasattr(self._editor, "isUndoAvailable"):
            # QScintilla
            self._undo_btn.setEnabled(self._editor.isUndoAvailable())
            self._redo_btn.setEnabled(self._editor.isRedoAvailable())
        elif hasattr(self._editor, "document"):
            # QPlainTextEdit
            self._undo_btn.setEnabled(self._editor.document().isUndoAvailable())
            self._redo_btn.setEnabled(self._editor.document().isRedoAvailable())

    def _save_file(self) -> bool:
        """Save content to file without closing dialog."""
        content = self._editor.get_content()

        try:
            # Create directory if needed
            self._filepath.parent.mkdir(parents=True, exist_ok=True)

            # Write file
            self._filepath.write_text(content, encoding="utf-8")
            self._editor.set_modified(False)

            # Update window title to remove "*"
            self.setWindowTitle(self.tr("Edit: {name}").format(name=self._filepath.name))

            return True

        except Exception as e:
            QMessageBox.critical(
                self, self.tr("Error"), self.tr("File could not be saved:") + f"\n{e}"
            )
            return False

    def _save(self):
        """Save content to file and close dialog."""
        if self._save_file():
            self.accept()

    def _on_modification_changed(self, modified: bool):
        """Update window title based on modification state."""
        title = self.tr("Edit: {name}").format(name=self._filepath.name)
        if modified:
            title += " *"
        self.setWindowTitle(title)

    def closeEvent(self, event):
        """Handle window close event."""
        if self._editor.is_modified():
            result = self._prompt_save()
            if result == QMessageBox.StandardButton.Save:
                if self._save_file():
                    event.accept()
                else:
                    event.ignore()
            elif result == QMessageBox.StandardButton.Discard:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    def reject(self):
        """Override reject to prompt for unsaved changes."""
        if self._editor.is_modified():
            result = self._prompt_save()
            if result == QMessageBox.StandardButton.Save:
                if self._save_file():
                    super().reject()
            elif result == QMessageBox.StandardButton.Discard:
                super().reject()
            # Cancel: do nothing
        else:
            super().reject()

    def _prompt_save(self) -> QMessageBox.StandardButton:
        """
        Prompt user to save unsaved changes.

        Returns:
            The button clicked by the user
        """
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle(self.tr("Unsaved Changes"))
        msg.setText(self.tr("Do you want to save the changes?"))
        msg.setStandardButtons(
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel
        )
        msg.setDefaultButton(QMessageBox.StandardButton.Save)

        return msg.exec()
