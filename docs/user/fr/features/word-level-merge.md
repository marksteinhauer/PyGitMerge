# Fusion au niveau des mots

**Disponible depuis** : v1.0.35

La fusion au niveau des mots vous permet de fusionner des lignes longues en les divisant en "mots" individuels basés sur un délimiteur. Cela facilite grandement la résolution de conflits dans les données structurées comme les listes CSV, les attributs XML ou les listes de chemins.

## Quand l'utiliser

La fusion au niveau des mots est particulièrement utile pour :

- **Données CSV/TSV** : Longues listes séparées par des virgules ou des tabulations
- **Attributs XML** : Listes de processus ou valeurs de configuration
- **Tableaux JSON** : Tableaux écrits sur une seule ligne
- **Variables de chemin** : `PATH`, `PYTHONPATH`, listes d'imports
- **Toute donnée structurée** où les différences sont difficiles à repérer sur des lignes longues

### Exemple de problème

Sans la fusion au niveau des mots, ce conflit est difficile à résoudre :

```xml
OURS:   <processProperty>/Services/A.proc,/Services/B.proc,/Services/C.proc,/Services/D.proc</processProperty>
THEIRS: <processProperty>/Services/A.proc,/Services/C.proc,/Services/D.proc,/Services/E.proc</processProperty>
```

**Question** : Quel service a été ajouté ? Lequel a été supprimé ? Y en a-t-il eu de réordonnés ?

### Avec la fusion au niveau des mots

La même ligne divisée par virgule devient :

```
1. /Services/A.proc     ✓ Identique
2. /Services/B.proc     - Supprimé dans THEIRS
3. /Services/C.proc     ✓ Identique
4. /Services/D.proc     ✓ Identique
5. /Services/E.proc     + Nouveau dans THEIRS
```

Maintenant c'est évident : `B.proc` a été supprimé, `E.proc` a été ajouté.

---

## Comment l'utiliser

### Étape 1 : Ouvrir la fusion au niveau des mots

Dans l'éditeur de fusion, faites un clic droit sur une ligne avec un conflit :

1. Clic droit sur la ligne que vous voulez fusionner
2. Sélectionnez **"Ouvrir la fusion au niveau des mots..."**
3. Ou utilisez le raccourci clavier : `Ctrl+Shift+W`

### Étape 2 : Choisir le délimiteur

Une boîte de dialogue apparaît vous demandant de choisir comment diviser la ligne :

**Délimiteurs courants** :
- **Virgule** (`,`) - pour CSV, listes d'attributs XML
- **Point-virgule** (`;`) - pour PATH Windows
- **Slash** (`/`) - pour les chemins Unix
- **Espace** - pour les listes de mots simples
- **Tabulation** - pour les données TSV
- **Pipe** (`|`) - pour certains fichiers de configuration
- **Personnalisé** - entrez n'importe quel délimiteur ou regex

**Détection automatique** : PyGitMerge détecte automatiquement le délimiteur le plus probable et le met en surbrillance.

**Aperçu** : La boîte de dialogue affiche un aperçu des 10 premiers éléments après division, pour que vous puissiez vérifier que le délimiteur est correct.

**Options** :
- **Préserver les espaces** : Garder les espaces autour du délimiteur (ex. `a, b` vs `a,b`)
- **Traiter les consécutifs comme un seul** : Ignorer les éléments vides entre délimiteurs consécutifs

### Étape 3 : Fusionner les mots

L'éditeur de fusion au niveau des mots s'ouvre avec une disposition familière à 3 panneaux :

```
┌─────────────────────────────────────────────────────┐
│ Éditeur de fusion au niveau des mots         [X]   │
│ Fichier: config.xml > Ligne 42 > Délimiteur: ','   │
├─────────────────────────────────────────────────────┤
│ OURS (5 éléments) │ RÉSULTAT        │ THEIRS (6 él.)│
│                   │                 │               │
│ item1             │ item1           │ item1         │ ✓ Identique
│ item2             │ item2           │ item2         │ ✓ Identique
│ item3             │ [CONFLIT]       │ [SUPPRIMÉ]    │ - Supprimé
│ item4             │ item4           │ item4         │ ✓ Identique
│ (fantôme)         │ (fantôme)       │ item5         │ + Nouveau
│                   │                 │               │
├─────────────────────────────────────────────────────┤
│ [< Préc] [Suiv >] [Prendre Ours] [Prendre Theirs]   │
│                                   [Annuler] [Sauver]│
└─────────────────────────────────────────────────────┘
```

Utilisez toutes les fonctionnalités de fusion familières :
- Naviguer entre les modifications avec `Ctrl+[` / `Ctrl+]`
- **Prendre Ours** / **Prendre Theirs** pour les éléments individuels
- **Prendre les deux** pour garder les deux versions
- **Supprimer** pour retirer un élément
- Édition manuelle dans le panneau Résultat

### Étape 4 : Sauvegarder

Quand vous avez terminé la fusion :

1. Cliquez sur **Sauvegarder** ou appuyez sur `Ctrl+S`
2. Les mots sont rejoints en une seule ligne avec le délimiteur original
3. Le résultat est inséré dans l'éditeur de fusion principal

---

## Cas d'utilisation et exemples

### Données CSV

**Ligne originale** :
```
name,email,phone,address,city,zip,country,status
```

**Délimiteur** : `,`

**Résultat** : Chaque champ devient une ligne séparée pour une comparaison et fusion faciles.

### Liste de processus XML

