# Dateien vergleichen

Die Funktion **Dateien vergleichen** ermöglicht es dir, Unterschiede zwischen zwei beliebigen Dateien Side-by-Side anzuzeigen, mit leistungsstarken Vorverarbeitungsoptionen, um dich auf das Wesentliche zu konzentrieren. Perfekt für die Überprüfung von Änderungen, den Vergleich von Versionen oder das Finden von Unterschieden zwischen Branches.

## Wann Dateien vergleichen verwenden

Nutze diese Funktion, wenn du:
- **Zwei Versionen** derselben Datei aus verschiedenen Branches oder Commits vergleichen möchtest
- **Änderungen überprüfen** möchtest vor dem Commit oder Merge
- **Unterschiede finden** möchtest zwischen Konfigurationsdateien
- **Backups vergleichen** möchtest mit aktuellen Versionen
- **Rauschen entfernen** möchtest wie Whitespace, Groß-/Kleinschreibung oder Kommentare vor dem Vergleich
- **Schnell erkennen** möchtest, was sich tatsächlich zwischen Dateiversionen geändert hat

**Hinweis:** Dies ist nur zum Anzeigen von Unterschieden. Um Dateien zusammenzuführen oder Konflikte zu lösen, verwende die Funktion [Dateien zusammenführen](merge-files.md).

## Den Dateivergleich-Dialog öffnen

Es gibt drei Wege, Dateien zu vergleichen:

### Über das Tools-Menü
1. Gehe zu **Tools → Dateien vergleichen...** (oder drücke `Ctrl+Shift+D`)
2. Wähle deine Dateien im Dialog
3. Wähle bei Bedarf Vorverarbeitungsoptionen
4. Klicke **Vergleichen**

### Vom Dateibaum (einzelne Datei)
1. Rechtsklicke auf eine beliebige Datei im Dateibaum
2. Wähle **Mit anderer Datei vergleichen...**
3. Wähle die zweite Datei zum Vergleichen
4. Klicke **Vergleichen**

### Vom Dateibaum (zwei Dateien)
1. Wähle zwei Dateien mit `Ctrl+Klick`
2. Rechtsklicke auf die Auswahl
3. Wähle **Ausgewählte Dateien vergleichen...**
4. Klicke **Vergleichen** (Dateien sind vorausgefüllt)

### Von kürzlichen Vergleichen
1. Öffne den Dateivergleich-Dialog
2. Klicke auf einen Eintrag in der Liste **Kürzliche Vergleiche**, um die Dateien zu laden
3. Oder doppelklicke, um sofort zu laden und zu vergleichen

## Der Dateivergleich-Dialog

### Dateiauswahl

**Linke Datei** und **Rechte Datei**:
- Klicke auf das Ordner-Icon, um nach Dateien zu suchen
- Oder tippe/füge Dateipfade direkt ein
- Dateien können überall auf deinem System liegen (nicht nur im Repository)
- Repository-Dateien können relative Pfade verwenden (z.B. `src/main.py`)

**Tauschen-Button**:
- Klicke, um linke und rechte Dateien zu tauschen
- Nützlich, wenn du sie in der falschen Reihenfolge ausgewählt hast

### Vorverarbeitungsoptionen

Verfeinere, was du siehst, indem du Dateien vor dem Vergleich vorverarbeitest:

#### Whitespace normalisieren
Entfernt Whitespace-Unterschiede, indem führende/nachfolgende Leerzeichen entfernt und mehrere Leerzeichen auf einzelne reduziert werden.

**Nutze wenn:**
- Dateien unterschiedliche Einrückungsstile haben
- Formatierung nur Abstände geändert hat
- Du dich für Code-Änderungen interessierst, nicht für Formatierung

**Technischer Hinweis:** Dateien werden vorverarbeitet, um Whitespace zu normalisieren, dann verglichen.

**Beispiel:** `  print("hello")` und `    print("hello")` werden als identisch behandelt.

#### Groß-/Kleinschreibung normalisieren
Entfernt Unterschiede in der Groß-/Kleinschreibung durch Konvertierung allen Texts in Kleinbuchstaben.

