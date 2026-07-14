"""Tests for pygitmerge.utils.ssh_config module."""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from pygitmerge.utils.ssh_config import (
    PermissionStatus,
    _append_port_hint_if_needed,
    auto_detect_ssh_exe,
    auto_detect_ssh_key,
    build_git_ssh_command,
    check_key_permissions,
    detect_ssh_exe_type,
    extract_host_from_remote_url,
    fix_key_permissions,
    get_env_with_ssh,
    is_ssh_auth_failure,
    test_ssh_connection as ssh_connection_test,
)


# ---------------------------------------------------------------------------
# build_git_ssh_command
# ---------------------------------------------------------------------------


class TestBuildGitSshCommand:
    """Tests for build_git_ssh_command()."""

    def test_empty_exe_returns_empty(self):
        assert build_git_ssh_command("") == ""

    def test_simple_path(self):
        assert build_git_ssh_command("/usr/bin/ssh") == "/usr/bin/ssh"

    def test_path_with_spaces_is_quoted(self):
        result = build_git_ssh_command("/path with spaces/ssh")
        assert result == '"/path with spaces/ssh"'

    def test_with_key(self):
        result = build_git_ssh_command("/usr/bin/ssh", "/home/user/.ssh/id_ed25519")
        assert result == "/usr/bin/ssh -i /home/user/.ssh/id_ed25519"

    def test_with_key_with_spaces(self):
        result = build_git_ssh_command(
            "C:\\Program Files\\Git\\usr\\bin\\ssh.exe",
            "C:\\Users\\My User\\.ssh\\id_ed25519",
        )
        assert result == (
            '"C:\\Program Files\\Git\\usr\\bin\\ssh.exe" -i "C:\\Users\\My User\\.ssh\\id_ed25519"'
        )

    def test_key_without_spaces(self):
        result = build_git_ssh_command("/usr/bin/ssh", "/home/user/.ssh/id_rsa")
        assert result == "/usr/bin/ssh -i /home/user/.ssh/id_rsa"


# ---------------------------------------------------------------------------
# auto_detect_ssh_key
# ---------------------------------------------------------------------------


class TestAutoDetectSshKey:
    """Tests for auto_detect_ssh_key()."""

    def test_finds_ed25519_first(self, tmp_path):
        ssh_dir = tmp_path / ".ssh"
        ssh_dir.mkdir()
        (ssh_dir / "id_ed25519").touch()
        (ssh_dir / "id_ed25519.pub").touch()
        (ssh_dir / "id_rsa").touch()
        (ssh_dir / "id_rsa.pub").touch()

        with patch("pygitmerge.utils.ssh_config.Path.home", return_value=tmp_path):
            result = auto_detect_ssh_key()

        assert "id_ed25519" in result
        assert "id_rsa" not in result

    def test_skips_key_without_pub(self, tmp_path):
        ssh_dir = tmp_path / ".ssh"
        ssh_dir.mkdir()
        (ssh_dir / "id_ed25519").touch()
        # No .pub file
        (ssh_dir / "id_rsa").touch()
        (ssh_dir / "id_rsa.pub").touch()

        with patch("pygitmerge.utils.ssh_config.Path.home", return_value=tmp_path):
            result = auto_detect_ssh_key()

        assert "id_rsa" in result

    def test_returns_empty_when_no_keys(self, tmp_path):
        ssh_dir = tmp_path / ".ssh"
        ssh_dir.mkdir()

        with patch("pygitmerge.utils.ssh_config.Path.home", return_value=tmp_path):
            result = auto_detect_ssh_key()

        assert result == ""

    def test_returns_empty_when_no_ssh_dir(self, tmp_path):
        with patch("pygitmerge.utils.ssh_config.Path.home", return_value=tmp_path):
            result = auto_detect_ssh_key()

        assert result == ""


# ---------------------------------------------------------------------------
# auto_detect_ssh_exe
# ---------------------------------------------------------------------------


