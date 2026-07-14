# Merge Files

The **Merge Files** feature lets you merge any two files, whether they're in your Git repository or not. This is perfect for combining configuration files, merging backups, or consolidating changes from different sources.

## When to Use Merge Files

Use this feature when you need to:
- **Merge two config files** from different projects
- **Combine a backup** with your current version
- **Consolidate changes** from multiple sources
- **Resolve conflicts** outside of Git operations
- **Merge files not tracked by Git** (like generated files or downloads)

**Note:** For Git merge conflicts, the [Merge Editor](merge-editor.md) opens automatically. This feature is for merging files manually.

## Opening the Merge Files Dialog

There are three ways to start merging files:

### From the Tools Menu
1. Go to **Tools → Merge Files...** (or press `Ctrl+Shift+M`)
2. Select your files in the dialog
3. Click **Start Merge**

### From the File Tree (Single File)
1. Right-click any file in the file tree
2. Select **Merge with Another File...**
3. Choose the second file to merge with
4. Click **Start Merge**

### From the File Tree (Two Files)
1. Select two files using `Ctrl+Click`
2. Right-click on the selection
3. Select **Merge Selected Files...**
4. Click **Start Merge** (files are pre-filled)

## The Merge Files Dialog

### Selecting Files

**Left File** and **Right File**:
- Click the folder icon 📁 to browse for files
- Or type/paste file paths directly
- Files can be anywhere on your system (not just in the repository)

**Swap Button** (⇄):
- Click to swap left and right files
- Useful if you picked them in the wrong order

### Merge Strategy

Choose how PyGitMerge should merge the files:

#### 2-Way Merge (Default)
Merges the two files directly without a common base.

**Use when:**
- You don't have a common ancestor file
- You're merging independent files
- Most config file merges

#### 3-Way Merge (with base file)
Uses a common ancestor file for better conflict detection.

**Use when:**
- You have the original file both versions came from
- You want more accurate conflict detection
- Merging different versions of the same file

**Base File**: When 3-Way is selected, you can choose the common ancestor file. This helps PyGitMerge understand which changes came from which side.

## The Merge Process

After clicking **Start Merge**, the [Merge Editor](merge-editor.md) opens with your files loaded:

### The Three-Panel Layout

**Left Panel**: Your left file (incoming version)
**Center Panel**: The merged result you're building
**Right Panel**: Your right file (current version)

### Resolving Differences

Use the Merge Editor's tools to combine the files:

| Control | Action |
|---------|--------|
| **Accept Left** (`Alt+Left`) | Use the left version for this change |
| **Accept Right** (`Alt+Right`) | Use the right version for this change |
| **Accept Both** (`Alt+B`) | Include both versions |
| **Manual Edit** | Type directly to create custom resolution |

See [Merge Editor](merge-editor.md) for complete details on using the merge interface.

## Saving Your Merged Result

After merging, click **Save Result...** in the toolbar. The **Save Merge Result** dialog appears with options:

### Save Destinations

Choose where to save your merged result:

#### Overwrite Left File
Replaces the left file with your merged result.

**Use when:**
- The left file should become the final version
- You want to update the incoming file

**Backup**: Automatically creates a backup before overwriting (enabled by default)

#### Overwrite Right File
Replaces the right file with your merged result.

**Use when:**
- The right file should become the final version
- You want to update your current file

**Backup**: Automatically creates a backup before overwriting (enabled by default)

#### Save to New File (Default)
Saves the merged result to a new file, leaving originals untouched.

**Use when:**
- You want to keep both original files
- You're experimenting with the merge
- You need to review before replacing

Click the folder icon 📁 to choose where to save the new file.

#### Copy to Clipboard
Copies the merged result to your clipboard without saving a file.

**Use when:**
- You want to paste the result elsewhere
- You need to process the result further
- You're merging snippets for comparison

### Backup Option

When overwriting files, the **Create backup before overwriting** checkbox is enabled (checked by default).

**Backup format**: `filename.ext.backup-YYYYMMDD-HHMMSS`

**Example**: Overwriting `config.json` on February 3rd at 14:30:52 creates:
```
config.json.backup-20260203-143052
```

The backup contains the original file's complete content before merging.

### Preview

The preview pane shows the first 20 lines of your merged result, so you can verify before saving.

**Statistics** show:
- Total lines
- Total characters
- Helps you check if the merge looks correct

## Common Workflows

### Merging Configuration Files

**Scenario**: You have `config.json` from production and `config.local.json` from development. You want to merge them into a new `config.merged.json`.

1. **Tools → Merge Files...** (`Ctrl+Shift+M`)
2. Select `config.json` (left) and `config.local.json` (right)
3. Keep **2-Way Merge** selected (no base file needed)
4. Click **Start Merge**
5. In the Merge Editor:
   - Use **Accept Left** for production settings
   - Use **Accept Right** for development settings
   - Manually edit any conflicts
