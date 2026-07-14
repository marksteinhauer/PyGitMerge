# Tags

Tags sind benannte Referenzen auf bestimmte Commits, typischerweise verwendet, um Release-Versionen wie `v1.0.0` oder `v2.3.1` zu markieren.

## Der Tags-Bereich

Das **Branch-Panel** enthält einen dedizierten **Tags**-Bereich unter der Branch-Liste. Tags werden mit ihrem Namen und dem Commit, auf den sie zeigen, angezeigt.

### Tag-Typen

| Typ | Beschreibung | Icon |
|-----|--------------|------|
| **Lightweight** | Einfacher Zeiger auf einen Commit | Tag-Icon |
| **Annotated** | Enthält Nachricht, Autor und Datum | Tag-Icon mit Stern |

Annotierte Tags werden für Releases empfohlen, da sie mehr Metadaten enthalten.

## Tags anzeigen

Tags erscheinen im unteren Teil des Branch-Panels:

- **Tag-Name** (z.B. `v1.0.0`)
- **Kurzer SHA** des Commits, auf den er zeigt
- **Annotiert-Indikator** für Tags mit Nachrichten

Tags werden nach Commit-Datum sortiert (neueste zuerst), nicht alphabetisch.

### Tag-Details

Rechtsklick auf einen Tag und wähle **Details anzeigen**, um zu sehen:
- Vollständiger Commit-SHA
- Tag-Nachricht (für annotierte Tags)
- Tagger-Name und Datum
- Zugehörige Commit-Informationen

## Tags erstellen

### Vom Tags-Bereich

1. Rechtsklick im Tags-Bereich
2. **Tag erstellen...** wählen
3. Tag-Namen eingeben
4. Optional eine Nachricht hinzufügen (erstellt annotierten Tag)
5. **Erstellen** klicken

### Tag-Benennungskonventionen

Häufige Muster:
- `v1.0.0` - Semantische Versionierung
- `v1.0.0-beta` - Pre-Release
- `release-2024-01` - Datumsbasierte Releases

## Tag-Operationen

### Tag auschecken

1. Rechtsklick auf den Tag
2. **Checkout** wählen

Dies versetzt dein Repository in den "detached HEAD"-Zustand - du bist auf keinem Branch. Dies ist nützlich für:
- Testen alter Releases
- Erstellen bestimmter Versionen
- Überprüfen historischen Codes

> **Hinweis:** Commits im detached HEAD-Zustand können verloren gehen. Erstelle einen Branch, wenn du Änderungen machen musst.

### Tag löschen

**Nur lokal löschen:**
1. Rechtsklick auf den Tag
2. **Löschen** wählen
3. Löschung bestätigen

**Vom Remote löschen:**
1. Rechtsklick auf den Tag
2. **Vom Remote löschen** wählen
3. Löschung bestätigen

### Branch vom Tag erstellen

1. Rechtsklick auf den Tag
2. **Branch von hier erstellen** wählen
3. Branch-Namen eingeben
4. **Erstellen** klicken

Nützlich für:
- Erstellen von Hotfix-Branches von Releases
- Starten neuer Features von einem bekannten Zustand

## Tags pushen

Tags werden nicht automatisch mit regulären Pushes gepusht. Um Tags zu teilen:

### Einzelnen Tag pushen

1. Rechtsklick auf den Tag
2. **Zum Remote pushen** wählen

### Alle Tags pushen

Verwende das Git Commands Panel:
1. Panel erweitern (unten im Fenster)
2. `git push --tags` ausführen

## Kontextmenü-Aktionen

| Aktion | Beschreibung |
|--------|--------------|
| **Checkout** | Zu diesem Tag wechseln (detached HEAD) |
| **Details anzeigen** | Tag-Informationen zeigen |
| **Branch von hier erstellen** | Neuen Branch bei diesem Tag starten |
| **Kopieren** | Tag-Namen in Zwischenablage kopieren |
| **Löschen** | Tag lokal entfernen |
| **Vom Remote löschen** | Tag vom Remote-Server entfernen |
| **Zum Remote pushen** | Diesen Tag zum Remote pushen |
| **Tag erstellen...** | Neuen Tag erstellen |

## Best Practices

### Annotierte Tags für Releases verwenden

```
Tag: v1.0.0
Nachricht: "Release 1.0.0 - Erstes stabiles Release"
```

Annotierte Tags bewahren, wer den Tag erstellt hat und wann.

### Semantische Versionierung folgen

- `MAJOR.MINOR.PATCH` (z.B. `v2.1.3`)
- MAJOR erhöhen für Breaking Changes
- MINOR erhöhen für neue Features
- PATCH erhöhen für Bugfixes

### Nach dem Mergen zu Main taggen

Release-Tags auf deinem Main-Branch erstellen, nachdem alle Features für das Release gemergt wurden.

### Tags nicht verschieben

Sobald ein Tag gepusht wurde, behandle ihn als unveränderlich. Wenn du ein Release fixen musst, erstelle eine neue Version (z.B. `v1.0.1`).

## Tastaturkürzel

| Kürzel | Aktion |
|--------|--------|
| `Enter` | Ausgewählten Tag auschecken |
| `Delete` | Ausgewählten Tag löschen |

## Detached HEAD-Zustand

Wenn du einen Tag auscheckst, betrittst du den "detached HEAD"-Zustand:

- Du bist auf keinem Branch
- Die Statusleiste zeigt den Tag-Namen oder Commit-SHA
- Hier gemachte Commits sind "verwaist", es sei denn, du erstellst einen Branch

### Zurück zum Normalzustand

Um den detached HEAD zu verlassen:
1. Einen beliebigen Branch auschecken
2. Oder einen neuen Branch von deiner aktuellen Position erstellen

## Nächste Schritte

- Erfahre mehr über [Branches](branches.md) für laufende Arbeit
- Erkunde [Remote-Operationen](remote-operations.md) für das Pushen von Tags
- Lies über [Commits](../concepts/commits.md) und Versionierung
