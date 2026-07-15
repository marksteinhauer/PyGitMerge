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
Protocols for controller dependencies.

Defines interfaces that MainWindow must implement to work with controllers.
This enables loose coupling and easier testing.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

if TYPE_CHECKING:
    from PyQt6.QtWidgets import QLabel

    from pygitmerge.core.exceptions import (
        CredentialRequiredError,
        SSHPassphraseRequiredError,
    )
    from pygitmerge.core.git_wrapper import GitWrapper


@runtime_checkable
class MainWindowProtocol(Protocol):
    """
    Protocol defining what controllers need from MainWindow.

    Controllers depend on this protocol, not on MainWindow directly.
    This enables:
    - No circular imports
    - Easier testing (mock the protocol)
    - Clear contract of what controllers need
    """

    # Core dependencies
    _git_wrapper: GitWrapper | None
    _remote_callbacks: Any
    _logger: Any

    # UI elements for status updates
    _status_label: QLabel
    _sync_status_label: QLabel

    # State
    _selected_branch: str | None
    _repository: Any

    # UI widgets
    _tab_widget: Any
    _branch_view: Any
    _changes_view: Any
    _commit_view: Any
    _history_view: Any
    _files_view: Any
    _recent_projects_panel: Any

    # Controllers (for inter-controller communication)
    _git_ops_controller: Any
    _changes_controller: Any
    _file_ops_controller: Any

    def repaint(self) -> None:
        """Force immediate UI repaint."""
        ...

    def _on_refresh(self) -> None:
        """Refresh all views."""
        ...

    def _load_branches(self) -> None:
        """Reload branch list."""
        ...

    def _load_commits(self) -> None:
        """Reload commit list."""
        ...

    def _update_repository_info(self) -> None:
        """Update repository info display."""
        ...

    def _handle_credential_error(
        self,
        error: CredentialRequiredError,
        retry_callback: Any,
    ) -> None:
        """Handle credential errors by showing dialog."""
        ...

    def _handle_ssh_passphrase_error(
        self,
        error: SSHPassphraseRequiredError,
        retry_callback: Any,
    ) -> None:
        """Handle SSH passphrase errors by showing dialog."""
        ...

    def _update_operation_menu_visibility(self) -> None:
        """Update Git operation menu items state based on repository state."""
        ...
