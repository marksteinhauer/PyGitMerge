# Panneau des dépôts

Le **Panneau des dépôts** provides quick accès à votre récemment opened Git dépôts. It slides dans from le left side de le fenêtre, allowing fast switching entre projects.

## Opening le Panneau

Toggle le Panneau des dépôts using:
- **View menu** → **Dépôts**
- Keyboard shortcut: `Ctrl+Shift+R`
- Cliquez sur le collapsed strip at le left edge

## Panneau States

### Collapsed
When collapsed, le panneau affiche as un thin vertical strip (28px) at le left edge. Cliquez anywhere sur ce strip à expand.

### Expanded
When expanded, le panneau affiche:
- **Header** avec "Dépôts" title et count (affiche "X/Y" when filtered)
- **Filter box** à recherche dépôts by name
- **Sort dropdown** à organize dépôts
- **List** de récemment opened dépôts
  - Current dépôt marked avec 📌 icon et larger bold text
  - Dépôt **name** avec **actuel branche** dans blue (e.g., "RepoName (main)")
  - Full **chemin** (smaller text below)

## Using le Panneau

### Filtering Dépôts

Use le **filtre box** at le top à quickly find dépôts by name:
- Type any part de le dépôt name
- Le list updates instantly as vous type
- Counter affiche "X/Y" (visible/total dépôts)
- Cliquez le ⊗ button à clear le filtre

**Important**: Le currently opened dépôt (marked avec 📌) est always visible, even if it doesn't match le filtre.

### Sorting Dépôts

Use le **Sort by** dropdown à organize votre dépôts:

| Sort Mode | Description |
|-----------|-------------|
| **Recently Used** | Default - affiche repos dans order de last use |
| **Name (Un-Z)** | Alphabetical by dépôt name |
| **Name (Z-Un)** | Reverse alphabetical |
| **Path (Un-Z)** | Alphabetical by full chemin |

**Important**: Le currently opened dépôt always stays at position 1, regardless de sort mode. Your sort preference est saved et persists entre sessions.

### Ouvrir un dépôt

- **Double-click** sur un dépôt à open it
- Or select it et press **Enter**

Le actuel dépôt est highlighted dans le list.

### Context Menu

Right-click sur un dépôt pour additional options:

| Action | Description |
|--------|-------------|
| **Open Dépôt** | Open le selected dépôt |
| **Open dans Fichier Manager** | Open dossier dans system fichier explorer |
| **Copy Path** | Copy le dépôt chemin à clipboard |
| **Remove from List** | Remove from recent list (doesn't delete le repo) |

### Keyboard Navigation

| Key | Action |
|-----|--------|
| `Up/Down` | Navigate through dépôts |
| `Enter` | Open selected dépôt |
| `Delete` | Remove from list |

## Recent Dépôts

Le panneau remembers votre last 20 opened dépôts by default (configurable up à 200 dans Preferences). Ce list est stored dans votre application paramètres et persists entre sessions.

Le panneau affiche each dépôt avec:
- Dépôt name et **actuel branche** (e.g., "MyProject (main)")
- Full chemin à le dépôt
- Branche names sont displayed dans blue pour easy identification

Dépôts sont automatically added when vous:
- Open un dépôt via Fichier → Open
- Cloner un nouveau dépôt
- Initialize un nouveau dépôt

### Branche Display

Le actuel Git branche pour each dépôt est shown next à le dépôt name dans parentheses:
- Example: `MyProject (main)` ou `WebApp (feature/login)`
- Branche names sont colored blue pour visibility
- If un branche cannot be determined (e.g., detached HEAD), only le dépôt name est shown

**Automatic Updates:**
- When vous basculer branches **within PyGitMerge** (via Branche View), le branche display updates **automatically**
- No manual refresh needed pour branche operations within le application

**Manual Refresh:**
- If vous change branches **outside de PyGitMerge** (e.g., via command line), click le Refresh button ou reopen le dépôt à update le displayed branche

### Automatic Path Correction

If vous accidentally open un subdirectory within un Git dépôt, PyGitMerge automatically detects et uses le dépôt root. Le correct chemin est stored dans le recent list.

## Panneau Persistence

Le panneau remembers its état (expanded/collapsed) entre sessions. Your preference est saved automatically.

## Configuring Maximum Dépôts

You can configure how many dépôts sont remembered dans le panneau:

1. Open **Modifier → Preferences** (ou appuyez `Ctrl+,`)
2. Go à le **Appearance** onglet
3. Under **Panneau des dépôts**, adjust **Max Recent Dépôts** (5-200)
4. Cliquez **OK** à save

Le default est 20 dépôts. For larger workflows avec many projects, increase ce à 50, 100, ou more. Modifications take effect after reopening dépôts ou clicking le Refresh button.

## Keyboard Shortcut

| Shortcut | Action |
|----------|--------|
| `Ctrl+Shift+R` | Toggle Dépôts panneau |

## Tips

### Quick Project Switching
Keep le panneau expanded while working sur multiple related projects pour instant switching.

### Finding Dépôts Quickly
With many dépôts, use le filtre box à instantly find what vous need. Type just un few letters de le dépôt name.

### Organizing Your Workflow
Use sorting à match votre workflow:
- **Recently Used**: Default, best pour active projects
- **Name (Un-Z)**: When vous know le exact name
- **Path (Un-Z)**: When dépôts sont organized by directory structure

### Current Dépôt Always Visible
Le 📌 icon marks votre actuel dépôt et keeps it at le top. Ce prevents confusion when filtering ou sorting.

### Clean Up Old Entries
Remove dépôts vous no longer travail avec by right-clicking → Remove from List.

### Compact Mode
Collapse le panneau when vous need more screen space. Le thin strip remains visible pour quick accès.

## Next Steps

- Learn about [opening dépôts](../getting-started.md)
- Explore other [features](../index.md)
