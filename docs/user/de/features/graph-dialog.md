# Git Graph Dialog

Der **Git Graph Dialog** bietet eine interaktive, funktionsreiche Visualisierung der Commit-Historie deines Repositories. Er bietet erweiterte Filterung, Export-Funktionen und detaillierte Commit-Inspektion über das hinaus, was die Standard-History-Ansicht bietet.

## Den Graph-Dialog öffnen

1. Wechsle zum **History**-Tab im Hauptfenster
2. Klicke den **Graph anzeigen** Button in der Toolbar

Ein neues Dialog-Fenster öffnet sich mit einer interaktiven Graph-Visualisierung.

## Übersicht

Der Graph-Dialog präsentiert deine Git-Historie als interaktive Zeichenfläche, auf der:

- **Commit-Knoten** jeden Commit mit seiner Nachricht und Metadaten zeigen
- **Graph-Linien** Commits mit ihren Parents verbinden und die Branch-Struktur visualisieren
- **GitFlow-Icons** Branch-Typen auf einen Blick identifizieren (main, develop, feature, hotfix, release, bugfix)
- **Farben** verschiedene Branches und Merge-Muster unterscheiden
- **Story-Gruppen** zusammengehörige Commits von Feature-Branches organisieren

## Interaktive Navigation

### Schwenken und Zoomen

Navigiere einfach durch große Commit-Historien:

| Aktion | Methode |
|--------|--------|
| **Schwenken** | Mittelklick-Ziehen oder Klick-und-Ziehen auf der Zeichenfläche |
| **Hineinzoomen** | `Ctrl` + Mausrad nach oben |
| **Herauszoomen** | `Ctrl` + Mausrad nach unten |
| **Ansicht zurücksetzen** | Klicke den "Zoom zurücksetzen" Button in der Toolbar |

### Ansichtsmodi

Wechsle zwischen verschiedenen Visualisierungsmodi:

- **Standard-Ansicht** - Traditioneller Git-Graph mit allen Commits
- **Story-Ansicht** - Gruppiert Commits nach Feature-Branches für bessere Organisation

Nutze den Ansichtsmodus-Schalter in der Toolbar zum Wechseln.

## Commit-Informationen

### Commit-Details anzeigen

**Doppelklicke** auf einen Commit, um den **Commit-Details-Dialog** zu öffnen, der zeigt:

- Vollständige Commit-Nachricht
- Autorname und E-Mail
- Commit-Datum und -Uhrzeit
- Vollständiger und abgekürzter SHA-Hash
- Parent-Commit(s)
- Liste der geänderten Dateien mit Status (Hinzugefügt, Geändert, Gelöscht, Umbenannt)

Vom Commit-Details-Dialog aus kannst du:
- **Datei anzeigen** - Dateiinhalt bei diesem Commit sehen
- **Datei vergleichen** - Side-by-Side-Diff für geänderte Dateien anzeigen

### Kontextmenü-Aktionen

**Rechtsklicke** auf einen Commit, um diese Git-Operationen aufzurufen:

| Aktion | Beschreibung | Status |
|--------|-------------|--------|
| **Details anzeigen** | Commit-Details-Dialog öffnen | Verfügbar |
| **Branch erstellen** | Neuen Branch ab diesem Commit erstellen | Verfügbar |
| **Tag erstellen** | Diesen Commit mit einem Versions-Label taggen | Verfügbar |
| **Cherry-Pick** | Änderungen dieses Commits auf deinen aktuellen Branch anwenden | Verfügbar |
| **Revert** | Neuen Commit erstellen, der diese Änderungen rückgängig macht | Verfügbar |
| **Checkout** | Dein Arbeitsverzeichnis auf diesen Commit umschalten (detached HEAD) | Verfügbar |
| **SHA kopieren** | Commit-Hash in Zwischenablage kopieren | Verfügbar |
| **Reset hierher** | Aktuellen Branch auf diesen Commit verschieben (soft/mixed/hard) | Geplant |
| **Push bis zu...** | Diesen Commit und alle früheren zum Remote pushen | Geplant |
| **Mit Arbeitsverzeichnis vergleichen** | Sehen, wie sich dieser Commit von deinen aktuellen Dateien unterscheidet | Geplant |

**Hinweis**: Features, die als "Geplant" markiert sind, sind für zukünftige Implementierung dokumentiert.

## GitFlow Branch-Visualisierung

Der Graph erkennt und beschriftet GitFlow-Branches automatisch mit Icons:

| Icon | Branch-Typ | Muster |
|------|-------------|----------|
| | **Main** | `main`, `master` |
| | **Develop** | `develop`, `dev` |
| | **Feature** | `feature/*` |
| | **Hotfix** | `hotfix/*` |
| | **Release** | `release/*` |
| | **Bugfix** | `bugfix/*`, `fix/*` |

Diese Icons erscheinen neben Branch-Namen und helfen dir, die Workflow-Struktur deines Repositories schnell zu verstehen.

### Remote Branch-Indikatoren

