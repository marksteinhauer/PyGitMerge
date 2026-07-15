# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""External tools integration for PyGitMerge."""

import shutil
import subprocess
from pathlib import Path

from PyQt6.QtCore import QSettings

# Known diff tools with their command configurations
KNOWN_DIFF_TOOLS: dict[str, dict] = {
    "meld": {
        "command": "meld",
        "args": ["{left}", "{right}"],
    },
    "kdiff3": {
        "command": "kdiff3",
        "args": ["{left}", "{right}"],
    },
    "code": {
        "command": "code",
        "args": ["--diff", "{left}", "{right}"],
    },
    "codium": {
        "command": "codium",
        "args": ["--diff", "{left}", "{right}"],
    },
    "kompare": {
        "command": "kompare",
        "args": ["{left}", "{right}"],
    },
    "diffuse": {
        "command": "diffuse",
        "args": ["{left}", "{right}"],
    },
    "vimdiff": {
        "command": "vimdiff",
        "args": ["{left}", "{right}"],
    },
}

# Known merge tools with their command configurations
KNOWN_MERGE_TOOLS: dict[str, dict] = {
    "meld": {
        "command": "meld",
        "args": ["{left}", "{base}", "{right}", "-o", "{merged}"],
        "args_no_base": ["{left}", "{right}", "-o", "{merged}"],
    },
    "kdiff3": {
        "command": "kdiff3",
        "args": ["{base}", "{left}", "{right}", "-o", "{merged}"],
        "args_no_base": ["{left}", "{right}", "-o", "{merged}"],
    },
    "code": {
        "command": "code",
        "args": ["--merge", "{left}", "{right}", "{base}", "{merged}"],
        "args_no_base": ["--diff", "{left}", "{right}"],
    },
    "vimdiff": {
        "command": "vimdiff",
        "args": ["{left}", "{base}", "{right}"],
        "args_no_base": ["{left}", "{right}"],
    },
}


def is_tool_available(tool_name: str) -> bool:
    """
    Check if a tool is available on the system.

    Args:
        tool_name: Name of the tool executable

    Returns:
        True if the tool is available
    """
    return shutil.which(tool_name) is not None


def detect_available_diff_tools() -> list[str]:
    """
    Detect available diff tools on the system.

    Returns:
        List of available diff tool names
    """
    available = []
    for name in KNOWN_DIFF_TOOLS:
        if is_tool_available(name):
            available.append(name)
    return available


def detect_available_merge_tools() -> list[str]:
    """
    Detect available merge tools on the system.

    Returns:
        List of available merge tool names
    """
    available = []
    for name in KNOWN_MERGE_TOOLS:
        if is_tool_available(name):
            available.append(name)
    return available


def get_external_diff_tool() -> str | None:
    """
    Get the configured external diff tool.

    Returns:
        Tool name or None if not configured
    """
    settings = QSettings()
    return settings.value("tools/external_diff", None)


def set_external_diff_tool(tool: str | None) -> None:
    """
    Set the external diff tool.

    Args:
        tool: Tool name or None to clear
    """
    settings = QSettings()
    if tool:
        settings.setValue("tools/external_diff", tool)
    else:
        settings.remove("tools/external_diff")


def get_external_merge_tool() -> str | None:
    """
    Get the configured external merge tool.

    Returns:
        Tool name or None if not configured
    """
    settings = QSettings()
    return settings.value("tools/external_merge", None)


def set_external_merge_tool(tool: str | None) -> None:
    """
    Set the external merge tool.

    Args:
        tool: Tool name or None to clear
    """
    settings = QSettings()
    if tool:
        settings.setValue("tools/external_merge", tool)
    else:
        settings.remove("tools/external_merge")


def get_external_editor() -> str | None:
    """
    Get the configured external editor.

    Returns:
        Editor command or None if not configured
    """
    settings = QSettings()
    return settings.value("tools/external_editor", None)


def set_external_editor(editor: str | None) -> None:
    """
    Set the external editor.

    Args:
        editor: Editor command or None to clear
    """
    settings = QSettings()
    if editor:
        settings.setValue("tools/external_editor", editor)
    else:
        settings.remove("tools/external_editor")


def launch_external_diff(
    left_file: Path,
    right_file: Path,
    tool: str | None = None,
) -> bool:
    """
    Launch an external diff tool.

    Args:
        left_file: Left file path
        right_file: Right file path
        tool: Tool to use, or None to use configured tool

    Returns:
        True if the tool was launched successfully
    """
    if tool is None:
        tool = get_external_diff_tool()

    if tool is None:
        return False

    try:
        # Get the command configuration
        if tool in KNOWN_DIFF_TOOLS:
            config = KNOWN_DIFF_TOOLS[tool]
            command = config["command"]
            args = [
                arg.format(left=str(left_file), right=str(right_file)) for arg in config["args"]
            ]
            full_command = [command] + args
        else:
            # Unknown tool - just pass files as arguments
            full_command = [tool, str(left_file), str(right_file)]

        subprocess.Popen(full_command)
        return True
    except FileNotFoundError:
        return False
    except Exception:
        return False


