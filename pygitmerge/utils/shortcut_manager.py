"""Keyboard shortcut management for PyGitMerge."""

from dataclasses import dataclass, field
from enum import Enum, auto

from PyQt6.QtCore import QSettings


class ShortcutCategory(Enum):
    """Categories for keyboard shortcuts."""

    FILE = auto()
    EDIT = auto()
    VIEW = auto()
    GIT = auto()
    BRANCH = auto()
    MERGE = auto()
    NAVIGATION = auto()
    HELP = auto()


@dataclass
class ShortcutDef:
    """Definition of a keyboard shortcut."""

    id: str
    name: str
    default_key: str
    category: ShortcutCategory
    description: str = field(default="")


# Default shortcuts with full definitions
DEFAULT_SHORTCUTS: dict[str, ShortcutDef] = {
    # File operations
    "file.open": ShortcutDef(
        id="file.open",
        name="Open Repository",
        default_key="Ctrl+O",
        category=ShortcutCategory.FILE,
        description="Open a Git repository",
    ),
    "file.close": ShortcutDef(
        id="file.close",
        name="Close Repository",
        default_key="Ctrl+W",
        category=ShortcutCategory.FILE,
        description="Close the current repository",
    ),
    "file.save": ShortcutDef(
        id="file.save",
        name="Save",
        default_key="Ctrl+S",
        category=ShortcutCategory.FILE,
        description="Save current file",
    ),
    "file.exit": ShortcutDef(
        id="file.exit",
        name="Exit",
        default_key="Ctrl+Q",
        category=ShortcutCategory.FILE,
        description="Exit the application",
    ),
    # Edit operations
    "edit.undo": ShortcutDef(
        id="edit.undo",
        name="Undo",
        default_key="Ctrl+Z",
        category=ShortcutCategory.EDIT,
        description="Undo last action",
    ),
    "edit.redo": ShortcutDef(
        id="edit.redo",
        name="Redo",
        default_key="Ctrl+Shift+Z",
        category=ShortcutCategory.EDIT,
        description="Redo last undone action",
    ),
    "edit.copy": ShortcutDef(
        id="edit.copy",
        name="Copy",
        default_key="Ctrl+C",
        category=ShortcutCategory.EDIT,
        description="Copy selection",
    ),
    "edit.paste": ShortcutDef(
        id="edit.paste",
        name="Paste",
        default_key="Ctrl+V",
        category=ShortcutCategory.EDIT,
        description="Paste from clipboard",
    ),
    "edit.cut": ShortcutDef(
        id="edit.cut",
        name="Cut",
        default_key="Ctrl+X",
        category=ShortcutCategory.EDIT,
        description="Cut selection",
    ),
    "edit.select_all": ShortcutDef(
        id="edit.select_all",
        name="Select All",
        default_key="Ctrl+A",
        category=ShortcutCategory.EDIT,
        description="Select all content",
    ),
    "edit.find": ShortcutDef(
        id="edit.find",
        name="Find",
        default_key="Ctrl+F",
        category=ShortcutCategory.EDIT,
        description="Find in file",
    ),
    # View operations
    "view.refresh": ShortcutDef(
        id="view.refresh",
        name="Refresh",
        default_key="F5",
        category=ShortcutCategory.VIEW,
        description="Refresh the view",
    ),
    "view.toggle_sidebar": ShortcutDef(
        id="view.toggle_sidebar",
        name="Toggle Sidebar",
        default_key="Ctrl+B",
        category=ShortcutCategory.VIEW,
        description="Show/hide sidebar",
    ),
    "view.zoom_in": ShortcutDef(
        id="view.zoom_in",
        name="Zoom In",
        default_key="Ctrl++",
        category=ShortcutCategory.VIEW,
        description="Increase font size",
    ),
    "view.zoom_out": ShortcutDef(
        id="view.zoom_out",
        name="Zoom Out",
        default_key="Ctrl+-",
        category=ShortcutCategory.VIEW,
        description="Decrease font size",
    ),
    "view.zoom_reset": ShortcutDef(
        id="view.zoom_reset",
        name="Reset Zoom",
        default_key="Ctrl+0",
        category=ShortcutCategory.VIEW,
        description="Reset font size to default",
    ),
    # Git operations
    "git.commit": ShortcutDef(
        id="git.commit",
        name="Commit",
        default_key="Ctrl+Return",
        category=ShortcutCategory.GIT,
        description="Commit staged changes",
    ),
    "git.push": ShortcutDef(
        id="git.push",
        name="Push",
        default_key="Ctrl+Shift+P",
        category=ShortcutCategory.GIT,
        description="Push to remote",
    ),
    "git.pull": ShortcutDef(
        id="git.pull",
        name="Pull",
        default_key="Ctrl+Shift+L",
        category=ShortcutCategory.GIT,
        description="Pull from remote",
    ),
    "git.fetch": ShortcutDef(
        id="git.fetch",
        name="Fetch",
        default_key="Ctrl+Shift+F",
        category=ShortcutCategory.GIT,
        description="Fetch from remote",
    ),
    "git.stage": ShortcutDef(
        id="git.stage",
        name="Stage",
        default_key="Ctrl+Shift+S",
        category=ShortcutCategory.GIT,
        description="Stage selected files",
    ),
    "git.unstage": ShortcutDef(
        id="git.unstage",
        name="Unstage",
        default_key="Ctrl+Shift+U",
        category=ShortcutCategory.GIT,
        description="Unstage selected files",
    ),
    "git.discard": ShortcutDef(
        id="git.discard",
        name="Discard Changes",
        default_key="Ctrl+Shift+D",
        category=ShortcutCategory.GIT,
        description="Discard local changes",
    ),
    # Branch operations
    "branch.new": ShortcutDef(
        id="branch.new",
        name="New Branch",
        default_key="Ctrl+Shift+N",
        category=ShortcutCategory.BRANCH,
        description="Create a new branch",
    ),
    "branch.checkout": ShortcutDef(
        id="branch.checkout",
        name="Checkout Branch",
        default_key="Ctrl+Shift+C",
        category=ShortcutCategory.BRANCH,
        description="Switch to another branch",
    ),
    "branch.merge": ShortcutDef(
        id="branch.merge",
        name="Merge Branch",
        default_key="Ctrl+Shift+M",
        category=ShortcutCategory.BRANCH,
        description="Merge a branch",
    ),
    # Merge editor
    "merge.accept_left": ShortcutDef(
        id="merge.accept_left",
        name="Accept Left",
        default_key="Ctrl+1",
        category=ShortcutCategory.MERGE,
        description="Accept changes from left side",
    ),
    "merge.accept_right": ShortcutDef(
        id="merge.accept_right",
        name="Accept Right",
        default_key="Ctrl+2",
        category=ShortcutCategory.MERGE,
        description="Accept changes from right side",
    ),
    "merge.accept_both": ShortcutDef(
        id="merge.accept_both",
        name="Accept Both",
        default_key="Ctrl+3",
        category=ShortcutCategory.MERGE,
        description="Accept both changes",
    ),
    "merge.next_conflict": ShortcutDef(
        id="merge.next_conflict",
        name="Next Conflict",
        default_key="Ctrl+]",
        category=ShortcutCategory.MERGE,
        description="Jump to next conflict",
    ),
    "merge.prev_conflict": ShortcutDef(
        id="merge.prev_conflict",
        name="Previous Conflict",
        default_key="Ctrl+[",
        category=ShortcutCategory.MERGE,
        description="Jump to previous conflict",
    ),
    "merge.save": ShortcutDef(
        id="merge.save",
        name="Save Merge",
        default_key="Ctrl+S",
        category=ShortcutCategory.MERGE,
        description="Save merge result",
    ),
    # Navigation
    "nav.next_tab": ShortcutDef(
        id="nav.next_tab",
        name="Next Tab",
        default_key="Ctrl+Tab",
        category=ShortcutCategory.NAVIGATION,
        description="Switch to next tab",
    ),
    "nav.prev_tab": ShortcutDef(
        id="nav.prev_tab",
        name="Previous Tab",
        default_key="Ctrl+Shift+Tab",
        category=ShortcutCategory.NAVIGATION,
        description="Switch to previous tab",
    ),
    "nav.go_to_line": ShortcutDef(
        id="nav.go_to_line",
        name="Go to Line",
        default_key="Ctrl+G",
        category=ShortcutCategory.NAVIGATION,
        description="Jump to a specific line",
    ),
    # Help
    "help.show": ShortcutDef(
        id="help.show",
        name="Show Help",
        default_key="F1",
        category=ShortcutCategory.HELP,
        description="Open help documentation",
    ),
}


