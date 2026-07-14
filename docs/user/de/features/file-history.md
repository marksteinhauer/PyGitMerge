# Dateihistorie-Explorer

Der **Dateihistorie-Explorer** ermöglicht es dir, die komplette Historie einer einzelnen Datei anzuzeigen, zu sehen, wie sie sich im Laufe der Zeit geändert hat, verschiedene Versionen zu vergleichen und frühere Versionen wiederherzustellen.

---

## Übersicht

Der Dateihistorie-Explorer zeigt:
- **Zeitlinie** aller Commits, die die Datei geändert haben
- **Diff-Vorschau**, die zeigt, was sich in jedem Commit geändert hat
- **Filter**, um Commits nach Datum, Autor, Typ oder Nachricht einzugrenzen
- **Pinnen & Vergleichen**, um beliebige zwei Versionen zu vergleichen
- **Wiederherstellen**, um frühere Versionen zurückzuholen
- **Side-by-Side-Diff** für detaillierten Vergleich

---

## Dateihistorie öffnen

Es gibt **drei Wege**, die Dateihistorie für eine Datei zu öffnen:

### Methode 1: Vom Files-Tab (Empfohlen)
1. Gehe zum **Files**-Tab
2. **Rechtsklicke** auf eine beliebige Datei im Baum
3. Wähle **"Dateihistorie anzeigen..."**
4. Oder wähle eine Datei aus und drücke **`Ctrl+H`**

### Methode 2: Vom History-Tab
1. Gehe zum **History**-Tab
2. **Rechtsklicke** auf eine beliebige Datei in der Commit-Dateiliste
3. Wähle **"Dateihistorie anzeigen..."**

### Methode 3: Vom Changes-Tab
1. Gehe zum **Changes**-Tab
2. **Rechtsklicke** auf eine beliebige geänderte Datei
3. Wähle **"Dateihistorie anzeigen..."**

---

## Die Oberfläche verstehen

Der Dateihistorie-Dialog hat **drei Hauptbereiche**:

```
┌────────────────────────────────────────────────────────────┐
│  Filter: Suche | Autor | Typ | Umbenennungen folgen        │
├──────────────────────┬─────────────────────────────────────┤
│  Commit-Zeitlinie    │  Diff-Vorschau                      │
│  ────────────────    │  ─────────────                      │
│                      │  Side-by-Side-Diff                  │
│  abc1234            │  Mit Gepinntem vergleichen          │
│  feat: Add login    │  Diese Version wiederherstellen     │
│  Autor: John 2h     │                                     │
│  +25 / -3  [Pin][Δ] │  diff --git a/file.py b/file.py    │
│                      │  --- a/file.py                      │
│  def5678 (gepinnt)  │  +++ b/file.py                      │
│  fix: Bug fix       │  @@ -10,5 +10,6 @@                 │
│  Autor: Jane 1d     │  -alte zeile                        │
│  +2 / -8   [Pin][Δ] │  +neue zeile                        │
│                      │                                     │
├──────────────────────┴─────────────────────────────────────┤
│  42 commits | 2025-12-01 bis 2026-02-05                   │
└────────────────────────────────────────────────────────────┘
```

### Linkes Panel: Commit-Zeitlinie
Zeigt alle Commits, die die Datei geändert haben, mit:
- **Icon**, das den Commit-Typ anzeigt (Feature, Bugfix, etc.)
- **Kurzer SHA** (erste 7 Zeichen)
- **Commit-Nachricht** (erste Zeile)
- **Autor** und **relatives Datum** (z.B. "vor 2 Stunden")
- **Statistik**: hinzugefügte (+) und gelöschte (-) Zeilen
- **Pin-Button**, um eine Version zum Vergleich zu markieren
- **Vergleich-Button**, um mit gepinnter Version zu vergleichen

### Rechtes Panel: Diff-Vorschau
Zeigt, was sich im ausgewählten Commit geändert hat:
- **Unified Diff-Format** (wie `git diff`)
- **Syntax-Hervorhebung**:
  - Grüner Hintergrund = hinzugefügte Zeilen (`+`)
  - Roter Hintergrund = gelöschte Zeilen (`-`)
  - Grauer Hintergrund = Diff-Header (`@@`)
  - Blau fett = Dateipfade (`---`, `+++`)
- **Aktions-Buttons**:
  - **Side-by-Side-Diff**: Detaillierten Vergleichsdialog öffnen
  - **Mit Gepinntem vergleichen**: Mit gepinnter Version vergleichen
  - **Diese Version wiederherstellen**: Datei auf diese Version zurücksetzen

### Unten: Statusleiste
Zeigt Commit-Anzahl und Datumsbereich: `"42 commits | 2025-12-01 bis 2026-02-05"`

