# Commits

Un **commit** est un instantané de votre projet à un moment précis. C'est comme un point de sauvegarde - vous pouvez toujours y revenir plus tard.

## Qu'est-ce qui compose un commit ?

### Les modifications
Les changements réels apportés aux fichiers - lignes ajoutées, supprimées ou modifiées.

### Un message
Une description expliquant ce qui a été modifié et pourquoi. De bons messages rendent l'historique utile.

### Les métadonnées
- **Auteur** : Qui a fait le commit
- **Date/Heure** : Quand il a été fait
- **Identifiant unique** : Un hash comme `a1b2c3d` qui identifie ce commit

### Commit parent
Chaque commit (sauf le premier) pointe vers son parent, formant une chaîne d'historique.

## Faire un commit dans PyGitMerge

### Étape 1 : Faire des modifications
Modifiez les fichiers de votre projet avec n'importe quel éditeur.

### Étape 2 : Examiner les modifications
Dans l'onglet Modifications, vous verrez :
- **Modifications non indexées** : Fichiers modifiés pas encore marqués pour le commit
- **Modifications indexées** : Fichiers prêts à être commités

Cliquez sur un fichier pour voir exactement ce qui a changé (le "diff").

### Étape 3 : Indexer les fichiers
Cochez la case à côté de chaque fichier que vous voulez inclure. Vous n'avez pas à tout commiter en une fois - vous pouvez indexer uniquement les fichiers liés à un changement logique.

### Étape 4 : Écrire un message de commit
Dans la zone de texte, décrivez vos modifications :

**Bons messages :**
- "Corriger le bouton de connexion qui ne répond pas sur mobile"
- "Ajouter la page de profil utilisateur avec support d'avatar"
- "Mettre à jour les dépendances pour corriger une vulnérabilité de sécurité"

**Mauvais messages :**
- "Corrigé des trucs"
- "WIP"
- "asdfasdf"

### Étape 5 : Commiter
Cliquez sur le bouton **Commit**. Vos modifications sont maintenant enregistrées dans l'historique Git.

## Voir l'historique des commits

L'**onglet Historique** affiche tous les commits de votre dépôt :
- Les commits les plus récents en haut
- Cliquez sur un commit pour voir ses détails
- Voyez quels fichiers ont changé et les modifications exactes

## Travailler avec les commits

### Voir un commit passé
Cliquez sur n'importe quel commit dans l'onglet Historique pour voir :
- Le message du commit
- Les fichiers qui ont été modifiés
- Les modifications réelles (diff)

### Annuler le dernier commit
Si vous avez commité par erreur :
1. Clic droit sur le commit dans l'Historique → **Annuler**
2. Vos modifications reviennent dans la zone d'indexation
3. Modifiez et recommitez, ou désindexez complètement

### Cherry-picking
Pour appliquer un commit spécifique à votre branche actuelle :
1. Trouvez le commit dans l'Historique
2. Clic droit → **Cherry-pick**
3. Les modifications de ce commit sont appliquées

## Bonnes pratiques

### Commitez souvent
Des commits petits et fréquents sont meilleurs que des gros commits rares. Ils sont plus faciles à comprendre et plus sûrs à annuler.

### Un changement logique par commit
Chaque commit devrait représenter une idée complète :
- "Ajouter la fonctionnalité de connexion" (bien - une fonctionnalité)
- "Ajouter connexion, corriger fautes de frappe, mettre à jour readme" (pas idéal - trois changements sans rapport)

### Écrivez des messages significatifs
Votre futur vous vous remerciera. Incluez :
- **Quoi** a changé (brièvement)
- **Pourquoi** cela a changé (si ce n'est pas évident)

### Vérifiez avant de commiter
Vérifiez toujours les modifications indexées avant de commiter. Assurez-vous de ne pas inclure de fichiers non intentionnels.

## Prochaines étapes

- Apprenez les [branches](branches.md) pour le développement parallèle
- Comprenez comment [pousser](remotes.md) des commits vers un dépôt distant
- Explorez la [fusion](merging.md) pour combiner des branches
