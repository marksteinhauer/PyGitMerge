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
Conflict Analyzer for Smart Suggestions.

Analyzes conflict regions to detect trivial conflicts that can be auto-resolved
or suggested to the user.
"""

import re
from dataclasses import dataclass
from enum import Enum


class SuggestionType(Enum):
    """Types of conflict resolution suggestions."""

    IDENTICAL = "identical"  # Both sides are exactly the same
    WHITESPACE = "whitespace"  # Only whitespace differences
    IMPORTS = "imports"  # Python/JS import statements that can be merged
    COMMENT_ONLY = "comment_only"  # Only comments changed
    EMPTY_SIDE = "empty_side"  # One side is empty (deletion)


@dataclass
class ConflictSuggestion:
    """
    A suggestion for resolving a conflict.

    Attributes:
        conflict_index: Index of the conflict region this suggestion is for
        suggestion_type: Type of suggestion
        confidence: How confident we are (0.0-1.0)
        suggested_resolution: The suggested resolved content
        description: Human-readable description of the suggestion
    """

    conflict_index: int
    suggestion_type: SuggestionType
    confidence: float
    suggested_resolution: str
    description: str


@dataclass
class ConflictRegionData:
    """Minimal conflict region data for analysis."""

    current_lines: list[str]
    incoming_lines: list[str]


class ConflictAnalyzer:
    """
    Analyzes conflict regions to detect patterns that can be auto-resolved.

    Supported patterns:
    - Identical: Both sides have exactly the same content (false conflict)
    - Whitespace: Only whitespace differs (tabs vs spaces, trailing spaces)
    - Imports: Python/JS import statements that can be merged and sorted
    - Comment only: Only comments changed
    - Empty side: One side deleted the content entirely
    """

    # Python import patterns
    PYTHON_IMPORT_PATTERN = re.compile(r"^(import\s+\w|from\s+\S+\s+import\s+)")

    # JavaScript/TypeScript import patterns
    JS_IMPORT_PATTERN = re.compile(
        r'^(import\s+.*\s+from\s+|import\s+["\']|const\s+\w+\s*=\s*require\()'
    )

    # Comment patterns for various languages
    COMMENT_PATTERNS = [
        re.compile(r"^\s*#"),  # Python, Shell, YAML
        re.compile(r"^\s*//"),  # JavaScript, TypeScript, C, Java
        re.compile(r"^\s*/\*"),  # Multi-line comment start
        re.compile(r"^\s*\*"),  # Multi-line comment continuation
        re.compile(r"^\s*\*/"),  # Multi-line comment end
        re.compile(r"^\s*<!--"),  # HTML comment
        re.compile(r'^\s*"""'),  # Python docstring
        re.compile(r"^\s*'''"),  # Python docstring (single quotes)
    ]

    def analyze_conflict(
        self, region: ConflictRegionData, conflict_index: int = 0, file_extension: str = ""
    ) -> ConflictSuggestion | None:
        """
        Analyze a conflict region and return a suggestion if applicable.

        Args:
            region: The conflict region to analyze
            conflict_index: Index of this conflict (for reference)
            file_extension: File extension (e.g., ".py") for language-specific analysis

        Returns:
            A ConflictSuggestion if a pattern is detected, None otherwise
        """
        current = region.current_lines
        incoming = region.incoming_lines

        # Check patterns in order of confidence/specificity
        if self._is_identical(current, incoming):
            return ConflictSuggestion(
                conflict_index=conflict_index,
                suggestion_type=SuggestionType.IDENTICAL,
                confidence=1.0,
                suggested_resolution="\n".join(current),
                description="Both sides are identical - this is a false conflict",
            )

        if self._is_whitespace_only(current, incoming):
            # Prefer current (HEAD) version for whitespace conflicts
            return ConflictSuggestion(
                conflict_index=conflict_index,
                suggestion_type=SuggestionType.WHITESPACE,
                confidence=0.95,
                suggested_resolution="\n".join(current),
                description="Only whitespace differences - keeping current version",
            )

        # Check for import merging (Python and JavaScript)
        if file_extension in (".py", ".pyw", ".pyi"):
            if self._is_python_imports(current, incoming):
                merged = self._merge_python_imports(current, incoming)
                return ConflictSuggestion(
                    conflict_index=conflict_index,
                    suggestion_type=SuggestionType.IMPORTS,
                    confidence=0.9,
                    suggested_resolution=merged,
                    description="Python imports - merged and sorted",
                )

        if file_extension in (".js", ".jsx", ".ts", ".tsx", ".mjs"):
            if self._is_js_imports(current, incoming):
                merged = self._merge_js_imports(current, incoming)
                return ConflictSuggestion(
                    conflict_index=conflict_index,
                    suggestion_type=SuggestionType.IMPORTS,
                    confidence=0.85,
                    suggested_resolution=merged,
                    description="JavaScript/TypeScript imports - merged",
                )

        if self._is_comment_only(current, incoming):
            # Prefer incoming for comment-only changes (assume newer is better)
            return ConflictSuggestion(
                conflict_index=conflict_index,
                suggestion_type=SuggestionType.COMMENT_ONLY,
                confidence=0.8,
                suggested_resolution="\n".join(incoming),
                description="Only comments changed - keeping incoming version",
            )

        # Check for empty side (deletion conflict)
        if self._is_empty_side(current, incoming):
            # This needs user decision - lower confidence
            if not current or all(line.strip() == "" for line in current):
                return ConflictSuggestion(
                    conflict_index=conflict_index,
                    suggestion_type=SuggestionType.EMPTY_SIDE,
                    confidence=0.6,
                    suggested_resolution="\n".join(incoming),
                    description="Current side deleted this content - keeping incoming",
                )
            else:
                return ConflictSuggestion(
                    conflict_index=conflict_index,
                    suggestion_type=SuggestionType.EMPTY_SIDE,
                    confidence=0.6,
                    suggested_resolution="\n".join(current),
                    description="Incoming side deleted this content - keeping current",
                )

        return None

    def _is_identical(self, current: list[str], incoming: list[str]) -> bool:
        """Check if both sides have exactly the same content."""
        return current == incoming

    def _is_whitespace_only(self, current: list[str], incoming: list[str]) -> bool:
        """Check if the only differences are in whitespace."""
        if len(current) != len(incoming):
            return False

        for c, i in zip(current, incoming, strict=True):
            # Compare stripped versions
            if c.strip() != i.strip():
                return False

        # Make sure there's actually a difference (not identical)
        return current != incoming

    def _is_python_imports(self, current: list[str], incoming: list[str]) -> bool:
        """Check if all non-empty lines are Python import statements."""
        all_lines = [line for line in current + incoming if line.strip()]
        if not all_lines:
            return False

        return all(self.PYTHON_IMPORT_PATTERN.match(line.strip()) for line in all_lines)

    def _is_js_imports(self, current: list[str], incoming: list[str]) -> bool:
        """Check if all non-empty lines are JavaScript import statements."""
        all_lines = [line for line in current + incoming if line.strip()]
        if not all_lines:
            return False

        return all(self.JS_IMPORT_PATTERN.match(line.strip()) for line in all_lines)

    def _is_comment_only(self, current: list[str], incoming: list[str]) -> bool:
        """Check if all lines are comments."""
        all_lines = [line for line in current + incoming if line.strip()]
        if not all_lines:
            return False

        for line in all_lines:
            is_comment = any(pattern.match(line) for pattern in self.COMMENT_PATTERNS)
            if not is_comment:
                return False

        return True

    def _is_empty_side(self, current: list[str], incoming: list[str]) -> bool:
        """Check if one side is empty or whitespace-only."""
        current_empty = not current or all(line.strip() == "" for line in current)
        incoming_empty = not incoming or all(line.strip() == "" for line in incoming)

        # One must be empty, but not both
        return current_empty != incoming_empty

    def _merge_python_imports(self, current: list[str], incoming: list[str]) -> str:
        """
        Merge Python import statements.

        Groups imports into:
        1. Standard library imports (import x)
        2. From imports (from x import y)

        Then sorts each group alphabetically.
        """
        imports = set()
        from_imports = set()

        for line in current + incoming:
            line = line.strip()
            if not line:
                continue
            if line.startswith("from "):
                from_imports.add(line)
            else:
                imports.add(line)

        result_lines = []

        # Standard imports first
        if imports:
            result_lines.extend(sorted(imports))

        # Then from imports
        if from_imports:
            if result_lines:
                result_lines.append("")  # Blank line between groups
            result_lines.extend(sorted(from_imports))

        return "\n".join(result_lines)

    def _merge_js_imports(self, current: list[str], incoming: list[str]) -> str:
        """
        Merge JavaScript/TypeScript import statements.

        Combines unique imports, preserving order with incoming taking precedence
        for duplicates.
        """
        seen = set()
        result = []

        # Process incoming first (newer)
        for line in incoming:
            line_stripped = line.strip()
            if line_stripped and line_stripped not in seen:
                seen.add(line_stripped)
                result.append(line)

        # Then current (older)
        for line in current:
            line_stripped = line.strip()
            if line_stripped and line_stripped not in seen:
                seen.add(line_stripped)
                result.append(line)

        return "\n".join(result)


def analyze_all_conflicts(
    regions: list[ConflictRegionData], file_extension: str = ""
) -> list[ConflictSuggestion]:
    """
    Analyze all conflict regions in a file.

    Args:
        regions: List of conflict regions to analyze
        file_extension: File extension for language-specific analysis

    Returns:
        List of suggestions (may be empty if no patterns detected)
    """
    analyzer = ConflictAnalyzer()
    suggestions = []

    for i, region in enumerate(regions):
        suggestion = analyzer.analyze_conflict(region, i, file_extension)
        if suggestion:
            suggestions.append(suggestion)

    return suggestions
