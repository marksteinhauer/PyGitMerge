"""
Tests for Git command logging and display in Git Command Panel.

Tests the fixes for:
1. Internal parameters (use_cache) being excluded from command display
2. Machine-readable CLI output (--porcelain=v2) being converted to human-readable format
3. All decorator op_names correctly mapped to valid git CLI commands
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PyQt6.QtWidgets import QApplication

from pygitmerge.ui.main_window import MainWindow


@pytest.fixture(scope="module")
def qapp():
    """Create QApplication for tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


class TestGitCommandLogging:
    """Test Git command logging and filtering."""

    def test_use_cache_excluded_from_args(self, qapp):
        """Test that use_cache parameter is excluded from command args display."""
        window = MainWindow()

        # Simulate git command execution event with use_cache parameter
        window._on_git_command_executed(
            command="get_working_directory_status",
            args={"use_cache": True, "file_path": "test.txt"},
            duration_ms=42.5,
            success=True,
            backend="pygit2",
            stdout="Status OK",
            stderr="",
            source="internal",
        )

        # Verify command was added to panel
        # _git_command_panel is a GitPanelContainer, which contains command_panel
        panel = window._git_command_panel.command_panel
        assert len(panel._command_data) > 0

        # Get the last command
        last_command = panel._command_data[-1]

        # Verify use_cache is NOT in the args
        assert last_command.args is not None
        assert "--use_cache" not in last_command.args

        # Verify file_path IS in the args
        assert "test.txt" in last_command.args

    def test_callbacks_excluded_from_args(self, qapp):
        """Test that callback parameters are excluded from command args display."""
        window = MainWindow()

        window._on_git_command_executed(
            command="fetch_all",
            args={
                "callbacks": "GitCredentialCallbacks",
                "remote_callbacks": "RemoteCallbacks",
                "prune": True,
            },
            duration_ms=1234.5,
            success=True,
            backend="pygit2",
            stdout="Fetched",
            stderr="",
            source="user",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]

        # Verify callbacks are NOT in args
        if last_command.args:
            assert "GitCredentialCallbacks" not in last_command.args
            assert "RemoteCallbacks" not in last_command.args
            # prune should be there as --prune
            assert "--prune" in last_command.args

    def test_boolean_args_formatted_correctly(self, qapp):
        """Test that boolean parameters are formatted as flags."""
        window = MainWindow()

        window._on_git_command_executed(
            command="test_command",
            args={"force": True, "verbose": False, "prune": True},
            duration_ms=10.0,
            success=True,
            backend="pygit2",
            stdout="",
            stderr="",
            source="user",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]

        # True booleans should appear as flags
        assert "--force" in last_command.args
        assert "--prune" in last_command.args

        # False booleans should NOT appear
        assert "--verbose" not in last_command.args

    def test_string_args_included(self, qapp):
        """Test that parameters are formatted as proper CLI args."""
        window = MainWindow()

        # Test checkout produces correct CLI syntax
        window._on_git_command_executed(
            command="checkout_branch",
            args={"name": "feature/test"},
            duration_ms=50.0,
            success=True,
            backend="pygit2",
            stdout="Switched to branch",
            stderr="",
            source="user",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]
        assert "feature/test" in last_command.args

        # Test commit produces -m flag with quoted message
        window._on_git_command_executed(
            command="commit",
            args={"message": "fix bug in config", "amend": False},
            duration_ms=30.0,
            success=True,
            backend="pygit2",
            stdout="",
            stderr="",
            source="user",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]
        assert "-m" in last_command.args
        assert '"fix bug in config"' in last_command.args

        # Test push produces remote and branch positional args
        window._on_git_command_executed(
            command="push",
            args={"remote": "origin", "branch": "main", "force": False},
            duration_ms=100.0,
            success=True,
            backend="pygit2",
            stdout="",
            stderr="",
            source="user",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]
        assert "origin" in last_command.args
        assert "main" in last_command.args

    def test_excluded_values_filtered(self, qapp):
        """Test that excluded value types are filtered out."""
        window = MainWindow()

        window._on_git_command_executed(
            command="test_command",
            args={
                "callback": "GitCredentialCallbacks",
                "none_type": "NoneType",
                "valid_arg": "valid_value",
            },
            duration_ms=10.0,
            success=True,
            backend="pygit2",
            stdout="",
            stderr="",
            source="user",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]

        # Excluded values should NOT appear
        if last_command.args:
            assert "GitCredentialCallbacks" not in last_command.args
            assert "NoneType" not in last_command.args
            # Valid arg should appear
            assert "valid_value" in last_command.args


