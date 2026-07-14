# Tastaturkürzel

Beschleunige deinen Workflow mit diesen Tastaturkürzeln.

## Globale Kürzel

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+O` | Repository öffnen |
| `Ctrl+Shift+C` | Repository klonen |
| `Ctrl+Shift+N` | Neues Repository initialisieren |
| `Ctrl+W` | Repository schließen |
| `F5` | Ansicht aktualisieren |
| `Ctrl+G` | Git-Befehle-Panel ein-/ausblenden |
| `Ctrl+Shift+R` | Repositories-Panel ein-/ausblenden |
| `Ctrl+Shift+B` | Branches-Panel ein-/ausblenden |
| `Ctrl+E` | Geänderte Dateien-Panel ein-/ausblenden (Verlauf-Tab) |
| `F1` | Hilfe öffnen |
| `Ctrl+Shift+A` | Assistent ein-/ausblenden |
| `Ctrl+,` | Einstellungen öffnen |
| `Ctrl+Q` | Anwendung beenden |

## Repository-Operationen

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Shift+F` | Fetch von Remote |
| `Ctrl+Shift+L` | Pull von Remote |
| `Ctrl+Shift+P` | Push zu Remote |
| `Ctrl+Shift+M` | Branch mergen |
| `Ctrl+Shift+S` | Stash-Dialog öffnen |

## Tab-Navigation

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+1` | Zum Verlauf-Tab wechseln |
| `Ctrl+2` | Zum Änderungen-Tab wechseln |
| `Ctrl+3` | Zum Dateien-Tab wechseln |
| `Ctrl+Tab` | Nächster Tab |
| `Ctrl+Shift+Tab` | Vorheriger Tab |

## Bearbeitung

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Z` | Rückgängig |
| `Ctrl+Shift+Z` | Wiederholen |
| `Ctrl+C` | Kopieren |
| `Ctrl+V` | Einfügen |
| `Ctrl+X` | Ausschneiden |

## Ansicht

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+B` | Seitenleiste ein-/ausblenden |
| `Ctrl++` | Vergrößern |
| `Ctrl+-` | Verkleinern |
| `Ctrl+0` | Zoom zurücksetzen |

## Änderungsansicht

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Enter` | Gestagete Änderungen committen |
| `Ctrl+A` | Alle Dateien stagen |
| `Ctrl+Shift+U` | Ausgewählte Dateien unstagen |
| `Ctrl+Shift+D` | Ausgewählte Änderungen verwerfen |

## Merge-Editor

Beim Lösen von Konflikten im Merge-Editor:

### Schnellaktionen (Industriestandard)

| Kürzel | Aktion |
|--------|--------|
| `Alt+Left` | Links verwenden (incoming) |
| `Alt+Right` | Rechts verwenden (current) |
| `Alt+B` | Beide verwenden (links dann rechts) |

### Alternative Aktionen (Legacy)

| Kürzel | Aktion |
|--------|--------|
| `Alt+1` | Links verwenden (incoming) |
| `Alt+2` | Rechts verwenden (current) |
| `Alt+3` | Beide verwenden |

### Massenoperationen

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Shift+1` | Alle von Links verwenden |
| `Ctrl+Shift+2` | Alle von Rechts verwenden |

### Navigation

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+[` / `F7` | Vorheriger Konflikt |
| `Ctrl+]` / `F8` | Nächster Konflikt |
| `Tab` | Nächstes Panel fokussieren |
| `Shift+Tab` | Vorheriges Panel fokussieren |

### Allgemein

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Z` | Rückgängig |
| `Ctrl+Y` | Wiederholen |
| `Ctrl+S` | Auflösung speichern |
| `Ctrl+Shift+W` | Word-Level Merge für aktuelle Zeile öffnen |
| `Escape` | Editor schließen |

### Multi-Datei-Modus

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+PageUp` | Vorherige Datei |
| `Ctrl+PageDown` | Nächste Datei |

## Verlaufsansicht

| Kürzel | Aktion |
|--------|--------|
| `Enter` | Commit-Details anzeigen |
| `Ctrl+Click` | Mehrfachauswahl von Commits |
| `Shift+Click` | Bereichsauswahl von Commits |

### Kontextmenü-Aktionen
Rechtsklick auf Commits für zusätzliche Optionen:
- **Compare** (mit 2 ausgewählten Commits) - Unterschiede zwischen Commits vergleichen
- **Cherry-pick** - Commit auf aktuellen Branch anwenden
- **Revert** - Commit erstellen, der Änderungen rückgängig macht
- **Push up to...** - Diesen Commit und frühere pushen
- **Copy SHA** - Commit-Hash in Zwischenablage kopieren

## Graph-Dialog

Wenn der Git-Graph-Dialog geöffnet ist:

| Kürzel | Aktion |
|--------|--------|
| `/` | Sucheingabe fokussieren |
| `Ctrl+F` | Sucheingabe fokussieren (Alternative) |
| `Ctrl+E` | Graph als PNG exportieren |
| `Ctrl+Shift+C` | Graph in Zwischenablage kopieren |
| `Ctrl` + Mausrad | Vergrößern/Verkleinern |
| Mittlere Maustaste + Ziehen | Canvas verschieben |
| `Escape` | Dialog schließen |

**Hinweis:** Das Suchfeld unterstützt Live-Filterung - Ergebnisse aktualisieren sich während der Eingabe.

## Branch-Panel

| Kürzel | Aktion |
|--------|--------|
| `Enter` | Zu Branch wechseln |
| `Delete` | Branch löschen (mit Bestätigung) |
| `F2` | Branch umbenennen |

### Kontextmenü-Aktionen
Rechtsklick auf Branches für zusätzliche Optionen:
- **Checkout** - Zu diesem Branch wechseln
- **Merge into...** - In aktuellen Branch mergen
- **Rebase Current onto This** - Aktuellen Branch auf ausgewählten rebasen
- **Create Branch** - Neuen Branch von hier erstellen
- **Rename/Delete** - Branch-Verwaltung
- **Copy Name** - Branch-Namen in Zwischenablage kopieren

## Tags-Panel

| Kürzel | Aktion |
|--------|--------|
| `Enter` | Tag auschecken (detached HEAD) |
| `Delete` | Tag löschen (mit Bestätigung) |

### Kontextmenü-Aktionen
Rechtsklick auf Tags für:
- **Checkout** - Zu Tag wechseln
- **View Details** - Tag-Informationen anzeigen
- **Create Branch from Here** - Branch an diesem Tag starten
- **Copy** - Tag-Namen kopieren
- **Delete** - Tag entfernen

## Dateiansicht / Editor

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+S` | Aktuelle Datei speichern |
| `Ctrl+Z` | Rückgängig |
| `Ctrl+Y` | Wiederholen |

## Repositories-Panel

| Kürzel | Aktion |
|--------|--------|
| `Enter` | Ausgewähltes Repository öffnen |
| `Delete` | Aus Liste der zuletzt verwendeten entfernen |

## Tipps

- Die meisten Kürzel werden auch in Menüeinträgen angezeigt
- Bewege den Mauszeiger über Toolbar-Buttons, um deren Kürzel zu sehen
- Achte auf die `?`-Hilfe-Buttons für kontextspezifische Anleitungen
