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
Git operations managers.

This package contains specialized manager classes that handle specific
Git functionality. The GitWrapper class acts as a facade, delegating
to these managers while maintaining API compatibility.

Architecture:
    GitWrapper (Facade)
    ├── GitStatusManager - Status and staging operations
    ├── GitBranchManager - Branch operations
    ├── GitCommitManager - Commit operations
    ├── GitRemoteManager - Remote and fetch operations
    │   └── GitPushManager - Push operations
    ├── GitDiffManager - Diff operations
    ├── GitStashManager - Stash operations
    ├── GitMergeManager - Merge and conflict operations
    ├── GitCherryPickManager - Cherry-pick and revert operations
    ├── GitRebaseManager - Rebase operations
    │   └── GitInteractiveRebaseExecutor - Interactive rebase execution
    ├── GitFileManager - File content and history operations
    └── GitTagManager - Tag operations

Utilities:
    utils.py - Shared utilities (log_git_operation decorator, etc.)
"""

from pygitmerge.core.git.branch_manager import GitBranchManager
from pygitmerge.core.git.cherrypick_manager import GitCherryPickManager
from pygitmerge.core.git.commit_manager import GitCommitManager
from pygitmerge.core.git.diff_manager import GitDiffManager
from pygitmerge.core.git.file_manager import GitFileManager
from pygitmerge.core.git.interactive_rebase_executor import GitInteractiveRebaseExecutor
from pygitmerge.core.git.merge_manager import GitMergeManager
from pygitmerge.core.git.push_manager import GitPushManager
from pygitmerge.core.git.rebase_manager import GitRebaseManager
from pygitmerge.core.git.remote_manager import GitRemoteManager
from pygitmerge.core.git.stash_manager import GitStashManager
from pygitmerge.core.git.status_manager import GitStatusManager
from pygitmerge.core.git.tag_manager import GitTagManager
from pygitmerge.core.git.utils import log_git_operation

__all__ = [
    "GitBranchManager",
    "GitCherryPickManager",
    "GitCommitManager",
    "GitDiffManager",
    "GitFileManager",
    "GitInteractiveRebaseExecutor",
    "GitMergeManager",
    "GitPushManager",
    "GitRebaseManager",
    "GitRemoteManager",
    "GitStashManager",
    "GitStatusManager",
    "GitTagManager",
    "log_git_operation",
]
