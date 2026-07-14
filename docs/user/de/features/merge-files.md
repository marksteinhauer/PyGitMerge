# Dateien zusammenführen

Die Funktion **Dateien zusammenführen** ermöglicht es dir, beliebige zwei Dateien zusammenzuführen, unabhängig davon, ob sie in deinem Git-Repository sind oder nicht. Perfekt zum Kombinieren von Konfigurationsdateien, Zusammenführen von Backups oder Konsolidieren von Änderungen aus verschiedenen Quellen.

## Wann Dateien zusammenführen verwenden

Nutze diese Funktion, wenn du:
- **Zwei Config-Dateien** aus verschiedenen Projekten zusammenführen möchtest
- **Ein Backup** mit deiner aktuellen Version kombinieren möchtest
- **Änderungen konsolidieren** möchtest aus mehreren Quellen
- **Konflikte lösen** möchtest außerhalb von Git-Operationen
- **Dateien zusammenführen** möchtest, die nicht von Git verfolgt werden (wie generierte Dateien oder Downloads)

**Hinweis:** Für Git-Merge-Konflikte öffnet sich der [Merge-Editor](merge-editor.md) automatisch. Diese Funktion ist für manuelles Zusammenführen von Dateien.

## Den Dateien-Zusammenführen-Dialog öffnen

Es gibt drei Wege, Dateien zusammenzuführen:

### Über das Tools-Menü
1. Gehe zu **Tools → Dateien zusammenführen...** (oder drücke `Ctrl+Shift+M`)
2. Wähle deine Dateien im Dialog
3. Klicke **Merge starten**

### Vom Dateibaum (einzelne Datei)
1. Rechtsklicke auf eine beliebige Datei im Dateibaum
2. Wähle **Mit anderer Datei zusammenführen...**
3. Wähle die zweite Datei zum Zusammenführen
4. Klicke **Merge starten**

### Vom Dateibaum (zwei Dateien)
1. Wähle zwei Dateien mit `Ctrl+Klick`
2. Rechtsklicke auf die Auswahl
3. Wähle **Ausgewählte Dateien zusammenführen...**
4. Klicke **Merge starten** (Dateien sind vorausgefüllt)

## Der Dateien-Zusammenführen-Dialog

### Dateien auswählen

**Linke Datei** und **Rechte Datei**:
- Klicke auf das Ordner-Icon, um nach Dateien zu suchen
- Oder tippe/füge Dateipfade direkt ein
- Dateien können überall auf deinem System liegen (nicht nur im Repository)

**Tauschen-Button**:
- Klicke, um linke und rechte Dateien zu tauschen
- Nützlich, wenn du sie in der falschen Reihenfolge ausgewählt hast

### Merge-Strategie

Wähle, wie PyGitMerge die Dateien zusammenführen soll:

#### 2-Wege-Merge (Standard)
Führt die zwei Dateien direkt zusammen ohne gemeinsame Basis.

**Nutze wenn:**
- Du keine gemeinsame Vorfahren-Datei hast
- Du unabhängige Dateien zusammenführst
- Die meisten Config-Datei-Merges

#### 3-Wege-Merge (mit Basis-Datei)
Verwendet eine gemeinsame Vorfahren-Datei für bessere Konflikterkennung.

**Nutze wenn:**
- Du die Original-Datei hast, von der beide Versionen abstammen
- Du genauere Konflikterkennung möchtest
- Du verschiedene Versionen derselben Datei zusammenführst

**Basis-Datei**: Bei 3-Wege kannst du die gemeinsame Vorfahren-Datei wählen. Das hilft PyGitMerge zu verstehen, welche Änderungen von welcher Seite kamen.

## Der Merge-Prozess

Nach dem Klick auf **Merge starten** öffnet sich der [Merge-Editor](merge-editor.md) mit deinen geladenen Dateien:

### Das Drei-Panel-Layout

