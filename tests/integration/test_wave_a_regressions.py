"""
Regression tests for Phase-1 Welle-A findings from the 2026-07-02 code review.

Covered:
- BUG-C2: non-fast-forward merge must NOT force-checkout and destroy unrelated
  uncommitted working-tree changes.
- BUG-C3: pull with conflicts must return path strings (no pydantic
  ValidationError) so the conflict UI can open instead of crashing.

The UI crash fixes (BUG-U2 cherry-pick menu, BUG-U3 reset dialog) are covered by
the widget tests; here we lock the data-integrity behaviour of the git core.
"""

from pathlib import Path

import pygit2

from pygitmerge.core.git_wrapper import GitWrapper


class TestMergePreservesUncommittedWork:
    """BUG-C2 — non-FF merge must not clobber unrelated uncommitted changes."""

    def test_non_ff_merge_keeps_unrelated_uncommitted_change(self, mock_repo: Path):
        gw = GitWrapper(mock_repo)

        # Base: two files on main
        (mock_repo / "shared.txt").write_text("line1\nline2\nline3\n")
        (mock_repo / "other.txt").write_text("base\n")
        gw.stage_file(Path("shared.txt"))
        gw.stage_file(Path("other.txt"))
        gw.create_commit("base")

        # feature changes shared.txt (non-overlapping with main's change)
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        (mock_repo / "shared.txt").write_text("line1\nFEATURE\nline3\n")
        gw.stage_file(Path("shared.txt"))
        gw.create_commit("feature change")

        # main changes a different region of shared.txt -> non-FF merge
        gw.checkout_branch("main")
        (mock_repo / "shared.txt").write_text("HEADER\nline1\nline2\nline3\n")
        gw.stage_file(Path("shared.txt"))
        gw.create_commit("main change")

        # User has UNRELATED uncommitted work in other.txt
        (mock_repo / "other.txt").write_text("USER_UNCOMMITTED_WORK\n")

        result = gw.merge("feature")

        assert result.success
        assert not result.has_conflicts
        # The whole point: the unrelated uncommitted change must survive.
        assert (mock_repo / "other.txt").read_text() == "USER_UNCOMMITTED_WORK\n"
        # And the merge result is actually in the working tree.
        assert "FEATURE" in (mock_repo / "shared.txt").read_text()
        assert "HEADER" in (mock_repo / "shared.txt").read_text()


class TestPullConflictsReturnPaths:
    """BUG-C3 — pull conflicts must be path strings, not IndexEntry tuples."""

    def _init_work_repo(self, path: Path) -> "GitWrapper":
        repo = pygit2.init_repository(str(path), bare=False)
        repo.config["user.name"] = "T"
        repo.config["user.email"] = "t@t"
        repo.set_head("refs/heads/main")
        return GitWrapper(path)

    def test_pull_with_conflict_returns_path_strings(self, temp_dir: Path):
        # Bare remote
        remote = temp_dir / "remote.git"
        pygit2.init_repository(str(remote), bare=True)

        # Work repo on 'main', add remote, seed + push
        work = temp_dir / "work"
        gw = self._init_work_repo(work)
        wrepo = pygit2.Repository(str(work))
        (work / "f.txt").write_text("original\n")
        gw.stage_file(Path("f.txt"))
        gw.create_commit("c1")
        wrepo.remotes.create("origin", str(remote))
        wrepo.remotes["origin"].push(["refs/heads/main:refs/heads/main"])

        # Second clone diverges the remote on the same line (via git CLI for
        # deterministic branch naming, independent of pygit2 clone quirks).
        import subprocess

        other = temp_dir / "other"

        def git(*args):
            subprocess.run(
                ["git", *args], cwd=str(other), check=True,
                capture_output=True, text=True,
            )

        subprocess.run(
            ["git", "clone", str(remote), str(other)], check=True,
            capture_output=True, text=True,
        )
        git("config", "user.name", "O")
        git("config", "user.email", "o@o")
        git("checkout", "main")
        (other / "f.txt").write_text("remote-change\n")
        git("commit", "-am", "remote c2")
        git("push", "origin", "main")

        # Local diverges on the same line -> pull must conflict
        (work / "f.txt").write_text("local-change\n")
        gw.stage_file(Path("f.txt"))
        gw.create_commit("local c2")

        result = gw.pull("origin", "main")

        # Must not crash; conflicts must be path strings.
        assert result.conflicts, "expected a conflict"
        assert all(isinstance(p, str) for p in result.conflicts)
        assert "f.txt" in result.conflicts
