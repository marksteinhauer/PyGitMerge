# Éditeur de fusion

L'**Éditeur de fusion** est l'outil visuel de PyGitMerge pour résoudre les conflits de fusion. Il fournit une vue claire des modifications en conflit et rend la résolution intuitive.

## Ouvrir l'éditeur de fusion

L'éditeur de fusion s'ouvre automatiquement quand :
- Une fusion produit des conflits
- Vous faites un clic droit sur un fichier en conflit et sélectionnez **Résoudre le conflit**

## La disposition à trois panneaux

### Panneau gauche : Actuel (Ours)
La version de votre branche actuelle du fichier. C'est ce que vous aviez avant la fusion.

### Panneau central : Résultat
Le résultat fusionné que vous construisez. C'est ce qui sera sauvegardé quand vous aurez terminé.

### Panneau droit : Entrant (Theirs)
La version de l'autre branche. C'est ce que vous essayez de fusionner.

## La disposition à quatre panneaux (vue Base)

Cliquez sur **Afficher la base** dans la barre d'outils pour ajouter un quatrième panneau montrant l'ancêtre commun - la version depuis laquelle les deux branches ont démarré. Cela aide à comprendre ce que chaque branche a modifié.

## Naviguer dans les modifications

L'éditeur de fusion fournit une navigation à travers toutes les différences, pas seulement les conflits.

### Indicateurs visuels
Les modifications sont surlignées avec des fonds colorés :
- **Jaune** - Lignes modifiées (changées dans une branche)
- **Vert** - Lignes ajoutées (nouveau contenu)
- **Rouge** - Lignes supprimées (contenu retiré)
- **Marqueurs de conflit** - Sections où les deux branches ont modifié les mêmes lignes

### Contrôles de navigation

| Contrôle | Action |
|----------|--------|
| Bouton **< Préc** | Sauter à la modification précédente |
| Bouton **Suiv >** | Sauter à la modification suivante |
| `Ctrl+[` | Modification précédente |
| `Ctrl+]` | Modification suivante |
| `F7` | Modification précédente (alternative) |
| `F8` | Modification suivante (alternative) |
| `Tab` | Focus sur le panneau suivant (Gauche → Milieu → Droite) |
| `Shift+Tab` | Focus sur le panneau précédent |

La barre d'état affiche : "Modification 2 sur 5" - ceci inclut tous les blocs de diff, pas seulement les conflits

## Résoudre les modifications

Pour chaque modification ou conflit, vous avez plusieurs options :

### Accepter gauche (Alt+Gauche ou Alt+1)
Utiliser la version entrante (panneau gauche) pour cette modification.

À utiliser quand : Les modifications entrantes sont ce que vous voulez garder.

### Accepter droite (Alt+Droite ou Alt+2)
Utiliser la version actuelle (panneau droit) pour cette modification.

À utiliser quand : Votre version actuelle est correcte et doit être préservée.

### Accepter les deux (Alt+B)
Inclure les deux versions, l'une après l'autre.

À utiliser quand : Les deux modifications doivent être gardées (ex. les deux ont ajouté des imports différents).

### Édition manuelle
Tapez directement dans le panneau Résultat pour créer une résolution personnalisée.

À utiliser quand : Vous devez combiner des parties des deux, ou écrire quelque chose de nouveau.

### Options Appliquer tout
Utilisez le menu déroulant **Appliquer tout ▼** pour les opérations groupées :
- **Utiliser tout à gauche (Entrant)** - Remplacer tout le résultat par la version entrante
- **Utiliser tout à droite (Actuel)** - Remplacer tout le résultat par la version actuelle
- **Utiliser gauche pour tous les conflits** - Résoudre tous les conflits en utilisant entrant
- **Utiliser droite pour tous les conflits** - Résoudre tous les conflits en utilisant actuel

## Le panneau Résultat

Le panneau central affiche votre résultat fusionné. Vous pouvez :

- **Taper directement** - Faire les modifications dont vous avez besoin
- **Utiliser les boutons de résolution** - Appliquer les modifications depuis gauche ou droite
- **Copier/coller** - Apporter du code depuis n'importe quel panneau

