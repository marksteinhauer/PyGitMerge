# File History Explorer

The **File History Explorer** lets you view the complete history of a single file, see how it changed over time, compare different versions, and restore previous versions.

---

## Overview

The File History Explorer shows:
- **Timeline** of all commits that modified the file
- **Diff preview** showing what changed in each commit
- **Filters** to narrow down commits by date, author, type, or message
- **Pin & Compare** to compare any two versions
- **Restore** to bring back previous versions
- **Side-by-Side Diff** for detailed comparison

---

## Opening File History

There are **three ways** to open File History for a file:

### Method 1: From Files Tab (Recommended)
1. Go to the **Files** tab
2. **Right-click** on any file in the tree
3. Select **"📜 View File History..."**
4. Or select a file and press **`Ctrl+H`**

### Method 2: From History Tab
1. Go to the **History** tab
2. **Right-click** on any file in the commit's file list
3. Select **"📜 View File History..."**

### Method 3: From Changes Tab
1. Go to the **Changes** tab
2. **Right-click** on any changed file
3. Select **"📜 View File History..."**

---

## Understanding the Interface

The File History dialog has **three main areas**:

```
┌────────────────────────────────────────────────────────────┐
│  🔍 Filters: Search | Author | Type | ☑Follow Renames      │
├──────────────────────┬─────────────────────────────────────┤
│  Commit Timeline     │  Diff Preview                       │
│  ────────────────    │  ─────────────                      │
│                      │  📊 Side-by-Side Diff               │
│  ✨ abc1234         │  Compare with Pinned                │
│  feat: Add login    │  Restore This Version               │
│  👤 John 🕐 2h ago   │                                     │
│  +25 / -3  [📍][Δ]  │  diff --git a/file.py b/file.py    │
│                      │  --- a/file.py                      │
│  🐛 def5678 📌      │  +++ b/file.py                      │
│  fix: Bug fix       │  @@ -10,5 +10,6 @@                 │
│  👤 Jane 🕐 1d ago  │  -old line                          │
│  +2 / -8   [📌][Δ]  │  +new line                          │
│                      │                                     │
├──────────────────────┴─────────────────────────────────────┤
│  42 commits | 2025-12-01 to 2026-02-05                    │
└────────────────────────────────────────────────────────────┘
```

### Left Panel: Commit Timeline
Shows all commits that modified the file, with:
- **Icon** indicating commit type (✨ Feature, 🐛 Bugfix, etc.)
- **Short SHA** (first 7 characters)
- **Commit message** (first line)
- **Author** and **relative date** (e.g., "2 hours ago")
- **Stats**: lines added (+) and deleted (-)
- **📍/📌 Pin button** to mark a version for comparison
- **Δ Compare button** to compare with pinned version

### Right Panel: Diff Preview
Shows what changed in the selected commit:
- **Unified diff format** (like `git diff`)
- **Syntax highlighting**:
  - Green background = added lines (`+`)
  - Red background = deleted lines (`-`)
  - Gray background = diff headers (`@@`)
  - Blue bold = file paths (`---`, `+++`)
- **Action buttons**:
  - **📊 Side-by-Side Diff**: Open detailed comparison dialog
  - **Compare with Pinned**: Compare with pinned version
  - **Restore This Version**: Restore file to this version

### Bottom: Status Bar
Shows commit count and date range: `"42 commits | 2025-12-01 to 2026-02-05"`

---

## Basic Usage

### Viewing a Commit's Changes

1. **Click on any commit** in the timeline
2. The diff preview updates to show what changed
3. Scroll through the diff to see all changes

**What you see:**
- Lines that were **added** are shown with `+` and green background
- Lines that were **deleted** are shown with `-` and red background
- Unchanged lines (context) have no special marking

### Understanding Commit Types

Commits are automatically classified by their message:

| Icon | Type | Examples |
|------|------|----------|
| ✨ | **Feature** | feat:, add, implement, new |
| 🐛 | **Bugfix** | fix:, bug, hotfix, patch |
| ♻️ | **Refactor** | refactor:, restructure, reorganize |
| 📝 | **Docs** | docs:, documentation, comment |
| 🎨 | **Style** | style:, format, prettier |
| ✅ | **Test** | test:, tests, spec |
| 🔧 | **Chore** | chore:, build, deps |
| 🔀 | **Merge** | Merge pull request, Merge branch |
| ⏪ | **Revert** | revert:, rollback |
| 🎉 | **Initial** | Initial commit |

