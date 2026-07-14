# Fichier Historique Explorer

Le **Fichier Historique Explorer** lets vous view le complete historique de un single fichier, voir how it changed over time, compare different versions, et restore previous versions.

---

## Overview

Le Fichier Historique Explorer affiche:
- **Timeline** de all commits ce modifié le fichier
- **Diff preview** affichant what changed dans each commit
- **Filters** à narrow down commits by date, author, type, ou message
- **Pin & Compare** à compare any two versions
- **Restore** à bring back previous versions
- **Side-by-Side Diff** pour detailed comparison

---

## Opening Fichier Historique

There sont **three ways** à open Fichier Historique pour un fichier:

### Method 1: From Onglet Fichiers (Recommended)
1. Go à le **Fichiers** onglet
2. **Right-click** sur any fichier dans le tree
3. Sélectionnez **"📜 View Fichier Historique..."**
4. Or select un fichier et press **`Ctrl+H`**

### Method 2: From Onglet Historique
1. Go à le **Historique** onglet
2. **Right-click** sur any fichier dans le commit's fichier list
3. Sélectionnez **"📜 View Fichier Historique..."**

### Method 3: From Onglet Modifications
1. Go à le **Modifications** onglet
2. **Right-click** sur any changed fichier
3. Sélectionnez **"📜 View Fichier Historique..."**

---

## Comprendre l'interface

Le Fichier Historique dialog has **three main zones**:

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

### Left Panneau: Commit Timeline
Shows all commits ce modifié le fichier, avec:
- **Icon** indicating commit type (✨ Feature, 🐛 Bugfix, etc.)
- **Short SHA** (premier 7 characters)
- **Commit message** (premier line)
- **Author** et **relative date** (e.g., "2 hours ago")
- **Stats**: lines added (+) et deleted (-)
- **📍/📌 Pin button** à mark un version pour comparison
- **Δ Compare button** à compare avec pinned version

### Right Panneau: Diff Preview
Shows what changed dans le selected commit:
- **Unified diff format** (like `git diff`)
- **Syntax highlighting**:
  - Green background = added lines (`+`)
  - Red background = deleted lines (`-`)
  - Gray background = diff headers (`@@`)
  - Blue bold = fichier paths (`---`, `+++`)
- **Action buttons**:
  - **📊 Side-by-Side Diff**: Open detailed comparison dialog
  - **Compare avec Pinned**: Compare avec pinned version
  - **Restore Ce Version**: Restore fichier à ce version

### Bottom: Barre d'état
Shows commit count et date range: `"42 commits | 2025-12-01 to 2026-02-05"`

---

## Basic Usage

### Viewing un Commit's Modifications

1. **Cliquez sur any commit** dans le timeline
2. Le diff preview updates à show what changed
3. Scroll through le diff à voir all modifications

**What vous voir:**
- Lines ce were **added** sont shown avec `+` et green background
- Lines ce were **deleted** sont shown avec `-` et red background
- Unchanged lines (context) have no special marking

### Understanding Commit Types

Commits sont automatically classified by their message:

| Icon | Type | Examples |
|------|------|----------|
| ✨ | **Feature** | feat:, add, implement, nouveau |
| 🐛 | **Bugfix** | fix:, bug, hotfix, patch |
| ♻️ | **Refactor** | refactor:, restructure, reorganize |
| 📝 | **Docs** | docs:, documentation, comment |
| 🎨 | **Style** | style:, format, prettier |
| ✅ | **Test** | test:, tests, spec |
| 🔧 | **Chore** | chore:, build, deps |
| 🔀 | **Merge** | Merge pull request, Merge branche |
| ⏪ | **Revert** | revert:, rollback |
| 🎉 | **Initial** | Initial commit |

---

## Advanced Features

### 1. Filtering Commits

Use le toolbar filters à narrow down commits:

#### Search Filter
- Type dans le **Search** box à filtre by commit message
- Example: Type "login" à find all commits mentioning "login"
- Case-insensitive, real-time filtering

#### Author Filter
- Cliquez **Author** dropdown
- Sélectionnez un specific author ou "All Authors"
- Shows only commits by ce author

