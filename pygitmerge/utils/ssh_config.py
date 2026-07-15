# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""SSH configuration utilities for PyGitMerge.

Handles auto-detection of SSH executables and keys, permission checks,
GIT_SSH_COMMAND construction, and connection testing.
"""

from __future__ import annotations

import logging
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QSettings

from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

logger = logging.getLogger(__name__)

# QSettings keys
_KEY_SSH_EXE = "ssh/executable"
_KEY_SSH_KEY = "ssh/private_key"

# Legacy key for migration
_KEY_SSH_PREFERRED = "ssh/preferred_key"

# Prioritized private key file names (Ed25519 > RSA > ECDSA > DSA)
_KEY_NAMES = ["id_ed25519", "id_rsa", "id_ecdsa", "id_dsa"]

# Windows system/group accounts that SSH accepts (not "other users")
_WINDOWS_SYSTEM_ACCOUNTS = {
    "system",
    "administrators",
    "builtin",
    "creator owner",
    "everyone",
    "nt authority",
    "network service",
    "local service",
}


# ---------------------------------------------------------------------------
# Auto-Detection
# ---------------------------------------------------------------------------


def auto_detect_ssh_exe() -> str:
    """Find the best SSH executable for the current platform.

    Priority on Windows:
    1. ssh.exe bundled with Git installation (Git Bash SSH / MSYS2)
    2. PuTTY plink.exe (common in enterprise environments)
    3. %PROGRAMFILES%\\OpenSSH\\ssh.exe
    4. C:\\Windows\\System32\\OpenSSH\\ssh.exe
    5. 'ssh' from PATH (any other installation)

    On Linux/macOS: just 'ssh' from PATH.

    Returns:
        Absolute path to ssh executable, or empty string if not found.
    """
    if sys.platform == "win32":
        # Strategy 1: Git-bundled SSH (preferred)
        git_exe = shutil.which("git")
        if git_exe:
            git_path = Path(git_exe).resolve()
            for parent in git_path.parents:
                candidate = parent / "usr" / "bin" / "ssh.exe"
                if candidate.exists():
                    logger.debug("Found Git SSH at %s", candidate)
                    return str(candidate)

        # Strategy 1b: git --exec-path hint (works with Scoop/Winget shims)
        try:
            result = subprocess.run(
                ["git", "--exec-path"],
                capture_output=True,
                text=True,
                timeout=5,
                **get_subprocess_kwargs(),
            )
            if result.returncode == 0:
                exec_path = Path(result.stdout.strip())
                for parent in [exec_path] + list(exec_path.parents)[:3]:
                    candidate = parent / "usr" / "bin" / "ssh.exe"
                    if candidate.exists():
                        logger.debug("Found Git SSH via exec-path at %s", candidate)
                        return str(candidate)
        except Exception:
            pass

        # Strategy 1c: Known Scoop/Winget installation paths
        scoop_candidates = [
            Path.home() / "scoop" / "apps" / "git" / "current" / "usr" / "bin" / "ssh.exe",
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Programs"
            / "Git"
            / "usr"
            / "bin"
            / "ssh.exe",
        ]
        for candidate in scoop_candidates:
            if candidate.exists():
                logger.debug("Found Git SSH at Scoop/Winget path: %s", candidate)
                return str(candidate)

        # Strategy 2: PuTTY plink.exe (enterprise environments)
        plink = shutil.which("plink")
        if not plink:
            for candidate_path in [
                Path(os.environ.get("PROGRAMFILES", "")) / "PuTTY" / "plink.exe",
                Path(os.environ.get("PROGRAMFILES(X86)", "")) / "PuTTY" / "plink.exe",
                Path.home() / "AppData" / "Local" / "Programs" / "PuTTY" / "plink.exe",
            ]:
                if candidate_path.exists():
                    plink = str(candidate_path)
                    break
        if plink:
            logger.debug("Found PuTTY plink at %s", plink)
            return plink

        # Strategy 3: OpenSSH for Windows (optional feature)
        prog_files = os.environ.get("PROGRAMFILES", "C:\\Program Files")
        candidate = Path(prog_files) / "OpenSSH" / "ssh.exe"
        if candidate.exists():
            logger.debug("Found OpenSSH at %s", candidate)
            return str(candidate)

        # Strategy 4: Windows built-in OpenSSH
        sys_root = os.environ.get("SYSTEMROOT", "C:\\Windows")
        sys32 = Path(sys_root) / "System32" / "OpenSSH" / "ssh.exe"
        if sys32.exists():
            logger.debug("Found System32 OpenSSH at %s", sys32)
            return str(sys32)

        # Strategy 5: PATH fallback
        found = shutil.which("ssh")
        if found:
            return found

        return ""
    else:
        # Linux / macOS
        return shutil.which("ssh") or ""


def detect_ssh_exe_type(exe_path: str) -> str:
    """Determine whether an SSH executable is OpenSSH or PuTTY plink.

    Returns:
        ``"plink"`` if the executable is PuTTY plink, ``"openssh"`` otherwise.
    """
    if not exe_path:
        return "openssh"
    name = Path(exe_path).name.lower()
    return "plink" if "plink" in name else "openssh"


def auto_detect_ssh_key() -> str:
    """Find the best SSH private key in ~/.ssh/.

    Prefers Ed25519 > RSA > ECDSA > DSA.
    First priority: keys with matching .pub file (full pair).
    Second priority: private keys without .pub (work with ``-i`` but not SSH agent).

    Returns:
        Absolute path to private key file, or empty string if not found.
    """
    ssh_dir = Path.home() / ".ssh"

    # First: keys with .pub (complete pair — agent-compatible)
    for name in _KEY_NAMES:
        priv = ssh_dir / name
        pub = ssh_dir / f"{name}.pub"
        if priv.exists() and pub.exists():
            logger.debug("Found SSH key pair: %s", priv)
            return str(priv)

    # Fallback: private keys without .pub (work with -i flag)
    for name in _KEY_NAMES:
        priv = ssh_dir / name
        if priv.exists():
            logger.debug("Found SSH private key (no .pub): %s", priv)
            return str(priv)

    return ""


# ---------------------------------------------------------------------------
# Permission Check & Fix
# ---------------------------------------------------------------------------


class PermissionStatus:
    """Result constants for key permission checks."""

    OK = "ok"
    TOO_OPEN = "too_open"
    NOT_FOUND = "not_found"
    ERROR = "error"


def check_key_permissions(key_path: str) -> tuple[str, str]:
    """Check if the SSH private key has correct permissions.

    On Unix: file must be 0o600 (owner read/write only).
    On Windows: only the current user should have access (ACL check).

    Returns:
        Tuple of (status, message). Status is a PermissionStatus constant.
    """
    path = Path(key_path)
    if not path.exists():
        return PermissionStatus.NOT_FOUND, f"Key not found: {key_path}"

    try:
        if sys.platform == "win32":
            return _check_key_permissions_windows(path)
        else:
            return _check_key_permissions_unix(path)
    except Exception as e:
        logger.exception("Permission check failed for %s", key_path)
        return PermissionStatus.ERROR, str(e)


def _check_key_permissions_unix(path: Path) -> tuple[str, str]:
    """Unix permission check: group/other bits must be unset.

    SSH accepts 0o600 (rw-------) and 0o400 (r--------).
    """
    mode = path.stat().st_mode
    perms = stat.S_IMODE(mode)

    # SSH requires: no group/other bits, owner has at least read
    if perms & 0o077 == 0 and perms & 0o400:
        return PermissionStatus.OK, f"Permissions correct ({oct(perms)})"

    octal = oct(perms)
    return (
        PermissionStatus.TOO_OPEN,
        f"Permissions too open ({octal}). "
        f"SSH requires group and other bits to be unset (e.g. 0600 or 0400).",
    )


def _check_key_permissions_windows(path: Path) -> tuple[str, str]:
    """Windows permission check via icacls.

    Checks for inherited permissions and access by other users.
    """
    try:
        result = subprocess.run(
            ["icacls", str(path)],
            capture_output=True,
            text=True,
            timeout=5,
            **get_subprocess_kwargs(),
        )
        output = result.stdout
        username = os.environ.get("USERNAME", "").lower()
        lines = [line.strip() for line in output.splitlines() if line.strip()]

        has_inherited = any("(I)" in line for line in lines)
        other_users = []
        for line in lines:
            if ":" not in line:
                continue
            line_lower = line.lower()
            if username in line_lower:
                continue
            if any(account in line_lower for account in _WINDOWS_SYSTEM_ACCOUNTS):
                continue
            other_users.append(line)

        if has_inherited:
            return (
                PermissionStatus.TOO_OPEN,
                "Key has inherited permissions. SSH will reject this key.",
            )
        if other_users:
            return (
                PermissionStatus.TOO_OPEN,
                "Other users may have access to this key.",
            )

        return PermissionStatus.OK, "Permissions look correct (owner only)."

    except FileNotFoundError:
        return PermissionStatus.OK, "Permission check not available (icacls not found)."


def fix_key_permissions(key_path: str) -> tuple[bool, str]:
    """Fix SSH private key permissions.

    On Unix: chmod 600.
    On Windows: icacls — remove inheritance, grant owner read-only.

    Returns:
        Tuple of (success, message).
    """
    path = Path(key_path)
    if not path.exists():
        return False, f"Key not found: {key_path}"

    try:
        if sys.platform == "win32":
            return _fix_key_permissions_windows(path)
        else:
            path.chmod(0o600)
            return True, "Permissions set to 0600 (owner read/write only)."
    except Exception as e:
        logger.exception("Permission fix failed for %s", key_path)
        return False, f"Could not fix permissions: {e}"


def _fix_key_permissions_windows(path: Path) -> tuple[bool, str]:
    """Windows: Use icacls to remove inheritance and restrict access."""
    username = os.environ.get("USERNAME", "")
    str_path = str(path)
    kwargs = get_subprocess_kwargs()

    try:
        # Step 1: Remove inheritance
        r1 = subprocess.run(
            ["icacls", str_path, "/inheritance:r"],
            capture_output=True,
            text=True,
            timeout=5,
            **kwargs,
        )
        if r1.returncode != 0:
            return False, f"icacls inheritance removal failed: {r1.stderr.strip()}"

        # Step 2: Grant only the current user read access
        r2 = subprocess.run(
            ["icacls", str_path, "/grant:r", f"{username}:R"],
            capture_output=True,
            text=True,
            timeout=5,
            **kwargs,
        )
        if r2.returncode != 0:
            return False, f"icacls grant failed: {r2.stderr.strip()}"

        return True, f"Permissions corrected: only {username} has access."

    except FileNotFoundError:
        return False, "icacls not found. Cannot fix permissions automatically."


# ---------------------------------------------------------------------------
# SSH Error Detection
# ---------------------------------------------------------------------------

_SSH_FAILURE_PHRASES = [
    "permission denied (publickey)",
    "could not read from remote repository",
    "no supported authentication methods available",
    "publickey,gssapi",
    "host key verification failed",
]


def is_ssh_auth_failure(error_msg: str) -> bool:
    """Check if an error message indicates an SSH authentication failure.

    Used by push/fetch/clone CLI paths to detect SSH errors and raise
    SSHAuthenticationFailedError instead of generic GitOperationError.
    """
    lower = error_msg.lower()
    return any(phrase in lower for phrase in _SSH_FAILURE_PHRASES)


_PORT_HINT_PHRASES = [
    "connection refused",
    "connection timed out",
    "network is unreachable",
    "no route to host",
    "timed out",
]


def _append_port_hint_if_needed(output: str) -> str:
    """Append a port-22 firewall hint if the output suggests a network issue."""
    lower = output.lower()
    if any(phrase in lower for phrase in _PORT_HINT_PHRASES):
        output += (
            "\n\n"
            "Hint: Port 22 might be blocked by a firewall.\n"
            "Many Git servers (GitHub, GitLab) also allow SSH over port 443.\n"
            "See docs: SSH Configuration > Port 22 blocked."
        )
    return output


# ---------------------------------------------------------------------------
# URL Parsing
# ---------------------------------------------------------------------------


def extract_host_from_remote_url(url: str) -> str:
    """Extract hostname from a git remote URL.

    Examples:
        >>> extract_host_from_remote_url("git@github.com:user/repo.git")
        'github.com'
        >>> extract_host_from_remote_url("ssh://git@gitlab.com/user/repo")
        'gitlab.com'
        >>> extract_host_from_remote_url("https://github.com/user/repo")
        ''
        >>> extract_host_from_remote_url("git@[::1]:repo")
        '[::1]'
    """
    if not url:
        return ""
    # SCP-Style: git@host:path or git@[::1]:path
    if url.startswith("git@") and ":" in url:
        host_part = url[4:]
        if host_part.startswith("["):
            # IPv6: git@[::1]:path → keep brackets for SSH
            bracket_end = host_part.find("]")
            if bracket_end != -1:
                return host_part[: bracket_end + 1]
        return host_part.split(":")[0]
    # SSH protocol: ssh://user@host/path or ssh://user@[::1]/path
    if url.startswith("ssh://"):
        part = url[6:]
        if "@" in part:
            part = part.split("@", 1)[1]
        if part.startswith("["):
            # IPv6: [::1]:port/path or [::1]/path → strip brackets
            bracket_end = part.find("]")
            if bracket_end != -1:
                return part[1:bracket_end]
        return part.split("/")[0].split(":")[0]
    return ""


# ---------------------------------------------------------------------------
# GIT_SSH_COMMAND Construction
# ---------------------------------------------------------------------------


def build_git_ssh_command(ssh_exe: str, key_path: str = "") -> str:
    """Build the GIT_SSH_COMMAND environment variable value.

    Examples:
        >>> build_git_ssh_command("/usr/bin/ssh")
        '/usr/bin/ssh'
        >>> build_git_ssh_command("C:\\\\Git\\\\usr\\\\bin\\\\ssh.exe", "C:\\\\Users\\\\Anna\\\\.ssh\\\\id_ed25519")
        '"C:\\\\Git\\\\usr\\\\bin\\\\ssh.exe" -i "C:\\\\Users\\\\Anna\\\\.ssh\\\\id_ed25519"'

    Returns:
        String suitable for GIT_SSH_COMMAND, or empty string if ssh_exe is empty.
    """
    if not ssh_exe:
        return ""

    cmd = f'"{ssh_exe}"' if " " in ssh_exe else ssh_exe
    if key_path:
        quoted_key = f'"{key_path}"' if " " in key_path else key_path
        cmd += f" -i {quoted_key}"
    return cmd


def get_env_with_ssh(base_env: dict | None = None) -> dict:
    """Return environment dict with SSH config injected (if configured).

    For OpenSSH: sets ``GIT_SSH_COMMAND``.
    For PuTTY plink: sets ``GIT_SSH`` (plink does not support GIT_SSH_COMMAND).

    Use this in every subprocess call that runs SSH-relevant git commands
    (push, fetch, pull, clone, ls-remote).

    Args:
        base_env: Base environment dict. Defaults to os.environ.

    Returns:
        Environment dict with SSH config set if SSH settings are configured.
    """
    env = dict(base_env or os.environ)
    env.setdefault("GIT_TERMINAL_PROMPT", "0")
    ssh_exe, key_path = load_ssh_settings()

    if ssh_exe:
        exe_type = detect_ssh_exe_type(ssh_exe)
        if exe_type == "plink":
            # plink uses GIT_SSH, not GIT_SSH_COMMAND
            env["GIT_SSH"] = ssh_exe
            logger.debug("GIT_SSH = %s (plink)", ssh_exe)
        else:
            cmd = build_git_ssh_command(ssh_exe, key_path)
            env["GIT_SSH_COMMAND"] = cmd
            logger.debug("GIT_SSH_COMMAND = %s", cmd)

    return env


# ---------------------------------------------------------------------------
# QSettings persistence
# ---------------------------------------------------------------------------


def load_ssh_settings() -> tuple[str, str]:
    """Load SSH settings from QSettings.

    Handles migration from the legacy 'ssh/preferred_key' key.

    Returns:
        Tuple of (ssh_exe, key_path). Both may be empty strings.
    """
    settings = QSettings("PyGitMerge", "PyGitMerge")

    # Migration: old key -> new key
    if not settings.value(_KEY_SSH_KEY) and settings.value(_KEY_SSH_PREFERRED):
        settings.setValue(_KEY_SSH_KEY, settings.value(_KEY_SSH_PREFERRED))
        settings.remove(_KEY_SSH_PREFERRED)

    ssh_exe = settings.value(_KEY_SSH_EXE, "")
    key_path = settings.value(_KEY_SSH_KEY, "")
    return ssh_exe, key_path


def save_ssh_settings(ssh_exe: str, key_path: str) -> None:
    """Save SSH settings to QSettings."""
    settings = QSettings("PyGitMerge", "PyGitMerge")
    settings.setValue(_KEY_SSH_EXE, ssh_exe)
    settings.setValue(_KEY_SSH_KEY, key_path)


# ---------------------------------------------------------------------------
# Connection Test
# ---------------------------------------------------------------------------


def test_ssh_connection(host: str, ssh_exe: str = "", key_path: str = "") -> tuple[bool, str]:
    """Test SSH authentication against a host.

    Runs: ssh -T -o StrictHostKeyChecking=accept-new [-i key_path] git@host

    Returns:
        Tuple of (success, output).
        success=True if the server acknowledged authentication.
    """
    if not ssh_exe:
        ssh_exe = shutil.which("ssh") or "ssh"

    exe_type = detect_ssh_exe_type(ssh_exe)

    if exe_type == "plink":
        # plink does not support OpenSSH flags like -T or -o
        # -batch suppresses interactive prompts
        cmd = [ssh_exe, "-batch"]
        if key_path:
            cmd += ["-i", key_path]
    else:
        cmd = [ssh_exe, "-T", "-o", "StrictHostKeyChecking=accept-new"]
        if key_path:
            cmd += ["-i", key_path]

    if "@" not in host:
        host = f"git@{host}"
    cmd.append(host)

    logger.info("Testing SSH: %s", " ".join(cmd))
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=15,
            **get_subprocess_kwargs(),
        )
        output = (result.stdout + result.stderr).strip()

        success_phrases = [
            "successfully authenticated",
            "welcome to",
            "you've successfully",
            "logged in as",
            "authenticated to",
            "access granted",
        ]
        failure_phrases = [
            "permission denied (publickey)",
            "permission denied (password)",
            "could not read from remote repository",
            "connection refused",
            "no route to host",
            "host key verification failed",
            "no supported authentication methods available",
        ]

        lower = output.lower()
        success = any(p in lower for p in success_phrases)
        if not success:
            if any(p in lower for p in failure_phrases):
                success = False

        # Port-22 / firewall hint
        output = _append_port_hint_if_needed(output)

        return success, output or "(no output)"

    except subprocess.TimeoutExpired:
        return (
            False,
            _append_port_hint_if_needed("Connection timed out after 15 seconds."),
        )
    except FileNotFoundError:
        return False, f"SSH executable not found: {ssh_exe}"
    except Exception as e:
        return False, str(e)
