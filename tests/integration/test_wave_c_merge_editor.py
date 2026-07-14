"""
Regression tests for Phase-1 Welle-C findings (merge editor, 2026-07-02).

- BUG-M1: auto-resolving 2+ trivial conflicts in one file must not corrupt it.
- BUG-M5: diff3/zdiff3 conflict style — the base section must not leak into the
  parsed "ours" content.
- BUG-M6: saving must preserve the file's original EOL style and final newline.
"""

from pygitmerge.core.conflict_resolver import ConflictResolver
from pygitmerge.ui.merge_editor_components.models import parse_conflict_file
from pygitmerge.utils.text_io import (
    detect_eol,
    encode_preserving_eol,
    has_final_newline,
)


class TestAutoResolveMultipleTrivial:
    def test_two_trivial_conflicts_resolve_cleanly(self):
        content = (
            "top line\n"
            "<<<<<<< HEAD\nsame1\n=======\nsame1\n>>>>>>> branch\n"
            "middle line\n"
            "<<<<<<< HEAD\nsame2\n=======\nsame2\n>>>>>>> branch\n"
            "bottom line\n"
        )
        resolved, _markers = ConflictResolver().auto_resolve(content)
        assert resolved == "top line\nsame1\nmiddle line\nsame2\nbottom line\n"


class TestDiff3Parsing:
    def test_base_section_excluded(self):
        content = (
            "top\n"
            "<<<<<<< HEAD\nours line\n"
            "||||||| base\nbase line\n"
            "=======\ntheirs line\n"
            ">>>>>>> branch\n"
            "bottom\n"
        )
        current_text, incoming_text, *_ = parse_conflict_file(content)
        assert "base line" not in current_text
        assert "|||||||" not in current_text
        assert "ours line" in current_text
        assert "theirs line" in incoming_text


class TestEolPreservation:
    def test_crlf_with_final_newline_roundtrips(self):
        raw = b"line1\r\nline2\r\nline3\r\n"
        out = encode_preserving_eol(
            "line1\nline2\nline3\n", detect_eol(raw), has_final_newline(raw)
        )
        assert out == raw

    def test_missing_final_newline_preserved(self):
        raw = b"a\r\nb"
        out = encode_preserving_eol("a\nb", detect_eol(raw), has_final_newline(raw))
        assert out == raw

    def test_lf_unchanged(self):
        raw = b"x\ny\n"
        out = encode_preserving_eol("x\ny\n", detect_eol(raw), has_final_newline(raw))
        assert out == raw
