# Compare Directories

The **Compare Directories** feature is a **KILLER FEATURE** that lets you compare entire directory trees at once, seeing exactly which files are identical, modified, or unique to each side. This powerful tool is **unique to PyGitMerge** - popular tools like VS Code and GitKraken don't offer this capability.

## Why Directory Compare is Special

Most Git clients can compare individual files, but comparing entire directories is rare. With PyGitMerge's Directory Compare, you can:
- **See hundreds of files at once** in a tree view
- **Identify differences instantly** with color-coded status icons
- **Filter by status** to focus on what matters (modified files, missing files, etc.)
- **Copy files between directories** with a single click
- **View diffs** with preprocessing options (normalize whitespace/case, remove comments)
- **Get statistics** showing exactly how many files differ

This is invaluable for:
- Comparing branches before merging
- Verifying migrations or refactorings
- Synchronizing backup directories
- Finding what changed after pulling updates
- Auditing directory structures

## When to Use Directory Compare

Use this feature when you need to:
- **Compare two branches** to see all changed files
- **Verify a backup** matches your current directory
- **Review a migration** to ensure all files transferred correctly
- **Find missing files** between two versions
- **Synchronize directories** by copying files between them
- **Audit differences** between development and production directories
- **Understand the scope** of changes before merging

**Note:** This compares directory structures on disk. For Git history comparisons, see [History](history.md).

## Opening the Directory Compare Dialog

There are two ways to open Directory Compare:

### From the Tools Menu
1. Go to **Tools → Compare Directories...** (or press `Ctrl+Shift+Alt+D`)
2. Select directories to compare
3. Click **Scan**

### From Context Menu (Future)
*Context menu access from file tree is planned for a future update.*

## The Directory Compare Dialog

### Directory Selection

**Left Directory** and **Right Directory**:
- Click the folder icon 📁 to browse for directories
- Or type/paste directory paths directly
- Directories can be anywhere on your system (not just in the repository)
- Repository directories can use relative paths

**Swap Button** (⇄):
- Click to swap left and right directories
- Useful if you picked them in the wrong order

**Scan Button**:
- Click to start comparing directories
- Shows progress during scan
- Automatically loads results into tree view when complete

### The Tree View

After scanning, the tree view shows all files with their comparison status:

#### Status Icons

| Icon | Status | Meaning |
|------|--------|---------|
| ✓ | **Identical** | Files are exactly the same (matching content hash) |
| ≠ | **Modified** | Files exist in both directories but content differs |
| ← | **Only Left** | File exists only in the left directory |
| → | **Only Right** | File exists only in the right directory |

**Color coding:**
- ✅ **Green**: Identical files
- 🟡 **Yellow**: Modified files (different content)
- 🔵 **Blue**: Files unique to one side

#### Tree Structure

The tree view shows the full directory structure:
- **Folders** are expandable/collapsible
- **Files** show their status icon
- **Paths** are shown relative to the selected directories
- **Sorting** is alphabetical within each folder

### Filter Panel

Focus on what matters by filtering the view:

#### Show Identical Files
Shows files that are the same in both directories.

**Use when:**
- You want to verify matching files
- Checking that critical files are in sync
- Getting a complete picture of all files

**Disable when:**
- You only care about differences
- The directory has thousands of identical files (clutters view)

#### Show Modified Files
Shows files that exist in both directories but have different content.

**Use when:**
- Finding files that changed between versions
- Reviewing what needs to be merged
- Identifying files to update

**This is typically the most important filter.**

#### Show Only Left
Shows files that exist only in the left directory.

**Use when:**
- Finding files that were deleted from the right directory
- Identifying files that need to be added to the right side
- Checking for missing files after a migration

#### Show Only Right
Shows files that exist only in the right directory.

**Use when:**
- Finding new files in the right directory
- Identifying files that need to be added to the left side
- Seeing what was added since the left version

### Statistics Footer

Real-time statistics update as you scan and filter:

| Statistic | Meaning |
|-----------|---------|
| **Total Files** | Total number of files found across both directories |
| **Identical** | Files with matching content |
| **Modified** | Files that differ between directories |
| **Only Left** | Files unique to left directory |
| **Only Right** | Files unique to right directory |