**Linkes Panel**: Deine linke Datei (eingehende Version)
**Mittleres Panel**: Das Merge-Ergebnis, das du erstellst
**Rechtes Panel**: Deine rechte Datei (aktuelle Version)

### Unterschiede auflösen

Nutze die Werkzeuge des Merge-Editors, um die Dateien zu kombinieren:

| Steuerung | Aktion |
|---------|--------|
| **Links übernehmen** (`Alt+Links`) | Die linke Version für diese Änderung verwenden |
| **Rechts übernehmen** (`Alt+Rechts`) | Die rechte Version für diese Änderung verwenden |
| **Beide übernehmen** (`Alt+B`) | Beide Versionen einschließen |
| **Manuell bearbeiten** | Direkt tippen für benutzerdefinierte Lösung |

Siehe [Merge-Editor](merge-editor.md) für vollständige Details zur Verwendung der Merge-Oberfläche.

## Dein Merge-Ergebnis speichern

Nach dem Merge klicke auf **Ergebnis speichern...** in der Toolbar. Der **Merge-Ergebnis speichern**-Dialog erscheint mit Optionen:

### Speicherziele

Wähle, wo du dein Merge-Ergebnis speichern möchtest:

#### Linke Datei überschreiben
Ersetzt die linke Datei mit deinem Merge-Ergebnis.

**Nutze wenn:**
- Die linke Datei die finale Version werden soll
- Du die eingehende Datei aktualisieren möchtest

**Backup**: Erstellt automatisch ein Backup vor dem Überschreiben (standardmäßig aktiviert)

#### Rechte Datei überschreiben
Ersetzt die rechte Datei mit deinem Merge-Ergebnis.

**Nutze wenn:**
- Die rechte Datei die finale Version werden soll
- Du deine aktuelle Datei aktualisieren möchtest

**Backup**: Erstellt automatisch ein Backup vor dem Überschreiben (standardmäßig aktiviert)

#### In neue Datei speichern (Standard)
Speichert das Merge-Ergebnis in eine neue Datei, lässt Originale unberührt.

**Nutze wenn:**
- Du beide Originaldateien behalten möchtest
- Du mit dem Merge experimentierst
- Du vor dem Ersetzen überprüfen möchtest

Klicke auf das Ordner-Icon, um zu wählen, wo die neue Datei gespeichert werden soll.

#### In Zwischenablage kopieren
Kopiert das Merge-Ergebnis in deine Zwischenablage, ohne eine Datei zu speichern.

**Nutze wenn:**
- Du das Ergebnis woanders einfügen möchtest
- Du das Ergebnis weiter verarbeiten musst
- Du Snippets zum Vergleich zusammenführst

### Backup-Option

Beim Überschreiben von Dateien ist die Checkbox **Backup vor Überschreiben erstellen** aktiviert (standardmäßig angehakt).

**Backup-Format**: `dateiname.ext.backup-JJJJMMTT-HHMMSS`

**Beispiel**: Überschreiben von `config.json` am 3. Februar um 14:30:52 erstellt:
```
config.json.backup-20260203-143052
```

Das Backup enthält den kompletten Originalinhalt der Datei vor dem Merge.

### Vorschau

Die Vorschau zeigt die ersten 20 Zeilen deines Merge-Ergebnisses, damit du vor dem Speichern überprüfen kannst.

**Statistiken** zeigen:
- Zeilen gesamt
- Zeichen gesamt
- Hilft dir zu prüfen, ob der Merge korrekt aussieht

## Häufige Workflows

### Konfigurationsdateien zusammenführen

**Szenario**: Du hast `config.json` von Produktion und `config.local.json` von Entwicklung. Du möchtest sie in eine neue `config.merged.json` zusammenführen.

1. **Tools → Dateien zusammenführen...** (`Ctrl+Shift+M`)
2. Wähle `config.json` (links) und `config.local.json` (rechts)
3. Behalte **2-Wege-Merge** ausgewählt (keine Basis-Datei nötig)
4. Klicke **Merge starten**
5. Im Merge-Editor:
   - Nutze **Links übernehmen** für Produktionseinstellungen
   - Nutze **Rechts übernehmen** für Entwicklungseinstellungen
   - Bearbeite manuell bei Konflikten
