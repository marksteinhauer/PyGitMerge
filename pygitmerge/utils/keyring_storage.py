# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""
Secure credential storage using the system keyring.

This module provides a cross-platform interface for storing Git credentials
securely in the operating system's credential storage:
- Windows: Windows Credential Manager
- macOS: Keychain
- Linux: Secret Service (GNOME Keyring, KWallet, etc.)

The keyring library is an optional dependency. If not available, credentials
can still be stored using git's credential helper.
"""

import logging
from typing import NamedTuple

logger = logging.getLogger(__name__)

# Check if keyring is available
try:
    import keyring
    from keyring.errors import KeyringError

    KEYRING_AVAILABLE = True
except ImportError:
    KEYRING_AVAILABLE = False
    KeyringError = Exception  # Fallback for type hints


class StoredCredential(NamedTuple):
    """Represents a stored credential."""

    username: str
    password: str


class KeyringStorage:
    """
    Secure credential storage using the system keyring.

    This class provides methods to store, retrieve, and delete Git credentials
    in the operating system's secure credential storage.

    Usage:
        storage = KeyringStorage()

        # Store credentials
        if storage.is_available():
            storage.store("github.com", "username", "token")

        # Retrieve credentials
        cred = storage.get("github.com")
        if cred:
            print(f"Username: {cred.username}")

        # Delete credentials
        storage.delete("github.com")
    """

    SERVICE_NAME = "PyGitMerge"

    def __init__(self):
        """Initialize the keyring storage."""
        self._available = KEYRING_AVAILABLE
        if self._available:
            # Test if keyring actually works (some systems have broken backends).
            # keyring.get_keyring() does NOT raise when only the non-functional
            # "fail" backend is present — it merely raises later on store/get.
            # Detect that here (priority <= 0 / fail backend) so is_available()
            # does not claim a keyring that cannot actually store anything.
            try:
                backend = keyring.get_keyring()
                backend_name = backend.__class__.__name__
                priority = getattr(backend, "priority", 0)
                if backend_name == "fail.Keyring" or priority <= 0:
                    logger.warning(f"Keyring backend not functional: {backend_name}")
                    self._available = False
                else:
                    logger.debug(f"Keyring backend: {backend_name}")
            except Exception as e:
                logger.warning(f"Keyring available but not functional: {e}")
                self._available = False

    def is_available(self) -> bool:
        """
        Check if keyring storage is available on this system.

        Returns:
            True if keyring is available and functional
        """
        return self._available

    def get_backend_name(self) -> str | None:
        """
        Get the name of the active keyring backend.

        Returns:
            Backend name (e.g., "Windows Credential Manager") or None
        """
        if not self._available:
            return None

        backend = keyring.get_keyring()
        backend_class = backend.__class__.__name__

        # Map class names to friendly names
        friendly_names = {
            "WinVaultKeyring": "Windows Credential Manager",
            "Keyring": "macOS Keychain",
            "SecretServiceKeyring": "GNOME Keyring / Secret Service",
            "KWallet": "KDE Wallet",
            "PlaintextKeyring": "Plaintext (insecure)",
            "ChainerBackend": "Chained Backend",
        }

        return friendly_names.get(backend_class, backend_class)

    def _make_service_key(self, host: str) -> str:
        """
        Create a service key for the given host.

        Args:
            host: The host (e.g., "github.com")

        Returns:
            Service key for keyring storage
        """
        return f"{self.SERVICE_NAME}:{host}"

    def store(self, host: str, username: str, password: str) -> bool:
        """
        Store credentials for a host.

        Args:
            host: The host (e.g., "github.com")
            username: The username
            password: The password or token

        Returns:
            True if stored successfully, False otherwise
        """
        if not self._available:
            logger.debug("Keyring not available, cannot store credentials")
            return False

        try:
            service = self._make_service_key(host)
            # Store username and password together
            # We use the username as the "username" in keyring and password as the secret
            keyring.set_password(service, username, password)
            # Also store the username so we can retrieve it
            keyring.set_password(f"{service}:username", "default", username)
            logger.info(f"Stored credentials for {host} in keyring")
            return True
        except KeyringError as e:
            logger.warning(f"Failed to store credentials in keyring: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error storing credentials: {e}")
            return False

    def get(self, host: str) -> StoredCredential | None:
        """
        Retrieve credentials for a host.

        Args:
            host: The host (e.g., "github.com")

        Returns:
            StoredCredential or None if not found
        """
        if not self._available:
            return None

        try:
            service = self._make_service_key(host)
            # First get the username
            username = keyring.get_password(f"{service}:username", "default")
            if not username:
                logger.debug(f"No username found in keyring for {host}")
                return None

            # Then get the password
            password = keyring.get_password(service, username)
            if not password:
                logger.debug(f"No password found in keyring for {host}")
                return None

            logger.debug(f"Retrieved credentials from keyring for {host}")
            return StoredCredential(username=username, password=password)
        except KeyringError as e:
            logger.warning(f"Failed to retrieve credentials from keyring: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error retrieving credentials: {e}")
            return None

    def delete(self, host: str) -> bool:
        """
        Delete credentials for a host.

        Args:
            host: The host (e.g., "github.com")

        Returns:
            True if deleted successfully, False otherwise
        """
        if not self._available:
            return False

        try:
            service = self._make_service_key(host)
            # Get the username first
            username = keyring.get_password(f"{service}:username", "default")
            if username:
                # Delete password
                try:
                    keyring.delete_password(service, username)
                except KeyringError:
                    pass  # May not exist
                # Delete username entry
                try:
                    keyring.delete_password(f"{service}:username", "default")
                except KeyringError:
                    pass
                logger.info(f"Deleted credentials from keyring for {host}")
                return True
            return False
        except KeyringError as e:
            logger.warning(f"Failed to delete credentials from keyring: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting credentials: {e}")
            return False

    def list_hosts(self) -> list[str]:
        """
        List all hosts with stored credentials.

        Note: This may not be supported by all keyring backends.

        Returns:
            List of host names
        """
        # Unfortunately, keyring doesn't provide a standard way to list all entries
        # This would require backend-specific code
        logger.debug("Listing hosts is not supported by keyring")
        return []


# Singleton instance
_storage: KeyringStorage | None = None


def get_keyring_storage() -> KeyringStorage:
    """
    Get the singleton KeyringStorage instance.

    Returns:
        KeyringStorage instance
    """
    global _storage
    if _storage is None:
        _storage = KeyringStorage()
    return _storage


def is_keyring_available() -> bool:
    """
    Check if keyring storage is available.

    Returns:
        True if keyring is available and functional
    """
    return get_keyring_storage().is_available()