def launch_external_merge(
    left_file: Path,
    right_file: Path,
    base_file: Path | None,
    merged_file: Path,
    tool: str | None = None,
) -> bool:
    """
    Launch an external merge tool.

    Args:
        left_file: Left/local file path
        right_file: Right/remote file path
        base_file: Base file path (optional)
        merged_file: Output merged file path
        tool: Tool to use, or None to use configured tool

    Returns:
        True if the tool was launched successfully
    """
    if tool is None:
        tool = get_external_merge_tool()

    if tool is None:
        return False

    try:
        # Get the command configuration
        if tool in KNOWN_MERGE_TOOLS:
            config = KNOWN_MERGE_TOOLS[tool]
            command = config["command"]

            # Choose args based on whether we have a base file
            if base_file and base_file.exists():
                args_template = config["args"]
            else:
                args_template = config.get("args_no_base", config["args"])

            args = [
                arg.format(
                    left=str(left_file),
                    right=str(right_file),
                    base=str(base_file) if base_file else "",
                    merged=str(merged_file),
                )
                for arg in args_template
            ]
            full_command = [command] + args
        else:
            # Unknown tool - try generic arguments
            if base_file and base_file.exists():
                full_command = [
                    tool,
                    str(left_file),
                    str(base_file),
                    str(right_file),
                    str(merged_file),
                ]
            else:
                full_command = [tool, str(left_file), str(right_file), str(merged_file)]

        subprocess.Popen(full_command)
        return True
    except FileNotFoundError:
        return False
    except Exception:
        return False


def launch_external_editor(
    file_path: Path,
    line: int | None = None,
    editor: str | None = None,
) -> bool:
    """
    Launch an external editor.

    Args:
        file_path: File to open
        line: Optional line number
        editor: Editor to use, or None to use configured editor

    Returns:
        True if the editor was launched successfully
    """
    if editor is None:
        editor = get_external_editor()

    if editor is None:
        return False

    try:
        args = [editor]

        # Add line number argument based on editor
        if line is not None:
            if "code" in editor or "codium" in editor:
                args.append(f"--goto={file_path}:{line}")
                subprocess.Popen(args)
                return True
            elif "kate" in editor:
                args.extend(["--line", str(line), str(file_path)])
            elif "gedit" in editor or ("vim" in editor or "nvim" in editor) or "emacs" in editor:
                args.extend([f"+{line}", str(file_path)])
            else:
                args.append(str(file_path))
        else:
            args.append(str(file_path))

        subprocess.Popen(args)
        return True
    except Exception:
        return False


# Legacy class for backward compatibility
class ExternalTools:
    """
    Manages external tool settings with persistence.

    Allows users to configure external diff tools, merge tools, and editors.
    """

    def __init__(self):
        self._settings = QSettings()

    def get_diff_tool(self) -> str:
        """Get the configured external diff tool."""
        return get_external_diff_tool() or ""

    def set_diff_tool(self, tool: str) -> None:
        """Set the external diff tool."""
        set_external_diff_tool(tool if tool else None)

    def get_merge_tool(self) -> str:
        """Get the configured external merge tool."""
        return get_external_merge_tool() or ""

    def set_merge_tool(self, tool: str) -> None:
        """Set the external merge tool."""
        set_external_merge_tool(tool if tool else None)

    def get_editor(self) -> str:
        """Get the configured external editor."""
        return get_external_editor() or ""

    def set_editor(self, editor: str) -> None:
        """Set the external editor."""
        set_external_editor(editor if editor else None)

    def detect_available_tools(self) -> dict[str, list[str]]:
        """
        Detect available external tools on the system.

        Returns:
            Dictionary with 'diff', 'merge', and 'editor' keys,
            each containing a list of available tool names.
        """
        return {
            "diff": detect_available_diff_tools(),
            "merge": detect_available_merge_tools(),
            "editor": [],  # Not implemented for editors
        }


# Global instance
_external_tools: ExternalTools | None = None


def get_external_tools() -> ExternalTools:
    """
    Get the global ExternalTools instance.

    Returns:
        ExternalTools singleton
    """
    global _external_tools
    if _external_tools is None:
        _external_tools = ExternalTools()
    return _external_tools