**Ligne originale** :
```xml
<processProperty>/Services/OMS/QueueListener.process,/Services/OMS/MockServer.process,/Services/Library/OnError.process</processProperty>
```

**Délimiteur** : `,`

**Résultat** : Chaque chemin de processus sur sa propre ligne, rendant les ajouts/suppressions évidents.

### Variable PATH

**Ligne originale** :
```bash
PATH=/usr/bin:/usr/local/bin:/opt/bin:/home/user/bin
```

**Délimiteur** : `:`

**Résultat** : Chaque répertoire sur sa propre ligne.

### Tableau JSON (ligne unique)

**Ligne originale** :
```json
{"items": ["item1", "item2", "item3", "item4"]}
```

**Délimiteur** : `, ` (virgule + espace)

**Résultat** : Chaque élément séparé pour comparaison.

### Instructions d'import

**Ligne originale** :
```python
from module import ClassA, ClassB, ClassC, ClassD
```

**Délimiteur** : `, `

**Résultat** : Chaque classe importée sur sa propre ligne.

---

## Fonctionnalités avancées

### Changer le délimiteur

Si vous avez choisi le mauvais délimiteur :

1. Cliquez sur **Changer le délimiteur** dans la barre d'outils
2. La boîte de dialogue du délimiteur se rouvre
3. Sélectionnez un nouveau délimiteur
4. L'éditeur redivise avec le nouveau délimiteur

### Délimiteurs personnalisés

Pour les délimiteurs non standard :

1. Sélectionnez **Personnalisé** dans la boîte de dialogue du délimiteur
2. Entrez votre délimiteur (peut être plusieurs caractères)
3. Cochez **Regex** si vous voulez utiliser une expression régulière
4. L'aperçu se met à jour pour montrer le résultat

**Exemples de délimiteurs personnalisés** :
- `::` - séparateur double deux-points
- ` :: ` - double deux-points avec espaces
- `\s+` (regex) - tout espace blanc

### Options d'espacement

**Préserver les espaces** :
- ON : `a, b, c` se divise en `["a", " b", " c"]` (espaces préservés)
- OFF : `a, b, c` se divise en `["a", "b", "c"]` (espaces supprimés)

**Traiter les consécutifs comme un seul** :
- ON : `a,,b` devient `["a", "b"]` (élément vide ignoré)
- OFF : `a,,b` devient `["a", "", "b"]` (élément vide conservé)

---

## Conseils et bonnes pratiques

### Quand utiliser la fusion au niveau des mots

✅ **Bon pour** :
- Lignes avec plus de 10 éléments structurés
- Lignes où les différences sont difficiles à repérer
- Conflits de fusion répétés dans le même type de fichier
- Données logiquement séparées mais formatées sur une ligne

❌ **Pas nécessaire pour** :
- Lignes courtes (<5 éléments)
- Lignes avec des différences visuellement évidentes
- Code où les sauts de ligne sont naturels

### Considérations de performance

- **< 100 éléments** : Rapide et réactif
- **100-1000 éléments** : Léger délai à l'ouverture
- **1000+ éléments** : Avertissement de performance affiché, envisagez de diviser le fichier

### Raccourcis clavier

| Raccourci | Action |
|-----------|--------|
| `Ctrl+Shift+W` | Ouvrir la fusion au niveau des mots pour la ligne actuelle |
| `Ctrl+D` | Changer le délimiteur (dans l'éditeur de fusion au niveau des mots) |
| `Ctrl+[` | Modification précédente |
| `Ctrl+]` | Modification suivante |
| `Ctrl+S` | Sauvegarder et fermer |
| `Échap` | Annuler et fermer |

---

## Dépannage

### Délimiteur non détecté

**Problème** : La détection automatique sélectionne le mauvais délimiteur.

**Solution** :
1. Sélectionnez manuellement le bon délimiteur dans les boutons radio
2. Ou entrez un délimiteur personnalisé
3. Vérifiez l'aperçu pour confirmer que c'est correct

### Éléments vides après division

**Problème** : La division résulte en de nombreux éléments vides.

**Solution** :
1. Activez **"Traiter les délimiteurs consécutifs comme un seul"**
2. Ou choisissez un autre délimiteur
3. Vérifiez si la préservation des espaces cause des problèmes

### Avertissement de ligne très longue

**Problème** : "La ligne est très longue, la fusion au niveau des mots peut être lente".

**Solution** :
- Continuez si la ligne a moins de 5000 éléments (ça devrait aller)
- Pour des lignes plus grandes, envisagez :
  - Diviser le fichier d'abord
  - Utiliser un outil externe
  - Fusionner en morceaux plus petits

### Le résultat semble incorrect après sauvegarde

**Problème** : La ligne rejointe ne correspond pas aux attentes.

**Solution** :
- Vérifiez le paramètre **Préserver les espaces**
- Vérifiez le délimiteur utilisé pour la jointure
- Pour les délimiteurs regex, le délimiteur de jointure peut différer du pattern de division

---

## Fonctionnalités connexes

- [Éditeur de fusion](merge-editor.md) - Interface de fusion 3 voies principale
- [Raccourcis clavier](../keyboard-shortcuts.md) - Tous les raccourcis disponibles
- [Conflits](../concepts/conflicts.md) - Comprendre les conflits de fusion

---

**La fusion au niveau des mots est une fonctionnalité unique de PyGitMerge** qui rend les fusions de lignes complexes simples. Aucun autre client Git n'offre cette capacité !
