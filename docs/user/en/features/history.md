# History View

The **History View** shows the complete commit history of your repository. Browse past changes, understand who did what, and navigate through your project's evolution.

## Opening History View

Click the **History** tab in the main panel to view commit history.

## Understanding the History

### Commit List

Each row represents a commit showing:

| Column | Description |
|--------|-------------|
| **Graph** | Visual representation of branch history |
| **Message** | Commit summary (first line) |
| **Author** | Who made the commit |
| **Date** | When the commit was made |
| **Hash** | Unique commit identifier (abbreviated) |

### The Commit Graph

The graph on the left visualizes how commits relate:
- **Lines** connect parent and child commits
- **Branch points** show where branches diverged
- **Merge points** show where branches rejoined
- **Different colors** represent different branches

### Git Graph Dialog (Full View)

For a more detailed graph visualization, click the **Show Graph** button in the toolbar to open the Git Graph Dialog.

The **[Git Graph Dialog](graph-dialog.md)** is a powerful, full-featured visualization tool with:

#### Core Features
- **Interactive WebView** - Canvas-based graph with smooth pan and zoom (Ctrl+Wheel)
- **Double-Click** - Open Commit Details Dialog for any commit
- **Right-Click Context Menu** - Access 10+ Git operations (Cherry-Pick, Revert, Create Branch, Reset, etc.)
- **GitFlow Icons** - Visual indicators for branch types (⭐ main, 🔧 develop, ✨ feature, 🔥 hotfix, 🚀 release, 🐛 bugfix)
- **Story View** - Groups related commits by feature branches

#### Advanced Filtering
- **Search** - Live filtering by commit message and author (`/` or `Ctrl+F` to focus)
- **Branch Type Filter** - Show only specific branch types (Main, Develop, Feature, etc.)
- **Merges Only** - Display only merge commits
- **Date Range** - Filter commits by time period
- **Clear Filters** - Reset all filters with one click

#### Export & Sharing
- **Export as PNG** (`Ctrl+E`) - Save entire graph as image file
- **Copy to Clipboard** (`Ctrl+Shift+C`) - Quick sharing in chat/documents
- **Respects Filters** - Exported images show your filtered view

#### Performance
- **Virtualized Rendering** - Smooth performance with 1000+ commits
- **40-50x faster** than previous versions

**See [Git Graph Dialog Documentation](graph-dialog.md) for complete details, keyboard shortcuts, and usage examples.**

This is especially useful for:
- Understanding complex branch structures and GitFlow patterns
- Visualizing merge history and integration points
- Filtering to specific time periods or branch types
- Exporting graphs for documentation and team discussions
- Navigating repositories with many parallel branches

## Viewing Commit Details

Click on any commit to see its details:

### Commit Information
- Full commit message
- Author name and email
- Exact date and time
- Full commit hash
- Parent commit(s)

### Changed Files
List of files modified in this commit:
- Green (A) - Added files
- Red (D) - Deleted files
- Orange (M) - Modified files
- Purple (R) - Renamed files

Double-click a file or right-click → **View File** to open the File Viewer dialog.

## File Viewer Dialog

When you double-click a changed file or select **View File** from the context menu, a dialog opens showing the file content at that specific commit.

### For Added Files
Shows a single panel with the new file content, highlighted in green.

### For Deleted Files
Shows a single panel with the last version of the file before deletion, highlighted in red.

### For Modified/Renamed Files
Shows a **side-by-side comparison**:

| Left Panel | Right Panel |
|------------|-------------|
| **Before** - File content from parent commit | **After** - File content at this commit |
| Red header indicating "old" version | Green header indicating "new" version |

**Features:**
- **Synchronized scrolling** - Both panels scroll together for easy comparison
- **Diff highlighting** - Changed lines are color-coded:
  - Green background: Lines added in new version
  - Red background: Lines removed from old version
  - Yellow/Violet background: Lines that were modified
- **Syntax highlighting** - Code is highlighted based on file type
- **Theme support** - Colors adapt to Light and Dark system themes

## Filtering History

