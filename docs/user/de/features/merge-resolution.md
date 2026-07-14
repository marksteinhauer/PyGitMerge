# Merge Resolution

Das **Merge Resolution** Fenster ist PyGitMerges zentrale Anlaufstelle für die Handhabung von Merge-Konflikten. Es gibt dir einen Überblick über alle konfliktbehafteten Dateien und lässt dich diese eine nach der anderen auflösen.

## Das Merge Resolution Fenster öffnen

Das Fenster öffnet sich automatisch, wenn ein Merge zu Konflikten führt. Du kannst es auch aus dem Menü öffnen, wenn ein unvollendeter Merge erkannt wird.

## Layout

Das Fenster ist in zwei Hauptbereiche aufgeteilt:

### Linkes Panel: Konfliktliste

Eine Tabelle, die alle konfliktbehafteten Dateien mit den folgenden Informationen anzeigt:

| Spalte | Beschreibung |
|--------|-------------|
| **Datei** | Pfad der konfliktbehafteten Datei |
| **Typ** | Art des Konflikts (Inhalt, Löschen/Ändern, etc.) |
| **Status** | Ob der Konflikt aufgelöst oder noch offen ist |

Aufgelöste Dateien werden mit grünem Hintergrund angezeigt, offene Dateien mit gelbem.

### Rechtes Panel: Diff-Vorschau

Wenn du eine Datei in der Konfliktliste auswählst, zeigt das rechte Panel eine **unified diff** Vorschau — eine farbcodierte Ansicht der Änderungen:

- **Grüne Zeilen** (`+`) — Hinzugefügter Inhalt
- **Rote Zeilen** (`-`) — Gelöschter Inhalt
- **Blaue Header** (`@@`) — Abschnittsmarkierungen, die anzeigen, wo Änderungen auftreten

Diese Vorschau hilft dir, den Konflikt zu verstehen, bevor du den vollständigen Editor öffnest.

## Konflikte auflösen

### Schnellvorschau (Einfacher Klick)

Klicke auf eine Datei in der Konfliktliste, um deren unified diff auf der rechten Seite zu sehen. Dies ermöglicht es dir, schnell durch Konflikte zu scannen.

### Merge Editor öffnen

Es gibt drei Möglichkeiten, den vollständigen [3-Wege Merge Editor](merge-editor.md) für einen Konflikt zu öffnen:

1. **Doppelklicke** auf eine Datei in der Konfliktliste
2. Klicke auf die Schaltfläche **Anzeigen / Auflösen – Merge-Editor öffnen** unter der Konfliktliste
3. Klicke auf die Schaltfläche **Merge-Editor öffnen** oben rechts in der Diff-Vorschau

Im Merge Editor kannst du:

- Beide Versionen nebeneinander sehen
- Änderungen von einer oder der anderen Seite akzeptieren
- Das Ergebnis manuell bearbeiten
- Die Basisversion zur Kontextualisierung verwenden

Nach dem Speichern im Merge Editor wird der Konflikt automatisch als aufgelöst markiert und bereitgestellt.

## Symbolleiste

| Element | Beschreibung |
|---------|-------------|
| **Aktualisieren** | Konfliktliste neu laden (z. B. nach externem Auflösen eines Konflikts) |
| **Statusleiste** | Zeigt Fortschritt an: "3 von 7 Konflikten aufgelöst (4 verbleibend)" |
| **?** | Diese Hilfeseite öffnen |

Die Statusleiste wird grün, wenn alle Konflikte aufgelöst sind.

## Untere Schaltflächen

### Merge abbrechen

Bricht den gesamten Merge ab und setzt dein Arbeitsverzeichnis in den Zustand vor dem Merge zurück. **Alle Konfliktauflösungen gehen verloren.**

Verwende dies, wenn du feststellst, dass der Merge verfrüht war oder die falschen Branches gemergt wurden.

### Merge abschließen

Verfügbar nur, wenn **alle Konflikte aufgelöst sind**. Erstellt den Merge-Commit und beendet den Merge.

Bevor du den Merge abschließt, fragt PyGitMerge nach einer Bestätigung und zeigt, welche Branches gemergt werden.

## Typischer Arbeitsablauf

1. **Scannen** — Überprüfe die Konfliktliste, um zu sehen, welche Dateien betroffen sind
2. **Vorschau** — Klicke auf Dateien, um die Diff-Vorschau auf der rechten Seite zu sehen
3. **Auflösen** — Doppelklicke auf jede Datei, um den Merge Editor zu öffnen und sie aufzulösen
4. **Überprüfen** — Überprüfe, ob die Statusleiste anzeigt, dass alle Konflikte aufgelöst sind
5. **Abschließen** — Klicke auf **Merge abschließen**, um den Merge-Commit zu erstellen

## Tipps

### Beginne mit einfachen Konflikten
Löse zuerst einfache Konflikte (einzeilige Änderungen, nur Whitespace) auf, um Schwung zu gewinnen.

### Nutze die Vorschau
Die Diff-Vorschau hilft dir bei der Priorisierung — bearbeite die kleinsten Änderungen zuerst, um die Liste schnell zu reduzieren.

### Keine Panik bei vielen Konflikten
Eine große Anzahl von Konflikten umfasst oft viele triviale Konflikte. Die Konfliktliste hilft dir, diese systematisch durchzuarbeiten.

### Sicher schließen
Wenn du das Fenster schließt, während noch Konflikte vorhanden sind, fragt PyGitMerge nach einer Bestätigung. Der Merge bleibt in Bearbeitung — du kannst das Auflösungsfenster später wieder öffnen, um fortzufahren.

## Verwandte Themen

- [Merge Editor](merge-editor.md) — Der 3-Wege Editor für die Auflösung einzelner Konflikte
- [Konflikte](../concepts/conflicts.md) — Warum Konflikte auftreten und wie man sie vermeidet
- [Merging](../concepts/merging.md) — Allgemeine Informationen zum Merging in Git
