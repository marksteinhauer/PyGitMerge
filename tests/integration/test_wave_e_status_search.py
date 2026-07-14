"""
Regression tests for Phase-1 Welle-E findings (2026-07-02 code review).

- BUG-C11: files that merely contain conflict-marker text must NOT be shown as
  CONFLICTED (and thus become unstageable) when no merge/rebase/cherry-pick is
  in progress.
- BUG-U12: an active commit-list search must survive a refresh.
"""

from datetime import datetime
from pathlib import Path

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.repository import Author, Commit


def _init(path: Path) -> GitWrapper:
    import pygit2

    repo = pygit2.init_repository(str(path), bare=False)
    repo.config["user.name"] = "T"
    repo.config["user.email"] = "t@t"
    repo.set_head("refs/heads/main")
    return GitWrapper(path)


class TestConflictMarkerHeuristicGating:
    def test_marker_file_not_flagged_without_merge(self, temp_dir: Path):
        gw = _init(temp_dir / "r")
        (temp_dir / "r" / "readme.md").write_text("init\n")
        gw.stage_file(Path("readme.md"))
        gw.create_commit("base")

        # A doc that talks about git conflict markers — no merge in progress.
        (temp_dir / "r" / "doc.md").write_text(
            "How to resolve:\n<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> branch\n"
        )
        status = gw.get_working_directory_status()

        untracked = [str(p) for p in status.untracked_files]
        conflicted = [str(c.path) for c in status.conflicted_files]
        assert "doc.md" in untracked
        assert "doc.md" not in conflicted
        assert not gw.is_merge_in_progress()


class TestCommitSearchSurvivesRefresh:
    def _commits(self, n: int):
        out = []
        for i in range(n):
            a = Author(
                name=f"A{i}", email=f"a{i}@x", timestamp=datetime(2026, 1, 1, 12, i, 0)
            )
            out.append(
                Commit(
                    sha=f"{i:040d}",
                    author=a,
                    committer=a,
                    message=("fix bug" if i == 0 else f"feature {i}"),
                    tree_sha="b" * 40,
                )
            )
        return out

    def test_search_filter_preserved_on_set_commits(self, qtbot=None):
        from PyQt6.QtWidgets import QApplication

        from pygitmerge.ui.commit_view import CommitView

        app = QApplication.instance() or QApplication([])
        view = CommitView()
        commits = self._commits(5)
        view.set_commits(commits)

        # Apply a search that matches exactly one commit.
        view._on_search_changed("fix")
        assert view.commit_table.rowCount() == 1

        # A refresh (new set_commits) must keep the filter applied.
        view.set_commits(commits)
        assert view.commit_table.rowCount() == 1
        app.processEvents()
