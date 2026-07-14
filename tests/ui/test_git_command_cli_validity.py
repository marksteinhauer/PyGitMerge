"""
Tests that generated Git commands are valid for copy-paste to Git Bash.

The Git Commands Panel shows users the git commands that PyGitMerge executes.
Users copy these commands to run them manually in their terminal.
Every generated command MUST be syntactically valid and executable.

These tests validate the FULL pipeline: INTERNAL_TO_GIT_COMMAND base command
combined with format_operation_to_cli_args() formatted arguments.

Note: The conftest.py autouse fixture _validate_git_commands_in_tests()
catches invalid commands across ALL tests automatically. This test file
serves as an explicit regression test for all known operations with
realistic arguments.
"""

import pytest

from pygitmerge.ui.git_command_explainer import (
    format_command_with_args,
    format_operation_to_cli_args,
    validate_git_command,
)


def _build_full_command(op: str, args: dict) -> str:
    """Build the full git CLI command string for an operation."""
    args_list = format_operation_to_cli_args(op, args)
    return format_command_with_args(op, args_list if args_list else None)


# All decorator operations with realistic arguments.
# Each entry represents a command that a user might copy from the panel.
ALL_OPERATIONS = [
    # --- Staging / Working Directory ---
    ("stage", {"file_path": "src/main.py"}),
    ("stage_all", {}),
    ("stage_resolved", {"file_path": "src/main.py"}),
    ("unstage", {"file_path": "src/main.py"}),
    ("unstage_all", {}),
    ("discard", {"file_path": "src/main.py"}),
    ("delete_untracked", {"file_path": "temp.txt"}),
    ("restore", {"commit_sha": "a1b2c3d", "file_path": "src/main.py"}),
    ("restore_conflict", {"file_path": "src/main.py"}),
    # --- Checkout ---
    ("checkout", {"name": "feature/login"}),
    ("checkout_commit", {"commit_sha": "a1b2c3d4e5f"}),
    ("checkout_file", {"file_path": "src/main.py", "ref": "HEAD~1"}),
    # --- Branch ---
    ("branch_create", {"name": "feature/new-feature"}),
    ("branch_delete", {"name": "old-branch", "force": False}),
    ("branch_delete", {"name": "old-branch", "force": True}),
    ("branch_rename", {"old_name": "old-name", "new_name": "new-name"}),
    ("delete_remote_branch", {"remote_name": "origin", "branch_name": "old-feature"}),
    ("rename_branch_with_remote", {"old_name": "old-name", "new_name": "new-name"}),
    ("set_upstream", {"branch_name": "main", "upstream": "origin/main"}),
    ("unset_upstream", {"branch_name": "feature"}),
    ("publish_branch", {"remote_name": "origin", "branch_name": "feature/new"}),
    # --- Commit ---
    ("commit", {"message": "fix: resolve login bug", "amend": False}),
    ("commit", {"message": "fix: updated message", "amend": True}),
    ("reword_commit_message", {"new_message": "better commit message", "commit_sha": "a1b2c3d"}),
    # --- Merge ---
    ("merge", {"branch": "develop"}),
    ("merge", {"branch": "develop", "no_ff": True}),
    ("merge_abort", {}),
    # --- Rebase ---
    ("rebase", {"onto": "main"}),
    ("rebase_interactive", {"onto": "main"}),
    ("rebase_execute", {}),
    ("rebase_continue", {}),
    ("rebase_abort", {}),
    ("rebase_skip", {}),
    # --- Cherry-pick ---
    ("cherry_pick", {"commit_sha": "a1b2c3d4e5f"}),
    ("cherry_pick_abort", {}),
    ("cherry_pick_continue", {}),
    # --- Revert ---
    ("revert", {"commit_sha": "a1b2c3d4e5f"}),
    ("revert_abort", {}),
    # --- Reset ---
    ("reset", {"commit_sha": "a1b2c3d", "mode": "mixed"}),
    ("reset", {"commit_sha": "a1b2c3d", "mode": "hard"}),
    ("reset", {"commit_sha": "a1b2c3d", "mode": "soft"}),
    # --- Remote ---
    ("fetch", {"remote": "origin"}),
    ("fetch", {"remote": "origin", "prune": True}),
    ("fetch_all", {}),
    ("fetch_all", {"prune": True}),
    ("push", {"remote": "origin", "branch": "main"}),
    ("push", {"remote": "origin", "branch": "main", "force": True}),
    ("pull", {"remote": "origin", "branch": "main"}),
    ("pull", {"remote": "origin", "branch": "main", "rebase": True}),
    ("clone", {"url": "https://github.com/user/repo.git", "target_path": "/tmp/repo"}),
    # --- Tag ---
    ("tag_create", {"name": "v1.0.0"}),
    ("tag_create", {"name": "v1.0.0", "annotated": True, "message": "Release 1.0"}),
    ("tag_delete", {"name": "v1.0.0"}),
    ("tag_delete_remote", {"name": "v1.0.0", "remote": "origin"}),
    ("fetch_tag", {"name": "v1.0.0", "remote": "origin"}),
    ("push_tag", {"name": "v1.0.0", "remote": "origin"}),
    ("push_all_tags", {"remote": "origin"}),
    # --- Stash ---
    ("stash_save", {"message": "WIP: login feature"}),
    ("stash_save", {"message": "WIP", "include_untracked": True}),
    ("stash_apply", {"index": 0}),
    ("stash_drop", {"index": 1}),
    ("stash_list", {}),
    ("stash_clear", {}),
    # --- Internal / Read-only ---
    ("status", {}),
    ("get_repository_info", {}),
    ("list_branches", {"local": True, "remote": False}),
    ("list_branches", {"local": True, "remote": True}),
    ("list_tags", {}),
    ("list_commits", {"branch": "main", "max_count": 50}),
    ("list_remotes", {}),
    ("ahead_behind", {}),
    ("ahead_behind", {"branch_name": "main"}),
]


