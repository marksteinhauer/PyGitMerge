"""
Unit tests for validate_git_command() itself.

These tests prove the validator is correct by testing it with
known-valid and known-invalid commands. Without these, we can't
be sure the validator actually catches problems.

Test categories:
1. Valid commands → must return empty list (no false positives)
2. Invalid commands → must detect the specific issue (no false negatives)
3. Edge cases → boundary conditions and unusual inputs
"""

import pytest

from pygitmerge.ui.git_command_explainer import validate_git_command


class TestValidCommandsAccepted:
    """Valid git commands must pass without issues (no false positives)."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "git status",
            "git add .",
            "git add src/main.py",
            "git commit -m 'fix bug'",
            'git commit -m "fix bug"',
            "git commit --amend -m 'new message'",
            "git branch feature/login",
            "git branch -d old-branch",
            "git branch -D old-branch",
            "git branch -m old-name new-name",
            "git branch -m new-name",
            "git branch --set-upstream-to origin/main main",
            "git checkout feature/login",
            "git checkout -b new-branch",
            "git cherry-pick a1b2c3d",
            "git cherry-pick --continue",
            "git cherry-pick --abort",
            "git clone https://github.com/user/repo.git /tmp/repo",
            "git diff HEAD~1",
            "git fetch origin",
            "git fetch --all --prune",
            "git log --oneline -10",
            "git merge develop",
            "git merge --no-ff develop",
            "git merge --abort",
            "git merge --continue",
            "git pull origin main",
            "git pull --rebase origin main",
            "git push origin main",
            "git push -u origin feature/new",
            "git push --force origin main",
            "git push origin --delete old-branch",
            "git rebase main",
            "git rebase -i main",
            "git rebase --continue",
            "git rebase --abort",
            "git rebase --skip",
            "git reset --hard a1b2c3d",
            "git reset --soft HEAD~1",
            "git reset --mixed a1b2c3d",
            "git restore --staged src/main.py",
            "git restore --staged .",
            "git restore src/main.py",
            "git revert a1b2c3d",
            "git revert --abort",
            "git revert --continue",
            "git rev-list --left-right --count HEAD...@{upstream}",
            "git stash",
            "git stash push -m 'WIP: login'",
            "git stash apply stash@{0}",
            "git stash drop stash@{1}",
            "git stash list",
            "git stash clear",
            "git tag v1.0.0",
            "git tag -a v1.0.0 -m 'Release 1.0'",
            "git tag -d v1.0.0",
            "git clean -f temp.txt",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:50],
    )
    def test_valid_command_has_no_issues(self, cmd):
        issues = validate_git_command(cmd)
        assert issues == [], (
            f"False positive! Valid command flagged:\n  Command: {cmd}\n  Issues:  {issues}"
        )


class TestDuplicateFlagsDetected:
    """The most common bug pattern: duplicate flags must be caught."""

    @pytest.mark.parametrize(
        "cmd,expected_flag",
        [
            ("git tag -d -d v1.0.0", "-d"),
            (
                "git branch --set-upstream-to --set-upstream-to origin/main main",
                "--set-upstream-to",
            ),
            ("git push -u -u origin feature", "-u"),
            ("git commit --amend --amend -m 'msg'", "--amend"),
            ("git push --force --force origin main", "--force"),
            ("git branch -D -D old-branch", "-D"),
            ("git reset --hard --hard HEAD~1", "--hard"),
            ("git fetch --all --all", "--all"),
            ("git merge --no-ff --no-ff develop", "--no-ff"),
        ],
        ids=lambda cmd, *_: cmd.replace(" ", "_")[:50],
    )
    def test_duplicate_flag_detected(self, cmd, expected_flag):
        issues = validate_git_command(cmd)
        assert any("Duplicate flag" in issue and expected_flag in issue for issue in issues), (
            f"Duplicate flag '{expected_flag}' not detected!\n  Command: {cmd}\n  Issues:  {issues}"
        )

    def test_triple_flag_detected(self):
        """Even three occurrences of the same flag must be caught."""
        issues = validate_git_command("git tag -d -d -d v1.0.0")
        assert any("-d" in issue and "3x" in issue for issue in issues)


class TestMissingGitPrefix:
    """Commands must start with 'git'."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "commit -m 'msg'",
            "add .",
            "status",
            "tag -d v1.0",
            "",
        ],
    )
    def test_missing_git_prefix(self, cmd):
        issues = validate_git_command(cmd)
        assert any("does not start with 'git'" in issue for issue in issues), (
            f"Missing 'git' prefix not detected!\n  Command: '{cmd}'\n  Issues: {issues}"
        )


