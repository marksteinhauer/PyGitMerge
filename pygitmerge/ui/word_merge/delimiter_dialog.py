"""
Delimiter Selection Dialog for Word-Level Merge.

Allows users to choose the delimiter for splitting lines into words.
"""

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QRadioButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.delimiter_detector import (
    detect_delimiter_with_confidence,
)
from pygitmerge.core.fixed_width_detector import (
    detect_fixed_width_columns,
)
from pygitmerge.core.word_splitter import split_line
from pygitmerge.ui.base_dialog import BaseDialog


class DelimiterDialog(BaseDialog):
    """
    Dialog for selecting delimiter for word-level merge.

    Features:
    - Common delimiter presets (comma, semicolon, slash, etc.)
    - Custom delimiter input
    - Auto-detection with visual feedback
    - Live preview of split results
    - Options for whitespace preservation and consecutive delimiter handling
    """

    def __init__(
        self,
        ours_line: str,
        theirs_line: str,
        base_line: str | None = None,
        file_path: Path | None = None,
        parent: QWidget | None = None,
    ):
        """
        Initialize delimiter selection dialog.

        Args:
            ours_line: Line from "ours" version
            theirs_line: Line from "theirs" version
            base_line: Line from "base" version (optional)
            file_path: Optional file path for context
            parent: Parent widget
        """
        self._ours_line = ours_line
        self._theirs_line = theirs_line
        self._base_line = base_line
        self._file_path = file_path

        # State
        self._detected_delimiter: str | None = None
        self._detected_confidence: float = 0.0
        self._selected_delimiter: str = ","  # Default

        # Fixed-Width state
        self._detected_fixed_width: list[int] | None = None
        self._detected_fw_confidence: float = 0.0
        self._is_fixed_width_mode: bool = False
        self._column_widths: list[int] = []

        super().__init__(
            parent,
            ours_length=len(ours_line),
            theirs_length=len(theirs_line),
            file_path=str(file_path) if file_path else None,
        )

        self.setModal(True)
        self._setup_ui()
        self._auto_detect()  # Run auto-detection on open

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Word-Level Merge - Choose Delimiter"))
        self.setMinimumWidth(450)
        self.setMinimumHeight(600)
        self.resize(600, 700)  # Default size (can be made smaller to minimum)

        layout = QVBoxLayout(self)

        # Instructions
        instruction_label = QLabel(
            self.tr("Choose the delimiter to split this line into words for easier comparison:")
        )
        instruction_label.setWordWrap(True)
        layout.addWidget(instruction_label)

        # Delimiter selection group
        delimiter_group = self._create_delimiter_group()
        layout.addWidget(delimiter_group)

        # Options group
        options_group = self._create_options_group()
        layout.addWidget(options_group)

        # Preview group (give it most of the space)
        preview_group = self._create_preview_group()
        layout.addWidget(preview_group, stretch=1)  # Stretch factor 1 - takes available space

        # NO addStretch() here - we want preview to expand, not whitespace!

        # Dialog buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Ok
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        # Update button text
        ok_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        if ok_button:
            ok_button.setText(self.tr("Open Word-Merge Editor"))

    def _create_delimiter_group(self) -> QGroupBox:
        """Create delimiter selection group box."""
        group = QGroupBox(self.tr("Split line by delimiter:"))
        layout = QVBoxLayout(group)

        # Radio button group
        self._delimiter_button_group = QButtonGroup(self)

        # Common delimiters arranged in 3 columns
        delimiters = [
            (",", self.tr("Comma (,)")),
            (";", self.tr("Semicolon (;)")),
            ("/", self.tr("Slash (/)")),
            ("\\", self.tr("Backslash (\\)")),
            ("|", self.tr("Pipe (|)")),
            (":", self.tr("Colon (:)")),
            ("\t", self.tr("Tab (\\t)")),
            (" ", self.tr("Space")),
        ]

        # Create grid layout for delimiters (3 columns)
        from PyQt6.QtWidgets import QGridLayout

        grid_layout = QGridLayout()
        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setColumnStretch(2, 1)

        for idx, (delimiter_char, label_text) in enumerate(delimiters):
            radio = QRadioButton(label_text)
            radio.setProperty("delimiter", delimiter_char)
            radio.toggled.connect(self._on_delimiter_changed)
            self._delimiter_button_group.addButton(radio)

            # Calculate row and column (3 columns)
            row = idx // 3
            col = idx % 3
            grid_layout.addWidget(radio, row, col)

            # Store reference to first radio button
            if delimiter_char == ",":
                self._comma_radio = radio

        layout.addLayout(grid_layout)

        # Fixed-Width option
        fixed_width_layout = QHBoxLayout()

        self._fixed_width_radio = QRadioButton(self.tr("Fixed-Width (e.g., COBOL):"))
        self._fixed_width_radio.toggled.connect(self._on_delimiter_changed)
        self._delimiter_button_group.addButton(self._fixed_width_radio)
        fixed_width_layout.addWidget(self._fixed_width_radio)

        self._column_widths_input = QLineEdit()
        self._column_widths_input.setPlaceholderText(self.tr("Column widths (e.g., '12,4,13,5')"))
        self._column_widths_input.setMaxLength(50)
        self._column_widths_input.textChanged.connect(self._on_column_widths_changed)
        self._column_widths_input.setEnabled(False)
        fixed_width_layout.addWidget(self._column_widths_input)

        # Auto-detect button for column widths
        from PyQt6.QtWidgets import QPushButton

        self._auto_detect_fw_button = QPushButton(self.tr("Auto-detect"))
        self._auto_detect_fw_button.setToolTip(self.tr("Automatically detect column widths"))
        self._auto_detect_fw_button.clicked.connect(self._on_auto_detect_fixed_width)
        self._auto_detect_fw_button.setEnabled(False)
        self._auto_detect_fw_button.setMaximumWidth(100)
        fixed_width_layout.addWidget(self._auto_detect_fw_button)

        layout.addLayout(fixed_width_layout)

        # Connect fixed-width radio to enable/disable input
        self._fixed_width_radio.toggled.connect(self._column_widths_input.setEnabled)
        self._fixed_width_radio.toggled.connect(self._auto_detect_fw_button.setEnabled)

        # Custom delimiter option
        custom_layout = QHBoxLayout()

        self._custom_radio = QRadioButton(self.tr("Custom:"))
        self._custom_radio.toggled.connect(self._on_delimiter_changed)
        self._delimiter_button_group.addButton(self._custom_radio)
        custom_layout.addWidget(self._custom_radio)

        self._custom_input = QLineEdit()
        self._custom_input.setPlaceholderText(self.tr("Enter delimiter (e.g., ', ' or ':::')"))
        self._custom_input.setMaxLength(10)
        self._custom_input.textChanged.connect(self._on_custom_delimiter_changed)
        self._custom_input.setEnabled(False)
        custom_layout.addWidget(self._custom_input)

        # Regex checkbox
        self._regex_checkbox = QCheckBox(self.tr("Regex"))
        self._regex_checkbox.setToolTip(
            self.tr(
                "Treat custom delimiter as regular expression (e.g., \\s+ for multiple whitespace)"
            )
        )
        self._regex_checkbox.toggled.connect(self._on_delimiter_changed)
        self._regex_checkbox.setEnabled(False)
        custom_layout.addWidget(self._regex_checkbox)

        layout.addLayout(custom_layout)

        # Connect custom radio to enable/disable custom input
        self._custom_radio.toggled.connect(self._custom_input.setEnabled)
        self._custom_radio.toggled.connect(self._regex_checkbox.setEnabled)

        return group

    def _create_options_group(self) -> QGroupBox:
        """Create options group box."""
        group = QGroupBox(self.tr("Options:"))
        layout = QVBoxLayout(group)

        # Auto-detect option
        self._auto_detect_checkbox = QCheckBox(self.tr("Auto-detect delimiter"))
        self._auto_detect_checkbox.setChecked(True)
        self._auto_detect_checkbox.setToolTip(
            self.tr("Automatically suggest the most likely delimiter based on line content")
        )
        layout.addWidget(self._auto_detect_checkbox)

        # Auto-detection result label
        self._auto_detect_label = QLabel("")
        self._auto_detect_label.setStyleSheet("color: palette(mid); font-style: italic;")
        layout.addWidget(self._auto_detect_label)

        # Preserve whitespace option
        self._preserve_ws_checkbox = QCheckBox(self.tr("Preserve whitespace around delimiter"))
        self._preserve_ws_checkbox.setChecked(True)
        self._preserve_ws_checkbox.setToolTip(
            self.tr(
                "Keep spaces/tabs around delimiter (e.g., 'a, b' → ['a', ' b'] instead of ['a', 'b'])"
            )
        )
        self._preserve_ws_checkbox.toggled.connect(self._on_options_changed)
        layout.addWidget(self._preserve_ws_checkbox)

        # Consecutive delimiters option
        self._consecutive_checkbox = QCheckBox(self.tr("Treat consecutive delimiters as one"))
        self._consecutive_checkbox.setChecked(False)
        self._consecutive_checkbox.setToolTip(
            self.tr(
                "Treat multiple consecutive delimiters as a single delimiter (e.g., 'a,,b' → ['a', 'b'])"
            )
        )
        self._consecutive_checkbox.toggled.connect(self._on_options_changed)
        layout.addWidget(self._consecutive_checkbox)

        # Quote-aware option
        self._quote_aware_checkbox = QCheckBox(self.tr("Quote-aware splitting (CSV-style)"))
        self._quote_aware_checkbox.setChecked(False)
        self._quote_aware_checkbox.setToolTip(
            self.tr(
                "Don't split on delimiters inside quoted strings (e.g., 'a,\"b,c\",d' → ['a', '\"b,c\"', 'd'])"
            )
        )
        self._quote_aware_checkbox.toggled.connect(self._on_options_changed)
        layout.addWidget(self._quote_aware_checkbox)

        return group

    def _create_preview_group(self) -> QGroupBox:
        """Create preview group box."""
        group = QGroupBox(self.tr("Preview:"))
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 6, 6, 6)  # Tighter margins

        # Preview info label (fixed height to prevent resizing)
        self._preview_info_label = QLabel("")
        self._preview_info_label.setFixedHeight(20)  # Single line height
        self._preview_info_label.setWordWrap(False)
        layout.addWidget(self._preview_info_label)

        # Preview text editor (read-only)
        self._preview_editor = QTextEdit()
        self._preview_editor.setReadOnly(True)

        # Use configured editor font like in merge editor
        from pygitmerge.ui.font_utils import get_editor_font

        mono_font = get_editor_font()
        self._preview_editor.setFont(mono_font)

        # Disable line wrapping - allow horizontal scrolling
        self._preview_editor.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)

        # Enable horizontal scrollbar to prevent dialog from getting too wide
        self._preview_editor.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._preview_editor.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Set minimum height
        self._preview_editor.setMinimumHeight(200)

        # Let it expand to fill available space
        from PyQt6.QtWidgets import QSizePolicy

        self._preview_editor.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        layout.addWidget(self._preview_editor, stretch=1)  # Give it stretch factor

        return group

    def _auto_detect(self):
        """Auto-detect delimiter or Fixed-Width format and update UI."""
        if not self._auto_detect_checkbox.isChecked():
            return

        try:
            # First check for Fixed-Width format
            widths, fw_confidence = detect_fixed_width_columns(
                self._ours_line, self._theirs_line, self._base_line
            )

            self._detected_fixed_width = widths if widths else None
            self._detected_fw_confidence = fw_confidence

            # Then check for delimiter
            delimiter, delim_confidence = detect_delimiter_with_confidence(
                self._ours_line,
                file_path=self._file_path,
                respect_quotes=True,
            )

            self._detected_delimiter = delimiter
            self._detected_confidence = delim_confidence

            # Choose format with higher confidence
            if fw_confidence >= 0.6 and fw_confidence > delim_confidence:
                # Fixed-Width format detected
                widths_str = ",".join(str(w) for w in widths)
                confidence_pct = int(fw_confidence * 100)
                self._auto_detect_label.setText(
                    self.tr("Detected: Fixed-Width format ({confidence}% confidence)").format(
                        confidence=confidence_pct
                    )
                )

                # Select Fixed-Width radio and populate widths
                self._fixed_width_radio.setChecked(True)
                self._column_widths_input.setText(widths_str)
            else:
                # Delimiter format detected
                confidence_pct = int(delim_confidence * 100)
                self._auto_detect_label.setText(
                    self.tr("Detected: {delimiter} ({confidence}% confidence)").format(
                        delimiter=self._format_delimiter_name(delimiter),
                        confidence=confidence_pct,
                    )
                )

                # Select corresponding radio button
                self._select_delimiter_radio(delimiter)

        except Exception as e:
            self._auto_detect_label.setText(self.tr("Auto-detection failed: {}").format(e))

    def _select_delimiter_radio(self, delimiter: str):
        """Select the radio button for the given delimiter."""
        # Check if it's one of the preset delimiters
        for button in self._delimiter_button_group.buttons():
            if hasattr(button, "property") and button.property("delimiter") == delimiter:
                button.setChecked(True)
                return

        # If not found in presets, it must be custom
        self._custom_radio.setChecked(True)
        self._custom_input.setText(delimiter)

    def _format_delimiter_name(self, delimiter: str) -> str:
        """Format delimiter for display."""
        names = {
            ",": self.tr("Comma (,)"),
            ";": self.tr("Semicolon (;)"),
            "/": self.tr("Slash (/)"),
            "\\": self.tr("Backslash (\\)"),
            "|": self.tr("Pipe (|)"),
            ":": self.tr("Colon (:)"),
            "\t": self.tr("Tab"),
            " ": self.tr("Space"),
        }
        return names.get(delimiter, f"'{delimiter}'")

    def _on_delimiter_changed(self):
        """Handle delimiter selection change."""
        # Determine selected delimiter or Fixed-Width mode
        if self._fixed_width_radio.isChecked():
            # Fixed-Width mode
            self._is_fixed_width_mode = True
            widths_text = self._column_widths_input.text().strip()

            # Parse column widths
            try:
                if widths_text:
                    # Check if user entered a single width (e.g., "12") or multiple (e.g., "8,12,10")
                    if "," not in widths_text:
                        # Single width - expand to all columns based on line length
                        single_width = int(widths_text.strip())

                        # Calculate number of columns from longest line
                        line_length = max(len(self._ours_line), len(self._theirs_line))
                        if line_length > 0 and single_width > 0:
                            num_columns = (
                                line_length + single_width - 1
                            ) // single_width  # Ceiling division

                            # Generate column widths list
                            self._column_widths = [single_width] * num_columns

                            # Create delimiter spec with expanded widths
                            widths_str = ",".join(str(single_width) for _ in range(num_columns))
                            self._selected_delimiter = f"fixed:{widths_str}"
                        else:
                            self._column_widths = []
                            self._selected_delimiter = ""
                    else:
                        # Multiple widths provided - parse as comma-separated list
                        self._column_widths = [int(w.strip()) for w in widths_text.split(",")]
                        # Create delimiter spec in format "fixed:12,4,13,5"
                        self._selected_delimiter = f"fixed:{widths_text}"
                else:
                    self._column_widths = []
                    self._selected_delimiter = ""
            except ValueError:
                # Invalid format, clear selection
                self._column_widths = []
                self._selected_delimiter = ""

        elif self._custom_radio.isChecked():
            self._is_fixed_width_mode = False
            custom_text = self._custom_input.text()
            if self._regex_checkbox.isChecked() and custom_text:
                self._selected_delimiter = f"regex:{custom_text}"
            else:
                self._selected_delimiter = custom_text
        else:
            self._is_fixed_width_mode = False
            # Find which preset radio is selected
            for button in self._delimiter_button_group.buttons():
                if button.isChecked() and hasattr(button, "property"):
                    delimiter = button.property("delimiter")
                    if delimiter:
                        self._selected_delimiter = delimiter
                        break

        # Update preview
        self._update_preview()

    def _on_custom_delimiter_changed(self, text: str):
        """Handle custom delimiter input change."""
        if self._custom_radio.isChecked():
            self._on_delimiter_changed()

    def _on_options_changed(self):
        """Handle options checkbox change."""
        self._update_preview()

    def _on_column_widths_changed(self, text: str):
        """Handle column widths input change."""
        if self._fixed_width_radio.isChecked():
            self._on_delimiter_changed()

    def _on_auto_detect_fixed_width(self):
        """Auto-detect column widths and populate input field."""
        try:
            widths, confidence = detect_fixed_width_columns(
                self._ours_line, self._theirs_line, self._base_line
            )

            if widths and confidence >= 0.5:
                # Populate the input field
                widths_str = ",".join(str(w) for w in widths)
                self._column_widths_input.setText(widths_str)

                # Update auto-detect label
                confidence_pct = int(confidence * 100)
                self._auto_detect_label.setText(
                    self.tr("Detected column widths: {widths} ({confidence}% confidence)").format(
                        widths=widths_str, confidence=confidence_pct
                    )
                )
            else:
                self._auto_detect_label.setText(
                    self.tr("Could not detect fixed-width columns (confidence too low)")
                )

        except Exception as e:
            self._auto_detect_label.setText(self.tr("Auto-detection failed: {}").format(e))

    def _update_preview(self):
        """Update preview editor with split results."""
        self._preview_editor.clear()

        if not self._selected_delimiter:
            self._preview_info_label.setText(
                self.tr("Please select a delimiter or Fixed-Width format")
            )
            return

        try:
            # Split the line with current settings
            if self._is_fixed_width_mode:
                # Fixed-Width mode
                if not self._column_widths:
                    self._preview_info_label.setText(self.tr("Please enter column widths"))
                    return

                from pygitmerge.core.word_splitter import split_fixed_width

                # For preview, we don't need padding directions
                words = split_fixed_width(
                    self._ours_line, column_widths=self._column_widths, trim_whitespace=True
                )
            else:
                # Delimiter mode
                words = split_line(
                    self._ours_line,
                    delimiter=self._selected_delimiter,
                    preserve_whitespace=self._preserve_ws_checkbox.isChecked(),
                    treat_consecutive_as_one=self._consecutive_checkbox.isChecked(),
                    quote_aware=self._quote_aware_checkbox.isChecked(),
                )

            # Update info label
            total_words = len(words)
            mode_text = self.tr("column(s)") if self._is_fixed_width_mode else self.tr("word(s)")
            self._preview_info_label.setText(
                self.tr("Line will be split into {count} {mode}:").format(
                    count=total_words, mode=mode_text
                )
            )

            # Build preview text
            lines = []
            max_preview = 10
            for i, word in enumerate(words[:max_preview], 1):
                # Escape special characters for display but don't truncate
                # (we have horizontal scrolling now)
                display_word = word.replace("\t", "\\t").replace("\n", "\\n")
                lines.append(f"{i:3}. {display_word}")

            # Show "more items" indicator
            if total_words > max_preview:
                remaining = total_words - max_preview
                lines.append(
                    self.tr("... and {count} more {mode}").format(count=remaining, mode=mode_text)
                )

            # Set text all at once
            self._preview_editor.setPlainText("\n".join(lines))

        except Exception as e:
            self._preview_info_label.setText(self.tr("Error: {}").format(e))
            self._preview_editor.setPlainText(self.tr("Failed to split: {}").format(e))

    def get_delimiter(self) -> str:
        """
        Get the selected delimiter.

        Returns:
            Selected delimiter string
        """
        return self._selected_delimiter

    def get_options(self) -> dict[str, bool]:
        """
        Get the selected options.

        Returns:
            Dictionary of option names to values
        """
        return {
            "preserve_whitespace": self._preserve_ws_checkbox.isChecked(),
            "treat_consecutive_as_one": self._consecutive_checkbox.isChecked(),
            "quote_aware": self._quote_aware_checkbox.isChecked(),
        }

    def get_delimiter_and_options(self) -> tuple[str, dict[str, bool]]:
        """
        Get both delimiter and options.

        Returns:
            Tuple of (delimiter, options_dict)
        """
        return self.get_delimiter(), self.get_options()