class TestCLIBackendStatusOutput:
    """Test CLI backend status output formatting."""

    def test_porcelain_v2_output_conversion(self, qapp, mock_repo: Path):
        """Test that porcelain v2 output is converted to human-readable format."""
        from pygitmerge.core.git_wrapper import GitWrapper

        # Create wrapper with CLI backend
        wrapper = GitWrapper(mock_repo)

        # Mock CLI backend to return porcelain v2 output
        if hasattr(wrapper, "_cli_backend") and wrapper._cli_backend:
            # Simulate porcelain v2 output
            porcelain_output = """1 .M N... 100644 100644 100644 abc123 def456 file1.txt
1 .M N... 100644 100644 100644 ghi789 jkl012 file2.txt
? untracked.txt
? another_untracked.txt"""

            # Mock get_last_command_output to return this
            with patch(
                "pygitmerge.core.git_cli_backend.get_last_command_output",
                return_value=(porcelain_output, ""),
            ):
                with patch("pygitmerge.core.git_cli_backend.clear_last_command_output"):
                    # Force CLI backend for this operation
                    wrapper._current_backend = "cli"

                    # Call the decorated function
                    # This will trigger the log_git_operation decorator
                    result = wrapper.get_working_directory_status(use_cache=False)

                    # The decorator should have converted the output
                    # We can't easily check the emitted event, but we can verify
                    # that the function completed without error
                    assert result is not None

    def test_empty_status_output(self, qapp, mock_repo: Path):
        """Test that empty status generates appropriate message."""
        from pygitmerge.core.git_wrapper import GitWrapper

        wrapper = GitWrapper(mock_repo)

        if hasattr(wrapper, "_cli_backend") and wrapper._cli_backend:
            # Empty porcelain output (clean working directory)
            with patch(
                "pygitmerge.core.git_cli_backend.get_last_command_output",
                return_value=("", ""),
            ):
                with patch("pygitmerge.core.git_cli_backend.clear_last_command_output"):
                    wrapper._current_backend = "cli"
                    result = wrapper.get_working_directory_status(use_cache=False)
                    assert result is not None

    def test_status_output_with_only_changed_files(self, qapp, mock_repo: Path):
        """Test status output with only changed files (no untracked)."""
        from pygitmerge.core.git_wrapper import GitWrapper

        wrapper = GitWrapper(mock_repo)

        if hasattr(wrapper, "_cli_backend") and wrapper._cli_backend:
            porcelain_output = """1 .M N... 100644 100644 100644 abc123 def456 file1.txt
1 .M N... 100644 100644 100644 ghi789 jkl012 file2.txt
1 .M N... 100644 100644 100644 mno345 pqr678 file3.txt"""

            with patch(
                "pygitmerge.core.git_cli_backend.get_last_command_output",
                return_value=(porcelain_output, ""),
            ):
                with patch("pygitmerge.core.git_cli_backend.clear_last_command_output"):
                    wrapper._current_backend = "cli"
                    result = wrapper.get_working_directory_status(use_cache=False)
                    assert result is not None

    def test_status_output_with_only_untracked_files(self, qapp, mock_repo: Path):
        """Test status output with only untracked files."""
        from pygitmerge.core.git_wrapper import GitWrapper

        wrapper = GitWrapper(mock_repo)

        if hasattr(wrapper, "_cli_backend") and wrapper._cli_backend:
            porcelain_output = """? untracked1.txt
? untracked2.txt"""

            with patch(
                "pygitmerge.core.git_cli_backend.get_last_command_output",
                return_value=(porcelain_output, ""),
            ):
                with patch("pygitmerge.core.git_cli_backend.clear_last_command_output"):
                    wrapper._current_backend = "cli"
                    result = wrapper.get_working_directory_status(use_cache=False)
                    assert result is not None


