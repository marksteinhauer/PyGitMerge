# Git Graph Dialog

The **Git Graph Dialog** provides an interactive, full-featured visualization of your repository's commit history. It offers advanced filtering, export capabilities, and detailed commit inspection beyond what the standard History View provides.

## Opening the Graph Dialog

1. Switch to the **History** tab in the main window
2. Click the **Show Graph** button in the toolbar

A new dialog window opens with an interactive graph visualization.

## Overview

The Graph Dialog presents your Git history as an interactive canvas where:

- **Commit nodes** show each commit with its message and metadata
- **Graph lines** connect commits to their parents, visualizing branch structure
- **GitFlow icons** identify branch types at a glance (main, develop, feature, hotfix, release, bugfix)
- **Colors** distinguish different branches and merge patterns
- **Story groups** organize related commits from feature branches

## Interactive Navigation

### Pan and Zoom

Navigate through large commit histories easily:

| Action | Method |
|--------|--------|
| **Pan** | Middle-click drag or click-and-drag the canvas |
| **Zoom In** | `Ctrl` + Mouse wheel up |
| **Zoom Out** | `Ctrl` + Mouse wheel down |
| **Reset View** | Click the "Reset Zoom" button in the toolbar |

### View Modes

Switch between different visualization modes:

- **Standard View** - Traditional Git graph with all commits
- **Story View** - Groups commits by feature branches for better organization

Use the view mode toggle in the toolbar to switch.

## Commit Information

### Viewing Commit Details

**Double-click** any commit to open the **Commit Details Dialog** showing:

- Full commit message
- Author name and email
- Commit date and time
- Full and abbreviated SHA hash
- Parent commit(s)
- List of changed files with status (Added, Modified, Deleted, Renamed)

From the Commit Details Dialog, you can:
- **View File** - See file content at this commit
- **Compare File** - View side-by-side diff for modified files

### Context Menu Actions

**Right-click** any commit to access these Git operations:

| Action | Description | Status |
|--------|-------------|--------|
| **View Details** | Open Commit Details Dialog | ✅ Available |
| **Create Branch** | Create a new branch starting from this commit | ✅ Available |
| **Create Tag** | Tag this commit with a version label | ✅ Available |
| **Cherry-Pick** | Apply this commit's changes to your current branch | ✅ Available |
| **Revert** | Create a new commit that undoes these changes | ✅ Available |
| **Checkout** | Switch your working directory to this commit (detached HEAD) | ✅ Available |
| **Copy SHA** | Copy the commit hash to clipboard | ✅ Available |
| **Reset to Here** | Move the current branch to this commit (soft/mixed/hard) | 🔮 Planned |
| **Push up to...** | Push this commit and all earlier ones to remote | 🔮 Planned |
| **Compare with Working Tree** | See how this commit differs from your current files | 🔮 Planned |

**Note**: Features marked as "🔮 Planned" are documented for future implementation.

## GitFlow Branch Visualization

The graph automatically detects and labels GitFlow branches with icons:

| Icon | Branch Type | Patterns |
|------|-------------|----------|
| ⭐ | **Main** | `main`, `master` |
| 🔧 | **Develop** | `develop`, `dev` |
| ✨ | **Feature** | `feature/*` |
| 🔥 | **Hotfix** | `hotfix/*` |
| 🚀 | **Release** | `release/*` |
| 🐛 | **Bugfix** | `bugfix/*`, `fix/*` |

These icons appear next to branch names and help you quickly understand your repository's workflow structure.

### Remote Branch Indicators

Branches that exist on remote repositories show additional indicators to help you track synchronization status.

## Filtering the Graph

The filter toolbar at the top provides powerful ways to focus on specific commits.

### Search Filter

Search through commit messages and authors:

1. Type in the **search box** at the top
2. Results update as you type (live filtering)
3. Matches are highlighted in the commit message and author fields

**Keyboard Shortcuts:**
- `/` - Focus search input
- `Ctrl+F` - Focus search input (standard Find shortcut)

### Branch Type Filter

Show only commits from specific branch types:

1. Click the **Branch Type** dropdown
2. Select a type: All, Main, Develop, Feature, Hotfix, Release, Bugfix, Other
3. Only commits from matching branches are shown

This is especially useful for:
- Reviewing only feature work
- Tracking hotfixes
- Understanding main branch progression

### Merges Only

Show only merge commits:

1. Check the **"Show only merges"** checkbox
2. The graph displays only commits with multiple parents

Use this to:
- See when branches were integrated
- Understand merge patterns
- Track feature completion milestones

### Date Range Filter

Filter commits by date:

1. Click the **From Date** field and select a start date (or leave as "Any")
2. Click the **To Date** field and select an end date (or leave as "Any")
3. Only commits within the range are shown

Perfect for:
- Reviewing a specific sprint or release period
- Analyzing recent changes
- Historical audits

### Clear All Filters

Click the **Clear Filters** button to reset all filters to their defaults and show all commits again.

