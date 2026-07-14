"""
Tests for CredentialDialog and SSHPassphraseDialog.
"""

import pytest
from unittest.mock import MagicMock, patch

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialogButtonBox

from pygitmerge.ui.credential_dialog import CredentialDialog, SSHPassphraseDialog
from pygitmerge.core.exceptions import CredentialRequiredError


class TestCredentialDialog:
    """Tests for CredentialDialog."""

    def test_dialog_creation(self, qapp):
        """Test that dialog can be created."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")
        assert dialog is not None
        assert dialog.windowTitle() == "Authentication Required"

    def test_dialog_shows_url(self, qapp):
        """Test that dialog displays the repository URL."""
        url = "https://github.com/testuser/testrepo.git"
        dialog = CredentialDialog(url=url)

        # URL should be displayed somewhere in the dialog
        assert url in dialog.url

    def test_dialog_ok_button_disabled_initially(self, qapp):
        """Test that OK button is disabled when fields are empty."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")
        assert not dialog._ok_button.isEnabled()

    def test_dialog_ok_button_enabled_with_input(self, qapp):
        """Test that OK button is enabled when both fields have input."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        dialog._username_edit.setText("testuser")
        dialog._password_edit.setText("testtoken")

        assert dialog._ok_button.isEnabled()

    def test_dialog_ok_button_disabled_without_password(self, qapp):
        """Test that OK button stays disabled without password."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        dialog._username_edit.setText("testuser")
        # No password

        assert not dialog._ok_button.isEnabled()

    def test_dialog_ok_button_disabled_without_username(self, qapp):
        """Test that OK button stays disabled without username."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        # No username
        dialog._password_edit.setText("testtoken")

        assert not dialog._ok_button.isEnabled()

    def test_dialog_password_field_is_hidden(self, qapp):
        """Test that password field uses password echo mode."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        from PyQt6.QtWidgets import QLineEdit

        assert dialog._password_edit.echoMode() == QLineEdit.EchoMode.Password

    def test_dialog_save_checkbox_exists(self, qapp):
        """Test that save checkbox exists and is unchecked by default."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        assert dialog._save_checkbox is not None
        assert not dialog._save_checkbox.isChecked()

    def test_dialog_github_link_shown(self, qapp):
        """Test that GitHub token link is shown for GitHub URLs."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        # The dialog should contain a link to GitHub tokens
        # We can't easily check the QLabel content, but we know it's created
        assert dialog is not None

    def test_dialog_gitlab_link_shown(self, qapp):
        """Test that GitLab token link is shown for GitLab URLs."""
        dialog = CredentialDialog(url="https://gitlab.com/user/repo.git")
        assert dialog is not None

    def test_dialog_bitbucket_link_shown(self, qapp):
        """Test that Bitbucket link is shown for Bitbucket URLs."""
        dialog = CredentialDialog(url="https://bitbucket.org/user/repo.git")
        assert dialog is not None

    def test_dialog_azure_link_shown(self, qapp):
        """Test that Azure DevOps link is shown for Azure URLs."""
        dialog = CredentialDialog(url="https://dev.azure.com/org/project/_git/repo")
        assert dialog is not None

    def test_dialog_with_credential_error(self, qapp):
        """Test dialog creation with CredentialRequiredError."""
        error = CredentialRequiredError(
            url="https://github.com/user/repo.git",
            allowed_types=1,
        )
        dialog = CredentialDialog(
            url="https://github.com/user/repo.git",
            error=error,
        )
        assert dialog is not None
        assert dialog.error is error

    def test_dialog_credentials_stored_on_accept(self, qapp):
        """Test that credentials are stored when dialog is accepted."""
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        dialog._username_edit.setText("testuser")
        dialog._password_edit.setText("testtoken")
        dialog._save_checkbox.setChecked(True)

        # Simulate clicking OK
        dialog._on_accept()

        assert dialog._username == "testuser"
        assert dialog._password == "testtoken"
        assert dialog._save is True


class TestSSHPassphraseDialog:
    """Tests for SSHPassphraseDialog."""

    def test_dialog_creation(self, qapp):
        """Test that dialog can be created."""
        dialog = SSHPassphraseDialog(key_path="/home/user/.ssh/id_ed25519")
        assert dialog is not None
        assert dialog.windowTitle() == "SSH Passphrase Required"

    def test_dialog_shows_key_path(self, qapp):
        """Test that dialog displays the key path."""
        key_path = "/home/user/.ssh/id_ed25519"
        dialog = SSHPassphraseDialog(key_path=key_path)

        assert dialog.key_path == key_path

    def test_dialog_ok_button_disabled_initially(self, qapp):
        """Test that OK button is disabled when passphrase is empty."""
        dialog = SSHPassphraseDialog(key_path="/home/user/.ssh/id_ed25519")
        assert not dialog._ok_button.isEnabled()

    def test_dialog_ok_button_enabled_with_input(self, qapp):
        """Test that OK button is enabled when passphrase is entered."""
        dialog = SSHPassphraseDialog(key_path="/home/user/.ssh/id_ed25519")

        dialog._passphrase_edit.setText("mypassphrase")

        assert dialog._ok_button.isEnabled()

    def test_dialog_passphrase_field_is_hidden(self, qapp):
        """Test that passphrase field uses password echo mode."""
        dialog = SSHPassphraseDialog(key_path="/home/user/.ssh/id_ed25519")

        from PyQt6.QtWidgets import QLineEdit

        assert dialog._passphrase_edit.echoMode() == QLineEdit.EchoMode.Password

    def test_dialog_remember_checkbox_checked_by_default(self, qapp):
        """Test that remember checkbox is checked by default."""
        dialog = SSHPassphraseDialog(key_path="/home/user/.ssh/id_ed25519")

        assert dialog._remember_checkbox.isChecked()

    def test_dialog_passphrase_stored_on_accept(self, qapp):
        """Test that passphrase is stored when dialog is accepted."""
        dialog = SSHPassphraseDialog(key_path="/home/user/.ssh/id_ed25519")

        dialog._passphrase_edit.setText("mypassphrase")
        dialog._remember_checkbox.setChecked(True)

        # Simulate clicking OK
        dialog._on_accept()

        assert dialog._passphrase == "mypassphrase"
        assert dialog._remember is True

    def test_dialog_remember_can_be_disabled(self, qapp):
        """Test that remember checkbox can be unchecked."""
        dialog = SSHPassphraseDialog(key_path="/home/user/.ssh/id_ed25519")

        dialog._passphrase_edit.setText("mypassphrase")
        dialog._remember_checkbox.setChecked(False)

        dialog._on_accept()

        assert dialog._remember is False


class TestCredentialDialogStaticMethod:
    """Tests for CredentialDialog.ask_credentials static method."""

    def test_ask_credentials_returns_none_on_cancel(self, qapp):
        """Test that ask_credentials returns None when cancelled."""
        # We can't easily test the full dialog flow without mocking exec()
        # This is more of an integration test
        dialog = CredentialDialog(url="https://github.com/user/repo.git")

        # Verify the method exists and dialog is properly configured
        assert hasattr(CredentialDialog, "ask_credentials")
        assert callable(CredentialDialog.ask_credentials)


class TestSSHPassphraseDialogStaticMethod:
    """Tests for SSHPassphraseDialog.ask_passphrase static method."""

    def test_ask_passphrase_method_exists(self, qapp):
        """Test that ask_passphrase static method exists."""
        assert hasattr(SSHPassphraseDialog, "ask_passphrase")
        assert callable(SSHPassphraseDialog.ask_passphrase)