### By Branch
Select which branch's history to show:
- Current branch only
- All branches
- Specific branch

### By Author
Filter to show commits by a specific author.

### By Date Range
Show commits from a specific time period.

### By Search
Search commit messages for keywords.

## Common Actions

### Copy Commit Hash
Right-click a commit → **Copy Hash**

Useful when you need to reference a specific commit.

### View File at Commit
Double-click a file or right-click → **View File**

Opens the File Viewer dialog showing:
- **Added files**: Single panel with file content
- **Deleted files**: Single panel with last version before deletion
- **Modified files**: Side-by-side comparison with diff highlighting and synchronized scrolling

### Compare Commits

Compare the changes between any two commits:

1. **Select first commit** by clicking on it
2. **Ctrl+Click second commit** to add it to selection
3. **Right-click** → **Compare**

The **Commit Compare Dialog** opens showing:

| Information | Description |
|-------------|-------------|
| **Commits** | Both commit SHAs and messages |
| **Stats** | Files changed, insertions, deletions |
| **File List** | All files that differ between commits |

**File Status Icons:**
- Added files
- Deleted files
- Modified files
- Renamed files

**Double-click a file** to open a side-by-side comparison showing the file content at both commits.

## Cherry-Pick

Apply a specific commit's changes to your current branch:

1. Find the commit you want
2. Right-click → **Cherry-Pick**
3. The changes are applied to your branch

Use this when you need a specific fix from another branch without merging everything.

### Cherry-Pick Conflicts
If the changes conflict with your current code, resolve them in the Merge Editor.

## Revert

Undo a commit by creating a new commit that reverses its changes:

1. Find the commit to undo
2. Right-click → **Revert**
3. Confirm the operation
4. A new "Revert" commit is created that undoes those changes

The revert commit message follows the standard format:
```
Revert "Original commit message"

This reverts commit abc1234...
```

### Revert Conflicts

If the revert conflicts with current code (other changes have been made to the same lines):
- Conflicted files appear in the Changes tab
- Resolve conflicts manually or with the Merge Editor
- Commit the resolution

### When to Use Revert

This is **safe for shared branches** because it adds history rather than rewriting it. Use revert when:
- The commit has already been pushed
- Others may have based work on it
- You want a clear record of the undo

## Checkout

View your project as it was at any commit:

1. Find the commit
2. Right-click → **Checkout**
3. Files update to match that commit

> **Note:** This puts you in "detached HEAD" state. Create a branch if you want to make changes.

## Navigating Large Histories

### Lazy Loading
History loads incrementally. Scroll down to load more commits.

### Go to Commit
If you know a commit hash:
1. Use the search/filter
2. Paste the hash
3. Jump directly to that commit

### Recent First
History shows newest commits at the top by default.

## Understanding Merge Commits

Merge commits have two (or more) parents, shown in the graph as lines joining together.

When viewing a merge commit:
- The message often says "Merge branch 'feature' into main"
- Changed files show the sum of all merged changes
- The graph shows the branches joining

## Keyboard Navigation

| Key | Action |
|-----|--------|
| `↑` / `↓` | Select previous/next commit |
| `Enter` | View commit details |
| `C` | Cherry-pick selected commit |

## Tips

### Read Commit Messages
Good commit messages tell a story. Read them to understand why changes were made.

### Follow the Graph
The graph helps you understand parallel work and merges. Follow lines to see how branches evolved.

### Check the Date
Dates help provide context - was this fix made before or after the bug report?

### Look at Author
Understanding who made changes helps when you have questions about the code.

## Troubleshooting

### History is Empty
- Make sure you have commits in the repository
- Check if you're filtering to a branch with no commits

### Missing Commits
- Commits might be on a different branch
- Try showing "All Branches"
- The commits might not be fetched from remote yet

### Slow Loading
For repositories with very long histories:
- Limit to current branch
- Use date filters
- Be patient during initial load

## Next Steps

- Learn about [commits](../concepts/commits.md) in detail
- Explore [branches](../concepts/branches.md) and the commit graph
- Use [cherry-pick](../concepts/merging.md) for selective changes
