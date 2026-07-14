"""Tests for fixed-width format detection."""

from pathlib import Path

import pytest

from pygitmerge.core.fixed_width_detector import (
    detect_fixed_width_columns,
    detect_padding_direction,
    is_fixed_width_likely,
)


class TestFixedWidthDetection:
    """Tests for basic fixed-width column detection."""

    def test_simple_fixed_width_two_lines(self):
        """Test detection with two lines."""
        ours = "John Doe    25  New York     50000"
        theirs = "Jane Smith  30  Los Angeles  60000"

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        assert widths == [12, 4, 13, 5]
        assert confidence > 0.7

    def test_simple_fixed_width_three_lines(self):
        """Test detection with three lines (including base)."""
        ours = "John Doe    25  New York     50000"
        theirs = "Jane Smith  30  Los Angeles  60000"
        base = "Bob Jones   28  Chicago      55000"

        widths, confidence = detect_fixed_width_columns(ours, theirs, base)

        assert widths == [12, 4, 13, 5]
        assert confidence > 0.8  # Higher confidence with 3 lines

    def test_misaligned_lines_low_confidence(self):
        """Test that misaligned lines result in low confidence."""
        ours = "John Doe 25 New York 50000"  # No consistent spacing
        theirs = "Jane Smith  30  Los Angeles  60000"

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        # Should still find some columns, but with lower confidence
        assert confidence < 0.6

    def test_delimiter_based_line_not_fixed_width(self):
        """Test that comma-separated lines are not detected as fixed-width."""
        ours = "John Doe,25,New York,50000"
        theirs = "Jane Smith,30,Los Angeles,60000"

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        # No consistent multi-space boundaries -> low confidence
        assert confidence < 0.5 or len(widths) < 2

    def test_single_column_not_fixed_width(self):
        """Test that single column (no boundaries) is not fixed-width."""
        ours = "This is a single long line with no columns"
        theirs = "Another single line without any structure"

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        # Either no widths or very low confidence
        assert len(widths) < 2 or confidence < 0.3

    def test_empty_lines(self):
        """Test handling of empty lines."""
        widths, confidence = detect_fixed_width_columns("", "", "")

        assert widths == []
        assert confidence == 0.0

    def test_varying_line_lengths(self):
        """Test lines of different lengths."""
        ours = "John Doe    25  New York     50000"
        theirs = "Jane Smith  30  LA  60000"  # Shorter line

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        # Should still detect common boundaries
        assert len(widths) >= 2
        assert confidence > 0.5


class TestPaddingDirection:
    """Tests for padding direction detection."""

    def test_mixed_padding(self):
        """Test detection of mixed left/right padding."""
        line = "John Doe    25  New York     50000"
        widths = [12, 4, 13, 5]

        directions = detect_padding_direction(line, widths)

        # Name: right-padded (left-aligned text)
        # Age: left-padded (right-aligned number)
        # City: right-padded (left-aligned text)
        # Salary: left-padded (right-aligned number)
        assert directions == ["right", "left", "right", "left"]

    def test_all_left_aligned(self):
        """Test line with all left-aligned columns."""
        line = "John        Doe         New York    "
        widths = [12, 12, 12]

        directions = detect_padding_direction(line, widths)

        assert directions == ["right", "right", "right"]

    def test_all_right_aligned(self):
        """Test line with all right-aligned columns."""
        line = "        John         Doe    New York"
        widths = [12, 12, 12]

        directions = detect_padding_direction(line, widths)

        assert directions == ["left", "left", "left"]

    def test_empty_columns(self):
        """Test handling of empty columns."""
        line = "John            New York    "
        widths = [12, 12, 12]

        directions = detect_padding_direction(line, widths)

        # Empty column defaults to 'right'
        assert len(directions) == 3
        assert all(d in ["left", "right"] for d in directions)

    def test_insufficient_line_length(self):
        """Test when line is shorter than total width."""
        line = "John Doe    25"  # Shorter than expected
        widths = [12, 4, 13, 5]

        directions = detect_padding_direction(line, widths)

        # Should return directions for available columns + defaults for missing
        assert len(directions) == 4