class ShortcutManager:
    """
    Manages keyboard shortcuts with persistence.

    Shortcuts are stored in QSettings and can be customized by the user.
    """

    def __init__(self):
        self._custom_shortcuts: dict[str, str] = {}
        self._load_custom_shortcuts()

    @staticmethod
    def _s() -> QSettings:
        """Return a fresh QSettings instance (avoids C++ lifetime issues in tests)."""
        return QSettings()

    def _load_custom_shortcuts(self) -> None:
        """Load custom shortcuts from settings."""
        s = self._s()
        for shortcut_id in DEFAULT_SHORTCUTS:
            custom = s.value(f"shortcuts/{shortcut_id}")
            if custom is not None:
                self._custom_shortcuts[shortcut_id] = custom

    def get_shortcut(self, action_id: str) -> str:
        """
        Get the shortcut for an action.

        Args:
            action_id: Action identifier (e.g., 'file.open')

        Returns:
            Shortcut string (e.g., 'Ctrl+O') or empty string if not found
        """
        # Check for custom shortcut first
        if action_id in self._custom_shortcuts:
            return self._custom_shortcuts[action_id]

        # Fall back to default
        if action_id in DEFAULT_SHORTCUTS:
            return DEFAULT_SHORTCUTS[action_id].default_key

        return ""

    def set_shortcut(self, action_id: str, shortcut: str) -> None:
        """
        Set a custom shortcut for an action.

        Args:
            action_id: Action identifier
            shortcut: New shortcut string
        """
        if action_id not in DEFAULT_SHORTCUTS:
            return

        default = DEFAULT_SHORTCUTS[action_id].default_key

        if shortcut == default:
            # Remove custom shortcut if it matches default
            self._custom_shortcuts.pop(action_id, None)
            self._s().remove(f"shortcuts/{action_id}")
        else:
            self._custom_shortcuts[action_id] = shortcut
            self._s().setValue(f"shortcuts/{action_id}", shortcut)

    def reset_shortcut(self, action_id: str) -> str:
        """
        Reset a shortcut to its default value.

        Args:
            action_id: Action identifier

        Returns:
            The default shortcut value
        """
        self._custom_shortcuts.pop(action_id, None)
        self._s().remove(f"shortcuts/{action_id}")

        if action_id in DEFAULT_SHORTCUTS:
            return DEFAULT_SHORTCUTS[action_id].default_key
        return ""

    def reset_all_shortcuts(self) -> None:
        """Reset all shortcuts to their default values."""
        for action_id in DEFAULT_SHORTCUTS:
            self._s().remove(f"shortcuts/{action_id}")
        self._custom_shortcuts.clear()

    def get_all_shortcuts(self) -> dict[str, tuple[ShortcutDef, str]]:
        """
        Get all shortcuts with their definitions and current values.

        Returns:
            Dictionary mapping action IDs to (definition, current_value) tuples
        """
        result = {}
        for action_id, defn in DEFAULT_SHORTCUTS.items():
            current = self.get_shortcut(action_id)
            result[action_id] = (defn, current)
        return result

    def get_shortcuts_by_category(self) -> dict[ShortcutCategory, list[tuple[ShortcutDef, str]]]:
        """
        Get shortcuts organized by category.

        Returns:
            Dictionary mapping categories to lists of (definition, current_value) tuples
        """
        result: dict[ShortcutCategory, list[tuple[ShortcutDef, str]]] = {}

        for action_id, defn in DEFAULT_SHORTCUTS.items():
            current = self.get_shortcut(action_id)
            if defn.category not in result:
                result[defn.category] = []
            result[defn.category].append((defn, current))

        return result

    def get_default_shortcut(self, action_id: str) -> str:
        """
        Get the default shortcut for an action.

        Args:
            action_id: Action identifier

        Returns:
            Default shortcut string
        """
        if action_id in DEFAULT_SHORTCUTS:
            return DEFAULT_SHORTCUTS[action_id].default_key
        return ""

    def is_key_used(self, key: str, exclude_id: str | None = None) -> str | None:
        """
        Check if a shortcut key is already in use.

        Args:
            key: Shortcut key to check
            exclude_id: Action ID to exclude from check

        Returns:
            Action ID using this key, or None if not in use
        """
        if not key:
            return None

        for action_id in DEFAULT_SHORTCUTS:
            if action_id != exclude_id and self.get_shortcut(action_id) == key:
                return action_id

        return None

    # Alias for compatibility
    def is_shortcut_in_use(self, shortcut: str, exclude_action: str | None = None) -> str | None:
        """Alias for is_key_used for API compatibility."""
        return self.is_key_used(shortcut, exclude_action)


# Global instance
_shortcut_manager: ShortcutManager | None = None


def get_shortcut_manager() -> ShortcutManager:
    """
    Get the global ShortcutManager instance.

    Returns:
        ShortcutManager singleton
    """
    global _shortcut_manager
    if _shortcut_manager is None:
        _shortcut_manager = ShortcutManager()
    return _shortcut_manager


def get_shortcut(action_id: str) -> str:
    """
    Convenience function to get a shortcut.

    Args:
        action_id: Action identifier

    Returns:
        Shortcut string
    """
    return get_shortcut_manager().get_shortcut(action_id)
