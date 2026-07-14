# Wort-Level-Merge

**Verfügbar seit**: v1.0.35

Wort-Level-Merge ermöglicht es dir, lange Zeilen zusammenzuführen, indem sie basierend auf einem Trennzeichen in einzelne "Wörter" aufgeteilt werden. Das macht es viel einfacher, Konflikte in strukturierten Daten wie CSV-Listen, XML-Attributen oder Pfadlisten zu lösen.

## Wann verwenden

Wort-Level-Merge ist besonders nützlich für:

- **CSV/TSV-Daten**: Lange komma- oder tab-getrennte Listen
- **XML-Attribute**: Prozesslisten oder Konfigurationswerte
- **JSON-Arrays**: Arrays, die auf einer einzelnen Zeile geschrieben sind
- **Pfadvariablen**: `PATH`, `PYTHONPATH`, Import-Listen
- **Beliebige strukturierte Daten**, bei denen Unterschiede in langen Zeilen schwer zu erkennen sind

### Beispiel-Problem

Ohne Wort-Level-Merge ist dieser Konflikt schwer zu lösen:

```xml
OURS:   <processProperty>/Services/A.proc,/Services/B.proc,/Services/C.proc,/Services/D.proc</processProperty>
THEIRS: <processProperty>/Services/A.proc,/Services/C.proc,/Services/D.proc,/Services/E.proc</processProperty>
```

**Frage**: Welcher Service wurde hinzugefügt? Welcher wurde entfernt? Wurden welche umsortiert?

### Mit Wort-Level-Merge

Dieselbe Zeile, nach Komma aufgeteilt, wird zu:

```
1. /Services/A.proc     ✓ Gleich
2. /Services/B.proc     - In THEIRS gelöscht
3. /Services/C.proc     ✓ Gleich
4. /Services/D.proc     ✓ Gleich
5. /Services/E.proc     + Neu in THEIRS
```

Jetzt ist es offensichtlich: `B.proc` wurde entfernt, `E.proc` wurde hinzugefügt.

---

## Wie verwenden

### Schritt 1: Wort-Level-Merge öffnen

Im Merge-Editor rechtsklicke auf eine Zeile mit Konflikt:

1. Rechtsklicke auf die Zeile, die du zusammenführen möchtest
2. Wähle **"Wort-Level-Merge öffnen..."**
3. Oder nutze Tastenkürzel: `Ctrl+Shift+W`

### Schritt 2: Trennzeichen wählen

Ein Dialog erscheint und fragt, wie die Zeile aufgeteilt werden soll:

**Häufige Trennzeichen**:
- **Komma** (`,`) - für CSV, XML-Attributlisten
- **Semikolon** (`;`) - für Windows PATH
- **Slash** (`/`) - für Unix-Pfade
- **Leerzeichen** - für einfache Wortlisten
- **Tab** - für TSV-Daten
- **Pipe** (`|`) - für einige Config-Dateien
- **Benutzerdefiniert** - beliebiges Trennzeichen oder Regex eingeben

**Auto-Erkennung**: PyGitMerge erkennt automatisch das wahrscheinlichste Trennzeichen und hebt es hervor.

**Vorschau**: Der Dialog zeigt eine Vorschau der ersten 10 Elemente nach dem Aufteilen, damit du überprüfen kannst, ob das Trennzeichen korrekt ist.

**Optionen**:
- **Whitespace beibehalten**: Leerzeichen um Trennzeichen beibehalten (z.B. `a, b` vs `a,b`)
- **Aufeinanderfolgende als eins behandeln**: Leere Elemente zwischen aufeinanderfolgenden Trennzeichen ignorieren

### Schritt 3: Wörter zusammenführen

Der Wort-Merge-Editor öffnet sich mit einem vertrauten 3-Panel-Layout:

```
┌─────────────────────────────────────────────────────┐
│ Wort-Level-Merge-Editor                      [X]   │
│ Datei: config.xml > Zeile 42 > Trennzeichen: ','   │
├─────────────────────────────────────────────────────┤
│ OURS (5 Elem.)   │ ERGEBNIS        │ THEIRS (6 El.)│
│                  │                 │               │
│ item1            │ item1           │ item1         │ ✓ Gleich
│ item2            │ item2           │ item2         │ ✓ Gleich
│ item3            │ [KONFLIKT]      │ [GELÖSCHT]    │ - Gelöscht
│ item4            │ item4           │ item4         │ ✓ Gleich
│ (phantom)        │ (phantom)       │ item5         │ + Neu
│                  │                 │               │
├─────────────────────────────────────────────────────┤
│ [< Zurück] [Weiter >] [Ours nehmen] [Theirs nehmen]│
│                                     [Abbrechen] [Speichern]│
└─────────────────────────────────────────────────────┘
```

Nutze alle vertrauten Merge-Funktionen:
- Navigiere zwischen Änderungen mit `Ctrl+[` / `Ctrl+]`
- **Ours nehmen** / **Theirs nehmen** für einzelne Elemente
- **Beide nehmen**, um beide Versionen zu behalten
- **Löschen**, um ein Element zu entfernen
- Manuelle Bearbeitung im Ergebnis-Panel

### Schritt 4: Speichern

Wenn du mit dem Zusammenführen fertig bist:

1. Klicke **Speichern** oder drücke `Ctrl+S`
2. Die Wörter werden mit dem ursprünglichen Trennzeichen wieder zu einer einzelnen Zeile zusammengefügt
3. Das Ergebnis wird zurück in den Haupt-Merge-Editor eingefügt

---

## Anwendungsfälle & Beispiele

### CSV-Daten

**Original-Zeile**:
```
name,email,phone,address,city,zip,country,status
```

**Trennzeichen**: `,`

**Ergebnis**: Jedes Feld wird zu einer separaten Zeile für einfachen Vergleich und Zusammenführen.

### XML-Prozessliste

**Original-Zeile**:
```xml
<processProperty>/Services/OMS/QueueListener.process,/Services/OMS/MockServer.process,/Services/Library/OnError.process</processProperty>
```

**Trennzeichen**: `,`

**Ergebnis**: Jeder Prozesspfad auf eigener Zeile, macht Hinzufügungen/Entfernungen offensichtlich.

### PATH-Variable

**Original-Zeile**:
```bash
PATH=/usr/bin:/usr/local/bin:/opt/bin:/home/user/bin
```

**Trennzeichen**: `:`

**Ergebnis**: Jedes Verzeichnis auf eigener Zeile.

### JSON-Array (einzelne Zeile)

**Original-Zeile**:
```json
{"items": ["item1", "item2", "item3", "item4"]}
```

**Trennzeichen**: `, ` (Komma + Leerzeichen)

**Ergebnis**: Jedes Element zum Vergleich getrennt.

### Import-Statements

**Original-Zeile**:
```python
from module import ClassA, ClassB, ClassC, ClassD
```

**Trennzeichen**: `, `

**Ergebnis**: Jede importierte Klasse auf eigener Zeile.

---

## Erweiterte Funktionen

### Trennzeichen ändern

Wenn du das falsche Trennzeichen gewählt hast:

1. Klicke **Trennzeichen ändern** in der Toolbar
2. Der Trennzeichen-Dialog öffnet sich erneut
3. Wähle ein neues Trennzeichen
4. Der Editor teilt mit dem neuen Trennzeichen neu auf

### Benutzerdefinierte Trennzeichen

Für nicht-standardmäßige Trennzeichen:

1. Wähle **Benutzerdefiniert** im Trennzeichen-Dialog
2. Gib dein Trennzeichen ein (kann mehrere Zeichen sein)
3. Aktiviere **Regex**, wenn du einen regulären Ausdruck verwenden möchtest
4. Vorschau aktualisiert sich, um das Ergebnis zu zeigen

**Beispiele für benutzerdefinierte Trennzeichen**:
- `::` - Doppelpunkt-Separator
- ` :: ` - Doppelpunkt mit Leerzeichen
- `\s+` (Regex) - beliebiger Whitespace

