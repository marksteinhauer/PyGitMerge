# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Helpers for reading/writing text while preserving line endings.

The merge editor normalises everything to ``\\n`` internally. Writing that back
verbatim rewrote every line of a CRLF file and dropped the trailing newline, so
git showed a whole-file diff / "No newline at end of file" after each save
(BUG-M6). These helpers capture a file's original EOL style and final-newline
state so the save can restore them.
"""

from __future__ import annotations


def detect_eol(raw: bytes) -> str:
    """Return the dominant end-of-line sequence in ``raw`` ("\\r\\n", "\\r" or "\\n")."""
    crlf = raw.count(b"\r\n")
    cr = raw.count(b"\r") - crlf  # lone CRs
    lf = raw.count(b"\n") - crlf  # lone LFs
    if crlf >= lf and crlf >= cr and crlf > 0:
        return "\r\n"
    if cr > lf and cr > 0:
        return "\r"
    return "\n"


def has_final_newline(raw: bytes) -> bool:
    """Whether ``raw`` ends with a newline character."""
    return raw.endswith(b"\n") or raw.endswith(b"\r")


def encode_preserving_eol(text: str, eol: str, final_newline: bool) -> bytes:
    """Encode ``text`` (which uses ``\\n``) back to bytes with the given EOL style.

    ``text`` is expected to be LF-separated (as produced by the editor). The
    result uses ``eol`` for every line break and ends with a trailing newline
    only if ``final_newline`` is True.
    """
    # Normalise any stray CRLF/CR in the editor output down to LF first.
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")

    had_trailing = normalized.endswith("\n")
    if had_trailing:
        normalized = normalized[:-1]

    body = normalized.replace("\n", eol)
    if final_newline:
        body += eol
    return body.encode("utf-8")
