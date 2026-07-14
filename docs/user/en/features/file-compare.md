# Compare Files

The **Compare Files** feature lets you view side-by-side differences between any two files, with powerful preprocessing options to focus on what matters. Perfect for reviewing changes, comparing versions, or finding differences across branches.

## When to Use Compare Files

Use this feature when you need to:
- **Compare two versions** of the same file from different branches or commits
- **Review changes** before committing or merging
- **Find differences** between configuration files
- **Compare backups** with current versions
- **Remove noise** like whitespace, case changes, or comments before comparison
- **Quickly spot** what actually changed between file versions

**Note:** This is for viewing differences only. To merge files or resolve conflicts, use the [Merge Files](merge-files.md) feature.

## Opening the Compare Files Dialog

There are three ways to compare files:

### From the Tools Menu
1. Go to **Tools → Compare Files...** (or press `Ctrl+Shift+D`)
2. Select your files in the dialog
3. Choose preprocessing options if needed
4. Click **Compare**

### From the File Tree (Single File)
1. Right-click any file in the file tree
2. Select **Compare with Another File...**
3. Choose the second file to compare with
4. Click **Compare**

### From the File Tree (Two Files)
1. Select two files using `Ctrl+Click`
2. Right-click on the selection
3. Select **Compare Selected Files...**
4. Click **Compare** (files are pre-filled)

### From Recent Comparisons
1. Open the Compare Files dialog
2. Click an item in the **Recent Comparisons** list to load files
3. Or double-click to load and compare immediately

## The Compare Files Dialog

### File Selection

**Left File** and **Right File**:
- Click the folder icon 📁 to browse for files
- Or type/paste file paths directly
- Files can be anywhere on your system (not just in the repository)
- Repository files can use relative paths (e.g., `src/main.py`)

**Swap Button** (⇄):
- Click to swap left and right files
- Useful if you picked them in the wrong order

### Preprocessing Options

Fine-tune what you see by preprocessing files before comparison:

#### Normalize Whitespace
Removes whitespace differences by stripping leading/trailing whitespace and collapsing multiple spaces to single spaces before comparison.

**Use when:**
- Files have different indentation styles
- Reformatting changed spacing only
- You care about code changes, not formatting

**Technical note:** Files are preprocessed to normalize whitespace, then compared.

**Example:** `  print("hello")` and `    print("hello")` are treated as identical.

#### Normalize Case
Removes case differences by converting all text to lowercase before comparison.

**Use when:**
- Comparing case-insensitive languages (SQL, HTML attributes)
- Files have inconsistent capitalization
- Case changes are not meaningful

**Technical note:** Files are converted to lowercase before comparison.

**Example:** `MyFunction` and `myfunction` are treated as identical.

#### Remove Comments
Removes comment-only lines from files before comparison.

**Use when:**
- Documentation changes don't matter for your review
- You want to focus on code logic changes only
- Comment formatting is noisy

**Supported languages:** Python, JavaScript, TypeScript, C++, C, Java, Go, Rust, PHP, Ruby, Perl, Shell, HTML, XML, CSS, SQL, Lua, MATLAB, R

**Auto-detection:** Language is detected from file extension automatically.

### Syntax Highlighting

Choose how to display the files:
- **Auto-detect** (default): Detects language from file extension
- **Specific language**: Override auto-detection if needed
- **Plain Text**: No syntax highlighting

### Recent Comparisons

The dialog remembers your last 10 file comparisons:
- **Click** an item to load those files into the pickers
- **Double-click** to load and compare immediately
- **Clear History** removes all recent comparisons

Recent comparisons persist across PyGitMerge sessions.

## The Comparison View

After clicking **Compare**, the **Unified Diff Dialog** opens showing side-by-side differences.

### Understanding the Diff View

**Left Panel**: Your "left" file (often the older or incoming version)
**Right Panel**: Your "right" file (often the newer or current version)

**Color coding:**
- 🔴 **Red** highlighting: Content that was removed or changed
- 🟢 **Green** highlighting: Content that was added or changed
- ⚪ **White/neutral**: Unchanged content shown for context

**Line numbers**: Shown on both sides for easy reference

### Navigation Controls

| Control | Action |
|---------|--------|
| **Next Change** (`Ctrl+]`) | Jump to next difference |
| **Previous Change** (`Ctrl+[`) | Jump to previous difference |
| **Scroll** | Both panels scroll together |

## Common Workflows

### Comparing File Across Branches

**Scenario**: You made changes to `config.py` in a feature branch and want to compare with the main branch version before merging.

1. Check out your feature branch
2. **Tools → Compare Files...** (`Ctrl+Shift+D`)
3. For left file: Select `config.py` from main branch (use Git → Show File at Revision)
4. For right file: Select `config.py` from working directory
5. Enable **Normalize Whitespace** if you reformatted code
6. Click **Compare**
7. Review differences to ensure only intended changes exist

