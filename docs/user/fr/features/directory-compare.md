# Compare Directories

Le **Compare Directories** feature est un **KILLER FEATURE** ce lets vous compare entire directory trees at once, seeing exactly which fichiers sont identical, modifié, ou unique à each side. Ce powerful tool est **unique à PyGitMerge** - popular tools like VS Code et GitKraken don't offer ce capability.

## Why Directory Compare est Special

Most Git clients can compare individual fichiers, but comparing entire directories est rare. With PyGitMerge's Directory Compare, vous can:
- **Voir hundreds de fichiers at once** dans un tree view
- **Identify differences instantly** avec color-coded status icons
- **Filter by status** à focus sur what matters (modifié fichiers, missing fichiers, etc.)
- **Copy fichiers entre directories** avec un single click
- **View diffs** avec preprocessing options (normalize whitespace/case, remove comments)
- **Get statistics** affichant exactly how many fichiers differ

Ce est invaluable pour:
- Comparing branches before merging
- Verifying migrations ou refactorings
- Synchronizing backup directories
- Finding what changed after pulling updates
- Auditing directory structures

## When à Use Directory Compare

Use ce feature when vous need à:
- **Compare two branches** à voir all changed fichiers
- **Verify un backup** matches votre actuel directory
- **Review un migration** à ensure all fichiers transferred correctly
- **Find missing fichiers** entre two versions
- **Synchronize directories** by copying fichiers entre them
- **Audit differences** entre development et production directories
- **Understand le scope** de modifications before merging

**Note:** Ce compares directory structures sur disk. For Git historique comparisons, voir [Historique](history.md).

## Opening le Directory Compare Dialog

There sont two ways à open Directory Compare:

### From le Tools Menu
1. Go à **Tools → Compare Directories...** (ou appuyez `Ctrl+Shift+Alt+D`)
2. Sélectionnez directories à compare
3. Cliquez **Scan**

### From Context Menu (Future)
*Context menu accès from fichier tree est planned pour un future update.*

## Le Directory Compare Dialog

### Directory Selection

**Left Directory** et **Right Directory**:
- Cliquez le dossier icon 📁 à parcourir pour directories
- Or type/paste directory paths directly
- Directories can be anywhere sur votre system (not just dans le dépôt)
- Dépôt directories can use relative paths

**Swap Button** (⇄):
- Cliquez à swap left et right directories
- Useful if vous picked them dans le wrong order

**Scan Button**:
- Cliquez à start comparing directories
- Shows progress during scan
- Automatically loads results into tree view when complete

### Le Tree View

After scanning, le tree view affiche all fichiers avec their comparison status:

#### Status Icons

| Icon | Status | Meaning |
|------|--------|---------|
| ✓ | **Identical** | Fichiers sont exactly le same (matching content hash) |
| ≠ | **Modified** | Fichiers exist dans both directories but content differs |
| ← | **Only Left** | Fichier exists only dans le left directory |
| → | **Only Right** | Fichier exists only dans le right directory |

**Color coding:**
- ✅ **Green**: Identical fichiers
- 🟡 **Yellow**: Modified fichiers (different content)
- 🔵 **Blue**: Fichiers unique à one side

#### Tree Structure

Le tree view affiche le full directory structure:
- **Folders** sont expandable/collapsible
- **Fichiers** show their status icon
- **Paths** sont shown relative à le selected directories
- **Sorting** est alphabetical within each dossier

### Filter Panneau

Focus sur what matters by filtering le view:

#### Show Identical Fichiers
Shows fichiers ce sont le same dans both directories.

**Use when:**
- You want à verify matching fichiers
- Checking ce critical fichiers sont dans sync
- Getting un complete picture de all fichiers

**Disable when:**
- You only care about differences
- Le directory has thousands de identical fichiers (clutters view)

#### Show Modified Fichiers
Shows fichiers ce exist dans both directories but have different content.

**Use when:**
- Finding fichiers ce changed entre versions
- Reviewing what needs à be merged
- Identifying fichiers à update

**Ce est typically le most important filtre.**

#### Show Only Left
Shows fichiers ce exist only dans le left directory.

**Use when:**
- Finding fichiers ce were deleted from le right directory
- Identifying fichiers ce need à be added à le right side
- Checking pour missing fichiers after un migration

#### Show Only Right
Shows fichiers ce exist only dans le right directory.

**Use when:**
- Finding nouveau fichiers dans le right directory
- Identifying fichiers ce need à be added à le left side
- Seeing what was added since le left version

### Statistics Footer

Real-time statistics update as vous scan et filtre:

| Statistic | Meaning |
|-----------|---------|
| **Total Fichiers** | Total number de fichiers found across both directories |
| **Identical** | Fichiers avec matching content |
| **Modified** | Fichiers ce differ entre directories |
| **Only Left** | Fichiers unique à left directory |
| **Only Right** | Fichiers unique à right directory |

Use statistics à quickly assess le scope de differences.

### Context Menu Actions

Right-click any fichier à accès these actions:

#### View Diff
Opens un side-by-side comparison de le fichier content.

**Available pour:** Modified fichiers (fichiers ce exist dans both directories)

**Features:**
- Full syntax highlighting
- Preprocessing options (normalize whitespace/case, remove comments)
- Word-level diff highlighting
- Navigation controls (next/previous change)

Voir [Compare Fichiers](file-compare.md) pour details sur le diff view.

#### Copy à Right
Copies le left version de le fichier à le right directory, overwriting if it exists.

**Available pour:** Modified fichiers et Only-Left fichiers

**Use when:**
- Synchronizing le right directory à match left
- Restoring fichiers from backup (left) à working directory (right)
- Updating production (right) from staging (left)

**Warning:** Ce overwrites fichiers without confirmation. Be careful!

#### Copy à Left
Copies le right version de le fichier à le left directory, overwriting if it exists.

**Available pour:** Modified fichiers et Only-Right fichiers

**Use when:**
- Synchronizing le left directory à match right
- Backing up nouveau fichiers from working directory (right) à backup (left)
- Pulling production modifications (right) à staging (left)

**Warning:** Ce overwrites fichiers without confirmation. Be careful!

## Common Workflows

### Comparing Two Branches

**Scenario**: You're working sur un feature branche et want à voir all fichiers ce differ from le main branche.

1. Check out le main branche dans un separate working directory (ou use Git worktrees)
2. **Tools → Compare Directories...** (`Ctrl+Shift+Alt+D`)
3. Left Directory: Path à main branche working directory
4. Right Directory: Path à feature branche working directory
5. Cliquez **Scan**
6. Review le **Modified** fichiers (these sont votre modifications)
7. Review **Only Right** fichiers (these sont nouveau fichiers vous added)
8. Right-click modifié fichiers et **View Diff** à voir specific modifications

**Result**: Complete overview de all modifications dans votre feature branche.

### Verifying un Backup

**Scenario**: You backed up votre `src/` directory à `src_backup/` before making modifications. Now vous want à verify what changed.

1. **Tools → Compare Directories...**
2. Left Directory: `src_backup/` (votre backup)
3. Right Directory: `src/` (actuel version)
4. Cliquez **Scan**
5. Statistics show le total modifications
6. **Disable** "Show Identical Fichiers" à focus sur differences
7. Review **Modified** fichiers à voir votre modifications
8. Right-click fichiers et **View Diff** à review modifications
9. If needed, **Copy à Right** à restore specific fichiers from backup

**Result**: Clear understanding de what changed, avec easy restoration.

### Synchronizing Production avec Staging

**Scenario**: You have un staging directory avec updated configuration fichiers, et vous want à synchronize specific fichiers à production.

