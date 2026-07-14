# Commit auschecken (Detached HEAD)

**Commit auschecken** ermöglicht das Anzeigen deines Repository zu jedem Zeitpunkt in der Historie. Deine Dateien werden aktualisiert, um einem alten Commit zu entsprechen, sodass du vergangene Zustände erkunden, testen oder Branches davon erstellen kannst.

## Schnellreferenz

Wenn du einen Commit auscheckst (statt eines Branches), betrittst du den **detached HEAD**-Zustand - einen speziellen Modus zum Anzeigen der Historie.

## Wann Commit auschecken verwenden

### Alten Code erkunden
Du möchtest sehen, wie ein Feature in einer früheren Version funktioniert hat, oder Code vor einem großen Refactoring überprüfen.

### Vergangenen Zustand testen
Überprüfen, ob ein Bug in einer älteren Version existierte, oder testen, ob ein Feature vor kürzlichen Änderungen funktionierte.

### Branch aus der Vergangenheit erstellen
Einen neuen Branch von einem bestimmten Punkt in der Historie starten, vielleicht um einen Bugfix für ein älteres Release zu erstellen.

### Probleme untersuchen
Finden, wann ein Bug eingeführt wurde, indem du Commits auscheckst und an jedem Punkt testest (Bisecting).

## Detached HEAD verstehen

### Normaler Zustand (auf einem Branch)
```
main ──> C1 ── C2 ── C3
                      ↑
                    HEAD zeigt auf Branch
```

Wenn du auf einem Branch bist, zeigt HEAD auf den Branch, und Commits bewegen den Branch vorwärts.

### Detached HEAD-Zustand
```
main ──> C1 ── C2 ── C3
         ↑
       HEAD zeigt direkt auf Commit
```

Wenn du einen bestimmten Commit auscheckst, zeigt HEAD direkt auf diesen Commit statt auf einen Branch.

### Was das bedeutet

**Du kannst:**
- Dateien ansehen, wie sie bei diesem Commit waren
- Den alten Code ausführen und testen
- Neue Branches von diesem Punkt erstellen
- Sicher herumschauen, ohne Branches zu beeinflussen

**Aber:**
- Wenn du Commits machst, gehören sie zu keinem Branch
- Diese Commits können verloren gehen, wenn du keinen Branch erstellst
- Du bist auf keinem Branch - du bist an einem bestimmten Zeitpunkt

## Einen Commit auschecken

### Von der Verlaufsansicht

1. Öffne den **Historial**-Tab
2. Finde den Commit, den du ansehen möchtest
3. Rechtsklick auf den Commit
4. **Commit auschecken** wählen
5. Bestätigen, wenn du uncommittete Änderungen hast

Deine Dateien entsprechen jetzt dem Zustand dieses Commits.

### Visueller Indikator

Im detached HEAD:
- Das Branch-Panel zeigt **"HEAD detached at [commit-hash]"**
- Die Statusleiste zeigt den detached-Zustand
- Der aktuelle Branch-Indikator zeigt den Commit-Hash statt eines Branch-Namens

## Im Detached HEAD arbeiten

### Sichere Aktivitäten

**Ansehen und Testen**
- Quelldateien lesen
- Die Anwendung ausführen
- Tests ausführen
- Prüfen, ob ein Feature existiert
- Verifizieren, ob ein Bug vorhanden ist

Diese sind völlig sicher - du schaust nur herum.

### Änderungen machen

**Wenn du Änderungen machen möchtest:**

1. **Zuerst einen Branch erstellen** vor dem Committen:
   ```
   Rechtsklick auf aktuellen Commit → Branch erstellen
   ```

2. **Oder** Änderungen und Commits machen, dann einen Branch erstellen, bevor du wegwechselst:
   ```
   Nach dem Committen Branch erstellen: Git → Branch erstellen
   ```

**Warum?** Commits im detached HEAD sind auf keinem Branch. Wenn du wegwechselst, ohne einen Branch zu erstellen, werden diese Commits unerreichbar und nach ~30 Tagen gelöscht.

## Zu einem Branch zurückkehren

### Einen beliebigen Branch auschecken

1. Öffne das **Branches**-Panel
2. Doppelklicke auf einen beliebigen Branch (normalerweise `main`)
3. Deine Dateien werden auf den neuesten Commit dieses Branches aktualisiert
4. Du bist nicht mehr im detached HEAD

### Wenn du Commits gemacht hast

Wenn du Commits im detached HEAD gemacht hast:

**Option 1: Branch erstellen**
```
1. Vor dem Verlassen des detached HEAD
2. Git → Branch erstellen oder Rechtsklick im Branch-Panel
3. Branch benennen (z.B. "experiment-ergebnisse")
4. Der Branch wird an deiner aktuellen Position erstellt
5. Deine Commits sind jetzt auf diesem Branch gespeichert
```

**Option 2: In bestehenden Branch mergen**
```
1. Commit-Hash notieren (in Statusleiste angezeigt)
2. Ziel-Branch auschecken (z.B. main)
3. Git → Cherry-Pick → Commit-Hash eingeben
4. Die Änderungen werden auf deinen Branch angewendet
```

**Option 3: Commits verwerfen**
```
1. Einfach einen beliebigen Branch auschecken
2. Git warnt: "Du verlässt detached HEAD mit uncommitteter Arbeit"
3. Bestätigen zum Verwerfen
4. Die Commits werden aufgegeben (aber via Reflog ~30 Tage wiederherstellbar)
```

## Best Practices

### Nur zum Ansehen verwenden

Detached HEAD ist perfekt für schreibgeschütztes Erkunden. Für Änderungen zuerst einen Branch erstellen.

### Branch erstellen, wenn du Änderungen machst

Wenn du realisierst, dass du im detached HEAD gemachte Arbeit behalten möchtest:
1. Sofort einen Branch erstellen
2. Verlasse dich nicht darauf, dich zu erinnern, ihn später zu erstellen

### Commit-Hashes notieren

Beim Untersuchen von Problemen notiere die Commit-Hashes, die du auscheckst. Dies hilft, deinen Untersuchungsprozess zu dokumentieren.

### Zu Branch zurückkehren, wenn fertig

Lass dein Repository nicht im detached HEAD-Zustand. Checke immer einen Branch aus, bevor du PyGitMerge schließt.

## Nächste Schritte

- Erfahre mehr über [Reset](reset.md) zum Verschieben von Branch-Zeigern
- Verstehe [Branches](branches.md) zum Erstellen und Verwalten von Branches
- Erkunde die [Verlaufsansicht](history.md) zum Navigieren von Commits
- Lies über [Cherry-Pick](history.md#cherry-pick) zum Anwenden bestimmter Commits
