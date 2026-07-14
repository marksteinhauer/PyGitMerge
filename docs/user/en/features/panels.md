# Collapsible Panels

PyGitMerge uses **collapsible panels** to maximize workspace while keeping essential tools accessible. Panels automatically collapse to a thin strip when resized, preventing accidental loss and providing a clear way to restore them.

## Overview

Two main panels can be collapsed:

1. **Branches Panel** (left side) - Shows branches and tags
2. **Changed Files Panel** (right side, History tab only) - Shows files modified in selected commit

## How Panels Work

### Automatic Collapse

When you drag a splitter handle to resize a panel:

- **Below 100px width**: Panel automatically collapses to a **28px vertical strip**
- **Strip shows**: Icon (🌳 for Branches, 📄 for Changed Files) and vertical text label
- **Visual feedback**: Collapsed strip is always visible and clickable

### Expanding Panels

Restore a collapsed panel by:

1. **Click on the collapsed strip** - Expands to default width (250px)
2. **Use View menu** - Select "Branches Panel" or "Changed Files Panel"
3. **Use keyboard shortcuts**:
   - `Ctrl+Shift+B` - Toggle Branches panel
   - `Ctrl+E` - Toggle Changed Files panel (History tab only)
4. **Drag the splitter** - Manually expand by dragging past 100px

### Menu Integration

The **View** menu shows panel visibility:

```
View
  ...
  ✓ Branches Panel         Ctrl+Shift+B
  ✓ Changed Files Panel    Ctrl+E
```

- **Checkmark** (✓) indicates panel is expanded
- **No checkmark** indicates panel is collapsed
- Checkmarks update automatically when panels collapse/expand

## Branches Panel

### Location
Left side of the main window (visible in all tabs)

### Contains
- Branch list with current branch indicator
- Tags section
- Branch operations (checkout, create, merge, etc.)

### Keyboard Shortcut
`Ctrl+Shift+B` - Toggle visibility

### When to Collapse
- When viewing commit details and need more horizontal space
- When focusing on file changes or merge conflicts
- When working with wide diffs

### When to Expand
- When switching branches
- When creating or managing branches/tags
- When comparing branches

## Changed Files Panel

### Location
Right side of the History tab (only visible in History view)

### Contains
- List of files changed in the selected commit
- File status indicators (added, modified, deleted)
- Quick actions (view, compare, open in editor)

### Keyboard Shortcut
`Ctrl+E` - Toggle visibility

### When to Collapse
- When viewing commit messages and graph
- When focusing on commit metadata
- When working with narrow screens

### When to Expand
- When reviewing commit changes
- When comparing files across commits
- When investigating specific file modifications

## Panel State Persistence

Panel states (expanded/collapsed) are **not** persisted between sessions. All panels start expanded when you:
- Open a repository
- Start PyGitMerge
- Switch repositories

This ensures a consistent starting point and prevents confusion from hidden panels.

## Tips & Best Practices

### Visual Indicators
Collapsed panels show **clear visual cues**:
- Thin vertical strip (28px wide)
- Large icon at top (🌳 or 📄)
- Vertical text label
- Hover cursor changes to pointer (clickable)

### Workspace Management
- **Branches Panel**: Collapse when you don't need to switch branches frequently
- **Changed Files Panel**: Keep expanded when reviewing commit history
- **Keyboard shortcuts**: Fastest way to toggle panels during workflow

### Screen Space Optimization
For narrow screens or side-by-side windows:
1. Collapse Branches panel with `Ctrl+Shift+B`
2. Collapse Changed Files panel with `Ctrl+E`
3. Use keyboard shortcuts to toggle when needed
4. Panels restore to reasonable default widths

### Preventing Accidental Collapse
Panels collapse automatically only when dragged below 100px. This threshold:
- Prevents accidental collapse during normal resizing
- Provides intentional collapse when desired
- Ensures panels don't disappear unexpectedly

### Finding Collapsed Panels
If a panel seems missing:
1. Look for the **28px vertical strip** on the left (Branches) or right (Changed Files)
2. Check **View menu** checkmarks to see which panels are collapsed
3. Use **keyboard shortcuts** to quickly restore panels
4. Click the **collapsed strip** directly

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+B` | Toggle Branches panel |
| `Ctrl+E` | Toggle Changed Files panel (History tab only) |

## Troubleshooting

### Panel Won't Expand
- Ensure you're in the correct tab (Changed Files only works in History tab)
- Try using the View menu instead of keyboard shortcut
- Check that repository is open (panels disabled without repo)

### Panel Keeps Collapsing
- Don't drag splitter below 100px width
- Use keyboard shortcuts for toggling instead
- Set wider initial panel sizes by dragging before collapsing

### Can't Find Collapsed Panel Strip
- Look at edges of main window (left for Branches, right for Changed Files in History)
- The strip is thin (28px) but always visible when collapsed
- Check View menu to verify panel state

## See Also

- [History View](history.md) - Working with commit history
- [Branches](branches.md) - Managing branches and tags
- [Keyboard Shortcuts](../keyboard-shortcuts.md) - All keyboard shortcuts
- [Settings](settings.md) - Customizing PyGitMerge
