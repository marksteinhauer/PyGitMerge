# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Card Viewer Dialog for displaying Quick Reference Cards."""

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QLabel,
    QSizePolicy,
    QVBoxLayout,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.utils.i18n import get_current_language


class CardViewerDialog(BaseDialog):
    """Dialog for displaying Quick Reference Cards.

    Uses pre-generated PNG files for crisp display.
    The dialog is non-modal so users can keep working while viewing cards.
    Cards are stored in language-specific folders with fallback to English.
    """

    # Card definitions: card_id -> (filename, title_key)
    # Titles are translated via self.tr()
    CARDS = {
        "commit-messages": ("commit-message-format.png", "Commit Messages"),
        "feature-branch": ("feature-branch-workflow.png", "Feature Branch Workflow"),
        "merge-vs-rebase": ("merge-vs-rebase.png", "Merge vs. Rebase"),
        "conflict-resolution": ("conflict-resolution.png", "Conflict Resolution"),
        "stash": ("stash-workflow.png", "Git Stash"),
        "remote-operations": ("remote-operations.png", "Remote Operations"),
    }

    def __init__(self, card_id: str, parent=None):
        """Initialize the card viewer dialog.

        Args:
            card_id: The ID of the card to display (e.g., "commit-messages")
            parent: Parent widget
        """
        super().__init__(parent, card_id=card_id)

        # Make dialog non-modal so user can keep working
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setStyleSheet("QDialog { background: black; }")

        # Get card info
        card_info = self.CARDS.get(card_id)
        if not card_info:
            self._show_error(self.tr("Unknown card:") + f" {card_id}")
            return

        filename, title = card_info
        self.setWindowTitle(self.tr("Quick Reference: {title}").format(title=self.tr(title)))

        # Find the card file (with language fallback)
        card_path = self._find_card_file(filename)
        if not card_path:
            self._show_error(self.tr("Card file not found:") + f" {filename}")
            return

        self._setup_ui(card_path)

    def _find_card_file(self, filename: str) -> Path | None:
        """Find the card file with language fallback.

        Looks for the card in the current language folder first,
        then falls back to English if not found.

        Args:
            filename: The card filename (e.g., "commit-message-format.png")

        Returns:
            Path to the card file, or None if not found
        """
        current_lang = get_current_language()
        languages_to_try = [current_lang]
        if current_lang != "en":
            languages_to_try.append("en")  # Fallback to English

        # Base directories to search
        base_dirs = [
            Path(__file__).parent.parent.parent / "docs" / "assets" / "cards",
            Path(__file__).parent.parent.parent / "docs" / "media" / "cards",
            Path.cwd() / "docs" / "assets" / "cards",
            Path.cwd() / "docs" / "media" / "cards",
        ]

        for base_dir in base_dirs:
            if not base_dir.exists():
                continue

            # Try language-specific folders first
            for lang in languages_to_try:
                card_path = base_dir / lang / filename
                if card_path.exists():
                    return card_path

            # Fallback: check root of cards directory (legacy support)
            card_path = base_dir / filename
            if card_path.exists():
                return card_path

        return None

    def _setup_ui(self, card_path: Path):
        """Set up the dialog UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Create label for the image
        self._image_label = QLabel()
        self._image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._image_label.setStyleSheet("QLabel { background: black; }")
        # Allow label to shrink below pixmap size
        self._image_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self._image_label.setMinimumSize(200, 150)

        # Load the PNG
        self._original_pixmap = QPixmap(str(card_path))

        if not self._original_pixmap.isNull():
            # Set initial dialog size based on image (scaled down if needed)
            img_width = self._original_pixmap.width()
            img_height = self._original_pixmap.height()

            # Scale to reasonable initial size
            max_width = 900
            if img_width > max_width:
                scale = max_width / img_width
                initial_width = max_width
                initial_height = int(img_height * scale)
            else:
                initial_width = img_width
                initial_height = img_height

            self.resize(initial_width + 20, initial_height + 20)
            self._update_image()
        else:
            self._image_label.setText(self.tr("Could not load card image."))
            self.resize(400, 150)

        layout.addWidget(self._image_label)

    def _update_image(self):
        """Update image to fit current window size."""
        if not hasattr(self, "_original_pixmap") or self._original_pixmap.isNull():
            return

        available_width = self.width() - 20
        available_height = self.height() - 20

        scaled = self._original_pixmap.scaled(
            available_width,
            available_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._image_label.setPixmap(scaled)

    def resizeEvent(self, event):
        """Handle resize to scale image smoothly."""
        super().resizeEvent(event)
        self._update_image()

    def _show_error(self, message: str):
        """Show an error message in the dialog."""
        self.setWindowTitle(self.tr("Error"))
        self.resize(400, 150)

        layout = QVBoxLayout(self)
        label = QLabel(message)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        layout.addWidget(label)

    def keyPressEvent(self, event):
        """Handle key press events."""
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)

    @classmethod
    def get_available_cards(cls) -> dict:
        """Get all available card IDs and their titles."""
        return {card_id: info[1] for card_id, info in cls.CARDS.items()}