6. Click **Save Result...**
7. Choose **Save to New File**
8. Enter `config.merged.json`
9. Click **Save**

**Result**: `config.merged.json` contains the best of both files.

### Updating a File from Backup

**Scenario**: You made changes to `script.py`, but want to merge in some parts from your backup `script.py.backup`.

1. Right-click `script.py` in the file tree
2. Select **Merge with Another File...**
3. Browse to `script.py.backup`
4. Click **Start Merge**
5. In the Merge Editor:
   - Use **Accept Right** for your current changes
   - Use **Accept Left** for backup sections you want to restore
6. Click **Save Result...**
7. Choose **Overwrite Right File** (updates `script.py`)
8. Ensure **Create backup** is checked
9. Click **Save**

**Result**: `script.py` is updated with selected backup content. The previous version is saved as `script.py.backup-[timestamp]`.

### Combining Two Versions

**Scenario**: Two team members edited `README.md` separately. You have both versions and need to combine them.

1. Select both files in the file tree (`Ctrl+Click`)
2. Right-click → **Merge Selected Files...**
3. If you have the original `README.md`, select **3-Way Merge** and choose it as the base file
4. Click **Start Merge**
5. In the Merge Editor:
   - Review each change
   - Use **Accept Both** where both added unique content
   - Manually resolve overlapping changes
6. Click **Save Result...**
7. Choose **Save to New File**
8. Name it `README-merged.md`
9. Review and rename to `README.md` when satisfied

**Result**: A combined README with contributions from both versions.

### Quick Clipboard Merge

**Scenario**: You have content in a file and some text in your clipboard that you want to merge together without creating a file.

1. **Tools → Merge Files...**
2. Select your file as the left file
3. For the right file, paste the clipboard content into a temporary file and select it
4. Click **Start Merge**
5. Combine as needed in the Merge Editor
6. Click **Save Result...**
7. Choose **Copy to Clipboard**
8. Click **Save**

**Result**: The merged result is in your clipboard, ready to paste anywhere.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+M` | Open Merge Files dialog |
| `Alt+Left` | Accept left change in editor |
| `Alt+Right` | Accept right change in editor |
| `Alt+B` | Accept both changes |
| `Ctrl+[` | Previous change |
| `Ctrl+]` | Next change |

See [Merge Editor](merge-editor.md) for complete keyboard shortcuts during merging.

## Tips and Best Practices

### Always Use Backups When Overwriting
The backup option is enabled by default for good reason. If something goes wrong, you can restore from `filename.backup-[timestamp]`.

### Use 3-Way Merge When Possible
If you have the common ancestor file, use 3-Way Merge. It provides better conflict detection and makes merging easier.

### Preview Before Saving
Always check the preview pane before clicking Save. Make sure the line count and content look reasonable.

### Save to New File First
When unsure, save to a new file first. Review it, then manually replace the original if satisfied.

### Use Descriptive Filenames
When creating new files, use clear names like `config-merged.json` or `script-combined.py` so you remember what they are.

### Keep Backups Organized
Backup files accumulate over time. Periodically clean up old `.backup-*` files you no longer need.

## Troubleshooting

### "File not found" Error

**Problem**: PyGitMerge can't find the file you selected.

**Solutions**:
- Check the file path is correct
- Ensure the file hasn't been moved or deleted
- For relative paths, make sure they're relative to the repository root

### Files Won't Merge

**Problem**: The merge editor shows no differences or appears empty.

**Solutions**:
- Check if both files are identical (nothing to merge)
- Verify files contain text (not binary data)
- Ensure files are in a supported encoding (UTF-8 recommended)

### Backup Not Created

**Problem**: No backup file appears after overwriting.

**Solutions**:
- Ensure "Create backup before overwriting" was checked
- Check for permission issues in the target directory
- Look for the backup file with pattern `filename.backup-YYYYMMDD-HHMMSS`

### Changes Lost After Merge

**Problem**: Your carefully merged content is gone.

**Solutions**:
- Check for backup files (`*.backup-*`) in the same directory
- The backup contains the original pre-merge content
- Restore from backup and try merging again

### Can't Save to New File

**Problem**: "Permission denied" or similar error when saving to new file.

**Solutions**:
- Ensure you have write permissions in the target directory
- Check if another program has the file open
- Try saving to a different location first

## Related Features

- [Merge Editor](merge-editor.md) - The visual merge interface
- [Word-Level Merge](word-level-merge.md) - Fine-grained merging within lines
- [History](history.md) - View file history to find good merge candidates

## Additional Resources

- See [Settings](settings.md) for configuring merge behavior
- Learn about [Git Commands](git-commands.md) for Git-based merges
- Explore [Changes View](changes-view.md) for understanding differences
