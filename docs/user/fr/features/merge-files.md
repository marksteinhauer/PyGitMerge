# Merge Fichiers

Le **Merge Fichiers** feature lets vous merge any two fichiers, whether they're dans votre Git dépôt ou not. Ce est perfect pour combining configuration fichiers, merging backups, ou consolidating modifications from different sources.

## When à Use Merge Fichiers

Use ce feature when vous need à:
- **Merge two config fichiers** from different projects
- **Combine un backup** avec votre actuel version
- **Consolidate modifications** from multiple sources
- **Resolve conflicts** outside de Git operations
- **Merge fichiers not tracked by Git** (like generated fichiers ou downloads)

**Note:** For Git merge conflicts, le [Merge Editor](merge-editor.md) opens automatically. Ce feature est pour merging fichiers manually.

## Opening le Merge Fichiers Dialog

There sont three ways à start merging fichiers:

### From le Tools Menu
1. Go à **Tools → Merge Fichiers...** (ou appuyez `Ctrl+Shift+M`)
2. Sélectionnez votre fichiers dans le dialog
3. Cliquez **Start Merge**

### From le Fichier Tree (Single Fichier)
1. Right-click any fichier dans le fichier tree
2. Sélectionnez **Merge avec Another Fichier...**
3. Choose le second fichier à merge avec
4. Cliquez **Start Merge**

### From le Fichier Tree (Two Fichiers)
1. Sélectionnez two fichiers using `Ctrl+Click`
2. Right-click sur le selection
3. Sélectionnez **Merge Selected Fichiers...**
4. Cliquez **Start Merge** (fichiers sont pre-filled)

## Le Merge Fichiers Dialog

### Selecting Fichiers

**Left Fichier** et **Right Fichier**:
- Cliquez le dossier icon 📁 à parcourir pour fichiers
- Or type/paste fichier paths directly
- Fichiers can be anywhere sur votre system (not just dans le dépôt)

**Swap Button** (⇄):
- Cliquez à swap left et right fichiers
- Useful if vous picked them dans le wrong order

### Merge Strategy

Choose how PyGitMerge should merge le fichiers:

#### 2-Way Merge (Default)
Merges le two fichiers directly without un common base.

**Use when:**
- You don't have un common ancestor fichier
- You're merging independent fichiers
- Most config fichier merges

#### 3-Way Merge (avec base fichier)
Uses un common ancestor fichier pour better conflict detection.

**Use when:**
- You have le original fichier both versions came from
- You want more accurate conflict detection
- Merging different versions de le same fichier

**Base Fichier**: When 3-Way est selected, vous can choose le common ancestor fichier. Ce helps PyGitMerge understand which modifications came from which side.

## Le Merge Process

After clicking **Start Merge**, le [Merge Editor](merge-editor.md) opens avec votre fichiers loaded:

### Le Three-Panneau Layout

**Left Panneau**: Your left fichier (incoming version)
**Panneau central**: Le merged result vous're building
**Right Panneau**: Your right fichier (actuel version)

### Resolving Differences

Use le Merge Editor's tools à combine le fichiers:

| Control | Action |
|---------|--------|
| **Accept Left** (`Alt+Left`) | Use le left version pour ce change |
| **Accept Right** (`Alt+Right`) | Use le right version pour ce change |
| **Accept Both** (`Alt+B`) | Include both versions |
| **Manual Modifier** | Type directly à create custom resolution |

Voir [Merge Editor](merge-editor.md) pour complete details sur using le merge interface.

## Saving Your Merged Result

After merging, click **Save Result...** dans le toolbar. Le **Save Merge Result** dialog appears avec options:

### Save Destinations

Choisissez où enregistrer votre merged result:

#### Overwrite Left Fichier
Replaces le left fichier avec votre merged result.

**Use when:**
- Le left fichier should become le final version
- You want à update le incoming fichier

**Backup**: Automatically crée un backup before overwriting (enabled by default)

#### Overwrite Right Fichier
Replaces le right fichier avec votre merged result.

**Use when:**
- Le right fichier should become le final version
- You want à update votre actuel fichier

**Backup**: Automatically crée un backup before overwriting (enabled by default)

#### Save à Nouveau Fichier (Default)
Saves le merged result à un nouveau fichier, leaving originals untouched.

**Use when:**
- You want à keep both original fichiers
- You're experimenting avec le merge
- You need à review before replacing

Cliquez le dossier icon 📁 à choose où à save le nouveau fichier.

#### Copy à Clipboard
Copies le merged result à votre clipboard without saving un fichier.

**Use when:**
- You want à paste le result elsewhere
- You need à process le result further
- You're merging snippets pour comparison

### Backup Option

When overwriting fichiers, le **Create backup before overwriting** checkbox est enabled (checked by default).

**Backup format**: `filename.ext.backup-YYYYMMDD-HHMMSS`

**Example**: Overwriting `config.json` sur February 3rd at 14:30:52 crée:
```
config.json.backup-20260203-143052
```

Le backup contient le original fichier's complete content before merging.

### Preview

Le preview pane affiche le premier 20 lines de votre merged result, so vous can verify before saving.

**Statistics** show:
- Total lines
- Total characters
- Helps vous check if le merge looks correct

## Common Workflows

### Merging Configuration Fichiers

**Scenario**: You have `config.json` from production et `config.local.json` from development. You want à merge them into un nouveau `config.merged.json`.