**Result**: You see exactly what changed, ignoring formatting noise.

### Reviewing Changed File Before Commit

**Scenario**: You've edited `database.sql` and want to review your changes before committing.

1. Right-click `database.sql` in the Changes view
2. Select **Compare with HEAD**
3. The dialog opens with HEAD version (left) and working directory version (right)
4. Enable **Normalize Case** (SQL is case-insensitive)
5. Enable **Remove Comments** to focus on actual schema changes
6. Click **Compare**
7. Verify your changes are correct

**Result**: Confident commit with no surprises.

### Finding Differences in Config Files

**Scenario**: You have `config.prod.json` and `config.dev.json` and want to see what's different.

1. **Tools → Compare Files...**
2. Select `config.prod.json` (left) and `config.dev.json` (right)
3. Enable **Normalize Whitespace** (JSON formatting might differ)
4. Click **Compare**
5. Review differences in settings
6. Note which settings differ between environments

**Result**: Clear understanding of environment-specific configuration.

### Comparing with Recent File

**Scenario**: You frequently compare `schema.sql` with `schema_backup.sql` during development.

1. **Tools → Compare Files...**
2. Look at **Recent Comparisons** section
3. Double-click the `schema.sql ↔ schema_backup.sql` entry
4. Comparison opens immediately with your previous settings

**Result**: Instant comparison of frequently-compared files.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+D` | Open Compare Files dialog |
| `Ctrl+[` | Previous change in diff view |
| `Ctrl+]` | Next change in diff view |
| `Escape` | Close current dialog |

## Tips and Best Practices

### Use Preprocessing Options Liberally
Don't be afraid to enable preprocessing options. They help you focus on meaningful changes by removing noise from the comparison.

### Compare with Recent Makes Repeated Comparisons Fast
If you're iterating on changes and comparing repeatedly, use Recent Comparisons instead of selecting files each time.

### Auto-detect Works for Most Files
The syntax highlighting auto-detection works for 25+ languages. You rarely need to manually select the language.

### Repository Files Use Relative Paths
For files in your repository, you can use relative paths like `src/main.py` instead of full absolute paths.

### File Selection is Flexible
You can compare:
- Two files in the repository
- Repository file with external file
- Two external files
- Same file at different revisions (use Git commands to export)

### Clear Recent History Periodically
If your Recent Comparisons list gets cluttered, click **Clear History** to start fresh.

## Troubleshooting

### "File not found" Error

**Problem**: PyGitMerge can't find the file you selected.

**Solutions**:
- Check the file path is correct (watch for typos)
- Ensure the file hasn't been moved or deleted
- For relative paths, make sure they're relative to the repository root
- Use absolute paths if you're comparing files outside the repository

### Binary File Warning

**Problem**: "Cannot compare binary file" error appears.

**Explanation**: Text comparison only works for text files. Binary files (images, executables, archives) can't be compared this way.

**Solutions**:
- Verify the file is actually a text file
- Check the file encoding is UTF-8 or ASCII
- Use specialized tools for binary comparison if needed

### No Differences Shown

**Problem**: Comparison view shows files are identical, but you expected differences.

**Solutions**:
- Check if preprocessing options are hiding the differences
  - Disable **Normalize Whitespace** if differences are only in spacing
  - Disable **Normalize Case** if differences are only in capitalization
  - Disable **Remove Comments** if changes are only in comments
- Verify you selected the correct files (check file names carefully)
- Ensure you're comparing different versions (not the same file twice)

### Comparison is Slow

**Problem**: Comparing large files takes a long time.

**Explanation**: Very large files (>10MB) can be slow to compare and display.

**Solutions**:
- Consider comparing smaller sections of the file
- Use command-line diff tools for huge files
- Check if the file is actually binary (large binary files will error)

### Recent Comparisons Not Saving

**Problem**: Recent comparisons list is empty after restarting PyGitMerge.

**Solutions**:
- Ensure you have write permissions for the settings directory
- Check available disk space
- Try **Clear History** and then make a new comparison

### Wrong Language for Comment Removal

**Problem**: Comments aren't being removed, or wrong syntax is used.

**Solutions**:
- Check the file extension matches the content (`.js` for JavaScript, `.py` for Python)
- Manually select the correct language from the **Syntax highlighting** dropdown
- Note: Some files like `.h` are ambiguous (could be C or C++), override if needed

## Related Features

- [Directory Compare](directory-compare.md) - Compare entire directories at once
- [Merge Files](merge-files.md) - Merge two files together
- [Merge Editor](merge-editor.md) - Resolve merge conflicts visually
- [Changes View](changes-view.md) - See what changed in your working directory
- [History](history.md) - Browse file history and compare revisions

## Additional Resources

- See [Settings](settings.md) for configuring compare behavior
- Learn about [Git Commands](git-commands.md) for working with file revisions
- Explore [Word-Level Diff](word-level-merge.md) for fine-grained differences