### Whitespace-Optionen

**Whitespace beibehalten**:
- AN: `a, b, c` wird aufgeteilt zu `["a", " b", " c"]` (Leerzeichen beibehalten)
- AUS: `a, b, c` wird aufgeteilt zu `["a", "b", "c"]` (Leerzeichen entfernt)

**Aufeinanderfolgende als eins behandeln**:
- AN: `a,,b` wird zu `["a", "b"]` (leeres Element ignoriert)
- AUS: `a,,b` wird zu `["a", "", "b"]` (leeres Element behalten)

---

## Tipps & Best Practices

### Wann Wort-Level-Merge verwenden

Gut geeignet für:
- Zeilen mit 10+ strukturierten Elementen
- Zeilen, bei denen Unterschiede schwer zu erkennen sind
- Wiederholte Merge-Konflikte im selben Dateityp
- Daten, die logisch getrennt, aber als eine Zeile formatiert sind

Nicht nötig für:
- Kurze Zeilen (<5 Elemente)
- Zeilen mit offensichtlichen visuellen Unterschieden
- Code, bei dem Zeilenumbrüche natürlich sind

### Performance-Überlegungen

- **< 100 Elemente**: Schnell und reaktionsschnell
- **100-1000 Elemente**: Leichte Verzögerung beim Öffnen
- **1000+ Elemente**: Performance-Warnung wird angezeigt, erwäge stattdessen Datei aufzuteilen

### Tastenkürzel

| Kürzel | Aktion |
|----------|--------|
| `Ctrl+Shift+W` | Wort-Level-Merge für aktuelle Zeile öffnen |
| `Ctrl+D` | Trennzeichen ändern (im Wort-Merge-Editor) |
| `Ctrl+[` | Vorherige Änderung |
| `Ctrl+]` | Nächste Änderung |
| `Ctrl+S` | Speichern und schließen |
| `Esc` | Abbrechen und schließen |

---

## Fehlerbehebung

### Trennzeichen nicht erkannt

**Problem**: Auto-Erkennung wählt falsches Trennzeichen.

**Lösung**:
1. Wähle manuell das richtige Trennzeichen aus den Radio-Buttons
2. Oder gib ein benutzerdefiniertes Trennzeichen ein
3. Prüfe die Vorschau, um zu verifizieren, dass es korrekt ist

### Leere Elemente nach dem Aufteilen

**Problem**: Aufteilen ergibt viele leere Elemente.

**Lösung**:
1. Aktiviere **"Aufeinanderfolgende Trennzeichen als eins behandeln"**
2. Oder wähle ein anderes Trennzeichen
3. Prüfe, ob Whitespace-Beibehaltung Probleme verursacht

### Sehr lange Zeilen-Warnung

**Problem**: "Zeile ist sehr lang, Wort-Merge könnte langsam sein".

**Lösung**:
- Fahre fort, wenn Zeile <5000 Elemente hat (sollte ok sein)
- Für größere Zeilen erwäge:
  - Datei zuerst aufteilen
  - Externes Tool verwenden
  - In kleineren Stücken zusammenführen

### Ergebnis sieht nach dem Speichern falsch aus

**Problem**: Zusammengefügte Zeile entspricht nicht den Erwartungen.

**Lösung**:
- Prüfe **Whitespace beibehalten**-Einstellung
- Verifiziere das zum Zusammenfügen verwendete Trennzeichen
- Bei Regex-Trennzeichen kann das Zusammenfüge-Trennzeichen vom Aufteilmuster abweichen

---

## Verwandte Funktionen

- [Merge-Editor](merge-editor.md) - Haupt-3-Wege-Merge-Oberfläche
- [Tastenkürzel](../keyboard-shortcuts.md) - Alle verfügbaren Kürzel
- [Konflikte](../concepts/conflicts.md) - Merge-Konflikte verstehen

---

**Wort-Level-Merge ist eine einzigartige PyGitMerge-Funktion**, die komplexe Zeilen-Merges einfach macht. Kein anderer Git-Client bietet diese Fähigkeit!
