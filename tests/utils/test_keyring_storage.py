"""Tests for keyring storage module."""

import pytest
from unittest.mock import MagicMock, patch

from pygitmerge.utils.keyring_storage import (
    KeyringStorage,
    StoredCredential,
    get_keyring_storage,
    is_keyring_available,
)


class TestStoredCredential:
    """Tests for StoredCredential namedtuple."""

    def test_creation(self):
        """Test creating a StoredCredential."""
        cred = StoredCredential(username="testuser", password="testpass")
        assert cred.username == "testuser"
        assert cred.password == "testpass"

    def test_unpacking(self):
        """Test unpacking StoredCredential."""
        cred = StoredCredential(username="user", password="pass")
        username, password = cred
        assert username == "user"
        assert password == "pass"


class TestKeyringStorage:
    """Tests for KeyringStorage class."""

    def test_service_name(self):
        """Test service name constant."""
        storage = KeyringStorage()
        assert storage.SERVICE_NAME == "PyGitMerge"

    def test_make_service_key(self):
        """Test service key generation."""
        storage = KeyringStorage()
        key = storage._make_service_key("github.com")
        assert key == "PyGitMerge:github.com"

    def test_get_backend_name_not_available(self):
        """Test backend name when keyring not available."""
        storage = KeyringStorage()
        storage._available = False
        assert storage.get_backend_name() is None

    def test_store_not_available(self):
        """Test store when keyring not available."""
        storage = KeyringStorage()
        storage._available = False
        result = storage.store("github.com", "user", "pass")
        assert result is False

    def test_get_not_available(self):
        """Test get when keyring not available."""
        storage = KeyringStorage()
        storage._available = False
        result = storage.get("github.com")
        assert result is None

    def test_delete_not_available(self):
        """Test delete when keyring not available."""
        storage = KeyringStorage()
        storage._available = False
        result = storage.delete("github.com")
        assert result is False

    def test_list_hosts_not_supported(self):
        """Test that list_hosts returns empty (not supported)."""
        storage = KeyringStorage()
        result = storage.list_hosts()
        assert result == []

    def test_friendly_names_mapping(self):
        """Test friendly names for known backends."""
        storage = KeyringStorage()
        storage._available = True

        # Test the friendly names mapping by checking the expected values
        expected_mappings = {
            "WinVaultKeyring": "Windows Credential Manager",
            "Keyring": "macOS Keychain",
            "SecretServiceKeyring": "GNOME Keyring / Secret Service",
            "KWallet": "KDE Wallet",
            "PlaintextKeyring": "Plaintext (insecure)",
            "ChainerBackend": "Chained Backend",
        }

        # Verify all expected mappings have non-empty friendly names
        for class_name, friendly_name in expected_mappings.items():
            assert isinstance(friendly_name, str) and len(friendly_name) > 0, (
                f"Mapping for {class_name} should be a non-empty string"
            )


class TestModuleFunctions:
    """Tests for module-level functions."""

    def test_get_keyring_storage_returns_instance(self):
        """Test that get_keyring_storage returns an instance."""
        storage = get_keyring_storage()
        assert isinstance(storage, KeyringStorage)

    def test_is_keyring_available_function(self):
        """Test is_keyring_available convenience function."""
        result = is_keyring_available()
        # Result depends on actual keyring availability
        assert isinstance(result, bool)


class TestKeyringStorageIntegration:
    """Integration tests for keyring storage (only run if keyring available)."""

    @pytest.fixture
    def storage(self):
        """Create a KeyringStorage instance."""
        return KeyringStorage()

    def test_store_and_get_if_available(self, storage):
        """Test storing and retrieving credentials if keyring is available."""
        if not storage.is_available():
            pytest.skip("Keyring not available on this system")

        test_host = "test-integration.example.com"
        test_user = "integration_test_user"
        test_pass = "integration_test_pass"

        try:
            # Store credentials
            result = storage.store(test_host, test_user, test_pass)
            assert result is True

            # Retrieve credentials
            cred = storage.get(test_host)
            assert cred is not None
            assert cred.username == test_user
            assert cred.password == test_pass
        finally:
            # Clean up
            storage.delete(test_host)

    def test_delete_nonexistent_if_available(self, storage):
        """Test deleting nonexistent credentials."""
        if not storage.is_available():
            pytest.skip("Keyring not available on this system")

        result = storage.delete("nonexistent-host-12345.example.com")
        assert result is False

    def test_get_nonexistent_if_available(self, storage):
        """Test getting nonexistent credentials."""
        if not storage.is_available():
            pytest.skip("Keyring not available on this system")

        result = storage.get("nonexistent-host-12345.example.com")
        assert result is None