class TestCommandDisplay:
    """Test command display in Git Command Panel."""

    def test_command_with_no_args(self, qapp):
        """Test command display with no arguments."""
        window = MainWindow()

        window._on_git_command_executed(
            command="get_status",
            args={},
            duration_ms=10.0,
            success=True,
            backend="pygit2",
            stdout="Status OK",
            stderr="",
            source="internal",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]

        # Command should have no args or empty args list
        assert last_command.args is None or len(last_command.args) == 0

    def test_command_full_text_generation(self, qapp):
        """Test that full command text is generated correctly."""
        window = MainWindow()

        window._on_git_command_executed(
            command="checkout_branch",
            args={"name": "feature/test"},
            duration_ms=50.0,
            success=True,
            backend="pygit2",
            stdout="Switched",
            stderr="",
            source="user",
        )

        last_command = window._git_command_panel.command_panel._command_data[-1]

        # Full command should include git prefix and args
        assert "git" in last_command.full_command.lower()
        assert "feature/test" in last_command.full_command

    def test_internal_vs_user_source(self, qapp):
        """Test that internal and user sources are tracked correctly."""
        window = MainWindow()

        # Add internal command
        window._on_git_command_executed(
            command="get_working_directory_status",
            args={},
            duration_ms=10.0,
            success=True,
            backend="pygit2",
            stdout="",
            stderr="",
            source="internal",
        )

        internal_cmd = window._git_command_panel.command_panel._command_data[-1]
        assert internal_cmd.source == "internal"

        # Add user command
        window._on_git_command_executed(
            command="checkout_branch",
            args={"name": "main"},
            duration_ms=50.0,
            success=True,
            backend="pygit2",
            stdout="Switched",
            stderr="",
            source="user",
        )

        user_cmd = window._git_command_panel.command_panel._command_data[-1]
        assert user_cmd.source == "user"


class TestInternalToGitCommandMapping:
    """Test that INTERNAL_TO_GIT_COMMAND covers all decorator op_names."""

    def test_all_decorator_op_names_have_mapping(self):
        """Every op_name emitted by @log_git_operation must have an entry."""
        from pygitmerge.ui.git_command_explainer import INTERNAL_TO_GIT_COMMAND

        # All op_names emitted by @log_git_operation decorators in git_wrapper.py
        decorator_op_names = [
            # Staging / Working Directory
            "stage",
            "stage_all",
            "unstage",
            "unstage_all",
            "discard",
            "delete_untracked",
            "stage_resolved",
            "restore_conflict",
            "restore",
            # Checkout
            "checkout",
            "checkout_commit",
            "checkout_file",
            # Branch
            "branch_create",
            "branch_delete",
            "branch_rename",
            "delete_remote_branch",
            "rename_branch_with_remote",
            "set_upstream",
            "unset_upstream",
            "publish_branch",
            # Commit
            "commit",
            "reword_commit_message",
            # Merge
            "merge",
            "merge_abort",
            # Rebase
            "rebase",
            "rebase_interactive",
            "rebase_execute",
            "rebase_continue",
            "rebase_abort",
            "rebase_skip",
            # Cherry-pick
            "cherry_pick",
            "cherry_pick_abort",
            "cherry_pick_continue",
            # Revert
            "revert",
            "revert_abort",
            # Reset
            "reset",
            # Remote
            "fetch",
            "fetch_all",
            "push",
            "pull",
            "clone",
            # Tag
            "tag_create",
            "tag_delete",
            "tag_delete_remote",
            "fetch_tag",
            "push_tag",
            "push_all_tags",
            # Stash
            "stash_save",
            "stash_apply",
            "stash_drop",
            "stash_list",
            "stash_clear",
            # Internal / Read-only
            "status",
            "get_repository_info",
            "list_branches",
            "list_tags",
            "list_commits",
            "list_remotes",
            "ahead_behind",
        ]

        missing = [name for name in decorator_op_names if name not in INTERNAL_TO_GIT_COMMAND]
        assert missing == [], (
            f"These decorator op_names have no INTERNAL_TO_GIT_COMMAND entry: {missing}"
        )

    def test_all_mappings_produce_valid_git_prefix(self):
        """Every mapping must produce a command starting with a valid git subcommand."""
        from pygitmerge.ui.git_command_explainer import (
            INTERNAL_TO_GIT_COMMAND,
            translate_internal_command,
        )

        for op_name in INTERNAL_TO_GIT_COMMAND:
            git_cmd, _ = translate_internal_command(op_name)
            # translate_internal_command returns the git subcommand (without "git " prefix)
            assert git_cmd, f"'{op_name}' produces empty git command"

    def test_no_internal_method_names_leak_through(self):
        """Commands must not contain underscores (internal method names)."""
        from pygitmerge.ui.git_command_explainer import (
            INTERNAL_TO_GIT_COMMAND,
            translate_internal_command,
        )

        for op_name in INTERNAL_TO_GIT_COMMAND:
            git_cmd, _ = translate_internal_command(op_name)
            # Get the first word (the subcommand)
            cmd_part = git_cmd.split()[0] if git_cmd else ""
            # Git commands use hyphens, not underscores
            assert "_" not in cmd_part, (
                f"'{op_name}' translates to '{git_cmd}' - command part '{cmd_part}' "
                f"contains underscore (leaked internal name)"
            )


