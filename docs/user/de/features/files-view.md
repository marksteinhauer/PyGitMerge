# Dateiansicht

Die **Dateiansicht** ermöglicht das Durchsuchen und Bearbeiten aller Dateien in deinem Repository. Sie bietet einen vollständigen Dateibrowser mit integriertem Editor.

## Übersicht

Die Dateiansicht hat zwei Hauptbereiche:

1. **Dateibaum** (links) - Hierarchische Ansicht aller Repository-Dateien
2. **Dateiinhalt** (rechts) - Anzeigen und Bearbeiten von Dateiinhalten

## Dateisuche {#file-search}

Die Suchleiste oben in der Dateiansicht ermöglicht das schnelle Finden von Dateien nach Name oder Inhalt.

### Einfache Textsuche

Gib beliebigen Text ein, um Dateien zu finden, die diesen Text im Namen enthalten:

| Suche | Findet |
|-------|--------|
| `app` | Dateien mit "app" im Namen (app.js, app.css, myapp.py) |
| `test` | Dateien mit "test" im Namen (test.py, test_utils.py) |
| `config` | Dateien mit "config" im Namen (config.json, myconfig.yaml) |

Die Suche ignoriert Groß-/Kleinschreibung und findet Übereinstimmungen überall im Dateinamen.

### Glob-Patterns verwenden

Für präzisere Suchen verwende Glob-Patterns mit Sonderzeichen (`*`, `?`, `[`, `{`):

| Pattern | Findet |
|---------|--------|
| `*.py` | Alle Python-Dateien |
| `*test*.py` | Python-Dateien mit "test" im Namen |
| `config.*` | Dateien namens "config" mit beliebiger Endung |
| `src/**/*.json` | JSON-Dateien in src/ und allen Unterordnern |
| `*.{js,ts}` | JavaScript- und TypeScript-Dateien |

### Suchmodi

Verwende das **Modus**-Dropdown, um zwischen folgenden Modi zu wechseln:

- **Dateiname** (Standard) - Suche nach Dateinamen mit Glob-Patterns
- **Inhalt** - Suche nach Text in Dateien

### Inhaltssuche

Im **Inhalt**-Modus durchsucht die Suche den Inhalt der Dateien nach dem eingegebenen Text:

| Suche | Findet |
|-------|--------|
| `TODO` | Dateien die "TODO" enthalten |
| `class Foo` | Dateien die "class Foo" enthalten |
| `_BW_` | Dateien die "_BW_" enthalten |

**Funktionen:**
- **Fortschrittsanzeige** - Zeigt, wie viele Dateien durchsucht wurden
- **Abbrechen-Button** - Stoppt eine lang laufende Suche
- **Regex-Toggle** - Suche mit regulären Ausdrücken (z.B. `TODO|FIXME`)
- **Groß-/Kleinschreibung Toggle** - Exakte Groß-/Kleinschreibung beachten (standardmäßig deaktiviert)
- **Binärdatei-Erkennung** - Überspringt automatisch Bilder, Executables, etc.
- **Dateigröße-Limit** - Dateien über 1 MB werden für bessere Performance übersprungen
- **Suchhistorie** - Klicke auf ▼, um deine letzten Suchen zu sehen (letzte 10)
- **Treffer-Vorschau** - Bei Dateiauswahl werden Treffer hervorgehoben und eine Navigationsleiste erscheint
- **Treffer-Navigation** - Nutze ◀/▶ oder F3/Shift+F3 zum Wechseln zwischen Treffern
- **Erweiterte Suche** - Klicke auf ⚙ für kombinierte Dateiname + Inhalt-Suche mit Filtern

### Erweiterte Suche

Klicke auf den **⚙**-Button neben dem Suchfeld, um den Erweiterte-Suche-Dialog zu öffnen. Funktionen:

- **Kombinierte Suche** - Filtern nach Dateiname UND Inhalt gleichzeitig
- **Include/Exclude Patterns** - z.B. nur `*.py` einschließen aber `*test*` ausschließen
- **Datumsfilter** - Dateien finden die nach/vor einem bestimmten Datum geändert wurden
- **Dateigröße-Limit** - Maximale Dateigröße für Suche anpassen (1-100 MB)

### Tipps

- Die Suche aktualisiert sich während der Eingabe (mit kurzer Verzögerung für bessere Performance)
- Leere das Suchfeld, um wieder alle Dateien anzuzeigen
- Kombiniere mit dem **Anzeigen:**-Filter für präzisere Ergebnisse
- Pattern-Matching ist für Dateinamen case-insensitive
- Die Inhaltssuche läuft im Hintergrund, sodass die Oberfläche reaktionsfähig bleibt

### Beispiele

**Test-Dateien finden (Dateiname-Modus):**
1. Tippe `*test*.py` in das Suchfeld
2. Nur Python-Dateien mit "test" im Namen werden angezeigt

**Konfigurationsdateien finden (Dateiname-Modus):**
1. Tippe `*.{json,yaml,yml,toml}` in das Suchfeld
2. Alle Konfigurationsdateien werden angezeigt

**Dateien mit TODO finden (Inhalt-Modus):**
1. Wechsle in den **Inhalt**-Modus
2. Tippe `TODO` in das Suchfeld
3. Dateien die "TODO" enthalten werden angezeigt (mit Fortschrittsanzeige)

**Dateien in einem bestimmten Ordner finden (Dateiname-Modus):**
1. Tippe `docs/**/*.md` in das Suchfeld
2. Nur Markdown-Dateien im docs/-Ordner werden angezeigt

---

## Dateibaum

### Navigation

