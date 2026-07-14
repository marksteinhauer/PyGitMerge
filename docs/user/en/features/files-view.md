# Files View

The **Files View** lets you browse and edit all files in your repository. It provides a complete file browser with an integrated editor.

## Overview

The Files View has two main sections:

1. **File Tree** (left) - Hierarchical view of all repository files
2. **File Content** (right) - View and edit file contents

## File Search {#file-search}

The search bar at the top of the Files View lets you quickly find files by name or content.

### Simple Text Search

Type any text to find files containing that text in their name:

| Search | Matches |
|--------|---------|
| `app` | Files with "app" in the name (app.js, app.css, myapp.py) |
| `test` | Files with "test" in the name (test.py, test_utils.py) |
| `config` | Files with "config" in the name (config.json, myconfig.yaml) |

The search is case-insensitive and matches anywhere in the filename.

### Using Glob Patterns

For more precise matching, use glob patterns with special characters (`*`, `?`, `[`, `{`):

| Pattern | Matches |
|---------|---------|
| `*.py` | All Python files |
| `*test*.py` | Python files with "test" in the name |
| `config.*` | Files named "config" with any extension |
| `src/**/*.json` | JSON files in src/ and all subdirectories |
| `*.{js,ts}` | JavaScript and TypeScript files |

### Search Modes

Use the **Mode** dropdown to switch between:

- **Filename** (default) - Search by file name using glob patterns
- **Content** - Search for text inside files

### Content Search

When using **Content** mode, the search looks inside files for the text you type:

| Search | Finds |
|--------|-------|
| `TODO` | Files containing "TODO" |
| `class Foo` | Files containing "class Foo" |
| `_BW_` | Files containing "_BW_" |

**Features:**
- **Progress indicator** - Shows how many files have been searched
- **Cancel button** - Stop a long-running search
- **Regex toggle** - Search using regular expressions (e.g., `TODO|FIXME`)
- **Case sensitive toggle** - Match exact case (disabled by default)
- **Binary file detection** - Automatically skips images, executables, etc.
- **Large file limit** - Files over 1 MB are skipped for performance
- **Search history** - Click the ▼ button to see your recent searches (last 10)
- **Match preview** - When you select a file, matches are highlighted and a navigation bar appears
- **Match navigation** - Use the ◀/▶ buttons or F3/Shift+F3 to jump between matches
- **Advanced search** - Click the ⚙ button for combined filename + content search with filters

### Advanced Search

Click the **⚙** button next to the search field to open the Advanced Search dialog. Features:

- **Combined search** - Filter by filename AND content simultaneously
- **Include/Exclude patterns** - e.g., include `*.py` but exclude `*test*`
- **Date filters** - Find files modified after/before a specific date
- **Configurable file size limit** - Adjust the maximum file size to search (1-100 MB)

### Tips

- The search updates as you type (with a small delay for performance)
- Clear the search box to show all files again
- Combine with the **Show:** filter for more precise results
- Pattern matching is case-insensitive for filenames
- Content search runs in the background, so the UI stays responsive

### Examples

**Finding test files (Filename mode):**
1. Type `*test*.py` in the search box
2. Only Python files with "test" in the name are shown

**Finding configuration files (Filename mode):**
1. Type `*.{json,yaml,yml,toml}` in the search box
2. All configuration files are displayed

**Finding files containing TODO (Content mode):**
1. Switch to **Content** mode
2. Type `TODO` in the search box
3. Files containing "TODO" are shown (with progress indicator)

**Finding files in a specific folder (Filename mode):**
1. Type `docs/**/*.md` in the search box
2. Only Markdown files in the docs/ folder are shown

---

## File Tree

### Navigation

The file tree shows your repository's folder structure:
- Click a **folder** to expand/collapse it
- Click a **file** to view its content
- Double-click a file to open it

### File Status Indicators

Files with changes show status markers:

| Marker | Meaning |
|--------|---------|
| **[M]** (orange) | Modified |
| **[M*]** (gray) | Modified (timestamp only) - Content identical to HEAD |
| **[A]** (green) | Added |
| **[D]** (red) | Deleted |
| **[U]** (blue) | Untracked |
| **[R]** (purple) | Renamed |

### Filter Options

Use the **Show:** dropdown to filter which files are displayed:

