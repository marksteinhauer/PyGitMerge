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
Delimiter Detector - Auto-detect delimiters in lines for word-level merge.

This module provides functionality to automatically detect the most likely
delimiter in a line based on frequency, context, and file type hints.
"""

from pathlib import Path

# File type based delimiter suggestions
FILE_TYPE_DELIMITERS: dict[str, str] = {
    ".xml": ",",  # XML attribute lists
    ".csv": ",",  # CSV files
    ".tsv": "\t",  # TSV files
    ".json": ",",  # JSON arrays in one line
    ".properties": ",",  # Java properties
    ".conf": " ",  # Config files
    ".ini": ",",  # INI files
    ".sh": ":",  # Shell PATH-like strings
    ".bash": ":",  # Bash PATH
    ".zsh": ":",  # Zsh PATH
    ".bat": ";",  # Windows PATH
    ".cmd": ";",  # Windows CMD
    ".ps1": ";",  # PowerShell PATH
    ".py": ",",  # Python imports
    ".java": ",",  # Java imports
    ".js": ",",  # JavaScript
    ".ts": ",",  # TypeScript
    ".jsx": ",",  # React JSX
    ".tsx": ",",  # React TSX
}

# File name based delimiter suggestions (for files without extension)
FILE_NAME_DELIMITERS: dict[str, str] = {
    ".bashrc": ":",  # Bash config
    ".bash_profile": ":",  # Bash profile
    ".bash_login": ":",  # Bash login
    ".profile": ":",  # Shell profile
    ".zshrc": ":",  # Zsh config
    ".zprofile": ":",  # Zsh profile
    ".zshenv": ":",  # Zsh environment
}

# Common delimiters in order of priority
COMMON_DELIMITERS = [",", ";", "/", "|", ":", "\t", " ", ".", "\\", "-", "_"]


class DelimiterDetector:
    """
    Detects most likely delimiter in a line.

    Uses multiple heuristics:
    - Frequency-based detection (most common character)
    - Context-aware detection (ignores delimiters in quotes)
    - File-type based suggestions
    - Pattern recognition (e.g., PATH-like strings)

    Example:
        >>> detector = DelimiterDetector()
        >>> delimiter, confidence = detector.detect('a,b,c,d,e')
        >>> print(f"{delimiter} (confidence: {confidence:.2f})")
        , (confidence: 0.95)
    """

    def __init__(self, file_path: Path | None = None, prefer_common: bool = True):
        """
        Initialize delimiter detector.

        Args:
            file_path: Optional file path for file-type hints
            prefer_common: If True, prefer common delimiters over uncommon ones
        """
        self.file_path = file_path
        self.prefer_common = prefer_common

    def detect(self, line: str, respect_quotes: bool = True) -> tuple[str, float]:
        """
        Detect most likely delimiter in line.

        Args:
            line: Line to analyze
            respect_quotes: If True, ignore delimiters inside quotes

        Returns:
            Tuple of (delimiter, confidence_score)
            Confidence is 0.0-1.0, where 1.0 is very confident

        Example:
            >>> detector = DelimiterDetector()
            >>> delimiter, confidence = detector.detect('a,b,c')
            >>> print(delimiter)
            ,
        """
        if not line or len(line) < 2:
            return " ", 0.0

        # Get file type suggestion if available
        file_type_suggestion = self._get_file_type_suggestion()

        # Count delimiter frequencies
        frequencies = self._count_delimiters(line, respect_quotes)

        if not frequencies:
            # No delimiters found, use file type suggestion or default
            return file_type_suggestion or " ", 0.3

        # Find best delimiter based on frequency and other factors
        best_delimiter = self._select_best_delimiter(frequencies, line, file_type_suggestion)

        # Calculate confidence score
        confidence = self._calculate_confidence(
            best_delimiter, frequencies, line, file_type_suggestion
        )

        return best_delimiter, confidence

    def get_suggestion_for_file_type(self) -> str | None:
        """
        Get delimiter suggestion based on file type.

        Returns:
            Suggested delimiter or None if no suggestion available
        """
        return self._get_file_type_suggestion()

    def _get_file_type_suggestion(self) -> str | None:
        """Get delimiter suggestion based on file extension or name."""
        if not self.file_path:
            return None

        # First try file name (for files like .bashrc without extension)
        file_name = self.file_path.name
        if file_name in FILE_NAME_DELIMITERS:
            return FILE_NAME_DELIMITERS[file_name]

        # Then try extension
        ext = self.file_path.suffix.lower()
        return FILE_TYPE_DELIMITERS.get(ext)

    def _count_delimiters(self, line: str, respect_quotes: bool) -> dict[str, int]:
        """
        Count frequency of potential delimiters in line.

        Args:
            line: Line to analyze
            respect_quotes: If True, skip delimiters inside quotes

        Returns:
            Dictionary mapping delimiter to count
        """
        frequencies: dict[str, int] = {}

        if respect_quotes:
            # Parse line and skip quoted sections
            line_without_quotes = self._remove_quoted_sections(line)
        else:
            line_without_quotes = line

        # Count each common delimiter
        for delimiter in COMMON_DELIMITERS:
            count = line_without_quotes.count(delimiter)
            if count > 0:
                frequencies[delimiter] = count

        return frequencies

    def _remove_quoted_sections(self, line: str) -> str:
        """
        Remove quoted sections from line to avoid counting delimiters inside quotes.

        Supports:
        - Double quotes: "..."
        - Single quotes: '...'

        Args:
            line: Original line

        Returns:
            Line with ONLY the content inside quotes REMOVED.
            Quote characters and delimiters outside quotes are preserved.

        Example:
            'a,"b,c",d' → 'a,"",d'  (comma outside quotes preserved, content inside removed)
            NOT → '__________'  (everything replaced - WRONG!)
        """
        result = []
        in_double_quote = False
        in_single_quote = False
        i = 0

        while i < len(line):
            char = line[i]

            # Handle escape sequences
            if i < len(line) - 1 and char == "\\":
                # Keep the backslash and next char if outside quotes
                if not in_double_quote and not in_single_quote:
                    result.append(char)
                    result.append(line[i + 1])
                # Inside quotes: skip escaped sequence (don't append anything)
                i += 2
                continue

            # Toggle quote states
            if char == '"' and not in_single_quote:
                in_double_quote = not in_double_quote
                result.append(char)  # KEEP the quote character itself
            elif char == "'" and not in_double_quote:
                in_single_quote = not in_single_quote
                result.append(char)  # KEEP the quote character itself
            elif in_double_quote or in_single_quote:
                # Inside quotes: skip content (don't append anything)
                pass
            else:
                # Content OUTSIDE quotes: preserve as-is
                result.append(char)

            i += 1

        return "".join(result)

    def _analyze_segment_homogeneity(self, line: str, delimiter: str) -> float:
        """
        Analyze how homogeneous (similar) the segments are after splitting.

        Good top-level delimiters create segments of similar length and structure.
        Nested delimiters create segments with wildly different characteristics.

        Args:
            line: Line to analyze
            delimiter: Delimiter to test

        Returns:
            Homogeneity score 0.0-2.0 (multiplier for delimiter score)
            - 1.0 = neutral
            - > 1.0 = segments are homogeneous (boost this delimiter)
            - < 1.0 = segments are heterogeneous (penalize this delimiter)
        """
        try:
            segments = line.split(delimiter)
        except Exception:
            return 1.0  # Neutral if split fails

        if len(segments) < 2:
            return 1.0  # Need at least 2 segments to compare

        # Calculate segment lengths
        lengths = [len(s) for s in segments if s]  # Ignore empty segments

        if not lengths or len(lengths) < 2:
            return 1.0

        # Calculate variance in segment lengths
        mean_length = sum(lengths) / len(lengths)
        variance = sum((x - mean_length) ** 2 for x in lengths) / len(lengths)
        std_dev = variance**0.5

        # Low variance = homogeneous segments = good top-level delimiter
        # High variance = heterogeneous segments = likely nested delimiter

        if mean_length == 0:
            return 1.0

        # Coefficient of variation (normalized standard deviation)
        cv = std_dev / mean_length

        # Convert to score:
        # - cv < 0.3 (low variance) → score ~1.5-2.0 (boost)
        # - cv > 1.0 (high variance) → score ~0.5 (penalize)
        if cv < 0.3:
            score = 1.5 + (0.3 - cv)  # 1.5 to 1.8
        elif cv > 1.0:
            score = 1.0 / (1.0 + cv * 0.5)  # ~0.67 to 0.5
        else:
            score = 1.2 - cv * 0.3  # 1.2 to ~0.9

        return max(0.3, min(2.0, score))

    def _detect_nested_delimiter_penalty(
        self, line: str, delimiter: str, all_frequencies: dict[str, int]
    ) -> float:
        """
        Detect if this delimiter is likely nested within a higher-level structure.

        A delimiter is nested if:
        1. Splitting by it creates segments that ALL contain another delimiter
        2. That other delimiter appears consistently within segments

        Args:
            line: Line to analyze
            delimiter: Delimiter candidate to test
            all_frequencies: Frequency of all delimiters in line

        Returns:
            Penalty 0.0-0.9 (penalty to apply to score)
            - 0.0 = no penalty (likely top-level delimiter)
            - 0.9 = high penalty (likely nested delimiter)
        """
        try:
            segments = [s for s in line.split(delimiter) if s]  # Non-empty segments
        except Exception:
            return 0.0

        if len(segments) < 2:
            return 0.0  # Need segments to analyze

        current_count = all_frequencies.get(delimiter, 0)

        # Check each other delimiter to see if it appears in ALL segments
        for other_delimiter, other_count in all_frequencies.items():
            if other_delimiter == delimiter:
                continue  # Skip self

            # Count how many segments contain this other delimiter
            segments_with_other = sum(1 for seg in segments if other_delimiter in seg)

            # If most/all segments contain the other delimiter, this might be nested
            coverage_ratio = segments_with_other / len(segments)

            if coverage_ratio > 0.8:  # 80%+ of segments contain other delimiter
                # Check if the other delimiter appears MULTIPLE times per segment
                avg_count_per_segment = other_count / len(segments)

                if avg_count_per_segment >= 2.0:
                    # Strong signal: this delimiter splits segments that internally
                    # contain multiple instances of another delimiter
                    # Example: "/" splits paths, but each path has multiple "/"

                    # Calculate penalty based on how much more frequent the other is
                    frequency_ratio = other_count / max(1, current_count)

                    if frequency_ratio > 3.0:
                        # Other delimiter is 3x+ more frequent AND appears in all segments
                        # Strong evidence that current delimiter is top-level
                        # and other delimiter is nested
                        return 0.0  # No penalty - we're likely the top-level

                    elif frequency_ratio < 0.5:
                        # Current delimiter is 2x+ more frequent but appears in nested pattern
                        # We're likely the nested one
                        return 0.7  # High penalty

            # NEW: Check the REVERSE - is THIS delimiter nested within OTHER delimiter's segments?
            try:
                other_segments = [s for s in line.split(other_delimiter) if s]
            except Exception:
                continue

            if len(other_segments) >= 2:
                # Count how many of OTHER delimiter's segments contain THIS delimiter
                segments_with_current = sum(1 for seg in other_segments if delimiter in seg)
                reverse_coverage = segments_with_current / len(other_segments)

                if reverse_coverage > 0.8:  # THIS delimiter appears in 80%+ of OTHER's segments
                    # Check if THIS delimiter appears MULTIPLE times per OTHER's segment
                    avg_current_per_other_segment = current_count / len(other_segments)

                    if avg_current_per_other_segment >= 2.0:
                        # THIS delimiter appears frequently WITHIN the segments created by OTHER
                        # Strong signal that THIS delimiter is nested

                        # Calculate frequency ratio (how much more frequent are we?)
                        reverse_frequency_ratio = current_count / max(1, other_count)

                        if reverse_frequency_ratio > 3.0:
                            # We're 3x+ more frequent AND appear in all of OTHER's segments
                            # Strong evidence that WE are nested within OTHER's structure
                            return 0.8  # High penalty - we're nested!

        return 0.0  # No clear nested pattern detected

    def _select_best_delimiter(
        self, frequencies: dict[str, int], line: str, file_type_suggestion: str | None
    ) -> str:
        """
        Select best delimiter based on frequencies and other factors.

        Args:
            frequencies: Delimiter frequencies
            line: Original line
            file_type_suggestion: Suggested delimiter from file type

        Returns:
            Best delimiter
        """
        if not frequencies:
            return file_type_suggestion or " "

        # NEW: Pattern-based hierarchical delimiter selection
        # Analyze each delimiter candidate for hierarchical structure
        delimiter_scores: dict[str, float] = {}

        for delimiter, count in frequencies.items():
            # Base score from frequency (but use log to reduce dominance)
            # This prevents high-frequency nested delimiters from winning purely on count
            import math

            base_score = math.log1p(count)  # log(1 + count) to smooth frequency impact

            # Analyze segment homogeneity (are segments similar after split?)
            homogeneity_score = self._analyze_segment_homogeneity(line, delimiter)

            # Detect if this delimiter creates segments with nested delimiters
            nested_penalty = self._detect_nested_delimiter_penalty(line, delimiter, frequencies)

            # Combined score with exponential homogeneity boost
            # High homogeneity (>1.5) gets exponential advantage
            if homogeneity_score > 1.5:
                homogeneity_factor = homogeneity_score**2  # Square it for boost
            else:
                homogeneity_factor = homogeneity_score

            total_score = base_score * homogeneity_factor * (1.0 - nested_penalty)
            delimiter_scores[delimiter] = total_score

        # Prefer file type suggestion if it exists and has a competitive score
        if file_type_suggestion and file_type_suggestion in delimiter_scores:
            suggestion_score = delimiter_scores[file_type_suggestion]
            max_score = max(delimiter_scores.values())

            # Use suggestion if its score is within 20% of the best score
            # This gives a tiebreaker advantage to file-type hints
            # Especially important when space has high score but isn't the logical delimiter
            if suggestion_score >= max_score * 0.80:
                return file_type_suggestion

        # Find delimiter with highest combined score
        if delimiter_scores:
            best_delimiter = max(delimiter_scores.items(), key=lambda x: x[1])[0]
        else:
            # Fallback to frequency-based
            best_delimiter = max(frequencies.items(), key=lambda x: x[1])[0]

        # Special handling: Prefer non-space delimiters if space is most common
        # but other delimiters also exist with reasonable scores
        if best_delimiter == " " and len(delimiter_scores) > 1:
            space_score = delimiter_scores.get(" ", 0)
            other_scores = {k: v for k, v in delimiter_scores.items() if k != " "}

            if other_scores:
                # If file_type_suggestion exists and has reasonable score, prefer it
                if file_type_suggestion and file_type_suggestion in other_scores:
                    suggestion_score = other_scores[file_type_suggestion]
                    # Prefer file suggestion if it's within 60% of space score
                    # Space is often high due to formatting, not semantic separation
                    if suggestion_score >= space_score * 0.60:
                        return file_type_suggestion

                # Otherwise, prefer best non-space delimiter if it's competitive
                max_other_score = max(other_scores.values())
                # If other delimiter's score is within 70% of space, prefer it
                if max_other_score >= space_score * 0.70:
                    best_delimiter = max(other_scores.items(), key=lambda x: x[1])[0]

        return best_delimiter

    def _calculate_confidence(
        self,
        delimiter: str,
        frequencies: dict[str, int],
        line: str,
        file_type_suggestion: str | None,
    ) -> float:
        """
        Calculate confidence score for detected delimiter.

        Factors:
        - Frequency ratio (higher = better)
        - Absolute frequency (too few = lower confidence)
        - File type match
        - Pattern consistency
        - Segment homogeneity
        - Line characteristics

        Args:
            delimiter: Detected delimiter
            frequencies: All delimiter frequencies
            line: Original line
            file_type_suggestion: Suggested delimiter from file type

        Returns:
            Confidence score 0.0-1.0
        """
        if not frequencies:
            return 0.3

        delimiter_count = frequencies.get(delimiter, 0)
        total_delimiters = sum(frequencies.values())

        # Base confidence: ratio of this delimiter to all delimiters
        frequency_ratio = delimiter_count / total_delimiters if total_delimiters > 0 else 0
        confidence = frequency_ratio * 0.7  # Start at 70% max from ratio alone

        # Check nested penalty EARLY to inform count penalty decision
        nested_penalty = self._detect_nested_delimiter_penalty(line, delimiter, frequencies)
        is_top_level = nested_penalty < 0.1  # This delimiter is NOT nested

        # IMPORTANT: Penalize low absolute frequency (too few delimiters = uncertainty)
        # BUT be more lenient if this is clearly a top-level delimiter
        if delimiter_count == 1:
            confidence *= 0.5 if is_top_level else 0.4  # Less penalty if top-level
        elif delimiter_count == 2:
            confidence *= 0.8 if is_top_level else 0.6  # Much less penalty if top-level
        elif delimiter_count >= 5:
            confidence = min(1.0, confidence + 0.1)  # Boost for decent frequency
        elif delimiter_count >= 10:
            confidence = min(1.0, confidence + 0.15)  # Higher boost for many

        # Boost confidence if matches file type suggestion
        if file_type_suggestion and delimiter == file_type_suggestion:
            confidence = min(1.0, confidence + 0.25)  # Stronger boost for file type match

        # Reduce confidence if delimiter is space and line has mixed content
        if delimiter == " " and len(frequencies) > 2:
            confidence *= 0.8

        # Boost confidence if pattern is consistent
        # (e.g., delimiter appears at regular intervals)
        if self._has_consistent_pattern(line, delimiter):
            confidence = min(1.0, confidence + 0.12)

        # NEW: Boost confidence based on segment homogeneity
        homogeneity_score = self._analyze_segment_homogeneity(line, delimiter)
        if homogeneity_score > 1.3:  # High homogeneity
            confidence = min(1.0, confidence + 0.15)

        # NEW: Boost confidence if this delimiter is NOT nested (nested_penalty is low)
        # A delimiter with low nested penalty is more likely to be the correct top-level delimiter
        # Note: nested_penalty was already calculated earlier for count penalty adjustment
        if is_top_level:  # Not nested
            # Extra boost for top-level delimiters with low count
            # (compensates for harsh count penalty)
            if delimiter_count <= 2:
                confidence = min(1.0, confidence + 0.35)  # Extra strong boost
            else:
                confidence = min(1.0, confidence + 0.25)  # Standard boost
        elif nested_penalty > 0.5:  # Heavily nested
            confidence *= 0.4  # Significant penalty

        return round(confidence, 2)

    def _has_consistent_pattern(self, line: str, delimiter: str) -> bool:
        """
        Check if delimiter appears in a consistent pattern.

        A consistent pattern means the delimiter appears at relatively
        regular intervals (variance is low).

        Args:
            line: Line to check
            delimiter: Delimiter to check

        Returns:
            True if pattern is consistent
        """
        # Find all positions of delimiter
        positions = [i for i, char in enumerate(line) if char == delimiter]

        if len(positions) < 3:
            return False  # Need at least 3 occurrences to check pattern

        # Calculate intervals between delimiters
        intervals = [positions[i + 1] - positions[i] for i in range(len(positions) - 1)]

        if not intervals:
            return False

        # Calculate variance
        mean_interval = sum(intervals) / len(intervals)
        variance = sum((x - mean_interval) ** 2 for x in intervals) / len(intervals)
        std_dev = variance**0.5

        # Pattern is consistent if std deviation is less than 50% of mean
        return std_dev < mean_interval * 0.5


def detect_delimiter(line: str, file_path: Path | None = None, respect_quotes: bool = True) -> str:
    """
    Convenience function to detect delimiter in a line.

    Args:
        line: Line to analyze
        file_path: Optional file path for file-type hints
        respect_quotes: If True, ignore delimiters inside quotes

    Returns:
        Detected delimiter

    Example:
        >>> detect_delimiter('a,b,c,d')
        ','
        >>> detect_delimiter('/usr/bin:/usr/local/bin:/opt/bin')
        ':'
    """
    detector = DelimiterDetector(file_path=file_path)
    delimiter, _ = detector.detect(line, respect_quotes=respect_quotes)
    return delimiter


def detect_delimiter_with_confidence(
    line: str, file_path: Path | None = None, respect_quotes: bool = True
) -> tuple[str, float]:
    """
    Convenience function to detect delimiter with confidence score.

    Args:
        line: Line to analyze
        file_path: Optional file path for file-type hints
        respect_quotes: If True, ignore delimiters inside quotes

    Returns:
        Tuple of (delimiter, confidence_score)

    Example:
        >>> delimiter, confidence = detect_delimiter_with_confidence('a,b,c,d')
        >>> print(f"{delimiter} ({confidence:.0%} confidence)")
        , (95% confidence)
    """
    detector = DelimiterDetector(file_path=file_path)
    return detector.detect(line, respect_quotes=respect_quotes)