1. **Tools → Compare Directories...**
2. Left Directory: `staging/config/`
3. Right Directory: `production/config/`
4. Cliquez **Scan**
5. Enable **Show Modified** et **Show Only Left**
6. Disable **Show Identical** (we don't care about matching fichiers)
7. Review which fichiers differ
8. Right-click specific fichiers et **View Diff** à verify modifications sont correct
9. For approved fichiers, **Copy à Right** à update production
10. Statistics confirm all fichiers sont synchronized

**Result**: Production safely updated avec verified modifications from staging.

### Finding Missing Fichiers After Migration

**Scenario**: You migrated code from `old_project/` à `new_project/` et want à ensure no fichiers were missed.

1. **Tools → Compare Directories...**
2. Left Directory: `old_project/src/`
3. Right Directory: `new_project/src/`
4. Cliquez **Scan**
5. Enable **Show Only Left** (fichiers not migrated yet)
6. Disable all other filters
7. Review le **Only Left** fichiers
8. For each missing fichier, decide: copy it over (**Copy à Right**) ou intentionally omit
9. Repeat scan à verify all important fichiers sont migrated

**Result**: Confident ce migration est complete.

### Auditing Directory Structure

**Scenario**: You have two supposedly-identical deployments et want à verify they match.

1. **Tools → Compare Directories...**
2. Left Directory: `deployment_1/`
3. Right Directory: `deployment_2/`
4. Cliquez **Scan**
5. Check **Statistics** - ideally all fichiers should be Identical
6. Enable **Show Modified**, **Show Only Left**, et **Show Only Right**
7. Disable **Show Identical**
8. Any fichiers shown indicate discrepancies entre deployments
9. Investigate differences using **View Diff**

**Result**: Verification ce deployments sont identical, ou identification de discrepancies.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+Alt+D` | Open Compare Directories dialog |
| `Ctrl+R` | Rescan directories (refresh) |
| `Escape` | Close dialog |

Context menu actions don't have shortcuts but can be accessed by right-clicking fichiers.

## Tips et Best Practices

### Disable "Show Identical" pour Large Directories
When comparing directories avec thousands de fichiers, disabling "Show Identical Fichiers" dramatically reduces clutter et speeds up le view.

### Use Statistics à Gauge Scope
Before diving into details, check le statistics footer. If vous voir 500 modifié fichiers, vous know vous have un large change set à review.

### Filter Strategically
Enable only le filters vous need. For example:
- Reviewing modifications? Enable **Show Modified** only.
- Finding missing fichiers? Enable **Show Only Left** ou **Show Only Right**.
- Full audit? Enable all filters.

### View Diff Before Copying
Always **View Diff** before using **Copy à Left/Right**. Make sure vous're copying le right version!

### Copy Actions Are Immediate
**Copy à Left** et **Copy à Right** execute immediately without confirmation. There's no undo, so be careful!

### Use Relative Paths pour Dépôt Directories
For directories inside votre dépôt, relative paths like `src/components/` sont cleaner than absolute paths.

### Scan Can Take Time pour Large Directories
Directories avec thousands de fichiers may take un minute à scan. Be patient - le tool est hashing every fichier pour accurate comparison.

### Tree View Auto-Expands Important Items
Modified et unique fichiers sont automatically expanded dans le tree pour easy accès.

## Troubleshooting

### "Directory not found" Error

**Problem**: PyGitMerge can't find le directory vous selected.

**Solutions**:
- Check le directory chemin est correct
- Ensure le directory hasn't been moved ou deleted
- For relative paths, make sure they're relative à le dépôt root
- Use absolute paths if comparing directories outside le dépôt

### Scan est Very Slow

**Problem**: Scanning directories takes many minutes.

**Explanation**: Large directories avec thousands de fichiers take time à hash et compare.

**Solutions**:
- Ensure vous're not scanning directories avec huge fichiers (videos, archives)
- Consider comparing subdirectories instead de entire project roots
- Check ce votre disk isn't running out de space (slows I/O)
- Close other applications ce might be accessing le directories

### Too Many Fichiers dans View

**Problem**: Thousands de fichiers make le tree view unusable.

**Solutions**:
- Disable **Show Identical** à hide matching fichiers
- Enable only specific filters (**Show Modified** est usually enough)
- Consider comparing smaller subdirectories instead

### Copy Doesn't Work

**Problem**: "Copy à Left" ou "Copy à Right" fails avec permission error.

**Solutions**:
- Ensure vous have écrire permissions dans le target directory
- Check if fichiers sont read-only ou locked by another application
- On Windows, try running PyGitMerge as administrator
- Verify sufficient disk space dans le target directory

### Fichiers Show as Modified But Look Identical

**Problem**: Fichiers sont marked **Modified** (≠) but when vous View Diff, they look le same.

**Possible causes:**
- Line ending differences (CRLF vs LF)
- Trailing whitespace differences
- Invisible characters (BOM, zero-width spaces)

**Solutions**:
- Use **View Diff** avec **Normalize Whitespace** enabled
- Check line ending paramètres dans votre editor
- Use un hex editor à voir invisible characters if needed

### Only Some Fichiers Appear After Scan

**Problem**: You know there sont more fichiers, but they're not shown.

**Solutions**:
- Check votre filtre paramètres - some filters might be disabled
- Ensure filters sont set correctly (enable le ones vous need)
- Try **Show Identical** if fichiers sont le same (they're hidden by default)
- Rescan (`Ctrl+R`) à refresh le view

## Related Features

- [Compare Fichiers](file-compare.md) - Compare individual fichiers avec preprocessing options
- [Merge Fichiers](merge-files.md) - Merge two fichiers together
- [Modifications View](changes-view.md) - Voir what changed dans votre working directory
- [Historique](history.md) - Parcourir fichier historique across commits

## Additional Resources

- Voir [Paramètres](settings.md) pour configuring compare behavior
- Learn about [Commandes Git](git-commands.md) pour branche operations
- Explore [Git Worktrees](https://git-scm.com/docs/git-worktree) pour comparing branches
