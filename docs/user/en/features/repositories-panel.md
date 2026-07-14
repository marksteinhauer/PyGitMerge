# Repositories Panel

The **Repositories Panel** provides quick access to your recently opened Git repositories. It slides in from the left side of the window, allowing fast switching between projects.

## Opening the Panel

Toggle the Repositories Panel using:
- **View menu** → **Repositories**
- Keyboard shortcut: `Ctrl+Shift+R`
- Click on the collapsed strip at the left edge

## Panel States

### Collapsed
When collapsed, the panel shows as a thin vertical strip (28px) at the left edge. Click anywhere on this strip to expand.

### Expanded
When expanded, the panel shows:
- **Header** with "Repositories" title and count (shows "X/Y" when filtered)
- **Filter box** to search repositories by name
- **Sort dropdown** to organize repositories
- **List** of recently opened repositories
  - Current repository marked with 📌 icon and larger bold text
  - Repository **name** with **current branch** in blue (e.g., "RepoName (main)")
  - Full **path** (smaller text below)

## Using the Panel

### Filtering Repositories

Use the **filter box** at the top to quickly find repositories by name:
- Type any part of the repository name
- The list updates instantly as you type
- Counter shows "X/Y" (visible/total repositories)
- Click the ⊗ button to clear the filter

**Important**: The currently opened repository (marked with 📌) is always visible, even if it doesn't match the filter.

### Sorting Repositories

Use the **Sort by** dropdown to organize your repositories:

| Sort Mode | Description |
|-----------|-------------|
| **Recently Used** | Default - shows repos in order of last use |
| **Name (A-Z)** | Alphabetical by repository name |
| **Name (Z-A)** | Reverse alphabetical |
| **Path (A-Z)** | Alphabetical by full path |

**Important**: The currently opened repository always stays at position 1, regardless of sort mode. Your sort preference is saved and persists between sessions.

### Opening a Repository

- **Double-click** on a repository to open it
- Or select it and press **Enter**

The current repository is highlighted in the list.

### Context Menu

Right-click on a repository for additional options:

| Action | Description |
|--------|-------------|
| **Open Repository** | Open the selected repository |
| **Open in File Manager** | Open folder in system file explorer |
| **Copy Path** | Copy the repository path to clipboard |
| **Remove from List** | Remove from recent list (doesn't delete the repo) |

### Keyboard Navigation

| Key | Action |
|-----|--------|
| `Up/Down` | Navigate through repositories |
| `Enter` | Open selected repository |
| `Delete` | Remove from list |

## Recent Repositories

The panel remembers your last 20 opened repositories by default (configurable up to 200 in Preferences). This list is stored in your application settings and persists between sessions.

The panel shows each repository with:
- Repository name and **current branch** (e.g., "MyProject (main)")
- Full path to the repository
- Branch names are displayed in blue for easy identification

Repositories are automatically added when you:
- Open a repository via File → Open
- Clone a new repository
- Initialize a new repository

### Branch Display

The current Git branch for each repository is shown next to the repository name in parentheses:
- Example: `MyProject (main)` or `WebApp (feature/login)`
- Branch names are colored blue for visibility
- If a branch cannot be determined (e.g., detached HEAD), only the repository name is shown

**Automatic Updates:**
- When you switch branches **within PyGitMerge** (via Branch View), the branch display updates **automatically**
- No manual refresh needed for branch operations within the application

**Manual Refresh:**
- If you change branches **outside of PyGitMerge** (e.g., via command line), click the Refresh button or reopen the repository to update the displayed branch

### Automatic Path Correction

If you accidentally open a subdirectory within a Git repository, PyGitMerge automatically detects and uses the repository root. The correct path is stored in the recent list.

## Panel Persistence

The panel remembers its state (expanded/collapsed) between sessions. Your preference is saved automatically.

## Configuring Maximum Repositories

You can configure how many repositories are remembered in the panel:

1. Open **Edit → Preferences** (or press `Ctrl+,`)
2. Go to the **Appearance** tab
3. Under **Repositories Panel**, adjust **Max Recent Repositories** (5-200)
4. Click **OK** to save

The default is 20 repositories. For larger workflows with many projects, increase this to 50, 100, or more. Changes take effect after reopening repositories or clicking the Refresh button.

## Keyboard Shortcut

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+R` | Toggle Repositories panel |

## Tips

### Quick Project Switching
Keep the panel expanded while working on multiple related projects for instant switching.

### Finding Repositories Quickly
With many repositories, use the filter box to instantly find what you need. Type just a few letters of the repository name.

### Organizing Your Workflow
Use sorting to match your workflow:
- **Recently Used**: Default, best for active projects
- **Name (A-Z)**: When you know the exact name
- **Path (A-Z)**: When repositories are organized by directory structure

### Current Repository Always Visible
The 📌 icon marks your current repository and keeps it at the top. This prevents confusion when filtering or sorting.

### Clean Up Old Entries
Remove repositories you no longer work with by right-clicking → Remove from List.

### Compact Mode
Collapse the panel when you need more screen space. The thin strip remains visible for quick access.

## Next Steps

- Learn about [opening repositories](../getting-started.md)
- Explore other [features](../index.md)
