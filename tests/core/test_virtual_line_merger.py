"""
Tests for virtual_line_merger module.

Tests the VirtualLineMerger class that manages word-level merge operations.
"""

import pytest
from pathlib import Path
from pygitmerge.core.virtual_line_merger import (
    VirtualLineMerger,
    WordMergeStats,
)


class TestVirtualLineMergerBasic:
    """Basic tests for VirtualLineMerger class."""

    def test_create_merger(self):
        """Test creating a basic merger."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        assert len(merger.ours_words) == 3
        assert len(merger.theirs_words) == 3
        assert merger.ours_words == ["a", "b", "c"]
        assert merger.theirs_words == ["a", "c", "d"]

    def test_create_merger_with_base(self):
        """Test creating merger with base version."""
        merger = VirtualLineMerger(
            ours_line="a,b,c", base_line="a,b", theirs_line="a,c", delimiter=","
        )
        assert len(merger.base_words) == 2
        assert merger.base_words == ["a", "b"]

    def test_create_merger_without_base(self):
        """Test creating merger without base (2-way merge)."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        assert merger.base_line is None
        assert merger.base_words == []


class TestGetVirtualFiles:
    """Tests for get_virtual_files method."""

    def test_get_virtual_files_basic(self):
        """Test getting virtual file contents."""
        merger = VirtualLineMerger(
            ours_line="a,b,c", base_line="a,b", theirs_line="a,c,d", delimiter=","
        )
        ours, base, theirs = merger.get_virtual_files()

        assert ours == "a\nb\nc"
        assert base == "a\nb"
        assert theirs == "a\nc\nd"

    def test_get_virtual_files_without_base(self):
        """Test getting virtual files without base."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        ours, base, theirs = merger.get_virtual_files()

        assert ours == "a\nb\nc"
        assert base == ""
        assert theirs == "a\nc\nd"

    def test_get_virtual_files_single_word(self):
        """Test virtual files with single word."""
        merger = VirtualLineMerger(ours_line="hello", theirs_line="world", delimiter=",")
        ours, base, theirs = merger.get_virtual_files()

        assert ours == "hello"
        assert theirs == "world"

    def test_get_virtual_files_empty_line(self):
        """Test virtual files with empty line."""
        merger = VirtualLineMerger(ours_line="", theirs_line="", delimiter=",")
        ours, base, theirs = merger.get_virtual_files()

        assert ours == ""
        assert theirs == ""


class TestGetVirtualFileLabels:
    """Tests for get_virtual_file_labels method."""

    def test_get_labels(self):
        """Test getting virtual file labels."""
        merger = VirtualLineMerger(
            ours_line="a,b,c", base_line="a,b", theirs_line="a,c,d", delimiter=","
        )
        ours, base, theirs = merger.get_virtual_file_labels()

        assert "Ours" in ours
        assert "3 words" in ours
        assert "Base" in base
        assert "2 words" in base
        assert "Theirs" in theirs
        assert "3 words" in theirs

    def test_get_labels_without_base(self):
        """Test labels without base."""
        merger = VirtualLineMerger(ours_line="a,b", theirs_line="c,d", delimiter=",")
        ours, base, theirs = merger.get_virtual_file_labels()

        assert "2 words" in ours
        assert "Base" in base
        assert "2 words" in theirs


class TestJoin:
    """Tests for join method."""

    def test_join_basic(self):
        """Test joining words back to line."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        result = merger.join(["a", "c", "d"])
        assert result == "a,c,d"

    def test_join_with_override_delimiter(self):
        """Test joining with different delimiter."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        result = merger.join(["a", "c", "d"], delimiter=";")
        assert result == "a;c;d"

    def test_join_empty_list(self):
        """Test joining empty list."""
        merger = VirtualLineMerger(ours_line="a,b", theirs_line="c,d", delimiter=",")
        result = merger.join([])
        assert result == ""

    def test_join_single_word(self):
        """Test joining single word."""
        merger = VirtualLineMerger(ours_line="a", theirs_line="b", delimiter=",")
        result = merger.join(["merged"])
        assert result == "merged"

    def test_join_stores_result(self):
        """Test that join stores result for stats."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        merger.join(["a", "c", "d"])
        assert merger.result_words == ["a", "c", "d"]


class TestJoinFromContent:
    """Tests for join_from_content method."""

    def test_join_from_content_basic(self):
        """Test joining from multiline content."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        content = "a\nc\nd"
        result = merger.join_from_content(content)
        assert result == "a,c,d"

    def test_join_from_content_empty(self):
        """Test joining from empty content."""
        merger = VirtualLineMerger(ours_line="a,b", theirs_line="c,d", delimiter=",")
        result = merger.join_from_content("")
        assert result == ""

    def test_join_from_content_with_trailing_newline(self):
        """Test joining from content with trailing newline."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        content = "a\nc\nd\n"
        result = merger.join_from_content(content)
        assert result == "a,c,d"


