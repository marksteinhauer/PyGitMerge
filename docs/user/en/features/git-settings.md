# Git Configuration

The **Git Configuration** dialog manages all Git-related settings separately from [application preferences](settings.md). This separation ensures that Preferences opens instantly, while Git settings are loaded in the background.

## Opening Git Configuration

- **Menu:** Edit → Git Configuration...

When opened, a progress dialog appears while Git configuration values are read from `git config --global`. This avoids UI freezes, especially on slower systems.

## Git Backend

| Backend | Description |
|---------|-------------|
| **Auto** (default) | Automatic selection of the best backend |
| **pygit2** | Native Python library, faster |
| **Git CLI** | Uses the installed `git` tool |

## Identity

- **User Name**: Your name for commits
- **User Email**: Your email address (format validation active)

> **Note:** Reads and writes `git config --global user.name / user.email`.

## Repository Defaults

- **Default Branch**: Default branch name for new repositories (default: `main`)
- **Line Endings**: Line ending conversion (`core.autocrlf`)
  - **(not set)** — No change
  - **true** — CRLF on checkout, LF on commit (Windows)
  - **input** — LF on commit only (Linux/macOS)
  - **false** — No conversion

## Pull & Push

- **Pull Strategy**: Pull behavior (`pull.rebase`)
  - **false** — Merge (default Git behavior)
  - **true** — Rebase on top of remote
  - **merges** — Rebase but preserve local merges
- **Push Default**: Push behavior (`push.default`)
  - **simple** — Push current branch to upstream
  - **current** — Push to same-name remote branch
  - **matching** — Push all matching branches

## Clone Settings

- **Default Clone Directory**: Default directory for `git clone` (path validation active)

## Warnings

- **Warn about uncommitted changes when switching branches**: Warning when switching branches with unsaved changes (default: on)

## Git Aliases

Manage global Git aliases (`git config --global alias.*`):
- Table displays all configured aliases with alias name and command
- **Add**: Add a new alias
- **Remove**: Remove the selected alias

Aliases are written to the Git configuration when saving (OK).

## Restoring Defaults

Click **Restore Defaults** to reset behavior settings (backend, branch, line endings, pull/push) to their defaults.

> **Note:** Git Identity and Git Aliases are not reset, as this would be too destructive.

## Next Steps

- Customize application appearance and editor in [Settings](settings.md)
- Explore the [Keyboard Shortcuts](../keyboard-shortcuts.md)
- Learn about [Remote Operations](remote-operations.md)