#### Commit Type Filter
- Cliquez **Type** dropdown
- Sélectionnez un commit type (Feature, Bugfix, etc.)
- Shows only commits de ce type

#### Follow Renames
- **Checked (default)**: Tracks fichier across renames
  - If `user.py` was renamed from `person.py`, vous voir le full historique
- **Unchecked**: Stops at rename boundary
  - Only affiche historique after le rename

#### Clear Filters
- Cliquez **"Clear Filters"** button à reset all filters
- Returns à full historique view

---

### 2. Pin & Compare Workflow

Compare any two versions de le fichier:

#### Step 1: Pin un Version
1. Find le **older version** vous want à compare
2. Cliquez le **📍 pin button** sur ce commit
3. Le background turns **yellow**
4. Le button modifications à **📌** (pinned)

#### Step 2: Compare
1. Scroll à un **different commit** (usually newer)
2. Cliquez le **Δ Compare button** sur ce commit
3. **OR** select le commit et click **"Compare avec Pinned"** dans le header

#### Step 3: View Comparison
Le diff preview now affiche:
```
Comparing:
  FROM: abc1234 feat: Old version
  TO:   def5678 feat: New version

diff --git a/file.py b/file.py
...
```

Ce affiche **all modifications entre le two versions**, not just what changed dans one commit.

#### Unpin
- Cliquez le **📌** button again à unpin
- Returns à normal "commit vs parent" view

---

### 3. Side-by-Side Diff Dialog

For un more detailed comparison, use le Side-by-Side Diff:

1. Sélectionnez un commit dans le timeline
2. Cliquez **"📊 Side-by-Side Diff"** button
3. Un **nouveau dialog opens** affichant:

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
- **Left panneau**: Parent version (before ce commit)
- **Right panneau**: Ce commit (after modifications)
- **Synchronized scrolling**: Both panels scroll together
- **Syntax highlighting**: Code est highlighted (not just +/- markers)
- **Change navigation**: Use Previous/Next buttons à jump entre modifications
- **Color coding**:
  - Red background = deleted lines (left panneau)
  - Green background = added lines (right panneau)
  - Yellow background = modifié lines

**Keyboard Shortcuts:**
- `F7` = Next change
- `Shift+F7` = Previous change
- `Esc` = Close dialog

---

### 4. Restoring un Previous Version

Restore le fichier à any historical version:

#### Step 1: Sélectionnez Version
1. Find le commit avec le version vous want
2. Cliquez sur it dans le timeline à select

#### Step 2: Restore
1. Cliquez **"Restore Ce Version"** button
2. Un **confirmation dialog** appears affichant:
   - Commit SHA et message
   - Author et date
   - **Warning**: Ce va overwrite votre working directory fichier

#### Step 3: Confirm
1. Review le information carefully
2. Cliquez **"Yes"** à proceed, ou **"No"** à cancel

#### Step 4: Result
If successful:
- Le fichier dans votre working directory est **replaced** avec le old version
- Le restored fichier est **automatically staged** (ready à commit)
- You voir un success message
- **Next step**: Commit le change when ready

**⚠️ Important Notes:**
- Ce **overwrites** votre actuel fichier
- Modifications sont **staged** automatically
- You can **undo** avec `git reset HEAD <file>` if needed
- Remember à **commit** le restored version

---

## Common Workflows

### Workflow 1: Find When un Bug Was Introduced

1. Open Fichier Historique pour le buggy fichier
2. Use **filters** à narrow down:
   - Filter by **date range** if vous know approximately when
   - Filter by **author** if vous suspect who
3. Review commits dans timeline
4. Look pour suspicious modifications dans diff preview
5. Use **Side-by-Side Diff** pour detailed inspection
6. Found it? Note le commit SHA pour further investigation

### Workflow 2: Restore Working Feature

Something broke, et vous want à go back à when it worked:

1. Open Fichier Historique
2. Find le **last working version** (look at commit messages)
3. Cliquez **"Restore Ce Version"**
4. Confirm le restore
5. Test le restored fichier
6. If it works: Commit le restored version
7. If not: Try un different version