class TestRoundTrip:
    """Tests for split-join round-trip operations."""

    def test_round_trip_comma(self):
        """Test round-trip with comma delimiter."""
        original = "a,b,c,d,e"
        merger = VirtualLineMerger(ours_line=original, theirs_line=original, delimiter=",")
        result = merger.join(merger.ours_words)
        assert result == original

    def test_round_trip_semicolon(self):
        """Test round-trip with semicolon."""
        original = "a;b;c;d"
        merger = VirtualLineMerger(ours_line=original, theirs_line=original, delimiter=";")
        result = merger.join(merger.ours_words)
        assert result == original

    def test_round_trip_paths(self):
        """Test round-trip with path-like strings."""
        original = "/usr/bin:/usr/local/bin:/opt/bin"
        merger = VirtualLineMerger(ours_line=original, theirs_line=original, delimiter=":")
        result = merger.join(merger.ours_words)
        assert result == original

    def test_round_trip_with_whitespace(self):
        """Test round-trip preserving whitespace."""
        original = "a, b, c, d"
        merger = VirtualLineMerger(
            ours_line=original, theirs_line=original, delimiter=",", preserve_whitespace=True
        )
        result = merger.join(merger.ours_words)
        assert result == original


class TestGetStats:
    """Tests for get_stats method."""

    def test_get_stats_basic(self):
        """Test getting merge statistics."""
        merger = VirtualLineMerger(
            ours_line="a,b,c", base_line="a,b", theirs_line="a,c,d", delimiter=","
        )
        stats = merger.get_stats()

        assert isinstance(stats, WordMergeStats)
        assert stats.ours_count == 3
        assert stats.base_count == 2
        assert stats.theirs_count == 3
        assert stats.result_count == 0  # Not yet merged

    def test_get_stats_after_merge(self):
        """Test stats after merge completion."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        merger.join(["a", "c", "d"])
        stats = merger.get_stats()

        assert stats.result_count == 3

    def test_get_stats_calculates_changes(self):
        """Test that stats calculates added/deleted/changed."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="a,c,d", delimiter=",")
        stats = merger.get_stats()

        # 'b' was deleted, 'd' was added
        assert stats.added_count >= 1
        assert stats.deleted_count >= 1


class TestGetPreview:
    """Tests for get_preview method."""

    def test_get_preview_basic(self):
        """Test getting preview of words."""
        merger = VirtualLineMerger(ours_line="a,b,c,d,e", theirs_line="f,g,h,i,j", delimiter=",")
        preview, has_more = merger.get_preview(max_items=3)

        assert len(preview) == 3
        assert preview == ["a", "b", "c"]
        assert has_more is True

    def test_get_preview_all_items(self):
        """Test preview with all items."""
        merger = VirtualLineMerger(ours_line="a,b,c", theirs_line="d,e,f", delimiter=",")
        preview, has_more = merger.get_preview(max_items=10)

        assert len(preview) == 3
        assert preview == ["a", "b", "c"]
        assert has_more is False

    def test_get_preview_exactly_max(self):
        """Test preview with exactly max items."""
        merger = VirtualLineMerger(ours_line="a,b,c,d,e", theirs_line="f,g,h,i,j", delimiter=",")
        preview, has_more = merger.get_preview(max_items=5)

        assert len(preview) == 5
        assert has_more is False


class TestEstimatePerformanceImpact:
    """Tests for estimate_performance_impact method."""

    def test_performance_ok_short_line(self):
        """Test performance estimate for short line."""
        merger = VirtualLineMerger(ours_line="a,b,c,d,e", theirs_line="f,g,h,i,j", delimiter=",")
        severity, message = merger.estimate_performance_impact()

        assert severity == "ok"
        assert "Ready" in message

    def test_performance_warning_many_words(self):
        """Test performance warning for many words."""
        words = [f"word{i}" for i in range(2000)]
        line = ",".join(words)
        merger = VirtualLineMerger(ours_line=line, theirs_line=line, delimiter=",")
        severity, message = merger.estimate_performance_impact()

        assert severity in ["warning", "critical"]

    def test_performance_warning_long_line(self):
        """Test performance warning for long line."""
        line = "a" * 60000 + ",b,c,d"
        merger = VirtualLineMerger(ours_line=line, theirs_line=line, delimiter=",")
        severity, message = merger.estimate_performance_impact()

        assert severity in ["warning", "critical"]
        assert "long" in message.lower() or "characters" in message.lower()

    def test_performance_critical_very_long(self):
        """Test critical performance for very long line."""
        line = "a" * 150000
        merger = VirtualLineMerger(ours_line=line, theirs_line=line, delimiter=",")
        severity, message = merger.estimate_performance_impact()

        assert severity == "critical"


