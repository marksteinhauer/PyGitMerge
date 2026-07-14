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
