"""Tests for git CLI fallback functionality."""

import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path

from pygitmerge.utils.git_cli_fallback import (
    has_ssh_support,
    is_ssh_url,
    needs_cli_fallback,
    is_git_available,
    get_git_executable,
    run_git_command,
)


class TestHasSSHSupport:
    """Tests for SSH support detection."""

    def test_returns_bool(self):
        """Should return a boolean."""
        result = has_ssh_support()
        assert isinstance(result, bool)

    @patch("pygitmerge.utils.git_cli_fallback.pygit2")
    def test_returns_true_when_ssh_feature_enabled(self, mock_pygit2):
        """Should return True when pygit2 has SSH support."""
        mock_pygit2.features = 0x04  # GIT_FEATURE_SSH
        mock_pygit2.GIT_FEATURE_SSH = 0x04
        assert has_ssh_support() is True

    @patch("pygitmerge.utils.git_cli_fallback.pygit2")
    def test_returns_false_when_ssh_feature_disabled(self, mock_pygit2):
        """Should return False when pygit2 lacks SSH support."""
        mock_pygit2.features = 0x02  # Only HTTPS, no SSH
        mock_pygit2.GIT_FEATURE_SSH = 0x04
        assert has_ssh_support() is False


class TestIsSSHUrl:
    """Tests for SSH URL detection."""

    def test_scp_style_url(self):
        """Should detect SCP-style SSH URLs."""
        assert is_ssh_url("git@github.com:user/repo.git") is True
        assert is_ssh_url("git@gitlab.com:group/project.git") is True
        assert is_ssh_url("git@git.company.com:team/project.git") is True

    def test_ssh_protocol_url(self):
        """Should detect ssh:// URLs."""
        assert is_ssh_url("ssh://git@github.com/user/repo.git") is True
        assert is_ssh_url("ssh://user@host/path/to/repo") is True

    def test_https_url_not_ssh(self):
        """Should return False for HTTPS URLs."""
        assert is_ssh_url("https://github.com/user/repo.git") is False
        assert is_ssh_url("https://gitlab.com/group/project.git") is False

    def test_http_url_not_ssh(self):
        """Should return False for HTTP URLs."""
        assert is_ssh_url("http://github.com/user/repo.git") is False

    def test_git_protocol_not_ssh(self):
        """Should return False for git:// URLs."""
        assert is_ssh_url("git://github.com/user/repo.git") is False

    def test_empty_url(self):
        """Should return False for empty URL."""
        assert is_ssh_url("") is False
        assert is_ssh_url(None) is False


class TestNeedsCLIFallback:
    """Tests for CLI fallback detection."""

    @patch("pygitmerge.utils.git_cli_fallback.has_ssh_support")
    def test_needs_fallback_ssh_url_no_support(self, mock_has_ssh):
        """Should need fallback for SSH URL without SSH support."""
        mock_has_ssh.return_value = False
        assert needs_cli_fallback("git@github.com:user/repo.git") is True

    @patch("pygitmerge.utils.git_cli_fallback.has_ssh_support")
    def test_no_fallback_ssh_url_with_support(self, mock_has_ssh):
        """Should not need fallback for SSH URL with SSH support."""
        mock_has_ssh.return_value = True
        assert needs_cli_fallback("git@github.com:user/repo.git") is False

    @patch("pygitmerge.utils.git_cli_fallback.has_ssh_support")
    def test_no_fallback_https_url(self, mock_has_ssh):
        """Should not need fallback for HTTPS URL."""
        mock_has_ssh.return_value = False
        assert needs_cli_fallback("https://github.com/user/repo.git") is False


class TestIsGitAvailable:
    """Tests for git availability detection."""

    def test_returns_bool(self):
        """Should return a boolean."""
        result = is_git_available()
        assert isinstance(result, bool)

    @patch("pygitmerge.utils.git_cli_fallback.shutil.which")
    def test_returns_true_when_git_found(self, mock_which):
        """Should return True when git is found."""
        mock_which.return_value = "/usr/bin/git"
        assert is_git_available() is True

    @patch("pygitmerge.utils.git_cli_fallback.shutil.which")
    def test_returns_false_when_git_not_found(self, mock_which):
        """Should return False when git is not found."""
        mock_which.return_value = None
        assert is_git_available() is False


class TestGetGitExecutable:
    """Tests for git executable path."""

    @patch("pygitmerge.utils.git_cli_fallback.shutil.which")
    def test_returns_path_when_found(self, mock_which):
        """Should return path when git is found."""
        mock_which.return_value = "/usr/bin/git"
        assert get_git_executable() == "/usr/bin/git"

    @patch("pygitmerge.utils.git_cli_fallback.shutil.which")
    def test_returns_none_when_not_found(self, mock_which):
        """Should return None when git is not found."""
        mock_which.return_value = None
        assert get_git_executable() is None


class TestRunGitCommand:
    """Tests for running git commands."""

    @patch("pygitmerge.utils.git_cli_fallback.shutil.which")
    def test_raises_when_git_not_found(self, mock_which):
        """Should raise FileNotFoundError when git is not installed."""
        mock_which.return_value = None
        with pytest.raises(FileNotFoundError) as exc_info:
            run_git_command(["status"])
        assert "Git is not installed" in str(exc_info.value)

    @patch("pygitmerge.utils.git_cli_fallback.subprocess.run")
    @patch("pygitmerge.utils.git_cli_fallback.shutil.which")
    def test_runs_command_successfully(self, mock_which, mock_run):
        """Should run git command successfully."""
        mock_which.return_value = "/usr/bin/git"
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")

        result = run_git_command(["status"])

        mock_run.assert_called_once()
        args = mock_run.call_args[0][0]
        assert args[0] == "/usr/bin/git"
        assert args[1] == "status"

    @patch("pygitmerge.utils.git_cli_fallback.subprocess.run")
    @patch("pygitmerge.utils.git_cli_fallback.shutil.which")
    def test_passes_cwd_to_subprocess(self, mock_which, mock_run):
        """Should pass working directory to subprocess."""
        mock_which.return_value = "/usr/bin/git"
        mock_run.return_value = MagicMock(returncode=0)

        run_git_command(["status"], cwd=Path("/tmp/repo"))

        mock_run.assert_called_once()
        assert mock_run.call_args[1]["cwd"] == Path("/tmp/repo")
