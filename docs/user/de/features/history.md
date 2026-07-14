# Verlaufsansicht

Die **Verlaufsansicht** zeigt den vollständigen Commit-Verlauf deines Repository. Durchsuche vergangene Änderungen, verstehe, wer was getan hat, und navigiere durch die Entwicklung deines Projekts.

## Verlaufsansicht öffnen

Klicke auf den **Historial**-Tab im Hauptbereich, um den Commit-Verlauf anzuzeigen.

## Den Verlauf verstehen

### Commit-Liste

Jede Zeile repräsentiert einen Commit mit:

| Spalte | Beschreibung |
|--------|--------------|
| **Graph** | Visuelle Darstellung der Branch-Historie |
| **Nachricht** | Commit-Zusammenfassung (erste Zeile) |
| **Autor** | Wer den Commit gemacht hat |
| **Datum** | Wann der Commit gemacht wurde |
| **Hash** | Eindeutige Commit-ID (gekürzt) |

### Der Commit-Graph

Der Graph auf der linken Seite visualisiert, wie Commits zusammenhängen:
- **Linien** verbinden Parent- und Child-Commits
- **Verzweigungspunkte** zeigen, wo Branches abzweigten
- **Merge-Punkte** zeigen, wo Branches zusammengeführt wurden
- **Verschiedene Farben** repräsentieren verschiedene Branches

### Git-Graph-Dialog (Vollansicht)

Für eine detailliertere Graph-Visualisierung klicke die **Graph anzeigen**-Schaltfläche in der Toolbar, um den Git-Graph-Dialog zu öffnen.

Der Git-Graph-Dialog ist ein leistungsstarkes Visualisierungswerkzeug mit:

- **Interaktive WebView** - Canvas-basierter Graph mit Zoom
- **Doppelklick** - Commit-Details-Dialog öffnen
- **Rechtsklick-Kontextmenü** - Git-Operationen (Cherry-Pick, Revert, Branch erstellen, etc.)
- **GitFlow-Icons** - Visuelle Indikatoren für Branch-Typen
- **Story View** - Gruppiert verwandte Commits nach Feature-Branches

## Commit-Details anzeigen

Klicke auf einen beliebigen Commit, um seine Details zu sehen:

### Commit-Informationen
- Vollständige Commit-Nachricht
- Autorname und E-Mail
- Genaues Datum und Uhrzeit
- Vollständiger Commit-Hash
- Parent-Commit(s)

### Geänderte Dateien
Liste der in diesem Commit geänderten Dateien:
- Grün (A) - Hinzugefügte Dateien
- Rot (D) - Gelöschte Dateien
- Orange (M) - Geänderte Dateien
- Lila (R) - Umbenannte Dateien

Doppelklicke auf eine Datei oder Rechtsklick -> **Datei anzeigen**, um den Datei-Viewer-Dialog zu öffnen.

## Verlauf filtern

### Nach Branch
Wähle, welchen Branch-Verlauf du anzeigen möchtest:
- Nur aktueller Branch
- Alle Branches
- Bestimmter Branch

### Nach Autor
Filtere, um Commits eines bestimmten Autors anzuzeigen.

### Nach Datumsbereich
Zeige Commits aus einem bestimmten Zeitraum an.

### Nach Suche
Suche Commit-Nachrichten nach Schlüsselwörtern.

## Häufige Aktionen

### Commit-Hash kopieren
Rechtsklick auf einen Commit -> **Hash kopieren**

Nützlich, wenn du einen bestimmten Commit referenzieren musst.

### Commits vergleichen

Vergleiche die Änderungen zwischen zwei beliebigen Commits:

1. **Ersten Commit auswählen** durch Anklicken
2. **Ctrl+Klick zweiter Commit**, um ihn zur Auswahl hinzuzufügen
3. **Rechtsklick** -> **Vergleichen**

## Cherry-Pick

Wende die Änderungen eines bestimmten Commits auf deinen aktuellen Branch an:

1. Finde den gewünschten Commit
2. Rechtsklick -> **Cherry-Pick**
3. Die Änderungen werden auf deinen Branch angewendet

Verwende dies, wenn du einen bestimmten Fix von einem anderen Branch benötigst, ohne alles zu mergen.

## Revert

Mache einen Commit rückgängig, indem du einen neuen Commit erstellst, der seine Änderungen umkehrt:

1. Finde den rückgängig zu machenden Commit
2. Rechtsklick -> **Revert**
3. Operation bestätigen
4. Ein neuer "Revert"-Commit wird erstellt

Dies ist **sicher für geteilte Branches**, weil es Historie hinzufügt statt sie umzuschreiben.

## Checkout

Zeige dein Projekt an, wie es bei einem beliebigen Commit war:

1. Finde den Commit
2. Rechtsklick -> **Checkout**
3. Dateien werden aktualisiert, um diesem Commit zu entsprechen

> **Hinweis:** Dies versetzt dich in den "detached HEAD"-Zustand. Erstelle einen Branch, wenn du Änderungen machen möchtest.

## Tastaturnavigation

| Taste | Aktion |
|-------|--------|
| `↑` / `↓` | Vorherigen/nächsten Commit auswählen |
| `Enter` | Commit-Details anzeigen |
| `C` | Ausgewählten Commit cherry-picken |

## Tipps

### Commit-Nachrichten lesen
Gute Commit-Nachrichten erzählen eine Geschichte. Lies sie, um zu verstehen, warum Änderungen gemacht wurden.

### Dem Graph folgen
Der Graph hilft dir, parallele Arbeit und Merges zu verstehen. Folge den Linien, um zu sehen, wie sich Branches entwickelt haben.

### Das Datum prüfen
Daten helfen, Kontext zu geben - wurde dieser Fix vor oder nach dem Bug-Report gemacht?

## Nächste Schritte

- Erfahre mehr über [Commits](../concepts/commits.md)
- Erkunde [Branches](../concepts/branches.md) und den Commit-Graph
- Verwende [Cherry-Pick](../concepts/merging.md) für selektive Änderungen