class TestAutoDetectSshExe:
    """Tests for auto_detect_ssh_exe()."""

    @pytest.mark.skipif(sys.platform == "win32", reason="Linux-specific test")
    def test_linux_finds_ssh_in_path(self):
        result = auto_detect_ssh_exe()
        # On a typical Linux system, ssh should be in PATH
        assert result == "" or "ssh" in result

    @pytest.mark.skipif(sys.platform == "win32", reason="Linux-specific test")
    def test_linux_returns_path_from_which(self):
        with patch("pygitmerge.utils.ssh_config.shutil.which", return_value="/usr/bin/ssh"):
            result = auto_detect_ssh_exe()
        assert result == "/usr/bin/ssh"

    @pytest.mark.skipif(sys.platform == "win32", reason="Linux-specific test")
    def test_linux_returns_empty_when_not_found(self):
        with patch("pygitmerge.utils.ssh_config.shutil.which", return_value=None):
            result = auto_detect_ssh_exe()
        assert result == ""


# ---------------------------------------------------------------------------
# check_key_permissions (Unix)
# ---------------------------------------------------------------------------


@pytest.mark.skipif(sys.platform == "win32", reason="Unix permission tests")
class TestCheckKeyPermissionsUnix:
    """Tests for check_key_permissions() on Unix."""

    def test_correct_permissions(self, tmp_path):
        key = tmp_path / "id_test"
        key.touch(mode=0o600)
        status, msg = check_key_permissions(str(key))
        assert status == PermissionStatus.OK

    def test_too_open_permissions(self, tmp_path):
        key = tmp_path / "id_test"
        key.touch(mode=0o644)
        status, msg = check_key_permissions(str(key))
        assert status == PermissionStatus.TOO_OPEN
        assert "0644" in msg or "0o644" in msg

    def test_not_found(self, tmp_path):
        status, msg = check_key_permissions(str(tmp_path / "nonexistent"))
        assert status == PermissionStatus.NOT_FOUND


# ---------------------------------------------------------------------------
# fix_key_permissions (Unix)
# ---------------------------------------------------------------------------


@pytest.mark.skipif(sys.platform == "win32", reason="Unix permission tests")
class TestFixKeyPermissionsUnix:
    """Tests for fix_key_permissions() on Unix."""

    def test_fixes_permissions(self, tmp_path):
        key = tmp_path / "id_test"
        key.touch(mode=0o644)
        success, msg = fix_key_permissions(str(key))
        assert success is True
        assert stat.S_IMODE(key.stat().st_mode) == 0o600

    def test_not_found(self, tmp_path):
        success, msg = fix_key_permissions(str(tmp_path / "nonexistent"))
        assert success is False


# ---------------------------------------------------------------------------
# get_env_with_ssh
# ---------------------------------------------------------------------------


class TestGetEnvWithSsh:
    """Tests for get_env_with_ssh()."""

    def test_no_settings_returns_base_env(self):
        base = {"PATH": "/usr/bin", "GIT_TERMINAL_PROMPT": "0"}
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("", ""),
        ):
            result = get_env_with_ssh(base)
        assert result == base
        assert "GIT_SSH_COMMAND" not in result

    def test_injects_ssh_command(self):
        base = {"PATH": "/usr/bin"}
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("/usr/bin/ssh", "/home/user/.ssh/id_ed25519"),
        ):
            result = get_env_with_ssh(base)
        assert "GIT_SSH_COMMAND" in result
        assert "/usr/bin/ssh" in result["GIT_SSH_COMMAND"]
        assert "id_ed25519" in result["GIT_SSH_COMMAND"]

    def test_preserves_existing_env(self):
        base = {"PATH": "/usr/bin", "CUSTOM_VAR": "value"}
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("/usr/bin/ssh", ""),
        ):
            result = get_env_with_ssh(base)
        assert result["CUSTOM_VAR"] == "value"
        assert result["PATH"] == "/usr/bin"

    def test_defaults_to_os_environ(self):
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("", ""),
        ):
            result = get_env_with_ssh()
        # Should contain typical env vars
        assert "PATH" in result

    def test_only_exe_no_key(self):
        base = {}
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("/usr/bin/ssh", ""),
        ):
            result = get_env_with_ssh(base)
        assert result["GIT_SSH_COMMAND"] == "/usr/bin/ssh"

    def test_plink_uses_git_ssh(self):
        base = {}
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("C:\\Program Files\\PuTTY\\plink.exe", ""),
        ):
            result = get_env_with_ssh(base)
        assert "GIT_SSH" in result
        assert result["GIT_SSH"] == "C:\\Program Files\\PuTTY\\plink.exe"
        assert "GIT_SSH_COMMAND" not in result