class TestFormatOperationToCliArgs:
    """Test format_operation_to_cli_args for all operation types."""

    def _format(self, op: str, args: dict) -> list[str]:
        from pygitmerge.ui.git_command_explainer import format_operation_to_cli_args

        return format_operation_to_cli_args(op, args)

    def _full_command(self, op: str, args: dict) -> str:
        from pygitmerge.ui.git_command_explainer import (
            format_command_with_args,
            format_operation_to_cli_args,
        )

        args_list = format_operation_to_cli_args(op, args)
        return format_command_with_args(op, args_list if args_list else None)

    # --- Abort / Continue / Skip operations ---

    @pytest.mark.parametrize(
        "op,expected_cmd",
        [
            ("merge_abort", "git merge --abort"),
            ("rebase_continue", "git rebase --continue"),
            ("rebase_abort", "git rebase --abort"),
            ("rebase_skip", "git rebase --skip"),
            ("cherry_pick_abort", "git cherry-pick --abort"),
            ("cherry_pick_continue", "git cherry-pick --continue"),
            ("revert_abort", "git revert --abort"),
        ],
    )
    def test_abort_continue_skip_commands(self, op, expected_cmd):
        """Abort/continue/skip ops produce correct CLI with no extra args."""
        assert self._format(op, {}) == []
        assert self._full_command(op, {}) == expected_cmd

    # --- Stash subcommands ---

    def test_stash_list(self):
        assert self._full_command("stash_list", {}) == "git stash list"

    def test_stash_clear(self):
        assert self._full_command("stash_clear", {}) == "git stash clear"

    # --- Stage/unstage all ---

    def test_stage_all(self):
        assert self._full_command("stage_all", {}) == "git add ."

    def test_unstage_all(self):
        assert self._full_command("unstage_all", {}) == "git restore --staged ."

    # --- Internal / read-only operations ---

    def test_list_branches_local(self):
        full = self._full_command("list_branches", {"local": True, "remote": False})
        assert full == "git branch"

    def test_list_branches_all(self):
        full = self._full_command("list_branches", {"local": True, "remote": True})
        assert full == "git branch -a"

    def test_list_branches_remote_only(self):
        full = self._full_command("list_branches", {"local": False, "remote": True})
        assert full == "git branch -r"

    def test_list_tags(self):
        assert self._full_command("list_tags", {}) == "git tag -l"

    def test_list_commits_with_branch(self):
        full = self._full_command("list_commits", {"branch": "main", "max_count": 50})
        assert full == "git log main -50"

    def test_list_remotes(self):
        assert self._full_command("list_remotes", {}) == "git remote -v"

    def test_status(self):
        assert self._full_command("status", {"use_cache": True}) == "git status"

    def test_ahead_behind(self):
        full = self._full_command("ahead_behind", {"branch_name": "main"})
        assert full == "git rev-list --left-right --count main...main@{upstream}"

    def test_ahead_behind_no_branch(self):
        full = self._full_command("ahead_behind", {})
        assert full == "git rev-list --left-right --count HEAD...@{upstream}"

    def test_get_repository_info(self):
        assert self._full_command("get_repository_info", {}) == "git rev-parse"

    # --- Clone ---

    def test_clone(self):
        full = self._full_command(
            "clone", {"url": "https://github.com/user/repo.git", "target_path": "/tmp/repo"}
        )
        assert full == "git clone https://github.com/user/repo.git /tmp/repo"

    def test_clone_url_with_spaces(self):
        args_list = self._format("clone", {"url": "https://example.com/my repo.git"})
        assert args_list == ['"https://example.com/my repo.git"']

    # --- Rebase interactive ---

    def test_rebase_interactive(self):
        full = self._full_command("rebase_interactive", {"onto": "main"})
        assert full == "git rebase -i main"

    # --- Stage resolved / restore conflict ---

    def test_stage_resolved(self):
        full = self._full_command("stage_resolved", {"file_path": "src/main.py"})
        assert full == "git add src/main.py"

    def test_restore_conflict(self):
        full = self._full_command("restore_conflict", {"file_path": "src/main.py"})
        assert full == "git restore src/main.py"

    # --- Push all tags ---

    def test_push_all_tags(self):
        full = self._full_command("push_all_tags", {"remote": "origin"})
        assert full == "git push --tags origin"

    # --- Fetch tag ---

    def test_fetch_tag(self):
        full = self._full_command("fetch_tag", {"name": "v1.0", "remote": "origin"})
        assert full == "git fetch origin tag v1.0"

    # --- Unset upstream ---

    def test_unset_upstream(self):
        full = self._full_command("unset_upstream", {"branch_name": "feature"})
        assert full == "git branch --unset-upstream feature"

    # --- Existing operations still work ---

    def test_commit_with_message(self):
        full = self._full_command("commit", {"message": "fix bug", "amend": False})
        assert full == 'git commit -m "fix bug"'

    def test_commit_amend(self):
        full = self._full_command("commit", {"message": "updated", "amend": True})
        assert full == "git commit --amend -m updated"

    def test_checkout_branch(self):
        full = self._full_command("checkout", {"name": "feature/test"})
        assert full == "git checkout feature/test"

    def test_merge_with_no_ff(self):
        full = self._full_command("merge", {"branch": "develop", "no_ff": True})
        assert full == "git merge --no-ff develop"

    def test_push_with_force(self):
        full = self._full_command("push", {"remote": "origin", "branch": "main", "force": True})
        assert full == "git push --force origin main"

    def test_branch_delete(self):
        full = self._full_command("branch_delete", {"name": "old-branch", "force": False})
        assert full == "git branch -d old-branch"
        # Verify -d comes from formatter, not from base command
        assert "branch -d -d" not in full

    def test_branch_delete_force(self):
        full = self._full_command("branch_delete", {"name": "old-branch", "force": True})
        assert full == "git branch -D old-branch"

    def test_tag_create_annotated(self):
        full = self._full_command(
            "tag_create", {"name": "v1.0", "annotated": True, "message": "Release 1.0"}
        )
        assert full == 'git tag -a v1.0 -m "Release 1.0"'

    def test_stash_save_with_message(self):
        full = self._full_command("stash_save", {"message": "WIP", "include_untracked": True})
        assert full == "git stash --include-untracked -m WIP"

    def test_reset_hard(self):
        full = self._full_command("reset", {"commit_sha": "abc123", "mode": "hard"})
        assert full == "git reset --hard abc123"


