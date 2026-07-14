# Einklappbare Panels

PyGitMerge verwendet **einklappbare Panels**, um den Arbeitsbereich zu maximieren und gleichzeitig wichtige Werkzeuge zugänglich zu halten. Panels klappen automatisch zu einem schmalen Streifen zusammen, wenn sie verkleinert werden, was versehentlichen Verlust verhindert und eine klare Möglichkeit zur Wiederherstellung bietet.

## Übersicht

Zwei Haupt-Panels können eingeklappt werden:

1. **Branches-Panel** (linke Seite) - Zeigt Branches und Tags
2. **Geänderte Dateien-Panel** (rechte Seite, nur History-Tab) - Zeigt im ausgewählten Commit geänderte Dateien

## Wie Panels funktionieren

### Automatisches Einklappen

Wenn du einen Splitter-Griff ziehst, um ein Panel zu verkleinern:

- **Unter 100px Breite**: Panel klappt automatisch zu einem **28px vertikalen Streifen** zusammen
- **Streifen zeigt**: Icon (Baum für Branches, Dokument für Geänderte Dateien) und vertikalen Text-Label
- **Visuelles Feedback**: Eingeklappter Streifen ist immer sichtbar und klickbar

### Panels aufklappen

Stelle ein eingeklapptes Panel wieder her durch:

1. **Klick auf den eingeklappten Streifen** - Klappt auf Standardbreite auf (250px)
2. **Ansicht-Menü verwenden** - Wähle "Branches-Panel" oder "Geänderte Dateien-Panel"
3. **Tastenkürzel verwenden**:
   - `Ctrl+Shift+B` - Branches-Panel umschalten
   - `Ctrl+E` - Geänderte Dateien-Panel umschalten (nur History-Tab)
4. **Splitter ziehen** - Manuell aufklappen durch Ziehen über 100px

### Menü-Integration

Das **Ansicht**-Menü zeigt Panel-Sichtbarkeit:

```
Ansicht
  ...
  ✓ Branches-Panel         Ctrl+Shift+B
  ✓ Geänderte Dateien-Panel    Ctrl+E
```

- **Häkchen** (✓) zeigt an, dass Panel aufgeklappt ist
- **Kein Häkchen** zeigt an, dass Panel eingeklappt ist
- Häkchen aktualisieren sich automatisch beim Ein-/Ausklappen

## Branches-Panel

### Position
Linke Seite des Hauptfensters (sichtbar in allen Tabs)

### Enthält
- Branch-Liste mit aktuellem Branch-Indikator
- Tags-Bereich
- Branch-Operationen (Checkout, Erstellen, Merge, etc.)

### Tastenkürzel
`Ctrl+Shift+B` - Sichtbarkeit umschalten

### Wann einklappen
- Beim Anzeigen von Commit-Details und mehr horizontalem Platz benötigt wird
- Beim Fokussieren auf Dateiänderungen oder Merge-Konflikte
- Beim Arbeiten mit breiten Diffs

### Wann aufklappen
- Beim Wechseln von Branches
- Beim Erstellen oder Verwalten von Branches/Tags
- Beim Vergleichen von Branches

## Geänderte Dateien-Panel

### Position
Rechte Seite des History-Tabs (nur in History-Ansicht sichtbar)

### Enthält
- Liste der im ausgewählten Commit geänderten Dateien
- Dateistatus-Indikatoren (hinzugefügt, geändert, gelöscht)
- Schnellaktionen (anzeigen, vergleichen, im Editor öffnen)

### Tastenkürzel
`Ctrl+E` - Sichtbarkeit umschalten

### Wann einklappen
- Beim Anzeigen von Commit-Nachrichten und Graph
- Beim Fokussieren auf Commit-Metadaten
- Beim Arbeiten auf schmalen Bildschirmen

### Wann aufklappen
- Beim Überprüfen von Commit-Änderungen
- Beim Vergleichen von Dateien über Commits hinweg
- Beim Untersuchen bestimmter Dateiänderungen