Le résultat est ce qui sera sauvegardé dans le fichier.

## Suggestions intelligentes

PyGitMerge analyse les conflits et peut offrir des résolutions automatiques :

| Pattern | Suggestion |
|---------|------------|
| **Identique** | Les deux côtés identiques → Prendre l'un ou l'autre |
| **Espacement** | Seul le formatage diffère → Choisir l'un |
| **Imports** | Les deux ont ajouté des imports → Fusionner et trier |

Cherchez la bannière de suggestion en haut de l'éditeur.

## Mode multi-fichiers

Quand plusieurs fichiers ont des conflits, l'éditeur de fusion peut tous les gérer :

### Barre latérale des fichiers
Une barre latérale sur la gauche affiche tous les fichiers en conflit :
- ○ Fichiers non résolus
- ✓ Fichiers résolus

### Naviguer dans les fichiers
- Cliquez sur un fichier dans la barre latérale pour y travailler
- Utilisez `Ctrl+PageUp/PageDown` pour fichier précédent/suivant
- L'indicateur de progression affiche "3 sur 7 résolus"

### Terminer la fusion
Quand tous les fichiers sont résolus, cliquez sur **Terminer la fusion** pour finir.

## Sélection de l'algorithme de diff

L'éditeur de fusion supporte trois algorithmes de diff. Choisissez celui qui fonctionne le mieux pour votre code :

| Algorithme | Idéal pour | Description |
|------------|------------|-------------|
| **Myers** (par défaut) | La plupart des fichiers | Rapide, distance d'édition optimale. Par défaut de Git standard. |
| **Patience** | Code avec blocs déplacés | Meilleur pour détecter les sections de code déplacées. Utile quand les fonctions ont été réorganisées. |
| **Histogram** | Fichiers avec patterns répétés | Bon pour les fichiers avec beaucoup de lignes similaires (fichiers de config, données). |

Sélectionnez l'algorithme depuis le menu déroulant **Algorithme** dans la barre d'outils. Le diff sera recalculé immédiatement.

## Diff au niveau des mots

Activez **Diff mots** dans la barre d'outils pour voir les modifications au niveau des caractères dans les lignes modifiées :
- Sans Diff mots : Lignes entières surlignées
- Avec Diff mots : Mots/caractères individuels changés surlignés

C'est particulièrement utile pour :
- Lignes longues avec de petites modifications
- Modifications de chaînes
- Modifications de valeurs de configuration

## Options du menu contextuel

Clic droit sur n'importe quel bloc de diff dans le panneau Résultat pour des options supplémentaires :

