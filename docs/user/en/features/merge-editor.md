# Merge Editor

The **Merge Editor** is PyGitMerge's visual tool for resolving merge conflicts. It provides a clear view of conflicting changes and makes resolution intuitive.

## Opening the Merge Editor

The Merge Editor opens automatically when:
- A merge produces conflicts
- You right-click a conflicted file and select **Resolve Conflict**

## The Three-Panel Layout

### Left Panel: Current (Ours)
Your current branch's version of the file. This is what you had before the merge.

### Center Panel: Result
The merged result you're building. This is what will be saved when you're done.

### Right Panel: Incoming (Theirs)
The other branch's version. This is what you're trying to merge in.

## The Four-Panel Layout (Base View)

Click **Show Base** in the toolbar to add a fourth panel showing the common ancestor - the version both branches started from. This helps understand what each branch changed.

## Navigating Changes

The Merge Editor provides navigation through all differences, not just conflicts.

### Visual Indicators
Changes are highlighted with colored backgrounds:
- **Yellow** - Modified lines (changed in one branch)
- **Green** - Added lines (new content)
- **Red** - Deleted lines (removed content)
- **Conflict markers** - Sections where both branches changed the same lines

### Navigation Controls

| Control | Action |
|---------|--------|
| **< Prev** button | Jump to previous change |
| **Next >** button | Jump to next change |
| `Ctrl+[` | Previous change |
| `Ctrl+]` | Next change |
| `F7` | Previous change (alternative) |
| `F8` | Next change (alternative) |
| `Tab` | Focus next panel (Left → Middle → Right) |
| `Shift+Tab` | Focus previous panel |

The status bar shows: "Change 2 of 5" - this includes all diff blocks, not just conflicts

## Resolving Changes

For each change or conflict, you have several options:

### Accept Left (Alt+Left or Alt+1)
Use the incoming (left panel) version for this change.

Use when: The incoming changes are what you want to keep.

### Accept Right (Alt+Right or Alt+2)
Use the current (right panel) version for this change.

Use when: Your current version is correct and should be preserved.

### Accept Both (Alt+B)
Include both versions, one after the other.

Use when: Both changes should be kept (e.g., both added different imports).

### Manual Edit
Type directly in the Result panel to create a custom resolution.

Use when: You need to combine parts of both, or write something new.

### Apply All Options
Use the **Apply All ▼** dropdown for bulk operations:
- **Use All Left (Incoming)** - Replace entire result with incoming version
- **Use All Right (Current)** - Replace entire result with current version
- **Use Left for All Conflicts** - Resolve all conflicts using incoming
- **Use Right for All Conflicts** - Resolve all conflicts using current

## The Result Panel

The center panel shows your merged result. You can:

- **Type directly** - Make any changes you need
- **Use resolution buttons** - Apply changes from left or right
- **Copy/paste** - Bring in code from any panel

The result is what will be saved to the file.

## Smart Suggestions

PyGitMerge analyzes conflicts and may offer automatic resolutions:

| Pattern | Suggestion |
|---------|------------|
| **Identical** | Both sides same → Take either |
| **Whitespace** | Only formatting differs → Pick one |
| **Imports** | Both added imports → Merge and sort |

Look for the suggestion banner at the top of the editor.

## Multi-File Mode

When multiple files have conflicts, the Merge Editor can handle them all:

### File Sidebar
A sidebar on the left shows all conflicted files:
- ○ Unresolved files
- ✓ Resolved files

### Navigating Files
- Click a file in the sidebar to work on it
- Use `Ctrl+PageUp/PageDown` for previous/next file
- Progress indicator shows "3 of 7 resolved"

### Completing the Merge
When all files are resolved, click **Complete Merge** to finish.

## Diff Algorithm Selection

The Merge Editor supports three diff algorithms. Choose the one that works best for your code:

| Algorithm | Best For | Description |
|-----------|----------|-------------|
| **Myers** (Default) | Most files | Fast, optimal edit distance. Standard Git default. |
| **Patience** | Code with moved blocks | Better at detecting moved code sections. Useful when functions were reorganized. |
| **Histogram** | Files with repeated patterns | Good for files with many similar lines (config files, data). |

Select the algorithm from the **Algorithm** dropdown in the toolbar. The diff will recalculate immediately.

## Word-Level Diff

