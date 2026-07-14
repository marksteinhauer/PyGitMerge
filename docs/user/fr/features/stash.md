# Remise

La **Remise** vous permet de sauvegarder temporairement du travail non commité sans le commiter. C'est comme un presse-papiers pour vos modifications.

## Référence rapide

[📋 Afficher la carte de référence rapide](card:stash)

## Quand utiliser la remise

### Changer de branche
Vous travaillez sur une fonctionnalité mais devez rapidement corriger un bug sur une autre branche. Remisez votre travail, corrigez le bug, puis restaurez votre travail.

### Récupérer des mises à jour
Vous avez des modifications locales mais devez tirer depuis le distant. Remisez, tirez, puis restaurez.

### Expérimenter
Vous voulez essayer quelque chose mais garder votre travail actuel en sécurité ? Remisez-le d'abord.

### Nettoyer
Vous avez besoin d'un répertoire de travail propre temporairement ? Remisez tout.

## Remiser des modifications

### Remiser toutes les modifications

1. **Git → Remise...** (`Ctrl+Shift+S`), ou
2. Cliquez sur le bouton **Remise** dans la barre latérale

Tous vos fichiers modifiés sont sauvegardés dans la remise et votre répertoire de travail devient propre.

### Remiser avec un message

Lors de la remise, vous pouvez ajouter une description :
1. Choisissez **Remise avec message**
2. Entrez une description comme "WIP: fonctionnalité profil utilisateur"
3. Cliquez sur **Remise**

Les messages vous aident à vous souvenir de ce que contient chaque remise.

### Ce qui est remisé

Par défaut :
- Fichiers suivis modifiés ✓
- Modifications indexées ✓
- Fichiers non suivis ✗ (optionnel)
- Fichiers ignorés ✗

Pour inclure les fichiers non suivis, cochez l'option "Inclure les non suivis".

## Le panneau des remises

Dans la barre latérale gauche, développez **Remises** pour voir vos remises sauvegardées :

```
Remises
├── stash@{0}: WIP: fonctionnalité profil utilisateur
├── stash@{1}: Tentative de correction rapide
└── stash@{2}: Modifications expérimentales
```

La remise la plus récente est en haut (index 0).

## Voir le contenu d'une remise

Avant de restaurer, vous pouvez voir ce qui est dans une remise :

1. Cliquez sur la remise dans le panneau
2. Voyez la liste des fichiers modifiés
3. Cliquez sur un fichier pour voir le diff

## Restaurer des modifications remisées

### Appliquer (garder la remise)

Restaure les modifications mais garde la remise pour plus tard :

1. Clic droit sur la remise
2. Sélectionnez **Appliquer**

Utilisez ceci quand vous pourriez avoir besoin des mêmes modifications à nouveau.

### Pop (appliquer et supprimer)

Restaure les modifications et supprime la remise :

1. Clic droit sur la remise
2. Sélectionnez **Pop**

Utilisez ceci pour les scénarios normaux de "restaurer mon travail".

### Différences

| Action | Restaure les modifications | Supprime la remise |
|--------|---------------------------|-------------------|
| Appliquer | Oui | Non |
| Pop | Oui | Oui |

## Supprimer des remises

### Supprimer une remise

1. Clic droit sur la remise
2. Sélectionnez **Supprimer**
3. Confirmez

### Effacer toutes les remises

1. Clic droit sur l'en-tête **Remises**
2. Sélectionnez **Effacer toutes les remises**
3. Confirmez

> **Attention :** Les remises supprimées ne peuvent pas être récupérées !

## Créer des branches à partir de remises

Si votre remise est devenue quelque chose de significatif :

1. Clic droit sur la remise
2. Sélectionnez **Créer une branche à partir de la remise**
3. Entrez un nom de branche
4. La remise est appliquée à la nouvelle branche

C'est utile quand vous réalisez que votre "expérience rapide" devrait être une vraie branche de fonctionnalité.

## Conflits de remise

Quand vous appliquez ou pop une remise, des conflits peuvent survenir si :
- Le fichier a été modifié à la fois dans la remise et dans votre branche actuelle
- La remise a été créée sur une branche différente

Résolvez les conflits comme les conflits de fusion - l'éditeur de fusion s'ouvrira.

## Workflows courants

### Changement rapide de branche

```
1. Travaille sur une fonctionnalité...
2. Rapport de bug urgent arrive
3. Remiser (sauvegarder le travail actuel)
4. Basculer vers la branche main
5. Corriger le bug, commiter
6. Revenir à la branche de fonctionnalité
7. Pop la remise (restaurer le travail)
8. Continuer le développement de la fonctionnalité
```

### Pull sécurisé

```
1. Avoir des modifications locales
2. Remiser les modifications
3. Tirer depuis le distant
4. Pop la remise
5. Résoudre les conflits éventuels
```

### Essayer quelque chose de risqué

```
1. Remiser l'état actuel fonctionnel
2. Essayer l'expérience risquée
3. Si ça marche : Continuer (optionnellement supprimer la remise)
4. Si ça échoue : Abandonner les modifications, pop la remise
```

## Bonnes pratiques

### Ajouter des messages
Décrivez toujours ce que vous avez remisé. "WIP sur fonctionnalité login" est bien mieux que le défaut "WIP on nom-branche: message-commit".

### Ne pas accumuler les remises
Les remises sont un stockage temporaire, pas permanent. Si vous avez beaucoup de remises, envisagez de créer des vraies branches à la place.

### Vérifier avant de pop
Voyez le contenu de la remise avant de restaurer. Assurez-vous d'appliquer la bonne.

### Remiser fréquemment
Lors des changements de contexte, remisez librement. C'est rapide et réversible.

## Raccourcis clavier

Configurez dans les Préférences, valeurs par défaut courantes :

| Action | Description |
|--------|-------------|
| Remise | Sauvegarder les modifications actuelles dans la remise |
| Pop | Restaurer la remise la plus récente |

## Dépannage

### "Impossible d'appliquer la remise"
Il peut y avoir des conflits entre la remise et l'état actuel. Appliquez quand même et résolvez les conflits.

### "Pas de modifications à remiser"
Votre répertoire de travail est propre. Il n'y a rien à remiser.

### "La remise est obsolète"
La base de code a changé significativement depuis la remise. Envisagez de créer une branche à partir de la remise à la place.

## Prochaines étapes

- Apprenez les [branches](../concepts/branches.md) pour une séparation du travail à plus long terme
- Comprenez la [vue des modifications](changes-view.md) pour commiter au lieu de remiser
- Explorez les [raccourcis clavier](../keyboard-shortcuts.md) pour une remise rapide
