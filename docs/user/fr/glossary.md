# Git Glossar

Dieses Glossar erklaert alle wichtigen Git-Begriffe dans einfachen Worten.

---

## Un

### Ahead/Behind
Zeigt un, wie viele Commits dein lokaler Branche vor (ahead) oder hinter (behind) dem Distant-Branche liegt. In PyGitMerge siehst du dies dans der Status-Leiste als `↑3 ↓2` (3 ahead, 2 behind).

---

## B

### Branche
Eine unabhaengige Entwicklungslinie. Branches erlauben es dir, un Features zu arbeiten ohne den Hauptcode zu beeinflussen. Technisch ist ein Branche nur ein Zeiger auf einen Commit.

**In PyGitMerge:** Branche Panneau auf der linken Seite

**Siehe auch:** [Branches verstehen](concepts/branches.md), [Branche Management](features/branches.md)

### Bugfix-Branche
Ein Branche der erstellt wird um einen Fehler zu beheben. Konvention: `bugfix/JIRA-123-button-color`

---

## C

### Cherry-Pick
Das Kopieren eines einzelnen Commits auf einen anderen Branche. Nuetzlich wenn du nur eine bestimmte Aenderung brauchst, nicht den ganzen Branche.

**In PyGitMerge:** Rechtsklick auf Commit > Cherry-pick

### Checkout
Der Wechsel zu einem anderen Branche oder Commit. Aktualisiert dein Working Directory auf den Stand des Ziels.

**In PyGitMerge:** Doppelklick auf Branche, oder Rechtsklick > Checkout

### Cloner
Das Erstellen einer lokalen Kopie eines Distant-Dépôts inkl. der kompletten Historie.

**In PyGitMerge:** Fichier > Cloner Dépôt (`Ctrl+Shift+C`)

### Commit
Ein Snapshot deiner Dateien zu einem bestimmten Zeitpunkt. Jeder Commit hat eine eindeutige ID (SHA), einen Autor, ein Datum und eine Nachricht.

**In PyGitMerge:** Onglet Modifications > Commit Button

**Siehe auch:** [Commits verstehen](concepts/commits.md)

### Commit-Message
Die Beschreibung die du einem Commit gibst. Sollte erklaeren WARUM etwas geaendert wurde, nicht nur WAS.

**Best Practice:** Erste Zeile max. 50 Zeichen, Imperativ verwenden ("Add feature" nicht "Added feature")