| Filter | Description |
|--------|-------------|
| **All Files** | Show all files in the repository |
| **Changed Only** | Show only modified, added, deleted, or untracked files |
| **Changed (Hide Timestamp-Only)** | Show changed files, excluding those with only timestamp changes |
| **Conflicts Only** | Show only files with merge conflicts |

The timestamp-only filter is useful when working with file sync tools (OneDrive, Dropbox) that change timestamps without modifying content.

### Context Menu

Right-click on files or folders for additional options:

**On a changed file (with [M], [A], [D], [R] status):**
- **View File Comparison...** - Open side-by-side comparison dialog
- **Compare with HEAD** - See changes since last commit
- **Compare with Branch/Commit...** - Compare with any version
- **Create File in this Folder...** - Add a new file

**On an unchanged file:**
- **Compare with HEAD** - Compare with last commit
- **Compare with Branch/Commit...** - Compare with any version
- **Create File in this Folder...** - Add a new file

**On a folder:**
- **Create File...** - Create a new file in this folder

**On empty space:**
- **Create File...** - Create a new file in the repository root

## File Comparison Dialog

For changed files, select **View File Comparison...** to open a dedicated comparison dialog showing HEAD vs your working directory changes.

### For Modified Files
Shows a **side-by-side comparison**:

| Left Panel | Right Panel |
|------------|-------------|
| **HEAD** - Last committed version | **Working Directory** - Current file |

**Features:**
- **Synchronized scrolling** - Both panels scroll together
- **Diff highlighting** - Color-coded line changes (green=added, red=removed, yellow=modified)
- **Syntax highlighting** - Based on file type
- **Theme support** - Adapts to Light and Dark system themes

### For Added/Deleted Files
Shows a single panel with the file content.

## File Editor

When you select a file, its content is shown in the editor on the right.

### Editor Toolbar

The toolbar provides quick access to common actions:

| Button | Shortcut | Description |
|--------|----------|-------------|
| **Undo** | `Ctrl+Z` | Undo the last edit |
| **Redo** | `Ctrl+Y` | Redo an undone edit |
| **Save** | `Ctrl+S` | Save changes to file |
| **Discard** | - | Discard all unsaved changes |

### Syntax Highlighting

The editor automatically applies syntax highlighting for common file types:

- Python (`.py`)
- JavaScript/TypeScript (`.js`, `.ts`, `.jsx`, `.tsx`)
- HTML/CSS (`.html`, `.css`, `.scss`)
- JSON/YAML (`.json`, `.yml`, `.yaml`)
- Markdown (`.md`)
- Shell scripts (`.sh`, `.bash`)
- SQL (`.sql`)
- C/C++ (`.c`, `.cpp`, `.h`)
- Java (`.java`)

### Editing Files

1. **Select a file** in the tree to view it
2. **Make changes** directly in the editor
3. **Save** with `Ctrl+S` or click the Save button

When you have unsaved changes:
- The tab title shows an asterisk: **Inhalt ***
- The Save and Discard buttons become active

### Discarding Changes

If you want to undo all your edits and restore the original file:

1. Click **Discard** in the toolbar
2. Confirm when prompted
3. The file reloads from disk

> **Note:** Discard reverts to the last *saved* version on disk, not the last Git commit.

## Creating New Files

You can create new files directly from the Files View:

1. **Right-click** in the file tree
2. Select **Create File...** (or **Create File in this Folder...**)
3. Enter the filename
4. The file is created and opened in the editor

The new file will appear as "Untracked" until you stage and commit it.

## Tabs

The content area has two tabs:

### Inhalt (Content)
Shows the current file content with the editor toolbar.

### Diff
Shows the changes compared to the last committed version (only available for modified files).

## Conflict Detection

If a file contains Git conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`), a warning banner appears:

> **This file contains unresolved conflict markers!**

Click **Konflikt lösen...** to open the Merge Editor and resolve the conflicts properly.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+F` | Focus search field |
| `Escape` | Clear search / unfocus |
| `Ctrl+S` | Save current file |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |

## Tips

### Use for Quick Edits
The integrated editor is perfect for quick fixes. For larger changes, use your preferred external editor.

### Watch for Unsaved Changes
The asterisk (*) in the tab title reminds you to save before switching files.

### Create Configuration Files
Use "Create File" to quickly add `.gitignore`, `README.md`, or other configuration files.

## Next Steps

- Learn about [changes view](changes-view.md) for staging files
- Explore [keyboard shortcuts](../keyboard-shortcuts.md)
