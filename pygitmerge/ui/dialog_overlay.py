"""
Dialog Overlay - Semi-transparent background dimming for modal dialogs.

Provides visual emphasis when dialogs appear by dimming the background.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QWidget


class DialogOverlay(QWidget):
    """
    Semi-transparent overlay that dims the background when dialogs are shown.

    Provides modal-like visual behavior by darkening the parent widget.
    Automatically resizes to fill parent and can emit click events.
    """

    clicked = pyqtSignal()

    def __init__(self, parent=None):
        """
        Initialize dialog overlay.

        Args:
            parent: Parent widget to overlay
        """
        super().__init__(parent)
        self.setObjectName("dialogOverlay")
        self.setStyleSheet(
            """
            #dialogOverlay {
                background-color: rgba(0, 0, 0, 0.5);
            }
        """
        )
        self.hide()

        # Set window flags to ensure overlay is on top
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)

    def mousePressEvent(self, event):
        """
        Handle click on overlay.

        Emits clicked signal which can be used to close dialogs.
        """
        self.clicked.emit()
        super().mousePressEvent(event)

    def showEvent(self, event):
        """
        Handle show event - resize overlay to fill parent.

        Automatically resizes to cover the entire parent widget.
        """
        super().showEvent(event)
        if self.parent():
            self.resize(self.parent().size())
            self.raise_()  # Bring to front

    def resizeEvent(self, event):
        """
        Handle parent resize - keep overlay sized to parent.

        Ensures overlay always covers the parent widget completely.
        """
        super().resizeEvent(event)
        if self.parent() and self.isVisible():
            self.resize(self.parent().size())
