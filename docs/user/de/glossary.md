# Git Glossar

Dieses Glossar erklärt alle wichtigen Git-Begriffe in einfachen Worten.

---

## A

### Ahead/Behind
Zeigt an, wie viele Commits dein lokaler Branch vor (ahead) oder hinter (behind) dem Remote-Branch liegt. In PyGitMerge siehst du dies in der Status-Leiste als `↑3 ↓2` (3 ahead, 2 behind).

---

## B

### Branch
Eine unabhängige Entwicklungslinie. Branches erlauben es dir, an Features zu arbeiten ohne den Hauptcode zu beeinflussen. Technisch ist ein Branch nur ein Zeiger auf einen Commit.

**In PyGitMerge:** Branch Panel auf der linken Seite

**Siehe auch:** [Branches verstehen](concepts/branches.md), [Branch Management](features/branches.md)

### Bugfix-Branch
Ein Branch, der erstellt wird, um einen Fehler zu beheben. Konvention: `bugfix/JIRA-123-button-color`

---

## C

### Cherry-Pick
Das Kopieren eines einzelnen Commits auf einen anderen Branch. Nützlich, wenn du nur eine bestimmte Änderung brauchst, nicht den ganzen Branch.

**In PyGitMerge:** Rechtsklick auf Commit > Cherry-pick

### Checkout
Der Wechsel zu einem anderen Branch oder Commit. Aktualisiert dein Working Directory auf den Stand des Ziels.

**In PyGitMerge:** Doppelklick auf Branch, oder Rechtsklick > Checkout

### Clone
Das Erstellen einer lokalen Kopie eines Remote-Repositories inkl. der kompletten Historie.

**In PyGitMerge:** File > Clone Repository (`Ctrl+Shift+C`)

### Commit
Ein Snapshot deiner Dateien zu einem bestimmten Zeitpunkt. Jeder Commit hat eine eindeutige ID (SHA), einen Autor, ein Datum und eine Nachricht.

**In PyGitMerge:** Changes Tab > Commit Button

**Siehe auch:** [Commits verstehen](concepts/commits.md)

### Commit-Message
Die Beschreibung, die du einem Commit gibst. Sollte erklären WARUM etwas geändert wurde, nicht nur WAS.

**Best Practice:** Erste Zeile max. 50 Zeichen, Imperativ verwenden ("Add feature" nicht "Added feature")