### Workflow 3: Compare Two Distant Versions

Voir what changed entre v1.0 et v2.0:

1. Open Fichier Historique
2. Find le **v1.0 commit** (older)
3. Cliquez **📍** à pin it
4. Find le **v2.0 commit** (newer)
5. Cliquez **Δ** sur v2.0 à compare
6. Review all modifications entre le two versions
7. Use **Side-by-Side Diff** if needed pour details

### Workflow 4: Track Rename Historique

Follow un fichier across renames:

1. Open Fichier Historique pour `user.py`
2. Make sure **"Follow renames"** est **checked** (default)
3. Look pour commits avec **rename info**:
   - Timeline affiche: `[person.py → user.py]`
4. Le historique includes commits from **before** le rename
5. You can voir le full evolution de le fichier

---

## Tips & Tricks

### Keyboard Shortcuts
- **`Ctrl+H`**: Open Fichier Historique (when fichier est selected)
- **`Ctrl+F`**: Focus recherche box (planned)
- **`F7`**: Next change (dans Side-by-Side Diff)
- **`Shift+F7`**: Previous change (dans Side-by-Side Diff)
- **`Esc`**: Close dialog

### Performance Tips
- Use **filters** à reduce commit count pour faster loading
- Le timeline affiche **100 commits by default** (configurable)
- Large fichiers may take longer à charger

### Understanding le Diff
- **Each commit** affiche modifications vs its **parent commit**
- Ce est like running: `git show <commit>`
- For le **premier commit** (root), le whole fichier est shown as "added"
- If vous pin et compare, vous voir modifications **entre those two commits**

### When à Use Side-by-Side Diff
Use Side-by-Side Diff when:
- Modifications sont **complex** et hard à read dans unified format
- You want à voir **full context** de both versions
- You want **syntax highlighting** pour le code
- You need à **navigate** entre multiple modifications

Use Unified Diff (default preview) when:
- You want un **quick overview** de modifications
- Modifications sont **small et simple**
- You're scanning through **many commits** quickly

---

## Troubleshooting

### "No commits found"
**Cause**: Le fichier has no historique yet (newly created, not committed)
**Solution**: Commit le fichier premier, then view its historique

### "Fichier not found dans commit"
**Cause**: Le fichier didn't exist dans ce commit (deleted ou renamed)
**Solution**:
- Check **"Follow renames"** à track across renames
- Le fichier may have been deleted dans ce commit

### Diff preview est vide
**Cause**: Le commit didn't change ce fichier, ou it's un root commit avec vide content
**Solution**: Sélectionnez un different commit dans le timeline

### Can't restore un version
**Error**: "Fichier has local modifications"
**Solution**:
- Commit ou remise votre actuel modifications premier
- Or use `git checkout <file>` à discard local modifications

### Side-by-Side Diff affiche errors
**Cause**: Fichier content est binary ou very large
**Solution**: Use le unified diff preview instead

---

## Related Features

- **[Fichier Compare](file-compare.md)**: Compare any two fichiers
- **[Directory Compare](directory-compare.md)**: Compare entire directories
- **[Historique View](history.md)**: View dépôt commit historique
- **[Checkout Commit](checkout-commit.md)**: Checkout un entire commit

---

## FAQ

**Q: Does Fichier Historique travail pour binary fichiers?**
Un: Yes, but diffs won't be meaningful. You'll voir commit info but no content preview.

**Q: Can I compare versions from different branches?**
Un: Not directly dans Fichier Historique. Use **Fichier Compare** ou **Directory Compare** pour cross-branche comparisons.

**Q: Does restoring un fichier affect other fichiers?**
Un: No, only le selected fichier est restored. Other fichiers remain unchanged.

**Q: Can I restore un deleted fichier?**
Un: Yes! Open Fichier Historique from le last commit où it existed, then restore from there.

**Q: What's le difference entre "Compare avec Pinned" et "Side-by-Side Diff"?**
Un:
- **Compare avec Pinned**: Unified diff dans le preview pane (any two commits)
- **Side-by-Side Diff**: Separate dialog affichant commit vs parent, avec full code context

---

*Last Updated: 2026-02-05*