**Nutze wenn:**
- Du Sprachen ohne Groß-/Kleinschreibungsunterscheidung vergleichst (SQL, HTML-Attribute)
- Dateien inkonsistente Großschreibung haben
- Groß-/Kleinschreibungsänderungen nicht bedeutsam sind

**Technischer Hinweis:** Dateien werden vor dem Vergleich in Kleinbuchstaben konvertiert.

**Beispiel:** `MyFunction` und `myfunction` werden als identisch behandelt.

#### Kommentare entfernen
Entfernt Zeilen, die nur Kommentare enthalten, vor dem Vergleich.

**Nutze wenn:**
- Dokumentationsänderungen für deine Überprüfung nicht wichtig sind
- Du dich nur auf Code-Logik-Änderungen konzentrieren möchtest
- Kommentarformatierung störend ist

**Unterstützte Sprachen:** Python, JavaScript, TypeScript, C++, C, Java, Go, Rust, PHP, Ruby, Perl, Shell, HTML, XML, CSS, SQL, Lua, MATLAB, R

**Auto-Erkennung:** Die Sprache wird automatisch aus der Dateiendung erkannt.

### Syntax-Hervorhebung

Wähle, wie die Dateien angezeigt werden:
- **Auto-Erkennung** (Standard): Erkennt Sprache aus Dateiendung
- **Spezifische Sprache**: Überschreibe Auto-Erkennung bei Bedarf
- **Klartext**: Keine Syntax-Hervorhebung

### Kürzliche Vergleiche

Der Dialog merkt sich deine letzten 10 Dateivergleiche:
- **Klicke** auf einen Eintrag, um diese Dateien in die Auswahl zu laden
- **Doppelklicke**, um sofort zu laden und zu vergleichen
- **History löschen** entfernt alle kürzlichen Vergleiche

Kürzliche Vergleiche bleiben über PyGitMerge-Sitzungen hinweg erhalten.

## Die Vergleichsansicht

Nach dem Klick auf **Vergleichen** öffnet sich der **Unified Diff Dialog** mit Side-by-Side-Unterschieden.

### Die Diff-Ansicht verstehen

**Linkes Panel**: Deine "linke" Datei (oft die ältere oder eingehende Version)
**Rechtes Panel**: Deine "rechte" Datei (oft die neuere oder aktuelle Version)

**Farbcodierung:**
- **Rot** hervorgehoben: Inhalt, der entfernt oder geändert wurde
- **Grün** hervorgehoben: Inhalt, der hinzugefügt oder geändert wurde
- **Weiß/neutral**: Unveränderter Inhalt als Kontext

**Zeilennummern**: Werden auf beiden Seiten zur einfachen Referenz angezeigt

### Navigationssteuerung

| Steuerung | Aktion |
|---------|--------|
| **Nächste Änderung** (`Ctrl+]`) | Zur nächsten Differenz springen |
| **Vorherige Änderung** (`Ctrl+[`) | Zur vorherigen Differenz springen |
| **Scrollen** | Beide Panels scrollen zusammen |

## Häufige Workflows

### Datei über Branches hinweg vergleichen

**Szenario**: Du hast Änderungen an `config.py` in einem Feature-Branch gemacht und möchtest mit der Main-Branch-Version vergleichen, bevor du mergst.

1. Checke deinen Feature-Branch aus
2. **Tools → Dateien vergleichen...** (`Ctrl+Shift+D`)
3. Für linke Datei: Wähle `config.py` vom Main-Branch (verwende Git → Datei bei Revision anzeigen)
4. Für rechte Datei: Wähle `config.py` vom Arbeitsverzeichnis
5. Aktiviere **Whitespace normalisieren**, wenn du Code neu formatiert hast
6. Klicke **Vergleichen**
7. Überprüfe Unterschiede, um sicherzustellen, dass nur beabsichtigte Änderungen existieren

**Ergebnis**: Du siehst genau, was sich geändert hat, ohne Formatierungsrauschen.

