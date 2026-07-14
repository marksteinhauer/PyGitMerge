"""Tests for git command output capture in the Git Commands Panel.

Verifies that:
1. generate_pygit2_output() produces output for ALL user-facing operations
2. CLI fallback methods store output via store_command_output()
3. The full decorator chain correctly passes stdout to event listeners
"""

import pytest

from pygitmerge.core.git.utils import generate_pygit2_output, is_internal_command
from pygitmerge.core.git_cli_executor import (
    clear_last_command_output,
    get_last_command_output,
    store_command_output,
)
from pygitmerge.core.git_events import get_git_events, reset_git_events


class TestGeneratePygit2Output:
    """Test that generate_pygit2_output produces output for all user operations."""

    # All user-facing op_names from @log_git_operation decorators
    # that should produce synthetic output (not internal/read-only)
    USER_OPERATIONS = [
        ("checkout", {"name": "main"}, "Switched to branch 'main'"),
        ("checkout_commit", {"commit_sha": "abc1234def"}, "HEAD is now at abc1234"),
        ("checkout_file", {"file_path": "test.py", "ref": "HEAD"}, "Updated 'test.py'"),
        ("branch_create", {"name": "feature"}, "Branch 'feature' created"),
        ("branch_delete", {"name": "old"}, "Deleted branch 'old'"),
        ("branch_rename", {"old_name": "old", "new_name": "new"}, "Renamed branch"),
        ("rename_branch_with_remote", {"old_name": "a", "new_name": "b"}, "Renamed branch"),
        ("delete_remote_branch", {"branch_name": "old", "remote_name": "origin"}, "Deleted remote"),
        ("publish_branch", {"branch_name": "feat", "remote_name": "origin"}, "published"),
        ("set_upstream", {"branch_name": "main", "upstream": "origin/main"}, "track"),
        ("unset_upstream", {"branch_name": "main"}, "Removed upstream"),
        ("stage", {"file_path": "test.py"}, "staged"),
        ("stage_all", {}, "All changes staged"),
        ("unstage", {"file_path": "test.py"}, "unstaged"),
        ("unstage_all", {}, "All changes unstaged"),
        ("discard", {"file_path": "test.py"}, "discarded"),
        ("delete_untracked", {"file_path": "test.py"}, "Deleted"),
        ("stage_resolved", {"file_path": "test.py"}, "resolved"),
        ("restore_conflict", {"file_path": "test.py"}, "Restored conflict"),
        ("commit", {"message": "fix bug"}, "Commit created"),
        ("reword_commit_message", {}, "message updated"),
        ("merge", {"branch": "develop"}, "Merged branch"),
        ("merge_abort", {}, "Merge aborted"),
        ("rebase", {"onto": "main"}, "Rebasing"),
        ("rebase_continue", {}, "continued"),
        ("rebase_abort", {}, "aborted"),
        ("rebase_skip", {}, "Skipped"),
        ("rebase_interactive", {"onto": "main"}, "Interactive rebase"),
        ("cherry_pick", {"commit_sha": "abc1234def"}, "Cherry-picked"),
        ("cherry_pick_continue", {}, "continued"),
        ("cherry_pick_abort", {}, "aborted"),
        ("revert", {"commit_sha": "abc1234def"}, "Reverted"),
        ("revert_abort", {}, "aborted"),
        ("stash_save", {"message": "WIP"}, "WIP"),
        ("stash_apply", {"index": 0}, "Applied"),
        ("stash_drop", {"index": 0}, "Dropped"),
        ("stash_clear", {}, "cleared"),
        ("tag_create", {"name": "v1.0"}, "Created tag"),
        ("tag_delete", {"name": "v1.0"}, "Deleted tag"),
        ("tag_delete_remote", {"name": "v1.0", "remote": "origin"}, "Deleted tag"),
        ("push_tag", {"name": "v1.0", "remote": "origin"}, "Pushed tag"),
        ("fetch_tag", {"name": "v1.0", "remote": "origin"}, "Fetched tag"),
        ("push_all_tags", {"remote": "origin"}, "Pushed"),
        ("fetch", {"remote": "origin"}, "Fetched"),
        ("fetch_all", {}, "Fetched from all"),
        ("pull", {"remote": "origin"}, "Pulled"),
        ("push", {"remote": "origin", "branch": "main"}, "Pushed"),
        ("reset", {"commit_sha": "abc1234", "mode": "hard"}, "Reset"),
        ("restore", {"file_path": "test.py", "commit_sha": "abc1234"}, "Restored"),
        ("clone", {"url": "https://example.com/repo.git", "target_path": "/tmp/repo"}, "Cloned"),
        ("status", {}, "Status:"),
    ]

    @pytest.mark.parametrize(
        "op_name,log_args,expected_substring",
        USER_OPERATIONS,
        ids=[x[0] for x in USER_OPERATIONS],
    )
    def test_user_operation_produces_output(self, op_name, log_args, expected_substring):
        """Every user-facing operation must produce non-empty synthetic output."""
        result = "abc1234def5678"  # Simulated commit SHA or similar result
        output = generate_pygit2_output(op_name, log_args, result)

        assert output != "", (
            f"generate_pygit2_output('{op_name}', {log_args}) returned empty string! "
            f"This causes '(No output captured)' in the Git Commands Panel."
        )
        assert expected_substring.lower() in output.lower(), (
            f"Expected '{expected_substring}' in output '{output}' for op '{op_name}'"
        )

    def test_commit_with_sha_result(self):
        """Commit output should include the short SHA."""
        output = generate_pygit2_output("commit", {"message": "fix bug"}, "abc1234def5678")
        assert "[abc1234]" in output
        assert "Commit created" in output

    def test_commit_amend(self):
        """Amend commit output should indicate amendment."""
        output = generate_pygit2_output(
            "commit", {"message": "fix", "amend": True}, "abc1234def5678"
        )
        assert "Amended" in output

    def test_status_with_working_directory_status(self):
        """Status output should summarize file counts from WorkingDirectoryStatus."""
        from unittest.mock import MagicMock

        result = MagicMock()
        result.unstaged_changes = ["a.py", "b.py"]
        result.staged_changes = ["c.py"]
        result.untracked_files = ["d.py", "e.py", "f.py"]
        result.conflicted_files = []

        output = generate_pygit2_output("status", {}, result)
        assert "1 staged" in output
        assert "2 modified" in output
        assert "3 untracked" in output

    def test_status_clean_working_tree(self):
        """Status with no changes should show 'clean'."""
        from unittest.mock import MagicMock

        result = MagicMock()
        result.unstaged_changes = []
        result.staged_changes = []
        result.untracked_files = []
        result.conflicted_files = []

        output = generate_pygit2_output("status", {}, result)
        assert "clean" in output

    def test_internal_ops_are_internal(self):
        """Internal operations must be classified as internal."""
        internal_ops = [
            "get_repository_info",
            "list_branches",
            "list_tags",
            "list_commits",
            "list_remotes",
            "ahead_behind",
        ]
        for op_name in internal_ops:
            assert is_internal_command(op_name), f"'{op_name}' should be classified as internal"

    def test_internal_ops_produce_output(self):
        """Internal operations should also produce meaningful output."""
        from unittest.mock import MagicMock

        # list_branches
        output = generate_pygit2_output("list_branches", {}, ["main", "dev", "feature"])
        assert "3" in output

        # list_tags
        output = generate_pygit2_output("list_tags", {}, ["v1.0", "v2.0"])
        assert "2" in output

        # list_commits
        output = generate_pygit2_output("list_commits", {}, list(range(50)))
        assert "50" in output

        # list_remotes
        remote = MagicMock()
        remote.name = "origin"
        output = generate_pygit2_output("list_remotes", {}, [remote])
        assert "origin" in output

        # ahead_behind
        output = generate_pygit2_output("ahead_behind", {}, (3, 1))
        assert "3" in output and "1" in output

        # get_repository_info
        repo_info = MagicMock()
        repo_info.current_branch = "main"
        output = generate_pygit2_output("get_repository_info", {}, repo_info)
        assert "main" in output