class TestCreateWithAutoDetect:
    """Tests for create_with_auto_detect class method."""

    def test_auto_detect_comma(self):
        """Test auto-detection of comma delimiter."""
        merger = VirtualLineMerger.create_with_auto_detect(
            ours_line="a,b,c,d", theirs_line="a,c,d,e"
        )
        assert merger.delimiter == ","
        assert len(merger.ours_words) == 4

    def test_auto_detect_semicolon(self):
        """Test auto-detection of semicolon delimiter."""
        merger = VirtualLineMerger.create_with_auto_detect(
            ours_line="a;b;c;d", theirs_line="a;c;d;e"
        )
        assert merger.delimiter == ";"

    def test_auto_detect_with_file_path(self):
        """Test auto-detection with file path hint."""
        merger = VirtualLineMerger.create_with_auto_detect(
            ours_line="a,b,c", theirs_line="a,c,d", file_path=Path("data.csv")
        )
        assert merger.delimiter == ","
        assert merger.file_path == Path("data.csv")

    def test_auto_detect_with_base(self):
        """Test auto-detection with base version."""
        merger = VirtualLineMerger.create_with_auto_detect(
            ours_line="a,b,c", base_line="a,b", theirs_line="a,c,d"
        )
        assert merger.delimiter == ","
        assert len(merger.base_words) == 2


class TestOptions:
    """Tests for various splitter options."""

    def test_preserve_whitespace_true(self):
        """Test whitespace preservation."""
        merger = VirtualLineMerger(
            ours_line="a, b, c", theirs_line="a, c, d", delimiter=",", preserve_whitespace=True
        )
        assert merger.ours_words == ["a", " b", " c"]

    def test_preserve_whitespace_false(self):
        """Test whitespace stripping."""
        merger = VirtualLineMerger(
            ours_line="a, b, c", theirs_line="a, c, d", delimiter=",", preserve_whitespace=False
        )
        assert merger.ours_words == ["a", "b", "c"]

    def test_treat_consecutive_as_one(self):
        """Test consecutive delimiters treated as one."""
        merger = VirtualLineMerger(
            ours_line="a,,b,,,c", theirs_line="a,c,d", delimiter=",", treat_consecutive_as_one=True
        )
        assert merger.ours_words == ["a", "b", "c"]

    def test_quote_aware_splitting(self):
        """Test quote-aware splitting."""
        merger = VirtualLineMerger(
            ours_line='a,"b,c",d', theirs_line='a,"e,f",d', delimiter=",", quote_aware=True
        )
        assert len(merger.ours_words) == 3
        assert merger.ours_words[1] == '"b,c"'


class TestRealWorldExamples:
    """Tests with real-world example data."""

    def test_xml_process_list(self):
        """Test XML process property list."""
        ours_line = (
            "/Services/OMS/Impl/Belege/QueueListener.process,"
            "/Services/OMS/UnitTest/MockServer.process,"
            "/Services/OMS/Impl/Belege/Mapping/PrintAccountingCalculation.process"
        )
        theirs_line = (
            "/Services/OMS/Impl/Belege/QueueListener.process,"
            "/Services/OMS/Impl/Belege/Mapping/PrintAccountingCalculation.process,"
            "/Services/OMS/UnitTest/MockServer.process"
        )

        merger = VirtualLineMerger(
            ours_line=ours_line,
            theirs_line=theirs_line,
            delimiter=",",
            file_path=Path("config.xml"),
        )

        assert len(merger.ours_words) == 3
        assert len(merger.theirs_words) == 3

        # Round-trip
        result = merger.join(merger.ours_words)
        assert result == ours_line

    def test_path_environment_variable(self):
        """Test PATH environment variable."""
        ours_line = "/usr/bin:/usr/local/bin:/opt/bin"
        theirs_line = "/usr/bin:/usr/local/bin:/home/user/bin"

        merger = VirtualLineMerger(
            ours_line=ours_line, theirs_line=theirs_line, delimiter=":", file_path=Path(".bashrc")
        )

        assert len(merger.ours_words) == 3
        assert merger.ours_words[0] == "/usr/bin"

    def test_csv_data(self):
        """Test CSV data with quote-aware splitting."""
        ours_line = 'John,Doe,"123 Main St, Apt 4",Springfield'
        theirs_line = 'John,Smith,"456 Oak Ave",Springfield'

        merger = VirtualLineMerger(
            ours_line=ours_line,
            theirs_line=theirs_line,
            delimiter=",",
            quote_aware=True,
            file_path=Path("data.csv"),
        )

        assert len(merger.ours_words) == 4
        assert '"123 Main St, Apt 4"' in merger.ours_words

    def test_python_imports(self):
        """Test Python import list."""
        ours_line = "os, sys, json, pathlib"
        theirs_line = "os, sys, typing, pathlib"

        merger = VirtualLineMerger(
            ours_line=ours_line, theirs_line=theirs_line, delimiter=", ", file_path=Path("main.py")
        )

        assert len(merger.ours_words) == 4
        assert "json" in merger.ours_words
        assert "typing" in merger.theirs_words


class TestRepr:
    """Tests for __repr__ method."""

    def test_repr(self):
        """Test string representation."""
        merger = VirtualLineMerger(
            ours_line="a,b,c", base_line="a,b", theirs_line="a,c,d", delimiter=","
        )
        repr_str = repr(merger)

        assert "VirtualLineMerger" in repr_str
        assert "delimiter" in repr_str
        assert "," in repr_str
        assert "3 words" in repr_str or "ours=3" in repr_str
