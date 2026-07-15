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
Diff preprocessing functions for ignore options.

Provides preprocessing of file content before diff calculation to support
ignore options like whitespace, case, and comments.
"""

import re


def preprocess_for_diff(
    content: str,
    ignore_whitespace: bool = False,
    ignore_case: bool = False,
    ignore_comments: bool = False,
    language: str | None = None,
) -> str:
    """
    Preprocess file content for diff with ignore options.

    Args:
        content: Original file content
        ignore_whitespace: If True, normalize all whitespace
        ignore_case: If True, convert to lowercase
        ignore_comments: If True, remove comment lines
        language: Programming language for comment detection (auto-detected if None)

    Returns:
        Preprocessed content as string
    """
    lines = content.splitlines()

    # Apply ignore options
    if ignore_comments and language:
        lines = _remove_comments(lines, language)

    if ignore_whitespace:
        lines = _normalize_whitespace(lines)

    if ignore_case:
        lines = [line.lower() for line in lines]

    return "\n".join(lines)


def _normalize_whitespace(lines: list[str]) -> list[str]:
    """
    Normalize whitespace in lines.

    - Strips leading/trailing whitespace
    - Collapses multiple spaces to single space

    Args:
        lines: List of lines

    Returns:
        Lines with normalized whitespace
    """
    result = []
    for line in lines:
        # Strip leading/trailing whitespace
        line = line.strip()
        # Collapse multiple spaces to single space
        line = re.sub(r"\s+", " ", line)
        result.append(line)
    return result


def _remove_comments(lines: list[str], language: str) -> list[str]:
    """
    Remove comment-only lines based on language syntax.

    Args:
        lines: List of lines
        language: Programming language (python, javascript, c++, etc.)

    Returns:
        Lines with comment-only lines removed
    """
    # Detect comment syntax based on language
    comment_syntax = _get_comment_syntax(language.lower())

    if not comment_syntax:
        # Unknown language, return unchanged
        return lines

    single_line_comments = comment_syntax.get("single", [])

    result = []
    for line in lines:
        stripped = line.strip()

        # Check if line is a comment-only line
        is_comment = False
        for comment_prefix in single_line_comments:
            if stripped.startswith(comment_prefix):
                is_comment = True
                break

        # Keep line if it's not a comment or has other content
        if not is_comment:
            result.append(line)

    return result


def _get_comment_syntax(language: str) -> dict[str, list[str]]:
    """
    Get comment syntax for a programming language.

    Args:
        language: Programming language name

    Returns:
        Dict with 'single' key containing list of single-line comment prefixes
    """
    # Map of language -> comment syntax
    syntax_map = {
        "python": {"single": ["#"]},
        "javascript": {"single": ["//"]},
        "typescript": {"single": ["//"]},
        "java": {"single": ["//"]},
        "c": {"single": ["//"]},
        "c++": {"single": ["//"]},
        "cpp": {"single": ["//"]},
        "go": {"single": ["//"]},
        "rust": {"single": ["//"]},
        "php": {"single": ["//", "#"]},
        "ruby": {"single": ["#"]},
        "perl": {"single": ["#"]},
        "shell": {"single": ["#"]},
        "bash": {"single": ["#"]},
        "sh": {"single": ["#"]},
        "html": {"single": ["<!--"]},
        "xml": {"single": ["<!--"]},
        "css": {"single": []},  # CSS only has block comments
        "sql": {"single": ["--"]},
        "lua": {"single": ["--"]},
        "matlab": {"single": ["%"]},
        "r": {"single": ["#"]},
    }

    return syntax_map.get(language, {})


def detect_language_from_filename(filename: str) -> str | None:
    """
    Detect programming language from filename extension.

    Args:
        filename: File name or path

    Returns:
        Language name or None if unknown
    """
    # Extract extension
    if "." not in filename:
        return None

    ext = filename.rsplit(".", 1)[1].lower()

    # Map extension to language
    ext_map = {
        "py": "python",
        "js": "javascript",
        "jsx": "javascript",
        "ts": "typescript",
        "tsx": "typescript",
        "java": "java",
        "c": "c",
        "cpp": "c++",
        "cc": "c++",
        "cxx": "c++",
        "h": "c++",
        "hpp": "c++",
        "go": "go",
        "rs": "rust",
        "php": "php",
        "rb": "ruby",
        "pl": "perl",
        "sh": "shell",
        "bash": "bash",
        "html": "html",
        "htm": "html",
        "xml": "xml",
        "css": "css",
        "scss": "css",
        "sass": "css",
        "sql": "sql",
        "lua": "lua",
        "m": "matlab",
        "r": "r",
    }

    return ext_map.get(ext)
