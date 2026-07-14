# Verzeichnisse vergleichen

Die Funktion **Verzeichnisse vergleichen** ist ein **KILLER-FEATURE**, mit dem du ganze Verzeichnisbäume auf einmal vergleichen kannst. Du siehst genau, welche Dateien identisch, geändert oder nur auf einer Seite vorhanden sind. Dieses leistungsstarke Werkzeug ist **einzigartig für PyGitMerge** - beliebte Tools wie VS Code und GitKraken bieten diese Funktion nicht.

## Warum Verzeichnisvergleich besonders ist

Die meisten Git-Clients können einzelne Dateien vergleichen, aber ganze Verzeichnisse zu vergleichen ist selten. Mit PyGitMerges Verzeichnisvergleich kannst du:
- **Hunderte Dateien auf einmal sehen** in einer Baumansicht
- **Unterschiede sofort erkennen** mit farbcodierten Status-Icons
- **Nach Status filtern**, um dich auf das Wesentliche zu konzentrieren (geänderte Dateien, fehlende Dateien, etc.)
- **Dateien zwischen Verzeichnissen kopieren** mit einem einzigen Klick
- **Diffs anzeigen** mit Vorverarbeitungsoptionen (Whitespace/Groß-Kleinschreibung normalisieren, Kommentare entfernen)
- **Statistiken abrufen**, die genau zeigen, wie viele Dateien sich unterscheiden

Das ist unschätzbar für:
- Branches vor dem Merge vergleichen
- Migrationen oder Refactorings überprüfen
- Backup-Verzeichnisse synchronisieren
- Herausfinden, was sich nach einem Pull geändert hat
- Verzeichnisstrukturen auditieren

## Wann Verzeichnisvergleich verwenden

Nutze diese Funktion, wenn du:
- **Zwei Branches vergleichen** möchtest, um alle geänderten Dateien zu sehen
- **Ein Backup überprüfen** möchtest, ob es mit deinem aktuellen Verzeichnis übereinstimmt
- **Eine Migration prüfen** möchtest, ob alle Dateien korrekt übertragen wurden
- **Fehlende Dateien finden** möchtest zwischen zwei Versionen
- **Verzeichnisse synchronisieren** möchtest durch Kopieren von Dateien
- **Unterschiede auditieren** möchtest zwischen Entwicklungs- und Produktionsverzeichnissen
- **Den Umfang von Änderungen verstehen** möchtest vor einem Merge

**Hinweis:** Dies vergleicht Verzeichnisstrukturen auf der Festplatte. Für Git-History-Vergleiche siehe [History](history.md).

## Den Verzeichnisvergleich-Dialog öffnen

Es gibt zwei Wege, den Verzeichnisvergleich zu öffnen:

### Über das Tools-Menü
1. Gehe zu **Tools → Verzeichnisse vergleichen...** (oder drücke `Ctrl+Shift+Alt+D`)
2. Wähle die zu vergleichenden Verzeichnisse
3. Klicke **Scannen**

### Über Kontextmenü (Zukunft)
*Kontextmenü-Zugriff vom Dateibaum ist für ein zukünftiges Update geplant.*

## Der Verzeichnisvergleich-Dialog

### Verzeichnisauswahl

**Linkes Verzeichnis** und **Rechtes Verzeichnis**:
- Klicke auf das Ordner-Icon, um nach Verzeichnissen zu suchen
- Oder tippe/füge Verzeichnispfade direkt ein
- Verzeichnisse können überall auf deinem System liegen (nicht nur im Repository)
- Repository-Verzeichnisse können relative Pfade verwenden

**Tauschen-Button**:
- Klicke, um linkes und rechtes Verzeichnis zu tauschen
- Nützlich, wenn du sie in der falschen Reihenfolge ausgewählt hast

**Scannen-Button**:
- Klicke, um den Vergleich der Verzeichnisse zu starten
- Zeigt Fortschritt während des Scans
- Lädt Ergebnisse automatisch in die Baumansicht, wenn fertig

### Die Baumansicht

Nach dem Scannen zeigt die Baumansicht alle Dateien mit ihrem Vergleichsstatus:

#### Status-Icons