def _make_test_id(op: str, args: dict) -> str:
    """Create a short, readable test ID."""
    if not args:
        return op
    key_values = []
    for k, v in args.items():
        if isinstance(v, bool):
            if v:
                key_values.append(k)
        elif isinstance(v, (str, int)):
            key_values.append(str(v))
    suffix = ",".join(key_values[:2])
    return f"{op}[{suffix}]" if suffix else op


TEST_IDS = [_make_test_id(op, args) for op, args in ALL_OPERATIONS]


class TestCommandsCopyPasteableToGitCLI:
    """Validate that ALL generated git commands are valid for copy-paste.

    This is the most critical feature of the Git Commands Panel.
    Users see a git command, click "Copy", and paste it into Git Bash.
    If the command is invalid, the user loses trust in the application.

    Uses the shared validate_git_command() from production code.
    """

    @pytest.mark.parametrize("op,args", ALL_OPERATIONS, ids=TEST_IDS)
    def test_command_is_valid_for_cli(self, op, args):
        """Each generated command must pass all CLI validation checks.

        This covers: shell quoting, 'git' prefix, valid subcommand,
        no duplicate flags, required args, flag values, exclusive flags.
        Uses the same validator that runs at runtime.
        """
        full_cmd = _build_full_command(op, args)
        issues = validate_git_command(full_cmd)

        assert not issues, (
            f"Invalid git command generated!\n"
            f"  Operation: {op}\n"
            f"  Args:      {args}\n"
            f"  Command:   {full_cmd}\n"
            f"  Issues:    {'; '.join(issues)}"
        )


class TestRegressionIncompleteCommands:
    """Regression: commands without required arguments must not be generated."""

    def test_ahead_behind_has_ref_range(self):
        """Bug: ahead_behind produced 'git rev-list --left-right --count' without refs."""
        full_cmd = _build_full_command("ahead_behind", {})
        issues = validate_git_command(full_cmd)
        assert not issues, (
            f"ahead_behind still generates incomplete command:\n"
            f"  Command: {full_cmd}\n"
            f"  Issues:  {'; '.join(issues)}"
        )
