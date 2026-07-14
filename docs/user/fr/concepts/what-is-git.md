# Qu'est-ce que Git ?

Git est un **système de contrôle de version** - un outil qui suit les modifications apportées à vos fichiers au fil du temps.

## Pourquoi utiliser le contrôle de version ?

Imaginez que vous rédigez un document. Sans contrôle de version, vous pourriez :
- Sauvegarder des copies comme `rapport_v1.doc`, `rapport_v2.doc`, `rapport_final.doc`, `rapport_final_FINAL.doc`
- Perdre la trace de quelle version contient quelles modifications
- Avoir du mal à annuler des erreurs
- Avoir des difficultés à travailler avec d'autres sur les mêmes fichiers

Git résout tous ces problèmes.

## Ce que Git fait pour vous

### Suit chaque modification
Git se souvient de chaque modification que vous faites. Vous pouvez toujours revenir à n'importe quelle version précédente.

### Explique pourquoi les modifications ont été faites
Chaque ensemble de modifications (appelé "commit") inclut un message expliquant ce qui a été fait et pourquoi.

### Permet la collaboration
Plusieurs personnes peuvent travailler sur le même projet. Git aide à fusionner le travail de chacun.

### Crée des filets de sécurité
Vous avez fait une erreur ? Git facilite l'annulation des modifications, la comparaison des versions et la récupération du travail perdu.

## Concepts clés

### Dépôt
Un **dépôt** (ou "repo") est un projet suivi par Git. Il contient tous vos fichiers ainsi que l'historique complet des modifications.

### Commit
Un **commit** est un instantané de vos fichiers à un moment précis. Pensez-y comme un point de sauvegarde dans un jeu vidéo - vous pouvez toujours y revenir.

### Branche
Une **branche** est une ligne de développement séparée. Vous pourriez avoir une branche principale pour le code stable et des branches de fonctionnalités pour le travail en cours.

### Distant
Un **distant** (remote) est une copie de votre dépôt stockée sur un serveur (comme GitHub). Cela permet la sauvegarde et la collaboration.

## Git vs. PyGitMerge

**Git** est la technologie sous-jacente qui suit les modifications. Il s'utilise normalement via des commandes en ligne de commande comme `git commit` ou `git push`.

**PyGitMerge** est une interface graphique pour Git. Au lieu de taper des commandes, vous utilisez des boutons, des menus et des outils visuels. La puissance de Git, rendue accessible.

## Prochaines étapes

- En savoir plus sur les [dépôts](repositories.md)
- Comprendre comment fonctionnent les [commits](commits.md)
- Explorer les [branches](branches.md) et pourquoi elles sont utiles
