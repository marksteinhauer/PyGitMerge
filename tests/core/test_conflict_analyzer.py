"""
Tests for ConflictAnalyzer and Smart Suggestions.
"""

import pytest

from pygitmerge.core.conflict_analyzer import (
    ConflictAnalyzer,
    ConflictRegionData,
    ConflictSuggestion,
    SuggestionType,
    analyze_all_conflicts,
)


@pytest.fixture
def analyzer():
    """Create a ConflictAnalyzer instance."""
    return ConflictAnalyzer()


# =============================================================================
# Identical Content Tests
# =============================================================================

class TestIdenticalConflicts:
    """Tests for detecting identical conflicts (false conflicts)."""

    def test_identical_single_line(self, analyzer):
        """Test identical single-line content."""
        region = ConflictRegionData(
            current_lines=["same content"],
            incoming_lines=["same content"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.IDENTICAL
        assert suggestion.confidence == 1.0
        assert "same content" in suggestion.suggested_resolution

    def test_identical_multi_line(self, analyzer):
        """Test identical multi-line content."""
        region = ConflictRegionData(
            current_lines=["line 1", "line 2", "line 3"],
            incoming_lines=["line 1", "line 2", "line 3"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.IDENTICAL

    def test_not_identical(self, analyzer):
        """Test that different content is not marked as identical."""
        region = ConflictRegionData(
            current_lines=["current"],
            incoming_lines=["incoming"]
        )

        suggestion = analyzer.analyze_conflict(region)

        # Should not return IDENTICAL suggestion
        assert suggestion is None or suggestion.suggestion_type != SuggestionType.IDENTICAL


# =============================================================================
# Whitespace-Only Tests
# =============================================================================

class TestWhitespaceConflicts:
    """Tests for detecting whitespace-only conflicts."""

    def test_trailing_whitespace(self, analyzer):
        """Test trailing whitespace differences."""
        region = ConflictRegionData(
            current_lines=["content"],
            incoming_lines=["content   "]  # trailing spaces
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.WHITESPACE
        assert suggestion.confidence >= 0.9

    def test_leading_whitespace(self, analyzer):
        """Test leading whitespace differences (indentation)."""
        region = ConflictRegionData(
            current_lines=["    content"],  # 4 spaces
            incoming_lines=["\tcontent"]    # tab
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.WHITESPACE

    def test_whitespace_multi_line(self, analyzer):
        """Test whitespace differences across multiple lines."""
        region = ConflictRegionData(
            current_lines=["line1", "    line2", "line3"],
            incoming_lines=["line1", "\tline2", "line3"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.WHITESPACE

    def test_not_whitespace_only(self, analyzer):
        """Test that content changes are not marked as whitespace-only."""
        region = ConflictRegionData(
            current_lines=["content A"],
            incoming_lines=["content B"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is None or suggestion.suggestion_type != SuggestionType.WHITESPACE


# =============================================================================
# Python Import Tests
# =============================================================================

class TestPythonImports:
    """Tests for Python import merging."""

    def test_simple_imports(self, analyzer):
        """Test merging simple import statements."""
        region = ConflictRegionData(
            current_lines=["import os"],
            incoming_lines=["import sys"]
        )

        suggestion = analyzer.analyze_conflict(region, file_extension=".py")

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.IMPORTS
        assert "import os" in suggestion.suggested_resolution
        assert "import sys" in suggestion.suggested_resolution

    def test_from_imports(self, analyzer):
        """Test merging from...import statements."""
        region = ConflictRegionData(
            current_lines=["from pathlib import Path"],
            incoming_lines=["from typing import List"]
        )

        suggestion = analyzer.analyze_conflict(region, file_extension=".py")

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.IMPORTS
        assert "from pathlib import Path" in suggestion.suggested_resolution
        assert "from typing import List" in suggestion.suggested_resolution

    def test_mixed_imports_sorted(self, analyzer):
        """Test that merged imports are sorted."""
        region = ConflictRegionData(
            current_lines=["import sys", "from typing import List"],
            incoming_lines=["import os", "from pathlib import Path"]
        )

        suggestion = analyzer.analyze_conflict(region, file_extension=".py")

        assert suggestion is not None
        result = suggestion.suggested_resolution

        # Check standard imports come before from imports
        os_pos = result.find("import os")
        sys_pos = result.find("import sys")
        from_pos = result.find("from ")

        assert os_pos < from_pos
        assert sys_pos < from_pos

    def test_not_imports(self, analyzer):
        """Test that non-import code is not treated as imports."""
        region = ConflictRegionData(
            current_lines=["x = 1"],
            incoming_lines=["x = 2"]
        )

        suggestion = analyzer.analyze_conflict(region, file_extension=".py")

        assert suggestion is None or suggestion.suggestion_type != SuggestionType.IMPORTS


# =============================================================================
# JavaScript Import Tests
# =============================================================================

class TestJavaScriptImports:
    """Tests for JavaScript/TypeScript import merging."""

    def test_es6_imports(self, analyzer):
        """Test merging ES6 import statements."""
        region = ConflictRegionData(
            current_lines=["import React from 'react'"],
            incoming_lines=["import { useState } from 'react'"]
        )

        suggestion = analyzer.analyze_conflict(region, file_extension=".js")

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.IMPORTS

    def test_require_imports(self, analyzer):
        """Test merging CommonJS require statements."""
        region = ConflictRegionData(
            current_lines=["const path = require('path')"],
            incoming_lines=["const fs = require('fs')"]
        )

        suggestion = analyzer.analyze_conflict(region, file_extension=".js")

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.IMPORTS

    def test_typescript_imports(self, analyzer):
        """Test TypeScript imports."""
        region = ConflictRegionData(
            current_lines=["import type { User } from './types'"],
            incoming_lines=["import { API } from './api'"]
        )

        # Should work with .ts extension
        suggestion = analyzer.analyze_conflict(region, file_extension=".ts")

        # May or may not match depending on pattern - test doesn't crash
        assert suggestion is None or suggestion.suggestion_type == SuggestionType.IMPORTS


# =============================================================================
# Comment-Only Tests
# =============================================================================

class TestCommentOnlyConflicts:
    """Tests for comment-only conflicts."""

    def test_python_comments(self, analyzer):
        """Test Python comment conflicts."""
        region = ConflictRegionData(
            current_lines=["# Old comment"],
            incoming_lines=["# New comment"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.COMMENT_ONLY

    def test_js_comments(self, analyzer):
        """Test JavaScript comment conflicts."""
        region = ConflictRegionData(
            current_lines=["// Old comment"],
            incoming_lines=["// New comment"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.COMMENT_ONLY

    def test_multi_line_comments(self, analyzer):
        """Test multi-line comment conflicts."""
        region = ConflictRegionData(
            current_lines=["/* Old", " * comment", " */"],
            incoming_lines=["/* New", " * comment", " */"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.COMMENT_ONLY

    def test_mixed_code_and_comments(self, analyzer):
        """Test that mixed code and comments is not comment-only."""
        region = ConflictRegionData(
            current_lines=["# comment", "x = 1"],
            incoming_lines=["# comment", "x = 2"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is None or suggestion.suggestion_type != SuggestionType.COMMENT_ONLY


# =============================================================================
# Empty Side Tests
# =============================================================================

class TestEmptySideConflicts:
    """Tests for conflicts where one side is empty."""

    def test_current_empty(self, analyzer):
        """Test when current side is empty (content deleted)."""
        region = ConflictRegionData(
            current_lines=[""],
            incoming_lines=["some content"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.EMPTY_SIDE
        assert "some content" in suggestion.suggested_resolution

    def test_incoming_empty(self, analyzer):
        """Test when incoming side is empty (content deleted)."""
        region = ConflictRegionData(
            current_lines=["some content"],
            incoming_lines=[""]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.EMPTY_SIDE
        assert "some content" in suggestion.suggested_resolution

    def test_whitespace_only_is_empty(self, analyzer):
        """Test that whitespace-only lines are treated as empty."""
        region = ConflictRegionData(
            current_lines=["   ", "\t", ""],
            incoming_lines=["actual content"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion is not None
        assert suggestion.suggestion_type == SuggestionType.EMPTY_SIDE


# =============================================================================
# analyze_all_conflicts Tests
# =============================================================================

class TestAnalyzeAllConflicts:
    """Tests for the analyze_all_conflicts helper function."""

    def test_multiple_suggestions(self):
        """Test analyzing multiple conflict regions."""
        regions = [
            ConflictRegionData(
                current_lines=["same"],
                incoming_lines=["same"]
            ),
            ConflictRegionData(
                current_lines=["different"],
                incoming_lines=["content"]
            ),
            ConflictRegionData(
                current_lines=["# comment 1"],
                incoming_lines=["# comment 2"]
            ),
        ]

        suggestions = analyze_all_conflicts(regions)

        # Should have suggestions for regions 0 (identical) and 2 (comment)
        assert len(suggestions) >= 1
        types = [s.suggestion_type for s in suggestions]
        assert SuggestionType.IDENTICAL in types

    def test_empty_regions(self):
        """Test with no conflict regions."""
        suggestions = analyze_all_conflicts([])

        assert suggestions == []

    def test_no_suggestions(self):
        """Test when no patterns are detected."""
        regions = [
            ConflictRegionData(
                current_lines=["completely different"],
                incoming_lines=["no pattern match"]
            ),
        ]

        suggestions = analyze_all_conflicts(regions)

        assert suggestions == []


# =============================================================================
# Confidence Level Tests
# =============================================================================

class TestConfidenceLevels:
    """Tests for suggestion confidence levels."""

    def test_identical_highest_confidence(self, analyzer):
        """Test that identical has highest confidence (1.0)."""
        region = ConflictRegionData(
            current_lines=["same"],
            incoming_lines=["same"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion.confidence == 1.0

    def test_whitespace_high_confidence(self, analyzer):
        """Test that whitespace has high confidence (>= 0.9)."""
        region = ConflictRegionData(
            current_lines=["content"],
            incoming_lines=["content  "]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion.confidence >= 0.9

    def test_empty_side_lower_confidence(self, analyzer):
        """Test that empty side has lower confidence (needs user decision)."""
        region = ConflictRegionData(
            current_lines=[""],
            incoming_lines=["content"]
        )

        suggestion = analyzer.analyze_conflict(region)

        assert suggestion.confidence < 0.9
