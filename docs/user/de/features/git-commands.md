# Git Commands Panel

Das **Git Commands Panel** zeigt alle Git-Operationen, die PyGitMerge ausführt. Es ist ein mächtiges Lern- und Debugging-Werkzeug, das vollständige Transparenz über alle Git-Aktivitäten bietet.

## Panel öffnen

- **Menü**: View → Git Commands
- **Tastenkürzel**: `Ctrl+G`
- **Statusleiste**: Klick auf "Git Commands"
- **Collapsible Panel**: Unten in der Hauptansicht

## Übersicht

```
┌─────────────────────────────────────────────────────────────────┐
│ Git Commands       [Filter...] [Intern] [Sort ⬇] [Leeren]      │
├──────────────────────────────┬──────────────────────────────────┤
│ COMMAND LIST                 │ OUTPUT PANEL                     │
│                              │                                  │
│ ✓ 14:32:05 git push (1.2s)  │ Enumerating objects: 5, done.   │
│   → Uploads to origin        │ Counting objects: 100% (5/5)    │
│                              │ Writing objects: 100% (3/3)      │
│ ✗ 14:31:58 git merge (0.8s) │                                  │
│   ERROR → Merge conflict!    │ To github.com:user/repo.git     │
│                              │    abc1234..def5678 main->main   │
│                              │                                  │
│                              │ [Copy] [Save Log]                │
└──────────────────────────────┴──────────────────────────────────┘
```

## Features

### 1. Command-Liste

Jeder Git-Befehl wird angezeigt mit:

- **Zeitstempel** - Wann wurde der Befehl ausgeführt (HH:MM:SS)
- **Command** - Der vollständige Git-Befehl
- **Duration** - Wie lange die Ausführung dauerte
  - < 1s: `450ms` (normal)
  - < 5s: `3.2s` (normal)
  - < 10s: `8.5s` (gelb)
  - ≥ 10s: `15.3s` (orange/rot)
- **Status** - ✓ Erfolg oder ✗ Fehler
- **Backend** - `CLI` oder `pygit2` (wenn CLI-Backend verwendet wurde)
- **Erklärung** - Deutsche Beschreibung was der Befehl macht

### 2. Filter

Suche nach Befehlen durch Eingabe in das **Filter**-Feld:

```
Filter: "push"  → Zeigt nur Commands mit "push" im Namen
Filter: "main"  → Zeigt nur Commands die "main" enthalten
```

- **Clear**: X-Button im Filterfeld löscht den Filter
- **Tastenkürzel**: `Escape` löscht den Filter

### 3. Sort Toggle

Sortiere die Command-Liste:

- **Sort ⬇** - Neueste zuerst (Standard)
- **Sort ⬆** - Älteste zuerst

### 4. Intern Toggle

Zeige oder verstecke **interne Commands**:

- **Intern** (aus) - Nur User-Actions anzeigen (push, pull, commit, merge, etc.)
- **Intern ✓** (an) - Auch Hintergrund-Operations anzeigen (status, list_branches, etc.)

**Interne Commands** sind Lese-Operationen die PyGitMerge automatisch im Hintergrund ausführt:
- `status` - Git Status beim Refresh
- `list_branches` - Branch-Liste laden
- `list_commits` - Commit-History laden
- `list_tags` - Tags laden
- etc.

Diese werden grau/gedämpft dargestellt.

### 5. Output Panel

Zeigt **stdout** und **stderr** des ausgewählten Commands:

- Klicke auf einen Command in der Liste
- Rechte Seite zeigt die vollständige Output
- **stderr** wird rot hervorgehoben
- Bei Fehlern: Detaillierte Fehlermeldungen

**Buttons:**
- **Copy** - Kopiert Output in die Zwischenablage
- **Save Log** - Speichert Output als `.txt` oder `.log` Datei

### 6. Error Highlighting

Fehlgeschlagene Commands werden visuell hervorgehoben:

- ✗ **Roter Status-Icon**
- **Roter Hintergrund-Tint** (leicht transparent)
- **Linker roter Border** (3px)
- **ERROR Label** im Text

### 7. Context Menu

**Rechtsklick** auf einen Command öffnet Menü:

- **Copy Command** - Kopiert den Command in die Zwischenablage
- **Copy Output** - Kopiert den Output
- **Select All** - Wählt alle Commands aus
- **Clear All** - Löscht alle Commands

## Tastenkürzel

| Taste | Funktion |
|-------|----------|
| **↑ / ↓** | Navigiere durch Commands |
| **Enter** | Zeige Output des ausgewählten Commands |
| **Escape** | Löscht Filter |
| **Ctrl+C** | Kopiert ausgewählten Command |
| **Ctrl+A** | Wählt alle Commands aus |

## Beispiele

### Erfolgreicher Push

```
14:32:05  git push origin main (1.2s)  ✓ CLI
          Lädt Commits zu 'origin' hoch

OUTPUT:
Enumerating objects: 5, done.
Counting objects: 100% (5/5), done.
Writing objects: 100% (3/3), 312 bytes | 312.00 KiB/s, done.
Total 3 (delta 2), reused 0 (delta 0)
To github.com:user/repo.git
   abc1234..def5678  main -> main
```

### Fehlgeschlagener Merge

```
14:31:58  git merge feature (0.8s)  ✗
ERROR     Merge Konflikt!

OUTPUT (stderr):
CONFLICT (content): Merge conflict in src/main.py
Automatic merge failed; fix conflicts and then commit the result.
```

### Interner Command

```
14:30:12  status (0.3s)  ✓
          Zeigt den Status des Arbeitsverzeichnisses

[Grau/gedämpft dargestellt wenn "Intern ✓" aktiv]
```

## Vorteile

### 🎓 Lernen

- Verstehe welche Git-Befehle zu welchen Aktionen gehören
- Siehe die exakte Git-Syntax
- Erleichtert späteren Wechsel zur Kommandozeile

### 🔍 Transparenz

- Vollständige Einsicht in alle Git-Operationen
- Kein "Black Box"-Verhalten
- Perfekt für Power-User und Entwickler

### 🐛 Debugging

- Bei Problemen: Siehe exakten Fehler im Output
- Performance-Analyse durch Duration-Anzeige
- Nachvollziehbare Historie aller Operations

### 📊 Performance

- Identifiziere langsame Operations (> 5s = gelb/orange)
- Vergleiche CLI vs pygit2 Backend Performance
- Optimiere Workflows basierend auf Timing

## Tipps

- **Speicher**: Panel merkt sich die letzten 100 Commands
- **Themes**: Passt sich automatisch an alle 5 Themes an
- **Panel-Größe**: Splitter zwischen Command-Liste und Output ist verschiebbar
- **Collapsible**: Output-Panel kann eingeklappt werden
- **Backend-Info**: `CLI` Label zeigt wenn CLI-Backend verwendet wurde

## Limitierungen

- Output-Capturing funktioniert am besten mit CLI-Backend
- pygit2-Backend zeigt synthetische Nachrichten (keine echten stdout/stderr)
- Sehr alte Commands werden nach 100 Einträgen überschrieben

## Integration mit anderen Features

- **Changes View**: Bei Refresh werden `status` Commands geloggt
- **Branch View**: Branch-Wechsel wird als `checkout` geloggt
- **Remote Operations**: `fetch`, `pull`, `push` werden detailliert geloggt
- **Merge Editor**: Merge-Konflikte zeigen detaillierte stderr-Ausgabe
