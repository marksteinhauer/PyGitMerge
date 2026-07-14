# Extraire un commit (HEAD détaché)

**Extraire un commit** vous permet de visualiser votre dépôt à n'importe quel point de l'historique. Vos fichiers se mettent à jour pour correspondre à un ancien commit, vous permettant d'explorer, de tester ou de créer des branches à partir d'états passés.

## Référence rapide

Quand vous extrayez un commit (au lieu d'une branche), vous entrez dans l'état **HEAD détaché** - un mode spécial pour visualiser l'historique.

## Quand utiliser Extraire un commit

### Explorer l'ancien code
Vous voulez voir comment une fonctionnalité fonctionnait dans une version précédente, ou revoir le code avant une refactorisation majeure.

### Tester un état passé
Vérifier si un bug existait dans une ancienne version, ou tester si une fonctionnalité fonctionnait avant des modifications récentes.

### Créer une branche à partir du passé
Démarrer une nouvelle branche à partir d'un point spécifique de l'historique, peut-être pour créer un correctif pour une ancienne version.

### Investiguer des problèmes
Trouver quand un bug a été introduit en extrayant des commits et en testant à chaque point (bisection).

### Comparer des implémentations
Basculer entre différents commits pour comparer comment quelque chose a été implémenté à différents moments.

## Comprendre le HEAD détaché

### État normal (sur une branche)
```
main ──> C1 ── C2 ── C3
                      ↑
                    HEAD pointe vers la branche
```

Quand vous êtes sur une branche, HEAD pointe vers la branche, et les commits font avancer la branche.

### État HEAD détaché
```
main ──> C1 ── C2 ── C3
         ↑
       HEAD pointe directement vers le commit
```

Quand vous extrayez un commit spécifique, HEAD pointe directement vers ce commit au lieu d'une branche. Vous êtes dans l'état "HEAD détaché".

### Ce que cela signifie

**Vous pouvez :**
- Voir les fichiers tels qu'ils étaient à ce commit
- Exécuter et tester l'ancien code
- Créer de nouvelles branches à partir de ce point
- Explorer en toute sécurité sans affecter aucune branche

**Mais :**
- Si vous faites des commits, ils n'appartiendront à aucune branche
- Ces commits peuvent être perdus si vous ne créez pas de branche
- Vous n'êtes pas "sur" une branche - vous êtes à un point spécifique dans le temps

## Extraire un commit

### Depuis la vue Historique

1. Ouvrez l'onglet **Historique**
2. Trouvez le commit que vous voulez voir
3. Faites un clic droit sur le commit
4. Sélectionnez **Extraire le commit**
5. Confirmez si vous avez des modifications non commitées

Vos fichiers correspondent maintenant à l'état de ce commit.

### Indicateur visuel

En HEAD détaché :
- Le panneau des branches affiche **"HEAD détaché à [hash-commit]"**
- La barre d'état affiche l'état détaché
- L'indicateur de branche actuelle affiche le hash du commit au lieu d'un nom de branche

## Travailler en HEAD détaché

### Activités sûres

**Visualisation et test**
- Lire les fichiers sources
- Exécuter l'application
- Exécuter les tests
- Vérifier si une fonctionnalité existe
- Vérifier si un bug est présent

Ce sont des actions complètement sûres - vous ne faites que regarder.

### Faire des modifications

**Si vous voulez faire des modifications :**

1. **Créez d'abord une branche** avant de commiter :
   ```
   Clic droit sur le commit actuel → Créer une branche
   ```

2. **Ou** faites des modifications et des commits, puis créez une branche avant de basculer :
   ```
   Après avoir commité, créer une branche : Git → Créer une branche
   ```

**Pourquoi ?** Les commits faits en HEAD détaché ne sont sur aucune branche. Si vous basculez sans créer de branche, ces commits deviennent inaccessibles et seront supprimés par le garbage collector après ~30 jours.

## Retourner à une branche

### Extraire n'importe quelle branche

1. Ouvrez le panneau **Branches**
2. Double-cliquez sur n'importe quelle branche (généralement `main`)
3. Vos fichiers se mettent à jour vers le dernier commit de cette branche
4. Vous n'êtes plus en HEAD détaché

### Si vous avez fait des commits

Si vous avez fait des commits en HEAD détaché :

**Option 1 : Créer une branche**
```
1. Avant de quitter le HEAD détaché
2. Git → Créer une branche ou clic droit dans le panneau des branches
3. Nommer la branche (ex. "résultats-expérience")
4. La branche est créée à votre position actuelle
5. Vos commits sont maintenant sauvegardés sur cette branche
```

**Option 2 : Fusionner dans une branche existante**
```
1. Noter le hash du commit (affiché dans la barre d'état)
2. Extraire la branche cible (ex. main)
3. Git → Cherry-Pick → Entrer le hash du commit
4. Les modifications sont appliquées à votre branche
```

**Option 3 : Abandonner les commits**
```
1. Simplement extraire n'importe quelle branche
2. Git avertit : "Vous quittez le HEAD détaché avec du travail non commité"
3. Confirmer pour abandonner
4. Les commits sont abandonnés (mais récupérables via reflog pendant ~30 jours)
```

## Créer une branche à partir d'un commit

C'est l'une des applications les plus utiles de l'extraction de commit.

### Workflow

1. **Trouvez le commit** dans la vue Historique
2. **Extrayez le commit**
3. **Créez une nouvelle branche** à partir de ce point :
   ```
   Clic droit dans le panneau des branches → Créer une branche
   Entrer le nom : "hotfix-v2.0" ou "feature-depuis-ancienne-base"
   ```
4. **Faites vos modifications** sur la nouvelle branche
5. **Commitez normalement** - vous êtes maintenant sur une branche normale

### Cas d'utilisation

**Correctif pour une ancienne version**
```
1. Extraire le commit de la version v2.0
2. Créer la branche "hotfix-2.0.1"
3. Corriger le bug
4. Commiter et étiqueter comme v2.0.1
5. Cherry-pick la correction vers main si nécessaire
```

**Fonctionnalité basée sur l'ancien code**
```
1. Extraire le commit avant la refactorisation majeure
2. Créer la branche "feature-ancienne-api"
3. Implémenter la fonctionnalité avec l'ancienne architecture
4. Fusionner ou garder séparé pour le support legacy
```

## Sécurité et modifications non commitées

### Avertissement de modifications non commitées

Si vous essayez d'extraire un commit alors que vous avez des modifications non commitées :

**Si les modifications seraient écrasées :**
- Git empêche l'extraction
- Avertissement : "Vos modifications locales seraient écrasées"
- Vous devez **commiter**, **remiser** ou **abandonner** les modifications d'abord

**Si les modifications ne sont pas en conflit :**
- L'extraction réussit
- Vos modifications non commitées viennent avec vous
- Elles apparaissent comme des modifications à l'ancien commit

### Bonne pratique

Avant d'extraire des commits :
1. **Commitez** vos modifications, ou
2. **Remisez** vos modifications, ou
3. **Assurez-vous que le répertoire de travail est propre**

Cela évite la confusion et la perte potentielle de données.

## Workflows courants

### Vérifier qu'un bug existe dans une ancienne version

```
1. Extraire le commit d'avant la correction de bug suspectée
2. Exécuter les tests ou reproduire le scénario du bug
3. Confirmer que le bug existe (ou non)
4. Extraire la branche main pour revenir
5. Documenter les résultats
```

### Parcourir une implémentation historique

```
1. Trouver le commit pertinent dans l'historique
2. Extraire le commit
3. Lire les fichiers sources
4. Prendre des notes ou copier des patterns utiles
5. Extraire la branche actuelle
6. Appliquer les apprentissages au code actuel
```

### Bisection pour trouver l'introduction d'un bug

```
1. Extraire un ancien commit (fonctionnel connu)
2. Test - fonctionne ✓
3. Extraire le commit au milieu
4. Test - cassé ✗
5. Réduire la plage
6. Trouver le commit exact qui a introduit le bug
7. Extraire main
8. Corriger le bug avec le contexte
```

### Récupérer du code d'une ancienne version

```
1. Extraire le commit avec le code dont vous avez besoin
2. Copier le code/les fichiers pertinents
3. Extraire main
4. Coller et intégrer le code récupéré
5. Adapter à la base de code actuelle
```

## Extraction vs. autres opérations

### Extraire un commit vs. Reset

| Opération | Change le pointeur de branche | Affecte l'historique | Sûr pour les branches partagées |
|-----------|------------------------------|---------------------|--------------------------------|
| **Extraction** | Non (HEAD détaché) | Non | Oui ✓ |
| **Reset** | Oui (déplace la branche) | Oui | Non ✗ |

**L'extraction** est en lecture seule pour les branches - elle ne change aucun pointeur de branche. **Reset** réécrit l'historique en déplaçant les branches.

### Extraire un commit vs. Extraire une branche

| Opération | Résultat | Utilisation typique |
|-----------|----------|---------------------|
| **Extraire un commit** | HEAD détaché | Voir l'historique |
| **Extraire une branche** | Sur une branche | Travail régulier |

**Extraire un commit** est pour explorer. **Extraire une branche** est pour travailler.

## Comprendre les messages d'avertissement

### "HEAD est maintenant à [hash-commit]"

C'est normal lors de l'entrée en HEAD détaché. Cela vous informe où HEAD pointe.

### "Vous êtes dans l'état 'HEAD détaché'"

Le rappel de Git que vous visualisez un commit spécifique, pas sur une branche. Le message inclut des instructions pour créer une branche si nécessaire.

### "Attention : vous laissez [commits] derrière vous"

Vous avez fait des commits en HEAD détaché et vous basculez sans créer de branche. Ces commits seront perdus à moins que vous ne créiez d'abord une branche.

## Bonnes pratiques

### Utiliser pour la visualisation uniquement

Le HEAD détaché est parfait pour l'exploration en lecture seule. Pour faire des modifications, créez d'abord une branche.

### Créer une branche si vous faites des modifications

Si vous réalisez que vous voulez garder le travail fait en HEAD détaché :
1. Créez immédiatement une branche
2. Ne comptez pas sur le fait de vous souvenir de la créer plus tard

### Noter les hash de commit

Lors d'investigations, notez les hash de commit que vous extrayez. Cela aide à documenter votre processus d'investigation.

### Retourner à une branche quand vous avez terminé

Ne laissez pas votre dépôt dans l'état HEAD détaché. Extrayez toujours une branche avant de fermer PyGitMerge.

### Utiliser des noms de branche descriptifs

Lors de la création de branches à partir d'anciens commits, utilisez des noms qui expliquent pourquoi :
- `hotfix-v1.2-bug-connexion`
- `feature-depuis-api-stable`
- `investigation-crash-mars-2023`

## Avancé : Commits en HEAD détaché

Si vous avez accidentellement fait des commits en HEAD détaché et basculé :

### Récupération

1. **Trouver le hash du commit :**
   ```bash
   git reflog
   ```
   Chercher les entrées montrant vos commits en HEAD détaché

2. **Créer une branche pointant vers lui :**
   ```
   Clic droit dans l'historique (si visible) → Créer une branche
   Ou : Git → Créer une branche → Entrer le hash du commit
   ```

3. **Ou cherry-pick des commits spécifiques :**
   ```
   Extraire la branche cible
   Clic droit sur le commit perdu → Cherry-Pick
   ```

Les commits restent dans la base de données d'objets de Git pendant ~30 jours même s'ils ne sont sur aucune branche.

## Dépannage

### "Impossible d'extraire : modifications non commitées"

Vous avez des modifications locales qui seraient écrasées :
- **Commitez**-les d'abord
- **Remisez**-les temporairement
- **Abandonnez**-les si non nécessaires

### "Avertissement HEAD détaché à chaque action"

C'est normal - Git vous le rappelle fréquemment car c'est un état inhabituel. Créez une branche ou extrayez une branche pour arrêter les avertissements.

### "Commits perdus après avoir quitté le HEAD détaché"

Les commits faits en HEAD détaché sans créer de branche ne sont pas perdus immédiatement :
- Utilisez `git reflog` pour les trouver
- Créez une branche pointant vers le commit
- Ou cherry-pick-les vers une branche

### "Impossible de pousser en HEAD détaché"

Vous ne pouvez pas pousser car HEAD ne pointe pas vers une branche :
1. Créez d'abord une branche
2. Puis poussez la branche normalement

## Raccourcis clavier

| Action | Raccourci |
|--------|-----------|
| Extraire un commit | Clic droit dans Historique → Extraire |
| Créer une branche | `Ctrl+Shift+B` |
| Retourner à main | Double-clic sur `main` dans le panneau Branches |

## Prochaines étapes

- Apprenez [reset](reset.md) pour déplacer les pointeurs de branche
- Comprenez les [branches](branches.md) pour créer et gérer des branches
- Explorez la [vue historique](history.md) pour naviguer dans les commits
- Lisez sur [cherry-pick](history.md#cherry-pick) pour appliquer des commits spécifiques