---

## Grundlegende Nutzung

### Änderungen eines Commits anzeigen

1. **Klicke auf einen beliebigen Commit** in der Zeitlinie
2. Die Diff-Vorschau aktualisiert sich, um zu zeigen, was sich geändert hat
3. Scrolle durch den Diff, um alle Änderungen zu sehen

**Was du siehst:**
- Zeilen, die **hinzugefügt** wurden, werden mit `+` und grünem Hintergrund angezeigt
- Zeilen, die **gelöscht** wurden, werden mit `-` und rotem Hintergrund angezeigt
- Unveränderte Zeilen (Kontext) haben keine besondere Markierung

### Commit-Typen verstehen

Commits werden automatisch nach ihrer Nachricht klassifiziert:

| Icon | Typ | Beispiele |
|------|------|----------|
| | **Feature** | feat:, add, implement, new |
| | **Bugfix** | fix:, bug, hotfix, patch |
| | **Refactor** | refactor:, restructure, reorganize |
| | **Docs** | docs:, documentation, comment |
| | **Style** | style:, format, prettier |
| | **Test** | test:, tests, spec |
| | **Chore** | chore:, build, deps |
| | **Merge** | Merge pull request, Merge branch |
| | **Revert** | revert:, rollback |
| | **Initial** | Initial commit |

---

## Erweiterte Funktionen

### 1. Commits filtern

Nutze die Toolbar-Filter, um Commits einzugrenzen:

#### Suchfilter
- Tippe in das **Suchfeld**, um nach Commit-Nachricht zu filtern
- Beispiel: Tippe "login", um alle Commits zu finden, die "login" erwähnen
- Groß-/Kleinschreibung egal, Echtzeit-Filterung

#### Autor-Filter
- Klicke auf das **Autor**-Dropdown
- Wähle einen bestimmten Autor oder "Alle Autoren"
- Zeigt nur Commits von diesem Autor

#### Commit-Typ-Filter
- Klicke auf das **Typ**-Dropdown
- Wähle einen Commit-Typ (Feature, Bugfix, etc.)
- Zeigt nur Commits dieses Typs

#### Umbenennungen folgen
- **Aktiviert (Standard)**: Verfolgt Datei über Umbenennungen hinweg
  - Wenn `user.py` von `person.py` umbenannt wurde, siehst du die vollständige Historie
- **Deaktiviert**: Stoppt an Umbenennungsgrenze
  - Zeigt nur Historie nach der Umbenennung

#### Filter löschen
- Klicke auf **"Filter löschen"**, um alle Filter zurückzusetzen
- Kehrt zur vollständigen Historie-Ansicht zurück

---

### 2. Pinnen & Vergleichen Workflow

Vergleiche beliebige zwei Versionen der Datei:

#### Schritt 1: Version pinnen
1. Finde die **ältere Version**, die du vergleichen möchtest
2. Klicke den **Pin-Button** bei diesem Commit
3. Der Hintergrund wird **gelb**
4. Der Button ändert sich zu **gepinnt**

#### Schritt 2: Vergleichen
1. Scrolle zu einem **anderen Commit** (normalerweise neuer)
2. Klicke den **Vergleich-Button** bei diesem Commit
3. **ODER** wähle den Commit und klicke **"Mit Gepinntem vergleichen"** in der Kopfzeile

#### Schritt 3: Vergleich ansehen
Die Diff-Vorschau zeigt jetzt:
```
Vergleiche:
  VON: abc1234 feat: Alte Version
  BIS: def5678 feat: Neue Version

diff --git a/file.py b/file.py
...
```

Dies zeigt **alle Änderungen zwischen den zwei Versionen**, nicht nur was sich in einem Commit geändert hat.

#### Entpinnen
- Klicke den **gepinnt** Button erneut zum Entpinnen
- Kehrt zur normalen "Commit vs Parent"-Ansicht zurück

---

### 3. Side-by-Side-Diff-Dialog

Für einen detaillierteren Vergleich nutze den Side-by-Side-Diff:

1. Wähle einen Commit in der Zeitlinie
2. Klicke den **"Side-by-Side-Diff"** Button
3. Ein **neuer Dialog öffnet sich** und zeigt:

```
┌─────────────────────────────────────────────────────────┐
│ Parent (abc1234)           │  Dieser Commit (def5678)   │
├────────────────────────────┼────────────────────────────┤
│ def login():               │  def login():              │
│     return False           │      return authenticate() │
│                            │      # Neues Feature       │
│ if user:                   │  if user:                  │
│     print("Welcome")       │      print("Welcome")      │
│                            │                            │
├────────────────────────────┴────────────────────────────┤
│ < Zurück    Weiter >      Änderung 1 von 3     [Schließen] │
└─────────────────────────────────────────────────────────┘
```