---

## Advanced Features

### 1. Filtering Commits

Use the toolbar filters to narrow down commits:

#### Search Filter
- Type in the **Search** box to filter by commit message
- Example: Type "login" to find all commits mentioning "login"
- Case-insensitive, real-time filtering

#### Author Filter
- Click **Author** dropdown
- Select a specific author or "All Authors"
- Shows only commits by that author

#### Commit Type Filter
- Click **Type** dropdown
- Select a commit type (Feature, Bugfix, etc.)
- Shows only commits of that type

#### Follow Renames
- **Checked (default)**: Tracks file across renames
  - If `user.py` was renamed from `person.py`, you see the full history
- **Unchecked**: Stops at rename boundary
  - Only shows history after the rename

#### Clear Filters
- Click **"Clear Filters"** button to reset all filters
- Returns to full history view

---

### 2. Pin & Compare Workflow

Compare any two versions of the file:

#### Step 1: Pin a Version
1. Find the **older version** you want to compare
2. Click the **📍 pin button** on that commit
3. The background turns **yellow**
4. The button changes to **📌** (pinned)

#### Step 2: Compare
1. Scroll to a **different commit** (usually newer)
2. Click the **Δ Compare button** on that commit
3. **OR** select the commit and click **"Compare with Pinned"** in the header

#### Step 3: View Comparison
The diff preview now shows:
```
Comparing:
  FROM: abc1234 feat: Old version
  TO:   def5678 feat: New version

diff --git a/file.py b/file.py
...
```

This shows **all changes between the two versions**, not just what changed in one commit.

#### Unpin
- Click the **📌** button again to unpin
- Returns to normal "commit vs parent" view

---

### 3. Side-by-Side Diff Dialog

For a more detailed comparison, use the Side-by-Side Diff:

1. Select a commit in the timeline
2. Click **"📊 Side-by-Side Diff"** button
3. A **new dialog opens** showing:

```
┌─────────────────────────────────────────────────────────┐
│ Parent (abc1234)           │  This Commit (def5678)     │
├────────────────────────────┼────────────────────────────┤
│ def login():               │  def login():              │
│     return False           │      return authenticate() │
│                            │      # New feature added   │
│ if user:                   │  if user:                  │
│     print("Welcome")       │      print("Welcome")      │
│                            │                            │
├────────────────────────────┴────────────────────────────┤
│ < Previous    Next >      Change 1 of 3         [Close] │
└─────────────────────────────────────────────────────────┘
```

**Features:**
- **Left panel**: Parent version (before this commit)
- **Right panel**: This commit (after changes)
- **Synchronized scrolling**: Both panels scroll together
- **Syntax highlighting**: Code is highlighted (not just +/- markers)
- **Change navigation**: Use Previous/Next buttons to jump between changes
- **Color coding**:
  - Red background = deleted lines (left panel)
  - Green background = added lines (right panel)
  - Yellow background = modified lines

**Keyboard Shortcuts:**
- `F7` = Next change
- `Shift+F7` = Previous change
- `Esc` = Close dialog

---

### 4. Restoring a Previous Version

Restore the file to any historical version:

#### Step 1: Select Version
1. Find the commit with the version you want
2. Click on it in the timeline to select

#### Step 2: Restore
1. Click **"Restore This Version"** button
2. A **confirmation dialog** appears showing:
   - Commit SHA and message
   - Author and date
   - **Warning**: This will overwrite your working directory file

#### Step 3: Confirm
1. Review the information carefully
2. Click **"Yes"** to proceed, or **"No"** to cancel

#### Step 4: Result
If successful:
- The file in your working directory is **replaced** with the old version
- The restored file is **automatically staged** (ready to commit)
- You see a success message
- **Next step**: Commit the change when ready

**⚠️ Important Notes:**
- This **overwrites** your current file
- Changes are **staged** automatically
- You can **undo** with `git reset HEAD <file>` if needed
- Remember to **commit** the restored version

---

## Common Workflows

### Workflow 1: Find When a Bug Was Introduced