| Icon | Status | Bedeutung |
|------|--------|---------|
| | **Identisch** | Dateien sind exakt gleich (übereinstimmender Content-Hash) |
| | **Geändert** | Dateien existieren in beiden Verzeichnissen, aber Inhalt unterscheidet sich |
| | **Nur Links** | Datei existiert nur im linken Verzeichnis |
| | **Nur Rechts** | Datei existiert nur im rechten Verzeichnis |

**Farbcodierung:**
- **Grün**: Identische Dateien
- **Gelb**: Geänderte Dateien (unterschiedlicher Inhalt)
- **Blau**: Dateien, die nur auf einer Seite existieren

#### Baumstruktur

Die Baumansicht zeigt die vollständige Verzeichnisstruktur:
- **Ordner** sind auf-/zuklappbar
- **Dateien** zeigen ihr Status-Icon
- **Pfade** werden relativ zu den gewählten Verzeichnissen angezeigt
- **Sortierung** ist alphabetisch innerhalb jedes Ordners

### Filter-Panel

Konzentriere dich auf das Wesentliche durch Filtern der Ansicht:

#### Identische Dateien anzeigen
Zeigt Dateien, die in beiden Verzeichnissen gleich sind.

**Nutze wenn:**
- Du übereinstimmende Dateien überprüfen möchtest
- Du prüfst, ob kritische Dateien synchron sind
- Du ein vollständiges Bild aller Dateien möchtest

**Deaktiviere wenn:**
- Du dich nur für Unterschiede interessierst
- Das Verzeichnis tausende identische Dateien hat (überladen die Ansicht)

#### Geänderte Dateien anzeigen
Zeigt Dateien, die in beiden Verzeichnissen existieren, aber unterschiedlichen Inhalt haben.

**Nutze wenn:**
- Du Dateien findest, die sich zwischen Versionen geändert haben
- Du überprüfst, was gemerged werden muss
- Du Dateien identifizierst, die aktualisiert werden müssen

**Dies ist typischerweise der wichtigste Filter.**

#### Nur Links anzeigen
Zeigt Dateien, die nur im linken Verzeichnis existieren.

**Nutze wenn:**
- Du Dateien findest, die aus dem rechten Verzeichnis gelöscht wurden
- Du Dateien identifizierst, die zur rechten Seite hinzugefügt werden müssen
- Du nach einer Migration auf fehlende Dateien prüfst

#### Nur Rechts anzeigen
Zeigt Dateien, die nur im rechten Verzeichnis existieren.

**Nutze wenn:**
- Du neue Dateien im rechten Verzeichnis findest
- Du Dateien identifizierst, die zur linken Seite hinzugefügt werden müssen
- Du siehst, was seit der linken Version hinzugefügt wurde

### Statistik-Fußzeile

Echtzeit-Statistiken aktualisieren sich beim Scannen und Filtern:

| Statistik | Bedeutung |
|-----------|---------|
| **Dateien gesamt** | Gesamtzahl der Dateien in beiden Verzeichnissen |
| **Identisch** | Dateien mit übereinstimmendem Inhalt |
| **Geändert** | Dateien, die sich zwischen Verzeichnissen unterscheiden |
| **Nur Links** | Dateien nur im linken Verzeichnis |
| **Nur Rechts** | Dateien nur im rechten Verzeichnis |

Nutze Statistiken, um schnell den Umfang der Unterschiede einzuschätzen.

### Kontextmenü-Aktionen

Rechtsklick auf eine Datei, um diese Aktionen aufzurufen:

#### Diff anzeigen
Öffnet einen Side-by-Side-Vergleich des Dateiinhalts.

**Verfügbar für:** Geänderte Dateien (Dateien, die in beiden Verzeichnissen existieren)

**Funktionen:**
- Vollständige Syntax-Hervorhebung
- Vorverarbeitungsoptionen (Whitespace/Groß-Kleinschreibung normalisieren, Kommentare entfernen)
- Wort-Level Diff-Hervorhebung
- Navigationssteuerung (nächste/vorherige Änderung)

Siehe [Dateien vergleichen](file-compare.md) für Details zur Diff-Ansicht.

#### Nach Rechts kopieren
Kopiert die linke Version der Datei ins rechte Verzeichnis und überschreibt, falls vorhanden.