class TestStoreCommandOutput:
    """Test CLI fallback output storage."""

    def setup_method(self):
        clear_last_command_output()

    def test_store_and_retrieve(self):
        """store_command_output makes output retrievable via get_last_command_output."""
        store_command_output("fetch output here", "some warning")
        stdout, stderr = get_last_command_output()
        assert stdout == "fetch output here"
        assert stderr == "some warning"

    def test_store_empty_strings(self):
        """Storing empty strings works correctly."""
        store_command_output("", "")
        stdout, stderr = get_last_command_output()
        assert stdout == ""
        assert stderr == ""

    def test_store_none_converts_to_empty(self):
        """Storing None values converts to empty strings."""
        store_command_output(None, None)
        stdout, stderr = get_last_command_output()
        assert stdout == ""
        assert stderr == ""

    def test_clear_after_store(self):
        """clear_last_command_output clears stored output."""
        store_command_output("output", "error")
        clear_last_command_output()
        stdout, stderr = get_last_command_output()
        assert stdout == ""
        assert stderr == ""


class TestDecoratorOutputChain:
    """Test the full decorator → event → stdout chain."""

    @pytest.fixture(autouse=True)
    def reset_events(self):
        reset_git_events()
        yield
        reset_git_events()

    def test_pygit2_commit_emits_stdout(self, mock_repo):
        """A real commit through GitWrapper should emit event with non-empty stdout."""
        from pathlib import Path

        from pygitmerge.core.git_wrapper import GitWrapper

        # Capture emitted events
        events = []
        get_git_events().add_listener(lambda e: events.append(e))

        wrapper = GitWrapper(mock_repo)

        # Create a file and stage it
        test_file = mock_repo / "output_test.txt"
        test_file.write_text("test content for output capture")
        wrapper.stage_file(Path("output_test.txt"))

        # Create commit
        sha = wrapper.create_commit("test commit for output")

        # Find the commit event
        commit_events = [e for e in events if e.command == "commit"]
        assert len(commit_events) == 1, (
            f"Expected 1 commit event, got {len(commit_events)}. "
            f"All events: {[(e.command, e.source) for e in events]}"
        )

        commit_event = commit_events[0]
        assert commit_event.stdout != "", (
            f"Commit event has empty stdout! "
            f"Backend: {commit_event.backend}, "
            f"Source: {commit_event.source}. "
            f"This causes '(No output captured)' in the panel."
        )
        assert sha[:7] in commit_event.stdout, (
            f"Commit SHA '{sha[:7]}' not found in stdout '{commit_event.stdout}'"
        )

    def test_pygit2_stage_emits_stdout(self, mock_repo):
        """Staging a file should emit event with non-empty stdout."""
        from pathlib import Path

        from pygitmerge.core.git_wrapper import GitWrapper

        events = []
        get_git_events().add_listener(lambda e: events.append(e))

        wrapper = GitWrapper(mock_repo)

        test_file = mock_repo / "stage_test.txt"
        test_file.write_text("stage test")
        wrapper.stage_file(Path("stage_test.txt"))

        stage_events = [e for e in events if e.command == "stage"]
        assert len(stage_events) == 1
        assert stage_events[0].stdout != "", "Stage event has empty stdout!"

    def test_pygit2_checkout_emits_stdout(self, mock_repo):
        """Checking out a branch should emit event with non-empty stdout."""
        from pygitmerge.core.git_wrapper import GitWrapper

        events = []
        get_git_events().add_listener(lambda e: events.append(e))

        wrapper = GitWrapper(mock_repo)

        # Create and checkout a new branch
        wrapper.create_branch("test-output-branch")
        wrapper.checkout_branch("test-output-branch")

        checkout_events = [e for e in events if e.command == "checkout"]
        assert len(checkout_events) == 1
        assert checkout_events[0].stdout != "", "Checkout event has empty stdout!"
        assert "test-output-branch" in checkout_events[0].stdout
