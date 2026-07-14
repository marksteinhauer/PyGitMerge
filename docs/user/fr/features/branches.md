# Branche Management

Le **Branche Panneau** dans le left sidebar gives vous full control over votre dépôt's branches.

---

## Le Feature Branche Workflow

Before diving into le details, here's le big picture: Ce est how most developers travail avec branches.

[📋 Quick Reference Card anzeigen](card:feature-branche)

## Le Branche Panneau

### Local Branches
Branches sur votre ordinateur. You can create, basculer, rename, et delete these.

### Distant Branches
Branches sur le distant server (like GitHub). These sont read-only references affichant what exists sur le distant.

### Current Branche
Highlighted avec un bold font et/ou icon. Ce est le branche votre commits va go à.

## Switching Branches

To change which branche vous're working sur:

1. **Double-click** le branche name, ou
2. **Right-click** → **Checkout**

Your fichiers va update à match le selected branche's content.

### If You Have Uncommitted Modifications

Git needs un clean working directory à basculer branches. You'll be prompted à:

- **Commit** - Save votre modifications premier
- **Remise** - Temporarily store modifications
- **Discard** - Throw away modifications (careful!)

## Creating Branches

### From Current Branche

1. Cliquez le **+ Nouveau Branche** button
2. Enter un descriptive name
3. Cliquez **Create**

Le nouveau branche starts from votre actuel position et becomes le active branche.

### From Another Branche

1. Right-click le branche vous want à branche from
2. Sélectionnez **Create Branche From Here**
3. Enter le name
4. Cliquez **Create**

### Branche Naming Tips

Use prefixes à categorize branches:
- `feature/user-authentication`
- `bugfix/login-crash`
- `hotfix/security-patch`
- `experiment/new-algorithm`

Avoid spaces et special characters. Use hyphens ou underscores.

## Renaming Branches

### Local Branche Only

1. Right-click le branche
2. Sélectionnez **Rename**
3. Enter le nouveau name
4. Press Enter

### Rename avec Distant Update

When renaming un branche ce has been pushed à un distant:

1. Right-click le branche
2. Sélectionnez **Rename**
3. Enter le nouveau name
4. Check **Also rename sur distant** à update le distant branche
5. Press Enter

Ce va:
- Rename le local branche
- Push le nouveau branche name à le distant
- Delete le old branche name from le distant
- Update le tracking reference

> **Note:** Other team members va need à update their local references after un distant rename.

## Deleting Branches

### Local Branches

1. Switch à un different branche premier
2. Right-click le branche à delete
3. Sélectionnez **Delete Branche**
4. Confirm deletion

### Distant Branches

1. Right-click le distant branche
2. Sélectionnez **Delete Distant Branche**
3. Confirm (ce affects le server!)

### Merged vs. Unmerged

Git warns vous if vous try à delete un unmerged branche (one whose modifications haven't been merged into another branche). Ce prevents accidental data loss.

## Merging Branches

To merge another branche into votre actuel branche:

1. Make sure vous're sur le target branche (e.g., `main`)
2. Right-click le branche vous want à merge
3. Sélectionnez **Merge into [actuel branche]**

If there sont conflicts, le [Merge Editor](merge-editor.md) va open.

## Tracking Distant Branches

When un local branche tracks un distant branche, Git knows:
- Where à push votre commits
- Where à pull updates from

### Viewing Tracking Status

Le branche panneau affiche tracking information:
- ↑2 - You have 2 commits à push (ahead)
- ↓3 - Distant has 3 commits vous don't have (behind)
- ↑2↓3 - Both (vous'll need à pull et merge)
- **No indicator** - Branche est not tracking un distant

Le upstream branche name est shown dans grey next à le local branche name (e.g., `main → origin/main`).

### Setting Up Tracking

For nouveau branches, tracking est set up automatically when vous premier push.

To manually set ou change le upstream:

1. Right-click le local branche
2. Sélectionnez **Set Upstream**
3. Choose le distant branche à track

### Removing Tracking

To stop tracking un distant branche:

1. Right-click le local branche
2. Sélectionnez **Unset Upstream**

Le branche va remain local-only until vous set up tracking again.

### Publishing un Local Branche

To push un local-only branche à le distant:

1. Right-click le branche
2. Sélectionnez **Publish Branche**
3. Le branche est pushed et tracking est set up automatically

## Branche Operations Menu

Right-click any branche pour available actions:

| Action | Description |
|--------|-------------|
| **Checkout** | Switch à ce branche |
| **Merge into...** | Merge ce branche into actuel |
| **Rebase onto...** | Rebase actuel branche onto ce |
| **Create Branche** | Create nouveau branche from here |
| **Rename** | Change branche name (avec distant option) |
| **Delete** | Remove le branche |
| **Push** | Push ce branche à distant |
| **Publish Branche** | Push local branche et set up tracking |
| **Set Upstream** | Set ou change le tracked distant branche |
| **Unset Upstream** | Stop tracking un distant branche |
| **Copy Name** | Copy branche name à clipboard |

## Filtering Branches

If vous have many branches:
- Use le recherche box à filtre by name
- Toggle visibility de distant branches
- Sort by name ou last commit date

## Best Practices

### Keep Branches Short-Lived
Finish features quickly et merge them. Long-running branches diverge et become hard à merge.

### Delete Merged Branches
Once merged, delete feature branches à keep le list manageable.

### Pull Before Creating Branches
Start nouveau branches from le latest version de `main` à minimize future conflicts.

### Use Descriptive Names
Future vous va thank present vous. `feature/user-profile-avatar-upload` est better than `branch3`.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Switch à selected branche |
| `Delete` | Delete selected branche |
| `F2` | Rename selected branche |

---

## Next Steps

- Learn about [merging](../concepts/merging.md) branches together
- Handle [conflicts](../concepts/conflicts.md) when they occur
- Explore [stashing](stash.md) pour temporary travail storage
