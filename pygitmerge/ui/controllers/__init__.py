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
UI Controllers package.

Contains controllers for handling UI events and coordinating between
views and the git wrapper. Controllers are decoupled from MainWindow
through the MainWindowProtocol interface.

Controllers:
- ChangesController: stage, unstage, commit, conflict restore, gitignore, timestamp
- GitOperationsController: fetch, pull, push, stash, remote management
- BranchController: branch create, delete, rename, publish, upstream
- TagController: tag checkout, create, delete, push, fetch
- CherryPickController: cherry-pick, continue, abort
- MergeRebaseController: merge, rebase (interactive, onto), continue, abort
- FileOperationsController: stage, unstage, discard, delete, stash file
- CommitController: commit created, revert, reset, edit message
- ConflictController: resolve conflict, conflict resolved, merge editor
- CheckoutController: branch checkout, commit checkout
- ViewCompareController: view file, compare commits/files, file history, file merge
- UpstreamRebaseController: upstream rebase detection and resolution
"""

from pygitmerge.ui.controllers.branch_controller import BranchController
from pygitmerge.ui.controllers.changes_controller import ChangesController
from pygitmerge.ui.controllers.checkout_controller import CheckoutController
from pygitmerge.ui.controllers.cherry_pick_controller import CherryPickController
from pygitmerge.ui.controllers.commit_controller import CommitController
from pygitmerge.ui.controllers.conflict_controller import ConflictController
from pygitmerge.ui.controllers.file_operations_controller import FileOperationsController
from pygitmerge.ui.controllers.git_operations_controller import GitOperationsController
from pygitmerge.ui.controllers.merge_rebase_controller import MergeRebaseController
from pygitmerge.ui.controllers.protocols import MainWindowProtocol
from pygitmerge.ui.controllers.tag_controller import TagController
from pygitmerge.ui.controllers.upstream_rebase_controller import UpstreamRebaseController
from pygitmerge.ui.controllers.view_compare_controller import ViewCompareController

__all__ = [
    "BranchController",
    "ChangesController",
    "CheckoutController",
    "CherryPickController",
    "CommitController",
    "ConflictController",
    "FileOperationsController",
    "GitOperationsController",
    "MainWindowProtocol",
    "MergeRebaseController",
    "TagController",
    "UpstreamRebaseController",
    "ViewCompareController",
]