### Filter Behavior

- All filters work together (AND logic)
- Filtered commits are **compacted** - no large gaps appear in the graph
- Canvas height adjusts automatically when filters change
- Filters persist until you clear them or close the dialog

## Exporting the Graph

The Export menu (next to the filter toolbar) provides several ways to share the graph visualization.

### Export as PNG

Save the entire graph as a PNG image file:

1. Click **Export** → **Export as PNG...**
2. Choose a file location and name
3. The complete canvas is saved (not just the visible portion)

**Keyboard Shortcut:** `Ctrl+E`

The exported PNG includes:
- All visible commits (respects current filters)
- Full graph lines and branch structure
- Commit messages and metadata
- GitFlow icons
- Current zoom level

### Copy to Clipboard

Copy the graph image directly to your clipboard:

1. Click **Export** → **Copy to Clipboard**
2. The graph is copied as an image
3. Paste into any application (Slack, email, documents, image editors)

**Keyboard Shortcut:** `Ctrl+Shift+C`

Perfect for:
- Quick sharing in team chats
- Including in documentation
- Adding to presentations

### SVG Export

**Note:** SVG export is not yet implemented. Selecting this option shows an informative message about the feature's status.

SVG export is planned for a future release and would provide:
- Scalable vector graphics
- Text-searchable commit messages
- Smaller file sizes for large graphs

## Performance

The Graph Dialog is optimized for large repositories:

- **Virtualized rendering** - Only visible commits are drawn
- **Smooth scrolling** - 40-50x performance improvement over previous versions
- **Efficient filtering** - Instant updates when filters change
- **Smart canvas sizing** - Memory-efficient even with thousands of commits

Tested with repositories containing 1000+ commits with excellent performance.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `/` | Focus search input |
| `Ctrl+F` | Focus search input (alternative) |
| `Ctrl+E` | Export graph as PNG |
| `Ctrl+Shift+C` | Copy graph to clipboard |
| `Ctrl` + Mouse Wheel | Zoom in/out |
| `Escape` | Close dialog |

**Note:** Pressing `Enter` in the search box does **not** close the dialog (by design).

## Theme Support

The Graph Dialog respects your PyGitMerge theme setting:

- **Light Theme** - Clean, bright interface
- **Dark Theme** - Easy on the eyes for night work
- **Midnight Theme** - Deep dark blue tones
- **Warm Light Theme** - Soft, warm colors

The filter toolbar, graph colors, and all UI elements adapt automatically.

## Tips and Best Practices

### Understanding Complex Histories

- Use **Story View** to group related feature work
- Enable **"Show only merges"** to see integration points
- Filter by **date range** to focus on a specific period
- Search for **author names** to track individual contributions

### Working with Large Repositories

- Use filters to reduce visual complexity
- Export filtered views for documentation
- Zoom out to see overall structure, zoom in for details
- Use branch type filters to isolate specific workflows

### Collaborative Workflows

- Export graphs to document merge strategies
- Copy to clipboard for quick team discussions
- Use context menu to create branches from specific commits
- Cherry-pick commits across branches visually

### Documentation and Reporting

1. Apply filters to show relevant commits
2. Adjust zoom to fit the important portion
3. Export as PNG or copy to clipboard
4. Include in reports, wikis, or presentations

### Troubleshooting Merge Issues

1. Use **"Show only merges"** filter
2. Right-click problematic merge → **View Details**
3. Review changed files and conflicts
4. *(Planned: Compare with Working Tree to understand impact)*

## Common Workflows

### Review Recent Feature Work

1. Open Graph Dialog
2. Set **Branch Type** to "Feature"
3. Set **From Date** to sprint start date
4. Review all feature commits in isolation

### Document a Release

1. Filter to the release time period
2. Enable **"Show only merges"** to see integrated features
3. Export as PNG
4. Include in release notes

### Investigate a Bug

1. Search for keywords from the bug report
2. Identify the commit that introduced the issue
3. Right-click → **Cherry-Pick** to apply fix to other branches
4. Or **Revert** to undo the problematic commit

### Understand Branch Structure

1. Switch to **Story View**
2. See how feature branches relate to develop/main
3. Identify merge patterns
4. Plan future branch strategy

## Integration with History View

The Graph Dialog complements the standard History View:

- **History View** - Quick browsing, inline graph, integrated with main window
- **Graph Dialog** - Full-featured, exportable, advanced filtering, dedicated window

Use whichever fits your current task:
- Quick checks → History View
- Deep analysis → Graph Dialog
- Sharing/Documentation → Graph Dialog with Export

## Next Steps

- Explore [History View](history.md) for inline commit browsing
- Learn about [branches](../concepts/branches.md) and Git workflows
- Use [Merge Editor](merge-editor.md) when conflicts arise
- Read about [GitFlow](../best-practices/workflows/gitflow.md) to understand branch patterns

---

The Graph Dialog turns your Git history into a powerful visual tool for understanding, documenting, and managing your repository's evolution.