**Funktionen:**
- **Linkes Panel**: Parent-Version (vor diesem Commit)
- **Rechtes Panel**: Dieser Commit (nach Änderungen)
- **Synchronisiertes Scrollen**: Beide Panels scrollen zusammen
- **Syntax-Hervorhebung**: Code ist hervorgehoben (nicht nur +/- Markierungen)
- **Änderungs-Navigation**: Nutze Zurück/Weiter Buttons, um zwischen Änderungen zu springen
- **Farbcodierung**:
  - Roter Hintergrund = gelöschte Zeilen (linkes Panel)
  - Grüner Hintergrund = hinzugefügte Zeilen (rechtes Panel)
  - Gelber Hintergrund = geänderte Zeilen

**Tastenkürzel:**
- `F7` = Nächste Änderung
- `Shift+F7` = Vorherige Änderung
- `Esc` = Dialog schließen

---

### 4. Frühere Version wiederherstellen

Stelle die Datei auf eine beliebige historische Version wieder her:

#### Schritt 1: Version auswählen
1. Finde den Commit mit der gewünschten Version
2. Klicke darauf in der Zeitlinie zur Auswahl

#### Schritt 2: Wiederherstellen
1. Klicke den **"Diese Version wiederherstellen"** Button
2. Ein **Bestätigungsdialog** erscheint mit:
   - Commit SHA und Nachricht
   - Autor und Datum
   - **Warnung**: Dies wird deine Arbeitsverzeichnis-Datei überschreiben

#### Schritt 3: Bestätigen
1. Überprüfe die Informationen sorgfältig
2. Klicke **"Ja"** zum Fortfahren, oder **"Nein"** zum Abbrechen

#### Schritt 4: Ergebnis
Bei Erfolg:
- Die Datei in deinem Arbeitsverzeichnis ist **ersetzt** durch die alte Version
- Die wiederhergestellte Datei ist **automatisch staged** (bereit zum Commit)
- Du siehst eine Erfolgsmeldung
- **Nächster Schritt**: Committe die Änderung wenn bereit

**Wichtige Hinweise:**
- Dies **überschreibt** deine aktuelle Datei
- Änderungen werden **automatisch staged**
- Du kannst mit `git reset HEAD <datei>` **rückgängig machen** wenn nötig
- Denke daran, die wiederhergestellte Version zu **committen**

---

## Häufige Workflows

### Workflow 1: Herausfinden, wann ein Bug eingeführt wurde

1. Öffne Dateihistorie für die fehlerhafte Datei
2. Nutze **Filter** zum Eingrenzen:
   - Filtere nach **Datumsbereich**, wenn du ungefähr weißt wann
   - Filtere nach **Autor**, wenn du vermutest wer
3. Überprüfe Commits in der Zeitlinie
4. Suche nach verdächtigen Änderungen in der Diff-Vorschau
5. Nutze **Side-by-Side-Diff** für detaillierte Inspektion
6. Gefunden? Notiere den Commit SHA für weitere Untersuchung

### Workflow 2: Funktionierende Version wiederherstellen

Etwas ist kaputt, und du möchtest zurück zu dem Zustand, als es funktionierte:

1. Öffne Dateihistorie
2. Finde die **letzte funktionierende Version** (schaue auf Commit-Nachrichten)
3. Klicke **"Diese Version wiederherstellen"**
4. Bestätige die Wiederherstellung
5. Teste die wiederhergestellte Datei
6. Wenn es funktioniert: Committe die wiederhergestellte Version
7. Wenn nicht: Versuche eine andere Version

### Workflow 3: Zwei entfernte Versionen vergleichen

Sieh, was sich zwischen v1.0 und v2.0 geändert hat:

1. Öffne Dateihistorie
2. Finde den **v1.0 Commit** (älter)
3. Klicke **Pin** um ihn zu pinnen
4. Finde den **v2.0 Commit** (neuer)
5. Klicke **Vergleich** bei v2.0 zum Vergleichen
6. Überprüfe alle Änderungen zwischen den zwei Versionen
7. Nutze **Side-by-Side-Diff** wenn nötig für Details

### Workflow 4: Umbenennungs-Historie verfolgen

Folge einer Datei über Umbenennungen hinweg:

1. Öffne Dateihistorie für `user.py`
2. Stelle sicher, dass **"Umbenennungen folgen"** **aktiviert** ist (Standard)
3. Suche nach Commits mit **Umbenennungs-Info**:
   - Zeitlinie zeigt: `[person.py → user.py]`
4. Die Historie enthält Commits von **vor** der Umbenennung
5. Du kannst die vollständige Evolution der Datei sehen

