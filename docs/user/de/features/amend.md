# Letzten Commit ändern (Amend)

**Amend** ermöglicht das Ändern des letzten Commits, anstatt einen neuen zu erstellen. Perfekt zum Beheben von Tippfehlern, Hinzufügen vergessener Dateien oder Verbessern von Commit-Nachrichten.

## Schnellreferenz

Amend ersetzt den letzten Commit vollständig - es ändert den Commit-SHA. Ändere nur Commits, die noch nicht gepusht wurden.

## Wann Amend verwenden

### Commit-Nachricht korrigieren
Du hast einen Tippfehler in der Commit-Nachricht gemacht oder möchtest die Beschreibung verbessern.

### Vergessene Dateien hinzufügen
Du hast committed, aber eine Datei vergessen, die zum selben logischen Änderungsset gehören sollte.

### Änderungen aktualisieren
Du hast zu früh committed und möchtest weitere Änderungen zum selben Commit hinzufügen.

### Kleine Fixes kombinieren
Du hast einen schnellen Fix direkt nach dem Committen gemacht und möchtest beide zu einem Commit kombinieren.

> **Wichtig:** Ändere nur Commits, die nur auf deinem lokalen Rechner existieren. Das Ändern gepushter Commits erfordert Force-Push, was Probleme für Mitarbeiter verursachen kann.

## Wie Amend funktioniert

### Normaler Commit-Ablauf
```
Vorher:  C1 - C2 - C3 (HEAD)

Nachher: C1 - C2 - C3 - C4 (neuer Commit)
```

### Amend-Ablauf
```
Vorher:  C1 - C2 - C3 (HEAD)
         Änderungen gestaged

Nachher: C1 - C2 - C3' (gleiche Position, anderer SHA)
         Änderungen in C3 integriert
```

**Was sich ändert:**
- Commit-SHA (Commits sind unveränderlich, Git erstellt einen neuen)
- Commit-Inhalt (hinzugefügte/geänderte Dateien)
- Commit-Nachricht (wenn du sie änderst)
- Autor-Zeitstempel (auf aktuelle Zeit aktualisiert)

**Was bleibt:**
- Position in der Commit-Historie (immer noch der letzte Commit)
- Ursprünglicher Autorname
- Parent-Commit(s)

## Einen Commit ändern

### Von der Änderungsansicht

1. Mache deine Änderungen (Dateien korrigieren, vergessene Dateien stagen, etc.)
2. Stage die Änderungen, die du hinzufügen möchtest
3. Klicke **Letzten Commit ändern**-Schaltfläche
4. Bestätige die Operation
5. Der Commit-Nachrichten-Editor öffnet sich mit der vorherigen Nachricht
6. Bearbeite die Nachricht falls nötig, oder behalte sie
7. Klicke **Commit**

Der letzte Commit wird durch einen neuen ersetzt, der die kombinierten Änderungen enthält.

## Häufige Workflows

### Tippfehler in Commit-Nachricht beheben

```
1. Letzten Commit ansehen - Tippfehler bemerken: "Add authentification"
2. "Letzten Commit ändern" klicken (keine Dateiänderungen nötig)
3. Amend bestätigen
4. Nachricht bearbeiten: "Add authentication" ✓
5. Commit klicken
6. Nachricht ist korrigiert, dieselben Dateien enthalten
```

### Vergessene Datei hinzufügen

```
1. Gerade "Add login feature" committed
2. Realisiert, dass login_helper.py vergessen wurde
3. Änderungen an login_helper.py machen (falls nötig)
4. login_helper.py stagen
5. "Letzten Commit ändern" klicken
6. Amend bestätigen
7. Commit-Nachricht behalten oder bearbeiten
8. Commit klicken
9. Sowohl login.py als auch login_helper.py sind jetzt im selben Commit
```

## Sicherheit und Warnungen

### Nur ungepushte Commits

**Sicher:** Lokale Commits ändern, die nur auf deinem Rechner existieren
```
Lokal:   C1 - C2 - C3 (dies ändern ✓)
Remote:  C1 - C2
```

**Gefährlich:** Commits ändern, die bereits gepusht wurden
```
Lokal:   C1 - C2 - C3 (dies ändern ✗)
Remote:  C1 - C2 - C3 (bereits gepusht!)
```

### Gepushte-Commit-Warnung

PyGitMerge warnt dich, wenn du dabei bist, einen bereits gepushten Commit zu ändern:

```
⚠️ Warnung: Gepushten Commit ändern!

Der Commit, den du ändern möchtest, existiert auf dem Remote.
Das Ändern erfordert Force-Push und kann Probleme für
Mitarbeiter verursachen.

Bist du sicher, dass du fortfahren möchtest?

[Abbrechen]  [Trotzdem ändern]
```

## Amend vs. andere Operationen

### Amend vs. neuer Commit

| Aspekt | Amend | Neuer Commit |
|--------|-------|--------------|
| Historie | Ersetzt letzten Commit | Fügt neuen Commit hinzu |
| Commit-Anzahl | Bleibt gleich | Erhöht sich um 1 |
| SHA des letzten Commits | Ändert sich | Neuer SHA hinzugefügt |
| Sicher für gepushte Commits | Nein | Ja |
| Verwenden wenn | Kleiner Fix am letzten Commit | Separate logische Änderung |

### Amend vs. Reset + Commit

| Aspekt | Amend | Reset Soft + Commit |
|--------|-------|---------------------|
| Schritte | Eine Operation | Zwei Operationen |
| Komfort | Einfach, eingebaut | Mehr manuell |
| Ergebnis | Gleich | Gleich |
| Nachricht | Automatisch mit vorheriger gefüllt | Von vorne anfangen |

## Best Practices

### Vor dem Push ändern

Mache das Ändern zur Gewohnheit:
1. Commit machen
2. Änderungen testen/überprüfen
3. Probleme beheben
4. Vor dem Pushen ändern

Dies hält deine öffentliche Historie sauber.

### Mehrmals ändern

Zögere nicht, mehrmals zu ändern, während du einen Commit perfektionierst:
```
Commit → Test → Fix → Amend → Test → Fix → Amend → Push ✓
```

Jedes Amend ersetzt den vorherigen Versuch, bis du zufrieden bist.

### Beschreibende Commit-Nachrichten

Beim Ändern um vergessene Dateien hinzuzufügen, aktualisiere die Nachricht, um die vollständige Änderung widerzuspiegeln:
- Vorher: "Add user model"
- Nachher: "Add user model and validation tests"

## Nächste Schritte

- Erfahre mehr über [Reset](reset.md) für das Ändern mehrerer Commits
- Verstehe [Stash](stash.md) zum Speichern von Arbeit vor dem Ändern
- Erkunde [Commit-Best-Practices](../best-practices/commit-messages.md)
- Lies über [Interactive Rebase](../concepts/rebasing.md) für fortgeschrittene Historieanpassung
