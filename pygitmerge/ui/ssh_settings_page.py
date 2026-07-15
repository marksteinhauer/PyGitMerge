# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""SSH settings page for the Git Settings dialog.

Provides SSH executable selection, private key file selection,
permission check with auto-fix, connection testing, and auto-detection.
"""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.help_button import HelpButton
from pygitmerge.utils.ssh_config import (
    PermissionStatus,
    auto_detect_ssh_exe,
    auto_detect_ssh_key,
    check_key_permissions,
    detect_ssh_exe_type,
    fix_key_permissions,
    load_ssh_settings,
    save_ssh_settings,
    test_ssh_connection,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Background workers
# ---------------------------------------------------------------------------


class _SshTestWorker(QThread):
    """Runs SSH connection test in background thread."""

    finished = pyqtSignal(bool, str)

    def __init__(self, host: str, ssh_exe: str, key_path: str):
        super().__init__()
        self._host = host
        self._ssh_exe = ssh_exe
        self._key_path = key_path

    def run(self) -> None:
        success, output = test_ssh_connection(self._host, self._ssh_exe, self._key_path)
        self.finished.emit(success, output)


class _SshAutoDetectWorker(QThread):
    """Runs SSH auto-detection in background thread."""

    finished = pyqtSignal(str, str)

    def run(self) -> None:
        ssh_exe = auto_detect_ssh_exe()
        key_path = auto_detect_ssh_key()
        self.finished.emit(ssh_exe, key_path)


# ---------------------------------------------------------------------------
# SSHSettingsPage
# ---------------------------------------------------------------------------


class SSHSettingsPage(QWidget):
    """SSH configuration page in Git Settings dialog."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._worker: QThread | None = None
        self._setup_ui()
        self._load_settings()

    # ===================================================================
    # UI Setup
    # ===================================================================

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._create_ssh_exe_section(layout)
        self._create_ssh_key_section(layout)
        self._create_action_buttons_section(layout)
        self._create_test_section(layout)
        self._create_ssh_config_section(layout)

        layout.addStretch()

    def _create_ssh_exe_section(self, parent_layout: QVBoxLayout) -> None:
        """SSH Executable group."""
        group = QGroupBox(self.tr("SSH Program"))
        group_layout = QVBoxLayout(group)

        # Header row: description + help button
        header = QHBoxLayout()
        desc = QLabel(
            self.tr(
                "Path to the SSH executable that Git should use for connections.\n"
                "On Windows, this should be the ssh.exe from your Git installation\n"
                "(Git Bash), not the Windows system SSH."
            )
        )
        desc.setWordWrap(True)
        desc.setObjectName("settingsHint")
        header.addWidget(desc, 1)
        help_btn = HelpButton(
            "features/ssh-configuration",
            anchor="ssh-programm",
            tooltip=self.tr("Open SSH configuration help"),
        )
        header.addWidget(help_btn, 0, Qt.AlignmentFlag.AlignTop)
        group_layout.addLayout(header)

        # Input row
        row = QHBoxLayout()
        self._ssh_exe_edit = QLineEdit()
        self._ssh_exe_edit.setPlaceholderText(
            self.tr("e.g. C:\\Program Files\\Git\\usr\\bin\\ssh.exe")
        )
        self._ssh_exe_edit.textChanged.connect(self._on_exe_changed)
        row.addWidget(self._ssh_exe_edit, 1)

        self._browse_exe_btn = QPushButton(self.tr("Browse..."))
        self._browse_exe_btn.clicked.connect(self._on_browse_exe)
        row.addWidget(self._browse_exe_btn)
        group_layout.addLayout(row)

        self._exe_status_label = QLabel()
        self._exe_status_label.setObjectName("settingsHint")
        group_layout.addWidget(self._exe_status_label)

        parent_layout.addWidget(group)

    def _create_ssh_key_section(self, parent_layout: QVBoxLayout) -> None:
        """SSH Key file group."""
        group = QGroupBox(self.tr("SSH Key File (optional)"))
        group_layout = QVBoxLayout(group)

        desc = QLabel(
            self.tr(
                "Your private SSH key - usually id_ed25519 or id_rsa\n"
                "in ~/.ssh/. Select the file WITHOUT the .pub extension.\n"
                "Leave empty = SSH automatically chooses a matching key."
            )
        )
        desc.setWordWrap(True)
        desc.setObjectName("settingsHint")
        group_layout.addWidget(desc)

        # Input row
        row = QHBoxLayout()
        self._ssh_key_edit = QLineEdit()
        self._ssh_key_edit.setPlaceholderText(self.tr("e.g. C:\\Users\\Anna\\.ssh\\id_ed25519"))
        self._ssh_key_edit.textChanged.connect(self._on_key_changed)
        row.addWidget(self._ssh_key_edit, 1)

        self._browse_key_btn = QPushButton(self.tr("Browse..."))
        self._browse_key_btn.clicked.connect(self._on_browse_key)
        row.addWidget(self._browse_key_btn)
        group_layout.addLayout(row)

        # Permission status row
        perm_row = QHBoxLayout()
        self._perm_status_label = QLabel()
        self._perm_status_label.setObjectName("settingsHint")
        self._perm_status_label.setWordWrap(True)
        perm_row.addWidget(self._perm_status_label, 1)

        self._fix_perm_btn = QPushButton(self.tr("Fix Permissions"))
        self._fix_perm_btn.setVisible(False)
        self._fix_perm_btn.clicked.connect(self._on_fix_permissions)
        perm_row.addWidget(self._fix_perm_btn)
        group_layout.addLayout(perm_row)

        parent_layout.addWidget(group)

    def _create_action_buttons_section(self, parent_layout: QVBoxLayout) -> None:
        """Auto-detect + connection test buttons."""
        row = QHBoxLayout()

        self._auto_detect_btn = QPushButton(self.tr("Auto-Detect"))
        self._auto_detect_btn.setToolTip(self.tr("Automatically find SSH program and key"))
        self._auto_detect_btn.clicked.connect(self._on_auto_detect)
        row.addWidget(self._auto_detect_btn)

        self._test_btn = QPushButton(self.tr("Test Connection"))
        self._test_btn.setToolTip(self.tr("Test SSH authentication against a known host"))
        self._test_btn.clicked.connect(self._on_test_connection)
        row.addWidget(self._test_btn)

        row.addStretch()
        parent_layout.addLayout(row)

    def _create_test_section(self, parent_layout: QVBoxLayout) -> None:
        """Connection test output area."""
        group = QGroupBox(self.tr("Test Result"))
        group_layout = QVBoxLayout(group)

        # Test host row
        host_row = QHBoxLayout()
        host_label = QLabel(self.tr("Test host:"))
        host_row.addWidget(host_label)
        self._test_host_edit = QLineEdit()
        self._test_host_edit.setPlaceholderText("github.com")
        self._test_host_edit.setToolTip(
            self.tr(
                "Host for the SSH connection test.\n"
                "Automatically filled from the currently opened repository."
            )
        )
        host_row.addWidget(self._test_host_edit, 1)
        group_layout.addLayout(host_row)

        self._test_output = QTextEdit()
        self._test_output.setReadOnly(True)
        self._test_output.setMaximumHeight(120)
        self._test_output.setObjectName("sshTestOutput")
        self._test_output.setPlaceholderText(
            self.tr("Click 'Test Connection' to check your SSH connection...")
        )
        group_layout.addWidget(self._test_output)

        parent_layout.addWidget(group)

    def _create_ssh_config_section(self, parent_layout: QVBoxLayout) -> None:
        """Show current ~/.ssh/config content (read-only)."""
        group = QGroupBox(self.tr("~/.ssh/config (Preview)"))
        group_layout = QVBoxLayout(group)

        desc = QLabel(
            self.tr(
                "The file ~/.ssh/config allows you to define SSH settings "
                "per Git server — e.g. which key to use for which host. "
                "These settings apply to all SSH tools, not just PyGitMerge."
            )
        )
        desc.setWordWrap(True)
        desc.setObjectName("settingsHint")
        group_layout.addWidget(desc)

        self._ssh_config_view = QTextEdit()
        self._ssh_config_view.setReadOnly(True)
        self._ssh_config_view.setMaximumHeight(150)
        self._ssh_config_view.setObjectName("sshConfigView")
        self._ssh_config_view.setFont(QFont("monospace"))
        self._load_ssh_config_file()
        group_layout.addWidget(self._ssh_config_view)

        btn_row = QHBoxLayout()
        open_btn = QPushButton(self.tr("Open in text editor..."))
        open_btn.setToolTip(self.tr("Open ~/.ssh/config in the default text editor"))
        open_btn.clicked.connect(self._on_open_ssh_config)
        btn_row.addWidget(open_btn)

        help_btn = HelpButton(
            "features/ssh-configuration",
            anchor="ssh-config-viewer",
            tooltip=self.tr("Help on the SSH configuration file"),
        )
        btn_row.addWidget(help_btn)
        btn_row.addStretch()
        group_layout.addLayout(btn_row)

        parent_layout.addWidget(group)

    def _load_ssh_config_file(self) -> None:
        """Load and display ~/.ssh/config."""
        config_path = Path.home() / ".ssh" / "config"
        if config_path.exists():
            try:
                content = config_path.read_text(encoding="utf-8", errors="replace")
                self._ssh_config_view.setPlainText(content)
            except Exception as e:
                self._ssh_config_view.setPlainText(
                    self.tr("(Error reading file: {error})").format(error=e)
                )
        else:
            self._ssh_config_view.setPlainText(
                self.tr("(~/.ssh/config does not exist — optional but recommended)")
            )

    def _on_open_ssh_config(self) -> None:
        """Open ~/.ssh/config in the system default text editor."""
        config_path = Path.home() / ".ssh" / "config"
        if not config_path.exists():
            config_path.parent.mkdir(exist_ok=True)
            config_path.touch()

        if sys.platform == "win32":
            subprocess.Popen(["notepad.exe", str(config_path)])  # noqa: S603
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-t", str(config_path)])  # noqa: S603
        else:
            try:
                subprocess.Popen(["xdg-open", str(config_path)])  # noqa: S603
            except FileNotFoundError:
                QMessageBox.information(
                    self,
                    self.tr("Open SSH Config"),
                    self.tr(
                        "Could not open the file automatically.\n\n"
                        "Please open this file manually in a text editor:\n"
                        "{path}"
                    ).format(path=config_path),
                )

    # ===================================================================
    # Load / Save
    # ===================================================================

    def _load_settings(self) -> None:
        """Load SSH settings from QSettings."""
        ssh_exe, key_path = load_ssh_settings()
        self._ssh_exe_edit.setText(ssh_exe)
        self._ssh_key_edit.setText(key_path)
        self._on_exe_changed(ssh_exe)
        self._on_key_changed(key_path)

    def set_repo_host(self, host: str) -> None:
        """Pre-fill the test host from the current repository's remote URL."""
        if host and not self._test_host_edit.text().strip():
            self._test_host_edit.setText(host)

    def save_settings(self) -> None:
        """Save SSH settings. Called by GitSettingsDialog._save_settings()."""
        save_ssh_settings(
            self._ssh_exe_edit.text().strip(),
            self._ssh_key_edit.text().strip(),
        )

    def restore_defaults(self) -> None:
        """Reset SSH settings to empty. Called by GitSettingsDialog."""
        self._ssh_exe_edit.clear()
        self._ssh_key_edit.clear()
        self._perm_status_label.clear()
        self._fix_perm_btn.setVisible(False)
        self._exe_status_label.clear()
        self._test_output.clear()
        self._load_ssh_config_file()

    # ===================================================================
    # Validation & status updates
    # ===================================================================

    def _on_exe_changed(self, text: str) -> None:
        """Validate SSH executable path and detect type (OpenSSH vs plink)."""
        if not text:
            self._exe_status_label.setText(
                self.tr("Empty = no GIT_SSH_COMMAND set (system default is used)")
            )
            self._exe_status_label.setProperty("class", "")
            self._exe_status_label.style().polish(self._exe_status_label)
            return

        p = Path(text)
        if p.exists():
            exe_type = detect_ssh_exe_type(text)
            if exe_type == "plink":
                self._exe_status_label.setText(
                    self.tr(
                        "PuTTY plink detected — uses GIT_SSH instead of "
                        "GIT_SSH_COMMAND.\nMake sure Pageant is running "
                        "and has your key loaded."
                    )
                )
                self._exe_status_label.setProperty("class", "info")
            else:
                self._exe_status_label.setText(self.tr("Found: {name}").format(name=p.name))
                self._exe_status_label.setProperty("class", "success")
        else:
            self._exe_status_label.setText(self.tr("File not found"))
            self._exe_status_label.setProperty("class", "warning")
        self._exe_status_label.style().polish(self._exe_status_label)

    def _on_key_changed(self, text: str) -> None:
        """Validate key file and check permissions."""
        if not text:
            self._perm_status_label.clear()
            self._fix_perm_btn.setVisible(False)
            return

        status, message = check_key_permissions(text)

        if status == PermissionStatus.OK:
            self._perm_status_label.setText(message)
            self._perm_status_label.setProperty("class", "success")
            self._fix_perm_btn.setVisible(False)
        elif status == PermissionStatus.TOO_OPEN:
            self._perm_status_label.setText(message)
            self._perm_status_label.setProperty("class", "warning")
            self._fix_perm_btn.setVisible(True)
        elif status == PermissionStatus.NOT_FOUND:
            self._perm_status_label.setText(message)
            self._perm_status_label.setProperty("class", "error")
            self._fix_perm_btn.setVisible(False)
        else:
            self._perm_status_label.setText(message)
            self._perm_status_label.setProperty("class", "")
            self._fix_perm_btn.setVisible(False)

        self._perm_status_label.style().polish(self._perm_status_label)

    # ===================================================================
    # Button Handlers
    # ===================================================================

    def _on_browse_exe(self) -> None:
        """Open file picker for SSH executable."""
        if sys.platform == "win32":
            start_dir = "C:\\Program Files\\Git\\usr\\bin"
            filter_str = self.tr("SSH Executables (ssh.exe);;All Files (*.*)")
        else:
            start_dir = "/usr/bin"
            filter_str = self.tr("All Files (*)")

        path, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("Select SSH Program"),
            start_dir,
            filter_str,
        )
        if path:
            self._ssh_exe_edit.setText(path)

    def _on_browse_key(self) -> None:
        """Open file picker for SSH private key."""
        start_dir = str(Path.home() / ".ssh")
        path, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("Select SSH Key File"),
            start_dir,
            self.tr("All Files (*)"),
        )
        if path:
            self._ssh_key_edit.setText(path)

    def _on_auto_detect(self) -> None:
        """Auto-detect SSH executable and key in background thread."""
        self._auto_detect_btn.setEnabled(False)
        self._auto_detect_btn.setText(self.tr("Searching..."))
        self._test_output.setPlainText(self.tr("Searching for SSH program and key..."))

        worker = _SshAutoDetectWorker()
        worker.finished.connect(self._on_auto_detect_done)
        worker.finished.connect(worker.deleteLater)
        self._worker = worker
        worker.start()

    def _on_auto_detect_done(self, ssh_exe: str, key_path: str) -> None:
        """Handle auto-detect results."""
        self._auto_detect_btn.setEnabled(True)
        self._auto_detect_btn.setText(self.tr("Auto-Detect"))

        lines = []
        if ssh_exe:
            self._ssh_exe_edit.setText(ssh_exe)
            lines.append(self.tr("SSH program found: {path}").format(path=ssh_exe))
        else:
            lines.append(self.tr("No SSH program found. Please specify manually."))

        if key_path:
            self._ssh_key_edit.setText(key_path)
            lines.append(self.tr("SSH key found: {path}").format(path=key_path))
        else:
            lines.append(self.tr("No key found in ~/.ssh/ (or no matching .pub file exists)."))

        self._test_output.setPlainText("\n".join(lines))

    def _on_fix_permissions(self) -> None:
        """Fix SSH key permissions."""
        key_path = self._ssh_key_edit.text().strip()
        if not key_path:
            return

        success, message = fix_key_permissions(key_path)
        self._test_output.setPlainText(message)

        # Re-check permissions after fix
        self._on_key_changed(key_path)

    def _on_test_connection(self) -> None:
        """Test SSH connection in background thread."""
        ssh_exe = self._ssh_exe_edit.text().strip()
        key_path = self._ssh_key_edit.text().strip()
        host = self._test_host_edit.text().strip() or "github.com"

        self._test_btn.setEnabled(False)
        self._test_btn.setText(self.tr("Connecting..."))
        self._test_output.setPlainText(
            self.tr("Testing SSH connection to {host}...").format(host=host)
        )

        worker = _SshTestWorker(host, ssh_exe, key_path)
        worker.finished.connect(self._on_test_done)
        worker.finished.connect(worker.deleteLater)
        self._worker = worker
        worker.start()

    def _on_test_done(self, success: bool, output: str) -> None:
        """Handle connection test result."""
        self._test_btn.setEnabled(True)
        self._test_btn.setText(self.tr("Test Connection"))

        if success:
            self._test_output.setPlainText(
                self.tr("Connection successful!\n\n{output}").format(output=output)
            )
        else:
            self._test_output.setPlainText(
                self.tr("Connection failed.\n\n{output}").format(output=output)
            )