Use statistics to quickly assess the scope of differences.

### Context Menu Actions

Right-click any file to access these actions:

#### View Diff
Opens a side-by-side comparison of the file content.

**Available for:** Modified files (files that exist in both directories)

**Features:**
- Full syntax highlighting
- Preprocessing options (normalize whitespace/case, remove comments)
- Word-level diff highlighting
- Navigation controls (next/previous change)

See [Compare Files](file-compare.md) for details on the diff view.

#### Copy to Right
Copies the left version of the file to the right directory, overwriting if it exists.

**Available for:** Modified files and Only-Left files

**Use when:**
- Synchronizing the right directory to match left
- Restoring files from backup (left) to working directory (right)
- Updating production (right) from staging (left)

**Warning:** This overwrites files without confirmation. Be careful!

#### Copy to Left
Copies the right version of the file to the left directory, overwriting if it exists.

**Available for:** Modified files and Only-Right files

**Use when:**
- Synchronizing the left directory to match right
- Backing up new files from working directory (right) to backup (left)
- Pulling production changes (right) to staging (left)

**Warning:** This overwrites files without confirmation. Be careful!

## Common Workflows

### Comparing Two Branches

**Scenario**: You're working on a feature branch and want to see all files that differ from the main branch.

1. Check out the main branch in a separate working directory (or use Git worktrees)
2. **Tools → Compare Directories...** (`Ctrl+Shift+Alt+D`)
3. Left Directory: Path to main branch working directory
4. Right Directory: Path to feature branch working directory
5. Click **Scan**
6. Review the **Modified** files (these are your changes)
7. Review **Only Right** files (these are new files you added)
8. Right-click modified files and **View Diff** to see specific changes

**Result**: Complete overview of all changes in your feature branch.

### Verifying a Backup

**Scenario**: You backed up your `src/` directory to `src_backup/` before making changes. Now you want to verify what changed.

1. **Tools → Compare Directories...**
2. Left Directory: `src_backup/` (your backup)
3. Right Directory: `src/` (current version)
4. Click **Scan**
5. Statistics show the total changes
6. **Disable** "Show Identical Files" to focus on differences
7. Review **Modified** files to see your changes
8. Right-click files and **View Diff** to review changes
9. If needed, **Copy to Right** to restore specific files from backup

**Result**: Clear understanding of what changed, with easy restoration.

### Synchronizing Production with Staging

**Scenario**: You have a staging directory with updated configuration files, and you want to synchronize specific files to production.

