# Réinitialiser au commit

**Reset** déplace le pointeur de votre branche actuelle vers un commit différent, "annulant" effectivement des commits. Selon le mode, il peut conserver ou abandonner vos modifications.

## Référence rapide

Reset est un outil puissant pour réécrire l'historique. Utilisez-le avec précaution, surtout sur les branches partagées.

## Quand utiliser Reset

### Annuler des commits récents
Vous avez commité quelque chose par erreur ou voulez refaire vos derniers commits. Reset vous permet de remonter dans le temps.

### Réorganiser les commits
Vous avez plusieurs petits commits mais voulez les combiner en un seul commit logique. Reset jusqu'avant ces commits, puis créez un seul nouveau commit.

### Abandonner des expérimentations locales
Vous avez essayé quelque chose qui n'a pas fonctionné. Hard reset vers un état connu et fonctionnel.

### Nettoyer avant de pousser
Vous avez des commits locaux qui ne sont pas prêts à être partagés. Reset pour mieux les organiser avant de pousser.

> **Attention :** Reset réécrit l'historique. Ne jamais reset des commits que vous avez déjà poussés vers une branche partagée (comme `main` sur GitHub), sauf si vous vous coordonnez avec votre équipe.

## Comprendre les modes de Reset

Reset a trois modes qui contrôlent ce qui arrive à vos fichiers :