1. Open File History for the buggy file
2. Use **filters** to narrow down:
   - Filter by **date range** if you know approximately when
   - Filter by **author** if you suspect who
3. Review commits in timeline
4. Look for suspicious changes in diff preview
5. Use **Side-by-Side Diff** for detailed inspection
6. Found it? Note the commit SHA for further investigation

### Workflow 2: Restore Working Feature

Something broke, and you want to go back to when it worked:

1. Open File History
2. Find the **last working version** (look at commit messages)
3. Click **"Restore This Version"**
4. Confirm the restore
5. Test the restored file
6. If it works: Commit the restored version
7. If not: Try a different version

### Workflow 3: Compare Two Distant Versions

See what changed between v1.0 and v2.0:

1. Open File History
2. Find the **v1.0 commit** (older)
3. Click **📍** to pin it
4. Find the **v2.0 commit** (newer)
5. Click **Δ** on v2.0 to compare
6. Review all changes between the two versions
7. Use **Side-by-Side Diff** if needed for details

### Workflow 4: Track Rename History

Follow a file across renames:

1. Open File History for `user.py`
2. Make sure **"Follow renames"** is **checked** (default)
3. Look for commits with **rename info**:
   - Timeline shows: `[person.py → user.py]`
4. The history includes commits from **before** the rename
5. You can see the full evolution of the file

---

## Tips & Tricks

### Keyboard Shortcuts
- **`Ctrl+H`**: Open File History (when file is selected)
- **`Ctrl+F`**: Focus search box (planned)
- **`F7`**: Next change (in Side-by-Side Diff)
- **`Shift+F7`**: Previous change (in Side-by-Side Diff)
- **`Esc`**: Close dialog

### Performance Tips
- Use **filters** to reduce commit count for faster loading
- The timeline shows **100 commits by default** (configurable)
- Large files may take longer to load

### Understanding the Diff
- **Each commit** shows changes vs its **parent commit**
- This is like running: `git show <commit>`
- For the **first commit** (root), the whole file is shown as "added"
- If you pin and compare, you see changes **between those two commits**

### When to Use Side-by-Side Diff
Use Side-by-Side Diff when:
- Changes are **complex** and hard to read in unified format
- You want to see **full context** of both versions
- You want **syntax highlighting** for the code
- You need to **navigate** between multiple changes

Use Unified Diff (default preview) when:
- You want a **quick overview** of changes
- Changes are **small and simple**
- You're scanning through **many commits** quickly

---

## Troubleshooting

### "No commits found"
**Cause**: The file has no history yet (newly created, not committed)
**Solution**: Commit the file first, then view its history

### "File not found in commit"
**Cause**: The file didn't exist in that commit (deleted or renamed)
**Solution**:
- Check **"Follow renames"** to track across renames
- The file may have been deleted in this commit

### Diff preview is empty
**Cause**: The commit didn't change this file, or it's a root commit with empty content
**Solution**: Select a different commit in the timeline

### Can't restore a version
**Error**: "File has local modifications"
**Solution**:
- Commit or stash your current changes first
- Or use `git checkout <file>` to discard local changes

### Side-by-Side Diff shows errors
**Cause**: File content is binary or very large
**Solution**: Use the unified diff preview instead

---

## Related Features

- **[File Compare](file-compare.md)**: Compare any two files
- **[Directory Compare](directory-compare.md)**: Compare entire directories
- **[History View](history.md)**: View repository commit history
- **[Checkout Commit](checkout-commit.md)**: Checkout an entire commit

---

## FAQ

**Q: Does File History work for binary files?**
A: Yes, but diffs won't be meaningful. You'll see commit info but no content preview.

**Q: Can I compare versions from different branches?**
A: Not directly in File History. Use **File Compare** or **Directory Compare** for cross-branch comparisons.

**Q: Does restoring a file affect other files?**
A: No, only the selected file is restored. Other files remain unchanged.

**Q: Can I restore a deleted file?**
A: Yes! Open File History from the last commit where it existed, then restore from there.

**Q: What's the difference between "Compare with Pinned" and "Side-by-Side Diff"?**
A:
- **Compare with Pinned**: Unified diff in the preview pane (any two commits)
- **Side-by-Side Diff**: Separate dialog showing commit vs parent, with full code context

---

*Last Updated: 2026-02-05*
