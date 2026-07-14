# Reset auf Commit

**Reset** verschiebt deinen aktuellen Branch-Zeiger auf einen anderen Commit und macht damit effektiv Commits "rückgängig". Je nach Modus behält oder verwirft es deine Änderungen.

## Schnellreferenz

Reset ist ein mächtiges Werkzeug zum Umschreiben der Historie. Verwende es vorsichtig, besonders auf geteilten Branches.

## Wann Reset verwenden

### Letzte Commits rückgängig machen
Du hast versehentlich etwas committed oder möchtest deine letzten Commits neu machen.

### Commits neu organisieren
Du hast mehrere kleine Commits, möchtest sie aber zu einem logischen Commit kombinieren.

### Lokale Experimente verwerfen
Du hast etwas ausprobiert, das nicht funktioniert hat. Hard Reset zurück zu einem bekannten guten Zustand.

### Vor dem Pushen aufräumen
Du hast lokale Commits, die noch nicht bereit zum Teilen sind. Reset um sie besser zu organisieren.

> **Warnung:** Reset schreibt die Historie um. Setze niemals Commits zurück, die du bereits auf einen geteilten Branch gepusht hast (wie `main` auf GitHub), es sei denn, du koordinierst mit deinem Team.

## Reset-Modi verstehen

Reset hat drei Modi, die kontrollieren, was mit deinen Dateien passiert:

| Modus | Branch-Zeiger | Staging-Bereich | Arbeitsverzeichnis |
|-------|---------------|-----------------|-------------------|
| **Soft** | Bewegt zum Ziel | Unverändert (behält gestaged) | Unverändert (behält Dateien) |
| **Mixed** | Bewegt zum Ziel | Reset zum Ziel | Unverändert (behält Dateien) |
| **Hard** | Bewegt zum Ziel | Reset zum Ziel | Reset zum Ziel |

### Soft Reset
- **Bewegt** den Branch-Zeiger
- **Behält** Änderungen gestaged (bereit zum Committen)
- **Verwende wenn:** Du einen Commit mit besserer Nachricht neu machen oder Commits kombinieren möchtest

### Mixed Reset (Standard)
- **Bewegt** den Branch-Zeiger
- **Unstaged** Änderungen (nicht bereit zum Committen)
- **Behält** Dateien modifiziert
- **Verwende wenn:** Du Commits neu machen und Dateien selektiv neu stagen möchtest

### Hard Reset
- **Bewegt** den Branch-Zeiger
- **Verwirft** alle Änderungen
- **Setzt** Arbeitsverzeichnis auf Ziel-Commit zurück
- **Verwende wenn:** Du Änderungen komplett aufgeben und zu einem sauberen Zustand zurückkehren möchtest

> **Gefahr:** Hard Reset löscht Änderungen permanent. Stell sicher, dass du sie nicht brauchst, bevor du fortfährst.

## Einen Reset durchführen

### Von der Verlaufsansicht

1. Öffne den **Historial**-Tab
2. Finde den Commit, auf den du zurücksetzen möchtest
3. Rechtsklick auf den Commit
4. **Reset auf diesen Commit** wählen
5. Reset-Modus wählen:
   - **Soft** - Änderungen gestaged behalten
   - **Mixed** - Änderungen ungestaged behalten (Standard)
   - **Hard** - Alle Änderungen verwerfen
6. Operation bestätigen

## Häufige Workflows

### Mehrere Commits ändern

Du möchtest die letzten 3 Commits zu einem kombinieren:

```
1. Verlauf ansehen
2. Reset (soft) 3 Commits zurück
3. Alle Änderungen sind gestaged
4. Einzelnen Commit mit kombinierten Änderungen erstellen
```

### Commit-Nachricht korrigieren

Du hast einen Tippfehler in der letzten Commit-Nachricht:

```
1. Reset (soft) zum Parent-Commit
2. Änderungen bleiben gestaged
3. Erneut committen mit korrigierter Nachricht
```

> **Hinweis:** Für nur den letzten Commit verwende stattdessen **Letzten Commit ändern** - das ist einfacher!

## Sicherheitsprüfungen

### Uncommittete Änderungen

Wenn du uncommittete Änderungen hast beim Zurücksetzen:

- **Soft/Mixed:** Uncommittete Änderungen werden bewahrt
- **Hard:** Du wirst gewarnt, dass uncommittete Änderungen verloren gehen

### Gepushte Commits

PyGitMerge **warnt dich**, wenn du dabei bist, Commits zurückzusetzen, die zu einem Remote gepusht wurden. Dies ist gefährlich, weil:

- Andere Teammitglieder möglicherweise Arbeit auf diesen Commits basiert haben
- Du Force-Push brauchst, um den Remote zu aktualisieren (riskant!)
- Es kann Verwirrung und Merge-Konflikte für Mitarbeiter verursachen

## Fehlerbehebung

### "Kann nicht zurücksetzen: Du hast uncommittete Änderungen"

Dein Arbeitsverzeichnis hat Änderungen, die durch Hard Reset verloren gehen würden:
- Committe oder stashe deine Änderungen zuerst
- Oder verwende Soft/Mixed Reset, um Änderungen zu bewahren

### "Reset hat nicht die erwarteten Änderungen rückgängig gemacht"

Prüfe, welchen Reset-Modus du verwendet hast:
- Soft: Änderungen bleiben gestaged
- Mixed: Änderungen bleiben, aber sind ungestaged
- Hard: Änderungen werden verworfen

## Nächste Schritte

- Erfahre mehr über [Revert](history.md#revert) für sicheres Rückgängigmachen gepushter Commits
- Verstehe [detached HEAD](checkout-commit.md) beim Erkunden alter Commits
- Erkunde [Stash](stash.md) zum temporären Speichern uncommitteter Arbeit
- Lies über [Commit-Best-Practices](../best-practices/commit-messages.md)