## Panel-Status-Persistenz

Panel-Status (aufgeklappt/eingeklappt) werden **nicht** über Sitzungen hinweg gespeichert. Alle Panels starten aufgeklappt wenn du:
- Ein Repository öffnest
- PyGitMerge startest
- Repositories wechselst

Dies stellt einen konsistenten Ausgangspunkt sicher und verhindert Verwirrung durch versteckte Panels.

## Tipps & Best Practices

### Visuelle Indikatoren
Eingeklappte Panels zeigen **klare visuelle Hinweise**:
- Dünner vertikaler Streifen (28px breit)
- Großes Icon oben
- Vertikaler Text-Label
- Hover-Cursor ändert sich zu Zeiger (klickbar)

### Arbeitsbereich-Management
- **Branches-Panel**: Einklappen wenn du nicht häufig Branches wechseln musst
- **Geänderte Dateien-Panel**: Aufgeklappt lassen beim Überprüfen der Commit-Historie
- **Tastenkürzel**: Schnellste Art, Panels während des Workflows umzuschalten

### Bildschirmplatz-Optimierung
Für schmale Bildschirme oder nebeneinander liegende Fenster:
1. Klappe Branches-Panel mit `Ctrl+Shift+B` ein
2. Klappe Geänderte Dateien-Panel mit `Ctrl+E` ein
3. Nutze Tastenkürzel zum Umschalten wenn nötig
4. Panels werden auf vernünftige Standardbreiten wiederhergestellt

### Versehentliches Einklappen verhindern
Panels klappen automatisch nur ein, wenn unter 100px gezogen. Dieser Schwellwert:
- Verhindert versehentliches Einklappen beim normalen Verkleinern
- Bietet beabsichtigtes Einklappen wenn gewünscht
- Stellt sicher, dass Panels nicht unerwartet verschwinden

### Eingeklappte Panels finden
Wenn ein Panel zu fehlen scheint:
1. Suche nach dem **28px vertikalen Streifen** links (Branches) oder rechts (Geänderte Dateien)
2. Prüfe **Ansicht-Menü** Häkchen, um zu sehen, welche Panels eingeklappt sind
3. Nutze **Tastenkürzel**, um Panels schnell wiederherzustellen
4. Klicke direkt auf den **eingeklappten Streifen**

## Tastenkürzel

| Kürzel | Aktion |
|----------|--------|
| `Ctrl+Shift+B` | Branches-Panel umschalten |
| `Ctrl+E` | Geänderte Dateien-Panel umschalten (nur History-Tab) |

## Fehlerbehebung

### Panel lässt sich nicht aufklappen
- Stelle sicher, dass du im richtigen Tab bist (Geänderte Dateien funktioniert nur im History-Tab)
- Versuche das Ansicht-Menü statt Tastenkürzel
- Prüfe, dass Repository geöffnet ist (Panels sind ohne Repo deaktiviert)

### Panel klappt ständig ein
- Ziehe Splitter nicht unter 100px Breite
- Nutze stattdessen Tastenkürzel zum Umschalten
- Setze breitere initiale Panel-Größen durch Ziehen vor dem Einklappen

### Eingeklappter Panel-Streifen nicht zu finden
- Schaue an den Rändern des Hauptfensters (links für Branches, rechts für Geänderte Dateien im History-Tab)
- Der Streifen ist dünn (28px), aber immer sichtbar wenn eingeklappt
- Prüfe Ansicht-Menü, um Panel-Status zu verifizieren

## Siehe auch

- [History-Ansicht](history.md) - Mit Commit-Historie arbeiten
- [Branches](branches.md) - Branches und Tags verwalten
- [Tastenkürzel](../keyboard-shortcuts.md) - Alle Tastenkürzel
- [Einstellungen](settings.md) - PyGitMerge anpassen
