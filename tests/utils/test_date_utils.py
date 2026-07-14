"""Tests for date formatting utilities."""

from datetime import datetime, timezone

from pygitmerge.utils.date_utils import format_absolute_date


def test_absolute_date_naive():
    dt = datetime(2026, 6, 29, 14, 32, 0)
    assert format_absolute_date(dt) == "2026-06-29 14:32"


def test_absolute_date_custom_format():
    dt = datetime(2026, 1, 5, 9, 7, 0)
    assert format_absolute_date(dt, fmt="%d.%m.%Y %H:%M") == "05.01.2026 09:07"


def test_absolute_date_aware_is_localized():
    # Just ensure a tz-aware timestamp does not raise and yields the pattern.
    dt = datetime(2026, 6, 29, 14, 32, 0, tzinfo=timezone.utc)
    out = format_absolute_date(dt)
    assert len(out) == len("2026-06-29 14:32")
    assert out[4] == "-" and out[13] == ":"
