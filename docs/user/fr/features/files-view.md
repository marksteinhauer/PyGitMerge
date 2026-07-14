# Fichiers View

Le **Fichiers View** lets vous parcourir et modifier all fichiers dans votre dépôt. It provides un complete fichier browser avec un integrated editor.

## Overview

Le Fichiers View has two main sections:

1. **Fichier Tree** (left) - Hierarchical view de all dépôt fichiers
2. **Fichier Content** (right) - View et modifier fichier contents

## Recherche de Fichiers {#file-search}

La barre de recherche en haut de la Vue Fichiers permet de trouver rapidement des fichiers en utilisant des patterns glob.

### Utiliser des Patterns Glob

Tapez un pattern dans la boîte de recherche pour filtrer l'arbre de fichiers:

| Pattern | Correspond à |
|---------|--------------|
| `*.py` | Tous les fichiers Python |
| `*test*.py` | Fichiers Python avec "test" dans le nom |
| `config.*` | Fichiers nommés "config" avec n'importe quelle extension |
| `src/**/*.json` | Fichiers JSON dans src/ et tous ses sous-dossiers |
| `*.{js,ts}` | Fichiers JavaScript et TypeScript |

### Modes de Recherche

Utilisez le menu **Mode** pour basculer entre:

- **Nom de fichier** (défaut) - Recherche par nom de fichier avec patterns glob
- **Contenu** - Recherche de texte à l'intérieur des fichiers

### Recherche de Contenu

En mode **Contenu**, la recherche examine l'intérieur des fichiers pour le texte que vous tapez:

| Recherche | Trouve |
|-----------|--------|
| `TODO` | Fichiers contenant "TODO" |
| `class Foo` | Fichiers contenant "class Foo" |
| `_BW_` | Fichiers contenant "_BW_" |

**Fonctionnalités:**
- **Indicateur de progression** - Affiche combien de fichiers ont été recherchés
- **Bouton d'annulation** - Arrêter une recherche longue
- **Toggle Regex** - Recherche avec expressions régulières (ex: `TODO|FIXME`)
- **Toggle sensibilité casse** - Correspondance exacte majuscules/minuscules (désactivé par défaut)
- **Détection de fichiers binaires** - Ignore automatiquement images, exécutables, etc.
- **Limite de taille** - Les fichiers de plus de 1 Mo sont ignorés pour la performance
- **Historique de recherche** - Cliquez sur ▼ pour voir vos recherches récentes (10 dernières)
- **Aperçu des correspondances** - Lors de la sélection d'un fichier, les correspondances sont surlignées et une barre de navigation apparaît
- **Navigation des correspondances** - Utilisez les boutons ◀/▶ ou F3/Shift+F3 pour sauter entre les correspondances
- **Recherche avancée** - Cliquez sur ⚙ pour une recherche combinée nom + contenu avec filtres

### Recherche Avancée

Cliquez sur le bouton **⚙** à côté du champ de recherche pour ouvrir le dialogue de Recherche Avancée. Fonctionnalités:

- **Recherche combinée** - Filtrer par nom de fichier ET contenu simultanément
- **Patterns Include/Exclude** - ex., inclure `*.py` mais exclure `*test*`
- **Filtres de date** - Trouver les fichiers modifiés après/avant une date spécifique
- **Limite de taille configurable** - Ajuster la taille maximale des fichiers à rechercher (1-100 Mo)

### Conseils

- La recherche se met à jour pendant la frappe (avec un court délai pour la performance)
- Videz la boîte de recherche pour afficher tous les fichiers
- Combinez avec le filtre **Afficher:** pour des résultats plus précis
- La correspondance de patterns est insensible à la casse pour les noms de fichiers
- La recherche de contenu s'exécute en arrière-plan, donc l'interface reste réactive

### Exemples

**Trouver des fichiers de test:**
1. Tapez `*test*.py` dans la boîte de recherche
2. Seuls les fichiers Python avec "test" dans le nom sont affichés

**Trouver des fichiers de configuration:**
1. Tapez `*.{json,yaml,yml,toml}` dans la boîte de recherche
2. Tous les fichiers de configuration sont affichés

**Trouver des fichiers dans un dossier spécifique (mode Nom de fichier):**
1. Tapez `docs/**/*.md` dans la boîte de recherche
2. Seuls les fichiers Markdown dans le dossier docs/ sont affichés

**Trouver des fichiers contenant TODO (mode Contenu):**
1. Passez en mode **Contenu**
2. Tapez `TODO` dans la boîte de recherche
3. Les fichiers contenant "TODO" sont affichés (avec indicateur de progression)

---

## Fichier Tree

### Navigation

Le fichier tree affiche votre dépôt's dossier structure:
- Cliquez un **dossier** à expand/collapse it
- Cliquez un **fichier** à view its content
- Double-click un fichier à open it

### Fichier Status Indicators

Fichiers avec modifications show status markers:

| Marker | Meaning |
|--------|---------|
| **[M]** (orange) | Modified |
| **[M*]** (gray) | Modified (timestamp only) - Content identical à HEAD |
| **[Un]** (green) | Added |
| **[D]** (red) | Deleted |
| **[U]** (blue) | Untracked |
| **[R]** (purple) | Renamed |

### Filter Options

Use le **Show:** dropdown à filtre which fichiers sont displayed:

