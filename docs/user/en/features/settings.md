# Settings

**Settings** (Preferences) allow you to customize PyGitMerge to match your workflow. The dialog uses a sidebar navigation with 5 pages.

> **Note:** Git-related settings (identity, aliases, pull/push behavior) have their own dialog: [Git Configuration](git-settings.md).

## Opening Settings

- **Menu:** Edit → Preferences
- **Keyboard shortcut:** `Ctrl+,`

## Appearance

### Theme

Choose the color scheme:
- **System** - Follows system settings (light/dark)
- **Light** - Light theme
- **Warm Light** - Warm light theme (default)
- **Dark** - Dark theme
- **Midnight** - Very dark theme

The theme is applied live. Clicking **Cancel** restores the previous theme.

### Language

Choose the interface language:
- **English** - English (default)
- **Deutsch** - German
- **Español** - Spanish
- **Français** - French

Language changes are applied immediately to all labels — no restart required. Clicking **Cancel** restores the previous language.

### Repositories Panel

- **Max Recent Repositories**: Number of repositories in the Repositories Panel (5-200, default: 20)

## Editor

### Code Editor

- **Font**: Monospace font for code display
- **Font Size**: Font size in points (6-72 pt, default: 10)
- **Tab Width**: Number of spaces per tab character (2-8, default: 4)
- **Show line numbers**: Display line numbers (default: on)
- **Syntax highlighting**: Colorized code display (default: on)
- **Show whitespace characters**: Make whitespace characters visible
- **Auto-indent**: Automatic indentation

### Merge Editor

- **Show word-level differences**: Highlight changes at the word level within modified lines
- **Automatically stage files after saving**: Automatically add resolved conflicts to the staging area (default: on)

### Performance

- **Diff Cache Size**: Maximum number of cached diffs (default: 100)

> **Note:** These settings apply to all code views: Diff Viewer, File View, and Merge Editor.

## Shortcuts

All keyboard shortcuts can be customized:

1. Select an entry in the tree
2. Click in the shortcut field and press the desired key combination
3. Click **Assign** to apply
4. Click **Reset** to restore a single shortcut to its default

Customized shortcuts are shown in **bold**. Changes take effect immediately.

### Categories

- **File**: File operations (Open, Close, Quit)
- **Edit**: Editing (Undo, Redo, Preferences)
- **View**: View (Toggle panels)
- **Git**: Git operations (Commit, Fetch, Pull, Push)
- **Merge Editor**: Conflict resolution (Navigation, Actions)

## External Tools

### Diff Tool

External program for file comparisons. PyGitMerge automatically detects installed tools.

### Merge Tool

External program for three-way merges.

### External Editor

External text editor (e.g. `code`, `vim`, `nano`, `gedit`).

**Supported tools:**
- **meld** - Graphical Diff/Merge tool (recommended)
- **kdiff3** - KDE Diff/Merge tool
- **kompare** - KDE Diff tool
- **diffuse** - GTK Diff tool
- **code** - Visual Studio Code
- **vimdiff** - Vim-based Diff/Merge

## Advanced

### Log Level

| Level | Description |
|-------|-------------|
| **DEBUG** | All details (for troubleshooting) |
| **INFO** | Normal events (default) |
| **WARNING** | Warnings and errors only |
| **ERROR** | Errors only |

## Recognizing Changed Values

Settings that differ from their default value are marked with a **bold label**. This lets you see at a glance which values have been customized.

## Restoring Defaults

Click **Restore Defaults** to reset the current page's settings to their default values.

> **Note:** This only resets application settings on the current page. Git settings are managed separately in [Git Configuration](git-settings.md).

### Resetting All Settings

1. Close PyGitMerge
2. Delete the configuration file:
   - **Linux**: `~/.config/PyGitMerge/PyGitMerge.conf`
   - **macOS**: `~/Library/Preferences/PyGitMerge.plist`
   - **Windows**: Registry or `%APPDATA%\PyGitMerge`
3. Restart PyGitMerge

## Next Steps

- Configure Git identity and aliases in [Git Configuration](git-settings.md)
- Explore the [Keyboard Shortcuts](../keyboard-shortcuts.md)
- Learn about the [Merge Editor](merge-editor.md)
- Read the [Troubleshooting](../troubleshooting/common-issues.md) tips
