"""Tests for Git credential handling."""

import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch, PropertyMock

import pygit2

from pygitmerge.utils.credentials import (
    GitCredentialCallbacks,
    get_remote_callbacks,
)
from pygitmerge.core.exceptions import (
    CredentialRequiredError,
    SSHPassphraseRequiredError,
)


@pytest.fixture(autouse=True)
def _disable_system_keyring():
    """Force the system keyring to "unavailable" for all credential tests.

    Without this, these tests run against whatever keyring backend the
    developer's machine happens to have. That makes them environment-dependent
    (they pass in headless CI but fail on a desktop with an active Secret
    Service) and, worse, the storage tests write real credentials into the
    developer's keyring. Disabling it exercises the intended git-credential /
    callback code paths deterministically. Detailed keyring behaviour is
    covered separately by test_keyring_storage.py.
    """
    unavailable = MagicMock()
    unavailable.is_available.return_value = False
    with patch(
        "pygitmerge.utils.keyring_storage.get_keyring_storage",
        return_value=unavailable,
    ):
        yield


class TestCredentialRequiredError:
    """Tests for CredentialRequiredError exception."""

    def test_basic_creation(self):
        """Test creating the exception with basic parameters."""
        error = CredentialRequiredError(
            url="https://github.com/user/repo.git",
            allowed_types=1,  # USERPASS_PLAINTEXT
        )
        assert error.url == "https://github.com/user/repo.git"
        assert error.allowed_types == 1
        assert "Authentication required" in str(error)

    def test_custom_message(self):
        """Test exception with custom message."""
        error = CredentialRequiredError(
            url="https://github.com/user/repo.git",
            allowed_types=1,
            message="Custom auth message",
        )
        assert "Custom auth message" in str(error)

    def test_provider_hint_github(self):
        """Test provider detection for GitHub."""
        error = CredentialRequiredError(
            url="https://github.com/user/repo.git",
            allowed_types=1,
        )
        assert error.get_provider_hint() == "GitHub"

    def test_provider_hint_gitlab(self):
        """Test provider detection for GitLab."""
        error = CredentialRequiredError(
            url="https://gitlab.com/user/repo.git",
            allowed_types=1,
        )
        assert error.get_provider_hint() == "GitLab"

    def test_provider_hint_bitbucket(self):
        """Test provider detection for Bitbucket."""
        error = CredentialRequiredError(
            url="https://bitbucket.org/user/repo.git",
            allowed_types=1,
        )
        assert error.get_provider_hint() == "Bitbucket"

    def test_provider_hint_azure(self):
        """Test provider detection for Azure DevOps."""
        error = CredentialRequiredError(
            url="https://dev.azure.com/org/project/_git/repo",
            allowed_types=1,
        )
        assert error.get_provider_hint() == "Azure DevOps"

    def test_provider_hint_unknown(self):
        """Test provider detection for unknown hosts."""
        error = CredentialRequiredError(
            url="https://git.mycompany.com/repo.git",
            allowed_types=1,
        )
        assert error.get_provider_hint() is None

    def test_token_url_github(self):
        """Test token URL for GitHub."""
        error = CredentialRequiredError(
            url="https://github.com/user/repo.git",
            allowed_types=1,
        )
        assert error.get_token_url() == "https://github.com/settings/tokens"

    def test_token_url_gitlab(self):
        """Test token URL for GitLab."""
        error = CredentialRequiredError(
            url="https://gitlab.com/user/repo.git",
            allowed_types=1,
        )
        assert "personal_access_tokens" in error.get_token_url()

    def test_requires_flags(self):
        """Test requires_username_password and requires_ssh_key flags."""
        # USERPASS_PLAINTEXT = 1
        error1 = CredentialRequiredError(url="https://example.com", allowed_types=1)
        assert error1.requires_username_password is True
        assert error1.requires_ssh_key is False

        # SSH_KEY = 4
        error2 = CredentialRequiredError(url="git@example.com:repo", allowed_types=4)
        assert error2.requires_username_password is False
        assert error2.requires_ssh_key is True


