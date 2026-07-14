# Merge Conflicts

A **merge conflict** happens when Git can't automatically combine changes from two branches. You need to tell Git which changes to keep.

## Quick Reference

[📋 Quick Reference Card anzeigen](card:conflict-resolution)

## Why Conflicts Happen

### Same Lines Modified
Both branches changed the same lines of the same file. Git doesn't know which version is correct.

```python
# Branch A changed line 5 to:
def calculate(x):
    return x * 2

# Branch B changed line 5 to:
def calculate(x):
    return x + 10
```

### File Deleted vs Modified
One branch deleted a file that another branch modified.

### Both Added Same File
Both branches created a file with the same name but different content.

## Recognizing Conflicts

When a merge has conflicts, PyGitMerge shows:
- A warning message that conflicts exist
- Conflicted files highlighted in the Changes view
- A conflict icon next to each conflicted file

## Conflict Markers

If you open a conflicted file in a text editor, you'll see markers:

```
<<<<<<< HEAD
This is the code from your current branch (ours)
=======
This is the code from the incoming branch (theirs)
>>>>>>> feature-branch
```

- **`<<<<<<< HEAD`** - Start of your current branch's version
- **`=======`** - Separator between versions
- **`>>>>>>> feature-branch`** - End, showing the incoming branch name

## Resolving Conflicts in PyGitMerge

### Step 1: Open the Merge Editor

1. In the Changes view, right-click a conflicted file
2. Select **Resolve Conflict** or **Open in Merge Editor**

The [Merge Editor](../features/merge-editor.md) opens with three panels:
- **Left (Ours)**: Your current branch's version
- **Center (Result)**: The final merged result you're building
- **Right (Theirs)**: The incoming branch's version

### Step 2: Navigate Conflicts

Use the navigation bar to jump between conflicts:
- **Alt+Down** - Next conflict
- **Alt+Up** - Previous conflict

Each conflict is highlighted in the editor.

### Step 3: Resolve Each Conflict

For each conflict, you have options:

| Action | Keyboard | Description |
|--------|----------|-------------|
| Accept Ours | `Alt+1` | Keep your current branch's version |
| Accept Theirs | `Alt+2` | Take the incoming branch's version |
| Accept Both | `Alt+3` | Include both versions |
| Manual Edit | (type in center panel) | Create a custom resolution |

### Step 4: Save and Mark Resolved

1. Click **Save** (`Ctrl+S`) when all conflicts are resolved
2. The file is marked as resolved
3. Repeat for other conflicted files

### Step 5: Complete the Merge

Once all files are resolved:
1. Return to the Changes view
2. The resolved files should be staged
3. Click **Commit** to complete the merge

## Resolution Strategies

### Accept Ours
Choose this when:
- Your version is definitely correct
- The incoming changes should be discarded

### Accept Theirs
Choose this when:
- The incoming version is correct
- Your changes should be replaced

### Accept Both
Choose this when:
- Both changes should be kept
- The changes don't actually conflict semantically (e.g., two different import statements)

### Manual Resolution
Choose this when:
- You need to combine parts of both versions
- Neither version alone is correct
- You need to write something entirely new

## Smart Suggestions

PyGitMerge can detect certain patterns and suggest resolutions:

- **Identical content**: Both sides made the same change (take either)
- **Whitespace only**: Differences are just formatting (pick one)
- **Import statements**: Both added imports (combine and sort)

Look for the suggestion banner above the merge editor.

## Tips for Easier Conflict Resolution

### Prevent Conflicts
- Merge `main` into your branch frequently
- Coordinate with teammates on who's changing what files
- Keep changes small and focused

### Understand the Context
- Look at the surrounding code, not just the conflicted lines
- Check the commit messages to understand why changes were made
- Look at the base version (enable 4-way view) to see the original

### Test After Resolving
- Run your tests after resolving conflicts
- The merged code might be syntactically correct but logically broken

## Common Scenarios

### The Same Fix Applied Twice
Both branches fixed the same bug. Accept either version - they're identical.

### Outdated Changes
Your branch modified code that was refactored in main. You may need to redo your changes in the new structure.

### Conflicting Features
Two features touched the same area. You'll need to carefully combine them, possibly rewriting parts.

## Next Steps

- Master the [Merge Editor](../features/merge-editor.md) for efficient resolution
- Learn about [branches](branches.md) and keeping them up-to-date
- Explore [stashing](../features/stash.md) to save work before risky merges
