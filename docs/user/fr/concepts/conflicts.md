# Merge Conflicts

Un **merge conflict** happens when Git can't automatically combine modifications from two branches. You need à tell Git which modifications à keep.

## Quick Reference

[📋 Quick Reference Card anzeigen](card:conflict-resolution)

## Why Conflicts Happen

### Same Lines Modified
Both branches changed le same lines de le same fichier. Git doesn't know which version est correct.

```python
# Branch A changed line 5 to:
def calculate(x):
    return x * 2

# Branch B changed line 5 to:
def calculate(x):
    return x + 10
```

### Fichier Deleted vs Modified
One branche deleted un fichier ce another branche modifié.

### Both Added Same Fichier
Both branches created un fichier avec le same name but different content.

## Recognizing Conflicts

When un merge has conflicts, PyGitMerge affiche:
- Un warning message ce conflicts exist
- Conflicted fichiers highlighted dans le Modifications view
- Un conflict icon next à each conflicted fichier

## Conflict Markers

If vous open un conflicted fichier dans un text editor, vous'll voir markers:

```
<<<<<<< HEAD
This is the code from your current branch (ours)
=======
This is the code from the incoming branch (theirs)
>>>>>>> feature-branch
```

- **`<<<<<<< HEAD`** - Start de votre actuel branche's version
- **`=======`** - Separator entre versions
- **`>>>>>>> feature-branch`** - End, affichant le incoming branche name

## Resolving Conflicts dans PyGitMerge

### Step 1: Open le Merge Editor

1. In le Modifications view, right-click un conflicted fichier
2. Sélectionnez **Resolve Conflict** ou **Open dans Merge Editor**

Le [Merge Editor](../features/merge-editor.md) opens avec three panels:
- **Left (Ours)**: Your actuel branche's version
- **Center (Result)**: Le final merged result vous're building
- **Right (Theirs)**: Le incoming branche's version

### Step 2: Navigate Conflicts

Use le navigation bar à jump entre conflicts:
- **Alt+Down** - Next conflict
- **Alt+Up** - Previous conflict

Each conflict est highlighted dans le editor.

### Step 3: Resolve Each Conflict

For each conflict, vous have options:

| Action | Keyboard | Description |
|--------|----------|-------------|
| Accept Ours | `Alt+1` | Keep votre actuel branche's version |
| Accept Theirs | `Alt+2` | Take le incoming branche's version |
| Accept Both | `Alt+3` | Include both versions |
| Manual Modifier | (type dans center panneau) | Create un custom resolution |

### Step 4: Save et Mark Resolved

1. Cliquez **Save** (`Ctrl+S`) when all conflicts sont resolved
2. Le fichier est marked as resolved
3. Repeat pour other conflicted fichiers

### Step 5: Complete le Merge

Once all fichiers sont resolved:
1. Return à le Modifications view
2. Le resolved fichiers should be staged
3. Cliquez **Commit** à complete le merge

## Resolution Strategies

### Accept Ours
Choose ce when:
- Your version est definitely correct
- Le incoming modifications should be discarded

### Accept Theirs
Choose ce when:
- Le incoming version est correct
- Your modifications should be replaced

### Accept Both
Choose ce when:
- Both modifications should be kept
- Le modifications don't actually conflict semantically (e.g., two different import statements)

### Manual Resolution
Choose ce when:
- You need à combine parts de both versions
- Neither version alone est correct
- You need à écrire something entirely nouveau

## Smart Suggestions

PyGitMerge can detect certain patterns et suggest resolutions:

- **Identical content**: Both sides made le same change (take either)
- **Whitespace only**: Differences sont just formatting (pick one)
- **Import statements**: Both added imports (combine et sort)

Look pour le suggestion banner above le merge editor.

## Tips pour Easier Conflict Resolution

### Prevent Conflicts
- Merge `main` into votre branche frequently
- Coordinate avec teammates sur who's changing what fichiers
- Keep modifications small et focused

### Understand le Context
- Look at le surrounding code, not just le conflicted lines
- Check le commit messages à understand why modifications were made
- Look at le base version (enable 4-way view) à voir le original

### Test After Resolving
- Run votre tests after resolving conflicts
- Le merged code might be syntactically correct but logically broken

## Common Scenarios

### Le Same Fix Applied Twice
Both branches fixed le same bug. Accept either version - they're identical.

### Outdated Modifications
Your branche modifié code ce was refactored dans main. You may need à redo votre modifications dans le nouveau structure.

### Conflicting Features
Two features touched le same area. You'll need à carefully combine them, possibly rewriting parts.

## Next Steps

- Master le [Merge Editor](../features/merge-editor.md) pour efficient resolution
- Learn about [branches](branches.md) et keeping them up-à-date
- Explore [stashing](../features/stash.md) à save travail before risky merges