### Geänderte Datei vor Commit überprüfen

**Szenario**: Du hast `database.sql` bearbeitet und möchtest deine Änderungen vor dem Commit überprüfen.

1. Rechtsklicke auf `database.sql` in der Changes-Ansicht
2. Wähle **Mit HEAD vergleichen**
3. Der Dialog öffnet sich mit HEAD-Version (links) und Arbeitsverzeichnis-Version (rechts)
4. Aktiviere **Groß-/Kleinschreibung normalisieren** (SQL unterscheidet nicht zwischen Groß-/Kleinschreibung)
5. Aktiviere **Kommentare entfernen**, um dich auf tatsächliche Schema-Änderungen zu konzentrieren
6. Klicke **Vergleichen**
7. Überprüfe, ob deine Änderungen korrekt sind

**Ergebnis**: Selbstbewusster Commit ohne Überraschungen.

### Unterschiede in Konfigurationsdateien finden

**Szenario**: Du hast `config.prod.json` und `config.dev.json` und möchtest sehen, was unterschiedlich ist.

1. **Tools → Dateien vergleichen...**
2. Wähle `config.prod.json` (links) und `config.dev.json` (rechts)
3. Aktiviere **Whitespace normalisieren** (JSON-Formatierung könnte sich unterscheiden)
4. Klicke **Vergleichen**
5. Überprüfe Unterschiede in den Einstellungen
6. Notiere, welche Einstellungen sich zwischen Umgebungen unterscheiden

**Ergebnis**: Klares Verständnis der umgebungsspezifischen Konfiguration.

### Mit kürzlicher Datei vergleichen

**Szenario**: Du vergleichst häufig `schema.sql` mit `schema_backup.sql` während der Entwicklung.

1. **Tools → Dateien vergleichen...**
2. Schaue in den Abschnitt **Kürzliche Vergleiche**
3. Doppelklicke auf den Eintrag `schema.sql ↔ schema_backup.sql`
4. Vergleich öffnet sich sofort mit deinen vorherigen Einstellungen

**Ergebnis**: Sofortiger Vergleich von häufig verglichenen Dateien.

## Tastenkürzel

| Kürzel | Aktion |
|----------|--------|
| `Ctrl+Shift+D` | Dateivergleich-Dialog öffnen |
| `Ctrl+[` | Vorherige Änderung in Diff-Ansicht |
| `Ctrl+]` | Nächste Änderung in Diff-Ansicht |
| `Escape` | Aktuellen Dialog schließen |

## Tipps und Best Practices

### Vorverarbeitungsoptionen großzügig verwenden
Hab keine Scheu, Vorverarbeitungsoptionen zu aktivieren. Sie helfen dir, dich auf bedeutsame Änderungen zu konzentrieren, indem sie Rauschen aus dem Vergleich entfernen.

### Kürzliche Vergleiche machen wiederholte Vergleiche schnell
Wenn du an Änderungen arbeitest und wiederholt vergleichst, nutze Kürzliche Vergleiche, anstatt jedes Mal Dateien auszuwählen.

### Auto-Erkennung funktioniert für die meisten Dateien
Die Auto-Erkennung der Syntax-Hervorhebung funktioniert für 25+ Sprachen. Du musst die Sprache selten manuell auswählen.

### Repository-Dateien verwenden relative Pfade
Für Dateien in deinem Repository kannst du relative Pfade wie `src/main.py` anstelle von vollständigen absoluten Pfaden verwenden.

### Dateiauswahl ist flexibel
Du kannst vergleichen:
- Zwei Dateien im Repository
- Repository-Datei mit externer Datei
- Zwei externe Dateien
- Dieselbe Datei bei verschiedenen Revisionen (exportiere mit Git-Befehlen)

### History regelmäßig löschen
Wenn deine Liste der kürzlichen Vergleiche überladen wird, klicke **History löschen**, um neu zu starten.

## Fehlerbehebung

### "Datei nicht gefunden" Fehler

**Problem**: PyGitMerge kann die ausgewählte Datei nicht finden.

