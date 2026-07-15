# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Dialog for Git credential input."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.core.exceptions import CredentialRequiredError
from pygitmerge.ui.base_dialog import BaseDialog


class CredentialDialog(BaseDialog):
    """
    Dialog for entering Git credentials (username/password or token).

    This dialog is shown when a remote operation requires authentication
    and no stored credentials are available.
    """

    credentials_entered = pyqtSignal(str, str, bool)  # username, password, save

    def __init__(
        self,
        url: str,
        parent: QWidget | None = None,
        error: CredentialRequiredError | None = None,
    ):
        """
        Initialize the credential dialog.

        Args:
            url: The repository URL that requires authentication
            parent: Parent widget
            error: Optional CredentialRequiredError with additional context
        """
        self.url = url
        self.error = error
        self._username = ""
        self._password = ""
        self._save = False

        super().__init__(parent, url=url)

        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("Authentication Required"))
        self.setMinimumWidth(450)
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Repository info
        url_label = QLabel(self.tr("<b>Repository:</b>"))
        layout.addWidget(url_label)

        url_value = QLabel(self.url)
        url_value.setWordWrap(True)
        url_value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        url_value.setStyleSheet("color: palette(mid); margin-bottom: 10px;")
        layout.addWidget(url_value)

        # Provider-specific hint with token link
        if self.error:
            provider = self.error.get_provider_hint()
            token_url = self.error.get_token_url()

            if provider and token_url:
                hint_text = f'<a href="{token_url}">Create Personal Access Token for {provider}</a>'
                hint_label = QLabel(hint_text)
                hint_label.setOpenExternalLinks(True)
                hint_label.setStyleSheet("margin-bottom: 15px;")
                layout.addWidget(hint_label)
        else:
            # Generic hint based on URL
            self._add_provider_hint(layout)

        # Info text
        info_text = QLabel(
            self.tr(
                "<i>Note: Use a Personal Access Token as password, not your regular password.</i>"
            )
        )
        info_text.setWordWrap(True)
        info_text.setStyleSheet("color: palette(mid); margin-bottom: 10px;")
        layout.addWidget(info_text)

        # Form for credentials
        form = QFormLayout()
        form.setSpacing(10)

        # Username field
        self._username_edit = QLineEdit()
        self._username_edit.setPlaceholderText(self.tr("Your Git username"))
        form.addRow(self.tr("Username:"), self._username_edit)

        # Password/Token field
        self._password_edit = QLineEdit()
        self._password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self._password_edit.setPlaceholderText(self.tr("Personal Access Token"))
        form.addRow(self.tr("Password / Token:"), self._password_edit)

        layout.addLayout(form)

        # Save checkbox
        self._save_checkbox = QCheckBox(self.tr("Save credentials"))
        self._save_checkbox.setToolTip(
            self.tr(
                "Securely stores credentials in the system keyring "
                "(Windows Credential Manager, macOS Keychain, Linux Secret Service)"
            )
        )
        self._save_checkbox.setStyleSheet("margin-top: 10px;")
        layout.addWidget(self._save_checkbox)

        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._on_accept)
        button_box.rejected.connect(self.reject)

        # Disable OK until credentials are entered
        self._ok_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        self._ok_button.setText(self.tr("Sign In"))
        self._ok_button.setEnabled(False)

        # Enable OK when both fields have content
        self._username_edit.textChanged.connect(self._validate_input)
        self._password_edit.textChanged.connect(self._validate_input)

        layout.addWidget(button_box)

        # Focus username field
        self._username_edit.setFocus()

    def _add_provider_hint(self, layout: QVBoxLayout):
        """Add provider-specific hint based on URL."""
        url_lower = self.url.lower()

        if "github.com" in url_lower:
            hint_label = QLabel(
                '<a href="https://github.com/settings/tokens">'
                + self.tr("Create Personal Access Token for GitHub")
                + "</a>"
            )
            hint_label.setOpenExternalLinks(True)
            hint_label.setStyleSheet("margin-bottom: 15px;")
            layout.addWidget(hint_label)
        elif "gitlab" in url_lower:
            hint_label = QLabel(
                '<a href="https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html">'
                + self.tr("GitLab Token Documentation")
                + "</a>"
            )
            hint_label.setOpenExternalLinks(True)
            hint_label.setStyleSheet("margin-bottom: 15px;")
            layout.addWidget(hint_label)
        elif "bitbucket" in url_lower:
            hint_label = QLabel(
                '<a href="https://support.atlassian.com/bitbucket-cloud/docs/app-passwords/">'
                + self.tr("Create Bitbucket App Password")
                + "</a>"
            )
            hint_label.setOpenExternalLinks(True)
            hint_label.setStyleSheet("margin-bottom: 15px;")
            layout.addWidget(hint_label)
        elif "dev.azure.com" in url_lower or "visualstudio.com" in url_lower:
            hint_label = QLabel(
                '<a href="https://learn.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate">'
                + self.tr("Create Azure DevOps Token")
                + "</a>"
            )
            hint_label.setOpenExternalLinks(True)
            hint_label.setStyleSheet("margin-bottom: 15px;")
            layout.addWidget(hint_label)

    def _validate_input(self):
        """Enable OK button only when both fields have content."""
        username = self._username_edit.text().strip()
        password = self._password_edit.text()

        self._ok_button.setEnabled(bool(username and password))

    def _on_accept(self):
        """Handle OK button click."""
        self._username = self._username_edit.text().strip()
        self._password = self._password_edit.text()
        self._save = self._save_checkbox.isChecked()

        self.credentials_entered.emit(self._username, self._password, self._save)
        self.accept()

    def get_credentials(self) -> tuple[str, str, bool] | None:
        """
        Show the dialog and return the entered credentials.

        Returns:
            Tuple of (username, password, should_save) if OK was clicked,
            None if cancelled.
        """
        if self.exec() == QDialog.DialogCode.Accepted:
            return (self._username, self._password, self._save)
        return None

    @staticmethod
    def ask_credentials(
        url: str,
        parent: QWidget | None = None,
        error: CredentialRequiredError | None = None,
    ) -> tuple[str, str, bool] | None:
        """
        Static helper to show the dialog and get credentials.

        Args:
            url: Repository URL
            parent: Parent widget
            error: Optional CredentialRequiredError

        Returns:
            Tuple of (username, password, should_save) or None if cancelled
        """
        dialog = CredentialDialog(url, parent, error)
        return dialog.get_credentials()