class TestMissingSubcommand:
    """'git' alone without a subcommand must be caught."""

    def test_git_alone(self):
        issues = validate_git_command("git")
        assert any("No subcommand" in issue for issue in issues)


class TestUnknownSubcommand:
    """Unknown git subcommands must be flagged."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "git foobar",
            "git committ -m 'typo'",
            "git psh origin main",
            "git banch feature",
        ],
    )
    def test_unknown_subcommand(self, cmd):
        issues = validate_git_command(cmd)
        assert any("Unknown git subcommand" in issue for issue in issues), (
            f"Unknown subcommand not detected!\n  Command: '{cmd}'\n  Issues: {issues}"
        )


class TestShellQuoting:
    """Broken shell quoting must be caught."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "git commit -m 'unclosed quote",
            'git commit -m "unclosed double',
        ],
    )
    def test_broken_quoting(self, cmd):
        issues = validate_git_command(cmd)
        assert any("shell quoting" in issue for issue in issues), (
            f"Broken quoting not detected!\n  Command: '{cmd}'\n  Issues: {issues}"
        )


class TestMultipleIssuesCombined:
    """Commands can have multiple issues at once."""

    def test_unknown_subcommand_and_duplicate_flag(self):
        """A command with both an unknown subcommand AND duplicate flags."""
        issues = validate_git_command("git foobar --force --force")
        assert len(issues) >= 2, f"Expected at least 2 issues, got {len(issues)}: {issues}"
        assert any("Unknown git subcommand" in i for i in issues)
        assert any("Duplicate flag" in i for i in issues)


class TestRegressionBugs:
    """Regression tests for the exact 4 bugs we found and fixed.

    These are the original duplicate-flag bugs. If any of these
    would be reintroduced, the validator MUST catch them.
    """

    def test_tag_delete_double_d(self):
        """Bug: git tag -d -d v1.0.0 (was: INTERNAL_TO_GIT_COMMAND had '-d' + _fmt_tag_delete added '-d')."""
        issues = validate_git_command("git tag -d -d v1.0.0")
        assert issues, "REGRESSION: 'git tag -d -d v1.0.0' was not detected as invalid!"

    def test_set_upstream_double(self):
        """Bug: git branch --set-upstream-to --set-upstream-to origin/main main."""
        issues = validate_git_command(
            "git branch --set-upstream-to --set-upstream-to origin/main main"
        )
        assert issues, "REGRESSION: double --set-upstream-to was not detected!"

    def test_publish_branch_double_u(self):
        """Bug: git push -u -u origin feature/new."""
        issues = validate_git_command("git push -u -u origin feature/new")
        assert issues, "REGRESSION: 'git push -u -u origin feature/new' was not detected!"

    def test_reword_double_amend(self):
        """Bug: git commit --amend --amend -m 'msg'."""
        issues = validate_git_command("git commit --amend --amend -m 'better message'")
        assert issues, "REGRESSION: double --amend was not detected!"

    def test_rev_list_without_refs(self):
        """Bug: git rev-list --left-right --count (no refs)."""
        issues = validate_git_command("git rev-list --left-right --count")
        assert issues, (
            "REGRESSION: 'git rev-list --left-right --count' without refs was not detected!"
        )