**Verfügbar für:** Geänderte Dateien und Nur-Links-Dateien

**Nutze wenn:**
- Das rechte Verzeichnis mit links synchronisiert werden soll
- Dateien vom Backup (links) ins Arbeitsverzeichnis (rechts) wiederhergestellt werden sollen
- Produktion (rechts) von Staging (links) aktualisiert werden soll

**Warnung:** Dies überschreibt Dateien ohne Bestätigung. Sei vorsichtig!

#### Nach Links kopieren
Kopiert die rechte Version der Datei ins linke Verzeichnis und überschreibt, falls vorhanden.

**Verfügbar für:** Geänderte Dateien und Nur-Rechts-Dateien

**Nutze wenn:**
- Das linke Verzeichnis mit rechts synchronisiert werden soll
- Neue Dateien vom Arbeitsverzeichnis (rechts) ins Backup (links) gesichert werden sollen
- Produktionsänderungen (rechts) nach Staging (links) gezogen werden sollen

**Warnung:** Dies überschreibt Dateien ohne Bestätigung. Sei vorsichtig!

## Häufige Workflows

### Zwei Branches vergleichen

**Szenario**: Du arbeitest an einem Feature-Branch und möchtest alle Dateien sehen, die sich vom Main-Branch unterscheiden.

1. Checke den Main-Branch in ein separates Arbeitsverzeichnis aus (oder verwende Git Worktrees)
2. **Tools → Verzeichnisse vergleichen...** (`Ctrl+Shift+Alt+D`)
3. Linkes Verzeichnis: Pfad zum Main-Branch-Arbeitsverzeichnis
4. Rechtes Verzeichnis: Pfad zum Feature-Branch-Arbeitsverzeichnis
5. Klicke **Scannen**
6. Überprüfe die **Geänderten** Dateien (das sind deine Änderungen)
7. Überprüfe **Nur Rechts** Dateien (das sind neue Dateien, die du hinzugefügt hast)
8. Rechtsklicke auf geänderte Dateien und **Diff anzeigen**, um spezifische Änderungen zu sehen

**Ergebnis**: Vollständige Übersicht aller Änderungen in deinem Feature-Branch.

### Ein Backup überprüfen

**Szenario**: Du hast dein `src/`-Verzeichnis nach `src_backup/` gesichert, bevor du Änderungen gemacht hast. Jetzt möchtest du überprüfen, was sich geändert hat.

1. **Tools → Verzeichnisse vergleichen...**
2. Linkes Verzeichnis: `src_backup/` (dein Backup)
3. Rechtes Verzeichnis: `src/` (aktuelle Version)
4. Klicke **Scannen**
5. Statistiken zeigen die Gesamtänderungen
6. **Deaktiviere** "Identische Dateien anzeigen", um dich auf Unterschiede zu konzentrieren
7. Überprüfe **Geänderte** Dateien, um deine Änderungen zu sehen
8. Rechtsklicke auf Dateien und **Diff anzeigen**, um Änderungen zu überprüfen
9. Falls nötig, **Nach Rechts kopieren**, um bestimmte Dateien vom Backup wiederherzustellen

**Ergebnis**: Klares Verständnis, was sich geändert hat, mit einfacher Wiederherstellung.

### Produktion mit Staging synchronisieren

**Szenario**: Du hast ein Staging-Verzeichnis mit aktualisierten Konfigurationsdateien und möchtest bestimmte Dateien zur Produktion synchronisieren.

1. **Tools → Verzeichnisse vergleichen...**
2. Linkes Verzeichnis: `staging/config/`
3. Rechtes Verzeichnis: `production/config/`
4. Klicke **Scannen**
5. Aktiviere **Geänderte anzeigen** und **Nur Links anzeigen**
6. Deaktiviere **Identische anzeigen** (übereinstimmende Dateien interessieren uns nicht)
7. Überprüfe, welche Dateien sich unterscheiden
8. Rechtsklicke auf bestimmte Dateien und **Diff anzeigen**, um zu verifizieren, dass Änderungen korrekt sind
9. Für genehmigte Dateien, **Nach Rechts kopieren**, um Produktion zu aktualisieren
10. Statistiken bestätigen, dass alle Dateien synchronisiert sind