| Option | Action |
|--------|--------|
| **Utiliser bloc gauche** | Remplacer ce bloc par le contenu du panneau gauche (entrant) |
| **Utiliser bloc droit** | Remplacer ce bloc par le contenu du panneau droit (actuel) |
| **Supprimer le bloc** | Retirer ce bloc entièrement du résultat |
| **Utiliser les deux (gauche d'abord)** | Insérer les deux versions, contenu gauche d'abord |
| **Utiliser les deux (droite d'abord)** | Insérer les deux versions, contenu droit d'abord |

Ces options fonctionnent sur n'importe quel bloc de diff surligné, pas seulement les conflits.

## Fusion au niveau des mots

Pour les lignes avec des données structurées (CSV, attributs XML, listes de chemins), PyGitMerge offre une fonctionnalité unique de **Fusion au niveau des mots** :

Clic droit sur n'importe quelle ligne et sélectionnez **"Ouvrir la fusion au niveau des mots..."** (ou appuyez `Ctrl+Shift+W`) pour :

1. **Diviser la ligne** par un délimiteur (virgule, point-virgule, slash, etc.)
2. **Fusionner chaque "mot" séparément** en utilisant l'éditeur familier à 3 panneaux
3. **Sauvegarder** et les mots sont rejoints en une seule ligne

Cela facilite la visualisation exacte des éléments ajoutés, supprimés ou modifiés dans les longues lignes structurées.

**Exemples de cas d'utilisation** :
- Listes de processus XML : `/Svc/A.proc,/Svc/B.proc,/Svc/C.proc`
- Variables PATH : `/usr/bin:/usr/local/bin:/opt/bin`
- Données CSV : `name,email,phone,address,city`
- Instructions d'import : `from x import A, B, C, D`

→ **[En savoir plus sur la fusion au niveau des mots](word-level-merge.md)**

## Actions de la barre d'outils

| Bouton | Action |
|--------|--------|
| **< Préc / Suiv >** | Naviguer entre toutes les modifications |
| **Accepter gauche** | Utiliser la version entrante pour la modification actuelle |
| **Accepter droite** | Utiliser la version actuelle pour la modification actuelle |
| **Annuler / Rétablir** | Annuler ou rétablir la dernière action |
| **Appliquer tout ▼** | Menu déroulant avec opérations groupées |
| **Algorithme ▼** | Sélectionner l'algorithme de diff |
| **Diff mots** | Activer le surlignage au niveau des mots |
| **Afficher la base** | Activer la vue 4 panneaux avec ancêtre commun |
| **Légende** | Afficher l'explication de la légende des couleurs |
| **Aide** | Ouvrir la documentation de l'éditeur de fusion |

## Raccourcis clavier

### Navigation
| Raccourci | Action |
|-----------|--------|
| `Ctrl+[` | Modification précédente |
| `Ctrl+]` | Modification suivante |
| `F7` | Modification précédente (alternative) |
| `F8` | Modification suivante (alternative) |
| `Tab` | Focus sur le panneau suivant |
| `Shift+Tab` | Focus sur le panneau précédent |
| `Ctrl+PageUp` | Fichier précédent (mode multi-fichiers) |
| `Ctrl+PageDown` | Fichier suivant (mode multi-fichiers) |

### Résolution
| Raccourci | Action |
|-----------|--------|
| `Alt+Gauche` ou `Alt+1` | Accepter gauche (entrant) pour la modification actuelle |
| `Alt+Droite` ou `Alt+2` | Accepter droite (actuel) pour la modification actuelle |
| `Alt+B` | Accepter les deux versions |
| `Ctrl+Z` | Annuler la dernière action |
| `Ctrl+Y` | Rétablir la dernière action annulée |

### Général
| Raccourci | Action |
|-----------|--------|
| `Ctrl+S` | Sauvegarder la résolution |
| `Ctrl+F` | Ouvrir la barre de recherche |
| `Échap` | Fermer la barre de recherche ou l'éditeur |

## Synchronisation du défilement

Tous les panneaux défilent ensemble pour que les lignes correspondantes restent alignées. Cela facilite la comparaison de la même section à travers toutes les versions.

## Conseils pour une résolution efficace

### Comprendre le contexte
Regardez le code environnant, pas seulement les lignes en conflit. Comprendre le tableau d'ensemble aide à prendre la bonne décision.

### Vérifier la version de base
Activez la vue 4 panneaux pour voir à quoi ressemblait l'original. Cela révèle ce que chaque branche a réellement changé.

### Tester après la résolution
Le code fusionné peut être syntaxiquement correct mais logiquement cassé. Exécutez vos tests après avoir terminé la fusion.

### En cas de doute, communiquez
Si vous n'êtes pas sûr des conflits complexes impliquant le travail d'une autre personne, discutez avec elle avant de résoudre.

## Dépannage

### "Aucun conflit trouvé"
Le fichier a peut-être déjà été résolu, ou les marqueurs de conflit sont malformés.

### Le panneau résultat est vide
Vous devez peut-être construire manuellement la résolution depuis les panneaux gauche et droit.

### Erreurs de syntaxe après fusion
Même si chaque original était correct, les combiner peut créer des erreurs. Révisez le résultat attentivement.

## Prochaines étapes

- Apprenez les [conflits](../concepts/conflicts.md) et pourquoi ils arrivent
- Explorez les [branches](../concepts/branches.md) pour prévenir les conflits
- Utilisez la [remise](stash.md) pour sauvegarder le travail avant des fusions risquées
