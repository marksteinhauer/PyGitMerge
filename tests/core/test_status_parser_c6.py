"""
Regression tests for BUG-C6: git status --porcelain=v2 parsing of renamed
entries and non-ASCII (umlaut) filenames.
"""

from pathlib import Path

from pygitmerge.core.git_cli_parser import GitOutputParser


def test_rename_entry_does_not_leak_score_into_path():
    """A "2" (rename) line has an extra <X><score> field before the path."""
    unstaged, staged = [], []
    # 2 R. N... 100644 100644 100644 <h1> <h2> R100 newname.txt\toldname.txt
    line = "2 R. N... 100644 100644 100644 1111111 2222222 R100 neu name.txt\talt name.txt"
    GitOutputParser.parse_changed_entry(line, unstaged, staged)

    assert len(staged) == 1
    assert str(staged[0].path) == "neu name.txt"
    assert not str(staged[0].path).startswith("R100")


def test_ordinary_entry_path_unchanged():
    """An ordinary "1" line still parses its path at the right position."""
    unstaged, staged = [], []
    line = "1 .M N... 100644 100644 100644 1111111 2222222 file.txt"
    GitOutputParser.parse_changed_entry(line, unstaged, staged)

    assert len(unstaged) == 1
    assert str(unstaged[0].path) == "file.txt"


def test_umlaut_path_passthrough():
    """With core.quotepath=off the backend passes UTF-8 paths literally."""
    unstaged, staged, untracked, conflicted = [], [], [], []
    GitOutputParser.parse_status_line(
        "? ä ö.txt", unstaged, staged, untracked, conflicted
    )
    assert untracked == [Path("ä ö.txt")]
