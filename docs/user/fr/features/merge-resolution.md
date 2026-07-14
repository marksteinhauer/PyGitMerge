# Résolution de Fusion

La fenêtre **Résolution de Fusion** est le centre névralgique de PyGitMerge pour gérer les conflits de fusion. Elle vous donne une vue d'ensemble de tous les fichiers en conflit et vous permet de les résoudre un par un.

## Ouverture de la fenêtre de résolution de fusion

La fenêtre s'ouvre automatiquement lorsqu'une fusion produit des conflits. Vous pouvez également l'ouvrir à partir du menu lorsqu'une fusion inachevée est détectée.

## Disposition

La fenêtre est divisée en deux zones principales :

### Panneau gauche : Liste des conflits

Un tableau affichant tous les fichiers en conflit avec :

| Colonne | Description |
|---------|-------------|
| **Fichier** | Chemin du fichier en conflit |
| **Type** | Le type de conflit (contenu, suppression/modification, etc.) |
| **Statut** | Si le conflit est résolu ou toujours en attente |

Les fichiers résolus sont affichés avec un fond vert, les fichiers en attente avec un fond jaune.

### Panneau droit : Aperçu Diff

Lorsque vous sélectionnez un fichier dans la liste des conflits, le panneau droit affiche un aperçu **diff unifié** — une vue codée par couleur des modifications :

- **Lignes vertes** (`+`) — Contenu ajouté
- **Lignes rouges** (`-`) — Contenu supprimé
- **En-têtes bleus** (`@@`) — Marqueurs de section montrant où les modifications se produisent

Cet aperçu vous aide à comprendre le conflit avant d'ouvrir l'éditeur complet.

## Résolution des conflits

### Aperçu rapide (clic simple)

Cliquez sur un fichier dans la liste des conflits pour voir son diff unifié sur le côté droit. Cela vous permet de parcourir rapidement les conflits.

### Ouvrir l'éditeur de fusion

Il existe trois façons d'ouvrir l'[éditeur de fusion à 3 voies](merge-editor.md) complet pour un conflit :

1. **Double-cliquez** sur un fichier dans la liste des conflits
2. Cliquez sur le bouton **Voir / Résoudre – Ouvrir l'éditeur de merge** sous la liste des conflits
3. Cliquez sur le bouton **Ouvrir l'éditeur de merge** en haut à droite de l'aperçu du diff

Dans l'éditeur de fusion, vous pouvez :

- Voir les deux versions côte à côte
- Accepter les modifications de chaque côté
- Éditer manuellement le résultat
- Utiliser la version de base pour le contexte

Après l'enregistrement dans l'éditeur de fusion, le conflit est marqué comme résolu et indexé automatiquement.

## Barre d'outils

| Élément | Description |
|---------|-------------|
| **Actualiser** | Recharger la liste des conflits (par exemple, après avoir résolu un conflit en externe) |
| **Barre de statut** | Affiche la progression : « 3/7 conflits résolus (4 restants) » |
| **?** | Ouvrir cette page d'aide |

La barre de statut devient verte lorsque tous les conflits sont résolus.

## Boutons en bas

### Abandonner la fusion

Annule la fusion entière et réinitialise votre répertoire de travail à l'état avant le démarrage de la fusion. **Toutes les résolutions de conflits seront perdues.**

Utilisez cette option lorsque vous réalisez que la fusion était prématurée ou que les mauvaises branches ont été fusionnées.

### Terminer la fusion

Disponible uniquement lorsque **tous les conflits sont résolus**. Crée le commit de fusion et termine la fusion.

Avant de terminer, PyGitMerge demande une confirmation et affiche les branches en cours de fusion.

## Flux de travail typique

1. **Examiner** — Passez en revue la liste des conflits pour voir quels fichiers sont affectés
2. **Aperçu** — Cliquez sur les fichiers pour voir l'aperçu diff sur la droite
3. **Résoudre** — Double-cliquez sur chaque fichier pour ouvrir l'éditeur de fusion et le résoudre
4. **Vérifier** — Vérifiez que la barre de statut affiche tous les conflits résolus
5. **Terminer** — Cliquez sur **Terminer la fusion** pour créer le commit de fusion

## Conseils

### Commencer par les conflits simples
Résolvez d'abord les conflits faciles (changements d'une seule ligne, espaces blancs uniquement) pour prendre de l'élan.

### Utiliser l'aperçu
L'aperçu diff vous aide à prioriser — abordez d'abord les changements les plus petits pour réduire rapidement la liste.

### Ne pas paniquer face à de nombreux conflits
Un grand nombre de conflits inclut souvent de nombreux conflits triviaux. La liste des conflits vous aide à les traiter systématiquement.

### Fermer en toute sécurité
Si vous fermez la fenêtre alors que des conflits restent, PyGitMerge demande une confirmation. La fusion reste en cours — vous pouvez rouvrir la fenêtre de résolution ultérieurement pour continuer.

## Sujets connexes

- [Éditeur de fusion](merge-editor.md) — L'éditeur à 3 voies pour résoudre les conflits individuels
- [Conflits](../concepts/conflicts.md) — Pourquoi les conflits se produisent et comment les prévenir
- [Fusion](../concepts/merging.md) — Informations générales sur la fusion dans Git