1. **Tools → Compare Directories...**
2. Left Directory: `staging/config/`
3. Right Directory: `production/config/`
4. Click **Scan**
5. Enable **Show Modified** and **Show Only Left**
6. Disable **Show Identical** (we don't care about matching files)
7. Review which files differ
8. Right-click specific files and **View Diff** to verify changes are correct
9. For approved files, **Copy to Right** to update production
10. Statistics confirm all files are synchronized

**Result**: Production safely updated with verified changes from staging.

### Finding Missing Files After Migration

**Scenario**: You migrated code from `old_project/` to `new_project/` and want to ensure no files were missed.

1. **Tools → Compare Directories...**
2. Left Directory: `old_project/src/`
3. Right Directory: `new_project/src/`
4. Click **Scan**
5. Enable **Show Only Left** (files not migrated yet)
6. Disable all other filters
7. Review the **Only Left** files
8. For each missing file, decide: copy it over (**Copy to Right**) or intentionally omit
9. Repeat scan to verify all important files are migrated

**Result**: Confident that migration is complete.

### Auditing Directory Structure

**Scenario**: You have two supposedly-identical deployments and want to verify they match.

1. **Tools → Compare Directories...**
2. Left Directory: `deployment_1/`
3. Right Directory: `deployment_2/`
4. Click **Scan**
5. Check **Statistics** - ideally all files should be Identical
6. Enable **Show Modified**, **Show Only Left**, and **Show Only Right**
7. Disable **Show Identical**
8. Any files shown indicate discrepancies between deployments
9. Investigate differences using **View Diff**

**Result**: Verification that deployments are identical, or identification of discrepancies.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+Alt+D` | Open Compare Directories dialog |
| `Ctrl+R` | Rescan directories (refresh) |
| `Escape` | Close dialog |

Context menu actions don't have shortcuts but can be accessed by right-clicking files.

## Tips and Best Practices

### Disable "Show Identical" for Large Directories
When comparing directories with thousands of files, disabling "Show Identical Files" dramatically reduces clutter and speeds up the view.

### Use Statistics to Gauge Scope
Before diving into details, check the statistics footer. If you see 500 modified files, you know you have a large change set to review.

### Filter Strategically
Enable only the filters you need. For example:
- Reviewing changes? Enable **Show Modified** only.
- Finding missing files? Enable **Show Only Left** or **Show Only Right**.
- Full audit? Enable all filters.

### View Diff Before Copying
Always **View Diff** before using **Copy to Left/Right**. Make sure you're copying the right version!

### Copy Actions Are Immediate
**Copy to Left** and **Copy to Right** execute immediately without confirmation. There's no undo, so be careful!

### Use Relative Paths for Repository Directories
For directories inside your repository, relative paths like `src/components/` are cleaner than absolute paths.

### Scan Can Take Time for Large Directories
Directories with thousands of files may take a minute to scan. Be patient - the tool is hashing every file for accurate comparison.

### Tree View Auto-Expands Important Items
Modified and unique files are automatically expanded in the tree for easy access.

## Troubleshooting

### "Directory not found" Error

**Problem**: PyGitMerge can't find the directory you selected.

**Solutions**:
- Check the directory path is correct
- Ensure the directory hasn't been moved or deleted
- For relative paths, make sure they're relative to the repository root
- Use absolute paths if comparing directories outside the repository

### Scan is Very Slow

**Problem**: Scanning directories takes many minutes.

**Explanation**: Large directories with thousands of files take time to hash and compare.

**Solutions**:
- Ensure you're not scanning directories with huge files (videos, archives)
- Consider comparing subdirectories instead of entire project roots
- Check that your disk isn't running out of space (slows I/O)
- Close other applications that might be accessing the directories

### Too Many Files in View

**Problem**: Thousands of files make the tree view unusable.

**Solutions**:
- Disable **Show Identical** to hide matching files
- Enable only specific filters (**Show Modified** is usually enough)
- Consider comparing smaller subdirectories instead

### Copy Doesn't Work

**Problem**: "Copy to Left" or "Copy to Right" fails with permission error.

**Solutions**:
- Ensure you have write permissions in the target directory
- Check if files are read-only or locked by another application
- On Windows, try running PyGitMerge as administrator
- Verify sufficient disk space in the target directory

### Files Show as Modified But Look Identical

**Problem**: Files are marked **Modified** (≠) but when you View Diff, they look the same.

**Possible causes:**
- Line ending differences (CRLF vs LF)
- Trailing whitespace differences
- Invisible characters (BOM, zero-width spaces)

**Solutions**:
- Use **View Diff** with **Normalize Whitespace** enabled
- Check line ending settings in your editor
- Use a hex editor to see invisible characters if needed

### Only Some Files Appear After Scan

**Problem**: You know there are more files, but they're not shown.

**Solutions**:
- Check your filter settings - some filters might be disabled
- Ensure filters are set correctly (enable the ones you need)
- Try **Show Identical** if files are the same (they're hidden by default)
- Rescan (`Ctrl+R`) to refresh the view

## Related Features

- [Compare Files](file-compare.md) - Compare individual files with preprocessing options
- [Merge Files](merge-files.md) - Merge two files together
- [Changes View](changes-view.md) - See what changed in your working directory
- [History](history.md) - Browse file history across commits

## Additional Resources

- See [Settings](settings.md) for configuring compare behavior
- Learn about [Git Commands](git-commands.md) for branch operations
- Explore [Git Worktrees](https://git-scm.com/docs/git-worktree) for comparing branches
