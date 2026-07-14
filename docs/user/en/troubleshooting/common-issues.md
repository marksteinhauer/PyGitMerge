# Troubleshooting Common Issues

This guide covers common problems and their solutions.

## Repository Issues

### "Not a Git Repository"

**Problem:** PyGitMerge says the folder is not a Git repository.

**Solutions:**
1. Make sure you selected the correct folder
2. Check if the folder contains a `.git` subfolder
3. If new project: **File → Initialize Repository** to create one

### "Repository Corrupted"

**Problem:** Git reports corruption or missing objects.

**Solutions:**
1. Try running `git fsck` in terminal to identify issues
2. If you have a remote, clone fresh and copy uncommitted changes
3. Check if `.git` folder was accidentally modified

## Commit Issues

### "Nothing to Commit"

**Problem:** No changes show up even though you made changes.

**Solutions:**
1. Make sure you saved the files in your editor
2. Click **Refresh** (`F5`) to update the view
3. Check if files are in `.gitignore`
4. Verify you're in the correct repository

### "Commit Failed - Pre-commit Hook"

**Problem:** A pre-commit hook rejected your commit.

**Solutions:**
1. Read the hook's error message
2. Fix the issues it identifies (often linting/formatting)
3. Try committing again

### "Author Identity Unknown"

**Problem:** Git doesn't know who you are.

**Solutions:**
1. Go to **Preferences → Git Configuration**
2. Enter your name and email
3. Try committing again

## Branch Issues

### "Cannot Switch Branch - Uncommitted Changes"

**Problem:** Git won't let you switch branches.

**Solutions:**
1. **Commit** your changes if they're ready
2. **Stash** your changes if they're not ready
3. **Discard** changes if you don't need them

### "Cannot Delete Branch - Currently Checked Out"

**Problem:** You're trying to delete the branch you're on.

**Solution:** Switch to a different branch first, then delete.

### "Branch Already Exists"

**Problem:** Trying to create a branch with a name that's taken.

**Solutions:**
1. Choose a different name
2. Delete the existing branch if it's no longer needed

## Push/Pull Issues

### "Push Rejected - Non-Fast-Forward"

**Problem:** Remote has commits you don't have.

**Solutions:**
1. **Pull** first to get remote changes
2. Resolve any conflicts
3. **Push** again

### "Authentication Failed"

**Problem:** Credentials were rejected.

**Solutions:**
1. Verify your username and password/token
2. For GitHub: Use personal access token, not password
3. Check if token has required permissions
4. Regenerate token if expired

### "Repository Not Found"

**Problem:** Cannot connect to remote repository.

**Solutions:**
1. Check if the URL is correct
2. Verify you have access to the repository
3. Check your internet connection
4. For private repos: Ensure authentication is set up

### "Connection Timeout"

**Problem:** Cannot reach the remote server.

**Solutions:**
1. Check your internet connection
2. Verify the server is available
3. Check if you're behind a proxy/firewall

## Merge Issues

### "Merge Conflict"

**Problem:** Git can't automatically combine changes.

**Solution:** Use the [Merge Editor](../features/merge-editor.md) to resolve conflicts manually.

### "Automatic Merge Failed"

**Problem:** Merge started but has conflicts.

**Solutions:**
1. Resolve conflicts in the Merge Editor
2. Complete the merge with a commit
3. Or abort the merge if needed

### "Cannot Merge - Uncommitted Changes"

**Problem:** You have uncommitted changes that would be overwritten.

**Solutions:**
1. **Commit** your changes first
2. **Stash** your changes
3. Then perform the merge

## Stash Issues

### "Cannot Apply Stash - Conflict"

**Problem:** Stash conflicts with current changes.

**Solution:** Resolve conflicts in the Merge Editor after applying.

### "Stash Not Found"

**Problem:** The stash you're trying to access doesn't exist.

**Solutions:**
1. Refresh the stash list
2. Check if you already applied and dropped it

## Performance Issues

### "Application is Slow"

**Problem:** PyGitMerge feels sluggish.

**Solutions:**
1. Very large repositories take longer - be patient
2. Close unused tabs/panels
3. Check if antivirus is scanning
4. Ensure sufficient disk space

### "Out of Memory"

**Problem:** Application crashes or freezes on large operations.

**Solutions:**
1. Close other applications
2. For very large repos: Try command-line Git for specific operations
3. Split large commits into smaller ones

## File Issues

### "File is Too Large"

**Problem:** Git refuses to add a very large file.

**Solutions:**
1. Check if the file should be in `.gitignore`
2. Consider using Git LFS for large files
3. Compress the file if possible

### "Binary File Changed"

**Problem:** Can't see diff for binary files.

**Explanation:** Git can't show text diffs for binaries (images, PDFs, etc.). The change is recorded, but you can only see that the file changed, not how.

### "Files Show as Modified But Nothing Changed"

**Problem:** Files appear modified (yellow **M** icon) but the diff shows no changes or the file content is identical to HEAD.

**Cause:** Only the file's timestamp changed, not its content. This commonly happens with:
- File sync tools (OneDrive, Dropbox, Google Drive)
- Build tools that "touch" files
- Git operations like checkout or merge

**Solutions:**
1. PyGitMerge automatically detects these as **M*** (gray) in the Changes View
2. Use the **Hide Timestamp-Only** filter to hide them from the list
3. Right-click → **Revert Timestamp** to restore the file to HEAD
4. Or right-click → **Revert All Timestamp-Only Changes** for bulk revert

> **Note:** This is harmless - you can safely stage and commit these files, or revert them to clean up your status.

## Getting More Help

### Check the Logs

1. Go to **Preferences → Advanced**
2. Click **Open Logs Folder**
3. Review recent log files for error details

### Report an Issue

If you can't solve the problem:
1. **Help → Report Issue**
2. Include:
   - What you were trying to do
   - What happened instead
   - Steps to reproduce
   - Log files if relevant

## Next Steps

- Browse the [User Guide](../index.md) for feature documentation
- Check [Getting Started](../getting-started.md) for basics
- Review [keyboard shortcuts](../keyboard-shortcuts.md) for efficient workflow