**Lösungen**:
- Prüfe, ob der Dateipfad korrekt ist (achte auf Tippfehler)
- Stelle sicher, dass die Datei nicht verschoben oder gelöscht wurde
- Für relative Pfade stelle sicher, dass sie relativ zum Repository-Root sind
- Verwende absolute Pfade, wenn du Dateien außerhalb des Repositories vergleichst

### Binärdatei-Warnung

**Problem**: "Kann Binärdatei nicht vergleichen" Fehler erscheint.

**Erklärung**: Textvergleich funktioniert nur für Textdateien. Binärdateien (Bilder, ausführbare Dateien, Archive) können so nicht verglichen werden.

**Lösungen**:
- Überprüfe, ob die Datei tatsächlich eine Textdatei ist
- Prüfe, ob die Datei-Kodierung UTF-8 oder ASCII ist
- Verwende bei Bedarf spezialisierte Tools für Binärvergleich

### Keine Unterschiede angezeigt

**Problem**: Die Vergleichsansicht zeigt, dass Dateien identisch sind, aber du hast Unterschiede erwartet.

**Lösungen**:
- Prüfe, ob Vorverarbeitungsoptionen die Unterschiede verbergen
  - Deaktiviere **Whitespace normalisieren**, wenn Unterschiede nur in Abständen sind
  - Deaktiviere **Groß-/Kleinschreibung normalisieren**, wenn Unterschiede nur in Großschreibung sind
  - Deaktiviere **Kommentare entfernen**, wenn Änderungen nur in Kommentaren sind
- Überprüfe, ob du die richtigen Dateien ausgewählt hast (prüfe Dateinamen sorgfältig)
- Stelle sicher, dass du verschiedene Versionen vergleichst (nicht dieselbe Datei zweimal)

### Vergleich ist langsam

**Problem**: Das Vergleichen großer Dateien dauert lange.

**Erklärung**: Sehr große Dateien (>10MB) können langsam zu vergleichen und anzuzeigen sein.

**Lösungen**:
- Erwäge, kleinere Abschnitte der Datei zu vergleichen
- Verwende Kommandozeilen-Diff-Tools für riesige Dateien
- Prüfe, ob die Datei tatsächlich binär ist (große Binärdateien geben einen Fehler)

### Kürzliche Vergleiche werden nicht gespeichert

**Problem**: Die Liste der kürzlichen Vergleiche ist nach Neustart von PyGitMerge leer.

**Lösungen**:
- Stelle sicher, dass du Schreibrechte für das Einstellungsverzeichnis hast
- Prüfe verfügbaren Speicherplatz
- Versuche **History löschen** und mache dann einen neuen Vergleich

### Falsche Sprache für Kommentar-Entfernung

**Problem**: Kommentare werden nicht entfernt, oder falsche Syntax wird verwendet.

**Lösungen**:
- Prüfe, ob die Dateiendung zum Inhalt passt (`.js` für JavaScript, `.py` für Python)
- Wähle manuell die richtige Sprache aus dem Dropdown **Syntax-Hervorhebung**
- Hinweis: Einige Dateien wie `.h` sind mehrdeutig (könnte C oder C++ sein), überschreibe bei Bedarf

## Verwandte Funktionen

- [Verzeichnisse vergleichen](directory-compare.md) - Ganze Verzeichnisse auf einmal vergleichen
- [Dateien zusammenführen](merge-files.md) - Zwei Dateien zusammenführen
- [Merge-Editor](merge-editor.md) - Merge-Konflikte visuell lösen
- [Changes-Ansicht](changes-view.md) - Sehen, was sich im Arbeitsverzeichnis geändert hat
- [History](history.md) - Dateihistorie durchsuchen und Revisionen vergleichen

## Zusätzliche Ressourcen

- Siehe [Einstellungen](settings.md) für Vergleichsverhalten-Konfiguration
- Erfahre mehr über [Git-Befehle](git-commands.md) zum Arbeiten mit Datei-Revisionen
- Erkunde [Wort-Level-Diff](word-level-merge.md) für feinkörnige Unterschiede