**Ergebnis**: Produktion sicher mit verifizierten Änderungen von Staging aktualisiert.

### Fehlende Dateien nach Migration finden

**Szenario**: Du hast Code von `old_project/` nach `new_project/` migriert und möchtest sicherstellen, dass keine Dateien vergessen wurden.

1. **Tools → Verzeichnisse vergleichen...**
2. Linkes Verzeichnis: `old_project/src/`
3. Rechtes Verzeichnis: `new_project/src/`
4. Klicke **Scannen**
5. Aktiviere **Nur Links anzeigen** (noch nicht migrierte Dateien)
6. Deaktiviere alle anderen Filter
7. Überprüfe die **Nur Links** Dateien
8. Für jede fehlende Datei entscheide: kopieren (**Nach Rechts kopieren**) oder absichtlich weglassen
9. Wiederhole Scan, um zu verifizieren, dass alle wichtigen Dateien migriert sind

**Ergebnis**: Sicherheit, dass die Migration vollständig ist.

### Verzeichnisstruktur auditieren

**Szenario**: Du hast zwei angeblich identische Deployments und möchtest verifizieren, dass sie übereinstimmen.

1. **Tools → Verzeichnisse vergleichen...**
2. Linkes Verzeichnis: `deployment_1/`
3. Rechtes Verzeichnis: `deployment_2/`
4. Klicke **Scannen**
5. Prüfe **Statistiken** - idealerweise sollten alle Dateien identisch sein
6. Aktiviere **Geänderte anzeigen**, **Nur Links anzeigen** und **Nur Rechts anzeigen**
7. Deaktiviere **Identische anzeigen**
8. Alle angezeigten Dateien zeigen Diskrepanzen zwischen Deployments an
9. Untersuche Unterschiede mit **Diff anzeigen**

**Ergebnis**: Verifizierung, dass Deployments identisch sind, oder Identifikation von Diskrepanzen.

## Tastenkürzel

| Kürzel | Aktion |
|----------|--------|
| `Ctrl+Shift+Alt+D` | Verzeichnisse vergleichen Dialog öffnen |
| `Ctrl+R` | Verzeichnisse erneut scannen (aktualisieren) |
| `Escape` | Dialog schließen |

Kontextmenü-Aktionen haben keine Kürzel, aber können per Rechtsklick auf Dateien aufgerufen werden.

## Tipps und Best Practices

### "Identische anzeigen" für große Verzeichnisse deaktivieren
Beim Vergleichen von Verzeichnissen mit tausenden Dateien reduziert das Deaktivieren von "Identische Dateien anzeigen" die Unordnung dramatisch und beschleunigt die Ansicht.

### Statistiken nutzen, um Umfang einzuschätzen
Bevor du ins Detail gehst, prüfe die Statistik-Fußzeile. Wenn du 500 geänderte Dateien siehst, weißt du, dass du ein großes Änderungsset zu überprüfen hast.

### Strategisch filtern
Aktiviere nur die Filter, die du brauchst. Zum Beispiel:
- Änderungen überprüfen? Aktiviere nur **Geänderte anzeigen**.
- Fehlende Dateien finden? Aktiviere **Nur Links anzeigen** oder **Nur Rechts anzeigen**.
- Vollständige Prüfung? Aktiviere alle Filter.

### Diff vor dem Kopieren anzeigen
Zeige immer **Diff anzeigen** vor **Nach Links/Rechts kopieren**. Stelle sicher, dass du die richtige Version kopierst!

### Kopier-Aktionen sind sofort
**Nach Links kopieren** und **Nach Rechts kopieren** werden sofort ohne Bestätigung ausgeführt. Es gibt kein Rückgängig, also sei vorsichtig!

### Relative Pfade für Repository-Verzeichnisse
Für Verzeichnisse innerhalb deines Repositories sind relative Pfade wie `src/components/` sauberer als absolute Pfade.

### Scan kann bei großen Verzeichnissen Zeit brauchen
Verzeichnisse mit tausenden Dateien können eine Minute zum Scannen brauchen. Sei geduldig - das Tool hasht jede Datei für genauen Vergleich.

### Baumansicht klappt wichtige Elemente automatisch auf
Geänderte und einzigartige Dateien werden automatisch im Baum aufgeklappt für einfachen Zugriff.

