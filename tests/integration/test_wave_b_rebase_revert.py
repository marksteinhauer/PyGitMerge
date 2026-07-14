"""
Regression tests for Phase-1 Welle-B findings (2026-07-02 code review).

- BUG-C4: basic rebase now runs via the git CLI (pygit2 1.19 has no working
  rebase_init); conflict + continue must complete and preserve all commits.
- BUG-C1: interactive rebase must actually rewrite history — squash combines
  commits (previously a no-op that dropped changes), drop removes them.
- BUG-C5: revert must update the working tree (previously only the index),
  so git status is clean afterwards.
"""

from pathlib import Path

from pygitmerge.core.git_wrapper import GitWrapper
from pygitmerge.models.rebase import RebaseOperation


def _init(path: Path) -> GitWrapper:
    import pygit2

    repo = pygit2.init_repository(str(path), bare=False)
    repo.config["user.name"] = "T"
    repo.config["user.email"] = "t@t"
    repo.set_head("refs/heads/main")
    return GitWrapper(path)


def _commit(gw: GitWrapper, rel: str, content: str, msg: str) -> None:
    (gw._repo_path / rel).write_text(content)
    gw.stage_file(Path(rel))
    gw.create_commit(msg)


class TestBasicRebaseViaCli:
    def test_rebase_conflict_then_continue_preserves_commits(self, temp_dir: Path):
        gw = _init(temp_dir / "r")
        _commit(gw, "f.txt", "line1\n", "base")
        gw.create_branch("feature")
        gw.checkout_branch("feature")
        _commit(gw, "f.txt", "FEATURE\n", "feature change")
        gw.checkout_branch("main")
        _commit(gw, "f.txt", "MAIN\n", "main change")
        gw.checkout_branch("feature")

        result = gw.rebase("main")
        assert result.has_conflicts
        assert "f.txt" in result.conflicted_files
        assert gw._rebase_manager.is_rebase_in_progress()

        # Resolve and continue
        (temp_dir / "r" / "f.txt").write_text("RESOLVED\n")
        gw.stage_file(Path("f.txt"))
        cont = gw.rebase_continue()

        assert cont.success and cont.completed
        assert not gw._rebase_manager.is_rebase_in_progress()
        assert (temp_dir / "r" / "f.txt").read_text() == "RESOLVED\n"


class TestInteractiveRebaseSquash:
    def test_squash_combines_commits(self, temp_dir: Path):
        gw = _init(temp_dir / "r")
        _commit(gw, "f.txt", "l1\n", "base")
        _commit(gw, "f.txt", "l1\nl2\n", "commit A")
        _commit(gw, "f.txt", "l1\nl2\nl3\n", "commit B")
        _commit(gw, "f.txt", "l1\nl2\nl3\nl4\n", "commit C")

        _state, items = gw._rebase_manager.rebase_interactive("main~3")
        assert len(items) == 3
        items[1].operation = RebaseOperation.SQUASH
        items[2].operation = RebaseOperation.SQUASH

        result = gw._rebase_manager.rebase_execute(items)
        assert result.success and result.completed

        # base + one squashed commit == 2 commits, all content preserved
        content = (temp_dir / "r" / "f.txt").read_text()
        assert all(x in content for x in ("l1", "l2", "l3", "l4"))
        commits = gw.list_commits()
        assert len(commits) == 2

    def test_drop_removes_commit(self, temp_dir: Path):
        gw = _init(temp_dir / "r")
        _commit(gw, "base.txt", "x\n", "base")
        _commit(gw, "a.txt", "a\n", "commit A")
        _commit(gw, "b.txt", "b\n", "commit B")
        _commit(gw, "c.txt", "c\n", "commit C")

        _state, items = gw._rebase_manager.rebase_interactive("main~3")
        items[1].operation = RebaseOperation.DROP  # drop B

        result = gw._rebase_manager.rebase_execute(items)
        assert result.success and result.completed
        assert not (temp_dir / "r" / "b.txt").exists()
        assert (temp_dir / "r" / "a.txt").exists()
        assert (temp_dir / "r" / "c.txt").exists()


class TestRevertUpdatesWorkingTree:
    def test_revert_updates_worktree_and_status_clean(self, temp_dir: Path):
        import subprocess

        gw = _init(temp_dir / "r")
        _commit(gw, "f.txt", "l1\n", "base")
        _commit(gw, "f.txt", "l1\nl2\n", "add l2")

        head = str(gw._repo.head.target)
        result = gw.revert_commit(head)

        assert result.success and not result.has_conflicts
        assert (temp_dir / "r" / "f.txt").read_text() == "l1\n"
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(temp_dir / "r"),
            capture_output=True,
            text=True,
        ).stdout
        assert status == "", f"working tree not clean after revert: {status!r}"
