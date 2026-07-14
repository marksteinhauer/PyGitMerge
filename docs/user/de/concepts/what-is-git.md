# Was ist Git?

Git ist ein **Versionskontrollsystem** - ein Tool, das Änderungen an deinen Dateien über die Zeit hinweg verfolgt.

## Warum Versionskontrolle nutzen?

Stell dir vor, du schreibst ein Dokument. Ohne Versionskontrolle könntest du:
- Kopien speichern wie `bericht_v1.doc`, `bericht_v2.doc`, `bericht_final.doc`, `bericht_final_FINAL.doc`
- Den Überblick verlieren, welche Version welche Änderungen enthält
- Schwierigkeiten haben, Fehler rückgängig zu machen
- Probleme bei der Zusammenarbeit mit anderen an denselben Dateien haben

Git löst all diese Probleme.

## Was Git für dich tut

### Verfolgt jede Änderung
Git merkt sich jede Änderung, die du vornimmst. Du kannst jederzeit zu jeder früheren Version zurückkehren.

### Erklärt, warum Änderungen gemacht wurden
Jede Änderungsgruppe (genannt "Commit") enthält eine Nachricht, die erklärt, was getan wurde und warum.

### Ermöglicht Zusammenarbeit
Mehrere Personen können am selben Projekt arbeiten. Git hilft dabei, die Arbeit aller zusammenzuführen.

### Schafft Sicherheitsnetze
Einen Fehler gemacht? Git macht es einfach, Änderungen rückgängig zu machen, Versionen zu vergleichen und verlorene Arbeit wiederherzustellen.

## Schlüsselkonzepte

### Repository
Ein **Repository** (oder "Repo") ist ein Projekt, das von Git verfolgt wird. Es enthält alle deine Dateien plus die komplette Änderungshistorie.

### Commit
Ein **Commit** ist ein Snapshot deiner Dateien zu einem bestimmten Zeitpunkt. Stell es dir wie einen Speicherpunkt in einem Videospiel vor - du kannst jederzeit dorthin zurückkehren.

### Branch
Ein **Branch** ist eine separate Entwicklungslinie. Du könntest einen Haupt-Branch für stabilen Code und Feature-Branches für laufende Arbeit haben.

### Remote
Ein **Remote** ist eine Kopie deines Repository auf einem Server (wie GitHub). Dies ermöglicht Backup und Zusammenarbeit.

## Git vs. PyGitMerge

**Git** ist die zugrundeliegende Technologie, die Änderungen verfolgt. Normalerweise wird es über Kommandozeilenbefehle wie `git commit` oder `git push` verwendet.

**PyGitMerge** ist eine grafische Oberfläche für Git. Anstatt Befehle einzutippen, verwendest du Schaltflächen, Menüs und visuelle Tools. Die Leistungsfähigkeit von Git, zugänglich gemacht.

## Nächste Schritte

- Erfahre mehr über [Repositories](repositories.md)
- Verstehe, wie [Commits](commits.md) funktionieren
- Erkunde [Branches](branches.md) und warum sie nützlich sind
