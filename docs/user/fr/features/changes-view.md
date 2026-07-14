# Modifications View

Le **Modifications View** est votre command center pour staging et committing modifications. It affiche vous exactly what has changed dans votre dépôt et lets vous prepare commits.

## Overview

Le Modifications View has three main sections:

1. **Unstaged Modifications** - Modified fichiers not yet selected pour commit
2. **Staged Modifications** - Fichiers ready à be committed
3. **Commit Message** - Where vous describe votre modifications

## Understanding Fichier Status

### Status Icons

| Icon | Meaning |
|------|---------|
| **M** (yellow) | Modified - Fichier was changed |
| **M*** (gray) | Modified (timestamp only) - Only timestamp changed, content identical à HEAD |
| **M~** (purple) | Modified (fins de ligne only) - Only fins de ligne changed (conversion CRLF↔LF complète) |
| **Un** (green) | Added - Nouveau fichier being tracked |
| **D** (red) | Deleted - Fichier was removed |
| **R** (blue) | Renamed - Fichier was renamed |
| **?** (gray) | Untracked - Nouveau fichier, not yet added à Git |

### Viewing Modifications

Cliquez sur any fichier à voir le **diff** - un side-by-side comparison affichant:
- Lines removed (highlighted dans red)
- Lines added (highlighted dans green)
- Unchanged context lines

### Timestamp-Only Modifications

Sometimes fichiers appear as modifié dans Git even though only their timestamp changed (content est identical à HEAD). Ce commonly happens avec:
- Fichier sync tools (OneDrive, Dropbox, Google Drive)
- Build tools ce touch fichiers
- Git operations like checkout ou merge

PyGitMerge automatically detects these fichiers et marks them avec **M*** dans gray. You can:

**Filter Timestamp-Only Fichiers:**
- Cliquez **Hide Timestamp-Only** button à hide them from le list
- Cliquez **View All...** à open le fichier list dialog, which also has le filtre option
- Le button text modifications à show le actuel état

**Revert Timestamps:**
- Right-click un fichier marked as **M*** → **Revert Timestamp**
- Or right-click → **Revert All Timestamp-Only Modifications** à bulk revert all at once
- Ce runs `git checkout -- <files>` à restore fichiers à HEAD

> **Note:** Timestamp-only detection uses hash comparison et works asynchronously dans le background pour performance.

### Fins de Ligne-Only Modifications

Fichiers peuvent aussi appear as modifié when only les fins de ligne changed (conversion CRLF↔LF). Ce commonly happens when:
- Working across Windows et Linux/macOS
- Configuring Git's `core.autocrlf` setting
- Using editors avec different fins de ligne defaults

PyGitMerge detects **complete** fins de ligne conversions (where all lines consistently use CRLF ou LF) et marks them avec **M~** dans purple. Partial ou inconsistent fins de ligne modifications sont shown as regular modifications.

**Filter Fins de Ligne-Only Fichiers:**
- Cliquez **Ignorer les Fins de Ligne** button à hide them from le list
- Dans le Fichiers tab, use le **Modifiés (ign. Fins Ligne)** filtre option
- Combine avec timestamp filtre using **Modifiés (ign. Timestamps + Fins Ligne)**

> **Note:** Only fichiers avec consistent fins de ligne (all CRLF ou all LF dans both versions) sont marked as fins-de-ligne-only. Mixed fins de ligne sont treated as regular modifications.

## Staging Fichiers

Staging tells Git which modifications should go into le next commit.

### Stage Individual Fichiers
- Check le box next à un fichier, ou
- Right-click → **Stage Fichier**

### Stage All Fichiers
- Cliquez **Stage All** button, ou
- Use `Ctrl+A` when focus est sur Unstaged Modifications

### Stage Part de un Fichier
For fine-grained control:
1. Cliquez sur le fichier à view its diff
2. Sélectionnez specific lines ou hunks
3. Right-click → **Stage Selection**

Ce lets vous commit only some modifications from un fichier.

## Unstaging Fichiers

Changed votre mind? Move fichiers back à Unstaged:

- Uncheck le box next à un staged fichier
- Right-click → **Unstage Fichier**
- Cliquez **Unstage All** à unstage everything

## Context Menu Actions

Right-click sur un fichier pour more options:

| Action | Description |
|--------|-------------|
| **View Fichier Comparison...** | Open side-by-side comparison dialog (voir below) |
| **Stage/Unstage** | Move fichier entre sections |
| **Compare avec HEAD** | Show diff vs last commit |
| **Compare avec Staged** | Show diff vs staged version |
| **Compare avec Branche/Commit...** | Compare avec any branche ou commit |
| **View Fichier Content** | Voir le full fichier (not diff) |
| **Open dans Editor** | Open fichier dans votre default editor |
| **Revert Timestamp** | Restore fichier à HEAD (only pour timestamp-only modifications) |
| **Revert All Timestamp-Only Modifications** | Bulk revert all fichiers avec only timestamp modifications |
| **Discard Modifications** | Revert à last committed version |
| **Ignore Fichier** | Add à .gitignore (untracked fichiers only) |

## Fichier Comparison Dialog

For modifié, added, ou deleted fichiers, select **View Fichier Comparison...** from le context menu à open un dedicated comparison dialog.

### Side-by-Side View

For **modifié** fichiers, le dialog affiche:

| Left Panneau | Right Panneau |
|------------|-------------|
| **HEAD** - Last committed version | **Working Directory** - Current fichier |
| Red header indicating "old" version | Green header indicating "nouveau" version |

**Features:**
- **Synchronized scrolling** - Both panels scroll together
- **Diff highlighting** - Changed lines sont color-coded:
  - Green background: Lines added
  - Red background: Lines removed
  - Yellow/Violet background: Lines modifié
- **Syntax highlighting** - Code est highlighted based sur fichier type
- **Theme support** - Colors adapt à Light et Dark system themes

### Single Panneau View

- **Added fichiers**: Shows le nouveau fichier content avec green header
- **Deleted fichiers**: Shows le last committed version avec red header

## Large Changesets

When viewing commits ou diffs avec many changed fichiers (typically more than 100 fichiers), un **Fichier List Dialog** opens automatically instead de affichant all fichiers inline.

### Fichier List Dialog Features

- **Sortable columns** - Cliquez column headers à sort by name, status, ou chemin
- **Search filtre** - Quickly find fichiers by typing dans le recherche box
- **Insignificant modifications filtres** - Toggle **Ignorer les Timestamps** ou **Ignorer les Fins de Ligne** à filtre fichiers avec only timestamp ou fins de ligne modifications (unstaged mode only)
- **Fichier count** - Shows total number de changed fichiers
- **Status grouping** - Fichiers sont grouped by status (Added, Modified, Deleted, Renamed)

### Navigation

- **Double-click** any fichier à open le comparison dialog
- **Keyboard navigation** - Use arrow keys à navigate, Enter à open
- Fichiers show their full chemin pour easy identification dans large projects

Ce feature prevents le UI from becoming slow when dealing avec large merges, releases, ou bulk operations.

## Writing Commit Messages

Good commit messages make votre historique useful.

### Structure

```
Short summary (50 chars or less)

Longer description if needed. Explain what and why,
not how (the code shows how). Wrap at 72 characters.
```

### Tips

- Use present tense: "Add feature" not "Added feature"
- Be specific: "Fix login button crash sur iOS" not "Fix bug"
- Explain why if not obvious from le modifications

## Making un Commit

1. **Stage votre fichiers** - Check le boxes
2. **Write votre message** - In le commit message box
3. **Cliquez Commit** - Or press `Ctrl+Enter`

Your modifications sont now saved dans Git historique!

## Discarding Modifications

> **Warning:** Discarding modifications cannot be undone!

To throw away modifications et restore le last committed version:

1. Right-click le fichier
2. Sélectionnez **Discard Modifications**
3. Confirm le action

Ce permanently deletes votre modifications à ce fichier.

## Working avec Untracked Fichiers

Nouveau fichiers Git doesn't know about show as "Untracked."

To start tracking:
1. Stage le fichier (check its box)
2. Commit

To ignore (never track):
1. Right-click → **Add à .gitignore**
2. Choose le ignore pattern

## Refreshing le View

Le Modifications View updates automatically when:
- You make modifications dans votre editor
- You basculer branches
- External programs modify fichiers

To manually refresh: **View → Refresh** ou `F5`

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Commit staged modifications |
| `Ctrl+A` | Stage all fichiers |
| `F5` | Refresh view |

## Tips

### Review Before Committing
Always check le diff before committing. Make sure vous're not including debug code, passwords, ou unintended modifications.

### Commit Related Modifications Together
Each commit should be un logical unit. Don't mix unrelated modifications.

### Don't Commit Broken Code
Make sure votre code at least compiles/runs before committing.

## Next Steps

- Learn about [commits](../concepts/commits.md) dans detail
- Explore [keyboard shortcuts](../keyboard-shortcuts.md)
- Use [remise](stash.md) à save travail temporarily
