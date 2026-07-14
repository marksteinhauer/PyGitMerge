# Änderungsansicht

Die **Änderungsansicht** ist deine Kommandozentrale für das Staging und Committen von Änderungen. Sie zeigt genau, was sich in deinem Repository geändert hat, und ermöglicht das Vorbereiten von Commits.

## Übersicht

Die Änderungsansicht hat drei Hauptbereiche:

1. **Unstaged Changes** - Geänderte Dateien, die noch nicht für den Commit ausgewählt sind
2. **Staged Changes** - Dateien, die für den Commit bereit sind
3. **Commit-Nachricht** - Wo du deine Änderungen beschreibst

## Dateistatus verstehen

### Status-Icons

| Icon | Bedeutung |
|------|-----------|
| **M** (gelb) | Modified - Datei wurde geändert |
| **M*** (grau) | Modified (nur Zeitstempel) - Nur Zeitstempel geändert, Inhalt identisch mit HEAD |
| **M~** (lila) | Modified (nur Zeilenenden) - Nur Zeilenenden geändert (komplette CRLF↔LF-Konvertierung) |
| **A** (grün) | Added - Neue Datei wird getrackt |
| **D** (rot) | Deleted - Datei wurde entfernt |
| **R** (blau) | Renamed - Datei wurde umbenannt |
| **?** (grau) | Untracked - Neue Datei, noch nicht zu Git hinzugefügt |

### Änderungen anzeigen

Klicke auf eine Datei, um den **Diff** zu sehen - einen Vergleich, der zeigt:
- Entfernte Zeilen (rot hervorgehoben)
- Hinzugefügte Zeilen (grün hervorgehoben)
- Unveränderte Kontextzeilen

### Nur-Zeitstempel-Änderungen

Manchmal erscheinen Dateien als geändert in Git, obwohl sich nur der Zeitstempel geändert hat (Inhalt ist identisch mit HEAD). Dies geschieht häufig bei:
- Dateisynchronisations-Tools (OneDrive, Dropbox, Google Drive)
- Build-Tools, die Dateien berühren
- Git-Operationen wie Checkout oder Merge

PyGitMerge erkennt diese Dateien automatisch und markiert sie mit **M*** in grau. Du kannst:

**Nur-Zeitstempel-Dateien filtern:**
- Klicke **Nur Zeitstempel ausblenden**, um sie aus der Liste zu verstecken
- Klicke **Alle anzeigen...**, um den Dateilisten-Dialog zu öffnen

**Zeitstempel zurücksetzen:**
- Rechtsklick auf eine **M***-Datei → **Zeitstempel zurücksetzen**
- Oder Rechtsklick → **Alle Nur-Zeitstempel-Änderungen zurücksetzen**

### Nur-Zeilenenden-Änderungen

Dateien können auch als geändert erscheinen, wenn nur die Zeilenenden geändert wurden (CRLF↔LF-Konvertierung). Dies geschieht häufig bei:
- Arbeit zwischen Windows und Linux/macOS
- Konfiguration von Gits `core.autocrlf`-Einstellung
- Verwendung von Editoren mit unterschiedlichen Zeilenende-Einstellungen

PyGitMerge erkennt **vollständige** Zeilenende-Konvertierungen (bei denen alle Zeilen konsistent CRLF oder LF verwenden) und markiert sie mit **M~** in lila. Teilweise oder inkonsistente Zeilenende-Änderungen werden als normale Änderungen angezeigt.

**Nur-Zeilenenden-Dateien filtern:**
- Klicke **Ignoriere Zeilenenden**, um sie aus der Liste zu verstecken
- Im Dateien-Tab verwende die Filteroption **Geändert (ign. Zeilenenden)**
- Kombiniere mit dem Zeitstempel-Filter: **Geändert (ign. Zeitstempel + Zeilenenden)**

> **Hinweis:** Nur Dateien mit konsistenten Zeilenenden (entweder komplett CRLF oder komplett LF in beiden Versionen) werden als nur-Zeilenenden markiert. Gemischte Zeilenenden werden als normale Änderungen behandelt.

## Dateien stagen

Staging teilt Git mit, welche Änderungen in den nächsten Commit gehen sollen.

### Einzelne Dateien stagen
- Aktiviere das Kontrollkästchen neben einer Datei, oder
- Rechtsklick → **Datei stagen**

### Alle Dateien stagen
- Klicke **Alle stagen**, oder
- Verwende `Ctrl+A` wenn der Fokus auf Unstaged Changes liegt

### Teil einer Datei stagen
Für feinkörnige Kontrolle:
1. Klicke auf die Datei, um den Diff zu sehen
2. Wähle bestimmte Zeilen oder Hunks aus
3. Rechtsklick → **Auswahl stagen**

## Dateien unstagen

Meinung geändert? Verschiebe Dateien zurück zu Unstaged:
- Deaktiviere das Kontrollkästchen neben einer gestageten Datei
- Rechtsklick → **Datei unstagen**
- Klicke **Alle unstagen**, um alles zu unstagen

## Kontextmenü-Aktionen

Rechtsklick auf eine Datei für weitere Optionen:

| Aktion | Beschreibung |
|--------|--------------|
| **Dateivergleich anzeigen...** | Side-by-Side-Vergleichsdialog öffnen |
| **Stage/Unstage** | Datei zwischen Bereichen verschieben |
| **Mit HEAD vergleichen** | Diff zum letzten Commit anzeigen |
| **Mit Staged vergleichen** | Diff zur gestageten Version anzeigen |
| **Dateiinhalt anzeigen** | Die vollständige Datei sehen |
| **In Editor öffnen** | Datei im Standard-Editor öffnen |
| **Änderungen verwerfen** | Zur letzten committeten Version zurückkehren |
| **Datei ignorieren** | Zur .gitignore hinzufügen (nur ungetrackte Dateien) |

## Commit-Nachrichten schreiben

Gute Commit-Nachrichten machen deine Historie nützlich.

### Struktur

```
Kurze Zusammenfassung (50 Zeichen oder weniger)

Längere Beschreibung falls nötig. Erkläre was und warum,
nicht wie (der Code zeigt wie). Bei 72 Zeichen umbrechen.
```

### Tipps

- Verwende Präsens: "Add Feature" nicht "Added Feature"
- Sei spezifisch: "Fix Login-Button-Absturz auf iOS" nicht "Fix Bug"
- Erkläre warum, wenn nicht offensichtlich aus den Änderungen

## Einen Commit erstellen

1. **Dateien stagen** - Kontrollkästchen aktivieren
2. **Nachricht schreiben** - Im Commit-Nachricht-Feld
3. **Commit klicken** - Oder `Ctrl+Enter` drücken

Deine Änderungen sind jetzt in der Git-Historie gespeichert!

## Änderungen verwerfen

> **Warnung:** Verwerfen von Änderungen kann nicht rückgängig gemacht werden!

Um Änderungen zu verwerfen und die letzte committete Version wiederherzustellen:

1. Rechtsklick auf die Datei
2. **Änderungen verwerfen** wählen
3. Aktion bestätigen

## Tastaturkürzel

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Enter` | Gestagte Änderungen committen |
| `Ctrl+A` | Alle Dateien stagen |
| `F5` | Ansicht aktualisieren |

## Nächste Schritte

- Erfahre mehr über [Commits](../concepts/commits.md)
- Erkunde [Tastaturkürzel](../keyboard-shortcuts.md)
- Verwende [Stash](stash.md), um Arbeit vorübergehend zu speichern
