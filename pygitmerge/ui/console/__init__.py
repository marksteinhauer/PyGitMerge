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
Console module for integrated Git Shell.

Provides a terminal-like console widget with ANSI color support
and Git-Bash-style prompt.
"""

from .ansi_parser import AnsiParser
from .builtin_commands import BuiltinCommands
from .completer import GitCompleter
from .console_widget import ConsoleWidget
from .editor_dialog import EditorDialog
from .git_aliases import GitAliases
from .history import ConsoleHistory
from .prompt_generator import PromptGenerator

__all__ = [
    "ConsoleWidget",
    "AnsiParser",
    "PromptGenerator",
    "ConsoleHistory",
    "BuiltinCommands",
    "GitCompleter",
    "EditorDialog",
    "GitAliases",
]