### Conflict
Siehe [Merge-Konflikt](#merge-konflikt)

---

## D

### Detached HEAD
Ein Zustand dans dem HEAD direkt auf einen Commit zeigt, nicht auf einen Branche. **Achtung:** Commits dans diesem Zustand koennen verloren gehen!

**In PyGitMerge:** Status-Leiste zeigt "HEAD detached"

**Loesung:** Branche erstellen um Arbeit zu sichern

### Diff
Die Unterschiede zwischen zwei Versionen einer Datei oder zwischen Commits.

**In PyGitMerge:** Onglet Historique > Commit auswaehlen > Datei doppelklicken

---

## F

### Fast-Forward
Ein Merge ohne Merge-Commit. Passiert wenn der Ziel-Branche keine eigenen Commits hat seit der Feature-Branche abgezweigt wurde.

### Feature-Branche
Ein Branche der erstellt wird um ein neues Feature zu entwickeln. Konvention: `feature/JIRA-123-user-login`

### Fetch
Laedt neue Commits vom Distant herunter, aendert aber nichts un deinen lokalen Branches. Sicherer als Pull.

**In PyGitMerge:** Toolbar > Fetch Button

### Fixup
Eine Commit-Option beim Interactive Rebase. Kombiniert den Commit mit dem vorherigen, verwirft aber die Commit-Message.

---

## G

### Git
Ein verteiltes Versionskontrollsystem das Aenderungen un Dateien verfolgt und Zusammenarbeit ermoeglicht.

### GitFlow
Ein strukturierter Git-Workflow mit definierten Branche-Typen (main, develop, feature, release, hotfix). Gut fuer Teams mit Release-Zyklen.

**Siehe auch:** [Workflows](best-practices/workflows/)

### GitHub Flow
Ein einfacher Git-Workflow mit nur main und Feature-Branches. Ideal fuer Continuous Deployment.

---

## H

### HEAD
Ein spezieller Zeiger der angibt, wo du dich gerade dans der Git-Historie befindest. Normalerweise zeigt HEAD auf einen Branche.

**Wichtig:** HEAD ist NICHT automatisch der neueste Commit - es ist wo DU gerade bist.

### Hotfix-Branche
Ein Branche fuer kritische Fehler dans Produktion. Wird direkt von main abgezweigt. Konvention: `hotfix/critical-security-fix`

---

## I

### Index
Siehe [Staging Area](#staging-area)

### Interactive Rebase
Erlaubt das nachtraegliche Bearbeiten von Commits: zusammenfassen, umbenennen, loeschen, umordnen.

**In PyGitMerge:** Rechtsklick auf Commit > Interactive Rebase

**Achtung:** Nur auf lokalen, nicht gepushten Commits verwenden!

---

## M

### Main
Der Haupt-Branche eines Dépôts. Enthaelt typischerweise den stabilen, produktionsreifen Code. Frueher oft "master" genannt.

### Master
Der alte Name fuer den Haupt-Branche. Seit 2020 verwenden viele Projekte stattdessen "main".

### Merge
Das Zusammenfuehren zweier Branches. Erstellt einen Merge-Commit der beide Branches als Eltern hat.

**In PyGitMerge:** Git Menu > Merge, oder Rechtsklick auf Branche > Merge into...

**Siehe auch:** [Merging verstehen](concepts/merging.md)

### Merge-Commit
Ein spezieller Commit der beim Mergen erstellt wird und zwei Eltern hat.

### Merge-Konflikt
Entsteht wenn zwei Branches die gleiche Stelle unterschiedlich geaendert haben. Muss manuell geloest werden.

**In PyGitMerge:** 3-Panneau Merge-Editor mit Left/Middle/Right Ansicht

**Siehe auch:** [Konflikte loesen](concepts/conflicts.md)

---

## O

### Origin
Der konventionelle Name fuer das Haupt-Distant (das Dépôt von dem geklont wurde).

---

## P

### Pick
Eine Commit-Option beim Interactive Rebase. Behaelt den Commit unveraendert.

### Pull
Laedt Commits vom Distant und mergt sie automatisch. Kombination aus Fetch + Merge.

**In PyGitMerge:** Toolbar > Pull Button (`Ctrl+Shift+L`)

### Push
Laedt lokale Commits zum Distant hoch.

**In PyGitMerge:** Toolbar > Push Button (`Ctrl+Shift+P`)

---

## R

### Rebase
Setzt Commits auf eine neue Basis um. Erstellt eine lineare Historie, aber aendert Commit-IDs.

**In PyGitMerge:** Git Menu > Rebase, oder Rechtsklick auf Branche > Rebase

**Goldene Regel:** Niemals oeffentliche Historie umschreiben!

**Siehe auch:** [Rebasing verstehen](concepts/rebasing.md), [Merge vs. Rebase](best-practices/merge-vs-rebase.md)

### Release-Branche
Ein Branche zur Vorbereitung eines Releases. Konvention: `release/1.2.0`

### Distant
Ein entferntes Dépôt auf einem Server (GitHub, GitLab, etc.).

**In PyGitMerge:** Distant Management Dialog

### Dépôt
Ein Projektordner der von Git verwaltet wird, inkl. aller Dateien und der kompletten Historie.

**Siehe auch:** [Dépôts verstehen](concepts/repositories.md)

### Reset
Setzt den aktuellen Branche auf einen frueheren Commit zurueck.

- **Soft Reset:** Behaelt Aenderungen dans der Staging Area
- **Hard Reset:** Verwirft alle Aenderungen

### Reword
Eine Commit-Option beim Interactive Rebase. Aendert nur die Commit-Message.

---

## S

### SHA
Die eindeutige 40-Zeichen ID eines Commits. Oft werden nur die ersten 7 Zeichen angezeigt.

**Beispiel:** `a1b2c3d`

### Squash
Das Zusammenfassen mehrerer Commits zu einem. Nuetzlich um eine saubere Historie zu haben.

**In PyGitMerge:** Interactive Rebase > Squash

### Stage / Staging
Das Hinzufuegen von Aenderungen zur Staging Area fuer den naechsten Commit.

**In PyGitMerge:** Onglet Modifications > + Button oder Checkbox

### Staging Area
Der Zwischenbereich zwischen Working Directory und Dépôt. Hier sammelst du Aenderungen fuer den naechsten Commit.

**In PyGitMerge:** Onglet Modifications > "Staged Modifications" Bereich

### Remise
Speichert uncommittete Aenderungen temporaer und setzt das Working Directory zurueck. Perfekt fuer schnelle Branche-Wechsel.

**In PyGitMerge:** Git Menu > Remise (`Ctrl+Shift+S`)

**Siehe auch:** [Remise verwenden](features/stash.md)

---

## T

### Tag
Ein benannter Zeiger auf einen bestimmten Commit. Typischerweise fuer Releases verwendet (v1.0.0).

**In PyGitMerge:** Tags Panneau, oder Rechtsklick > Create Tag

**Siehe auch:** [Tags verwenden](features/tags.md)

### Tracking Branche
Der Distant-Branche den dein lokaler Branche "verfolgt". Bestimmt wohin Push/Pull gehen.

### Trunk-Based Development
Ein Git-Workflow bei dem alle Entwickler direkt auf main arbeiten. Erfordert Feature Flags und exzellente CI/CD.

---

## U

### Unstage
Das Entfernen von Aenderungen aus der Staging Area (zurueck ins Working Directory).

**In PyGitMerge:** Onglet Modifications > - Button auf gestager Datei

### Upstream
Siehe [Tracking Branche](#tracking-branche)

---

## W

### Working Directory
Der Ordner auf deiner Festplatte dans dem du arbeitest. Git vergleicht diesen mit dem letzten Commit um Aenderungen zu erkennen.

**In PyGitMerge:** Onglet Fichiers

---

## Weitere Ressourcen

- [Git Konzepte](concepts/)
- [Best Practices](best-practices/)
- [Tutorials](tutorial/)
- [Fehlerbehebung](troubleshooting/)
