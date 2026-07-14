"""
Regression tests for Phase-1 Welle-D findings (fetch pipeline, 2026-07-02).

- BUG-F1: a specific (non-origin) remote is actually fetched.
- BUG-F2: a fast-forward of an existing remote branch is reported as an update,
  not "Already up to date".
- BUG-F4: prune actually removes stale remote-tracking branches.
"""

import subprocess
from pathlib import Path

import pygit2

from pygitmerge.core.git_wrapper import GitWrapper


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True)


def _seed_remote_and_clone(tmp: Path):
    remote = tmp / "remote.git"
    pygit2.init_repository(str(remote), bare=True)

    work = tmp / "work"
    pygit2.init_repository(str(work), bare=False)
    _git(work, "config", "user.email", "t@t")
    _git(work, "config", "user.name", "t")
    _git(work, "checkout", "-b", "main")
    (work / "f.txt").write_text("a\n")
    _git(work, "add", ".")
    _git(work, "commit", "-m", "c1")
    _git(work, "remote", "add", "origin", str(remote))
    _git(work, "push", "origin", "main")

    client = tmp / "client"
    _git(tmp, "clone", str(remote), str(client))
    _git(client, "config", "user.email", "t@t")
    _git(client, "config", "user.name", "t")
    return remote, work, client


class TestFetchReportsUpdates:
    def test_fast_forward_is_reported_as_update(self, temp_dir: Path):
        _remote, work, client = _seed_remote_and_clone(temp_dir)
        # Advance origin/main.
        (work / "f.txt").write_text("a\nb\n")
        _git(work, "commit", "-am", "c2")
        _git(work, "push", "origin", "main")

        gw = GitWrapper(client)
        result = gw.fetch("origin")

        assert result.has_updates
        assert "refs/remotes/origin/main" in result.updated_refs
        assert result.summary != "Already up to date"


class TestFetchSpecificRemote:
    def test_fetch_uses_named_remote(self, temp_dir: Path):
        remote, _work, client = _seed_remote_and_clone(temp_dir)
        # Add a second remote name pointing at the same bare repo.
        _git(client, "remote", "rename", "origin", "upstream")

        gw = GitWrapper(client)
        # Must not raise "Remote 'origin' not found".
        result = gw.fetch("upstream")
        assert result.remote == "upstream"


class TestFetchPrune:
    def test_prune_removes_stale_branch(self, temp_dir: Path):
        _remote, work, client = _seed_remote_and_clone(temp_dir)
        _git(work, "branch", "feature")
        _git(work, "push", "origin", "feature")

        gw = GitWrapper(client)
        gw.fetch("origin")  # get origin/feature locally
        assert "refs/remotes/origin/feature" in list(pygit2.Repository(str(client)).references)

        _git(work, "push", "origin", "--delete", "feature")
        result = gw.fetch("origin", prune=True)

        assert "refs/remotes/origin/feature" in result.deleted_refs
        assert "refs/remotes/origin/feature" not in list(
            pygit2.Repository(str(client)).references
        )