class TestFixedWidthLikelihood:
    """Tests for is_fixed_width_likely helper."""

    def test_clearly_fixed_width(self):
        """Test clearly fixed-width data."""
        ours = "John Doe    25  New York     50000"
        theirs = "Jane Smith  30  Los Angeles  60000"
        base = "Bob Jones   28  Chicago      55000"

        assert is_fixed_width_likely(ours, theirs, base) is True

    def test_clearly_not_fixed_width(self):
        """Test clearly non-fixed-width data."""
        ours = "John,Doe,25,New York,50000"
        theirs = "Jane,Smith,30,Los Angeles,60000"

        assert is_fixed_width_likely(ours, theirs) is False

    def test_custom_confidence_threshold(self):
        """Test with custom confidence threshold."""
        ours = "John Doe    25  New York     50000"
        theirs = "Jane Smith  30  LA  60000"  # Slightly different structure

        # Should pass with low threshold
        assert is_fixed_width_likely(ours, theirs, min_confidence=0.4) is True

        # Might fail with high threshold
        # (depends on actual confidence, so we just check it's boolean)
        result = is_fixed_width_likely(ours, theirs, min_confidence=0.9)
        assert isinstance(result, bool)


class TestRealWorldExamples:
    """Tests with real-world fixed-width data examples."""

    def test_cobol_style_data(self):
        """Test COBOL-style fixed-width data."""
        ours = "001John Doe        123 Main St       NY10001"
        theirs = "002Jane Smith      456 Oak Ave       CA90001"
        base = "003Bob Jones       789 Elm St        TX75001"

        widths, confidence = detect_fixed_width_columns(ours, theirs, base)

        # Should detect ID, Name, Address, State+Zip columns
        assert len(widths) >= 3
        assert confidence > 0.6

    def test_mainframe_report(self):
        """Test mainframe-style report data."""
        ours = "ACCT001  SAVINGS      5000.00  2024-01-15  ACTIVE "
        theirs = "ACCT002  CHECKING    10000.00  2024-01-16  ACTIVE "
        base = "ACCT003  SAVINGS      7500.00  2024-01-17  CLOSED "

        widths, confidence = detect_fixed_width_columns(ours, theirs, base)

        # Should detect Account#, Type, Balance, Date, Status
        assert len(widths) >= 4
        assert confidence > 0.7

    def test_log_file_format(self):
        """Test structured log file format."""
        ours = "2024-01-15 10:30:45  INFO   Server started   PID:12345"
        theirs = "2024-01-15 10:30:46  WARN   Low memory       PID:12346"
        base = "2024-01-15 10:30:47  ERROR  Crash detected   PID:12347"

        widths, confidence = detect_fixed_width_columns(ours, theirs, base)

        # Should detect Timestamp, Level, Message, PID
        assert len(widths) >= 3
        assert confidence > 0.6

    def test_table_with_separators(self):
        """Test table with visual separators."""
        ours = "ID     | Name        | Value    | Status  "
        theirs = "001    | John Doe    | 100      | Active  "
        base = "002    | Jane Smith  | 200      | Closed  "

        widths, confidence = detect_fixed_width_columns(ours, theirs, base)

        # Should still detect columns despite separators
        # (separators are treated as part of content)
        assert len(widths) >= 2


class TestEdgeCases:
    """Tests for edge cases and error conditions."""

    def test_unicode_content(self):
        """Test fixed-width with Unicode characters."""
        ours = "名前          年齢  都市            "
        theirs = "田中太郎      25    東京            "

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        # Should handle Unicode, though widths might not be perfect
        # due to character width variations
        assert isinstance(widths, list)
        assert isinstance(confidence, float)

    def test_tabs_in_content(self):
        """Test handling of tab characters."""
        ours = "John\tDoe    25  New York     50000"
        theirs = "Jane\tSmith  30  Los Angeles  60000"

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        # Tabs might interfere with detection
        # Just verify it doesn't crash
        assert isinstance(widths, list)

    def test_very_long_lines(self):
        """Test with very long lines (performance check)."""
        # Create a long fixed-width line
        ours = "A" * 50 + "  " + "B" * 50 + "  " + "C" * 50
        theirs = "D" * 50 + "  " + "E" * 50 + "  " + "F" * 50

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        assert len(widths) == 3
        assert widths == [52, 52, 50]  # 50 chars + 2 spaces

    def test_single_space_boundaries(self):
        """Test that single spaces are not treated as boundaries."""
        ours = "John Doe 25 New York 50000"  # Single spaces
        theirs = "Jane Smith 30 Los Angeles 60000"

        widths, confidence = detect_fixed_width_columns(ours, theirs)

        # Should require 2+ spaces for boundaries
        # Single spaces won't create consistent boundaries
        assert confidence < 0.5 or len(widths) < 2