6. Klicke **Ergebnis speichern...**
7. Wähle **In neue Datei speichern**
8. Gib `config.merged.json` ein
9. Klicke **Speichern**

**Ergebnis**: `config.merged.json` enthält das Beste aus beiden Dateien.

### Datei vom Backup aktualisieren

**Szenario**: Du hast Änderungen an `script.py` gemacht, möchtest aber einige Teile aus deinem Backup `script.py.backup` einbinden.

1. Rechtsklicke auf `script.py` im Dateibaum
2. Wähle **Mit anderer Datei zusammenführen...**
3. Navigiere zu `script.py.backup`
4. Klicke **Merge starten**
5. Im Merge-Editor:
   - Nutze **Rechts übernehmen** für deine aktuellen Änderungen
   - Nutze **Links übernehmen** für Backup-Abschnitte, die du wiederherstellen möchtest
6. Klicke **Ergebnis speichern...**
7. Wähle **Rechte Datei überschreiben** (aktualisiert `script.py`)
8. Stelle sicher, dass **Backup erstellen** aktiviert ist
9. Klicke **Speichern**

**Ergebnis**: `script.py` ist mit ausgewähltem Backup-Inhalt aktualisiert. Die vorherige Version ist als `script.py.backup-[zeitstempel]` gespeichert.

### Zwei Versionen kombinieren

**Szenario**: Zwei Teammitglieder haben `README.md` separat bearbeitet. Du hast beide Versionen und musst sie kombinieren.

1. Wähle beide Dateien im Dateibaum (`Ctrl+Klick`)
2. Rechtsklick → **Ausgewählte Dateien zusammenführen...**
3. Wenn du die originale `README.md` hast, wähle **3-Wege-Merge** und wähle sie als Basis-Datei
4. Klicke **Merge starten**
5. Im Merge-Editor:
   - Überprüfe jede Änderung
   - Nutze **Beide übernehmen**, wo beide einzigartigen Inhalt hinzugefügt haben
   - Löse überlappende Änderungen manuell
6. Klicke **Ergebnis speichern...**
7. Wähle **In neue Datei speichern**
8. Nenne sie `README-merged.md`
9. Überprüfe und benenne um zu `README.md`, wenn zufrieden

**Ergebnis**: Eine kombinierte README mit Beiträgen aus beiden Versionen.

### Schneller Zwischenablage-Merge

**Szenario**: Du hast Inhalt in einer Datei und etwas Text in deiner Zwischenablage, das du zusammenführen möchtest, ohne eine Datei zu erstellen.

1. **Tools → Dateien zusammenführen...**
2. Wähle deine Datei als linke Datei
3. Für die rechte Datei, füge den Zwischenablage-Inhalt in eine temporäre Datei ein und wähle diese
4. Klicke **Merge starten**
5. Kombiniere wie nötig im Merge-Editor
6. Klicke **Ergebnis speichern...**
7. Wähle **In Zwischenablage kopieren**
8. Klicke **Speichern**

**Ergebnis**: Das Merge-Ergebnis ist in deiner Zwischenablage, bereit zum Einfügen überall.

## Tastenkürzel

| Kürzel | Aktion |
|----------|--------|
| `Ctrl+Shift+M` | Dateien-Zusammenführen-Dialog öffnen |
| `Alt+Links` | Linke Änderung im Editor übernehmen |
| `Alt+Rechts` | Rechte Änderung im Editor übernehmen |
| `Alt+B` | Beide Änderungen übernehmen |
| `Ctrl+[` | Vorherige Änderung |
| `Ctrl+]` | Nächste Änderung |

Siehe [Merge-Editor](merge-editor.md) für vollständige Tastenkürzel während des Mergens.