## Fehlerbehebung

### "Verzeichnis nicht gefunden" Fehler

**Problem**: PyGitMerge kann das ausgewählte Verzeichnis nicht finden.

**Lösungen**:
- Prüfe, ob der Verzeichnispfad korrekt ist
- Stelle sicher, dass das Verzeichnis nicht verschoben oder gelöscht wurde
- Für relative Pfade stelle sicher, dass sie relativ zum Repository-Root sind
- Verwende absolute Pfade beim Vergleichen von Verzeichnissen außerhalb des Repositories

### Scan ist sehr langsam

**Problem**: Das Scannen von Verzeichnissen dauert viele Minuten.

**Erklärung**: Große Verzeichnisse mit tausenden Dateien brauchen Zeit zum Hashen und Vergleichen.

**Lösungen**:
- Stelle sicher, dass du keine Verzeichnisse mit riesigen Dateien scannst (Videos, Archive)
- Erwäge, Unterverzeichnisse statt ganzer Projekt-Roots zu vergleichen
- Prüfe, ob deine Festplatte voll läuft (verlangsamt I/O)
- Schließe andere Anwendungen, die möglicherweise auf die Verzeichnisse zugreifen

### Zu viele Dateien in der Ansicht

**Problem**: Tausende Dateien machen die Baumansicht unbenutzbar.

**Lösungen**:
- Deaktiviere **Identische anzeigen**, um übereinstimmende Dateien auszublenden
- Aktiviere nur bestimmte Filter (**Geänderte anzeigen** reicht normalerweise)
- Erwäge, kleinere Unterverzeichnisse zu vergleichen

### Kopieren funktioniert nicht

**Problem**: "Nach Links kopieren" oder "Nach Rechts kopieren" schlägt mit Berechtigungsfehler fehl.

**Lösungen**:
- Stelle sicher, dass du Schreibrechte im Zielverzeichnis hast
- Prüfe, ob Dateien schreibgeschützt oder von einer anderen Anwendung gesperrt sind
- Unter Windows versuche, PyGitMerge als Administrator auszuführen
- Überprüfe ausreichenden Speicherplatz im Zielverzeichnis

### Dateien zeigen Geändert, sehen aber identisch aus

**Problem**: Dateien sind als **Geändert** markiert, aber wenn du Diff anzeigst, sehen sie gleich aus.

**Mögliche Ursachen:**
- Zeilenende-Unterschiede (CRLF vs LF)
- Abschließende Whitespace-Unterschiede
- Unsichtbare Zeichen (BOM, Null-Breite-Leerzeichen)

**Lösungen**:
- Verwende **Diff anzeigen** mit aktiviertem **Whitespace normalisieren**
- Prüfe Zeilenende-Einstellungen in deinem Editor
- Verwende bei Bedarf einen Hex-Editor, um unsichtbare Zeichen zu sehen

### Nur einige Dateien erscheinen nach dem Scan

**Problem**: Du weißt, dass mehr Dateien vorhanden sind, aber sie werden nicht angezeigt.

**Lösungen**:
- Prüfe deine Filtereinstellungen - einige Filter könnten deaktiviert sein
- Stelle sicher, dass Filter korrekt eingestellt sind (aktiviere die, die du brauchst)
- Versuche **Identische anzeigen**, falls Dateien gleich sind (sie sind standardmäßig ausgeblendet)
- Scanne erneut (`Ctrl+R`), um die Ansicht zu aktualisieren

## Verwandte Funktionen

- [Dateien vergleichen](file-compare.md) - Einzelne Dateien mit Vorverarbeitungsoptionen vergleichen
- [Dateien zusammenführen](merge-files.md) - Zwei Dateien zusammenführen
- [Changes-Ansicht](changes-view.md) - Sehen, was sich im Arbeitsverzeichnis geändert hat
- [History](history.md) - Dateihistorie über Commits durchsuchen

## Zusätzliche Ressourcen

- Siehe [Einstellungen](settings.md) für Vergleichsverhalten-Konfiguration
- Erfahre mehr über [Git-Befehle](git-commands.md) für Branch-Operationen
- Erkunde [Git Worktrees](https://git-scm.com/docs/git-worktree) zum Vergleichen von Branches
