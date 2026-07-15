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
Custom exceptions for PyGitMerge.
"""


class PyGitMergeError(Exception):
    """Base exception for all PyGitMerge errors."""

    pass


class RepositoryError(PyGitMergeError):
    """Repository-related errors."""

    pass


class RepositoryNotFoundError(RepositoryError):
    """Repository not found at specified path."""

    def __init__(self, path: str):
        self.path = path
        super().__init__(f"No Git repository found at: {path}")


class InvalidRepositoryError(RepositoryError):
    """Repository is corrupted or invalid."""

    def __init__(self, path: str, reason: str = ""):
        self.path = path
        self.reason = reason
        message = f"Invalid Git repository at: {path}"
        if reason:
            message += f" ({reason})"
        super().__init__(message)


class GitOperationError(PyGitMergeError):
    """Git operation failed."""

    def __init__(self, operation: str, details: str):
        self.operation = operation
        self.details = details
        super().__init__(f"Git operation '{operation}' failed: {details}")


class BranchError(PyGitMergeError):
    """Branch operation error."""

    pass


class BranchNotFoundError(BranchError):
    """Branch not found."""

    def __init__(self, branch_name: str):
        self.branch_name = branch_name
        super().__init__(f"Branch not found: {branch_name}")


class BranchAlreadyExistsError(BranchError):
    """Branch already exists."""

    def __init__(self, branch_name: str):
        self.branch_name = branch_name
        super().__init__(f"Branch already exists: {branch_name}")


class MergeError(PyGitMergeError):
    """Merge operation error."""

    pass


class MergeConflictError(MergeError):
    """Merge resulted in conflicts."""

    def __init__(self, conflicts: list):
        self.conflicts = conflicts
        super().__init__(f"Merge has {len(conflicts)} conflict(s)")


class NoMergeInProgressError(MergeError):
    """No merge in progress."""

    def __init__(self):
        super().__init__("No merge in progress")


class RebaseError(PyGitMergeError):
    """Rebase operation error."""

    pass


class RebaseConflictError(RebaseError):
    """Rebase resulted in conflicts."""

    def __init__(self, conflicts: list):
        self.conflicts = conflicts
        super().__init__(f"Rebase has {len(conflicts)} conflict(s)")


class NoRebaseInProgressError(RebaseError):
    """No rebase in progress."""

    def __init__(self):
        super().__init__("No rebase in progress")


class CherryPickError(PyGitMergeError):
    """Cherry-pick operation error."""

    pass


class NoCherryPickInProgressError(CherryPickError):
    """No cherry-pick in progress."""

    def __init__(self):
        super().__init__("No cherry-pick in progress")


class RevertError(PyGitMergeError):
    """Revert operation error."""

    pass


class NoRevertInProgressError(RevertError):
    """No revert in progress."""

    def __init__(self):
        super().__init__("No revert in progress")


class CommitError(PyGitMergeError):
    """Commit operation error."""

    pass


class NothingToCommitError(CommitError):
    """Nothing to commit (no changes staged)."""

    def __init__(self):
        super().__init__("Nothing to commit (no changes staged)")


class ConfigurationError(PyGitMergeError):
    """Configuration error."""

    pass


class InvalidConfigError(ConfigurationError):
    """Invalid configuration."""

    def __init__(self, key: str, reason: str):
        self.key = key
        self.reason = reason
        super().__init__(f"Invalid configuration for '{key}': {reason}")


class CredentialError(GitOperationError):
    """Base class for credential-related errors."""

    def __init__(self, message: str):
        super().__init__("credentials", message)


class CredentialRequiredError(CredentialError):
    """
    Raised when credentials are required but not available.

    This error is raised when a remote operation (push, pull, fetch, clone)
    requires authentication but no valid credentials could be obtained from:
    - SSH agent
    - SSH keys in ~/.ssh
    - Git credential helper
    - System keyring

    The UI should catch this error and prompt the user for credentials.
    """

    def __init__(
        self,
        url: str,
        allowed_types: int,
        message: str | None = None,
    ):
        self.url = url
        self.allowed_types = allowed_types
        self.requires_username_password = bool(allowed_types & 1)  # USERPASS_PLAINTEXT
        self.requires_ssh_key = bool(allowed_types & 4)  # SSH_KEY

        if message is None:
            message = f"Authentication required for {url}"

        super().__init__(message)

    def get_provider_hint(self) -> str | None:
        """Return a hint about which provider this URL belongs to."""
        url_lower = self.url.lower()
        if "github.com" in url_lower:
            return "GitHub"
        elif "gitlab" in url_lower:
            return "GitLab"
        elif "bitbucket" in url_lower:
            return "Bitbucket"
        elif "dev.azure.com" in url_lower or "visualstudio.com" in url_lower:
            return "Azure DevOps"
        return None

    def get_token_url(self) -> str | None:
        """Return the URL where the user can create an access token."""
        provider = self.get_provider_hint()
        token_urls = {
            "GitHub": "https://github.com/settings/tokens",
            "GitLab": "https://gitlab.com/-/user_settings/personal_access_tokens",
            "Bitbucket": "https://bitbucket.org/account/settings/app-passwords/",
            "Azure DevOps": "https://dev.azure.com/_usersSettings/tokens",
        }
        return token_urls.get(provider)


class SSHPassphraseRequiredError(CredentialError):
    """
    Raised when an SSH key requires a passphrase.

    This error is raised when trying to use an encrypted SSH key
    without providing the passphrase. The UI should catch this
    and prompt the user for the passphrase.
    """

    def __init__(self, key_path: str):
        self.key_path = key_path
        super().__init__(f"SSH key requires passphrase: {key_path}")


class SSHAuthenticationFailedError(CredentialError):
    """
    Raised when all SSH authentication methods have been exhausted.

    This signals that pygit2 could not authenticate via SSH and the caller
    should fall back to git CLI.
    """

    def __init__(self, url: str, tried_methods: list[str]):
        self.url = url
        self.tried_methods = tried_methods
        methods_str = ", ".join(tried_methods) if tried_methods else "none"
        super().__init__(f"SSH authentication failed for {url}. Tried: {methods_str}.")


class InvalidDelimiterError(PyGitMergeError):
    """Invalid delimiter for word-level merge."""

    def __init__(self, message: str):
        super().__init__(f"Invalid delimiter: {message}")