Branches, die auf Remote-Repositories existieren, zeigen zusätzliche Indikatoren, um dir zu helfen, den Synchronisationsstatus zu verfolgen.

## Den Graph filtern

Die Filter-Toolbar oben bietet leistungsstarke Möglichkeiten, sich auf bestimmte Commits zu konzentrieren.

### Suchfilter

Durchsuche Commit-Nachrichten und Autoren:

1. Tippe in das **Suchfeld** oben
2. Ergebnisse aktualisieren sich während des Tippens (Live-Filterung)
3. Treffer werden in Commit-Nachricht und Autor-Feldern hervorgehoben

**Tastenkürzel:**
- `/` - Suchfeld fokussieren
- `Ctrl+F` - Suchfeld fokussieren (Standard-Suche-Kürzel)

### Branch-Typ-Filter

Zeige nur Commits von bestimmten Branch-Typen:

1. Klicke das **Branch-Typ** Dropdown
2. Wähle einen Typ: Alle, Main, Develop, Feature, Hotfix, Release, Bugfix, Andere
3. Nur Commits von passenden Branches werden angezeigt

Das ist besonders nützlich für:
- Nur Feature-Arbeit überprüfen
- Hotfixes verfolgen
- Main-Branch-Fortschritt verstehen

### Nur Merges

Zeige nur Merge-Commits:

1. Aktiviere die Checkbox **"Nur Merges anzeigen"**
2. Der Graph zeigt nur Commits mit mehreren Parents

Nutze dies um:
- Zu sehen, wann Branches integriert wurden
- Merge-Muster zu verstehen
- Feature-Abschluss-Meilensteine zu verfolgen

### Datumsbereich-Filter

Filtere Commits nach Datum:

1. Klicke das Feld **Von Datum** und wähle ein Startdatum (oder lass es als "Beliebig")
2. Klicke das Feld **Bis Datum** und wähle ein Enddatum (oder lass es als "Beliebig")
3. Nur Commits im Bereich werden angezeigt

Perfekt für:
- Einen bestimmten Sprint oder Release-Zeitraum überprüfen
- Kürzliche Änderungen analysieren
- Historische Audits

### Alle Filter löschen

Klicke den **Filter löschen** Button, um alle Filter auf Standardwerte zurückzusetzen und wieder alle Commits zu zeigen.

### Filter-Verhalten

- Alle Filter arbeiten zusammen (UND-Logik)
- Gefilterte Commits werden **komprimiert** - keine großen Lücken erscheinen im Graph
- Zeichenflächen-Höhe passt sich automatisch an, wenn Filter sich ändern
- Filter bleiben bestehen, bis du sie löschst oder den Dialog schließt

## Den Graph exportieren

Das Export-Menü (neben der Filter-Toolbar) bietet mehrere Wege, die Graph-Visualisierung zu teilen.

### Als PNG exportieren

Speichere den gesamten Graph als PNG-Bilddatei:

1. Klicke **Export** → **Als PNG exportieren...**
2. Wähle einen Speicherort und Namen
3. Die komplette Zeichenfläche wird gespeichert (nicht nur der sichtbare Bereich)

**Tastenkürzel:** `Ctrl+E`

Das exportierte PNG enthält:
- Alle sichtbaren Commits (respektiert aktuelle Filter)
- Vollständige Graph-Linien und Branch-Struktur
- Commit-Nachrichten und Metadaten
- GitFlow-Icons
- Aktuelle Zoom-Stufe

### In Zwischenablage kopieren

Kopiere das Graph-Bild direkt in deine Zwischenablage:

1. Klicke **Export** → **In Zwischenablage kopieren**
2. Der Graph wird als Bild kopiert
3. Füge es in jede Anwendung ein (Slack, E-Mail, Dokumente, Bildbearbeiter)

**Tastenkürzel:** `Ctrl+Shift+C`

Perfekt für:
- Schnelles Teilen in Team-Chats
- Einbinden in Dokumentation
- Hinzufügen zu Präsentationen

### SVG-Export

**Hinweis:** SVG-Export ist noch nicht implementiert. Die Auswahl dieser Option zeigt eine informative Meldung über den Feature-Status.

SVG-Export ist für ein zukünftiges Release geplant und würde bieten:
- Skalierbare Vektorgrafiken
- Text-durchsuchbare Commit-Nachrichten
- Kleinere Dateigrößen für große Graphen

## Performance

Der Graph-Dialog ist für große Repositories optimiert:

- **Virtualisiertes Rendering** - Nur sichtbare Commits werden gezeichnet
- **Flüssiges Scrollen** - 40-50x Performance-Verbesserung gegenüber früheren Versionen
- **Effiziente Filterung** - Sofortige Updates bei Filter-Änderungen
- **Intelligente Zeichenflächen-Größe** - Speichereffizient auch bei tausenden Commits

Getestet mit Repositories mit 1000+ Commits mit exzellenter Performance.

## Tastenkürzel

