# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""GitFlow utilities for branch type detection and visualization."""

import logging

logger = logging.getLogger(__name__)


def detect_branch_type(branch_name: str) -> dict[str, str]:
    """
    Detect GitFlow branch type from branch name.

    Args:
        branch_name: Name of the branch

    Returns:
        Dict with keys:
            - type: Branch type (main, develop, feature, hotfix, release, bugfix, other)
            - icon: Unicode emoji icon for the branch type
            - color: Suggested color for visualization
    """
    # Remove remote prefix if present (e.g., "origin/main" -> "main")
    # But keep GitFlow prefixes (e.g., "feature/login" stays as-is)
    # Common remote names: origin, upstream, github, gitlab, etc.
    remote_prefixes = ("origin/", "upstream/", "github/", "gitlab/", "bitbucket/")
    local_name = branch_name
    for prefix in remote_prefixes:
        if branch_name.startswith(prefix):
            local_name = branch_name[len(prefix) :]
            break

    # Main branches
    if local_name in ("main", "master"):
        return {"type": "main", "icon": "⭐", "color": "#FFD700"}

    # Develop branch
    if local_name == "develop" or local_name == "development":
        return {"type": "develop", "icon": "🔧", "color": "#2196F3"}

    # Feature branches
    if local_name.startswith("feature/") or local_name.startswith("feat/"):
        return {"type": "feature", "icon": "✨", "color": "#4CAF50"}

    # Hotfix branches
    if local_name.startswith("hotfix/"):
        return {"type": "hotfix", "icon": "🔥", "color": "#F44336"}

    # Release branches
    if local_name.startswith("release/"):
        return {"type": "release", "icon": "🚀", "color": "#9C27B0"}

    # Bugfix branches
    if local_name.startswith("bugfix/") or local_name.startswith("fix/"):
        return {"type": "bugfix", "icon": "🐛", "color": "#FF9800"}

    # Default for unknown types
    return {"type": "other", "icon": "📌", "color": "#757575"}


def format_branch_info(
    branch_name: str, is_remote: bool = False, ahead: int = 0, behind: int = 0
) -> dict[str, str | int]:
    """
    Format branch information with type detection and remote indicators.

    Args:
        branch_name: Name of the branch
        is_remote: Whether this is a remote branch
        ahead: Number of commits ahead of upstream (for remote tracking)
        behind: Number of commits behind upstream (for remote tracking)

    Returns:
        Dict with branch information including name, type, icon, indicators, and ahead/behind counts
    """
    branch_type_info = detect_branch_type(branch_name)

    return {
        "name": branch_name,
        "type": branch_type_info["type"],
        "icon": branch_type_info["icon"],
        "color": branch_type_info["color"],
        "is_remote": is_remote,
        "ahead": ahead,
        "behind": behind,
    }


def format_branch_from_model(branch: "Branch") -> dict[str, str | int]:  # noqa: F821
    """
    Format branch information from a Branch model object.

    Args:
        branch: Branch model object from pygitmerge.models.repository

    Returns:
        Dict with complete branch information
    """
    return format_branch_info(
        branch_name=branch.name,
        is_remote=branch.is_remote,
        ahead=branch.ahead,
        behind=branch.behind,
    )
