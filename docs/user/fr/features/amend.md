# Modifier le dernier commit

**Amend** vous permet de modifier le commit le plus récent au lieu d'en créer un nouveau. Parfait pour corriger des fautes de frappe, ajouter des fichiers oubliés ou améliorer les messages de commit.

## Référence rapide

Amend remplace entièrement le dernier commit - il change le SHA du commit. N'utilisez amend que pour les commits qui n'ont pas encore été poussés.

## Quand utiliser Amend

### Corriger le message de commit
Vous avez fait une faute de frappe dans le message de commit ou vous voulez améliorer la description.

### Ajouter des fichiers oubliés
Vous avez commité mais avez oublié d'inclure un fichier qui aurait dû faire partie du même changement logique.

### Mettre à jour les modifications
Vous avez commité trop tôt et voulez ajouter plus de modifications au même commit.

### Combiner de petites corrections
Vous avez fait une correction rapide juste après avoir commité et voulez les combiner en un seul commit.

> **Important :** N'utilisez amend que pour les commits qui n'existent que sur votre machine locale. Modifier des commits poussés nécessite un force-push, ce qui peut causer des problèmes pour les collaborateurs.

## Comment fonctionne Amend

### Flux de commit normal
```
Avant :  C1 - C2 - C3 (HEAD)

Après :  C1 - C2 - C3 - C4 (nouveau commit)
```

### Flux Amend
```
Avant :  C1 - C2 - C3 (HEAD)
         Modifications indexées

Après :  C1 - C2 - C3' (même position, SHA différent)
         Modifications incorporées dans C3
```

