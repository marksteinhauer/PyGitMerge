# Keyboard Shortcuts

Speed up votre workflow avec these keyboard shortcuts.

## Global Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+O` | Open dépôt |
| `Ctrl+Shift+C` | Cloner dépôt |
| `Ctrl+Shift+N` | Initialize nouveau dépôt |
| `Ctrl+W` | Close dépôt |
| `F5` | Refresh view |
| `Ctrl+G` | Toggle Git command panneau |
| `Ctrl+Shift+R` | Toggle Dépôts panneau |
| `Ctrl+Shift+B` | Toggle Branches panneau |
| `Ctrl+E` | Toggle Changed Fichiers panneau (Historique onglet) |
| `F1` | Open help |
| `Ctrl+Shift+A` | Toggle Assistant |
| `Ctrl+,` | Open preferences |
| `Ctrl+Q` | Quit application |

## Dépôt Operations

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+F` | Fetch from distant |
| `Ctrl+Shift+L` | Pull from distant |
| `Ctrl+Shift+P` | Push à distant |
| `Ctrl+Shift+M` | Fusionner une branche |
| `Ctrl+Shift+S` | Open Remise dialog |

## Onglet Navigation

| Shortcut | Action |
|----------|--------|
| `Ctrl+1` | Switch à Historique onglet |
| `Ctrl+2` | Switch à Modifications onglet |
| `Ctrl+3` | Switch à Fichiers onglet |
| `Ctrl+Tab` | Onglet suivant |
| `Ctrl+Shift+Tab` | Onglet précédent |

## Édition

| Shortcut | Action |
|----------|--------|
| `Ctrl+Z` | Annuler |
| `Ctrl+Shift+Z` | Rétablir |
| `Ctrl+C` | Copier |
| `Ctrl+V` | Coller |
| `Ctrl+X` | Couper |

## Affichage

| Shortcut | Action |
|----------|--------|
| `Ctrl+B` | Afficher/masquer la barre latérale |
| `Ctrl++` | Zoom avant |
| `Ctrl+-` | Zoom arrière |
| `Ctrl+0` | Réinitialiser le zoom |

## Modifications View

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Commit staged modifications |
| `Ctrl+A` | Stage all fichiers |
| `Ctrl+Shift+U` | Retirer de l'index les fichiers sélectionnés |
| `Ctrl+Shift+D` | Annuler les modifications sélectionnées |

## Merge Editor

When resolving conflicts dans le merge editor:

### Quick Actions (Industry Standard)

| Shortcut | Action |
|----------|--------|
| `Alt+Left` | Use Left (incoming) |
| `Alt+Right` | Use Right (actuel) |
| `Alt+B` | Use Both (left then right) |

### Alternative Actions (Legacy)

| Shortcut | Action |
|----------|--------|
| `Alt+1` | Use Left (incoming) |
| `Alt+2` | Use Right (actuel) |
| `Alt+3` | Use Both |

### Bulk Operations

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+1` | Use All from Left |
| `Ctrl+Shift+2` | Use All from Right |

### Navigation

| Shortcut | Action |
|----------|--------|
| `Ctrl+[` / `F7` | Previous conflict |
| `Ctrl+]` / `F8` | Next conflict |
| `Tab` | Focus next panneau |
| `Shift+Tab` | Focus previous panneau |

### General

| Shortcut | Action |
|----------|--------|
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| `Ctrl+S` | Save resolution |
| `Ctrl+Shift+W` | Open Word-Level Merge pour actuel line |
| `Escape` | Close editor |

### Multi-Fichier Mode

| Shortcut | Action |
|----------|--------|
| `Ctrl+PageUp` | Previous fichier |
| `Ctrl+PageDown` | Next fichier |

## Historique View

| Shortcut | Action |
|----------|--------|
| `Enter` | View commit details |
| `Ctrl+Click` | Multi-select commits |
| `Shift+Click` | Range-select commits |

### Context Menu Actions
Right-click sur commits pour additional options:
- **Compare** (avec 2 commits selected) - Compare differences entre commits
- **Cherry-pick** - Apply commit à actuel branche
- **Revert** - Create un commit ce undoes modifications
- **Push up à...** - Push ce commit et earlier ones
- **Copy SHA** - Copy commit hash à clipboard

## Graph Dialog

When le Git Graph Dialog est open:

| Shortcut | Action |
|----------|--------|
| `/` | Focus recherche input |
| `Ctrl+F` | Focus recherche input (alternative) |
| `Ctrl+E` | Export graph as PNG |
| `Ctrl+Shift+C` | Copy graph à clipboard |
| `Ctrl` + Mouse Wheel | Zoom dans/out |
| Middle-Cliquez Drag | Pan le canvas |
| `Escape` | Close dialog |

**Note:** Le recherche box supports live filtering - results update as vous type.

## Branche Panneau

| Shortcut | Action |
|----------|--------|
| `Enter` | Switch à branche |
| `Delete` | Delete branche (avec confirmation) |
| `F2` | Rename branche |

### Context Menu Actions
Right-click sur branches pour additional options:
- **Checkout** - Switch à ce branche
- **Merge into...** - Merge into actuel branche
- **Rebase Current onto Ce** - Rebase actuel branche onto selected
- **Create Branche** - Create nouveau branche from here
- **Rename/Delete** - Branche management
- **Copy Name** - Copy branche name à clipboard

## Tags Panneau

| Shortcut | Action |
|----------|--------|
| `Enter` | Checkout tag (detached HEAD) |
| `Delete` | Delete tag (avec confirmation) |

### Context Menu Actions
Right-click sur tags pour:
- **Checkout** - Switch à tag
- **View Details** - Show tag information
- **Create Branche from Here** - Start branche at ce tag
- **Copy** - Copy tag name
- **Delete** - Remove tag

## Fichiers View / Editor

| Shortcut | Action |
|----------|--------|
| `Ctrl+S` | Save actuel fichier |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |

## Panneau des dépôts

| Shortcut | Action |
|----------|--------|
| `Enter` | Open selected dépôt |
| `Delete` | Remove from recent list |

## Tips

- Most shortcuts sont also shown dans menu items
- Hover over toolbar buttons à voir their shortcuts
- Look pour le `?` help buttons pour context-specific guidance
