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
File utilities for PyGitMerge.

Provides utilities for handling different file types, binary detection,
and large file handling.
"""

import os
from pathlib import Path

# Maximum file size to load into memory (5 MB)
MAX_FILE_SIZE = 5 * 1024 * 1024

# Maximum lines to display in diff view
MAX_DIFF_LINES = 10000

# Binary file signatures (magic bytes)
BINARY_SIGNATURES = [
    b"\x00",  # Null byte indicates binary
    b"\x89PNG",  # PNG
    b"\xff\xd8\xff",  # JPEG
    b"GIF87a",  # GIF
    b"GIF89a",  # GIF
    b"PK\x03\x04",  # ZIP/JAR/DOCX/etc.
    b"\x7fELF",  # ELF executable
    b"MZ",  # DOS/Windows executable
    b"\x1f\x8b",  # GZIP
    b"BZh",  # BZIP2
    b"\xfd7zXZ",  # XZ
    b"%PDF",  # PDF
    b"\xca\xfe\xba\xbe",  # Java class file
]

# File extensions that are always binary
BINARY_EXTENSIONS = {
    # Images
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".ico",
    ".webp",
    ".svg",
    ".tiff",
    ".tif",
    ".psd",
    ".raw",
    ".heic",
    ".heif",
    # Audio
    ".mp3",
    ".wav",
    ".ogg",
    ".flac",
    ".aac",
    ".wma",
    ".m4a",
    # Video
    ".mp4",
    ".avi",
    ".mkv",
    ".mov",
    ".wmv",
    ".flv",
    ".webm",
    # Archives
    ".zip",
    ".tar",
    ".gz",
    ".bz2",
    ".xz",
    ".7z",
    ".rar",
    # Documents
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    # Executables
    ".exe",
    ".dll",
    ".so",
    ".dylib",
    ".bin",
    ".o",
    ".a",
    # Other
    ".pyc",
    ".pyo",
    ".class",
    ".jar",
    ".war",
    ".ear",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".eot",
    ".sqlite",
    ".db",
    ".sqlite3",
}


# Extension → file type category for user-facing display
_FILE_TYPE_CATEGORIES: dict[str, str] = {
    # Images
    ".png": "Image",
    ".jpg": "Image",
    ".jpeg": "Image",
    ".gif": "Image",
    ".bmp": "Image",
    ".ico": "Image",
    ".svg": "Image",
    ".webp": "Image",
    # PDF
    ".pdf": "PDF Document",
    # Archives
    ".zip": "Archive",
    ".tar": "Archive",
    ".gz": "Archive",
    ".bz2": "Archive",
    ".7z": "Archive",
    ".rar": "Archive",
    # Executables
    ".exe": "Executable",
    ".dll": "Executable",
    ".so": "Executable",
    ".dylib": "Executable",
    # Video
    ".mp4": "Video",
    ".avi": "Video",
    ".mov": "Video",
    ".mkv": "Video",
    # Audio
    ".mp3": "Audio",
    ".wav": "Audio",
    ".ogg": "Audio",
    ".flac": "Audio",
}


def get_binary_file_type(ext: str) -> str:
    """Get a user-facing file type label for a binary file extension.

    Args:
        ext: File extension including dot, e.g. ".png"

    Returns:
        English category string (e.g. "Image", "Archive").
        Caller is responsible for translation via tr().
    """
    return _FILE_TYPE_CATEGORIES.get(ext.lower(), "Binary file")


def is_binary_extension(path: str) -> bool:
    """
    Check if file has a binary extension.

    Args:
        path: File path

    Returns:
        True if extension indicates binary
    """
    ext = os.path.splitext(path)[1].lower()
    return ext in BINARY_EXTENSIONS


def is_binary_content(content: bytes, sample_size: int = 8000) -> bool:
    """
    Check if content appears to be binary.

    Args:
        content: File content as bytes
        sample_size: Number of bytes to check

    Returns:
        True if content appears binary
    """
    sample = content[:sample_size]

    # Check for null bytes
    if b"\x00" in sample:
        return True

    # Check for known binary signatures
    for sig in BINARY_SIGNATURES:
        if sample.startswith(sig):
            return True

    # Check ratio of non-printable characters
    non_printable = sum(1 for b in sample if b < 32 and b not in (9, 10, 13))
    return len(sample) > 0 and non_printable / len(sample) > 0.3


def is_large_file(path: Path) -> bool:
    """
    Check if file is too large to display.

    Args:
        path: File path

    Returns:
        True if file exceeds MAX_FILE_SIZE
    """
    try:
        return path.stat().st_size > MAX_FILE_SIZE
    except OSError:
        return False


def get_file_size_display(size: int) -> str:
    """
    Get human-readable file size.

    Args:
        size: File size in bytes

    Returns:
        Human-readable size string
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"