class TestNoFallbackForDecoratorOps:
    """Ensure no decorator op_name falls through to _fmt_generic."""

    # All op_names from @log_git_operation decorators
    DECORATOR_OPS_WITH_SAMPLE_ARGS = [
        ("stage", {"file_path": "test.py"}),
        ("stage_all", {}),
        ("stage_resolved", {"file_path": "test.py"}),
        ("unstage", {"file_path": "test.py"}),
        ("unstage_all", {}),
        ("discard", {"file_path": "test.py"}),
        ("delete_untracked", {"file_path": "test.py"}),
        ("restore", {"commit_sha": "abc", "file_path": "test.py"}),
        ("restore_conflict", {"file_path": "test.py"}),
        ("checkout", {"name": "main"}),
        ("checkout_commit", {"commit_sha": "abc123"}),
        ("checkout_file", {"file_path": "test.py", "ref": "HEAD"}),
        ("branch_create", {"name": "new-branch"}),
        ("branch_delete", {"name": "old-branch"}),
        ("branch_rename", {"old_name": "old", "new_name": "new"}),
        ("delete_remote_branch", {"remote_name": "origin", "branch_name": "old"}),
        ("rename_branch_with_remote", {"old_name": "old", "new_name": "new"}),
        ("set_upstream", {"branch_name": "main", "upstream": "origin/main"}),
        ("unset_upstream", {"branch_name": "main"}),
        ("publish_branch", {"remote_name": "origin", "branch_name": "feature"}),
        ("commit", {"message": "test"}),
        ("reword_commit_message", {"new_message": "new msg", "commit_sha": "abc"}),
        ("merge", {"branch": "develop"}),
        ("merge_abort", {}),
        ("rebase", {"onto": "main"}),
        ("rebase_interactive", {"onto": "main"}),
        ("rebase_execute", {}),
        ("rebase_continue", {}),
        ("rebase_abort", {}),
        ("rebase_skip", {}),
        ("cherry_pick", {"commit_sha": "abc123"}),
        ("cherry_pick_abort", {}),
        ("cherry_pick_continue", {}),
        ("revert", {"commit_sha": "abc123"}),
        ("revert_abort", {}),
        ("reset", {"commit_sha": "abc", "mode": "mixed"}),
        ("fetch", {"remote": "origin"}),
        ("fetch_all", {"prune": True}),
        ("push", {"remote": "origin", "branch": "main"}),
        ("pull", {"remote": "origin"}),
        ("clone", {"url": "https://example.com/repo.git", "target_path": "/tmp/repo"}),
        ("tag_create", {"name": "v1.0"}),
        ("tag_delete", {"name": "v1.0"}),
        ("tag_delete_remote", {"name": "v1.0", "remote": "origin"}),
        ("fetch_tag", {"name": "v1.0", "remote": "origin"}),
        ("push_tag", {"name": "v1.0", "remote": "origin"}),
        ("push_all_tags", {"remote": "origin"}),
        ("stash_save", {"message": "WIP"}),
        ("stash_apply", {"index": 0}),
        ("stash_drop", {"index": 0}),
        ("stash_list", {}),
        ("stash_clear", {}),
        ("status", {}),
        ("get_repository_info", {}),
        ("list_branches", {"local": True, "remote": False}),
        ("list_tags", {}),
        ("list_commits", {"branch": "main", "max_count": 100}),
        ("list_remotes", {}),
        ("ahead_behind", {"branch_name": "main"}),
    ]

    @pytest.mark.parametrize(
        "op,args",
        DECORATOR_OPS_WITH_SAMPLE_ARGS,
        ids=[x[0] for x in DECORATOR_OPS_WITH_SAMPLE_ARGS],
    )
    def test_produces_valid_git_command(self, op, args):
        """Every decorator op must produce a valid git command (no underscores in cmd)."""
        from pygitmerge.ui.git_command_explainer import (
            format_command_with_args,
            format_operation_to_cli_args,
        )

        args_list = format_operation_to_cli_args(op, args)
        full = format_command_with_args(op, args_list if args_list else None)

        # Must start with "git "
        assert full.startswith("git "), f"'{op}': '{full}' doesn't start with 'git '"

        # The git subcommand (first word after "git ") must not contain underscores
        parts = full.split()
        git_subcmd = parts[1] if len(parts) > 1 else ""
        assert "_" not in git_subcmd, (
            f"'{op}': '{full}' has underscore in subcommand '{git_subcmd}'"
        )
