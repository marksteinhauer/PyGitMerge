# Force-Push et Rebase en amont

## Qu'est-ce qu'un Force-Push ?

Un **force-push** (`git push --force` ou `git push -f`) se produit quand quelqu'un écrase l'historique d'une branche distante avec sa propre version, même si cela signifie supprimer des commits qui étaient précédemment sur le distant.

Cela arrive généralement quand quelqu'un :
- Rebase sa branche sur une version plus récente de main/master
- Modifie des commits qui ont déjà été poussés
- Utilise un rebase interactif pour squasher, réordonner ou modifier des commits

## Pourquoi est-ce un problème ?

Quand un collègue force-push une branche sur laquelle vous travaillez aussi, votre branche locale devient "orpheline" :

```
Avant le force-push :
    Distant :  A → B → C → D
    Local :    A → B → C → D → E (votre travail)

Après le force-push du collègue :
    Distant :  A → B' → C' → D' (commits rebasés - SHA différents !)
    Local :    A → B → C → D → E (toujours basé sur les ANCIENS commits B, C, D)
```

Votre commit E est basé sur le commit D, mais D n'existe plus sur le distant ! Git voit cela comme "les branches ont divergé" mais n'explique pas pourquoi.

## Comment PyGitMerge détecte cela

PyGitMerge détecte automatiquement les rebases en amont en vérifiant :

1. Si votre branche locale a divergé du distant (commits en avance ET en retard)
2. Si les commits parents de vos commits locaux existent toujours dans l'historique distant
3. S'ils n'existent pas → l'amont a été rebasé/force-pushé

Quand c'est détecté, PyGitMerge vous montre :
- Une explication claire de ce qui s'est passé
- Quels commits locaux sont affectés
- Quels nouveaux commits sont sur le distant
- Des options sûres pour résoudre la situation

## Options de résolution

Quand PyGitMerge détecte un rebase en amont, vous avez trois options :

### 1. Accepter la version distante

**Idéal pour :** Quand vous n'avez pas de travail local important, ou que vos modifications sont déjà incluses dans les commits rebasés.

**Ce que ça fait :** Réinitialise votre branche locale pour correspondre exactement au distant.

**Attention :** Cela supprimera tous les commits locaux qui ne sont pas sur le distant !

### 2. Rebaser les commits locaux sur le distant

**Idéal pour :** Quand vous avez des commits locaux que vous voulez garder et appliquer par-dessus le nouvel état distant.

**Ce que ça fait :** Ré-applique vos commits locaux par-dessus les nouveaux commits distants, créant de nouveaux SHA de commit.

**Note :** Cela peut nécessiter une résolution de conflits si vos modifications chevauchent les commits rebasés.

### 3. Créer une sauvegarde, puis accepter le distant (le plus sûr)

**Idéal pour :** Quand vous n'êtes pas sûr de quoi faire, ou voulez préserver votre travail pour le revoir plus tard.

**Ce que ça fait :**
1. Crée une branche de sauvegarde (ex. `feature-x-backup-2024-02-14`)
2. Réinitialise votre branche locale pour correspondre au distant

Vous pouvez ensuite examiner la branche de sauvegarde et cherry-pick les commits dont vous avez besoin.

## Option de sauvegarde automatique

PyGitMerge offre une case "Créer automatiquement une sauvegarde" (activée par défaut) qui crée une branche de sauvegarde avant toute action de résolution. Cela fournit un filet de sécurité si vous avez besoin de récupérer votre état original.

## Bonnes pratiques pour éviter les problèmes de force-push

### En tant que membre de l'équipe :
1. **Communiquez :** Prévenez vos coéquipiers avant de force-push une branche partagée
2. **Tirez d'abord :** Tirez toujours les dernières modifications avant de rebaser
3. **Utilisez des branches de fonctionnalité :** Limitez les force-push aux branches de fonctionnalité personnelles

### En tant que reviewer/mainteneur :
1. **Utilisez des commits de fusion** au lieu de squash-and-merge pour les branches partagées
2. **Considérez les branches protégées** qui empêchent le force-push
3. **Documentez les workflows d'équipe** autour du rebasage et du force-push

## Scénarios courants

### Scénario 1 : Un collègue a rebasé pour se mettre à jour depuis main

Votre collègue a rebasé sa branche de fonctionnalité sur la dernière branche main et a force-pushé. Vos commits locaux sont toujours basés sur l'ancienne version.

**Recommandé :** Rebasez vos commits locaux sur le nouveau distant, ou créez d'abord une sauvegarde si vous n'êtes pas sûr.

### Scénario 2 : Une revue de code a résulté en commits squashés

La branche a été squashée dans le cadre de la revue de code. Le contenu est le même, mais la structure des commits a changé.

**Recommandé :** Acceptez la version distante (vos modifications sont déjà là, juste combinées).

### Scénario 3 : Un collègue a accidentellement force-pushé la mauvaise branche

Quelqu'un a force-pushé par erreur et votre travail pourrait être perdu.

**Recommandé :** Créez une sauvegarde, puis acceptez le distant. Votre branche de sauvegarde préserve votre travail pour la récupération.

## Détails techniques

L'algorithme de détection vérifie si les commits parents de vos commits locaux existent dans l'historique du distant en :

1. Obtenant la liste des commits qui sont "en avance" (commits locaux pas sur le distant)
2. Pour chaque commit local, vérifiant si ses commits parents sont accessibles depuis le HEAD distant
3. Si un parent n'est pas accessible, l'amont a probablement été rebasé

Cela détecte le cas courant où les commits ont été réécrits avec des SHA différents, même si le contenu est similaire.

## Voir aussi

- [Rebasage](rebasing.md) - Comprendre git rebase
- [Branches](branches.md) - Travailler avec les branches
- [Distants](remotes.md) - Comprendre les dépôts distants
