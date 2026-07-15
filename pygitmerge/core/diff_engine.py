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
Diff engine for generating and analyzing diffs.

Implements the Myers diff algorithm for efficient diff generation.
"""

from dataclasses import dataclass
from enum import Enum


class DiffAlgorithm(Enum):
    """Available diff algorithms."""

    MYERS = "myers"
    PATIENCE = "patience"
    HISTOGRAM = "histogram"


class DiffLineType(Enum):
    """Type of line in a diff."""

    ADD = "add"  # Line added in new version
    DELETE = "delete"  # Line deleted from old version
    CONTEXT = "context"  # Unchanged line (context)


@dataclass
class DiffLine:
    """A single line in a diff."""

    line_type: DiffLineType
    content: str
    old_line_num: int | None = None
    new_line_num: int | None = None


@dataclass
class DiffHunk:
    """A continuous block of changes."""

    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: list[DiffLine]


class DiffEngine:
    """
    Generate and analyze diffs using various algorithms.

    Default algorithm is Myers for optimal performance.
    """

    def __init__(
        self,
        algorithm: DiffAlgorithm = DiffAlgorithm.MYERS,
        context_lines: int = 3,
    ):
        """
        Initialize diff engine.

        Args:
            algorithm: Diff algorithm to use
            context_lines: Number of context lines around changes
        """
        self.algorithm = algorithm
        self.context_lines = context_lines

    def diff_texts(self, text1: str, text2: str) -> list[DiffHunk]:
        """
        Generate diff between two texts.

        Args:
            text1: Original text
            text2: Modified text

        Returns:
            List of diff hunks
        """
        if self.algorithm == DiffAlgorithm.MYERS:
            return self._myers_diff(text1, text2)
        elif self.algorithm == DiffAlgorithm.PATIENCE:
            return self._patience_diff(text1, text2)
        elif self.algorithm == DiffAlgorithm.HISTOGRAM:
            return self._histogram_diff(text1, text2)
        else:
            return self._myers_diff(text1, text2)

    def _myers_diff(self, text1: str, text2: str) -> list[DiffHunk]:
        """
        Implement Myers diff algorithm.

        This is an efficient O((M+N)D) algorithm where M and N are the
        lengths of the sequences and D is the edit distance.

        Args:
            text1: Original text
            text2: Modified text

        Returns:
            List of diff hunks
        """
        lines1 = text1.splitlines() if text1 else []
        lines2 = text2.splitlines() if text2 else []

        # Get the edit script (sequence of changes)
        script = self._compute_myers_script(lines1, lines2)

        # Convert script to hunks
        hunks = self._script_to_hunks(script, lines1, lines2)

        return hunks

    def _compute_myers_script(
        self, lines1: list[str], lines2: list[str]
    ) -> list[tuple[str, int, int]]:
        """
        Compute the Myers diff script.

        Returns a list of (operation, old_idx, new_idx) tuples:
        - ('=' , i, j): lines match
        - ('-', i, -1): delete from old
        - ('+', -1, j): add from new

        Args:
            lines1: Lines from original text
            lines2: Lines from modified text

        Returns:
            Edit script
        """
        n = len(lines1)
        m = len(lines2)

        # Find the shortest edit script
        max_d = n + m
        v = {1: 0}
        trace = []

        for d in range(max_d + 1):
            trace.append(v.copy())

            for k in range(-d, d + 1, 2):
                # Decide whether to move down or right
                if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):
                    x = v.get(k + 1, 0)
                else:
                    x = v.get(k - 1, 0) + 1

                y = x - k

                # Follow diagonal (matching lines)
                while x < n and y < m and lines1[x] == lines2[y]:
                    x += 1
                    y += 1

                v[k] = x

                # Check if we reached the end
                if x >= n and y >= m:
                    # Backtrack to build the edit script
                    return self._backtrack(lines1, lines2, trace)

        # Shouldn't reach here, but return empty script if no path found
        return []

    def _backtrack(
        self,
        lines1: list[str],
        lines2: list[str],
        trace: list[dict],
    ) -> list[tuple[str, int, int]]:
        """
        Backtrack through trace to build edit script.

        Args:
            lines1: Original lines
            lines2: Modified lines
            trace: Trace from Myers algorithm

        Returns:
            Edit script
        """
        x = len(lines1)
        y = len(lines2)
        script = []

        for d in range(len(trace) - 1, -1, -1):
            v = trace[d]
            k = x - y

            if k == -d or (k != d and v.get(k - 1, -1) < v.get(k + 1, -1)):
                prev_k = k + 1
            else:
                prev_k = k - 1

            prev_x = v.get(prev_k, 0)
            prev_y = prev_x - prev_k

            # Follow diagonal backwards
            while x > prev_x and y > prev_y:
                x -= 1
                y -= 1
                script.append(("=", x, y))

            # Add or delete
            if d > 0:
                if x == prev_x:
                    # Insertion
                    y -= 1
                    script.append(("+", -1, y))
                else:
                    # Deletion
                    x -= 1
                    script.append(("-", x, -1))

        # Reverse script (we built it backwards)
        script.reverse()

        return script

    def _script_to_hunks(
        self,
        script: list[tuple[str, int, int]],
        lines1: list[str],
        lines2: list[str],
    ) -> list[DiffHunk]:
        """
        Convert edit script to diff hunks.

        Args:
            script: Edit script from Myers algorithm
            lines1: Original lines
            lines2: Modified lines

        Returns:
            List of diff hunks
        """
        if not script:
            return []

        hunks = []
        current_hunk_lines = []
        hunk_start_old = -1
        hunk_start_new = -1
        old_line = 1
        new_line = 1
        last_change_idx = -1

        for idx, (op, old_idx, new_idx) in enumerate(script):
            # Track if this is a change
            is_change = op in ("+", "-")

            if is_change:
                last_change_idx = idx

                # Start new hunk if needed
                if hunk_start_old == -1:
                    # Include context before change
                    context_start = max(0, idx - self.context_lines)
                    for i in range(context_start, idx):
                        ctx_op, ctx_old, ctx_new = script[i]
                        if ctx_op == "=":
                            current_hunk_lines.append(
                                DiffLine(
                                    DiffLineType.CONTEXT,
                                    lines1[ctx_old],
                                    ctx_old + 1,
                                    ctx_new + 1,
                                )
                            )

                    hunk_start_old = (
                        script[context_start][1] + 1 if context_start < len(script) else 1
                    )
                    hunk_start_new = (
                        script[context_start][2] + 1 if context_start < len(script) else 1
                    )

            # Add the line
            if op == "=":
                # Check if we should close current hunk
                if hunk_start_old != -1:
                    # Check if this context is far from last change
                    if idx - last_change_idx > self.context_lines and idx < len(script) - 1:
                        # Close current hunk
                        hunks.append(
                            self._create_hunk(
                                hunk_start_old,
                                hunk_start_new,
                                current_hunk_lines,
                            )
                        )
                        current_hunk_lines = []
                        hunk_start_old = -1
                        hunk_start_new = -1
                    else:
                        # Add as context
                        current_hunk_lines.append(
                            DiffLine(
                                DiffLineType.CONTEXT,
                                lines1[old_idx],
                                old_line,
                                new_line,
                            )
                        )

                old_line += 1
                new_line += 1

            elif op == "-":
                current_hunk_lines.append(
                    DiffLine(
                        DiffLineType.DELETE,
                        lines1[old_idx],
                        old_line,
                        None,
                    )
                )
                old_line += 1

            elif op == "+":
                current_hunk_lines.append(
                    DiffLine(
                        DiffLineType.ADD,
                        lines2[new_idx],
                        None,
                        new_line,
                    )
                )
                new_line += 1

        # Close final hunk
        if current_hunk_lines:
            hunks.append(
                self._create_hunk(
                    hunk_start_old,
                    hunk_start_new,
                    current_hunk_lines,
                )
            )

        return hunks

    def _create_hunk(self, start_old: int, start_new: int, lines: list[DiffLine]) -> DiffHunk:
        """
        Create a DiffHunk from lines.

        Args:
            start_old: Starting line number in old file
            start_new: Starting line number in new file
            lines: Diff lines

        Returns:
            DiffHunk
        """
        old_count = sum(
            1 for line in lines if line.line_type in (DiffLineType.DELETE, DiffLineType.CONTEXT)
        )
        new_count = sum(
            1 for line in lines if line.line_type in (DiffLineType.ADD, DiffLineType.CONTEXT)
        )

        return DiffHunk(
            old_start=start_old,
            old_count=old_count,
            new_start=start_new,
            new_count=new_count,
            lines=lines,
        )

    def _patience_diff(self, text1: str, text2: str) -> list[DiffHunk]:
        """
        Implement Patience diff algorithm.

        Patience diff finds the longest common subsequence of unique lines,
        then recursively diffs the sections between those lines. This produces
        more intuitive diffs for code changes.

        Args:
            text1: Original text
            text2: Modified text

        Returns:
            List of diff hunks
        """
        lines1 = text1.splitlines() if text1 else []
        lines2 = text2.splitlines() if text2 else []

        # Find unique lines in both sequences
        unique1 = self._find_unique_lines(lines1)
        unique2 = self._find_unique_lines(lines2)

        # Find common unique lines (anchors)
        common_unique = set(unique1.keys()) & set(unique2.keys())

        if not common_unique:
            # No common unique lines, fall back to Myers
            return self._myers_diff(text1, text2)

        # Build LCS of unique lines using patience sorting
        lcs = self._patience_lcs(lines1, lines2, unique1, unique2, common_unique)

        # Build edit script using LCS as anchors
        script = self._build_patience_script(lines1, lines2, lcs)

        # Convert to hunks
        return self._script_to_hunks(script, lines1, lines2)

    def _find_unique_lines(self, lines: list[str]) -> dict[str, int]:
        """Find lines that appear exactly once and return their indices."""
        counts: dict[str, list[int]] = {}
        for i, line in enumerate(lines):
            if line not in counts:
                counts[line] = []
            counts[line].append(i)

        return {line: indices[0] for line, indices in counts.items() if len(indices) == 1}

    def _patience_lcs(
        self,
        lines1: list[str],
        lines2: list[str],
        unique1: dict[str, int],
        unique2: dict[str, int],
        common: set[str],
    ) -> list[tuple[int, int]]:
        """
        Find LCS of unique common lines using patience sorting.

        Returns list of (index1, index2) pairs representing matching lines.
        """
        # Build list of (index1, index2) for common unique lines
        pairs = []
        for line in common:
            pairs.append((unique1[line], unique2[line]))

        # Sort by position in lines2
        pairs.sort(key=lambda x: x[1])

        # Use patience sorting to find LIS by index1
        # This gives us the longest increasing subsequence
        if not pairs:
            return []

        # Patience sorting with backtracking
        piles: list[list[tuple[int, int, int]]] = []  # (index1, index2, prev_pile_idx)

        for idx1, idx2 in pairs:
            # Binary search for the pile to place this card
            lo, hi = 0, len(piles)
            while lo < hi:
                mid = (lo + hi) // 2
                if piles[mid][-1][0] < idx1:
                    lo = mid + 1
                else:
                    hi = mid

            if lo == len(piles):
                piles.append([])

            piles[lo].append((idx1, idx2, len(piles[lo - 1]) - 1 if lo > 0 else -1))

        # Backtrack to find LCS
        if not piles:
            return []

        lcs = []
        pile_idx = len(piles) - 1
        card_idx = len(piles[pile_idx]) - 1

        while pile_idx >= 0 and card_idx >= 0:
            idx1, idx2, prev_card_idx = piles[pile_idx][card_idx]
            lcs.append((idx1, idx2))
            pile_idx -= 1
            card_idx = prev_card_idx

        lcs.reverse()
        return lcs

    def _build_patience_script(
        self,
        lines1: list[str],
        lines2: list[str],
        lcs: list[tuple[int, int]],
    ) -> list[tuple[str, int, int]]:
        """Build edit script using LCS anchors."""
        script = []
        prev1, prev2 = 0, 0

        for idx1, idx2 in lcs:
            # Recursively diff the section before this anchor
            if idx1 > prev1 or idx2 > prev2:
                section1 = lines1[prev1:idx1]
                section2 = lines2[prev2:idx2]
                sub_script = self._compute_myers_script(section1, section2)

                # Adjust indices
                for op, i, j in sub_script:
                    adj_i = prev1 + i if i >= 0 else -1
                    adj_j = prev2 + j if j >= 0 else -1
                    script.append((op, adj_i, adj_j))

            # Add the matching anchor line
            script.append(("=", idx1, idx2))
            prev1 = idx1 + 1
            prev2 = idx2 + 1

        # Handle remaining section after last anchor
        if prev1 < len(lines1) or prev2 < len(lines2):
            section1 = lines1[prev1:]
            section2 = lines2[prev2:]
            sub_script = self._compute_myers_script(section1, section2)

            for op, i, j in sub_script:
                adj_i = prev1 + i if i >= 0 else -1
                adj_j = prev2 + j if j >= 0 else -1
                script.append((op, adj_i, adj_j))

        return script

    def _histogram_diff(self, text1: str, text2: str) -> list[DiffHunk]:
        """
        Implement Histogram diff algorithm.

        Histogram diff is similar to Patience diff but uses occurrence counts
        to find the best common subsequence. It's optimized for speed and
        produces good results for code with repeated patterns.

        Args:
            text1: Original text
            text2: Modified text

        Returns:
            List of diff hunks
        """
        lines1 = text1.splitlines() if text1 else []
        lines2 = text2.splitlines() if text2 else []

        # Build histograms (occurrence counts)
        hist1 = self._build_histogram(lines1)
        hist2 = self._build_histogram(lines2)

        # Find low-occurrence common lines (better anchors)
        script = self._histogram_recursive(
            lines1, lines2, hist1, hist2, 0, len(lines1), 0, len(lines2)
        )

        return self._script_to_hunks(script, lines1, lines2)

    def _build_histogram(self, lines: list[str]) -> dict[str, int]:
        """Build histogram of line occurrences."""
        hist: dict[str, int] = {}
        for line in lines:
            hist[line] = hist.get(line, 0) + 1
        return hist

    def _histogram_recursive(
        self,
        lines1: list[str],
        lines2: list[str],
        hist1: dict[str, int],
        hist2: dict[str, int],
        start1: int,
        end1: int,
        start2: int,
        end2: int,
    ) -> list[tuple[str, int, int]]:
        """Recursively diff using histogram-based anchors."""
        if start1 >= end1 and start2 >= end2:
            return []

        if start1 >= end1:
            # All remaining lines2 are insertions
            return [("+", -1, j) for j in range(start2, end2)]

        if start2 >= end2:
            # All remaining lines1 are deletions
            return [("-", i, -1) for i in range(start1, end1)]

        # Find the best anchor (lowest combined occurrence)
        best_anchor = None
        best_score = float("inf")
        best_i, best_j = -1, -1

        for i in range(start1, end1):
            line = lines1[i]
            if line in hist2:
                score = hist1.get(line, 0) + hist2.get(line, 0)
                if score < best_score:
                    # Find matching position in lines2
                    for j in range(start2, end2):
                        if lines2[j] == line:
                            best_anchor = line
                            best_score = score
                            best_i, best_j = i, j
                            break

        if best_anchor is None:
            # No common lines, use Myers for this section
            section1 = lines1[start1:end1]
            section2 = lines2[start2:end2]
            sub_script = self._compute_myers_script(section1, section2)

            # Adjust indices
            result = []
            for op, i, j in sub_script:
                adj_i = start1 + i if i >= 0 else -1
                adj_j = start2 + j if j >= 0 else -1
                result.append((op, adj_i, adj_j))
            return result

        # Recursively process sections before and after anchor
        result = []

        # Before anchor
        result.extend(
            self._histogram_recursive(lines1, lines2, hist1, hist2, start1, best_i, start2, best_j)
        )

        # The anchor itself
        result.append(("=", best_i, best_j))

        # After anchor
        result.extend(
            self._histogram_recursive(
                lines1, lines2, hist1, hist2, best_i + 1, end1, best_j + 1, end2
            )
        )

        return result

    def diff_words(self, line1: str, line2: str) -> list[tuple[str, str]]:
        """
        Word-level diff within a line (for inline changes).

        Args:
            line1: Original line
            line2: Modified line

        Returns:
            List of (word, change_type) tuples
            change_type: 'add', 'remove', 'unchanged'
        """
        words1 = line1.split()
        words2 = line2.split()

        # Use same Myers algorithm on words
        script = self._compute_myers_script(words1, words2)

        result = []
        for op, old_idx, new_idx in script:
            if op == "=":
                result.append((words1[old_idx], "unchanged"))
            elif op == "-":
                result.append((words1[old_idx], "remove"))
            elif op == "+":
                result.append((words2[new_idx], "add"))

        return result

    def get_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between texts (0.0 to 1.0).

        Uses a simple line-based similarity metric.
        Useful for rename detection.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score between 0.0 and 1.0
        """
        if not text1 and not text2:
            return 1.0

        if not text1 or not text2:
            return 0.0

        lines1 = set(text1.splitlines())
        lines2 = set(text2.splitlines())

        if not lines1 and not lines2:
            return 1.0

        if not lines1 or not lines2:
            return 0.0

        # Calculate Jaccard similarity
        intersection = len(lines1 & lines2)
        union = len(lines1 | lines2)

        return intersection / union if union > 0 else 0.0

    def apply_patch(self, original: str, hunks: list[DiffHunk]) -> str:
        """
        Apply diff hunks to original text.

        Args:
            original: Original text
            hunks: Diff hunks to apply

        Returns:
            Patched text
        """
        if not hunks:
            return original

        lines = original.splitlines() if original else []
        result_lines = []
        current_old_line = 1

        for hunk in hunks:
            # Add lines before hunk
            while current_old_line < hunk.old_start:
                if current_old_line - 1 < len(lines):
                    result_lines.append(lines[current_old_line - 1])
                current_old_line += 1

            # Apply hunk
            for line in hunk.lines:
                if line.line_type == DiffLineType.CONTEXT:
                    result_lines.append(line.content)
                    current_old_line += 1
                elif line.line_type == DiffLineType.ADD:
                    result_lines.append(line.content)
                elif line.line_type == DiffLineType.DELETE:
                    current_old_line += 1

        # Add remaining lines
        while current_old_line - 1 < len(lines):
            result_lines.append(lines[current_old_line - 1])
            current_old_line += 1

        return "\n".join(result_lines)