1. **Tools → Merge Fichiers...** (`Ctrl+Shift+M`)
2. Sélectionnez `config.json` (left) et `config.local.json` (right)
3. Keep **2-Way Merge** selected (no base fichier needed)
4. Cliquez **Start Merge**
5. In le Merge Editor:
   - Use **Accept Left** pour production paramètres
   - Use **Accept Right** pour development paramètres
   - Manually modifier any conflicts
6. Cliquez **Save Result...**
7. Choose **Save à Nouveau Fichier**
8. Enter `config.merged.json`
9. Cliquez **Save**

**Result**: `config.merged.json` contient le best de both fichiers.

### Updating un Fichier from Backup

**Scenario**: You made modifications à `script.py`, but want à merge dans some parts from votre backup `script.py.backup`.

1. Right-click `script.py` dans le fichier tree
2. Sélectionnez **Merge avec Another Fichier...**
3. Parcourir à `script.py.backup`
4. Cliquez **Start Merge**
5. In le Merge Editor:
   - Use **Accept Right** pour votre actuel modifications
   - Use **Accept Left** pour backup sections vous want à restore
6. Cliquez **Save Result...**
7. Choose **Overwrite Right Fichier** (updates `script.py`)
8. Ensure **Create backup** est checked
9. Cliquez **Save**

**Result**: `script.py` est updated avec selected backup content. Le previous version est saved as `script.py.backup-[timestamp]`.

### Combining Two Versions

**Scenario**: Two team members edited `README.md` separately. You have both versions et need à combine them.

1. Sélectionnez both fichiers dans le fichier tree (`Ctrl+Click`)
2. Right-click → **Merge Selected Fichiers...**
3. If vous have le original `README.md`, select **3-Way Merge** et choose it as le base fichier
4. Cliquez **Start Merge**
5. In le Merge Editor:
   - Review each change
   - Use **Accept Both** où both added unique content
   - Manually resolve overlapping modifications
6. Cliquez **Save Result...**
7. Choose **Save à Nouveau Fichier**
8. Name it `README-merged.md`
9. Review et rename à `README.md` when satisfied

**Result**: Un combined README avec contributions from both versions.

### Quick Clipboard Merge

**Scenario**: You have content dans un fichier et some text dans votre clipboard ce vous want à merge together without creating un fichier.

1. **Tools → Merge Fichiers...**
2. Sélectionnez votre fichier as le left fichier
3. For le right fichier, paste le clipboard content into un temporary fichier et select it
4. Cliquez **Start Merge**
5. Combine as needed dans le Merge Editor
6. Cliquez **Save Result...**
7. Choose **Copy à Clipboard**
8. Cliquez **Save**

**Result**: Le merged result est dans votre clipboard, ready à paste anywhere.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+M` | Open Merge Fichiers dialog |
| `Alt+Left` | Accept left change dans editor |
| `Alt+Right` | Accept right change dans editor |
| `Alt+B` | Accept both modifications |
| `Ctrl+[` | Previous change |
| `Ctrl+]` | Next change |

Voir [Merge Editor](merge-editor.md) pour complete keyboard shortcuts during merging.

## Tips et Best Practices

### Always Use Backups When Overwriting
Le backup option est enabled by default pour good reason. If something goes wrong, vous can restore from `filename.backup-[timestamp]`.

### Use 3-Way Merge When Possible
If vous have le common ancestor fichier, use 3-Way Merge. It provides better conflict detection et makes merging easier.

### Preview Before Saving
Always check le preview pane before clicking Save. Make sure le line count et content look reasonable.

### Save à Nouveau Fichier First
When unsure, save à un nouveau fichier premier. Review it, then manually replace le original if satisfied.

### Use Descriptive Filenames
When creating nouveau fichiers, use clear names like `config-merged.json` ou `script-combined.py` so vous remember what they sont.

### Keep Backups Organized
Backup fichiers accumulate over time. Periodically clean up old `.backup-*` fichiers vous no longer need.

## Troubleshooting

### "Fichier not found" Error

**Problem**: PyGitMerge can't find le fichier vous selected.

**Solutions**:
- Check le fichier chemin est correct
- Ensure le fichier hasn't been moved ou deleted
- For relative paths, make sure they're relative à le dépôt root

### Fichiers Won't Merge

**Problem**: Le merge editor affiche no differences ou appears vide.

**Solutions**:
- Check if both fichiers sont identical (nothing à merge)
- Verify fichiers contain text (not binary data)
- Ensure fichiers sont dans un supported encoding (UTF-8 recommended)

### Backup Not Created

**Problem**: No backup fichier appears after overwriting.

**Solutions**:
- Ensure "Create backup before overwriting" was checked
- Check pour permission issues dans le target directory
- Look pour le backup fichier avec pattern `filename.backup-YYYYMMDD-HHMMSS`

### Modifications Lost After Merge

**Problem**: Your carefully merged content est gone.

**Solutions**:
- Check pour backup fichiers (`*.backup-*`) dans le same directory
- Le backup contient le original pre-merge content
- Restore from backup et try merging again

### Can't Save à Nouveau Fichier

**Problem**: "Permission denied" ou similar error when saving à nouveau fichier.

**Solutions**:
- Ensure vous have écrire permissions dans le target directory
- Check if another program has le fichier open
- Try saving à un different location premier

## Related Features

- [Merge Editor](merge-editor.md) - Le visual merge interface
- [Word-Level Merge](word-level-merge.md) - Fine-grained merging within lines
- [Historique](history.md) - View fichier historique à find good merge candidates

## Additional Resources

- Voir [Paramètres](settings.md) pour configuring merge behavior
- Learn about [Commandes Git](git-commands.md) pour Git-based merges
- Explore [Modifications View](changes-view.md) pour understanding differences
