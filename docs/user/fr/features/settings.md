# Paramètres

Les **Paramètres** (Preferences) permettent de personnaliser PyGitMerge selon votre méthode de travail. Le dialogue utilise une navigation latérale avec 5 pages.

> **Note :** Les paramètres liés à Git (identité, aliases, comportement pull/push) se trouvent dans un dialogue séparé : [Configuration Git](git-settings.md).

## Ouvrir les Paramètres

- **Menu :** Edit → Preferences
- **Raccourci clavier :** `Ctrl+,`

## Apparence (Appearance)

### Thème

Choisissez le schéma de couleurs :
- **System** - Suit les paramètres du système (clair/sombre)
- **Light** - Thème clair
- **Warm Light** - Thème clair et chaleureux (par défaut)
- **Dark** - Thème sombre
- **Midnight** - Thème très sombre

Le thème est appliqué en direct. Cliquer sur **Cancel** restaure le thème précédent.

### Langue

Choisissez la langue de l'interface :
- **English** - Anglais (par défaut)
- **Deutsch** - Allemand
- **Español** - Espagnol
- **Français** - Français

Les changements de langue sont appliqués immédiatement à tous les libellés — aucun redémarrage requis. Cliquer sur **Cancel** restaure la langue précédente.

### Panneau des dépôts

- **Max Recent Repositories** : Nombre de dépôts dans le panneau des dépôts (5-200, par défaut : 20)

## Éditeur

### Éditeur de code

- **Font** : Police à chasse fixe pour l'affichage du code
- **Font Size** : Taille de police en points (6-72 pt, par défaut : 10)
- **Tab Width** : Nombre d'espaces par tabulation (2-8, par défaut : 4)
- **Show line numbers** : Afficher les numéros de ligne (par défaut : activé)
- **Syntax highlighting** : Coloration syntaxique (par défaut : activé)
- **Show whitespace characters** : Rendre visibles les caractères d'espacement
- **Auto-indent** : Indentation automatique

### Éditeur de Merge

- **Show word-level differences** : Mettre en évidence les modifications au niveau des mots dans les lignes modifiées
- **Automatically stage files after saving** : Ajouter automatiquement les conflits résolus à la zone de staging (par défaut : activé)

### Performance

- **Diff Cache Size** : Nombre maximum de diffs en cache (par défaut : 100)

> **Note :** Ces paramètres s'appliquent à toutes les vues de code : Visionneuse de Diff, Vue de fichiers et Éditeur de Merge.

## Raccourcis clavier (Shortcuts)

Tous les raccourcis clavier peuvent être personnalisés :

1. Sélectionnez une entrée dans l'arborescence
2. Cliquez dans le champ de raccourci et appuyez sur la combinaison de touches souhaitée
3. Cliquez sur **Assign** pour appliquer
4. Cliquez sur **Reset** pour restaurer un raccourci individuel

Les raccourcis modifiés sont affichés en **gras**. Les modifications prennent effet immédiatement.

### Catégories

- **File** : Opérations de fichiers (Ouvrir, Fermer, Quitter)
- **Edit** : Édition (Annuler, Rétablir, Préférences)
- **View** : Affichage (Basculer les panneaux)
- **Git** : Opérations Git (Commit, Fetch, Pull, Push)
- **Merge Editor** : Résolution de conflits (Navigation, Actions)

## Outils externes

### Diff Tool

Programme externe pour la comparaison de fichiers. PyGitMerge détecte automatiquement les outils installés.

### Merge Tool

Programme externe pour les fusions à trois voies.

### Éditeur externe

Éditeur de texte externe (ex. `code`, `vim`, `nano`, `gedit`).

**Outils supportés :**
- **meld** - Outil graphique de Diff/Merge (recommandé)
- **kdiff3** - Outil de Diff/Merge KDE
- **kompare** - Outil de Diff KDE
- **diffuse** - Outil de Diff GTK
- **code** - Visual Studio Code
- **vimdiff** - Diff/Merge basé sur Vim

## Avancé (Advanced)

### Niveau de log

| Niveau | Description |
|--------|-------------|
| **DEBUG** | Tous les détails (pour le débogage) |
| **INFO** | Événements normaux (par défaut) |
| **WARNING** | Avertissements et erreurs uniquement |
| **ERROR** | Erreurs uniquement |

## Reconnaître les valeurs modifiées

Les paramètres qui diffèrent de leur valeur par défaut sont marqués avec un **libellé en gras**. Cela permet de voir d'un coup d'œil quelles valeurs ont été personnalisées.

## Restaurer les valeurs par défaut

Cliquez sur **Restore Defaults** pour rétablir les paramètres de la page actuelle à leurs valeurs par défaut.

> **Note :** Cela ne réinitialise que les paramètres d'application de la page actuelle. Les paramètres Git sont gérés séparément dans la [Configuration Git](git-settings.md).

### Réinitialiser tous les paramètres

1. Fermez PyGitMerge
2. Supprimez le fichier de configuration :
   - **Linux** : `~/.config/PyGitMerge/PyGitMerge.conf`
   - **macOS** : `~/Library/Preferences/PyGitMerge.plist`
   - **Windows** : Registre ou `%APPDATA%\PyGitMerge`
3. Redémarrez PyGitMerge

## Prochaines étapes

- Configurez l'identité Git et les aliases dans la [Configuration Git](git-settings.md)
- Explorez les [Raccourcis clavier](../keyboard-shortcuts.md)
- Découvrez l'[Éditeur de Merge](merge-editor.md)
- Lisez les conseils de [Dépannage](../troubleshooting/common-issues.md)
