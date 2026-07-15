# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Git configuration dialog for PyGitMerge.

Separated from the main Preferences dialog so that application settings
open instantly.  Git config reads happen in a background thread before
this dialog is shown, avoiding DOS-box flicker on Windows.
"""

import logging
import re
import subprocess
import sys
import time
from pathlib import Path

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pygitmerge.ui.base_dialog import BaseDialog
from pygitmerge.ui.ssh_settings_page import SSHSettingsPage

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Git config helpers
# ---------------------------------------------------------------------------

# On Windows, prevent a console window from flashing for every subprocess call.
_SUBPROCESS_KWARGS: dict = {}
if sys.platform == "win32":
    _SUBPROCESS_KWARGS["creationflags"] = subprocess.CREATE_NO_WINDOW


def _emit(
    command: str, args: dict, duration_ms: float, success: bool, stdout: str = "", stderr: str = ""
) -> None:
    """Emit a git command event for the Git Commands panel."""
    try:
        from pygitmerge.core.git_events import emit_git_command

        emit_git_command(
            command,
            args,
            duration_ms,
            success=success,
            backend="cli",
            stdout=stdout,
            stderr=stderr,
            source="internal",
        )
    except Exception:
        pass  # Don't let logging failures break config reads


def read_git_config(key: str) -> str:
    """Read a value from git config --global.

    Returns empty string if key is not set or git is not available.
    """
    t0 = time.monotonic()
    try:
        result = subprocess.run(
            ["git", "config", "--global", "--get", key],
            capture_output=True,
            text=True,
            timeout=2,
            **_SUBPROCESS_KWARGS,
        )
        ms = (time.monotonic() - t0) * 1000
        ok = result.returncode == 0
        value = result.stdout.strip() if ok else ""
        _emit(
            "config",
            {"--global --get": key},
            ms,
            ok,
            stdout=value or "(not set)",
            stderr=getattr(result, "stderr", "") or "",
        )
        return value
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        ms = (time.monotonic() - t0) * 1000
        _emit("config", {"--global --get": key}, ms, False, stdout="(git not available)")
        return ""


def write_git_config(key: str, value: str) -> bool:
    """Write a value to git config --global, or unset if value is empty.

    Returns True on success.
    """
    t0 = time.monotonic()
    try:
        if value:
            result = subprocess.run(
                ["git", "config", "--global", key, value],
                capture_output=True,
                text=True,
                timeout=2,
                **_SUBPROCESS_KWARGS,
            )
            ok = result.returncode == 0
            ms = (time.monotonic() - t0) * 1000
            _emit(
                "config",
                {"--global": key, "value": value},
                ms,
                ok,
                stdout=f"{key} = {value}" if ok else "",
                stderr=getattr(result, "stderr", "") or "",
            )
            return ok
        else:
            # Unset — returncode 5 means key didn't exist (not an error)
            result = subprocess.run(
                ["git", "config", "--global", "--unset", key],
                capture_output=True,
                text=True,
                timeout=2,
                **_SUBPROCESS_KWARGS,
            )
            ok = result.returncode in (0, 5)
            ms = (time.monotonic() - t0) * 1000
            _emit(
                "config",
                {"--global --unset": key},
                ms,
                ok,
                stdout=f"{key} unset" if ok else "",
                stderr=getattr(result, "stderr", "") or "",
            )
            return ok
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        ms = (time.monotonic() - t0) * 1000
        _emit("config", {"--global": key}, ms, False, stdout="(git not available)")
        return False


def read_all_aliases() -> dict[str, str]:
    """Read all git aliases from global config.

    Returns dict mapping alias name to command string.
    """
    t0 = time.monotonic()
    try:
        result = subprocess.run(
            ["git", "config", "--global", "--get-regexp", "^alias\\."],
            capture_output=True,
            text=True,
            timeout=2,
            **_SUBPROCESS_KWARGS,
        )
        ms = (time.monotonic() - t0) * 1000
        ok = result.returncode == 0
        _emit(
            "config", {"--global --get-regexp": "^alias\\."}, ms, ok, stdout=result.stdout.strip()
        )
        aliases: dict[str, str] = {}
        for line in result.stdout.strip().split("\n"):
            if line:
                parts = line.split(" ", 1)
                if len(parts) == 2:
                    name = parts[0].replace("alias.", "")
                    aliases[name] = parts[1]
        return aliases
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        ms = (time.monotonic() - t0) * 1000
        _emit("config", {"--global --get-regexp": "^alias\\."}, ms, False)
        return {}


def load_all_git_config() -> dict:
    """Load all git config values needed by GitSettingsDialog.

    This runs in a background thread before the dialog opens.
    Returns a dict with all values ready to populate the UI.
    """
    return {
        "user_name": read_git_config("user.name"),
        "user_email": read_git_config("user.email"),
        "default_branch": read_git_config("init.defaultBranch"),
        "autocrlf": read_git_config("core.autocrlf"),
        "pull_rebase": read_git_config("pull.rebase"),
        "push_default": read_git_config("push.default"),
        "aliases": read_all_aliases(),
    }


# ---------------------------------------------------------------------------
# GitSettingsDialog
# ---------------------------------------------------------------------------


class GitSettingsDialog(BaseDialog):
    """Dialog for Git-related settings (identity, aliases, behavior).

    Receives pre-loaded git config data so the constructor does no
    subprocess calls.
    """

    PAGE_GENERAL = 0
    PAGE_IDENTITY = 1
    PAGE_BEHAVIOR = 2
    PAGE_ALIASES = 3
    PAGE_SSH = 4

    def __init__(
        self,
        git_config: dict,
        parent: QWidget | None = None,
        remote_url: str = "",
    ):
        super().__init__(parent)
        self.setModal(True)
        self.setObjectName("gitSettingsDialog")
        self.setWindowTitle(self.tr("Git Configuration"))
        self.resize(700, 550)

        self._git_config = git_config
        self._remote_url = remote_url

        self._setup_ui()
        self._load_settings()
        self._update_changed_markers()

        # Pre-fill SSH test host from repo remote
        if remote_url:
            from pygitmerge.utils.ssh_config import extract_host_from_remote_url

            host = extract_host_from_remote_url(remote_url)
            if host:
                self._ssh_page.set_repo_host(host)

    # ===================================================================
    # UI Setup
    # ===================================================================

    def _setup_ui(self) -> None:
        """Setup sidebar + stacked pages + button box."""
        layout = QVBoxLayout(self)

        content_layout = QHBoxLayout()

        # Sidebar
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(180)
        self.sidebar.setObjectName("settingsSidebar")
        self.sidebar.setSpacing(2)
        self.sidebar.currentRowChanged.connect(self._on_sidebar_changed)

        for label in [
            self.tr("General"),
            self.tr("Identity"),
            self.tr("Behavior"),
            self.tr("Aliases"),
            self.tr("SSH"),
        ]:
            self.sidebar.addItem(label)

        content_layout.addWidget(self.sidebar)

        # Pages (each wrapped in QScrollArea)
        self.pages = QStackedWidget()
        self._ssh_page = SSHSettingsPage()
        for page_widget in [
            self._create_general_page(),
            self._create_identity_page(),
            self._create_behavior_page(),
            self._create_aliases_page(),
            self._ssh_page,
        ]:
            scroll = QScrollArea()
            scroll.setWidget(page_widget)
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QScrollArea.Shape.NoFrame)
            self.pages.addWidget(scroll)
        content_layout.addWidget(self.pages, 1)

        layout.addLayout(content_layout)

        # Button box
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.RestoreDefaults
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        restore_btn = self.button_box.button(QDialogButtonBox.StandardButton.RestoreDefaults)
        restore_btn.setText(self.tr("Restore Defaults"))
        restore_btn.setToolTip(self.tr("Restore default settings for the current page"))
        restore_btn.clicked.connect(self._restore_defaults)
        layout.addWidget(self.button_box)

        self.sidebar.setCurrentRow(0)

    def _on_sidebar_changed(self, row: int) -> None:
        """Switch page when sidebar selection changes."""
        if row >= 0:
            self.pages.setCurrentIndex(row)

    # --- Pages ------------------------------------------------------------

    def _create_general_page(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        self._create_backend_section(layout)
        self._create_clone_section(layout)
        self._create_warnings_section(layout)
        layout.addStretch()
        return widget

    def _create_identity_page(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        self._create_identity_section(layout)
        layout.addStretch()
        return widget

    def _create_behavior_page(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        self._create_defaults_section(layout)
        self._create_pull_push_section(layout)
        layout.addStretch()
        return widget

    def _create_aliases_page(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        self._create_aliases_section(layout)
        return widget

    # --- Sections ---------------------------------------------------------

    def _create_backend_section(self, parent_layout: QVBoxLayout) -> None:
        group = QGroupBox(self.tr("Git Backend"))
        vlayout = QVBoxLayout(group)

        self._backend_form = QFormLayout()
        self.git_backend_combo = QComboBox()
        self.git_backend_combo.addItems(["Auto", "Git CLI", "pygit2"])
        self.git_backend_combo.currentTextChanged.connect(self._on_git_backend_changed)
        self.git_backend_combo.currentTextChanged.connect(lambda: self._update_changed_markers())
        self._backend_form.addRow(self.tr("Backend:"), self.git_backend_combo)
        vlayout.addLayout(self._backend_form)

        self.git_backend_description = QLabel()
        self.git_backend_description.setObjectName("settingsHint")
        self.git_backend_description.setWordWrap(True)
        vlayout.addWidget(self.git_backend_description)

        self.git_backend_status = QLabel()
        self.git_backend_status.setObjectName("settingsHint")
        vlayout.addWidget(self.git_backend_status)

        parent_layout.addWidget(group)

    def _create_identity_section(self, parent_layout: QVBoxLayout) -> None:
        group = QGroupBox(self.tr("Identity"))
        form = QFormLayout(group)

        self.git_user_name_edit = QLineEdit()
        self.git_user_name_edit.setPlaceholderText(self.tr("Your name"))
        form.addRow(self.tr("User Name:"), self.git_user_name_edit)

        self.git_user_email_edit = QLineEdit()
        self.git_user_email_edit.setPlaceholderText(self.tr("your.email@example.com"))
        self.git_user_email_edit.textChanged.connect(self._validate_email)
        form.addRow(self.tr("User Email:"), self.git_user_email_edit)

        hint = QLabel(self.tr("Reads and writes git config --global user.name / user.email."))
        hint.setObjectName("settingsHint")
        hint.setWordWrap(True)
        form.addRow("", hint)

        parent_layout.addWidget(group)

    def _create_defaults_section(self, parent_layout: QVBoxLayout) -> None:
        group = QGroupBox(self.tr("Repository Defaults"))
        form = QFormLayout(group)

        self.default_branch_combo = QComboBox()
        self.default_branch_combo.setEditable(True)
        self.default_branch_combo.addItems(["main", "master"])
        self.default_branch_combo.setToolTip(
            self.tr("Default branch name for new repositories (init.defaultBranch)")
        )
        self.default_branch_combo.currentTextChanged.connect(lambda: self._update_changed_markers())
        form.addRow(self.tr("Default Branch:"), self.default_branch_combo)

        self.autocrlf_combo = QComboBox()
        self.autocrlf_combo.addItem(self.tr("(not set)"), "")
        self.autocrlf_combo.addItem("true", "true")
        self.autocrlf_combo.addItem("false", "false")
        self.autocrlf_combo.addItem("input", "input")
        self.autocrlf_combo.setToolTip(
            self.tr(
                "Line ending conversion (core.autocrlf):\n"
                "(not set) = No conversion (Git default)\n"
                "true = Convert to CRLF on checkout, LF on commit (Windows)\n"
                "input = Convert to LF on commit only (Linux/macOS)\n"
                "false = No conversion"
            )
        )
        self.autocrlf_combo.currentIndexChanged.connect(lambda: self._update_changed_markers())
        form.addRow(self.tr("Line Endings:"), self.autocrlf_combo)

        parent_layout.addWidget(group)

    def _create_pull_push_section(self, parent_layout: QVBoxLayout) -> None:
        group = QGroupBox(self.tr("Pull && Push"))
        form = QFormLayout(group)

        self.pull_rebase_combo = QComboBox()
        self.pull_rebase_combo.addItem(self.tr("(not set)"), "")
        self.pull_rebase_combo.addItem("false", "false")
        self.pull_rebase_combo.addItem("true", "true")
        self.pull_rebase_combo.addItem("merges", "merges")
        self.pull_rebase_combo.setToolTip(
            self.tr(
                "Pull strategy (pull.rebase):\n"
                "(not set) = Merge (Git default)\n"
                "false = Merge\n"
                "true = Rebase local commits on top of remote\n"
                "merges = Rebase but preserve local merges"
            )
        )
        self.pull_rebase_combo.currentIndexChanged.connect(lambda: self._update_changed_markers())
        form.addRow(self.tr("Pull Strategy:"), self.pull_rebase_combo)

        self.push_default_combo = QComboBox()
        self.push_default_combo.addItem(self.tr("(not set)"), "")
        self.push_default_combo.addItem("simple", "simple")
        self.push_default_combo.addItem("current", "current")
        self.push_default_combo.addItem("matching", "matching")
        self.push_default_combo.setToolTip(
            self.tr(
                "Push behavior (push.default):\n"
                "(not set) = Push current branch to upstream (Git default: simple)\n"
                "simple = Push current branch to upstream\n"
                "current = Push current branch to same-name remote branch\n"
                "matching = Push all matching branches"
            )
        )
        self.push_default_combo.currentIndexChanged.connect(lambda: self._update_changed_markers())
        form.addRow(self.tr("Push Default:"), self.push_default_combo)

        parent_layout.addWidget(group)

    def _create_clone_section(self, parent_layout: QVBoxLayout) -> None:
        group = QGroupBox(self.tr("Default Clone Directory"))
        vlayout = QVBoxLayout(group)

        self.default_clone_dir_edit = QLineEdit()
        self.default_clone_dir_edit.setPlaceholderText(
            self.tr("Leave empty to use recent repos or home directory")
        )
        self.default_clone_dir_edit.textChanged.connect(self._validate_clone_dir)
        vlayout.addWidget(self.default_clone_dir_edit)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.browse_clone_dir_button = QPushButton(self.tr("Browse..."))
        self.browse_clone_dir_button.clicked.connect(self._on_browse_clone_dir)
        btn_row.addWidget(self.browse_clone_dir_button)
        vlayout.addLayout(btn_row)

        parent_layout.addWidget(group)

    def _create_warnings_section(self, parent_layout: QVBoxLayout) -> None:
        group = QGroupBox(self.tr("Warnings"))
        vlayout = QVBoxLayout(group)

        self.warn_uncommitted_checkbox = QCheckBox(
            self.tr("Warn about uncommitted changes when switching branches")
        )
        self.warn_uncommitted_checkbox.setToolTip(
            self.tr(
                "Show a warning dialog when switching branches while there are uncommitted changes."
            )
        )
        self.warn_uncommitted_checkbox.toggled.connect(lambda: self._update_changed_markers())
        vlayout.addWidget(self.warn_uncommitted_checkbox)

        parent_layout.addWidget(group)

    def _create_aliases_section(self, parent_layout: QVBoxLayout) -> None:
        group = QGroupBox(self.tr("Git Aliases"))
        vlayout = QVBoxLayout(group)

        self._alias_table = QTableWidget(0, 2)
        self._alias_table.setHorizontalHeaderLabels([self.tr("Alias"), self.tr("Command")])
        self._alias_table.horizontalHeader().setStretchLastSection(True)
        self._alias_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Interactive
        )
        self._alias_table.setColumnWidth(0, 120)
        self._alias_table.verticalHeader().setDefaultSectionSize(36)
        self._alias_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._alias_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        vlayout.addWidget(self._alias_table)

        btn_row = QHBoxLayout()
        self._add_alias_btn = QPushButton(self.tr("Add"))
        self._add_alias_btn.clicked.connect(self._on_add_alias)
        btn_row.addWidget(self._add_alias_btn)

        self._remove_alias_btn = QPushButton(self.tr("Remove"))
        self._remove_alias_btn.clicked.connect(self._on_remove_alias)
        btn_row.addWidget(self._remove_alias_btn)

        btn_row.addStretch()
        vlayout.addLayout(btn_row)

        parent_layout.addWidget(group)

    # ===================================================================
    # Load Settings
    # ===================================================================

    def _load_settings(self) -> None:
        """Populate fields from pre-loaded git config + QSettings."""
        cfg = self._git_config
        settings = QSettings("PyGitMerge", "PyGitMerge")

        # Git backend (app setting)
        git_backend = settings.value("advanced/git_backend", "Auto")
        idx = self.git_backend_combo.findText(git_backend)
        if idx >= 0:
            self.git_backend_combo.setCurrentIndex(idx)
        self._on_git_backend_changed(self.git_backend_combo.currentText())

        # Identity
        self.git_user_name_edit.setText(cfg.get("user_name", ""))
        self.git_user_email_edit.setText(cfg.get("user_email", ""))

        # Repository defaults
        default_branch = cfg.get("default_branch", "")
        if default_branch:
            idx = self.default_branch_combo.findText(default_branch)
            if idx >= 0:
                self.default_branch_combo.setCurrentIndex(idx)
            else:
                self.default_branch_combo.setCurrentText(default_branch)

        self._select_combo_by_data(self.autocrlf_combo, cfg.get("autocrlf", ""))
        self._select_combo_by_data(self.pull_rebase_combo, cfg.get("pull_rebase", ""))
        self._select_combo_by_data(self.push_default_combo, cfg.get("push_default", ""))

        # Clone dir (app setting)
        self.default_clone_dir_edit.setText(settings.value("repository/default_clone_dir", ""))

        # Warnings (app setting)
        self.warn_uncommitted_checkbox.setChecked(
            settings.value("warnings/warn_uncommitted_on_checkout", True, type=bool)
        )

        # Aliases
        self._populate_aliases(cfg.get("aliases", {}))

    def _populate_aliases(self, aliases: dict[str, str]) -> None:
        """Fill the alias table from a dict."""
        self._alias_table.setRowCount(0)
        for name, command in sorted(aliases.items()):
            row = self._alias_table.rowCount()
            self._alias_table.insertRow(row)
            self._alias_table.setItem(row, 0, QTableWidgetItem(name))
            self._alias_table.setItem(row, 1, QTableWidgetItem(command))

    # ===================================================================
    # Save Settings
    # ===================================================================

    def _save_settings(self) -> None:
        """Save all values to git config --global and QSettings."""
        settings = QSettings("PyGitMerge", "PyGitMerge")

        # Git backend (app setting)
        settings.setValue("advanced/git_backend", self.git_backend_combo.currentText())

        # Identity
        write_git_config("user.name", self.git_user_name_edit.text().strip())
        write_git_config("user.email", self.git_user_email_edit.text().strip())

        # Repository defaults
        default_branch = self.default_branch_combo.currentText().strip()
        if default_branch:
            write_git_config("init.defaultBranch", default_branch)

        write_git_config("core.autocrlf", self.autocrlf_combo.currentData() or "")
        write_git_config("pull.rebase", self.pull_rebase_combo.currentData() or "")
        write_git_config("push.default", self.push_default_combo.currentData() or "")

        # Clone dir (app setting)
        settings.setValue("repository/default_clone_dir", self.default_clone_dir_edit.text())

        # Warnings (app setting)
        settings.setValue(
            "warnings/warn_uncommitted_on_checkout",
            self.warn_uncommitted_checkbox.isChecked(),
        )

        # SSH
        self._ssh_page.save_settings()

        # Aliases
        self._save_aliases()

    def _save_aliases(self) -> None:
        """Write alias changes back to git config --global."""
        current = read_all_aliases()

        table_aliases: dict[str, str] = {}
        for row in range(self._alias_table.rowCount()):
            name_item = self._alias_table.item(row, 0)
            cmd_item = self._alias_table.item(row, 1)
            name = name_item.text().strip() if name_item else ""
            cmd = cmd_item.text().strip() if cmd_item else ""
            if name and cmd:
                table_aliases[name] = cmd

        # Remove deleted aliases
        for name in current:
            if name not in table_aliases:
                write_git_config(f"alias.{name}", "")

        # Add / update aliases
        for name, cmd in table_aliases.items():
            if current.get(name) != cmd:
                write_git_config(f"alias.{name}", cmd)

    # ===================================================================
    # Accept / Reject
    # ===================================================================

    def _on_accept(self) -> None:
        self._save_settings()
        self.accept()

    # ===================================================================
    # Restore Defaults
    # ===================================================================

    def _restore_defaults(self) -> None:
        """Restore defaults (does not touch identity or aliases)."""
        self.git_backend_combo.setCurrentText("Auto")
        self.default_branch_combo.setCurrentText("main")
        self.autocrlf_combo.setCurrentIndex(0)
        self.pull_rebase_combo.setCurrentIndex(0)
        self.push_default_combo.setCurrentIndex(0)
        self.default_clone_dir_edit.clear()
        self.warn_uncommitted_checkbox.setChecked(True)
        # SSH
        self._ssh_page.restore_defaults()
        # Reload aliases from pre-loaded config (discard local edits)
        self._populate_aliases(self._git_config.get("aliases", {}))
        self._update_changed_markers()

    # ===================================================================
    # Changed-value markers
    # ===================================================================

    @staticmethod
    def _mark_label_for_field(layout: QFormLayout, field: QWidget, changed: bool) -> None:
        """Bold/unbold the label for a field in a QFormLayout."""
        label = layout.labelForField(field)
        if label and hasattr(label, "font"):
            font = label.font()
            font.setBold(changed)
            label.setFont(font)

    @staticmethod
    def _mark_checkbox_changed(checkbox: QCheckBox, changed: bool) -> None:
        """Bold/unbold a checkbox (which is its own label)."""
        font = checkbox.font()
        font.setBold(changed)
        checkbox.setFont(font)

    def _update_changed_markers(self) -> None:
        """Update bold markers for all fields that differ from defaults."""
        # --- General page ---
        self._mark_label_for_field(
            self._backend_form,
            self.git_backend_combo,
            self.git_backend_combo.currentText() != "Auto",
        )

        # --- Behavior page ---
        defaults_group = self.default_branch_combo.parent()
        if defaults_group:
            defaults_form = defaults_group.layout()
            if isinstance(defaults_form, QFormLayout):
                self._mark_label_for_field(
                    defaults_form,
                    self.default_branch_combo,
                    self.default_branch_combo.currentText() != "main",
                )
                self._mark_label_for_field(
                    defaults_form,
                    self.autocrlf_combo,
                    self.autocrlf_combo.currentIndex() != 0,
                )

        pull_push_group = self.pull_rebase_combo.parent()
        if pull_push_group:
            pull_push_form = pull_push_group.layout()
            if isinstance(pull_push_form, QFormLayout):
                self._mark_label_for_field(
                    pull_push_form,
                    self.pull_rebase_combo,
                    self.pull_rebase_combo.currentIndex() != 0,
                )
                self._mark_label_for_field(
                    pull_push_form,
                    self.push_default_combo,
                    self.push_default_combo.currentIndex() != 0,
                )

        self._mark_checkbox_changed(
            self.warn_uncommitted_checkbox,
            not self.warn_uncommitted_checkbox.isChecked(),
        )

    # ===================================================================
    # Backend status
    # ===================================================================

    def _on_git_backend_changed(self, backend: str) -> None:
        descriptions = {
            "Auto": self.tr(
                "Automatically select the best backend for your platform.\n"
                "Windows/macOS: Git CLI (faster, better SSH support)\n"
                "Linux: pygit2 (fast enough, no external dependency)"
            ),
            "Git CLI": self.tr(
                "Use the Git command-line tool for all operations.\n"
                "Requires Git to be installed on your system."
            ),
            "pygit2": self.tr(
                "Use the pygit2 library (libgit2 bindings).\nNo external dependencies."
            ),
        }
        self.git_backend_description.setText(descriptions.get(backend, ""))
        self._update_git_backend_status()

    def _update_git_backend_status(self) -> None:
        from pygitmerge.core.git_cli_backend import (
            GitCliBackend,
            get_default_backend,
            is_git_cli_available,
        )

        selected = self.git_backend_combo.currentText()
        parts: list[str] = []

        if is_git_cli_available():
            version = GitCliBackend.get_version()
            v_str = ".".join(str(v) for v in version) if version else "unknown"
            parts.append(self.tr("Git CLI: v{version} (available)").format(version=v_str))
        else:
            parts.append(self.tr("Git CLI: not available"))

        try:
            import pygit2

            parts.append(
                self.tr("pygit2: v{version} (available)").format(version=pygit2.__version__)
            )
        except ImportError:
            parts.append(self.tr("pygit2: not available"))

        if selected == "Auto":
            parts.append(self.tr("Will use: {backend}").format(backend=get_default_backend()))
        elif selected == "Git CLI" and not is_git_cli_available():
            parts.append(self.tr("Git CLI not available, will fall back to pygit2"))
        elif selected == "pygit2":
            parts.append(self.tr("Will use: pygit2"))
        else:
            parts.append(self.tr("Will use: Git CLI"))

        self.git_backend_status.setText("\n".join(parts))

    # ===================================================================
    # Validation & utility handlers
    # ===================================================================

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def _validate_email(self, text: str) -> None:
        if text and not self._EMAIL_RE.match(text):
            self.git_user_email_edit.setStyleSheet("border: 1px solid red;")
        else:
            self.git_user_email_edit.setStyleSheet("")

    def _validate_clone_dir(self, text: str) -> None:
        if text and not Path(text).is_dir():
            self.default_clone_dir_edit.setStyleSheet("border: 1px solid red;")
        else:
            self.default_clone_dir_edit.setStyleSheet("")

    def _on_browse_clone_dir(self) -> None:
        current = self.default_clone_dir_edit.text() or str(Path.home())
        directory = QFileDialog.getExistingDirectory(
            self,
            self.tr("Select Default Clone Directory"),
            current,
            QFileDialog.Option.ShowDirsOnly,
        )
        if directory:
            self.default_clone_dir_edit.setText(directory)

    def _on_add_alias(self) -> None:
        row = self._alias_table.rowCount()
        self._alias_table.insertRow(row)
        self._alias_table.setItem(row, 0, QTableWidgetItem(""))
        self._alias_table.setItem(row, 1, QTableWidgetItem(""))
        self._alias_table.editItem(self._alias_table.item(row, 0))

    def _on_remove_alias(self) -> None:
        row = self._alias_table.currentRow()
        if row >= 0:
            self._alias_table.removeRow(row)

    # ===================================================================
    # Helpers
    # ===================================================================

    @staticmethod
    def _select_combo_by_data(combo: QComboBox, value: str) -> None:
        for i in range(combo.count()):
            if combo.itemData(i) == value:
                combo.setCurrentIndex(i)
                return
        combo.setCurrentIndex(0)