### Conflict
Siehe [Merge-Konflikt](#merge-konflikt)

---

## D

### Detached HEAD
Ein Zustand, in dem HEAD direkt auf einen Commit zeigt, nicht auf einen Branch. **Achtung:** Commits in diesem Zustand können verloren gehen!

**In PyGitMerge:** Status-Leiste zeigt "HEAD detached"

**Lösung:** Branch erstellen, um Arbeit zu sichern

### Diff
Die Unterschiede zwischen zwei Versionen einer Datei oder zwischen Commits.

**In PyGitMerge:** History Tab > Commit auswählen > Datei doppelklicken

---

## F

### Fast-Forward
Ein Merge ohne Merge-Commit. Passiert, wenn der Ziel-Branch keine eigenen Commits hat seit der Feature-Branch abgezweigt wurde.

### Feature-Branch
Ein Branch, der erstellt wird, um ein neues Feature zu entwickeln. Konvention: `feature/JIRA-123-user-login`

### Fetch
Lädt neue Commits vom Remote herunter, ändert aber nichts an deinen lokalen Branches. Sicherer als Pull.

**In PyGitMerge:** Toolbar > Fetch Button

### Fixup
Eine Commit-Option beim Interactive Rebase. Kombiniert den Commit mit dem vorherigen, verwirft aber die Commit-Message.

---

## G

### Git
Ein verteiltes Versionskontrollsystem, das Änderungen an Dateien verfolgt und Zusammenarbeit ermöglicht.

### GitFlow
Ein strukturierter Git-Workflow mit definierten Branch-Typen (main, develop, feature, release, hotfix). Gut für Teams mit Release-Zyklen.

**Siehe auch:** [Workflows](best-practices/workflows/)

### GitHub Flow
Ein einfacher Git-Workflow mit nur main und Feature-Branches. Ideal für Continuous Deployment.

---

## H

### HEAD
Ein spezieller Zeiger, der angibt, wo du dich gerade in der Git-Historie befindest. Normalerweise zeigt HEAD auf einen Branch.

**Wichtig:** HEAD ist NICHT automatisch der neueste Commit - es ist wo DU gerade bist.

### Hotfix-Branch
Ein Branch für kritische Fehler in Produktion. Wird direkt von main abgezweigt. Konvention: `hotfix/critical-security-fix`

---

## I

### Index
Siehe [Staging Area](#staging-area)

### Interactive Rebase
Erlaubt das nachträgliche Bearbeiten von Commits: zusammenfassen, umbenennen, löschen, umordnen.

**In PyGitMerge:** Rechtsklick auf Commit > Interactive Rebase

**Achtung:** Nur auf lokalen, nicht gepushten Commits verwenden!

---

## M

### Main
Der Haupt-Branch eines Repositories. Enthält typischerweise den stabilen, produktionsreifen Code. Früher oft "master" genannt.

### Master
Der alte Name für den Haupt-Branch. Seit 2020 verwenden viele Projekte stattdessen "main".

### Merge
Das Zusammenführen zweier Branches. Erstellt einen Merge-Commit, der beide Branches als Eltern hat.

**In PyGitMerge:** Git Menu > Merge, oder Rechtsklick auf Branch > Merge into...

**Siehe auch:** [Merging verstehen](concepts/merging.md)

### Merge-Commit
Ein spezieller Commit, der beim Mergen erstellt wird und zwei Eltern hat.

### Merge-Konflikt
Entsteht, wenn zwei Branches die gleiche Stelle unterschiedlich geändert haben. Muss manuell gelöst werden.

**In PyGitMerge:** 3-Panel Merge-Editor mit Left/Middle/Right Ansicht

**Siehe auch:** [Konflikte lösen](concepts/conflicts.md)

---

## O

### Origin
Der konventionelle Name für das Haupt-Remote (das Repository, von dem geklont wurde).

---

## P

### Pick
Eine Commit-Option beim Interactive Rebase. Behält den Commit unverändert.

### Pull
Lädt Commits vom Remote und mergt sie automatisch. Kombination aus Fetch + Merge.

**In PyGitMerge:** Toolbar > Pull Button (`Ctrl+Shift+L`)

### Push
Lädt lokale Commits zum Remote hoch.

**In PyGitMerge:** Toolbar > Push Button (`Ctrl+Shift+P`)

---

## R

### Rebase
Setzt Commits auf eine neue Basis um. Erstellt eine lineare Historie, aber ändert Commit-IDs.

**In PyGitMerge:** Git Menu > Rebase, oder Rechtsklick auf Branch > Rebase

**Goldene Regel:** Niemals öffentliche Historie umschreiben!

**Siehe auch:** [Rebasing verstehen](concepts/rebasing.md), [Merge vs. Rebase](best-practices/merge-vs-rebase.md)

### Release-Branch
Ein Branch zur Vorbereitung eines Releases. Konvention: `release/1.2.0`

### Remote
Ein entferntes Repository auf einem Server (GitHub, GitLab, etc.).

**In PyGitMerge:** Remote Management Dialog

### Repository
Ein Projektordner, der von Git verwaltet wird, inkl. aller Dateien und der kompletten Historie.

**Siehe auch:** [Repositories verstehen](concepts/repositories.md)

### Reset
Setzt den aktuellen Branch auf einen früheren Commit zurück.

- **Soft Reset:** Behält Änderungen in der Staging Area
- **Hard Reset:** Verwirft alle Änderungen

### Reword
Eine Commit-Option beim Interactive Rebase. Ändert nur die Commit-Message.

---

## S

### SHA
Die eindeutige 40-Zeichen ID eines Commits. Oft werden nur die ersten 7 Zeichen angezeigt.

**Beispiel:** `a1b2c3d`

### Squash
Das Zusammenfassen mehrerer Commits zu einem. Nützlich, um eine saubere Historie zu haben.

**In PyGitMerge:** Interactive Rebase > Squash

### Stage / Staging
Das Hinzufügen von Änderungen zur Staging Area für den nächsten Commit.

**In PyGitMerge:** Changes Tab > + Button oder Checkbox

### Staging Area
Der Zwischenbereich zwischen Working Directory und Repository. Hier sammelst du Änderungen für den nächsten Commit.

**In PyGitMerge:** Changes Tab > "Staged Changes" Bereich

### Stash
Speichert uncommittete Änderungen temporär und setzt das Working Directory zurück. Perfekt für schnelle Branch-Wechsel.

**In PyGitMerge:** Git Menu > Stash (`Ctrl+Shift+S`)

**Siehe auch:** [Stash verwenden](features/stash.md)

---

## T

### Tag
Ein benannter Zeiger auf einen bestimmten Commit. Typischerweise für Releases verwendet (v1.0.0).

**In PyGitMerge:** Tags Panel, oder Rechtsklick > Create Tag

**Siehe auch:** [Tags verwenden](features/tags.md)

### Tracking Branch
Der Remote-Branch, den dein lokaler Branch "verfolgt". Bestimmt, wohin Push/Pull gehen.

### Trunk-Based Development
Ein Git-Workflow, bei dem alle Entwickler direkt auf main arbeiten. Erfordert Feature Flags und exzellente CI/CD.

---

## U

### Unstage
Das Entfernen von Änderungen aus der Staging Area (zurück ins Working Directory).

**In PyGitMerge:** Changes Tab > - Button auf gestagter Datei

### Upstream
Siehe [Tracking Branch](#tracking-branch)

---

## W

### Working Directory
Der Ordner auf deiner Festplatte, in dem du arbeitest. Git vergleicht diesen mit dem letzten Commit, um Änderungen zu erkennen.

**In PyGitMerge:** Files Tab

---

## Weitere Ressourcen

- [Git Konzepte](concepts/)
- [Best Practices](best-practices/)
- [Tutorials](tutorial/)
- [Fehlerbehebung](troubleshooting/)