| Mode | Pointeur de branche | Zone d'index | Répertoire de travail |
|------|---------------------|--------------|----------------------|
| **Soft** | Se déplace vers la cible | Inchangé (garde l'indexé) | Inchangé (garde les fichiers) |
| **Mixed** | Se déplace vers la cible | Reset vers la cible | Inchangé (garde les fichiers) |
| **Hard** | Se déplace vers la cible | Reset vers la cible | Reset vers la cible |

### Reset Soft
- **Déplace** le pointeur de branche
- **Garde** les modifications indexées (prêtes à commiter)
- **À utiliser quand :** Vous voulez refaire un commit avec un meilleur message ou combiner des commits

**Exemple :**
```
Avant :  C1 - C2 - C3 (HEAD)
Après :  C1 (HEAD)
         Les modifications de C2 et C3 sont indexées
```

### Reset Mixed (par défaut)
- **Déplace** le pointeur de branche
- **Désindexe** les modifications (pas prêtes à commiter)
- **Garde** les fichiers modifiés
- **À utiliser quand :** Vous voulez refaire des commits et ré-indexer les fichiers sélectivement

**Exemple :**
```
Avant :  C1 - C2 - C3 (HEAD)
Après :  C1 (HEAD)
         Les modifications de C2 et C3 existent mais ne sont pas indexées
```

### Reset Hard
- **Déplace** le pointeur de branche
- **Abandonne** toutes les modifications
- **Réinitialise** le répertoire de travail pour correspondre au commit cible
- **À utiliser quand :** Vous voulez complètement abandonner les modifications et revenir à un état propre

**Exemple :**
```
Avant :  C1 - C2 - C3 (HEAD)
Après :  C1 (HEAD)
         Les modifications de C2 et C3 sont perdues définitivement
```

> **Danger :** Le hard reset supprime définitivement les modifications. Assurez-vous de ne pas en avoir besoin avant de procéder.

## Effectuer un Reset

### Depuis la vue Historique

1. Ouvrez l'onglet **Historique**
2. Trouvez le commit vers lequel vous voulez reset
3. Clic droit sur le commit
4. Sélectionnez **Réinitialiser à ce commit**
5. Choisissez le mode de reset :
   - **Soft** - Garder les modifications indexées
   - **Mixed** - Garder les modifications non indexées (par défaut)
   - **Hard** - Abandonner toutes les modifications
6. Confirmez l'opération

### Confirmation de Reset

Avant le reset, vous verrez une boîte de dialogue de confirmation affichant :
- Hash et message du commit cible
- Hash et message du commit actuel
- Nombre de commits qui seront "annulés"
- Mode de reset sélectionné
- Avertissement si vous utilisez le hard reset

## Workflows courants

### Modifier plusieurs commits

Vous voulez combiner les 3 derniers commits en un seul :

```
1. Voir l'historique
2. Reset (soft) 3 commits en arrière
3. Toutes les modifications sont indexées
4. Créer un seul commit avec les modifications combinées
```

### Corriger le message de commit

Vous avez fait une faute dans le dernier message de commit :

```
1. Reset (soft) vers le commit parent
2. Les modifications restent indexées
3. Commiter à nouveau avec le message corrigé
```

> **Note :** Pour juste le dernier commit, utilisez plutôt **Modifier le dernier commit** - c'est plus simple !

### Refaire l'organisation des fichiers

Vous avez commité des fichiers mais voulez les réorganiser :

```
1. Reset (mixed) vers avant les commits
2. Les modifications existent mais ne sont pas indexées
3. Indexer les fichiers dans les groupes souhaités
4. Créer de nouveaux commits avec une meilleure organisation
```

### Abandonner le travail expérimental

Votre expérience a échoué et vous voulez repartir de zéro :

```
1. Reset (hard) vers avant l'expérience
2. Le répertoire de travail est propre
3. Repartir d'un état connu et fonctionnel
```

## Contrôles de sécurité

### Modifications non commitées

Si vous avez des modifications non commitées lors du reset :

- **Soft/Mixed :** Les modifications non commitées sont préservées (elles fusionnent avec les modifications du reset)
- **Hard :** Vous serez averti que les modifications non commitées seront perdues

### Commits poussés

PyGitMerge **vous avertit** si vous êtes sur le point de reset des commits qui ont été poussés vers un distant. C'est dangereux car :

- D'autres membres de l'équipe peuvent avoir basé leur travail sur ces commits
- Vous devrez faire un force-push pour mettre à jour le distant (risqué !)
- Cela peut causer de la confusion et des conflits de fusion pour les collaborateurs

**Si vous devez reset des commits poussés :**
1. Coordonnez d'abord avec votre équipe
2. Assurez-vous que personne d'autre ne travaille sur la branche
3. Après le reset, vous devrez faire un force-push : `git push --force`

> **Bonne pratique :** Utilisez `revert` au lieu de `reset` pour les commits qui ont été poussés. Revert crée de nouveaux commits qui annulent les modifications, ce qui est plus sûr pour la collaboration.

## Récupération après erreurs

### "J'ai fait un reset trop loin !"

Si vous avez fait un reset vers le mauvais commit, vous pouvez revenir :

1. Ouvrez la vue **Historique**
2. Cherchez le commit depuis lequel vous avez accidentellement fait le reset (il est toujours dans le dépôt)
3. Faites un reset vers ce commit
4. Ou utilisez `git reflog` dans un terminal pour trouver le SHA du commit

Git garde les commits pendant environ 30 jours même après qu'ils soient "supprimés" de la branche.

### "J'ai fait un hard reset et perdu mes modifications !"

Malheureusement, si vous avez fait un hard reset et abandonné des modifications qui n'étaient pas commitées :
- **Les modifications non commitées sont perdues définitivement** - elles n'étaient jamais dans la base de données de Git
- **Les modifications commitées peuvent être récupérées** - utilisez reflog pour trouver l'ancien SHA du commit

C'est pourquoi la boîte de dialogue de confirmation avertit fortement sur le hard reset.

## Reset vs. autres opérations

### Reset vs. Revert

| Opération | Historique | Sûr pour commits poussés | Cas d'utilisation |
|-----------|------------|-------------------------|-------------------|
| **Reset** | Réécrit (supprime les commits) | Non | Travail local uniquement |
| **Revert** | Ajoute un nouveau commit | Oui | Annuler des commits poussés |

**Reset** supprime les commits de l'historique. **Revert** garde tout l'historique et ajoute un nouveau commit qui annule les modifications.

### Reset vs. Checkout

| Opération | Change la branche | Change les fichiers de travail | Cas d'utilisation |
|-----------|-------------------|-------------------------------|-------------------|
| **Reset** | Oui (déplace le pointeur de branche) | Optionnel (dépend du mode) | Annuler des commits |
| **Checkout** | Non (HEAD détaché) | Oui | Voir un ancien état |

**Reset** déplace votre branche. **Checkout** laisse votre branche tranquille et regarde juste les anciens commits.

### Reset vs. Amend

| Opération | Commits affectés | Cas d'utilisation |
|-----------|------------------|-------------------|
| **Reset** | Plusieurs commits | Annuler plusieurs commits |
| **Amend** | Dernier commit uniquement | Corriger le commit le plus récent |

**Amend** est un raccourci pour reset un commit et recommiter. Utilisez amend pour le dernier commit, reset pour plusieurs commits.

## Bonnes pratiques

### Toujours vérifier d'abord
Avant de faire un reset, vérifiez :
- Quels commits seront affectés
- Si ces commits ont été poussés
- Quel mode de reset vous avez besoin

### Utiliser Soft pour le nettoyage de commits
Le reset soft est le plus sûr - il garde tout votre travail, il désindexe juste les commits.

### Éviter le Hard Reset sauf si certain
Le hard reset est destructif. Utilisez-le uniquement quand vous êtes certain de vouloir abandonner les modifications.

### Ne pas reset les branches partagées
Ne jamais reset `main`, `develop`, ou toute branche sur laquelle d'autres travaillent. Utilisez plutôt `revert`.

### Créer une branche de sauvegarde
Avant un reset majeur, créez une branche de sauvegarde :
```
1. Créer la branche "backup-avant-reset" à la position actuelle
2. Effectuer le reset
3. Si quelque chose ne va pas, checkout la branche de sauvegarde
4. Supprimer la branche de sauvegarde quand vous êtes confiant
```

## Dépannage

### "Impossible de reset : vous avez des modifications non commitées"

Votre répertoire de travail a des modifications qui seraient perdues par le hard reset :
- Commitez ou remisez vos modifications d'abord
- Ou utilisez le reset soft/mixed pour préserver les modifications

### "Le reset n'a pas annulé les modifications que j'attendais"

Vérifiez quel mode de reset vous avez utilisé :
- Soft : Les modifications restent indexées
- Mixed : Les modifications restent mais ne sont pas indexées
- Hard : Les modifications sont abandonnées

Les fichiers peuvent encore être modifiés si vous avez utilisé le reset soft ou mixed.

### "J'ai fait un reset mais je ne peux plus pousser maintenant"

Si vous avez fait un reset de commits qui étaient déjà poussés, Git rejette le push car :
- Votre branche est maintenant "en retard" sur le distant
- C'est un mécanisme de sécurité

Pour pousser quand même (coordonnez d'abord avec l'équipe) :
```bash
git push --force
```

> **Attention :** Le force push peut causer des problèmes pour les collaborateurs. Utilisez avec précaution !

## Raccourcis clavier

| Action | Raccourci |
|--------|-----------|
| Reset (depuis l'Historique) | `Ctrl+Shift+R` sur le commit sélectionné |

Configurez des raccourcis supplémentaires dans [Paramètres](settings.md).

## Prochaines étapes

- Apprenez [revert](history.md#revert) pour annuler des commits poussés en toute sécurité
- Comprenez le [HEAD détaché](checkout-commit.md) lors de l'exploration d'anciens commits
- Explorez la [remise](stash.md) pour sauvegarder temporairement du travail non commité
- Lisez les [bonnes pratiques de commit](../best-practices/commit-messages.md)
