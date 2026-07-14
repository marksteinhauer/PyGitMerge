# Merge-Editor

Der **Merge-Editor** ist PyGitMerges visuelles Werkzeug zur Lösung von Merge-Konflikten. Er bietet eine klare Ansicht der konfliktierenden Änderungen und macht die Auflösung intuitiv.

## Den Merge-Editor öffnen

Der Merge-Editor öffnet sich automatisch, wenn:
- Ein Merge Konflikte erzeugt
- Du auf eine konfliktbehaftete Datei rechtsklickst und **Konflikt lösen** wählst

## Das Drei-Panel-Layout

### Linkes Panel: Current (Ours)
Die Version deines aktuellen Branches. Das ist, was du vor dem Merge hattest.

### Mittleres Panel: Result
Das Merge-Ergebnis, das du erstellst. Das wird gespeichert, wenn du fertig bist.

### Rechtes Panel: Incoming (Theirs)
Die Version des anderen Branches. Das ist, was du versuchst einzumergen.

## Das Vier-Panel-Layout (Base-Ansicht)

Klicke **Base anzeigen** in der Toolbar, um ein viertes Panel hinzuzufügen, das den gemeinsamen Vorfahren zeigt - die Version, von der beide Branches ausgingen. Dies hilft zu verstehen, was jeder Branch geändert hat.

## Änderungen navigieren

Der Merge-Editor bietet Navigation durch alle Unterschiede, nicht nur Konflikte.

### Visuelle Indikatoren
Änderungen werden mit farbigen Hintergründen hervorgehoben:
- **Gelb** - Geänderte Zeilen (in einem Branch geändert)
- **Grün** - Hinzugefügte Zeilen (neuer Inhalt)
- **Rot** - Gelöschte Zeilen (entfernter Inhalt)
- **Konfliktmarker** - Abschnitte, wo beide Branches dieselben Zeilen geändert haben

### Navigationssteuerungen

| Steuerung | Aktion |
|-----------|--------|
| **< Prev**-Schaltfläche | Zur vorherigen Änderung springen |
| **Next >**-Schaltfläche | Zur nächsten Änderung springen |
| `Ctrl+[` | Vorherige Änderung |
| `Ctrl+]` | Nächste Änderung |
| `F7` | Vorherige Änderung (Alternative) |
| `F8` | Nächste Änderung (Alternative) |
| `Tab` | Nächstes Panel fokussieren |
| `Shift+Tab` | Vorheriges Panel fokussieren |

## Änderungen auflösen

Für jede Änderung oder jeden Konflikt hast du mehrere Optionen:

### Accept Left (Alt+Left oder Alt+1)
Verwende die Incoming-Version (linkes Panel) für diese Änderung.

### Accept Right (Alt+Right oder Alt+2)
Verwende die Current-Version (rechtes Panel) für diese Änderung.

### Accept Both (Alt+B)
Schließe beide Versionen ein, eine nach der anderen.

### Manuell bearbeiten
Tippe direkt im Result-Panel, um eine eigene Auflösung zu erstellen.

### Alle anwenden-Optionen
Verwende das **Alle anwenden ▼**-Dropdown für Massenoperationen:
- **Alle Links (Incoming) verwenden** - Gesamtes Ergebnis durch Incoming-Version ersetzen
- **Alle Rechts (Current) verwenden** - Gesamtes Ergebnis durch Current-Version ersetzen
- **Links für alle Konflikte verwenden** - Alle Konflikte mit Incoming auflösen
- **Rechts für alle Konflikte verwenden** - Alle Konflikte mit Current auflösen

## Das Result-Panel

Das mittlere Panel zeigt dein gemergtes Ergebnis. Du kannst:

- **Direkt tippen** - Beliebige Änderungen machen
- **Auflösungsschaltflächen verwenden** - Änderungen von links oder rechts anwenden
- **Kopieren/Einfügen** - Code aus jedem Panel einbringen

Das Ergebnis ist das, was in der Datei gespeichert wird.

## Multi-Datei-Modus

Wenn mehrere Dateien Konflikte haben, kann der Merge-Editor alle behandeln:

### Datei-Seitenleiste
Eine Seitenleiste links zeigt alle konfliktbehafteten Dateien:
- ○ Ungelöste Dateien
- ✓ Gelöste Dateien

### Dateien navigieren
- Klicke auf eine Datei in der Seitenleiste, um daran zu arbeiten
- Verwende `Ctrl+PageUp/PageDown` für vorherige/nächste Datei
- Fortschrittsanzeige zeigt "3 von 7 gelöst"

### Merge abschließen
Wenn alle Dateien gelöst sind, klicke **Merge abschließen**, um fertig zu werden.

## Diff-Algorithmus-Auswahl

Der Merge-Editor unterstützt drei Diff-Algorithmen:

| Algorithmus | Am besten für | Beschreibung |
|-------------|---------------|--------------|
| **Myers** (Standard) | Die meisten Dateien | Schnell, optimale Editierdistanz. Git-Standard. |
| **Patience** | Code mit verschobenen Blöcken | Besser bei der Erkennung von verschobenem Code. |
| **Histogram** | Dateien mit wiederholten Mustern | Gut für Dateien mit vielen ähnlichen Zeilen. |

## Word-Level-Diff

Schalte **Word Diff** in der Toolbar um, um Änderungen auf Zeichenebene innerhalb geänderter Zeilen zu sehen:
- Ohne Word Diff: Ganze Zeilen hervorgehoben
- Mit Word Diff: Einzelne geänderte Wörter/Zeichen hervorgehoben

## Tastaturkürzel

### Navigation
| Kürzel | Aktion |
|--------|--------|
| `Ctrl+[` | Vorherige Änderung |
| `Ctrl+]` | Nächste Änderung |
| `F7` | Vorherige Änderung (Alternative) |
| `F8` | Nächste Änderung (Alternative) |
| `Tab` | Nächstes Panel fokussieren |
| `Shift+Tab` | Vorheriges Panel fokussieren |

### Auflösung
| Kürzel | Aktion |
|--------|--------|
| `Alt+Left` oder `Alt+1` | Links (Incoming) für aktuelle Änderung akzeptieren |
| `Alt+Right` oder `Alt+2` | Rechts (Current) für aktuelle Änderung akzeptieren |
| `Alt+B` | Beide Versionen akzeptieren |
| `Ctrl+Z` | Letzte Aktion rückgängig machen |
| `Ctrl+Y` | Letzte rückgängig gemachte Aktion wiederholen |

### Allgemein
| Kürzel | Aktion |
|--------|--------|
| `Ctrl+S` | Auflösung speichern |
| `Ctrl+F` | Suchleiste öffnen |
| `Escape` | Suchleiste oder Editor schließen |

## Tipps für effektive Auflösung

### Den Kontext verstehen
Schau auf den umgebenden Code, nicht nur die konfliktbehafteten Zeilen. Das Verständnis des größeren Bildes hilft, die richtige Entscheidung zu treffen.

### Die Base-Version prüfen
Aktiviere die 4-Panel-Ansicht, um zu sehen, wie das Original aussah. Dies zeigt, was jeder Branch tatsächlich geändert hat.

### Nach dem Auflösen testen
Der gemergte Code könnte syntaktisch korrekt, aber logisch fehlerhaft sein. Führe deine Tests nach Abschluss des Merges aus.

## Nächste Schritte

- Erfahre mehr über [Konflikte](../concepts/conflicts.md) und warum sie entstehen
- Erkunde [Branches](../concepts/branches.md), um Konflikte zu vermeiden
- Verwende [Stash](stash.md), um Arbeit vor riskanten Merges zu speichern