def read_file_safely(path: Path, max_size: int = MAX_FILE_SIZE) -> tuple[str | None, str | None]:
    """
    Safely read a file with size and binary checks.

    Args:
        path: File path
        max_size: Maximum file size to read

    Returns:
        Tuple of (content, error_message)
        If successful, error_message is None
        If failed, content is None
    """
    try:
        # Check if file exists
        if not path.exists():
            return None, f"File not found: {path}"

        # Check file size
        size = path.stat().st_size
        if size > max_size:
            return None, (
                f"File is too large to display ({get_file_size_display(size)}). "
                f"Maximum supported size is {get_file_size_display(max_size)}."
            )

        # Check for binary extension
        if is_binary_extension(str(path)):
            return None, "Binary file cannot be displayed as text."

        # Read file
        content = path.read_bytes()

        # Check for binary content
        if is_binary_content(content):
            return None, "Binary file cannot be displayed as text."

        # Try to decode as UTF-8
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            # Try other encodings
            for encoding in ["latin-1", "cp1252", "iso-8859-1"]:
                try:
                    text = content.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                return None, "Could not decode file (unknown encoding)."

        return text, None

    except PermissionError:
        return None, f"Permission denied: {path}"
    except OSError as e:
        return None, f"Error reading file: {e}"


def truncate_diff(diff: str, max_lines: int = MAX_DIFF_LINES) -> tuple[str, bool]:
    """
    Truncate diff if it's too long.

    Args:
        diff: Diff text
        max_lines: Maximum number of lines

    Returns:
        Tuple of (truncated_diff, was_truncated)
    """
    lines = diff.split("\n")
    if len(lines) <= max_lines:
        return diff, False

    truncated = "\n".join(lines[:max_lines])
    truncated += f"\n\n... (truncated, showing {max_lines} of {len(lines)} lines)"
    return truncated, True


def is_submodule(repo_path: Path, file_path: str) -> bool:
    """
    Check if a path is a submodule.

    Args:
        repo_path: Repository root path
        file_path: Relative file path

    Returns:
        True if path is a submodule
    """
    gitmodules = repo_path / ".gitmodules"
    if not gitmodules.exists():
        return False

    try:
        content = gitmodules.read_text(encoding="utf-8")
        # Check if path is mentioned in .gitmodules
        return f"path = {file_path}" in content
    except OSError:
        return False


def get_file_type_description(path: str) -> str:
    """
    Get a human-readable description of the file type.

    Args:
        path: File path

    Returns:
        File type description
    """
    ext = os.path.splitext(path)[1].lower()

    type_map = {
        # Programming languages
        ".py": "Python",
        ".js": "JavaScript",
        ".ts": "TypeScript",
        ".jsx": "React JSX",
        ".tsx": "React TSX",
        ".java": "Java",
        ".c": "C",
        ".cpp": "C++",
        ".h": "C/C++ Header",
        ".hpp": "C++ Header",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".rb": "Ruby",
        ".php": "PHP",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".scala": "Scala",
        # Web
        ".html": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sass": "Sass",
        ".less": "Less",
        # Data
        ".json": "JSON",
        ".xml": "XML",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".toml": "TOML",
        ".ini": "INI",
        ".csv": "CSV",
        # Shell
        ".sh": "Shell Script",
        ".bash": "Bash Script",
        ".zsh": "Zsh Script",
        ".ps1": "PowerShell",
        # Docs
        ".md": "Markdown",
        ".rst": "reStructuredText",
        ".txt": "Plain Text",
        # Config
        ".gitignore": "Git Ignore",
        ".gitattributes": "Git Attributes",
        ".editorconfig": "EditorConfig",
        "Dockerfile": "Dockerfile",
        "Makefile": "Makefile",
    }

    # Check full filename for special files
    filename = os.path.basename(path)
    if filename in type_map:
        return type_map[filename]

    return type_map.get(ext, "File")
