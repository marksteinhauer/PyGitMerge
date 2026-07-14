# Démarrer avec PyGitMerge

Ce guide vous aidera à démarrer avec PyGitMerge en quelques minutes.

## Ouvrir un dépôt

### Option 1: Ouvrir un dépôt existant

1. Cliquez **Fichier → Ouvrir un dépôt** (ou appuyez `Ctrl+O`)
2. Naviguez vers un dossier ce contient un Git dépôt
3. Cliquez **Sélectionnez le dossier**

Le dépôt se chargera, affichant l'état actuel de vos fichiers.

### Option 2: Cloner un dépôt distant

1. Cliquez **Fichier → Cloner un dépôt**
2. Entrez l'URL du dépôt (e.g., `https://github.com/user/repo.git`)
3. Choisissez où enregistrer le dépôt sur votre ordinateur
4. Cliquez **Cloner**

### Option 3: Initialiser un nouveau dépôt

Vous démarrez un nouveau projet ?

1. Cliquez **Fichier → Initialiser un dépôt** (ou appuyez `Ctrl+Shift+N`)
2. Sélectionnez un dossier vide (ou un dossier de projet existant)
3. Cliquez **Sélectionnez le dossier**

Cela crée un nouveau dépôt Git dans ce dossier, prêt pour votre premier commit.

## Comprendre l'interface

PyGitMerge's fenêtre principale comporte plusieurs zones clés:

### Barre latérale gauche
- **Panneau des dépôts** - Accès rapide aux dépôts récemment ouverts (basculer avec `Ctrl+Shift+R`)
- **Branches** - Voir et basculer entre les branches, avec fonctionnalité de recherche/filtre
- **Remises** - Accéder au travail temporairement enregistré

### Panneau central
- **Onglet Modifications** - Voir les fichiers modifiés, indexer les modifications, écrire les messages de commit
- **Onglet Historique** - Parcourir les commits passés
- **Onglet Fichiers** - Parcourir et modifier les fichiers du dépôt

### Panneau inférieur
- **Commandes Git** - Voir les commandes Git exécutées (basculer avec `Ctrl+G`)

### Barre d'état
- Affiche la branche actuelle et le chemin du dépôt

## Making Your First Commit

1. **Make modifications** à fichiers dans votre project using votre favorite editor
2. **Return à PyGitMerge** - You'll voir changed fichiers dans le Modifications onglet
3. **Stage fichiers** - Check le boxes next à fichiers vous want à include
4. **Write un message** - Describe what vous changed et why
5. **Cliquez Commit** - Your modifications sont now saved dans Git historique

## Common Tasks

### Switching Branches

1. Find le branche dans le left sidebar
2. Double-click à basculer à it
3. Your fichiers va update à match ce branche

### Pulling Updates

To get le latest modifications from un distant dépôt:
- Cliquez **Git → Pull** ou appuyez `Ctrl+Shift+L`

### Pushing Your Work

To share votre commits avec others:
- Cliquez **Git → Push** ou appuyez `Ctrl+Shift+P`

## Next Steps

- Learn about [branches](concepts/branches.md) et why they're useful
- Understand how à [resolve conflicts](concepts/conflicts.md) when they happen
- Explore [keyboard shortcuts](keyboard-shortcuts.md) à travail faster

### Right Sidebar
- **Assistant** - Integrated help pour Git et PyGitMerge (basculer avec `Ctrl+Shift+A`)

## Need Help?

- **Assistant** - Press `Ctrl+Shift+A` pour le integrated assistant ce answers all votre PyGitMerge questions
- Press `F1` anytime à open ce help system
- Look pour le `?` buttons near UI elements pour context-specific help
- Check [Troubleshooting](troubleshooting/common-issues.md) pour common issues
