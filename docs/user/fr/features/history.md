# Vue Historique

La **Vue Historique** affiche l'historique complet des commits de votre dépôt. Parcourez les modifications passées, comprenez qui a fait quoi, et naviguez à travers l'évolution de votre projet.

## Ouvrir la vue Historique

Cliquez sur l'onglet **Historique** dans le panneau principal pour voir l'historique des commits.

## Comprendre l'historique

### Liste des commits

Chaque ligne représente un commit affichant :

| Colonne | Description |
|---------|-------------|
| **Graphe** | Représentation visuelle de l'historique des branches |
| **Message** | Résumé du commit (première ligne) |
| **Auteur** | Qui a fait le commit |
| **Date** | Quand le commit a été fait |
| **Hash** | Identifiant unique du commit (abrégé) |

### Le graphe de commits

Le graphe sur la gauche visualise comment les commits sont reliés :
- Les **lignes** connectent les commits parents et enfants
- Les **points de branchement** montrent où les branches ont divergé
- Les **points de fusion** montrent où les branches se sont rejointes
- Les **différentes couleurs** représentent différentes branches

### Dialogue du graphe Git (vue complète)

Pour une visualisation plus détaillée du graphe, cliquez sur le bouton **Afficher le graphe** dans la barre d'outils pour ouvrir le Dialogue du graphe Git.

Le **[Dialogue du graphe Git](graph-dialog.md)** est un outil de visualisation puissant et complet avec :

#### Fonctionnalités principales
- **WebView interactif** - Graphe basé sur canvas avec panoramique et zoom fluides (Ctrl+Molette)
- **Double-clic** - Ouvrir le dialogue de détails du commit pour n'importe quel commit
- **Menu contextuel clic droit** - Accès à plus de 10 opérations Git (Cherry-Pick, Revert, Créer une branche, Reset, etc.)
- **Icônes GitFlow** - Indicateurs visuels pour les types de branches (⭐ main, 🔧 develop, ✨ feature, 🔥 hotfix, 🚀 release, 🐛 bugfix)
- **Vue Story** - Regroupe les commits liés par branches de fonctionnalité

#### Filtrage avancé
- **Recherche** - Filtrage en direct par message de commit et auteur (`/` ou `Ctrl+F` pour focus)
- **Filtre par type de branche** - Afficher uniquement certains types de branches (Main, Develop, Feature, etc.)
- **Fusions uniquement** - Afficher uniquement les commits de fusion
- **Plage de dates** - Filtrer les commits par période
- **Effacer les filtres** - Réinitialiser tous les filtres en un clic

#### Export et partage
- **Exporter en PNG** (`Ctrl+E`) - Sauvegarder le graphe entier comme fichier image
- **Copier dans le presse-papiers** (`Ctrl+Shift+C`) - Partage rapide dans les chats/documents
- **Respecte les filtres** - Les images exportées montrent votre vue filtrée

#### Performance
- **Rendu virtualisé** - Performance fluide avec plus de 1000 commits
- **40-50x plus rapide** que les versions précédentes

**Voir la [Documentation du dialogue du graphe Git](graph-dialog.md) pour les détails complets, raccourcis clavier et exemples d'utilisation.**

C'est particulièrement utile pour :
- Comprendre les structures de branches complexes et les patterns GitFlow
- Visualiser l'historique des fusions et les points d'intégration
- Filtrer par périodes ou types de branches spécifiques
- Exporter des graphes pour la documentation et les discussions d'équipe
- Naviguer dans les dépôts avec de nombreuses branches parallèles

## Voir les détails d'un commit

Cliquez sur n'importe quel commit pour voir ses détails :

### Informations du commit
- Message de commit complet
- Nom et email de l'auteur
- Date et heure exactes
- Hash de commit complet
- Commit(s) parent(s)

### Fichiers modifiés
Liste des fichiers modifiés dans ce commit :
- Vert (A) - Fichiers ajoutés
- Rouge (D) - Fichiers supprimés
- Orange (M) - Fichiers modifiés
- Violet (R) - Fichiers renommés

Double-cliquez sur un fichier ou clic droit → **Voir le fichier** pour ouvrir le dialogue de visualisation de fichier.

## Dialogue de visualisation de fichier

Quand vous double-cliquez sur un fichier modifié ou sélectionnez **Voir le fichier** depuis le menu contextuel, un dialogue s'ouvre montrant le contenu du fichier à ce commit spécifique.

### Pour les fichiers ajoutés
Affiche un seul panneau avec le contenu du nouveau fichier, surligné en vert.

### Pour les fichiers supprimés
Affiche un seul panneau avec la dernière version du fichier avant suppression, surligné en rouge.

### Pour les fichiers modifiés/renommés
Affiche une **comparaison côte à côte** :

| Panneau gauche | Panneau droit |
|----------------|---------------|
| **Avant** - Contenu du fichier depuis le commit parent | **Après** - Contenu du fichier à ce commit |
| En-tête rouge indiquant la version "ancienne" | En-tête vert indiquant la version "nouvelle" |

**Fonctionnalités :**
- **Défilement synchronisé** - Les deux panneaux défilent ensemble pour une comparaison facile
- **Surlignage des différences** - Les lignes modifiées sont colorées :
  - Fond vert : Lignes ajoutées dans la nouvelle version
  - Fond rouge : Lignes supprimées de l'ancienne version
  - Fond jaune/violet : Lignes qui ont été modifiées
- **Coloration syntaxique** - Le code est coloré selon le type de fichier
- **Support des thèmes** - Les couleurs s'adaptent aux thèmes système clair et sombre

## Filtrer l'historique

### Par branche
Sélectionnez quel historique de branche afficher :
- Branche actuelle uniquement
- Toutes les branches
- Branche spécifique