---

## Tipps & Tricks

### Tastenkürzel
- **`Ctrl+H`**: Dateihistorie öffnen (wenn Datei ausgewählt)
- **`Ctrl+F`**: Suchfeld fokussieren (geplant)
- **`F7`**: Nächste Änderung (im Side-by-Side-Diff)
- **`Shift+F7`**: Vorherige Änderung (im Side-by-Side-Diff)
- **`Esc`**: Dialog schließen

### Performance-Tipps
- Nutze **Filter**, um Commit-Anzahl für schnelleres Laden zu reduzieren
- Die Zeitlinie zeigt standardmäßig **100 Commits** (konfigurierbar)
- Große Dateien können länger zum Laden brauchen

### Den Diff verstehen
- **Jeder Commit** zeigt Änderungen vs seinen **Parent-Commit**
- Das ist wie: `git show <commit>`
- Für den **ersten Commit** (Root) wird die ganze Datei als "hinzugefügt" gezeigt
- Wenn du pinnst und vergleichst, siehst du Änderungen **zwischen diesen zwei Commits**

### Wann Side-by-Side-Diff verwenden
Nutze Side-by-Side-Diff wenn:
- Änderungen **komplex** und schwer im Unified-Format zu lesen sind
- Du **vollen Kontext** beider Versionen sehen möchtest
- Du **Syntax-Hervorhebung** für den Code möchtest
- Du zwischen **mehreren Änderungen navigieren** musst

Nutze Unified Diff (Standard-Vorschau) wenn:
- Du einen **schnellen Überblick** über Änderungen möchtest
- Änderungen **klein und einfach** sind
- Du **viele Commits** schnell durchgehst

---

## Fehlerbehebung

### "Keine Commits gefunden"
**Ursache**: Die Datei hat noch keine Historie (neu erstellt, nicht committed)
**Lösung**: Committe die Datei zuerst, dann zeige ihre Historie an

### "Datei im Commit nicht gefunden"
**Ursache**: Die Datei existierte in diesem Commit nicht (gelöscht oder umbenannt)
**Lösung**:
- Aktiviere **"Umbenennungen folgen"**, um über Umbenennungen zu verfolgen
- Die Datei wurde möglicherweise in diesem Commit gelöscht

### Diff-Vorschau ist leer
**Ursache**: Der Commit hat diese Datei nicht geändert, oder es ist ein Root-Commit mit leerem Inhalt
**Lösung**: Wähle einen anderen Commit in der Zeitlinie

### Version kann nicht wiederhergestellt werden
**Fehler**: "Datei hat lokale Änderungen"
**Lösung**:
- Committe oder stashe deine aktuellen Änderungen zuerst
- Oder nutze `git checkout <datei>` um lokale Änderungen zu verwerfen

### Side-by-Side-Diff zeigt Fehler
**Ursache**: Dateiinhalt ist binär oder sehr groß
**Lösung**: Nutze stattdessen die Unified-Diff-Vorschau

---

## Verwandte Funktionen

- **[Dateien vergleichen](file-compare.md)**: Beliebige zwei Dateien vergleichen
- **[Verzeichnisse vergleichen](directory-compare.md)**: Ganze Verzeichnisse vergleichen
- **[History-Ansicht](history.md)**: Repository-Commit-Historie anzeigen
- **[Commit auschecken](checkout-commit.md)**: Einen ganzen Commit auschecken

---

## FAQ

**F: Funktioniert Dateihistorie für Binärdateien?**
A: Ja, aber Diffs sind nicht aussagekräftig. Du siehst Commit-Info, aber keine Inhaltsvorschau.

**F: Kann ich Versionen aus verschiedenen Branches vergleichen?**
A: Nicht direkt in der Dateihistorie. Nutze **Dateien vergleichen** oder **Verzeichnisse vergleichen** für Branch-übergreifende Vergleiche.

**F: Beeinflusst das Wiederherstellen einer Datei andere Dateien?**
A: Nein, nur die ausgewählte Datei wird wiederhergestellt. Andere Dateien bleiben unverändert.

**F: Kann ich eine gelöschte Datei wiederherstellen?**
A: Ja! Öffne die Dateihistorie vom letzten Commit, wo sie existierte, dann stelle von dort wieder her.

**F: Was ist der Unterschied zwischen "Mit Gepinntem vergleichen" und "Side-by-Side-Diff"?**
A:
- **Mit Gepinntem vergleichen**: Unified Diff im Vorschau-Panel (beliebige zwei Commits)
- **Side-by-Side-Diff**: Separater Dialog zeigt Commit vs Parent, mit vollem Code-Kontext

---

*Zuletzt aktualisiert: 2026-02-05*
