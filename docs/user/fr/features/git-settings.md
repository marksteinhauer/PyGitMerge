# Configuration Git

Le dialogue **Configuration Git** gère tous les paramètres liés à Git séparément des [préférences de l'application](settings.md). Cette séparation garantit que les Préférences s'ouvrent instantanément, tandis que les paramètres Git sont chargés en arrière-plan.

## Ouvrir la Configuration Git

- **Menu :** Edit → Git Configuration...

À l'ouverture, un dialogue de progression apparaît pendant que les valeurs de configuration Git sont lues depuis `git config --global`. Cela évite les blocages de l'interface, surtout sur les systèmes plus lents.

## Backend Git

| Backend | Description |
|---------|-------------|
| **Auto** (par défaut) | Sélection automatique du meilleur backend |
| **pygit2** | Bibliothèque Python native, plus rapide |
| **Git CLI** | Utilise l'outil `git` installé |

## Identité

- **User Name** : Votre nom pour les commits
- **User Email** : Votre adresse e-mail (validation du format active)

> **Note :** Lit et écrit `git config --global user.name / user.email`.

## Valeurs par défaut du dépôt

- **Default Branch** : Nom de branche par défaut pour les nouveaux dépôts (par défaut : `main`)
- **Line Endings** : Conversion des fins de ligne (`core.autocrlf`)
  - **(not set)** — Aucun changement
  - **true** — CRLF au checkout, LF au commit (Windows)
  - **input** — LF uniquement au commit (Linux/macOS)
  - **false** — Aucune conversion

## Pull & Push

- **Pull Strategy** : Comportement du Pull (`pull.rebase`)
  - **false** — Merge (comportement Git par défaut)
  - **true** — Rebase par-dessus le distant
  - **merges** — Rebase en préservant les merges locaux
- **Push Default** : Comportement du Push (`push.default`)
  - **simple** — Push de la branche courante vers upstream
  - **current** — Push vers la branche distante du même nom
  - **matching** — Push de toutes les branches correspondantes

## Paramètres de Clone

- **Default Clone Directory** : Répertoire par défaut pour `git clone` (validation du chemin active)

## Avertissements

- **Warn about uncommitted changes when switching branches** : Avertissement lors du changement de branche avec des modifications non sauvegardées (par défaut : activé)

## Aliases Git

Gérez les aliases Git globaux (`git config --global alias.*`) :
- Le tableau affiche tous les aliases configurés avec nom et commande
- **Add** : Ajouter un nouvel alias
- **Remove** : Supprimer l'alias sélectionné

Les aliases sont écrits dans la configuration Git lors de la sauvegarde (OK).

## Restaurer les valeurs par défaut

Cliquez sur **Restore Defaults** pour rétablir les paramètres de comportement (backend, branche, fins de ligne, pull/push) à leurs valeurs par défaut.

> **Note :** L'identité Git et les Aliases Git ne sont pas réinitialisés, car cela serait trop destructeur.

## Prochaines étapes

- Personnalisez l'apparence et l'éditeur dans les [Paramètres](settings.md)
- Explorez les [Raccourcis clavier](../keyboard-shortcuts.md)
- Découvrez les [Opérations distantes](remote-operations.md)