### Par auteur
Filtrez pour afficher les commits d'un auteur spécifique.

### Par plage de dates
Affichez les commits d'une période spécifique.

### Par recherche
Recherchez des mots-clés dans les messages de commit.

## Actions courantes

### Copier le hash du commit
Clic droit sur un commit → **Copier le hash**

Utile quand vous devez référencer un commit spécifique.

### Voir le fichier au commit
Double-cliquez sur un fichier ou clic droit → **Voir le fichier**

Ouvre le dialogue de visualisation de fichier affichant :
- **Fichiers ajoutés** : Panneau unique avec le contenu du fichier
- **Fichiers supprimés** : Panneau unique avec la dernière version avant suppression
- **Fichiers modifiés** : Comparaison côte à côte avec surlignage des différences et défilement synchronisé

### Comparer des commits

Comparez les modifications entre deux commits quelconques :

1. **Sélectionnez le premier commit** en cliquant dessus
2. **Ctrl+Clic sur le second commit** pour l'ajouter à la sélection
3. **Clic droit** → **Comparer**

Le **Dialogue de comparaison de commits** s'ouvre affichant :

| Information | Description |
|-------------|-------------|
| **Commits** | Les deux SHA et messages de commit |
| **Stats** | Fichiers modifiés, insertions, suppressions |
| **Liste des fichiers** | Tous les fichiers qui diffèrent entre les commits |

**Icônes d'état des fichiers :**
- Fichiers ajoutés
- Fichiers supprimés
- Fichiers modifiés
- Fichiers renommés

**Double-cliquez sur un fichier** pour ouvrir une comparaison côte à côte montrant le contenu du fichier aux deux commits.

## Cherry-Pick

Appliquez les modifications d'un commit spécifique à votre branche actuelle :

1. Trouvez le commit que vous voulez
2. Clic droit → **Cherry-Pick**
3. Les modifications sont appliquées à votre branche

Utilisez ceci quand vous avez besoin d'une correction spécifique d'une autre branche sans tout fusionner.

### Conflits de Cherry-Pick
Si les modifications sont en conflit avec votre code actuel, résolvez-les dans l'éditeur de fusion.

## Revert

Annulez un commit en créant un nouveau commit qui inverse ses modifications :

1. Trouvez le commit à annuler
2. Clic droit → **Revert**
3. Confirmez l'opération
4. Un nouveau commit "Revert" est créé qui annule ces modifications

Le message du commit revert suit le format standard :
```
Revert "Message du commit original"

This reverts commit abc1234...
```

### Conflits de Revert

Si le revert est en conflit avec le code actuel (d'autres modifications ont été faites aux mêmes lignes) :
- Les fichiers en conflit apparaissent dans l'onglet Modifications
- Résolvez les conflits manuellement ou avec l'éditeur de fusion
- Commitez la résolution

### Quand utiliser Revert

C'est **sûr pour les branches partagées** car cela ajoute à l'historique plutôt que de le réécrire. Utilisez revert quand :
- Le commit a déjà été poussé
- D'autres peuvent avoir basé leur travail dessus
- Vous voulez un enregistrement clair de l'annulation

## Checkout

Visualisez votre projet tel qu'il était à n'importe quel commit :

1. Trouvez le commit
2. Clic droit → **Checkout**
3. Les fichiers se mettent à jour pour correspondre à ce commit

> **Note :** Ceci vous met dans l'état "HEAD détaché". Créez une branche si vous voulez faire des modifications.

## Naviguer dans les grands historiques

### Chargement paresseux
L'historique se charge de manière incrémentale. Faites défiler vers le bas pour charger plus de commits.

### Aller à un commit
Si vous connaissez un hash de commit :
1. Utilisez la recherche/filtre
2. Collez le hash
3. Sautez directement à ce commit

### Les plus récents d'abord
L'historique affiche les commits les plus récents en haut par défaut.

## Comprendre les commits de fusion

Les commits de fusion ont deux (ou plus) parents, affichés dans le graphe comme des lignes qui se rejoignent.

Lors de la visualisation d'un commit de fusion :
- Le message dit souvent "Merge branch 'feature' into main"
- Les fichiers modifiés montrent la somme de toutes les modifications fusionnées
- Le graphe montre les branches qui se rejoignent

## Navigation au clavier

| Touche | Action |
|--------|--------|
| `↑` / `↓` | Sélectionner le commit précédent/suivant |
| `Entrée` | Voir les détails du commit |
| `C` | Cherry-pick le commit sélectionné |

## Conseils

### Lire les messages de commit
Les bons messages de commit racontent une histoire. Lisez-les pour comprendre pourquoi les modifications ont été faites.

### Suivre le graphe
Le graphe vous aide à comprendre le travail parallèle et les fusions. Suivez les lignes pour voir comment les branches ont évolué.

### Vérifier la date
Les dates aident à fournir du contexte - cette correction a-t-elle été faite avant ou après le rapport de bug ?

### Regarder l'auteur
Comprendre qui a fait les modifications aide quand vous avez des questions sur le code.

## Dépannage

### L'historique est vide
- Assurez-vous d'avoir des commits dans le dépôt
- Vérifiez si vous filtrez sur une branche sans commits

### Commits manquants
- Les commits peuvent être sur une branche différente
- Essayez d'afficher "Toutes les branches"
- Les commits peuvent ne pas encore avoir été récupérés du distant

### Chargement lent
Pour les dépôts avec de très longs historiques :
- Limitez à la branche actuelle
- Utilisez les filtres de date
- Soyez patient lors du chargement initial

## Prochaines étapes

- Apprenez les [commits](../concepts/commits.md) en détail
- Explorez les [branches](../concepts/branches.md) et le graphe de commits
- Utilisez [cherry-pick](../concepts/merging.md) pour des modifications sélectives
