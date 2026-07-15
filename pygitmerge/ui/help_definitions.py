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
Help definitions for PyGitMerge UI elements.

Centralized definitions for tooltips, help topics, and contextual help content.
Used by RichTooltip, HelpButton, and other help-related components.

All strings are translatable via QApplication.translate().
"""

from dataclasses import dataclass

from PyQt6.QtWidgets import QApplication


def _tr(text: str) -> str:
    """Translate a help definition string.

    This function is called at runtime to get the translated string.
    """
    return QApplication.translate("HelpDefinitions", text)


@dataclass
class HelpDefinition:
    """Definition for contextual help on a UI element.

    Attributes:
        title: Short title for the element (translation key)
        description: Longer description of what it does (translation key)
        shortcut: Keyboard shortcut (if any)
        help_topic: Path to detailed documentation
        tips: Optional list of quick tips (translation keys)
    """

    _title: str
    _description: str
    shortcut: str | None = None
    help_topic: str | None = None
    _tips: list[str] | None = None

    @property
    def title(self) -> str:
        """Get translated title."""
        return _tr(self._title)

    @property
    def description(self) -> str:
        """Get translated description."""
        return _tr(self._description)

    @property
    def tips(self) -> list[str] | None:
        """Get translated tips."""
        if self._tips is None:
            return None
        return [_tr(tip) for tip in self._tips]


# =============================================================================
# TOOLBAR BUTTONS
# =============================================================================

TOOLBAR_HELP = {
    "pullButton": HelpDefinition(
        _title="Pull",
        _description="Fetches new commits from the remote server and merges them into your current branch.",
        shortcut="Ctrl+Shift+L",
        help_topic="features/remote-operations",
        _tips=[
            "Pull regularly to avoid conflicts",
            "The merge editor helps with conflicts",
        ],
    ),
    "pushButton": HelpDefinition(
        _title="Push",
        _description="Sends your local commits to the remote server so others can see them.",
        shortcut="Ctrl+Shift+P",
        help_topic="features/remote-operations",
        _tips=[
            "Push after completing features",
            "Pull before pushing",
        ],
    ),
    "fetchButton": HelpDefinition(
        _title="Fetch",
        _description="Gets information about new commits from the remote without merging them. Safe to check.",
        shortcut=None,
        help_topic="features/remote-operations",
        _tips=[
            "Fetch is safe - it doesn't change anything locally",
            "Shows if you're behind the remote",
        ],
    ),
    "stashButton": HelpDefinition(
        _title="Stash",
        _description="Temporarily saves your uncommitted changes so you can switch branches.",
        shortcut="Ctrl+Shift+S",
        help_topic="features/stash",
        _tips=[
            "Perfect for quick branch switches",
            "Stash entries remain until you delete them",
        ],
    ),
    "mergeButton": HelpDefinition(
        _title="Merge",
        _description="Combines another branch into your current branch.",
        shortcut="Ctrl+Shift+M",
        help_topic="concepts/merging",
        _tips=[
            "Merge is safe - creates a merge commit",
            "The merge editor helps with conflicts",
        ],
    ),
    "rebaseButton": HelpDefinition(
        _title="Rebase",
        _description="Applies your commits onto another branch. Creates a clean, linear history.",
        shortcut=None,
        help_topic="best-practices/merge-vs-rebase",
        _tips=[
            "Never rebase already pushed branches!",
            "Ideal for feature branches before merging",
        ],
    ),
    "openButton": HelpDefinition(
        _title="Open Repository",
        _description="Opens a Git repository from your local filesystem.",
        shortcut="Ctrl+O",
        help_topic="concepts/repositories",
    ),
    "refreshButton": HelpDefinition(
        _title="Refresh",
        _description="Reloads the repository status. Useful when files changed outside PyGitMerge.",
        shortcut="F5",
        help_topic=None,
    ),
}

# =============================================================================
# BRANCH PANEL
# =============================================================================

BRANCH_PANEL_HELP = {
    "branchPanel": HelpDefinition(
        _title="Branches",
        _description="Shows all local and remote branches. Double-click to switch, right-click for more options.",
        help_topic="features/branches",
        _tips=[
            "The current branch is shown in bold",
            "Arrows show ahead/behind status",
        ],
    ),
    "createBranchButton": HelpDefinition(
        _title="Create Branch",
        _description="Creates a new branch from the current commit.",
        shortcut="Ctrl+B",
        help_topic="best-practices/branch-naming",
        _tips=[
            "Use descriptive names: feature/xyz",
            "Branches are cheap - use them often",
        ],
    ),
}

# =============================================================================
# CHANGES VIEW
# =============================================================================

CHANGES_VIEW_HELP = {
    "changesView": HelpDefinition(
        _title="Changes",
        _description="Shows all changed files. Stage files for the next commit.",
        shortcut="Ctrl+2",
        help_topic="features/changes-view",
    ),
    "stageAllButton": HelpDefinition(
        _title="Stage All",
        _description="Adds all changed files to the staging area.",
        help_topic="concepts/commits",
        _tips=["Review changes before staging"],
    ),
    "unstageAllButton": HelpDefinition(
        _title="Unstage All",
        _description="Removes all files from the staging area (changes are kept).",
        help_topic="concepts/commits",
    ),
    "commitButton": HelpDefinition(
        _title="Commit",
        _description="Saves the staged changes as a new commit.",
        shortcut="Ctrl+Enter",
        help_topic="best-practices/commit-messages",
        _tips=[
            "Write meaningful commit messages",
            "Commit often in small, logical units",
        ],
    ),
    "commitMessageInput": HelpDefinition(
        _title="Commit Message",
        _description="Describe WHY you made this change, not just WHAT.",
        help_topic="best-practices/commit-messages",
        _tips=[
            "First line: max 50 characters",
            "Format: type(scope): description",
        ],
    ),
}

# =============================================================================
# HISTORY VIEW
# =============================================================================

HISTORY_VIEW_HELP = {
    "historyView": HelpDefinition(
        _title="History",
        _description="The commit history as a graph. Shows all branches and merges.",
        shortcut="Ctrl+1",
        help_topic="features/history",
    ),
    "commitDetails": HelpDefinition(
        _title="Commit Details",
        _description="Shows all information about a commit: author, date, message, and changed files.",
        help_topic="concepts/commits",
    ),
}

# =============================================================================
# MERGE EDITOR
# =============================================================================

MERGE_EDITOR_HELP = {
    "mergeEditor": HelpDefinition(
        _title="Merge Editor",
        _description="Resolve conflicts visually: Left is your version, right is the other, middle is the result.",
        help_topic="features/merge-editor",
        _tips=[
            "Click arrows to accept changes",
            "You can also edit manually in the middle",
        ],
    ),
    "acceptLeftButton": HelpDefinition(
        _title="Accept Left",
        _description="Accepts the change from your branch (left).",
        help_topic="features/merge-editor",
    ),
    "acceptRightButton": HelpDefinition(
        _title="Accept Right",
        _description="Accepts the change from the other branch (right).",
        help_topic="features/merge-editor",
    ),
    "acceptBothButton": HelpDefinition(
        _title="Accept Both",
        _description="Accepts both changes one after another.",
        help_topic="features/merge-editor",
    ),
}

# =============================================================================
# ASSISTANT
# =============================================================================

# =============================================================================
# DIALOGS
# =============================================================================

DIALOG_HELP = {
    "rebaseDialog": HelpDefinition(
        _title="Rebase",
        _description="Applies your commits onto another branch. Creates a linear history.",
        help_topic="best-practices/merge-vs-rebase",
        _tips=[
            "Never rebase already pushed branches!",
            "Rebase before push, merge after push",
        ],
    ),
    "mergeDialog": HelpDefinition(
        _title="Merge",
        _description="Combines two branches. Creates a merge commit.",
        help_topic="concepts/merging",
        _tips=[
            "Merge is always safe",
            "The merge editor helps with conflicts",
        ],
    ),
    "cloneDialog": HelpDefinition(
        _title="Clone Repository",
        _description="Creates a local copy of a remote repository.",
        shortcut="Ctrl+Shift+C",
        help_topic="concepts/repositories",
    ),
    "upstreamRebaseDialog": HelpDefinition(
        _title="Upstream Rebase Detected",
        _description="Explains the situation when someone force-pushed the remote branch and shows resolution options.",
        help_topic="concepts/force-push",
        _tips=[
            "Always create a backup before making changes",
            "The safest option is 'Create backup, then accept remote'",
        ],
    ),
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================


def get_help_definition(widget_name: str) -> HelpDefinition | None:
    """Get help definition for a widget by name.

    Args:
        widget_name: The QObject name of the widget

    Returns:
        HelpDefinition or None if not found
    """
    # Search all definition dicts
    all_defs = [
        TOOLBAR_HELP,
        BRANCH_PANEL_HELP,
        CHANGES_VIEW_HELP,
        HISTORY_VIEW_HELP,
        MERGE_EDITOR_HELP,
        DIALOG_HELP,
    ]

    for defs in all_defs:
        if widget_name in defs:
            return defs[widget_name]

    return None


def get_all_help_topics() -> list[str]:
    """Get all unique help topics from definitions.

    Returns:
        List of help topic paths
    """
    topics = set()

    all_defs = [
        TOOLBAR_HELP,
        BRANCH_PANEL_HELP,
        CHANGES_VIEW_HELP,
        HISTORY_VIEW_HELP,
        MERGE_EDITOR_HELP,
        DIALOG_HELP,
    ]

    for defs in all_defs:
        for definition in defs.values():
            if definition.help_topic:
                topics.add(definition.help_topic)

    return sorted(topics)
