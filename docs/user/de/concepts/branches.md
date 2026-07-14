# Branches

Ein **Branch** ist eine unabhängige Entwicklungslinie. Branches ermöglichen es dir, an verschiedenen Features oder Fixes zu arbeiten, ohne die Haupt-Codebasis zu beeinflussen.

## Warum Branches verwenden?

### Isolation
Arbeite an einem neuen Feature, ohne funktionierenden Code zu beeinträchtigen. Wenn etwas schiefgeht, ist dein Haupt-Branch nicht betroffen.

### Parallele Entwicklung
Mehrere Personen können gleichzeitig an verschiedenen Features arbeiten, jeder auf seinem eigenen Branch.

### Experimentieren
Probiere Ideen auf einem Branch aus. Wenn sie nicht funktionieren, lösche den Branch. Wenn sie funktionieren, merge sie ein.

## Branches verstehen

### Der Haupt-Branch
Jedes Repository hat einen Haupt-Branch (oft `main` oder `master` genannt). Dieser enthält typischerweise stabilen, funktionierenden Code.

### Feature-Branches
Werden vom Haupt-Branch erstellt, um an etwas Spezifischem zu arbeiten:
- `feature/user-login`
- `bugfix/button-alignment`
- `experiment/new-algorithm`

### Der Branch-Pointer
Ein Branch ist nur ein Zeiger auf einen Commit. Wenn du einen neuen Commit auf einem Branch machst, bewegt sich der Zeiger vorwärts.

## Mit Branches in PyGitMerge arbeiten

### Branches anzeigen
Die linke Seitenleiste zeigt alle Branches:
- **Lokale Branches**: Auf deinem Computer
- **Remote-Branches**: Auf dem Server (wie GitHub)

Der aktuelle Branch ist hervorgehoben.

### Einen neuen Branch erstellen

1. Klicke auf die **+ Neuer Branch**-Schaltfläche in der Seitenleiste, oder
2. Rechtsklick auf den Branch, von dem du abzweigen möchtest
3. Wähle **Branch erstellen**
4. Gib einen beschreibenden Namen ein
5. Klicke auf Erstellen

Du wechselst automatisch zum neuen Branch.

### Branches wechseln

1. Doppelklick auf den Branch in der Seitenleiste, oder
2. Rechtsklick -> **Checkout**

Deine Dateien werden aktualisiert, um dem ausgewählten Branch zu entsprechen.

> **Hinweis:** Möglicherweise musst du Änderungen committen oder stashen, bevor du wechselst. PyGitMerge warnt dich, wenn es uncommittete Änderungen gibt.

### Einen Branch umbenennen

1. Rechtsklick auf den Branch
2. Wähle **Umbenennen**
3. Gib den neuen Namen ein
4. Drücke Enter

### Einen Branch löschen

1. Rechtsklick auf den Branch
2. Wähle **Löschen**
3. Bestätige die Löschung

> **Warnung:** Du kannst den Branch, auf dem du dich befindest, nicht löschen. Wechsle zuerst zu einem anderen Branch.

## Häufige Workflows

### Feature-Branch-Workflow

1. Erstelle einen Branch von `main` für dein Feature
2. Mache Commits auf deinem Feature-Branch
3. Wenn fertig, merge das Feature zurück in `main`
4. Lösche den Feature-Branch

### Bugfix-Workflow

1. Erstelle einen Branch von `main` namens `bugfix/beschreibung`
2. Behebe den Bug und committe
3. Merge zurück in `main`
4. Lösche den Bugfix-Branch

## Branch-Best-Practices

### Branch-Namen beschreibend halten
Verwende Präfixe wie `feature/`, `bugfix/`, `experiment/`, um Branches zu kategorisieren.

### Branches kurzlebig halten
Lang laufende Branches divergieren vom Haupt-Branch und werden schwerer zu mergen. Beende und merge schnell.

### Gemergte Branches löschen
Nach dem Mergen lösche den Branch, um Ordnung zu halten. Die Commits bleiben im Haupt-Branch erhalten.

### Regelmäßig main in deinen Branch holen
Wenn du länger an einem Feature arbeitest, merge periodisch `main` in deinen Branch, um aktuell zu bleiben und Konflikte früh zu erkennen.

## Umgang mit uncommitteten Änderungen

Beim Wechseln von Branches muss Git dein Arbeitsverzeichnis sauber haben. Du hast Optionen:

1. **Committe** deine Änderungen (wenn sie fertig sind)
2. **Stashe** deine Änderungen (vorübergehend speichern)
3. **Verwirf** deine Änderungen (verlieren - sei vorsichtig!)

PyGitMerge fordert dich zur Auswahl auf.

## Nächste Schritte

- Erfahre mehr über [Merging](merging.md) von Branches
- Behandle [Konflikte](conflicts.md) beim Mergen
- Verwende [Stash](../features/stash.md), um Arbeit vorübergehend zu speichern
