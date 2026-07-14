# Collapsible Panels

PyGitMerge uses **collapsible panels** à maximize workspace while keeping essential tools accessible. Panels automatically collapse à un thin strip when resized, preventing accidental loss et providing un clear way à restore them.

## Overview

Two main panels can be collapsed:

1. **Branches Panneau** (left side) - Shows branches et tags
2. **Changed Fichiers Panneau** (right side, Historique onglet only) - Shows fichiers modifié dans selected commit

## How Panels Work

### Automatic Collapse

When vous drag un splitter handle à resize un panneau:

- **Below 100px width**: Panneau automatically collapses à un **28px vertical strip**
- **Strip affiche**: Icon (🌳 pour Branches, 📄 pour Changed Fichiers) et vertical text label
- **Visual feedback**: Collapsed strip est always visible et clickable

### Expanding Panels

Restore un collapsed panneau by:

1. **Cliquez sur le collapsed strip** - Expands à default width (250px)
2. **Use View menu** - Sélectionnez "Branches Panneau" ou "Changed Fichiers Panneau"
3. **Use keyboard shortcuts**:
   - `Ctrl+Shift+B` - Toggle Branches panneau
   - `Ctrl+E` - Toggle Changed Fichiers panneau (Historique onglet only)
4. **Drag le splitter** - Manually expand by dragging passés 100px

### Menu Integration

Le **View** menu affiche panneau visibility:

```
View
  ...
  ✓ Branches Panel         Ctrl+Shift+B
  ✓ Changed Files Panel    Ctrl+E
```

- **Checkmark** (✓) indicates panneau est expanded
- **No checkmark** indicates panneau est collapsed
- Checkmarks update automatically when panels collapse/expand

## Branches Panneau

### Location
Left side de le fenêtre principale (visible dans all tabs)

### Contains
- Branche list avec actuel branche indicator
- Tags section
- Branche operations (checkout, create, merge, etc.)

### Keyboard Shortcut
`Ctrl+Shift+B` - Toggle visibility

### When à Collapse
- When viewing commit details et need more horizontal space
- When focusing sur fichier modifications ou merge conflicts
- When working avec wide diffs

### When à Expand
- When switching branches
- When creating ou managing branches/tags
- When comparing branches

## Changed Fichiers Panneau

### Location
Right side de le Historique onglet (only visible dans Historique view)

### Contains
- List de fichiers changed dans le selected commit
- Fichier status indicators (added, modifié, deleted)
- Quick actions (view, compare, open dans editor)

### Keyboard Shortcut
`Ctrl+E` - Toggle visibility

### When à Collapse
- When viewing commit messages et graph
- When focusing sur commit metadata
- When working avec narrow screens

### When à Expand
- When reviewing commit modifications
- When comparing fichiers across commits
- When investigating specific fichier modifications

## Panneau State Persistence

Panneau states (expanded/collapsed) sont **not** persisted entre sessions. All panels start expanded when vous:
- Open un dépôt
- Start PyGitMerge
- Switch dépôts

Ce ensures un consistent starting point et prevents confusion from hidden panels.

## Tips & Best Practices

### Visual Indicators
Collapsed panels show **clear visual cues**:
- Thin vertical strip (28px wide)
- Large icon at top (🌳 ou 📄)
- Vertical text label
- Hover cursor modifications à pointer (clickable)

### Workspace Management
- **Branches Panneau**: Collapse when vous don't need à basculer branches frequently
- **Changed Fichiers Panneau**: Keep expanded when reviewing commit historique
- **Keyboard shortcuts**: Fastest way à toggle panels during workflow

### Screen Space Optimization
For narrow screens ou side-by-side windows:
1. Collapse Branches panneau avec `Ctrl+Shift+B`
2. Collapse Changed Fichiers panneau avec `Ctrl+E`
3. Use keyboard shortcuts à toggle when needed
4. Panels restore à reasonable default widths

### Preventing Accidental Collapse
Panels collapse automatically only when dragged below 100px. Ce threshold:
- Prevents accidental collapse during normal resizing
- Provides intentional collapse when desired
- Ensures panels don't disappear unexpectedly

### Finding Collapsed Panels
If un panneau seems missing:
1. Look pour le **28px vertical strip** sur le left (Branches) ou right (Changed Fichiers)
2. Check **View menu** checkmarks à voir which panels sont collapsed
3. Use **keyboard shortcuts** à quickly restore panels
4. Cliquez le **collapsed strip** directly

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+B` | Toggle Branches panneau |
| `Ctrl+E` | Toggle Changed Fichiers panneau (Historique onglet only) |

## Troubleshooting

### Panneau Won't Expand
- Ensure vous're dans le correct onglet (Changed Fichiers only works dans Historique onglet)
- Try using le View menu instead de keyboard shortcut
- Check ce dépôt est open (panels disabled without repo)

### Panneau Keeps Collapsing
- Don't drag splitter below 100px width
- Use keyboard shortcuts pour toggling instead
- Set wider initial panneau sizes by dragging before collapsing

### Can't Find Collapsed Panneau Strip
- Look at edges de fenêtre principale (left pour Branches, right pour Changed Fichiers dans Historique)
- Le strip est thin (28px) but always visible when collapsed
- Check View menu à verify panneau état

## Voir Also

- [Historique View](history.md) - Working avec commit historique
- [Branches](branches.md) - Managing branches et tags
- [Keyboard Shortcuts](../keyboard-shortcuts.md) - All keyboard shortcuts
- [Paramètres](settings.md) - Customizing PyGitMerge
