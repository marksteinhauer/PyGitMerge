# Dépôts

Un **dépôt** est un projet géré par Git. Il contient vos fichiers et l'historique complet de toutes les modifications jamais effectuées.

## Qu'y a-t-il dans un dépôt ?

### Vos fichiers
Les fichiers réels sur lesquels vous travaillez - code, documents, images, etc.

### Le dossier .git
Un dossier caché appelé `.git` qui stocke :
- L'historique complet de toutes les modifications
- Les informations sur les branches
- Les paramètres de configuration
- Les informations de connexion aux dépôts distants

> **Note :** Ne modifiez jamais le dossier `.git` directement. Laissez Git (ou PyGitMerge) le gérer.

## Types de dépôts

### Dépôt local
Un dépôt sur votre ordinateur. Vous avez un accès complet à tous les fichiers et à l'historique.

### Dépôt distant
Un dépôt sur un serveur (comme GitHub, GitLab ou Bitbucket). Utilisé pour :
- La sauvegarde
- Le partage avec d'autres
- La collaboration

La plupart des workflows utilisent les deux : vous travaillez dans un dépôt local et synchronisez avec un distant.

## Travailler avec les dépôts dans PyGitMerge

### Ouvrir un dépôt existant
1. **Fichier → Ouvrir un dépôt** (`Ctrl+O`)
2. Naviguez jusqu'au dossier contenant le dépôt
3. Sélectionnez le dossier et cliquez sur Ouvrir

PyGitMerge le reconnaîtra comme un dépôt Git s'il contient un dossier `.git`.

### Cloner un dépôt distant
Pour obtenir une copie du dépôt de quelqu'un d'autre :
1. **Fichier → Cloner un dépôt**
2. Entrez l'URL (ex. `https://github.com/user/project.git`)
3. Choisissez où l'enregistrer
4. Cliquez sur Cloner

Cela télécharge le dépôt sur votre ordinateur.

### Créer un nouveau dépôt
Pour commencer à suivre un nouveau projet :
1. **Fichier → Initialiser un dépôt**
2. Choisissez le dossier de votre projet
3. Cliquez sur Initialiser

Git commencera à suivre les modifications dans ce dossier.

## États du dépôt

Les fichiers dans un dépôt peuvent être dans plusieurs états :

| État | Signification |
|------|---------------|
| **Non suivi** | Nouveau fichier, Git ne le connaît pas encore |
| **Modifié** | Changé depuis le dernier commit |
| **Indexé** | Marqué pour être inclus dans le prochain commit |
| **Commité** | Enregistré en toute sécurité dans l'historique Git |

La vue Modifications dans PyGitMerge vous montre exactement quels fichiers sont dans quel état.

## Bonnes pratiques

### Un projet par dépôt
Gardez chaque projet dans son propre dépôt. Ne mélangez pas du code sans rapport.

### Ne suivez pas les fichiers générés
Évitez de suivre les fichiers qui peuvent être régénérés (comme le code compilé). Utilisez un fichier `.gitignore` pour les exclure.

### Commitez souvent
Faites des petits commits fréquents plutôt que des gros commits rares.

## Prochaines étapes

- Apprenez les [commits](commits.md) - enregistrer vos modifications
- Comprenez les [branches](branches.md) - développement parallèle
- Explorez les [dépôts distants](remotes.md) - sauvegarde et collaboration
