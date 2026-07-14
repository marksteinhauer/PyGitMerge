# Merge-Konflikte

Ein **Merge-Konflikt** tritt auf, wenn Git Änderungen aus zwei Branches nicht automatisch kombinieren kann. Du musst Git mitteilen, welche Änderungen behalten werden sollen.

## Warum Konflikte entstehen

### Dieselben Zeilen geändert
Beide Branches haben dieselben Zeilen derselben Datei geändert. Git weiß nicht, welche Version korrekt ist.

```python
# Branch A änderte Zeile 5 zu:
def calculate(x):
    return x * 2

# Branch B änderte Zeile 5 zu:
def calculate(x):
    return x + 10
```

### Datei gelöscht vs. modifiziert
Ein Branch hat eine Datei gelöscht, die ein anderer Branch modifiziert hat.

### Beide haben dieselbe Datei hinzugefügt
Beide Branches haben eine Datei mit demselben Namen aber unterschiedlichem Inhalt erstellt.

## Konflikte erkennen

Wenn ein Merge Konflikte hat, zeigt PyGitMerge:
- Eine Warnmeldung, dass Konflikte existieren
- Konfliktbehaftete Dateien hervorgehoben in der Änderungsansicht
- Ein Konflikt-Symbol neben jeder konfliktbehafteten Datei

## Konflikt-Marker

Wenn du eine konfliktbehaftete Datei in einem Texteditor öffnest, siehst du Marker:

```
<<<<<<< HEAD
Dies ist der Code von deinem aktuellen Branch (ours)
=======
Dies ist der Code vom eingehenden Branch (theirs)
>>>>>>> feature-branch
```

- **`<<<<<<< HEAD`** - Beginn der Version deines aktuellen Branches
- **`=======`** - Trennzeichen zwischen Versionen
- **`>>>>>>> feature-branch`** - Ende, zeigt den Namen des eingehenden Branches

## Konflikte in PyGitMerge lösen

### Schritt 1: Merge-Editor öffnen

1. In der Änderungsansicht rechtsklicke auf eine konfliktbehaftete Datei
2. Wähle **Konflikt lösen** oder **Im Merge-Editor öffnen**

Der [Merge-Editor](../features/merge-editor.md) öffnet sich mit drei Panels:
- **Links (Ours)**: Die Version deines aktuellen Branches
- **Mitte (Result)**: Das endgültige Merge-Ergebnis, das du erstellst
- **Rechts (Theirs)**: Die Version des eingehenden Branches

### Schritt 2: Konflikte navigieren

Verwende die Navigationsleiste, um zwischen Konflikten zu springen:
- **Alt+Down** - Nächster Konflikt
- **Alt+Up** - Vorheriger Konflikt

Jeder Konflikt ist im Editor hervorgehoben.

### Schritt 3: Jeden Konflikt lösen

Für jeden Konflikt hast du Optionen:

| Aktion | Tastatur | Beschreibung |
|--------|----------|--------------|
| Accept Ours | `Alt+1` | Version deines aktuellen Branches behalten |
| Accept Theirs | `Alt+2` | Version des eingehenden Branches übernehmen |
| Accept Both | `Alt+3` | Beide Versionen einschließen |
| Manuell bearbeiten | (im mittleren Panel tippen) | Eigene Auflösung erstellen |

### Schritt 4: Speichern und als gelöst markieren

1. Klicke **Speichern** (`Ctrl+S`), wenn alle Konflikte gelöst sind
2. Die Datei wird als gelöst markiert
3. Wiederhole für andere konfliktbehaftete Dateien

### Schritt 5: Den Merge abschließen

Sobald alle Dateien gelöst sind:
1. Kehre zur Änderungsansicht zurück
2. Die gelösten Dateien sollten gestaged sein
3. Klicke **Commit**, um den Merge abzuschließen

## Lösungsstrategien

### Accept Ours
Wähle dies, wenn:
- Deine Version definitiv korrekt ist
- Die eingehenden Änderungen verworfen werden sollten

### Accept Theirs
Wähle dies, wenn:
- Die eingehende Version korrekt ist
- Deine Änderungen ersetzt werden sollten

### Accept Both
Wähle dies, wenn:
- Beide Änderungen behalten werden sollten
- Die Änderungen semantisch nicht wirklich konfligieren (z.B. zwei verschiedene Import-Statements)

### Manuelle Auflösung
Wähle dies, wenn:
- Du Teile beider Versionen kombinieren musst
- Keine Version allein korrekt ist
- Du etwas völlig Neues schreiben musst

## Intelligente Vorschläge

PyGitMerge kann bestimmte Muster erkennen und Lösungen vorschlagen:

- **Identischer Inhalt**: Beide Seiten haben dieselbe Änderung vorgenommen (eine nehmen)
- **Nur Whitespace**: Unterschiede sind nur Formatierung (eine auswählen)
- **Import-Statements**: Beide haben Imports hinzugefügt (kombinieren und sortieren)

Achte auf das Vorschlags-Banner über dem Merge-Editor.

## Tipps für einfachere Konfliktlösung

### Konflikte vermeiden
- Merge `main` häufig in deinen Branch
- Koordiniere mit Teammitgliedern, wer welche Dateien ändert
- Halte Änderungen klein und fokussiert

### Den Kontext verstehen
- Schau auf den umgebenden Code, nicht nur die konfliktbehafteten Zeilen
- Prüfe die Commit-Nachrichten, um zu verstehen, warum Änderungen gemacht wurden
- Schau dir die Basis-Version an (4-Wege-Ansicht aktivieren), um das Original zu sehen

### Nach dem Lösen testen
- Führe deine Tests nach dem Lösen von Konflikten aus
- Der gemergte Code könnte syntaktisch korrekt, aber logisch fehlerhaft sein

## Häufige Szenarien

### Derselbe Fix zweimal angewendet
Beide Branches haben denselben Bug behoben. Akzeptiere eine Version - sie sind identisch.

### Veraltete Änderungen
Dein Branch hat Code modifiziert, der in main refaktoriert wurde. Möglicherweise musst du deine Änderungen in der neuen Struktur neu machen.

### Konfligierende Features
Zwei Features haben denselben Bereich berührt. Du musst sie sorgfältig kombinieren, möglicherweise Teile neu schreiben.

## Nächste Schritte

- Beherrsche den [Merge-Editor](../features/merge-editor.md) für effiziente Auflösung
- Erfahre mehr über [Branches](branches.md) und wie du sie aktuell hältst
- Erkunde [Stash](../features/stash.md), um Arbeit vor riskanten Merges zu speichern