## Tipps und Best Practices

### Beim Überschreiben immer Backups verwenden
Die Backup-Option ist aus gutem Grund standardmäßig aktiviert. Wenn etwas schiefgeht, kannst du von `dateiname.backup-[zeitstempel]` wiederherstellen.

### 3-Wege-Merge verwenden wenn möglich
Wenn du die gemeinsame Vorfahren-Datei hast, nutze 3-Wege-Merge. Es bietet bessere Konflikterkennung und macht das Zusammenführen einfacher.

### Vorschau vor dem Speichern prüfen
Überprüfe immer die Vorschau vor dem Klicken auf Speichern. Stelle sicher, dass Zeilenzahl und Inhalt vernünftig aussehen.

### Zuerst in neue Datei speichern
Wenn unsicher, speichere zuerst in eine neue Datei. Überprüfe sie, dann ersetze manuell das Original wenn zufrieden.

### Beschreibende Dateinamen verwenden
Beim Erstellen neuer Dateien nutze klare Namen wie `config-merged.json` oder `script-combined.py`, damit du weißt, was sie sind.

### Backups organisiert halten
Backup-Dateien sammeln sich über Zeit an. Räume regelmäßig alte `.backup-*` Dateien auf, die du nicht mehr brauchst.

## Fehlerbehebung

### "Datei nicht gefunden" Fehler

**Problem**: PyGitMerge kann die ausgewählte Datei nicht finden.

**Lösungen**:
- Prüfe, ob der Dateipfad korrekt ist
- Stelle sicher, dass die Datei nicht verschoben oder gelöscht wurde
- Für relative Pfade stelle sicher, dass sie relativ zum Repository-Root sind

### Dateien lassen sich nicht zusammenführen

**Problem**: Der Merge-Editor zeigt keine Unterschiede oder erscheint leer.

**Lösungen**:
- Prüfe, ob beide Dateien identisch sind (nichts zum Zusammenführen)
- Überprüfe, dass Dateien Text enthalten (keine Binärdaten)
- Stelle sicher, dass Dateien in unterstützter Kodierung sind (UTF-8 empfohlen)

### Backup nicht erstellt

**Problem**: Keine Backup-Datei erscheint nach dem Überschreiben.

**Lösungen**:
- Stelle sicher, dass "Backup vor Überschreiben erstellen" aktiviert war
- Prüfe auf Berechtigungsprobleme im Zielverzeichnis
- Suche nach der Backup-Datei mit Muster `dateiname.backup-JJJJMMTT-HHMMSS`

### Änderungen nach Merge verloren

**Problem**: Dein sorgfältig zusammengeführter Inhalt ist weg.

**Lösungen**:
- Prüfe auf Backup-Dateien (`*.backup-*`) im selben Verzeichnis
- Das Backup enthält den originalen Inhalt vor dem Merge
- Stelle vom Backup wieder her und versuche erneut zu mergen

### Kann nicht in neue Datei speichern

**Problem**: "Zugriff verweigert" oder ähnlicher Fehler beim Speichern in neue Datei.

**Lösungen**:
- Stelle sicher, dass du Schreibrechte im Zielverzeichnis hast
- Prüfe, ob ein anderes Programm die Datei geöffnet hat
- Versuche zuerst an einem anderen Ort zu speichern

## Verwandte Funktionen

- [Merge-Editor](merge-editor.md) - Die visuelle Merge-Oberfläche
- [Wort-Level-Merge](word-level-merge.md) - Feinkörniges Zusammenführen innerhalb von Zeilen
- [History](history.md) - Dateihistorie anzeigen, um gute Merge-Kandidaten zu finden

## Zusätzliche Ressourcen

- Siehe [Einstellungen](settings.md) für Merge-Verhalten-Konfiguration
- Erfahre mehr über [Git-Befehle](git-commands.md) für Git-basierte Merges
- Erkunde [Changes-Ansicht](changes-view.md) zum Verstehen von Unterschieden
