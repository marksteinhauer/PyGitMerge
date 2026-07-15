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
UI Worker modules.

This package contains Qt-specific wrapper classes that provide
signal-based interfaces to pure Python core modules.
"""

from pygitmerge.ui.workers.qt_content_search_worker import QtContentSearchWorker
from pygitmerge.ui.workers.qt_diff_loader import QtAsyncDiffLoader
from pygitmerge.ui.workers.qt_event_wrapper import QtGitEventEmitter, get_qt_git_events
from pygitmerge.ui.workers.qt_timestamp_worker import QtTimestampAnalysisWorker

__all__ = [
    "QtAsyncDiffLoader",
    "QtContentSearchWorker",
    "QtGitEventEmitter",
    "QtTimestampAnalysisWorker",
    "get_qt_git_events",
]
