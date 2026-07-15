# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Date formatting utilities for PyGitMerge."""

from collections.abc import Callable
from datetime import datetime, timezone

# Threshold cascade: (max_seconds, divisor, singular, plural)
_THRESHOLDS = [
    (60, 1, "just now", "just now"),
    (3600, 60, "{count} minute(s) ago", "{count} minute(s) ago"),
    (86400, 3600, "{count} hour(s) ago", "{count} hour(s) ago"),
    (604800, 86400, "{count} day(s) ago", "{count} day(s) ago"),
    (2592000, 604800, "{count} week(s) ago", "{count} week(s) ago"),
    (31536000, 2592000, "{count} month(s) ago", "{count} month(s) ago"),
]


def format_relative_date(
    timestamp: datetime,
    tr: Callable[[str], str] | None = None,
) -> str:
    """Format a datetime as a human-readable relative time string.

    Args:
        timestamp: The datetime to format.
        tr: Optional translation function (e.g. self.tr).
            If None, returns English strings.

    Returns:
        Relative time string like "just now", "5 minute(s) ago", etc.
    """
    if tr is None:
        tr = _identity

    # Handle timezone-aware vs naive datetimes
    if timestamp.tzinfo is not None:
        now = datetime.now(timezone.utc)
        timestamp = timestamp.astimezone(timezone.utc)
    else:
        now = datetime.now()

    seconds = (now - timestamp).total_seconds()

    # NOTE: elif chain intentional — threshold cascade for time ranges (reviewed 2026-02)
    for max_sec, divisor, template, _ in _THRESHOLDS:
        if seconds < max_sec:
            if divisor == 1:
                return tr("just now")
            count = int(seconds / divisor)
            return tr(template).format(count=count)

    # > 1 year
    years = int(seconds / 31536000)
    return tr("{count} year(s) ago").format(count=years)


def format_absolute_date(timestamp: datetime, fmt: str = "%Y-%m-%d %H:%M") -> str:
    """Format a datetime as an exact local date/time string.

    Complements :func:`format_relative_date` for the "when exactly did this
    happen?" case: relative labels are quick to scan but useless for pinning a
    date (BUG-U18). Timezone-aware timestamps are converted to local time.
    """
    if timestamp.tzinfo is not None:
        timestamp = timestamp.astimezone()
    return timestamp.strftime(fmt)


def _identity(s: str) -> str:
    return s
