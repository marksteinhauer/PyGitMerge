# Merge Resolution

The **Merge Resolution** window is PyGitMerge's central hub for handling merge conflicts. It gives you an overview of all conflicted files and lets you resolve them one by one.

## Opening the Merge Resolution Window

The window opens automatically when a merge produces conflicts. You can also open it from the menu when an unfinished merge is detected.

## Layout

The window is split into two main areas:

### Left Panel: Conflict List

A table showing all conflicted files with:

| Column | Description |
|--------|-------------|
| **File** | Path of the conflicted file |
| **Type** | The kind of conflict (content, delete/modify, etc.) |
| **Status** | Whether the conflict is resolved or still pending |

Resolved files are shown with a green background, pending files with a yellow one.

### Right Panel: Diff Preview

When you select a file in the conflict list, the right panel shows a **unified diff** preview — a color-coded view of the changes:

- **Green lines** (`+`) — Added content
- **Red lines** (`-`) — Removed content
- **Blue headers** (`@@`) — Section markers showing where changes occur

This preview helps you understand the conflict before opening the full editor.

## Resolving Conflicts

### Quick Preview (Single Click)

Click a file in the conflict list to see its unified diff on the right side. This lets you quickly scan through conflicts.

### Open Merge Editor

There are three ways to open the full [3-way Merge Editor](merge-editor.md) for a conflict:

1. **Double-click** a file in the conflict list
2. Click the **View / Resolve – Open Merge Editor** button below the conflict list
3. Click the **Open Merge Editor** button in the top right of the diff preview

In the Merge Editor you can:

- See both versions side by side
- Accept changes from either side
- Manually edit the result
- Use the base version for context

After saving in the Merge Editor, the conflict is marked as resolved and staged automatically.

## Toolbar

| Element | Description |
|---------|-------------|
| **Refresh** | Reload the conflict list (e.g., after resolving a conflict externally) |
| **Status bar** | Shows progress: "3/7 conflicts resolved (4 remaining)" |
| **?** | Open this help page |

The status bar turns green when all conflicts are resolved.

## Bottom Buttons

### Abort Merge

Cancels the entire merge and resets your working directory to the state before the merge started. **All conflict resolutions will be lost.**

Use this when you realize the merge was premature or the wrong branches were merged.

### Complete Merge

Available only when **all conflicts are resolved**. Creates the merge commit and finishes the merge.

Before completing, PyGitMerge asks for confirmation and shows which branches are being merged.

## Typical Workflow

1. **Scan** — Review the conflict list to see which files are affected
2. **Preview** — Click files to see the diff preview on the right
3. **Resolve** — Double-click each file to open the Merge Editor and resolve it
4. **Verify** — Check that the status bar shows all conflicts resolved
5. **Complete** — Click **Complete Merge** to create the merge commit

## Tips

### Start with Simple Conflicts
Resolve easy conflicts first (single-line changes, whitespace-only) to build momentum.

### Use the Preview
The diff preview helps you prioritize — tackle the smallest changes first to reduce the list quickly.

### Don't Panic on Many Conflicts
A large number of conflicts often includes many trivial ones. The conflict list helps you work through them systematically.

### Close Safely
If you close the window while conflicts remain, PyGitMerge asks for confirmation. The merge stays in progress — you can reopen the resolution window later to continue.

## Related Topics

- [Merge Editor](merge-editor.md) — The 3-way editor for resolving individual conflicts
- [Conflicts](../concepts/conflicts.md) — Why conflicts happen and how to prevent them
- [Merging](../concepts/merging.md) — General information about merging in Git
