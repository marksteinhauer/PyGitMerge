# Einstellungen

Die **Einstellungen** (Preferences) ermöglichen die Anpassung von PyGitMerge an deine Arbeitsweise. Der Dialog nutzt eine Sidebar-Navigation mit 5 Seiten.

> **Hinweis:** Git-bezogene Einstellungen (Identität, Aliases, Pull/Push-Verhalten) befinden sich in einem eigenen Dialog: [Git-Konfiguration](git-settings.md).

## Einstellungen öffnen

- **Menü:** Edit → Preferences
- **Tastenkürzel:** `Ctrl+,`

## Erscheinungsbild (Appearance)

### Theme

Wähle das Farbschema:
- **System** - Folgt den Systemeinstellungen (hell/dunkel)
- **Light** - Helles Theme
- **Warm Light** - Warmes helles Theme (Standard)
- **Dark** - Dunkles Theme
- **Midnight** - Sehr dunkles Theme

Das Theme wird live angewendet. Bei Klick auf **Cancel** wird das vorherige Theme wiederhergestellt.

### Sprache

Wähle die Sprache der Benutzeroberfläche:
- **English** - Englisch (Standard)
- **Deutsch** - Deutsch
- **Español** - Spanisch
- **Français** - Französisch

Sprachänderungen werden sofort auf alle Labels angewendet — kein Neustart erforderlich. Bei Klick auf **Cancel** wird die vorherige Sprache wiederhergestellt.

### Repositories Panel

- **Max Recent Repositories**: Anzahl der Repositories im Repositories Panel (5-200, Standard: 20)

## Editor

### Code Editor

- **Font**: Monospace-Schriftart für die Code-Anzeige
- **Font Size**: Schriftgröße in Punkten (6-72 pt, Standard: 10)
- **Tab Width**: Anzahl Leerzeichen pro Tab-Zeichen (2-8, Standard: 4)
- **Show line numbers**: Zeilennummern anzeigen (Standard: ein)
- **Syntax highlighting**: Farbige Code-Darstellung (Standard: ein)
- **Show whitespace characters**: Whitespace-Zeichen sichtbar machen
- **Auto-indent**: Automatische Einrückung

### Merge Editor

- **Show word-level differences**: Änderungen auf Wort-Ebene innerhalb geänderter Zeilen hervorheben
- **Automatically stage files after saving**: Gelöste Konflikte automatisch zur Staging-Area hinzufügen (Standard: ein)

### Leistung

- **Diff Cache Size**: Maximale Anzahl gecachter Diffs (Standard: 100)

> **Hinweis:** Diese Einstellungen gelten für alle Code-Ansichten: Diff-Viewer, Datei-Ansicht und Merge-Editor.

## Tastenkürzel (Shortcuts)

Alle Tastenkürzel können angepasst werden:

1. Wähle einen Eintrag im Baum
2. Klicke in das Tastenkürzel-Feld und drücke die gewünschte Kombination
3. Klicke **Assign** zum Zuweisen
4. Klicke **Reset** um ein einzelnes Kürzel zurückzusetzen

Geänderte Kürzel werden **fett** dargestellt. Änderungen werden sofort wirksam.

### Kategorien

- **File**: Datei-Operationen (Öffnen, Schließen, Beenden)
- **Edit**: Bearbeiten (Undo, Redo, Einstellungen)
- **View**: Ansicht (Panels ein-/ausblenden)
- **Git**: Git-Operationen (Commit, Fetch, Pull, Push)
- **Merge Editor**: Konfliktauflösung (Navigation, Aktionen)

## Externe Tools

### Diff Tool

Externes Programm für Dateivergleiche. PyGitMerge erkennt automatisch installierte Tools.

### Merge Tool

Externes Programm für Drei-Wege-Merges.

### External Editor

Externer Text-Editor (z.B. `code`, `vim`, `nano`, `gedit`).

**Unterstützte Tools:**
- **meld** - Grafisches Diff/Merge-Tool (empfohlen)
- **kdiff3** - KDE Diff/Merge-Tool
- **kompare** - KDE Diff-Tool
- **diffuse** - GTK Diff-Tool
- **code** - Visual Studio Code
- **vimdiff** - Vim-basiertes Diff/Merge

## Erweitert (Advanced)

### Log-Level

| Level | Beschreibung |
|-------|--------------|
| **DEBUG** | Alle Details (für Fehlersuche) |
| **INFO** | Normale Ereignisse (Standard) |
| **WARNING** | Nur Warnungen und Fehler |
| **ERROR** | Nur Fehler |

## Geänderte Werte erkennen

Einstellungen, die vom Standardwert abweichen, werden mit **fettem Label** markiert. So erkennst du auf einen Blick, welche Werte angepasst wurden.

## Standardwerte wiederherstellen

Klicke **Restore Defaults** um die Einstellungen der aktuellen Seite auf Standardwerte zurückzusetzen.

> **Hinweis:** Dies setzt nur die Anwendungseinstellungen der aktuellen Seite zurück. Git-Einstellungen werden separat in der [Git-Konfiguration](git-settings.md) verwaltet.

### Alle Einstellungen zurücksetzen

1. Schließe PyGitMerge
2. Lösche die Konfigurationsdatei:
   - **Linux**: `~/.config/PyGitMerge/PyGitMerge.conf`
   - **macOS**: `~/Library/Preferences/PyGitMerge.plist`
   - **Windows**: Registry oder `%APPDATA%\PyGitMerge`
3. Starte PyGitMerge neu

## Nächste Schritte

- Konfiguriere Git-Identität und Aliases in der [Git-Konfiguration](git-settings.md)
- Erkunde die [Tastaturkürzel](../keyboard-shortcuts.md)
- Lerne den [Merge-Editor](merge-editor.md) kennen
- Lies die [Troubleshooting](../troubleshooting/common-issues.md) Tipps
