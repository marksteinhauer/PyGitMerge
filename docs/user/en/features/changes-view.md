# Changes View

The **Changes View** is your command center for staging and committing changes. It shows you exactly what has changed in your repository and lets you prepare commits.

## Overview

The Changes View has three main sections:

1. **Unstaged Changes** - Modified files not yet selected for commit
2. **Staged Changes** - Files ready to be committed
3. **Commit Message** - Where you describe your changes

## Understanding File Status

### Status Icons

| Icon | Meaning |
|------|---------|
| **M** (yellow) | Modified - File was changed |
| **M*** (gray) | Modified (timestamp only) - Only timestamp changed, content identical to HEAD |
| **M~** (purple) | Modified (line endings only) - Only line endings changed (complete CRLF↔LF conversion) |
| **A** (green) | Added - New file being tracked |
| **D** (red) | Deleted - File was removed |
| **R** (blue) | Renamed - File was renamed |
| **?** (gray) | Untracked - New file, not yet added to Git |

### Viewing Changes

Click on any file to see the **diff** - a side-by-side comparison showing:
- Lines removed (highlighted in red)
- Lines added (highlighted in green)
- Unchanged context lines

### Timestamp-Only Changes

Sometimes files appear as modified in Git even though only their timestamp changed (content is identical to HEAD). This commonly happens with:
- File sync tools (OneDrive, Dropbox, Google Drive)
- Build tools that touch files
- Git operations like checkout or merge

PyGitMerge automatically detects these files and marks them with **M*** in gray. You can:

**Filter Timestamp-Only Files:**
- Click **Hide Timestamp-Only** button to hide them from the list
- Click **View All...** to open the file list dialog, which also has the filter option
- The button text changes to show the current state

**Revert Timestamps:**
- Right-click a file marked as **M*** → **Revert Timestamp**
- Or right-click → **Revert All Timestamp-Only Changes** to bulk revert all at once
- This runs `git checkout -- <files>` to restore files to HEAD

> **Note:** Timestamp-only detection uses hash comparison and works asynchronously in the background for performance.

### Line-Ending-Only Changes

Files can also appear as modified when only the line endings changed (CRLF↔LF conversion). This commonly happens when:
- Working across Windows and Linux/macOS
- Configuring Git's `core.autocrlf` setting
- Using editors with different line ending defaults

PyGitMerge detects **complete** line ending conversions (where all lines consistently use CRLF or LF) and marks them with **M~** in purple. Partial or inconsistent line ending changes are shown as regular modifications.

**Filter Line-Ending-Only Files:**
- Click **Ignore Line Endings** button to hide them from the list
- In the Files tab, use the **Changed (ign. Line Endings)** filter option
- Combine with timestamp filter using **Changed (ign. Timestamps + Line Endings)**

> **Note:** Only files with consistent line endings (all CRLF or all LF in both versions) are marked as line-ending-only. Mixed line endings are treated as regular modifications.

## Staging Files

Staging tells Git which changes should go into the next commit.

### Stage Individual Files
- Check the box next to a file, or
- Right-click → **Stage File**

### Stage All Files
- Click **Stage All** button, or
- Use `Ctrl+A` when focus is on Unstaged Changes

### Stage Part of a File
For fine-grained control:
1. Click on the file to view its diff
2. Select specific lines or hunks
3. Right-click → **Stage Selection**

This lets you commit only some changes from a file.

## Unstaging Files

Changed your mind? Move files back to Unstaged:

- Uncheck the box next to a staged file
- Right-click → **Unstage File**
- Click **Unstage All** to unstage everything

## Context Menu Actions

Right-click on a file for more options:

| Action | Description |
|--------|-------------|
| **View File Comparison...** | Open side-by-side comparison dialog (see below) |
| **Stage/Unstage** | Move file between sections |
| **Compare with HEAD** | Show diff vs last commit |
| **Compare with Staged** | Show diff vs staged version |
| **Compare with Branch/Commit...** | Compare with any branch or commit |
| **View File Content** | See the full file (not diff) |
| **Open in Editor** | Open file in your default editor |
| **Revert Timestamp** | Restore file to HEAD (only for timestamp-only changes) |
| **Revert All Timestamp-Only Changes** | Bulk revert all files with only timestamp changes |
| **Discard Changes** | Revert to last committed version |
| **Ignore File** | Add to .gitignore (untracked files only) |

## File Comparison Dialog

For modified, added, or deleted files, select **View File Comparison...** from the context menu to open a dedicated comparison dialog.

### Side-by-Side View

For **modified** files, the dialog shows:

| Left Panel | Right Panel |
|------------|-------------|
| **HEAD** - Last committed version | **Working Directory** - Current file |
| Red header indicating "old" version | Green header indicating "new" version |

**Features:**
- **Synchronized scrolling** - Both panels scroll together
- **Diff highlighting** - Changed lines are color-coded:
  - Green background: Lines added
  - Red background: Lines removed
  - Yellow/Violet background: Lines modified
- **Syntax highlighting** - Code is highlighted based on file type
- **Theme support** - Colors adapt to Light and Dark system themes

### Single Panel View

- **Added files**: Shows the new file content with green header
- **Deleted files**: Shows the last committed version with red header

## Large Changesets

When viewing commits or diffs with many changed files (typically more than 100 files), a **File List Dialog** opens automatically instead of showing all files inline.

### File List Dialog Features

- **Sortable columns** - Click column headers to sort by name, status, or path
- **Search filter** - Quickly find files by typing in the search box
- **Insignificant change filters** - Toggle **Ignore Timestamps** or **Ignore Line Endings** to filter files with only timestamp or line ending changes (unstaged mode only)
- **File count** - Shows total number of changed files
- **Status grouping** - Files are grouped by status (Added, Modified, Deleted, Renamed)

### Navigation

- **Double-click** any file to open the comparison dialog
- **Keyboard navigation** - Use arrow keys to navigate, Enter to open
- Files show their full path for easy identification in large projects

This feature prevents the UI from becoming slow when dealing with large merges, releases, or bulk operations.

## Writing Commit Messages

Good commit messages make your history useful.

### Structure

```
Short summary (50 chars or less)

Longer description if needed. Explain what and why,
not how (the code shows how). Wrap at 72 characters.
```

### Tips

- Use present tense: "Add feature" not "Added feature"
- Be specific: "Fix login button crash on iOS" not "Fix bug"
- Explain why if not obvious from the changes

## Making a Commit

1. **Stage your files** - Check the boxes
2. **Write your message** - In the commit message box
3. **Click Commit** - Or press `Ctrl+Enter`

Your changes are now saved in Git history!

## Discarding Changes

> **Warning:** Discarding changes cannot be undone!

To throw away changes and restore the last committed version:

1. Right-click the file
2. Select **Discard Changes**
3. Confirm the action

This permanently deletes your modifications to that file.

## Working with Untracked Files

New files Git doesn't know about show as "Untracked."

To start tracking:
1. Stage the file (check its box)
2. Commit

To ignore (never track):
1. Right-click → **Add to .gitignore**
2. Choose the ignore pattern

## Refreshing the View

The Changes View updates automatically when:
- You make changes in your editor
- You switch branches
- External programs modify files

To manually refresh: **View → Refresh** or `F5`

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Commit staged changes |
| `Ctrl+A` | Stage all files |
| `F5` | Refresh view |

## Tips

### Review Before Committing
Always check the diff before committing. Make sure you're not including debug code, passwords, or unintended changes.

### Commit Related Changes Together
Each commit should be a logical unit. Don't mix unrelated changes.

### Don't Commit Broken Code
Make sure your code at least compiles/runs before committing.

## Next Steps

- Learn about [commits](../concepts/commits.md) in detail
- Explore [keyboard shortcuts](../keyboard-shortcuts.md)
- Use [stash](stash.md) to save work temporarily
