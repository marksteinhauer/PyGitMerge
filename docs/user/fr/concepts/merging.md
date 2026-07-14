# Fusion

La **fusion** (merge) combine le travail de deux branches en une seule. C'est ainsi que vous intégrez les fonctionnalités terminées dans votre branche principale.

## Quand fusionner

- Une fonctionnalité est terminée et testée
- Un correctif de bug est prêt à être déployé
- Vous voulez obtenir les mises à jour de la branche principale dans votre branche de fonctionnalité

## Comment fonctionne la fusion

### Fusion en avance rapide (Fast-Forward)
Lorsque la branche cible n'a pas changé depuis que vous avez créé votre branche, Git déplace simplement le pointeur vers l'avant. Aucune "fusion" réelle n'est nécessaire.

```
Avant :
main:     A---B
               \
feature:        C---D

Après (avance rapide) :
main:     A---B---C---D
```

### Fusion à trois voies (Three-Way Merge)
Lorsque les deux branches ont de nouveaux commits, Git crée un nouveau "commit de fusion" qui combine les deux historiques.

```
Avant :
main:     A---B---E
               \
feature:        C---D

Après (commit de fusion M) :
main:     A---B---E---M
               \     /
feature:        C---D
```

## Fusionner dans PyGitMerge

### Fusionner une branche dans la branche actuelle

1. **Basculez vers la branche cible** (généralement `main`)
   - Double-cliquez sur `main` dans la barre latérale

2. **Démarrez la fusion**
   - Clic droit sur la branche que vous voulez fusionner
   - Sélectionnez **Fusionner dans [branche actuelle]**

   Ou utilisez : **Git → Fusionner...**

3. **Vérifiez le résultat**
   - Si réussi, un commit de fusion est créé
   - S'il y a des conflits, l'[éditeur de fusion](../features/merge-editor.md) s'ouvre

### Que se passe-t-il après la fusion

- Tous les commits de la branche source font maintenant partie de la branche cible
- La branche source existe toujours (supprimez-la si vous avez terminé)
- L'historique montre où les branches ont divergé et fusionné

## Conflits de fusion

Parfois, Git ne peut pas combiner automatiquement les modifications - c'est ce qu'on appelle un **conflit**. Cela se produit quand :

- Les deux branches ont modifié les mêmes lignes dans un fichier
- Une branche a supprimé un fichier que l'autre a modifié
- Les deux branches ont ajouté un fichier avec le même nom mais un contenu différent

Voir [Résolution des conflits](conflicts.md) pour savoir comment gérer ces situations.

## Stratégies de fusion

### Commit de fusion (par défaut)
Crée un commit de fusion qui montre l'historique complet des deux branches. Idéal pour préserver l'historique du développement des fonctionnalités.

### Squash et fusion
Combine tous les commits de la branche de fonctionnalité en un seul commit sur la branche cible. Historique plus propre, mais perd les détails des commits individuels.

### Rebasage et fusion
Rejoue les commits de la branche de fonctionnalité au-dessus de la cible. Crée un historique linéaire mais réécrit les hachages des commits.

## Bonnes pratiques

### Fusionnez souvent
Fusionnez fréquemment `main` dans votre branche de fonctionnalité. Cela détecte les conflits tôt quand ils sont plus faciles à résoudre.

### Testez avant de fusionner
Assurez-vous que votre branche de fonctionnalité fonctionne correctement avant de la fusionner dans main.

### Tirez avant de fusionner
Avant de fusionner dans `main`, tirez les dernières modifications depuis le dépôt distant pour vous assurer d'avoir la version actuelle.

### Écrivez de bons messages de commit de fusion
Les messages par défaut comme "Merge branch 'feature'" sont corrects, mais vous pouvez ajouter du contexte sur ce que fait la fonctionnalité.

## Annuler une fusion

### Avant de pousser
Si vous n'avez pas encore poussé la fusion :
- Clic droit sur le commit de fusion → **Annuler** pour défaire le commit de fusion
- Vos branches reviennent à leur état avant fusion

### Après avoir poussé
Si vous avez déjà poussé, vous devrez :
1. Créer un nouveau commit qui annule les modifications de fusion
2. Ou discuter avec votre équipe de l'approche la plus sûre

> **Attention :** Ne forcez jamais le push sur des branches partagées à moins de savoir ce que vous faites.

## Prochaines étapes

- Apprenez à [résoudre les conflits](conflicts.md) quand ils surviennent
- Explorez l'[éditeur de fusion](../features/merge-editor.md) pour la résolution visuelle des conflits
- Comprenez les [dépôts distants](remotes.md) et le push des modifications fusionnées