**Ce qui change :**
- Le SHA du commit (les commits sont immuables, donc Git en crée un nouveau)
- Le contenu du commit (fichiers ajoutés/modifiés)
- Le message du commit (si vous le changez)
- L'horodatage de l'auteur (mis à jour à l'heure actuelle)

**Ce qui reste :**
- La position dans l'historique (toujours le dernier commit)
- Le nom de l'auteur original
- Le(s) commit(s) parent(s)

## Modifier un commit

### Depuis la vue Modifications

1. Effectuez vos modifications (corrigez les fichiers, indexez les fichiers oubliés, etc.)
2. Indexez les modifications que vous voulez ajouter
3. Cliquez sur le bouton **Modifier le dernier commit**
4. Confirmez l'opération
5. L'éditeur de message de commit s'ouvre avec le message précédent
6. Modifiez le message si nécessaire, ou gardez-le tel quel
7. Cliquez sur **Commiter**

Le dernier commit est remplacé par un nouveau contenant les modifications combinées.

### Confirmation d'Amend

Avant de modifier, vous verrez une boîte de dialogue de confirmation :

```
┌─────────────────────────────────────────────┐
│ Modifier le dernier commit ?             [?]│
├─────────────────────────────────────────────┤
│ Commit actuel :                             │
│   abc1234: Ajouter authentification         │
│   Auteur : Jean Dupont                      │
│   Date : 2026-01-30 14:30                   │
│                                             │
│ Cela va :                                   │
│  • Remplacer le dernier commit              │
│  • Changer le SHA du commit                 │
│  • Ajouter les modifications indexées       │
│  • Ouvrir l'éditeur de message              │
│                                             │
│ ⚠️ Attention : Ne modifiez que les commits  │
│   qui n'ont pas été poussés !               │
│                                             │
├─────────────────────────────────────────────┤
│                  [Annuler]  [Modifier commit]│
└─────────────────────────────────────────────┘
```

## Workflows courants

### Corriger une faute dans le message de commit

```
1. Regarder le dernier commit - remarquer la faute : "Ajouter authentificaiton"
2. Cliquer sur "Modifier le dernier commit" (pas de changement de fichier nécessaire)
3. Confirmer la modification
4. Éditer le message : "Ajouter authentification" ✓
5. Cliquer sur Commiter
6. Le message est corrigé, mêmes fichiers inclus
```

### Ajouter un fichier oublié

```
1. Vient de commiter "Ajouter fonctionnalité de connexion"
2. Réaliser qu'on a oublié login_helper.py
3. Faire des modifications à login_helper.py (si nécessaire)
4. Indexer login_helper.py
5. Cliquer sur "Modifier le dernier commit"
6. Confirmer la modification
7. Garder ou éditer le message de commit
8. Cliquer sur Commiter
9. login.py et login_helper.py sont maintenant dans le même commit
```

### Améliorer les modifications avant de pousser

```
1. Commité "Implémenter paramètres utilisateur"
2. Tester - trouver un petit bug
3. Corriger le bug
4. Indexer la correction
5. Cliquer sur "Modifier le dernier commit"
6. Confirmer la modification
7. Message : "Implémenter paramètres utilisateur (avec correction de bug)"
8. Cliquer sur Commiter
9. Commit propre et complet prêt à être poussé
```

### Combiner plusieurs petites corrections

```
1. Commit : "Mettre à jour README"
2. Remarquer une autre faute dans README
3. La corriger et indexer
4. Modifier le commit
5. Remarquer un problème de formatage
6. Le corriger et indexer
7. Modifier à nouveau
8. Le commit final inclut toutes les améliorations du README
```

## Ce qui est modifié

### Fichiers

**Les modifications actuellement indexées** sont ajoutées au (ou remplacent le) dernier commit :
- Nouveaux fichiers que vous avez indexés
- Modifications de fichiers existants
- Suppressions de fichiers

**Les modifications non indexées** ne sont PAS incluses (comme pour les commits normaux).

### Message de commit

Vous pouvez :
- **Garder** le message original (cliquer sur Commiter sans éditer)
- **Éditer** le message (modifier le texte avant de cliquer sur Commiter)
- **Remplacer complètement** le message (effacer et écrire un nouveau texte)

### Métadonnées

- **Le SHA change** - Toujours (les commits sont immuables)
- **Nom de l'auteur** - Reste le même
- **Date de l'auteur** - Mise à jour à l'heure actuelle
- **Commiteur** - Mis à jour avec vous et l'heure actuelle

## Sécurité et avertissements

### Commits non poussés uniquement

**Sûr :** Modifier des commits locaux qui n'existent que sur votre machine
```
Local :   C1 - C2 - C3 (modifier celui-ci ✓)
Distant : C1 - C2
```

**Dangereux :** Modifier des commits qui ont été poussés
```
Local :   C1 - C2 - C3 (modifier celui-ci ✗)
Distant : C1 - C2 - C3 (déjà poussé !)
```

Si vous modifiez un commit poussé :
- Le SHA change localement mais pas sur le distant
- Vous devrez faire un force-push pour mettre à jour le distant
- Les collaborateurs auront des conflits
- Leur travail peut être perturbé

### Avertissement de commit poussé

PyGitMerge vous avertit si vous êtes sur le point de modifier un commit qui a été poussé :

```
⚠️ Attention : Modification d'un commit poussé !

Le commit que vous modifiez existe sur le distant.
La modification nécessitera un force-push et peut causer
des problèmes pour les collaborateurs.

Êtes-vous sûr de vouloir continuer ?

[Annuler]  [Modifier quand même]
```

**Bonne pratique :** Si vous devez corriger un commit poussé, utilisez plutôt `revert`, ou coordonnez avec votre équipe avant de faire un force-push.

### Pas de commits à modifier

Si aucun commit n'existe encore (dépôt vide), le bouton Modifier est désactivé.

Vous avez besoin d'au moins un commit avant de pouvoir utiliser amend.

## Amend vs. autres opérations

### Amend vs. nouveau commit

| Aspect | Amend | Nouveau commit |
|--------|-------|----------------|
| Historique | Remplace le dernier commit | Ajoute un nouveau commit |
| Nombre de commits | Reste identique | Augmente de 1 |
| SHA du dernier commit | Change | Nouveau SHA ajouté |
| Sûr pour commits poussés | Non | Oui |
| À utiliser quand | Petite correction du dernier commit | Changement logique séparé |

**Règle générale :** Si le changement appartient logiquement au dernier commit, utilisez amend. Si c'est un changement séparé, faites un nouveau commit.

### Amend vs. Reset + Commit

| Aspect | Amend | Reset soft + Commit |
|--------|-------|---------------------|
| Étapes | Une opération | Deux opérations |
| Commodité | Facile, intégré | Plus manuel |
| Résultat | Identique | Identique |
| Message | Pré-rempli avec le précédent | Partir de zéro (sauf si copié) |

**Amend est plus simple** pour le cas courant de correction du dernier commit. Reset est plus flexible pour des scénarios complexes (comme combiner plusieurs commits).

### Amend vs. Rebase interactif

| Aspect | Amend | Rebase interactif |
|--------|-------|-------------------|
| Commits affectés | Dernier commit uniquement | N'importe quel(s) commit(s) |
| Complexité | Simple | Avancé |
| Courbe d'apprentissage | Facile | Plus raide |
| À utiliser quand | Correction rapide du dernier commit | Réécriture de plusieurs commits |

**Utilisez amend** pour les corrections simples du dernier commit. **Utilisez le rebase interactif** quand vous devez modifier des commits plus anciens ou réorganiser l'historique.

## Bonnes pratiques

### Modifier avant de pousser

Faites de la modification une habitude :
1. Faire un commit
2. Tester/réviser les modifications
3. Corriger les problèmes
4. Modifier avant de pousser

Cela garde votre historique public propre.

### Modifier plusieurs fois

N'hésitez pas à modifier plusieurs fois en perfectionnant un commit :
```
Commit → Test → Correction → Amend → Test → Correction → Amend → Push ✓
```

Chaque modification remplace la tentative précédente jusqu'à ce que vous soyez satisfait.

### Messages de commit descriptifs

Lors de la modification pour ajouter des fichiers oubliés, mettez à jour le message pour refléter le changement complet :
- Avant : "Ajouter modèle utilisateur"
- Après : "Ajouter modèle utilisateur et tests de validation"

### Vérifier ce que vous modifiez

Avant de cliquer sur Modifier :
- Vérifiez ce qui est actuellement indexé (ces modifications seront ajoutées)
- Révisez le dernier message de commit (vous pouvez le garder ou le changer)
- Vérifiez que le dernier commit n'a pas été poussé

### Ne pas modifier les commits de fusion

Bien que techniquement possible, modifier des commits de fusion peut être confus et source d'erreurs. Si vous devez corriger une fusion, considérez :
- Annuler la fusion et refusionner
- Faire un nouveau commit avec la correction
- Utiliser reset pour annuler et refaire la fusion

## Dépannage

### Le bouton "Modifier le dernier commit" est désactivé

**Raisons :**
- Aucun commit n'existe encore (dépôt vide)
- Le dépôt est dans un état spécial (rebase en cours, fusion en cours, etc.)

**Solution :**
- Faites votre premier commit normalement
- Terminez ou abandonnez l'opération en cours

### "Impossible de modifier : modifications non poussées"

Ce n'est pas vraiment une erreur avec amend - vous avez probablement des modifications non indexées que vous vouliez inclure :

**Solution :**
- Indexez les modifications que vous voulez dans le commit modifié
- Ou remisez/abandonnez les modifications que vous ne voulez pas

### Après la modification, le push est rejeté

Si vous avez modifié un commit qui était déjà poussé :

```
error: failed to push some refs
hint: Updates were rejected because the tip of your current branch is behind
```

**Options de solution :**

1. **Recommandé :** Annuler la modification et faire un nouveau commit à la place
   ```
   Reset (soft) vers le commit précédent
   Créer un nouveau commit avec les modifications
   Pousser normalement
   ```

2. **Si coordonné avec l'équipe :** Force push
   ```
   git push --force
   ⚠️ Attention : Ne faites cela que si vous savez ce que vous faites !
   ```

### Modification accidentelle du mauvais commit

Si vous avez modifié mais vouliez créer un nouveau commit :

**Récupération :**
```
1. Git → Reset soft vers le commit précédent
2. Crée un nouveau commit avec les modifications
3. Le commit original est restauré
4. Les modifications sont toujours indexées
```

Ou utilisez reflog pour trouver le SHA du commit avant modification et faites un reset vers celui-ci.

### La modification a changé plus que prévu

Amend remplace le commit entier, pas seulement des parties :
- Toutes les modifications précédemment indexées vont dans le commit modifié
- La modification partielle n'est pas possible directement

**Solution :**
- Utilisez Reset (soft) pour annuler la modification
- Indexez uniquement les modifications que vous voulez
- Modifiez à nouveau (ou créez un nouveau commit)

## Raccourcis clavier

Bien qu'il n'y ait pas de raccourci clavier par défaut pour amend, le workflow est :

1. `Ctrl+K` - Focus sur la zone de message de commit (si configuré)
2. Cliquer sur "Modifier le dernier commit"
3. Éditer le message
4. `Ctrl+Entrée` - Commiter (si configuré)

Consultez [Paramètres](settings.md) pour configurer les raccourcis de commit.

## Détails techniques

### Comment Git implémente Amend

En coulisses, `git commit --amend` :
1. Prend le parent du commit HEAD actuel
2. Crée un nouveau commit avec ce parent
3. Inclut les modifications indexées plus les modifications du HEAD actuel
4. Déplace le pointeur de branche vers le nouveau commit
5. L'ancien commit devient inaccessible (supprimé par le garbage collector plus tard)

L'ancien commit n'est pas supprimé immédiatement - il existe dans la base de données d'objets de Git pendant ~30 jours et peut être récupéré via reflog.

### Amend et branches

La modification n'affecte que la branche actuelle :
```
main:    C1 - C2 - C3 (modifier en C3')
feature: C1 - C2 - C4

Après modification :
main:    C1 - C2 - C3'
feature: C1 - C2 - C4 (inchangé)
```

Les autres branches pointant vers l'ancien commit ne sont pas affectées.

## Prochaines étapes

- Apprenez [reset](reset.md) pour modifier plusieurs commits
- Comprenez la [remise](stash.md) pour sauvegarder le travail avant de modifier
- Explorez les [bonnes pratiques de commit](../best-practices/commit-messages.md)
- Lisez le [rebase interactif](../concepts/rebasing.md) pour l'édition avancée de l'historique