| Filter | Description |
|--------|-------------|
| **All Fichiers** | Show all fichiers dans le dépôt |
| **Changed Only** | Show only modifié, added, deleted, ou untracked fichiers |
| **Changed (Hide Timestamp-Only)** | Show changed fichiers, excluding those avec only timestamp modifications |
| **Conflicts Only** | Show only fichiers avec merge conflicts |

Le timestamp-only filtre est useful when working avec fichier sync tools (OneDrive, Dropbox) ce change timestamps without modifying content.

### Context Menu

Right-click sur fichiers ou folders pour additional options:

**On un changed fichier (avec [M], [Un], [D], [R] status):**
- **View Fichier Comparison...** - Open side-by-side comparison dialog
- **Compare avec HEAD** - Voir modifications since last commit
- **Compare avec Branche/Commit...** - Compare avec any version
- **Create Fichier dans ce Dossier...** - Add un nouveau fichier

**On un unchanged fichier:**
- **Compare avec HEAD** - Compare avec last commit
- **Compare avec Branche/Commit...** - Compare avec any version
- **Create Fichier dans ce Dossier...** - Add un nouveau fichier

**On un dossier:**
- **Create Fichier...** - Create un nouveau fichier dans ce dossier

**On vide space:**
- **Create Fichier...** - Create un nouveau fichier dans le dépôt root

## Fichier Comparison Dialog

For changed fichiers, select **View Fichier Comparison...** à open un dedicated comparison dialog affichant HEAD vs votre working directory modifications.

### For Modified Fichiers
Shows un **side-by-side comparison**:

| Left Panneau | Right Panneau |
|------------|-------------|
| **HEAD** - Last committed version | **Working Directory** - Current fichier |

**Features:**
- **Synchronized scrolling** - Both panels scroll together
- **Diff highlighting** - Color-coded line modifications (green=added, red=removed, yellow=modifié)
- **Syntax highlighting** - Based sur fichier type
- **Theme support** - Adapts à Light et Dark system themes

### For Added/Deleted Fichiers
Shows un single panneau avec le fichier content.

## Fichier Editor

When vous select un fichier, its content est shown dans le editor sur le right.

### Editor Toolbar

Le toolbar provides quick accès à common actions:

| Button | Shortcut | Description |
|--------|----------|-------------|
| **Undo** | `Ctrl+Z` | Undo le last modifier |
| **Redo** | `Ctrl+Y` | Redo un undone modifier |
| **Save** | `Ctrl+S` | Save modifications à fichier |
| **Discard** | - | Discard all unsaved modifications |

### Syntax Highlighting

Le editor automatically applies syntax highlighting pour common fichier types:

- Python (`.py`)
- JavaScript/TypeScript (`.js`, `.ts`, `.jsx`, `.tsx`)
- HTML/CSS (`.html`, `.css`, `.scss`)
- JSON/YAML (`.json`, `.yml`, `.yaml`)
- Markdown (`.md`)
- Shell scripts (`.sh`, `.bash`)
- SQL (`.sql`)
- C/C++ (`.c`, `.cpp`, `.h`)
- Java (`.java`)

### Editing Fichiers

1. **Sélectionnez un fichier** dans le tree à view it
2. **Make modifications** directly dans le editor
3. **Save** avec `Ctrl+S` ou click le Save button

When vous have unsaved modifications:
- Le onglet title affiche un asterisk: **Inhalt ***
- Le Save et Discard buttons become active

### Discarding Modifications

If vous want à undo all votre edits et restore le original fichier:

1. Cliquez **Discard** dans le toolbar
2. Confirm when prompted
3. Le fichier reloads from disk

> **Note:** Discard reverts à le last *saved* version sur disk, not le last Git commit.

## Creating Nouveau Fichiers

You can create nouveau fichiers directly from le Fichiers View:

1. **Right-click** dans le fichier tree
2. Sélectionnez **Create Fichier...** (ou **Create Fichier dans ce Dossier...**)
3. Enter le filename
4. Le fichier est created et opened dans le editor

Le nouveau fichier va appear as "Untracked" until vous stage et commit it.

## Tabs

Le content area has two tabs:

### Inhalt (Content)
Shows le actuel fichier content avec le editor toolbar.

### Diff
Shows le modifications compared à le last committed version (only available pour modifié fichiers).

## Conflict Detection

If un fichier contient Git conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`), un warning banner appears:

> **Ce fichier contient unresolved conflict markers!**

Cliquez **Konflikt lösen...** à open le Merge Editor et resolve le conflicts properly.

## Raccourcis Clavier

| Raccourci | Action |
|-----------|--------|
| `Ctrl+F` | Focaliser le champ de recherche |
| `Escape` | Effacer la recherche / défocaliser |
| `Ctrl+S` | Sauvegarder le fichier actuel |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |

## Tips

### Use pour Quick Edits
Le integrated editor est perfect pour quick fixes. For larger modifications, use votre preferred external editor.

### Watch pour Unsaved Modifications
Le asterisk (*) dans le onglet title reminds vous à save before switching fichiers.

### Create Configuration Fichiers
Use "Create Fichier" à quickly add `.gitignore`, `README.md`, ou other configuration fichiers.

## Next Steps

- Learn about [modifications view](changes-view.md) pour staging fichiers
- Explore [keyboard shortcuts](../keyboard-shortcuts.md)