| Kürzel | Aktion |
|----------|--------|
| `/` | Suchfeld fokussieren |
| `Ctrl+F` | Suchfeld fokussieren (Alternative) |
| `Ctrl+E` | Graph als PNG exportieren |
| `Ctrl+Shift+C` | Graph in Zwischenablage kopieren |
| `Ctrl` + Mausrad | Hinein-/Herauszoomen |
| `Escape` | Dialog schließen |

**Hinweis:** Drücken von `Enter` im Suchfeld schließt den Dialog **nicht** (beabsichtigt).

## Theme-Unterstützung

Der Graph-Dialog respektiert deine PyGitMerge-Theme-Einstellung:

- **Helles Theme** - Saubere, helle Oberfläche
- **Dunkles Theme** - Augenfreundlich für Nachtarbeit
- **Mitternachts-Theme** - Tiefe dunkelblaue Töne
- **Warmes helles Theme** - Sanfte, warme Farben

Die Filter-Toolbar, Graph-Farben und alle UI-Elemente passen sich automatisch an.

## Tipps und Best Practices

### Komplexe Historien verstehen

- Nutze **Story-Ansicht**, um zusammengehörige Feature-Arbeit zu gruppieren
- Aktiviere **"Nur Merges anzeigen"**, um Integrationspunkte zu sehen
- Filtere nach **Datumsbereich**, um dich auf einen bestimmten Zeitraum zu konzentrieren
- Suche nach **Autornamen**, um individuelle Beiträge zu verfolgen

### Mit großen Repositories arbeiten

- Nutze Filter, um visuelle Komplexität zu reduzieren
- Exportiere gefilterte Ansichten für Dokumentation
- Zoome heraus für Gesamtstruktur, zoome hinein für Details
- Nutze Branch-Typ-Filter, um bestimmte Workflows zu isolieren

### Kollaborative Workflows

- Exportiere Graphen, um Merge-Strategien zu dokumentieren
- Kopiere in Zwischenablage für schnelle Team-Diskussionen
- Nutze Kontextmenü, um Branches von bestimmten Commits zu erstellen
- Cherry-Picke Commits visuell über Branches hinweg

### Dokumentation und Reporting

1. Wende Filter an, um relevante Commits zu zeigen
2. Passe Zoom an, um den wichtigen Bereich einzupassen
3. Exportiere als PNG oder kopiere in Zwischenablage
4. Füge in Reports, Wikis oder Präsentationen ein

### Merge-Probleme beheben

1. Nutze **"Nur Merges anzeigen"** Filter
2. Rechtsklicke auf problematischen Merge → **Details anzeigen**
3. Überprüfe geänderte Dateien und Konflikte
4. *(Geplant: Mit Arbeitsverzeichnis vergleichen, um Auswirkungen zu verstehen)*

## Häufige Workflows

### Kürzliche Feature-Arbeit überprüfen

1. Öffne Graph-Dialog
2. Setze **Branch-Typ** auf "Feature"
3. Setze **Von Datum** auf Sprint-Startdatum
4. Überprüfe alle Feature-Commits isoliert

### Ein Release dokumentieren

1. Filtere auf den Release-Zeitraum
2. Aktiviere **"Nur Merges anzeigen"**, um integrierte Features zu sehen
3. Exportiere als PNG
4. Füge in Release Notes ein

### Einen Bug untersuchen

1. Suche nach Schlüsselwörtern aus dem Bug-Report
2. Identifiziere den Commit, der das Problem eingeführt hat
3. Rechtsklick → **Cherry-Pick**, um Fix auf andere Branches anzuwenden
4. Oder **Revert**, um den problematischen Commit rückgängig zu machen

### Branch-Struktur verstehen

1. Wechsle zu **Story-Ansicht**
2. Sieh, wie Feature-Branches zu develop/main in Beziehung stehen
3. Identifiziere Merge-Muster
4. Plane zukünftige Branch-Strategie

## Integration mit History-Ansicht

Der Graph-Dialog ergänzt die Standard-History-Ansicht:

- **History-Ansicht** - Schnelles Durchsuchen, Inline-Graph, integriert im Hauptfenster
- **Graph-Dialog** - Funktionsreich, exportierbar, erweiterte Filterung, eigenes Fenster

Nutze, was zu deiner aktuellen Aufgabe passt:
- Schnelle Prüfungen → History-Ansicht
- Tiefe Analyse → Graph-Dialog
- Teilen/Dokumentation → Graph-Dialog mit Export

## Nächste Schritte

- Erkunde die [History-Ansicht](history.md) für Inline-Commit-Browsing
- Lerne über [Branches](../concepts/branches.md) und Git-Workflows
- Nutze den [Merge-Editor](merge-editor.md), wenn Konflikte auftreten
- Lies über [GitFlow](../best-practices/workflows/gitflow.md), um Branch-Muster zu verstehen

---

Der Graph-Dialog verwandelt deine Git-Historie in ein leistungsstarkes visuelles Werkzeug zum Verstehen, Dokumentieren und Verwalten der Evolution deines Repositories.
