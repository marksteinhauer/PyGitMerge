# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Git credential handling for pygit2."""

import logging
import sys
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlparse

import pygit2
from pygit2 import credentials as pygit2_creds

from pygitmerge.core.exceptions import (
    CredentialRequiredError,
    SSHAuthenticationFailedError,
    SSHPassphraseRequiredError,
)

logger = logging.getLogger(__name__)


class GitCredentialCallbacks(pygit2.RemoteCallbacks):
    """
    Remote callbacks that handle SSH and HTTPS authentication.

    Supports:
    - SSH key authentication (id_rsa, id_ed25519)
    - SSH agent
    - Username from URL for SSH
    - Git credential helper for HTTPS
    - Interactive credential prompt via callback

    The callback system allows the UI to provide credentials interactively
    when automatic methods fail.
    """

    def __init__(
        self,
        credential_callback: Callable[[str, int], tuple[str, str] | None] | None = None,
        passphrase_callback: Callable[[str], str | None] | None = None,
    ):
        """
        Initialize credential callbacks.

        Args:
            credential_callback: Optional callback for interactive credential input.
                                 Called with (url, allowed_types) and should return
                                 (username, password) or None if cancelled.
            passphrase_callback: Optional callback for SSH passphrase input.
                                 Called with (key_path) and should return the
                                 passphrase or None if cancelled.
        """
        super().__init__()
        self._ssh_key_paths = self._find_ssh_keys()
        self._credential_callback = credential_callback
        self._passphrase_callback = passphrase_callback
        self._cached_credentials: dict[str, tuple[str, str]] = {}
        self._cached_passphrases: dict[str, str] = {}
        self._ssh_attempt_index: int = 0
        self._ssh_methods: list[tuple[str, object]] | None = None
        self._last_ssh_key_used: str | None = None
        self._preferred_ssh_key = self._load_preferred_ssh_key()

    def _find_ssh_keys(self) -> list[tuple[Path, Path]]:
        """Find available SSH key pairs."""
        ssh_dir = Path.home() / ".ssh"
        key_pairs = []

        # Common key names in preference order
        key_names = ["id_ed25519", "id_rsa", "id_ecdsa", "id_dsa"]

        for name in key_names:
            private_key = ssh_dir / name
            public_key = ssh_dir / f"{name}.pub"

            if private_key.exists() and public_key.exists():
                key_pairs.append((public_key, private_key))

        return key_pairs

    def set_credentials(self, url: str, username: str, password: str) -> None:
        """
        Set credentials for a URL (used by UI after user input).

        Args:
            url: The repository URL
            username: Username to use
            password: Password or token to use
        """
        # Extract host from URL for caching
        host = self._extract_host(url)
        self._cached_credentials[host] = (username, password)

    def set_passphrase(self, key_path: str, passphrase: str) -> None:
        """
        Set passphrase for an SSH key (used by UI after user input).

        Args:
            key_path: Path to the SSH key
            passphrase: The passphrase
        """
        self._cached_passphrases[key_path] = passphrase

    def _extract_host(self, url: str) -> str:
        """Extract host from URL for credential caching.

        Handles HTTPS/HTTP URLs and SSH URLs (git@host:path format).
        """
        if not url:
            return ""

        # Handle standard URLs (https://, http://, ssh://)
        if "://" in url:
            try:
                parsed = urlparse(url)
                return parsed.netloc.split("@")[-1] if parsed.netloc else url
            except Exception:
                return url

        # Handle SSH shorthand (git@github.com:user/repo.git)
        if url.startswith("git@") and ":" in url:
            try:
                return url.split("@")[1].split(":")[0]
            except IndexError:
                return url

        return url

    def credentials(
        self,
        url: str,
        username_from_url: str | None,
        allowed_types: int,
    ):
        """
        Callback to provide credentials for remote operations.

        Args:
            url: The URL being accessed
            username_from_url: Username extracted from URL (if any)
            allowed_types: Bitmask of allowed credential types

        Returns:
            Appropriate credentials object

        Raises:
            CredentialRequiredError: When no credentials could be obtained
                                     and user input is required
            SSHPassphraseRequiredError: When an SSH key needs a passphrase
        """
        logger.debug(
            f"Credentials requested for {url}, "
            f"username={username_from_url}, "
            f"allowed_types={allowed_types}"
        )

        username = username_from_url or "git"
        host = self._extract_host(url)

        # 1. Try SSH authentication (cascading through methods)
        if allowed_types & pygit2.GIT_CREDENTIAL_SSH_KEY:
            cred = self._try_next_ssh_method(url, username)
            if cred:
                return cred

        # 2. Try cached credentials (from previous user input)
        if allowed_types & pygit2.GIT_CREDENTIAL_USERPASS_PLAINTEXT:
            if host in self._cached_credentials:
                user, passwd = self._cached_credentials[host]
                logger.debug(f"Using cached credentials for {host}")
                return pygit2_creds.UserPass(user, passwd)

        # 3. Try system keyring (secure persistent storage)
        if allowed_types & pygit2.GIT_CREDENTIAL_USERPASS_PLAINTEXT:
            keyring_creds = self._get_from_keyring(host)
            if keyring_creds:
                # Cache for this session
                self._cached_credentials[host] = keyring_creds
                logger.debug(f"Got credentials from keyring for {host}")
                return pygit2_creds.UserPass(keyring_creds[0], keyring_creds[1])

        # 5. Try git credential helper
        if allowed_types & pygit2.GIT_CREDENTIAL_USERPASS_PLAINTEXT:
            creds = self._get_git_credentials(url)
            if creds:
                logger.debug(f"Got credentials from git credential helper for {host}")
                return pygit2_creds.UserPass(creds[0], creds[1])

        # 6. Try interactive callback if available
        if allowed_types & pygit2.GIT_CREDENTIAL_USERPASS_PLAINTEXT:
            if self._credential_callback:
                result = self._credential_callback(url, allowed_types)
                if result:
                    user, passwd = result
                    self._cached_credentials[host] = result
                    return pygit2_creds.UserPass(user, passwd)

        # 7. For username-only requests (SSH handshake)
        if allowed_types & pygit2.GIT_CREDENTIAL_USERNAME:
            return pygit2_creds.Username(username)

        # 8. Try default credentials (NTLM/Kerberos on Windows, Kerberos on Linux/macOS)
        if allowed_types & pygit2.GIT_CREDENTIAL_DEFAULT:
            logger.debug(f"Trying default system credentials on {sys.platform}")
            # On Windows: NTLM/Kerberos via Windows Security Support Provider
            # On Linux/macOS: Kerberos if configured (e.g., for Active Directory)
            # Returning None here signals libgit2 to use the system's default auth
            # This is intentional and different from the error case below
            return None

        # 9. No credentials found - raise error to signal UI should prompt
        logger.warning(f"No credentials found for {url}, allowed_types={allowed_types}")
        raise CredentialRequiredError(
            url=url,
            allowed_types=allowed_types,
            message=f"Authentication required for {url}. Please provide credentials.",
        )

    def _load_preferred_ssh_key(self) -> tuple[Path, Path] | None:
        """Load preferred SSH key from QSettings.

        Returns (pub_path, priv_path) tuple. If no .pub file exists,
        returns (priv, priv) as fallback — libgit2 accepts this for
        direct key auth and ignores the pub path when the private key
        is directly readable.
        """
        from pygitmerge.utils.ssh_config import load_ssh_settings

        _, key_path = load_ssh_settings()
        if key_path:
            priv = Path(key_path)
            if not priv.exists():
                return None
            pub = Path(f"{key_path}.pub")
            if pub.exists():
                return (pub, priv)
            # Key without .pub: works with direct key auth (no agent support)
            logger.debug(f"SSH key '{priv.name}' has no .pub file — using direct key auth")
            return (priv, priv)
        return None

    def _build_ssh_methods(self, username: str) -> list[tuple[str, object]]:
        """Build ordered list of SSH auth methods to try.

        Each entry is (method_name, credential_object).
        libgit2 calls credentials() again when a method fails,
        so we advance through the list one by one.
        """
        methods: list[tuple[str, object]] = []

        # 1. Preferred key from settings (tried first)
        if self._preferred_ssh_key:
            pub, priv = self._preferred_ssh_key
            passphrase = self._cached_passphrases.get(str(priv), "")
            try:
                cred = pygit2_creds.Keypair(
                    username,
                    str(pub),
                    str(priv),
                    passphrase,
                )
                methods.append((f"preferred:{priv.name}", cred))
            except pygit2.GitError as e:
                logger.debug(f"Preferred key {priv.name} failed to load: {e}")

        # 2. SSH agent
        try:
            methods.append(("agent", pygit2_creds.KeypairFromAgent(username)))
        except pygit2.GitError as e:
            logger.debug(f"SSH agent not available: {e}")

        # 3. Disk keys (skip preferred if already added)
        for public_key, private_key in self._ssh_key_paths:
            if self._preferred_ssh_key and private_key == self._preferred_ssh_key[1]:
                continue
            passphrase = self._cached_passphrases.get(str(private_key), "")
            try:
                cred = pygit2_creds.Keypair(
                    username,
                    str(public_key),
                    str(private_key),
                    passphrase,
                )
                methods.append((f"disk:{private_key.name}", cred))
            except pygit2.GitError as e:
                error_str = str(e).lower()
                if "passphrase" in error_str or "decrypt" in error_str:
                    if self._passphrase_callback:
                        pp = self._passphrase_callback(str(private_key))
                        if pp:
                            self._cached_passphrases[str(private_key)] = pp
                            try:
                                cred = pygit2_creds.Keypair(
                                    username,
                                    str(public_key),
                                    str(private_key),
                                    pp,
                                )
                                methods.append((f"disk:{private_key.name}", cred))
                                continue
                            except pygit2.GitError:
                                pass
                    raise SSHPassphraseRequiredError(str(private_key))
                logger.debug(f"SSH key {private_key.name} failed to load: {e}")

        return methods

    def _try_next_ssh_method(self, url: str, username: str):
        """Try the next SSH auth method in the cascade.

        Each call from libgit2 means the previous method failed.
        Returns the next credential or raises SSHAuthenticationFailedError.
        """
        # Build method list on first call
        if self._ssh_methods is None:
            self._ssh_methods = self._build_ssh_methods(username)
            self._ssh_attempt_index = 0

        if self._ssh_attempt_index < len(self._ssh_methods):
            name, cred = self._ssh_methods[self._ssh_attempt_index]
            self._ssh_attempt_index += 1
            logger.debug(f"SSH attempt #{self._ssh_attempt_index}: {name}")

            # Track which key is being tried for auto-save
            if name.startswith(("preferred:", "disk:")):
                key_name = name.split(":", 1)[1]
                for _pub, priv in self._ssh_key_paths:
                    if priv.name == key_name:
                        self._last_ssh_key_used = str(priv)
                        break
                if self._preferred_ssh_key:
                    _pub, priv = self._preferred_ssh_key
                    if priv.name == key_name:
                        self._last_ssh_key_used = str(priv)

            return cred

        # All methods exhausted
        tried = [name for name, _ in self._ssh_methods]
        logger.warning(f"All SSH methods exhausted for {url}: {tried}")
        raise SSHAuthenticationFailedError(url=url, tried_methods=tried)

    def reset_ssh_state(self) -> None:
        """Reset SSH auth state for a new operation."""
        self._ssh_methods = None
        self._ssh_attempt_index = 0
        self._last_ssh_key_used = None

    def on_ssh_success(self) -> None:
        """Save the working SSH key to settings after successful auth."""
        if self._last_ssh_key_used:
            from pygitmerge.utils.ssh_config import load_ssh_settings, save_ssh_settings

            ssh_exe, current_key = load_ssh_settings()
            if current_key != self._last_ssh_key_used:
                save_ssh_settings(ssh_exe, self._last_ssh_key_used)
                logger.info(f"Auto-saved working SSH key: {self._last_ssh_key_used}")
        self.reset_ssh_state()

    def _get_git_credentials(self, url: str) -> tuple[str, str] | None:
        """
        Try to get credentials from git credential helper.

        This uses the same credential storage as the git command line.
        """
        import subprocess

        try:
            # Parse URL to get protocol and host
            if url.startswith("https://"):
                protocol = "https"
                host = url.split("//")[1].split("/")[0]
            elif url.startswith("http://"):
                protocol = "http"
                host = url.split("//")[1].split("/")[0]
            else:
                return None

            # Ask git credential helper
            from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

            input_data = f"protocol={protocol}\nhost={host}\n\n"
            result = subprocess.run(
                ["git", "credential", "fill"],
                input=input_data,
                capture_output=True,
                text=True,
                timeout=5,
                **get_subprocess_kwargs(),
            )

            if result.returncode == 0:
                username = None
                password = None
                for line in result.stdout.splitlines():
                    if line.startswith("username="):
                        username = line.split("=", 1)[1]
                    elif line.startswith("password="):
                        password = line.split("=", 1)[1]

                if username and password:
                    return (username, password)

        except (subprocess.TimeoutExpired, subprocess.SubprocessError, FileNotFoundError):
            pass

        return None

    def store_credentials(self, url: str, username: str, password: str) -> bool:
        """
        Store credentials securely.

        Tries multiple storage methods in order of preference:
        1. System keyring (Windows Credential Manager, macOS Keychain, Linux Secret Service)
        2. Git credential helper

        Args:
            url: The repository URL
            username: Username to store
            password: Password/token to store

        Returns:
            True if stored successfully, False otherwise
        """
        host = self._extract_host(url)
        stored = False

        # Try keyring first (most secure and cross-platform)
        try:
            from pygitmerge.utils.keyring_storage import get_keyring_storage

            storage = get_keyring_storage()
            if storage.is_available():
                stored = storage.store(host, username, password)
                if stored:
                    logger.info(f"Stored credentials in system keyring for {host}")
                    return True
        except ImportError:
            logger.debug("Keyring module not available")
        except Exception as e:
            logger.warning(f"Failed to store in keyring: {e}")

        # Fall back to git credential helper
        stored = self._store_in_git_credential_helper(url, username, password)
        if stored:
            logger.info(f"Stored credentials via git credential helper for {host}")
        return stored

    def _store_in_git_credential_helper(self, url: str, username: str, password: str) -> bool:
        """Store credentials using git credential helper."""
        import subprocess

        try:
            if url.startswith("https://"):
                protocol = "https"
                host = url.split("//")[1].split("/")[0]
            elif url.startswith("http://"):
                protocol = "http"
                host = url.split("//")[1].split("/")[0]
            else:
                return False

            from pygitmerge.utils.subprocess_helper import get_subprocess_kwargs

            input_data = (
                f"protocol={protocol}\nhost={host}\nusername={username}\npassword={password}\n\n"
            )

            result = subprocess.run(
                ["git", "credential", "store"],
                input=input_data,
                capture_output=True,
                text=True,
                timeout=5,
                **get_subprocess_kwargs(),
            )

            return result.returncode == 0

        except (subprocess.TimeoutExpired, subprocess.SubprocessError, FileNotFoundError):
            return False

    def _get_from_keyring(self, host: str) -> tuple[str, str] | None:
        """Try to get credentials from system keyring."""
        try:
            from pygitmerge.utils.keyring_storage import get_keyring_storage

            storage = get_keyring_storage()
            if storage.is_available():
                cred = storage.get(host)
                if cred:
                    logger.debug(f"Got credentials from keyring for {host}")
                    return (cred.username, cred.password)
        except ImportError:
            pass
        except Exception as e:
            logger.warning(f"Failed to get from keyring: {e}")
        return None


def get_remote_callbacks(
    credential_callback: Callable[[str, int], tuple[str, str] | None] | None = None,
    passphrase_callback: Callable[[str], str | None] | None = None,
) -> GitCredentialCallbacks:
    """
    Get configured remote callbacks for authentication.

    Args:
        credential_callback: Optional callback for interactive credential input
        passphrase_callback: Optional callback for SSH passphrase input

    Returns:
        Configured GitCredentialCallbacks instance
    """
    return GitCredentialCallbacks(
        credential_callback=credential_callback,
        passphrase_callback=passphrase_callback,
    )