Toggle **Word Diff** in the toolbar to see character-level changes within modified lines:
- Without Word Diff: Entire lines highlighted
- With Word Diff: Individual changed words/characters highlighted

This is especially useful for:
- Long lines with small changes
- String modifications
- Configuration value changes

## Context Menu Options

Right-click on any diff block in the Result panel for additional options:

| Option | Action |
|--------|--------|
| **Use Left Block** | Replace this block with content from the left (incoming) panel |
| **Use Right Block** | Replace this block with content from the right (current) panel |
| **Delete Block** | Remove this block entirely from the result |
| **Use Both (Left First)** | Insert both versions, left content first |
| **Use Both (Right First)** | Insert both versions, right content first |

These options work on any highlighted diff block, not just conflicts.

## Word-Level Merge

For lines with structured data (CSV, XML attributes, path lists), PyGitMerge offers a unique **Word-Level Merge** feature:

Right-click on any line and select **"Open Word-Level Merge..."** (or press `Ctrl+Shift+W`) to:

1. **Split the line** by a delimiter (comma, semicolon, slash, etc.)
2. **Merge each "word" separately** using the familiar 3-panel editor
3. **Save** and the words are joined back into a single line

This makes it easy to see exactly which items were added, removed, or changed in long structured lines.

**Example Use Cases**:
- XML process lists: `/Svc/A.proc,/Svc/B.proc,/Svc/C.proc`
- PATH variables: `/usr/bin:/usr/local/bin:/opt/bin`
- CSV data: `name,email,phone,address,city`
- Import statements: `from x import A, B, C, D`

→ **[Learn more about Word-Level Merge](word-level-merge.md)**

## Toolbar Actions

| Button | Action |
|--------|--------|
| **< Prev / Next >** | Navigate between all changes |
| **Accept Left** | Use incoming version for current change |
| **Accept Right** | Use current version for current change |
| **Undo / Redo** | Undo or redo last action |
| **Apply All ▼** | Dropdown with bulk operations |
| **Algorithm ▼** | Select diff algorithm |
| **Word Diff** | Toggle word-level highlighting |
| **Show Base** | Toggle 4-panel view with common ancestor |
| **Legende** | Show color legend explanation |
| **Help** | Open merge editor documentation |

## Keyboard Shortcuts

### Navigation
| Shortcut | Action |
|----------|--------|
| `Ctrl+[` | Previous change |
| `Ctrl+]` | Next change |
| `F7` | Previous change (alternative) |
| `F8` | Next change (alternative) |
| `Tab` | Focus next panel |
| `Shift+Tab` | Focus previous panel |
| `Ctrl+PageUp` | Previous file (multi-file mode) |
| `Ctrl+PageDown` | Next file (multi-file mode) |

### Resolution
| Shortcut | Action |
|----------|--------|
| `Alt+Left` or `Alt+1` | Accept left (incoming) for current change |
| `Alt+Right` or `Alt+2` | Accept right (current) for current change |
| `Alt+B` | Accept both versions |
| `Ctrl+Z` | Undo last action |
| `Ctrl+Y` | Redo last undone action |

### General
| Shortcut | Action |
|----------|--------|
| `Ctrl+S` | Save resolution |
| `Ctrl+F` | Open search bar |
| `Escape` | Close search bar or editor |

## Scroll Synchronization

All panels scroll together so corresponding lines stay aligned. This makes it easy to compare the same section across all versions.

## Tips for Effective Resolution

### Understand the Context
Look at the surrounding code, not just the conflicted lines. Understanding the bigger picture helps make the right decision.

### Check the Base Version
Enable 4-panel view to see what the original looked like. This reveals what each branch actually changed.

### Test After Resolving
The merged code might be syntactically correct but logically broken. Run your tests after completing the merge.

### When in Doubt, Communicate
If you're unsure about complex conflicts involving another person's work, discuss with them before resolving.

## Troubleshooting

### "No conflicts found"
The file may have been resolved already, or the conflict markers are malformed.

### Result panel is empty
You may need to manually build the resolution from the left and right panels.

### Syntax errors after merge
Even if each original was correct, combining them may create errors. Review the result carefully.

## Next Steps

- Learn about [conflicts](../concepts/conflicts.md) and why they happen
- Explore [branches](../concepts/branches.md) to prevent conflicts
- Use [stash](stash.md) to save work before risky merges