# ---------------------------------------------------------------------------
# is_ssh_auth_failure
# ---------------------------------------------------------------------------


class TestIsSshAuthFailure:
    """Tests for is_ssh_auth_failure()."""

    def test_permission_denied(self):
        assert is_ssh_auth_failure("Permission denied (publickey)")

    def test_could_not_read(self):
        assert is_ssh_auth_failure("fatal: Could not read from remote repository.")

    def test_host_key_verification(self):
        assert is_ssh_auth_failure("Host key verification failed.")

    def test_no_auth_methods(self):
        assert is_ssh_auth_failure("no supported authentication methods available")

    def test_normal_error_not_ssh(self):
        assert not is_ssh_auth_failure("fatal: not a git repository")

    def test_empty_string(self):
        assert not is_ssh_auth_failure("")

    def test_case_insensitive(self):
        assert is_ssh_auth_failure("PERMISSION DENIED (PUBLICKEY)")


# ---------------------------------------------------------------------------
# extract_host_from_remote_url
# ---------------------------------------------------------------------------


class TestExtractHostFromRemoteUrl:
    """Tests for extract_host_from_remote_url()."""

    def test_scp_style_github(self):
        assert extract_host_from_remote_url("git@github.com:user/repo.git") == "github.com"

    def test_scp_style_enterprise(self):
        assert extract_host_from_remote_url("git@git.example.com:team/project") == "git.example.com"

    def test_ssh_protocol(self):
        assert extract_host_from_remote_url("ssh://git@gitlab.com/user/repo") == "gitlab.com"

    def test_ssh_protocol_with_port(self):
        assert extract_host_from_remote_url("ssh://git@host.com:2222/repo") == "host.com"

    def test_https_returns_empty(self):
        assert extract_host_from_remote_url("https://github.com/user/repo") == ""

    def test_empty_returns_empty(self):
        assert extract_host_from_remote_url("") == ""


# ---------------------------------------------------------------------------
# detect_ssh_exe_type
# ---------------------------------------------------------------------------


class TestDetectSshExeType:
    """Tests for detect_ssh_exe_type()."""

    def test_openssh(self):
        assert detect_ssh_exe_type("/usr/bin/ssh") == "openssh"

    def test_plink(self):
        assert detect_ssh_exe_type("C:\\Program Files\\PuTTY\\plink.exe") == "plink"

    def test_plink_case_insensitive(self):
        assert detect_ssh_exe_type("C:\\PuTTY\\PLINK.EXE") == "plink"

    def test_empty_returns_openssh(self):
        assert detect_ssh_exe_type("") == "openssh"

    def test_ssh_exe_windows(self):
        assert detect_ssh_exe_type("C:\\Git\\usr\\bin\\ssh.exe") == "openssh"


# ---------------------------------------------------------------------------
# _append_port_hint_if_needed
# ---------------------------------------------------------------------------


class TestAppendPortHint:
    """Tests for _append_port_hint_if_needed()."""

    def test_connection_refused(self):
        result = _append_port_hint_if_needed("Connection refused")
        assert "Port 22" in result

    def test_connection_timed_out(self):
        result = _append_port_hint_if_needed("Connection timed out")
        assert "Port 22" in result

    def test_no_route(self):
        result = _append_port_hint_if_needed("No route to host")
        assert "Port 22" in result

    def test_normal_output_no_hint(self):
        result = _append_port_hint_if_needed("Successfully authenticated")
        assert "Port 22" not in result

    def test_permission_denied_no_hint(self):
        result = _append_port_hint_if_needed("Permission denied (publickey)")
        assert "Port 22" not in result