Der Dateibaum zeigt die Ordnerstruktur deines Repository:
- Klicke auf einen **Ordner**, um ihn zu erweitern/zu schließen
- Klicke auf eine **Datei**, um ihren Inhalt anzuzeigen
- Doppelklicke auf eine Datei, um sie zu öffnen

### Dateistatus-Indikatoren

Dateien mit Änderungen zeigen Statusmarker:

| Marker | Bedeutung |
|--------|-----------|
| **[M]** (orange) | Modified |
| **[M*]** (grau) | Modified (nur Zeitstempel) - Inhalt identisch mit HEAD |
| **[A]** (grün) | Added |
| **[D]** (rot) | Deleted |
| **[U]** (blau) | Untracked |
| **[R]** (lila) | Renamed |

### Filteroptionen

Verwende das **Anzeigen:**-Dropdown, um zu filtern, welche Dateien angezeigt werden:

| Filter | Beschreibung |
|--------|--------------|
| **Alle Dateien** | Alle Dateien im Repository anzeigen |
| **Nur geänderte** | Nur geänderte, hinzugefügte, gelöschte oder ungetrackte Dateien |
| **Geändert (ohne Nur-Zeitstempel)** | Geänderte Dateien, ohne solche mit nur Zeitstempeländerungen |
| **Nur Konflikte** | Nur Dateien mit Merge-Konflikten |

### Kontextmenü

Rechtsklick auf Dateien oder Ordner für zusätzliche Optionen:

**Auf einer geänderten Datei:**
- **Dateivergleich anzeigen...** - Side-by-Side-Vergleichsdialog öffnen
- **Mit HEAD vergleichen** - Änderungen seit dem letzten Commit sehen
- **Mit Branch/Commit vergleichen...** - Mit beliebiger Version vergleichen
- **Datei in diesem Ordner erstellen...** - Neue Datei hinzufügen

**Auf einem Ordner:**
- **Datei erstellen...** - Neue Datei in diesem Ordner erstellen

## Datei-Editor

Wenn du eine Datei auswählst, wird ihr Inhalt im Editor rechts angezeigt.

### Editor-Toolbar

Die Toolbar bietet schnellen Zugriff auf häufige Aktionen:

| Schaltfläche | Kürzel | Beschreibung |
|--------------|--------|--------------|
| **Undo** | `Ctrl+Z` | Letzte Bearbeitung rückgängig |
| **Redo** | `Ctrl+Y` | Rückgängig gemachte Bearbeitung wiederholen |
| **Speichern** | `Ctrl+S` | Änderungen in Datei speichern |
| **Verwerfen** | - | Alle ungespeicherten Änderungen verwerfen |

### Syntaxhervorhebung

Der Editor wendet automatisch Syntaxhervorhebung für gängige Dateitypen an:

- Python (`.py`)
- JavaScript/TypeScript (`.js`, `.ts`, `.jsx`, `.tsx`)
- HTML/CSS (`.html`, `.css`, `.scss`)
- JSON/YAML (`.json`, `.yml`, `.yaml`)
- Markdown (`.md`)
- Shell-Skripte (`.sh`, `.bash`)
- SQL (`.sql`)
- C/C++ (`.c`, `.cpp`, `.h`)
- Java (`.java`)

### Dateien bearbeiten

1. **Datei auswählen** im Baum, um sie anzuzeigen
2. **Änderungen machen** direkt im Editor
3. **Speichern** mit `Ctrl+S` oder Speichern-Schaltfläche klicken

Wenn du ungespeicherte Änderungen hast:
- Der Tab-Titel zeigt einen Stern: **Inhalt ***
- Speichern- und Verwerfen-Schaltflächen werden aktiv

### Änderungen verwerfen

Wenn du alle deine Bearbeitungen rückgängig machen und die Originaldatei wiederherstellen möchtest:

1. **Verwerfen** in der Toolbar klicken
2. Bei Aufforderung bestätigen
3. Die Datei wird von der Festplatte neu geladen

> **Hinweis:** Verwerfen kehrt zur letzten *gespeicherten* Version auf der Festplatte zurück, nicht zum letzten Git-Commit.

## Neue Dateien erstellen

Du kannst neue Dateien direkt aus der Dateiansicht erstellen:

1. **Rechtsklick** im Dateibaum
2. **Datei erstellen...** wählen (oder **Datei in diesem Ordner erstellen...**)
3. Dateinamen eingeben
4. Die Datei wird erstellt und im Editor geöffnet

Die neue Datei erscheint als "Untracked", bis du sie stagst und committest.

## Konflikt-Erkennung

Wenn eine Datei Git-Konfliktmarker enthält (`<<<<<<<`, `=======`, `>>>>>>>`), erscheint ein Warn-Banner:

> **Diese Datei enthält ungelöste Konfliktmarker!**

Klicke **Konflikt lösen...**, um den Merge-Editor zu öffnen und die Konflikte richtig zu lösen.

## Tastaturkürzel

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+F` | Suchfeld fokussieren |
| `Escape` | Suche löschen / Fokus entfernen |
| `Ctrl+S` | Aktuelle Datei speichern |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |

## Tipps

### Für schnelle Bearbeitungen verwenden
Der integrierte Editor ist perfekt für schnelle Fixes. Für größere Änderungen verwende deinen bevorzugten externen Editor.

### Auf ungespeicherte Änderungen achten
Der Stern (*) im Tab-Titel erinnert dich daran, vor dem Dateiwechsel zu speichern.

### Konfigurationsdateien erstellen
Verwende "Datei erstellen", um schnell `.gitignore`, `README.md` oder andere Konfigurationsdateien hinzuzufügen.

## Nächste Schritte

- Erfahre mehr über die [Änderungsansicht](changes-view.md) zum Stagen von Dateien
- Erkunde [Tastaturkürzel](../keyboard-shortcuts.md)
