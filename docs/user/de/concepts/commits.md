# Commits

Ein **Commit** ist ein Snapshot deines Projekts zu einem bestimmten Zeitpunkt. Es ist wie ein Speicherpunkt - du kannst später jederzeit dorthin zurückkehren.

## Woraus besteht ein Commit?

### Die Änderungen
Die tatsächlichen Modifikationen an Dateien - hinzugefügte, entfernte oder geänderte Zeilen.

### Eine Nachricht
Eine Beschreibung, die erklärt, was geändert wurde und warum. Gute Nachrichten machen die Historie nützlich.

### Metadaten
- **Autor**: Wer den Commit gemacht hat
- **Datum/Uhrzeit**: Wann er gemacht wurde
- **Eindeutige ID**: Ein Hash wie `a1b2c3d`, der diesen Commit identifiziert

### Parent-Commit
Jeder Commit (außer dem ersten) verweist auf seinen Parent und bildet so eine Kette der Historie.

## Einen Commit in PyGitMerge erstellen

### Schritt 1: Änderungen vornehmen
Bearbeite Dateien in deinem Projekt mit einem beliebigen Editor.

### Schritt 2: Änderungen überprüfen
Im Tab Änderungen siehst du:
- **Unstaged Changes**: Modifizierte Dateien, die noch nicht für den Commit markiert sind
- **Staged Changes**: Dateien, die bereit für den Commit sind

Klicke auf eine Datei, um genau zu sehen, was sich geändert hat (der "Diff").

### Schritt 3: Dateien stagen
Aktiviere das Kontrollkästchen neben jeder Datei, die du einschließen möchtest. Du musst nicht alles auf einmal committen - du kannst nur die Dateien stagen, die zu einer logischen Änderung gehören.

### Schritt 4: Commit-Nachricht schreiben
Beschreibe deine Änderungen im Textfeld:

**Gute Nachrichten:**
- "Fix Login-Button reagiert nicht auf Mobilgeräten"
- "Add Benutzerprofil-Seite mit Avatar-Unterstützung"
- "Update Abhängigkeiten wegen Sicherheitslücke"

**Schlechte Nachrichten:**
- "Dinge gefixt"
- "WIP"
- "asdfasdf"

### Schritt 5: Committen
Klicke auf die **Commit**-Schaltfläche. Deine Änderungen sind jetzt in der Git-Historie gespeichert.

## Commit-Historie anzeigen

Der **Historial-Tab** zeigt alle Commits in deinem Repository:
- Neueste Commits oben
- Klicke auf einen Commit, um seine Details zu sehen
- Sieh, welche Dateien geändert wurden und die genauen Modifikationen

## Mit Commits arbeiten

### Einen vergangenen Commit anzeigen
Klicke auf einen beliebigen Commit im Historial-Tab, um zu sehen:
- Die Commit-Nachricht
- Dateien, die geändert wurden
- Die tatsächlichen Änderungen (Diff)

### Den letzten Commit rückgängig machen
Wenn du versehentlich committed hast:
1. Rechtsklick auf den Commit im Historial -> **Revert**
2. Deine Änderungen kehren in den Staging-Bereich zurück
3. Modifizieren und erneut committen, oder komplett unstagen

### Cherry-Picking
Um einen bestimmten Commit auf deinen aktuellen Branch anzuwenden:
1. Finde den Commit im Historial
2. Rechtsklick -> **Cherry-pick**
3. Die Änderungen aus diesem Commit werden angewendet

## Best Practices

### Häufig committen
Kleine, häufige Commits sind besser als große, seltene. Sie sind leichter zu verstehen und sicherer rückgängig zu machen.

### Eine logische Änderung pro Commit
Jeder Commit sollte einen vollständigen Gedanken repräsentieren:
- "Add Login-Feature" (gut - ein Feature)
- "Add Login, fix Tippfehler, update Readme" (nicht ideal - drei unzusammenhängende Änderungen)

### Aussagekräftige Nachrichten schreiben
Dein zukünftiges Ich wird es dir danken. Beinhalte:
- **Was** sich geändert hat (kurz)
- **Warum** es sich geändert hat (wenn nicht offensichtlich)

### Vor dem Commit überprüfen
Überprüfe immer die gestageten Änderungen vor dem Committen. Stelle sicher, dass du keine unbeabsichtigten Dateien einschließt.

## Nächste Schritte

- Erfahre mehr über [Branches](branches.md) für parallele Entwicklung
- Verstehe, wie du Commits zu einem Remote-Repository [pushst](remotes.md)
- Erkunde [Merging](merging.md), um Branches zu kombinieren
