# Troubleshooting Common Issues

Ce guide covers common problems et their solutions.

## Dépôt Issues

### "Not un Git Dépôt"

**Problem:** PyGitMerge says le dossier est not un Git dépôt.

**Solutions:**
1. Make sure vous selected le correct dossier
2. Check if le dossier contient un `.git` subfolder
3. If nouveau project: **Fichier → Initialiser un dépôt** à create one

### "Dépôt Corrupted"

**Problem:** Git reports corruption ou missing objects.

**Solutions:**
1. Try running `git fsck` dans terminal à identify issues
2. If vous have un distant, clone fresh et copy uncommitted modifications
3. Check if `.git` dossier was accidentally modifié

## Commit Issues

### "Nothing à Commit"

**Problem:** No modifications show up even though vous made modifications.

**Solutions:**
1. Make sure vous saved le fichiers dans votre editor
2. Cliquez **Refresh** (`F5`) à update le view
3. Check if fichiers sont dans `.gitignore`
4. Verify vous're dans le correct dépôt

### "Commit Failed - Pre-commit Hook"

**Problem:** Un pre-commit hook rejected votre commit.

**Solutions:**
1. Read le hook's error message
2. Fix le issues it identifies (often linting/formatting)
3. Try committing again

### "Author Identity Unknown"

**Problem:** Git doesn't know who vous sont.

**Solutions:**
1. Go à **Preferences → Git Configuration**
2. Enter votre name et email
3. Try committing again

## Branche Issues

### "Cannot Switch Branche - Uncommitted Modifications"

**Problem:** Git won't let vous basculer branches.

**Solutions:**
1. **Commit** votre modifications if they're ready
2. **Remise** votre modifications if they're not ready
3. **Discard** modifications if vous don't need them

### "Cannot Delete Branche - Currently Checked Out"

**Problem:** You're trying à delete le branche vous're sur.

**Solution:** Switch à un different branche premier, then delete.

### "Branche Already Exists"

**Problem:** Trying à create un branche avec un name ce's taken.

**Solutions:**
1. Choose un different name
2. Delete le existant branche if it's no longer needed

## Push/Pull Issues

### "Push Rejected - Non-Fast-Forward"

**Problem:** Distant has commits vous don't have.

**Solutions:**
1. **Pull** premier à get distant modifications
2. Resolve any conflicts
3. **Push** again

### "Authentication Failed"

**Problem:** Credentials were rejected.

**Solutions:**
1. Verify votre username et password/token
2. For GitHub: Use personal accès token, not password
3. Check if token has required permissions
4. Regenerate token if expired

### "Dépôt Not Found"

**Problem:** Cannot connect à distant dépôt.

**Solutions:**
1. Check if le URL est correct
2. Verify vous have accès à le dépôt
3. Check votre internet connection
4. For private repos: Ensure authentication est set up

### "Connection Timeout"

**Problem:** Cannot reach le distant server.

**Solutions:**
1. Check votre internet connection
2. Verify le server est available
3. Check if vous're behind un proxy/firewall

## Merge Issues

### "Merge Conflict"

**Problem:** Git can't automatically combine modifications.

**Solution:** Use le [Merge Editor](../features/merge-editor.md) à resolve conflicts manually.

### "Automatic Merge Failed"

**Problem:** Merge started but has conflicts.

**Solutions:**
1. Resolve conflicts dans le Merge Editor
2. Complete le merge avec un commit
3. Or abort le merge if needed

### "Cannot Merge - Uncommitted Modifications"

**Problem:** You have uncommitted modifications ce would be overwritten.

**Solutions:**
1. **Commit** votre modifications premier
2. **Remise** votre modifications
3. Then perform le merge

## Remise Issues

### "Cannot Apply Remise - Conflict"

**Problem:** Remise conflicts avec actuel modifications.

**Solution:** Resolve conflicts dans le Merge Editor after applying.

### "Remise Not Found"

**Problem:** Le remise vous're trying à accès doesn't exist.

**Solutions:**
1. Refresh le remise list
2. Check if vous already applied et dropped it

## Performance Issues

### "Application est Slow"

**Problem:** PyGitMerge feels sluggish.

**Solutions:**
1. Very large dépôts take longer - be patient
2. Close unused tabs/panels
3. Check if antivirus est scanning
4. Ensure sufficient disk space

### "Out de Memory"

**Problem:** Application crashes ou freezes sur large operations.

**Solutions:**
1. Close other applications
2. For very large repos: Try command-line Git pour specific operations
3. Split large commits into smaller ones

## Fichier Issues

### "Fichier est Too Large"

**Problem:** Git refuses à add un very large fichier.

**Solutions:**
1. Check if le fichier should be dans `.gitignore`
2. Consider using Git LFS pour large fichiers
3. Compress le fichier if possible

### "Binary Fichier Changed"

**Problem:** Can't voir diff pour binary fichiers.

**Explanation:** Git can't show text diffs pour binaries (images, PDFs, etc.). Le change est recorded, but vous can only voir ce le fichier changed, not how.

### "Fichiers Show as Modified But Nothing Changed"

**Problem:** Fichiers appear modifié (yellow **M** icon) but le diff affiche no modifications ou le fichier content est identical à HEAD.

**Cause:** Only le fichier's timestamp changed, not its content. Ce commonly happens avec:
- Fichier sync tools (OneDrive, Dropbox, Google Drive)
- Build tools ce "touch" fichiers
- Git operations like checkout ou merge

**Solutions:**
1. PyGitMerge automatically detects these as **M*** (gray) dans le Modifications View
2. Use le **Hide Timestamp-Only** filtre à hide them from le list
3. Right-click → **Revert Timestamp** à restore le fichier à HEAD
4. Or right-click → **Revert All Timestamp-Only Modifications** pour bulk revert

> **Note:** Ce est harmless - vous can safely stage et commit these fichiers, ou revert them à clean up votre status.

## Getting More Help

### Check le Logs

1. Go à **Preferences → Advanced**
2. Cliquez **Open Logs Dossier**
3. Review recent log fichiers pour error details

### Report un Issue

If vous can't solve le problem:
1. **Help → Report Issue**
2. Include:
   - What vous were trying à do
   - What happened instead
   - Steps à reproduce
   - Log fichiers if relevant

## Next Steps

- Parcourir le [User Guide](../index.md) pour feature documentation
- Check [Getting Started](../getting-started.md) pour basics
- Review [keyboard shortcuts](../keyboard-shortcuts.md) pour efficient workflow