class TestMissingPositionalArgs:
    """Subcommands that require positional arguments must be caught when missing."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "git cherry-pick",
            "git revert",
            "git clone",
            "git clean -f",
            "git checkout",
            "git merge",
            "git rebase",
            "git restore --staged",
            "git rev-list --left-right --count",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:50],
    )
    def test_missing_positional_arg_detected(self, cmd):
        issues = validate_git_command(cmd)
        assert any("Missing arguments" in issue for issue in issues), (
            f"Missing positional arg not detected!\n  Command: '{cmd}'\n  Issues: {issues}"
        )


class TestExemptFlagsAllowed:
    """Commands with exempt flags (--abort, --continue, --skip) don't need positional args."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "git cherry-pick --continue",
            "git cherry-pick --abort",
            "git revert --abort",
            "git revert --continue",
            "git merge --abort",
            "git merge --continue",
            "git rebase --abort",
            "git rebase --continue",
            "git rebase --skip",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:50],
    )
    def test_exempt_flag_allows_no_positional(self, cmd):
        issues = validate_git_command(cmd)
        assert not any("Missing arguments" in issue for issue in issues), (
            f"False positive! Exempt flag command flagged:\n  Command: '{cmd}'\n  Issues: {issues}"
        )


class TestFlagConditionalArgs:
    """When certain flags are present, positional args become required."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "git tag -d",
            "git branch -d",
            "git branch -D",
            "git branch -m",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:30],
    )
    def test_flag_needs_positional_arg(self, cmd):
        issues = validate_git_command(cmd)
        assert any("Missing arguments" in issue for issue in issues), (
            f"Missing flag-conditional arg not detected!\n  Command: '{cmd}'\n  Issues: {issues}"
        )

    @pytest.mark.parametrize(
        "cmd",
        [
            "git tag -d v1.0.0",
            "git branch -d old-branch",
            "git branch -D old-branch",
            "git branch -m new-name",
            "git branch -m old-name new-name",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:40],
    )
    def test_flag_with_positional_arg_passes(self, cmd):
        issues = validate_git_command(cmd)
        assert not any("Missing arguments" in issue for issue in issues), (
            f"False positive! Valid flag+arg command flagged:\n  Command: '{cmd}'\n  Issues: {issues}"
        )


class TestFlagMissingValue:
    """Flags like -m must be followed by a value token."""

    @pytest.mark.parametrize(
        "cmd",
        [
            "git commit -m",
            "git commit --amend -m",
            "git stash push -m",
            "git tag -a v1.0 -m",
            "git checkout -b",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:40],
    )
    def test_flag_without_value_detected(self, cmd):
        issues = validate_git_command(cmd)
        assert any("without value" in issue for issue in issues), (
            f"Flag without value not detected!\n  Command: '{cmd}'\n  Issues: {issues}"
        )

    @pytest.mark.parametrize(
        "cmd",
        [
            "git commit -m 'message'",
            "git commit --amend -m 'msg'",
            "git stash push -m 'WIP'",
            "git tag -a v1.0 -m 'Release'",
            "git checkout -b new-branch",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:40],
    )
    def test_flag_with_value_passes(self, cmd):
        issues = validate_git_command(cmd)
        assert not any("without value" in issue for issue in issues), (
            f"False positive! Flag with value flagged:\n  Command: '{cmd}'\n  Issues: {issues}"
        )


class TestMutuallyExclusiveFlags:
    """Flags that contradict each other must be caught."""

    @pytest.mark.parametrize(
        "cmd,flags",
        [
            ("git reset --hard --soft HEAD", "--hard, --soft"),
            ("git reset --hard --mixed HEAD", "--hard, --mixed"),
            ("git reset --soft --mixed HEAD", "--mixed, --soft"),
            ("git branch -d -D old-branch", "-D, -d"),
        ],
        ids=lambda cmd, *_: cmd.replace(" ", "_")[:40],
    )
    def test_exclusive_flags_detected(self, cmd, flags):
        issues = validate_git_command(cmd)
        assert any("Conflicting flags" in issue for issue in issues), (
            f"Mutually exclusive flags not detected!\n  Command: '{cmd}'\n  Issues: {issues}"
        )

    @pytest.mark.parametrize(
        "cmd",
        [
            "git reset --hard a1b2c3d",
            "git reset --soft HEAD~1",
            "git reset --mixed a1b2c3d",
            "git branch -d old-branch",
            "git branch -D old-branch",
        ],
        ids=lambda cmd: cmd.replace(" ", "_")[:40],
    )
    def test_single_mode_flag_passes(self, cmd):
        issues = validate_git_command(cmd)
        assert not any("Conflicting flags" in issue for issue in issues), (
            f"False positive! Single mode flag flagged:\n  Command: '{cmd}'\n  Issues: {issues}"
        )