# ---------------------------------------------------------------------------
# test_ssh_connection — plink flags (Bug 2)
# ---------------------------------------------------------------------------


class TestTestSshConnectionPlink:
    """Tests for plink vs OpenSSH flag handling in test_ssh_connection()."""

    def test_plink_uses_batch_flag(self):
        """plink gets -batch instead of -T -o."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="Authenticated to github.com",
                stderr="",
                returncode=0,
            )
            ssh_connection_test("github.com", ssh_exe="/usr/bin/plink")
            cmd = mock_run.call_args[0][0]
            assert "-batch" in cmd
            assert "-T" not in cmd
            assert "-o" not in cmd

    def test_openssh_uses_T_flag(self):
        """OpenSSH gets -T -o StrictHostKeyChecking."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="",
                stderr="",
                returncode=1,
            )
            ssh_connection_test("github.com", ssh_exe="/usr/bin/ssh")
            cmd = mock_run.call_args[0][0]
            assert "-T" in cmd
            assert "StrictHostKeyChecking=accept-new" in " ".join(cmd)

    def test_plink_with_key(self):
        """plink passes -i flag for key."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(stdout="", stderr="", returncode=0)
            ssh_connection_test(
                "github.com",
                ssh_exe="/usr/bin/plink",
                key_path="/home/user/.ssh/id_rsa.ppk",
            )
            cmd = mock_run.call_args[0][0]
            assert "-i" in cmd
            assert "/home/user/.ssh/id_rsa.ppk" in cmd


# ---------------------------------------------------------------------------
# test_ssh_connection — success/failure phrases (Bug 3)
# ---------------------------------------------------------------------------


class TestTestSshConnectionPhrases:
    """Tests for success/failure phrase matching in test_ssh_connection()."""

    def test_authenticated_using_publickey_is_success(self):
        """'Authenticated using publickey' must NOT be treated as failure."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="",
                stderr="Authenticated to github.com using publickey",
                returncode=1,
            )
            success, output = ssh_connection_test("github.com", ssh_exe="/usr/bin/ssh")
            assert success is True

    def test_logged_in_as_bitbucket_is_success(self):
        """Bitbucket's 'logged in as' must be detected as success."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="logged in as username. You can use git or hg",
                stderr="",
                returncode=0,
            )
            success, _ = ssh_connection_test("bitbucket.org", ssh_exe="/usr/bin/ssh")
            assert success is True

    def test_permission_denied_publickey_is_failure(self):
        """Exact 'permission denied (publickey)' must be detected as failure."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="",
                stderr="Permission denied (publickey).",
                returncode=255,
            )
            success, _ = ssh_connection_test("github.com", ssh_exe="/usr/bin/ssh")
            assert success is False

    def test_welcome_to_is_success(self):
        """GitHub's 'welcome to' message must be success."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="",
                stderr="Hi user! You've successfully authenticated",
                returncode=1,
            )
            success, _ = ssh_connection_test("github.com", ssh_exe="/usr/bin/ssh")
            assert success is True

    def test_access_granted_is_success(self):
        """'access granted' (some Gitea versions) must be success."""
        with patch("pygitmerge.utils.ssh_config.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="Access granted",
                stderr="",
                returncode=0,
            )
            success, _ = ssh_connection_test("gitea.example.com", ssh_exe="/usr/bin/ssh")
            assert success is True


# ---------------------------------------------------------------------------
# extract_host_from_remote_url — IPv6 (Bug 3 Medium)
# ---------------------------------------------------------------------------


class TestExtractHostFromRemoteUrlIPv6:
    """Tests for IPv6 address handling in extract_host_from_remote_url()."""

    def test_ipv6_scp_style(self):
        assert extract_host_from_remote_url("git@[::1]:repo") == "[::1]"

    def test_ipv6_ssh_protocol(self):
        assert extract_host_from_remote_url("ssh://git@[::1]/repo") == "::1"

    def test_ipv6_ssh_with_port(self):
        assert extract_host_from_remote_url("ssh://git@[::1]:2222/repo") == "::1"

    def test_ipv6_full_address_scp(self):
        result = extract_host_from_remote_url("git@[2001:db8::1]:user/repo.git")
        assert result == "[2001:db8::1]"

    def test_ipv6_full_address_ssh(self):
        result = extract_host_from_remote_url("ssh://git@[2001:db8::1]/repo")
        assert result == "2001:db8::1"


# ---------------------------------------------------------------------------
# _check_key_permissions_unix — 0o400 (Bug 4 Medium)
# ---------------------------------------------------------------------------


@pytest.mark.skipif(sys.platform == "win32", reason="Unix permission tests")
class TestCheckKeyPermissions0400:
    """Tests for 0o400 (read-only) permission acceptance."""

    def test_400_permissions_accepted(self, tmp_path):
        """0o400 (read-only for owner) should be OK."""
        key = tmp_path / "id_test"
        key.touch(mode=0o400)
        status, _ = check_key_permissions(str(key))
        assert status == PermissionStatus.OK

    def test_644_still_rejected(self, tmp_path):
        """0o644 (group-readable) must still be TOO_OPEN."""
        key = tmp_path / "id_test"
        key.touch(mode=0o644)
        status, _ = check_key_permissions(str(key))
        assert status == PermissionStatus.TOO_OPEN

    def test_640_rejected(self, tmp_path):
        """0o640 (group-readable) must be TOO_OPEN."""
        key = tmp_path / "id_test"
        key.touch(mode=0o640)
        status, _ = check_key_permissions(str(key))
        assert status == PermissionStatus.TOO_OPEN


# ---------------------------------------------------------------------------
# get_env_with_ssh — GIT_TERMINAL_PROMPT (Bug 6 Low)
# ---------------------------------------------------------------------------


class TestGetEnvWithSshTerminalPrompt:
    """Tests for GIT_TERMINAL_PROMPT=0 default."""

    def test_sets_terminal_prompt_by_default(self):
        base = {"PATH": "/usr/bin"}
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("", ""),
        ):
            result = get_env_with_ssh(base)
        assert result["GIT_TERMINAL_PROMPT"] == "0"

    def test_does_not_override_explicit_value(self):
        base = {"PATH": "/usr/bin", "GIT_TERMINAL_PROMPT": "1"}
        with patch(
            "pygitmerge.utils.ssh_config.load_ssh_settings",
            return_value=("", ""),
        ):
            result = get_env_with_ssh(base)
        assert result["GIT_TERMINAL_PROMPT"] == "1"


# ---------------------------------------------------------------------------
# auto_detect_ssh_key — fallback without .pub (Bug 7 Low)
# ---------------------------------------------------------------------------


class TestAutoDetectSshKeyWithoutPub:
    """Tests for SSH key detection without .pub file."""

    def test_finds_key_without_pub_as_fallback(self, tmp_path):
        """Private key without .pub should be found as fallback."""
        ssh_dir = tmp_path / ".ssh"
        ssh_dir.mkdir()
        (ssh_dir / "id_ed25519").touch()
        # No .pub file

        with patch("pygitmerge.utils.ssh_config.Path.home", return_value=tmp_path):
            result = auto_detect_ssh_key()

        assert "id_ed25519" in result

    def test_prefers_key_with_pub_over_without(self, tmp_path):
        """Key pair (with .pub) is preferred over key-only."""
        ssh_dir = tmp_path / ".ssh"
        ssh_dir.mkdir()
        # ed25519 without .pub
        (ssh_dir / "id_ed25519").touch()
        # rsa WITH .pub
        (ssh_dir / "id_rsa").touch()
        (ssh_dir / "id_rsa.pub").touch()

        with patch("pygitmerge.utils.ssh_config.Path.home", return_value=tmp_path):
            result = auto_detect_ssh_key()

        assert "id_rsa" in result
        assert "id_ed25519" not in result