class SSHPassphraseDialog(BaseDialog):
    """
    Dialog for entering SSH key passphrase.

    This dialog is shown when an encrypted SSH key is used
    and the passphrase is required.
    """

    passphrase_entered = pyqtSignal(str, bool)  # passphrase, remember_for_session

    def __init__(
        self,
        key_path: str,
        parent: QWidget | None = None,
    ):
        """
        Initialize the passphrase dialog.

        Args:
            key_path: Path to the SSH key file
            parent: Parent widget
        """
        self.key_path = key_path
        self._passphrase = ""
        self._remember = False

        super().__init__(parent, key_path=key_path)

        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        self.setWindowTitle(self.tr("SSH Passphrase Required"))
        self.setMinimumWidth(400)
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Info text
        info_label = QLabel(self.tr("The SSH key is protected with a passphrase."))
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # Key path
        key_label = QLabel(self.tr("<b>Key:</b> {key_path}").format(key_path=self.key_path))
        key_label.setWordWrap(True)
        key_label.setStyleSheet("color: palette(mid); margin-bottom: 15px;")
        layout.addWidget(key_label)

        # Passphrase field
        form = QFormLayout()
        self._passphrase_edit = QLineEdit()
        self._passphrase_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self._passphrase_edit.setPlaceholderText(self.tr("Enter SSH passphrase"))
        form.addRow(self.tr("Passphrase:"), self._passphrase_edit)
        layout.addLayout(form)

        # Remember checkbox
        self._remember_checkbox = QCheckBox(self.tr("Remember for this session"))
        self._remember_checkbox.setToolTip(
            self.tr("The passphrase will be stored until PyGitMerge is closed")
        )
        self._remember_checkbox.setChecked(True)
        self._remember_checkbox.setStyleSheet("margin-top: 10px;")
        layout.addWidget(self._remember_checkbox)

        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._on_accept)
        button_box.rejected.connect(self.reject)

        self._ok_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        self._ok_button.setText(self.tr("Unlock"))
        self._ok_button.setEnabled(False)

        self._passphrase_edit.textChanged.connect(
            lambda: self._ok_button.setEnabled(bool(self._passphrase_edit.text()))
        )

        layout.addWidget(button_box)

        self._passphrase_edit.setFocus()

    def _on_accept(self):
        """Handle OK button click."""
        self._passphrase = self._passphrase_edit.text()
        self._remember = self._remember_checkbox.isChecked()

        self.passphrase_entered.emit(self._passphrase, self._remember)
        self.accept()

    def get_passphrase(self) -> tuple[str, bool] | None:
        """
        Show the dialog and return the entered passphrase.

        Returns:
            Tuple of (passphrase, remember_for_session) if OK was clicked,
            None if cancelled.
        """
        if self.exec() == QDialog.DialogCode.Accepted:
            return (self._passphrase, self._remember)
        return None

    @staticmethod
    def ask_passphrase(
        key_path: str,
        parent: QWidget | None = None,
    ) -> tuple[str, bool] | None:
        """
        Static helper to show the dialog and get passphrase.

        Args:
            key_path: Path to SSH key
            parent: Parent widget

        Returns:
            Tuple of (passphrase, remember) or None if cancelled
        """
        dialog = SSHPassphraseDialog(key_path, parent)
        return dialog.get_passphrase()