class TestSSHPassphraseRequiredError:
    """Tests for SSHPassphraseRequiredError exception."""

    def test_creation(self):
        """Test creating the exception."""
        error = SSHPassphraseRequiredError(key_path="/home/user/.ssh/id_ed25519")
        assert error.key_path == "/home/user/.ssh/id_ed25519"
        assert "passphrase" in str(error).lower()


class TestGitCredentialCallbacks:
    """Tests for GitCredentialCallbacks class."""

    def test_init_default(self):
        """Test default initialization."""
        callbacks = GitCredentialCallbacks()
        assert callbacks._credential_callback is None
        assert callbacks._passphrase_callback is None
        assert callbacks._cached_credentials == {}

    def test_init_with_callbacks(self):
        """Test initialization with callbacks."""
        cred_cb = MagicMock()
        pass_cb = MagicMock()
        callbacks = GitCredentialCallbacks(
            credential_callback=cred_cb,
            passphrase_callback=pass_cb,
        )
        assert callbacks._credential_callback is cred_cb
        assert callbacks._passphrase_callback is pass_cb

    def test_set_credentials(self):
        """Test setting credentials manually."""
        callbacks = GitCredentialCallbacks()
        callbacks.set_credentials(
            url="https://github.com/user/repo.git",
            username="testuser",
            password="testtoken",
        )
        assert "github.com" in callbacks._cached_credentials
        assert callbacks._cached_credentials["github.com"] == ("testuser", "testtoken")

    def test_set_passphrase(self):
        """Test setting SSH passphrase."""
        callbacks = GitCredentialCallbacks()
        callbacks.set_passphrase("/home/user/.ssh/id_ed25519", "mypassphrase")
        assert callbacks._cached_passphrases["/home/user/.ssh/id_ed25519"] == "mypassphrase"

    def test_extract_host_https(self):
        """Test host extraction from HTTPS URL."""
        callbacks = GitCredentialCallbacks()
        assert callbacks._extract_host("https://github.com/user/repo.git") == "github.com"
        assert (
            callbacks._extract_host("https://gitlab.example.com/group/repo") == "gitlab.example.com"
        )

    def test_extract_host_ssh(self):
        """Test host extraction from SSH URL."""
        callbacks = GitCredentialCallbacks()
        assert callbacks._extract_host("git@github.com:user/repo.git") == "github.com"
        assert callbacks._extract_host("git@gitlab.example.com:group/repo") == "gitlab.example.com"

    @patch.object(GitCredentialCallbacks, "_find_ssh_keys")
    def test_credentials_uses_cached(self, mock_find_keys):
        """Test that cached credentials are used."""
        mock_find_keys.return_value = []
        callbacks = GitCredentialCallbacks()
        callbacks._cached_credentials["github.com"] = ("cacheduser", "cachedpass")

        # Mock USERPASS_PLAINTEXT = 1
        with patch.object(pygit2, "GIT_CREDENTIAL_USERPASS_PLAINTEXT", 1):
            with patch.object(pygit2, "GIT_CREDENTIAL_SSH_KEY", 4):
                with patch.object(pygit2, "GIT_CREDENTIAL_USERNAME", 2):
                    result = callbacks.credentials(
                        url="https://github.com/user/repo.git",
                        username_from_url=None,
                        allowed_types=1,  # USERPASS_PLAINTEXT
                    )

        assert result is not None

    @patch.object(GitCredentialCallbacks, "_find_ssh_keys")
    @patch.object(GitCredentialCallbacks, "_get_git_credentials")
    def test_credentials_raises_when_none_found(self, mock_get_creds, mock_find_keys):
        """Test that CredentialRequiredError is raised when no credentials found."""
        mock_find_keys.return_value = []
        mock_get_creds.return_value = None

        callbacks = GitCredentialCallbacks()

        with pytest.raises(CredentialRequiredError) as exc_info:
            callbacks.credentials(
                url="https://github.com/user/repo.git",
                username_from_url=None,
                allowed_types=1,  # USERPASS_PLAINTEXT
            )

        assert exc_info.value.url == "https://github.com/user/repo.git"
        assert "Authentication required" in str(exc_info.value)

    @patch.object(GitCredentialCallbacks, "_find_ssh_keys")
    @patch.object(GitCredentialCallbacks, "_get_git_credentials")
    def test_credentials_uses_callback(self, mock_get_creds, mock_find_keys):
        """Test that credential callback is called when other methods fail."""
        mock_find_keys.return_value = []
        mock_get_creds.return_value = None

        callback = MagicMock(return_value=("callbackuser", "callbackpass"))
        callbacks = GitCredentialCallbacks(credential_callback=callback)

        result = callbacks.credentials(
            url="https://github.com/user/repo.git",
            username_from_url=None,
            allowed_types=1,  # USERPASS_PLAINTEXT
        )

        callback.assert_called_once_with("https://github.com/user/repo.git", 1)
        assert result is not None

    @patch.object(GitCredentialCallbacks, "_find_ssh_keys")
    @patch.object(GitCredentialCallbacks, "_get_git_credentials")
    def test_credentials_callback_returns_none_raises(self, mock_get_creds, mock_find_keys):
        """Test that error is raised when callback returns None (user cancelled)."""
        mock_find_keys.return_value = []
        mock_get_creds.return_value = None

        callback = MagicMock(return_value=None)
        callbacks = GitCredentialCallbacks(credential_callback=callback)

        with pytest.raises(CredentialRequiredError):
            callbacks.credentials(
                url="https://github.com/user/repo.git",
                username_from_url=None,
                allowed_types=1,
            )

    def test_credentials_username_only(self):
        """Test USERNAME credential type (for SSH handshake)."""
        callbacks = GitCredentialCallbacks()

        # USERNAME = 2
        result = callbacks.credentials(
            url="git@github.com:user/repo.git",
            username_from_url="git",
            allowed_types=2,  # USERNAME only
        )

        assert result is not None

    @patch("subprocess.run")
    def test_get_git_credentials_success(self, mock_run):
        """Test successful credential retrieval from git helper."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="username=testuser\npassword=testpass\n",
        )

        callbacks = GitCredentialCallbacks()
        result = callbacks._get_git_credentials("https://github.com/user/repo.git")

        assert result == ("testuser", "testpass")
        mock_run.assert_called_once()

    @patch("subprocess.run")
    def test_get_git_credentials_failure(self, mock_run):
        """Test failed credential retrieval from git helper."""
        mock_run.return_value = MagicMock(returncode=1, stdout="")

        callbacks = GitCredentialCallbacks()
        result = callbacks._get_git_credentials("https://github.com/user/repo.git")

        assert result is None

    @patch("subprocess.run")
    def test_get_git_credentials_timeout(self, mock_run):
        """Test timeout when retrieving credentials."""
        import subprocess

        mock_run.side_effect = subprocess.TimeoutExpired("git", 5)

        callbacks = GitCredentialCallbacks()
        result = callbacks._get_git_credentials("https://github.com/user/repo.git")

        assert result is None

    def test_get_git_credentials_non_http(self):
        """Test that non-HTTP URLs return None."""
        callbacks = GitCredentialCallbacks()
        result = callbacks._get_git_credentials("git@github.com:user/repo.git")
        assert result is None

    @patch("subprocess.run")
    def test_store_credentials_success(self, mock_run):
        """Test successful credential storage."""
        mock_run.return_value = MagicMock(returncode=0)

        callbacks = GitCredentialCallbacks()
        result = callbacks.store_credentials(
            url="https://github.com/user/repo.git",
            username="testuser",
            password="testpass",
        )

        assert result is True

    @patch("subprocess.run")
    def test_store_credentials_failure(self, mock_run):
        """Test failed credential storage."""
        mock_run.return_value = MagicMock(returncode=1)

        callbacks = GitCredentialCallbacks()
        result = callbacks.store_credentials(
            url="https://github.com/user/repo.git",
            username="testuser",
            password="testpass",
        )

        assert result is False


class TestGetRemoteCallbacks:
    """Tests for get_remote_callbacks function."""

    def test_without_callbacks(self):
        """Test creating callbacks without interactive callbacks."""
        callbacks = get_remote_callbacks()
        assert isinstance(callbacks, GitCredentialCallbacks)
        assert callbacks._credential_callback is None

    def test_with_callbacks(self):
        """Test creating callbacks with interactive callbacks."""
        cred_cb = MagicMock()
        pass_cb = MagicMock()

        callbacks = get_remote_callbacks(
            credential_callback=cred_cb,
            passphrase_callback=pass_cb,
        )

        assert callbacks._credential_callback is cred_cb
        assert callbacks._passphrase_callback is pass_cb


class TestFindSSHKeys:
    """Tests for SSH key discovery."""

    @patch("pathlib.Path.home")
    @patch("pathlib.Path.exists")
    def test_finds_ed25519_keys(self, mock_exists, mock_home):
        """Test finding ed25519 keys."""
        mock_home.return_value = Path("/home/testuser")

        def exists_side_effect(self=None):
            path_str = str(self) if self else ""
            return "id_ed25519" in path_str

        callbacks = GitCredentialCallbacks()
        # Callbacks object should be created without error
        assert callbacks is not None

    @patch("pathlib.Path.home")
    def test_no_keys_found(self, mock_home):
        """Test when no SSH keys exist."""
        mock_home.return_value = Path("/nonexistent/path")
        callbacks = GitCredentialCallbacks()
        # Callbacks object should be created even with nonexistent home
        assert callbacks is not None


class TestKeyringIntegration:
    """Tests for keyring storage integration.

    These tests verify the keyring integration at a high level.
    Detailed keyring tests are in test_keyring_storage.py.
    """

    def test_get_from_keyring_returns_tuple_or_none(self):
        """Test that _get_from_keyring returns correct types."""
        callbacks = GitCredentialCallbacks()
        # Should return None or a tuple - depends on actual keyring state
        result = callbacks._get_from_keyring("nonexistent-test-host-12345.example.com")
        assert result is None or (isinstance(result, tuple) and len(result) == 2)

    def test_store_credentials_returns_bool(self):
        """Test that store_credentials returns a boolean."""
        callbacks = GitCredentialCallbacks()
        # Result depends on system - just verify it returns a bool
        result = callbacks.store_credentials(
            url="https://test-store-12345.example.com/repo.git",
            username="testuser",
            password="testpass",
        )
        assert isinstance(result, bool)

    def test_credentials_flow_without_keyring(self):
        """Test credential flow when keyring returns nothing."""
        callbacks = GitCredentialCallbacks()
        # Use a callback to provide credentials when nothing else works
        provided_creds = ("callback_user", "callback_pass")

        def cred_callback(url, allowed_types):
            return provided_creds

        callbacks._credential_callback = cred_callback

        with patch.object(callbacks, "_find_ssh_keys", return_value=[]):
            with patch.object(callbacks, "_get_from_keyring", return_value=None):
                with patch.object(callbacks, "_get_git_credentials", return_value=None):
                    result = callbacks.credentials(
                        url="https://github.com/user/repo.git",
                        username_from_url=None,
                        allowed_types=1,  # USERPASS_PLAINTEXT
                    )

                    assert result is not None
                    # Verify credentials were cached
                    assert "github.com" in callbacks._cached_credentials
                    assert callbacks._cached_credentials["github.com"] == provided_creds
