# PyGitMerge Tutorial

Willkommen beim PyGitMerge-Tutorial! Diese Anleitung führt dich durch alle wesentlichen Git-Operationen mit unserer grafischen Oberfläche.

> **Hinweis:** Dieses Tutorial wurde automatisch mit echten Screenshots von PyGitMerge erstellt. Falls etwas in deiner Version anders aussieht, wurde die Oberfläche möglicherweise aktualisiert.

## Was du lernen wirst

Am Ende dieses Tutorials wirst du wissen, wie du:

- [Repository öffnen](#1-repository-offnen)
- [Die Oberfläche verstehen](#2-die-oberflache-verstehen)
- [Deinen ersten Commit erstellen](#3-deinen-ersten-commit-erstellen)
- [Mit Branches arbeiten](#4-mit-branches-arbeiten)
- [Änderungen in einem Branch vornehmen](#5-anderungen-in-einem-branch-vornehmen)
- [Branches mergen](#6-branches-mergen)
- [Merge-Konflikte lösen](#7-merge-konflikte-losen)
- [Rebasen](#8-rebasen)
- [Mit Tags arbeiten](#9-mit-tags-arbeiten)
- [Stash verwenden](#10-stash-verwenden)
- [Historie erkunden](#11-historie-erkunden)
- [Zusammenfassung](#12-zusammenfassung)

## Voraussetzungen

- PyGitMerge installiert und gestartet
- Grundlegendes Verständnis von Git (siehe [Was ist Git?](../concepts/what-is-git.md))

---

## 1. Repository öffnen

Der erste Schritt ist das Öffnen eines Git-Repositorys in PyGitMerge. Du kannst ein bestehendes Repository öffnen oder eines von einer Remote-URL klonen.

### Schritt 1: PyGitMerge starten

Beim ersten Öffnen von PyGitMerge siehst du ein leeres Fenster. Um ein Repository zu öffnen, gehe zu **Datei → Repository öffnen** oder drücke **Ctrl+O**.

![PyGitMerge starten](images/01_empty_window.png)

### Schritt 2: Repository geöffnet

Nach Auswahl deines Repository-Ordners lädt PyGitMerge das Repository. Der Fenstertitel zeigt den Repository-Namen, und du siehst deine Branches im linken Panel.

![Repository geöffnet](images/02_repository_opened.png)

> **Tipps:**
> - Zuletzt verwendete Repositories erscheinen unter Datei → Zuletzt verwendet
> - Du kannst auch einen Ordner per Drag & Drop auf das Fenster ziehen


## 2. Die Oberfläche verstehen

Erkunden wir die PyGitMerge-Oberfläche. Das Verständnis dieser Bereiche hilft dir, effizient mit Git zu arbeiten.

### Schritt 1: Hauptfensterbereiche

Das PyGitMerge-Fenster ist in mehrere Bereiche unterteilt:

1. **Menüleiste** - Zugriff auf alle Funktionen und Einstellungen
2. **Werkzeugleiste** - Schnellzugriff auf häufige Aktionen (Fetch, Pull, Push, etc.)
3. **Branch-Panel** - Branches und Tags anzeigen und verwalten
4. **Hauptinhaltsbereich** - Zeigt Änderungen, Dateien oder Historie je nach ausgewähltem Tab
5. **Statusleiste** - Zeigt aktuellen Branch und Repository-Status

![Hauptfensterbereiche](images/03_ui_overview.png)

### Schritt 2: Änderungen-Tab

Der **Änderungen**-Tab zeigt geänderte Dateien in deinem Arbeitsverzeichnis. Hier stagst du Dateien und erstellst Commits. Aktuell ist er leer, da wir noch keine Änderungen vorgenommen haben.

![Änderungen-Tab](images/04_changes_tab.png)

### Schritt 3: Verlauf-Tab

Der **Verlauf**-Tab zeigt alle Commits im Repository. Du siehst Commit-Nachricht, Autor und Datum für jeden Commit. Klicke auf einen Commit, um Details und geänderte Dateien zu sehen.

![Verlauf-Tab](images/05_history_tab.png)

> **Tipps:**
> - Doppelklicke auf eine Datei in den Commit-Details, um den Diff zu sehen
> - Rechtsklick auf einen Commit zeigt Optionen wie Cherry-pick oder Revert


## 3. Deinen ersten Commit erstellen

Ein Commit ist ein Snapshot deines Projekts zu einem bestimmten Zeitpunkt. Erstellen wir eine neue Datei und committen sie ins Repository.

### Schritt 1: Neue Datei erkannt

Nach dem Erstellen von `hello.py` erkennt PyGitMerge sie als neue ungetrackte Datei. Die Datei erscheint im Bereich **Ungestagete Änderungen** mit einem grünen 'A' (für Added).

![Neue Datei erkannt](images/06_new_file_unstaged.png)

### Schritt 2: Datei stagen

Klicke auf den **+**-Button neben der Datei (oder wähle sie aus und drücke **Ctrl+A**), um sie zu stagen. Gestagete Dateien werden in den Bereich **Gestagete Änderungen** verschoben und sind im nächsten Commit enthalten.

![Datei stagen](images/07_file_staged.png)

> **Tipps:**
> - Mit 'Alle stagen' kannst du alle Dateien auf einmal stagen
> - Doppelklicke auf eine Datei, um zu sehen, was sich geändert hat

### Schritt 3: Commit erstellt

Nach Eingabe einer Commit-Nachricht und Klick auf **Commit** werden deine Änderungen gespeichert. Der Verlauf-Tab zeigt nun deinen neuen Commit ganz oben.

![Commit erstellt](images/08_commit_created.png)

> **Tipps:**
> - Schreibe aussagekräftige Commit-Nachrichten, die beschreiben WARUM du die Änderung gemacht hast
> - Die erste Zeile sollte eine kurze Zusammenfassung sein (50 Zeichen oder weniger)


## 4. Mit Branches arbeiten

Branches ermöglichen es, an verschiedenen Features oder Fixes isoliert zu arbeiten. Der Main-Branch (meist 'main' genannt) enthält deinen stabilen Code.

### Schritt 1: Branch-Panel

Das Branch-Panel auf der linken Seite zeigt alle lokalen und Remote-Branches. Der aktuelle Branch ist hervorgehoben. Rechtsklick zeigt verfügbare Aktionen.

![Branch-Panel](images/09_branch_panel.png)

### Schritt 2: Neuen Branch erstellen

Rechtsklicke im Branch-Panel und wähle **Branch erstellen**. Gib einen beschreibenden Namen wie `feature/add-goodbye` ein. Der neue Branch wird erstellt und automatisch ausgecheckt.

![Neuen Branch erstellen](images/10_new_branch_created.png)

> **Tipps:**
> - Verwende Präfixe wie feature/, bugfix/, hotfix/ zur Organisation
> - Branch-Namen dürfen keine Leerzeichen enthalten - verwende Bindestriche


## 5. Änderungen in einem Branch vornehmen

Nehmen wir nun Änderungen in unserem Feature-Branch vor, wechseln dann zurück zu Main und machen dort andere Änderungen.

### Schritt 1: Commit im Feature-Branch

Wir haben `goodbye.py` hinzugefügt und in unseren Feature-Branch committet. Dieser Commit existiert nur im Branch `feature/add-goodbye`.

![Commit im Feature-Branch](images/11_feature_branch_commit.png)

### Schritt 2: Zurück zu Main wechseln

Doppelklicke auf **main** im Branch-Panel, um den Branch zu wechseln. Beachte, dass `goodbye.py` verschwindet - sie existiert nur im Feature-Branch!

![Zurück zu Main wechseln](images/12_switched_to_main.png)

> **Tipps:**
> - Committe oder stashe immer deine Änderungen bevor du Branches wechselst
> - PyGitMerge warnt dich, wenn du uncommittete Änderungen hast

### Schritt 3: Andere Änderungen in Main

Wir haben `main.py` im Main-Branch aktualisiert. Jetzt haben sich die beiden Branches divergiert - jeder hat Änderungen, die der andere nicht hat.

![Andere Änderungen in Main](images/13_main_branch_commit.png)


## 6. Branches mergen

Wenn dein Feature fertig ist, merge es in den Main-Branch. Dies kombiniert die Änderungen aus beiden Branches.

### Schritt 1: Merge starten

Stell sicher, dass du auf dem **main**-Branch bist (der Branch, IN den du mergen willst). Rechtsklicke auf **feature/add-goodbye** und wähle **In main mergen**.

![Merge starten](images/14_before_merge.png)

### Schritt 2: Merge abgeschlossen

Der Merge war erfolgreich! Die Historie zeigt nun den Merge-Commit, der beide Branches kombiniert. Beachte, wie der Graph die Branches zusammenführt.

![Merge abgeschlossen](images/15_after_merge.png)

> **Tipps:**
> - Der Merge-Commit hat zwei Parent-Commits - einen von jedem Branch
> - Du kannst den Feature-Branch nach dem Merge löschen


## 7. Merge-Konflikte lösen

Manchmal kann Git Änderungen nicht automatisch mergen, weil beide Branches dieselben Zeilen geändert haben. Dies nennt man einen Merge-Konflikt.

### Schritt 1: Konfligierende Änderungen

Wir haben eine Situation erstellt, in der beide Branches die `greet()`-Funktion in `utils.py` unterschiedlich geändert haben. Beim Merge weiß Git nicht, welche Version behalten werden soll.

![Konfligierende Änderungen](images/16_before_conflict_merge.png)

### Schritt 2: Konflikt erkannt

PyGitMerge zeigt die Konflikt-Datei im Änderungen-Tab mit einem speziellen Konflikt-Indikator. Die Datei enthält Konflikt-Marker, die beide Versionen des konfliktierenden Codes zeigen.

![Konflikt erkannt](images/17_merge_conflict_detected.png)

### Schritt 3: Konflikt lösen

Um den Konflikt zu lösen:

1. Doppelklicke auf die Konflikt-Datei, um den **Merge-Editor** zu öffnen
2. Der Editor zeigt drei Panels: **Ours** (main), **Base** (gemeinsamer Vorgänger) und **Theirs** (feature)
3. Wähle mit den **Accept**-Buttons, welche Änderungen behalten werden sollen
4. Oder bearbeite das Ergebnis manuell im unteren Panel
5. Klicke auf **Speichern**, wenn fertig

![Konflikt lösen](images/18_conflict_in_changes.png)

> **Tipps:**
> - Verwende Tastaturkürzel: Alt+1 (Ours), Alt+2 (Theirs), Alt+3 (Both)
> - Alt+Up/Down navigiert zwischen Konflikten

### Schritt 4: Konflikt gelöst

Nach dem Lösen aller Konflikte und dem Committen ist der Merge abgeschlossen. Die Historie zeigt den Merge-Commit, und die Änderungen beider Branches sind nun in Main kombiniert.

![Konflikt gelöst](images/19_conflict_resolved.png)


## 8. Rebasen

Rebase ist eine Alternative zum Merge, die eine lineare Historie erstellt. Es 'spielt' deine Commits auf einem anderen Branch 'ab'.

### Schritt 1: Vor dem Rebase

Wir haben einen Feature-Branch mit zwei Commits. Wir wollen ihn auf Main rebasen, um eine sauberere, lineare Historie zu erstellen.

![Vor dem Rebase](images/20_before_rebase.png)

### Schritt 2: Rebase starten

Rechtsklicke auf den Ziel-Branch (main) und wähle **Aktuellen Branch hierauf rebasen**. Dies spielt deine Feature-Branch-Commits auf Main ab.

![Rebase starten](images/21_rebase_menu.png)

> **Tipps:**
> - Rebase niemals Commits, die bereits zu einem gemeinsamen Remote gepusht wurden
> - Rebase erstellt neue Commit-Hashes - die Commits werden neu erstellt

### Schritt 3: Rebase abgeschlossen

Nach dem Rebase erscheinen die Commits so, als wären sie direkt auf Main gemacht worden. Dies erstellt eine sauberere, lineare Historie ohne Merge-Commits.

![Rebase abgeschlossen](images/22_after_rebase.png)


## 9. Mit Tags arbeiten

Tags markieren bestimmte Punkte in der Historie, typischerweise für Release-Versionen wie v1.0.0 oder v2.1.0.

### Schritt 1: Tags im Branch-Panel

Tags erscheinen im Branch-Panel unter den Branches. Rechtsklick ermöglicht das Erstellen neuer Tags oder die Verwaltung bestehender.

![Tags im Branch-Panel](images/23_tags_section.png)

### Schritt 2: Tag erstellen

Rechtsklicke im Tags-Bereich und wähle **Tag erstellen**. Gib einen Namen (wie `v1.0.0`) und optional eine Nachricht ein. Der Tag erscheint nun in der Liste.

![Tag erstellen](images/24_tag_created.png)

> **Tipps:**
> - Verwende Semantic Versioning: MAJOR.MINOR.PATCH
> - Annotierte Tags (mit Nachrichten) werden für Releases empfohlen


## 10. Stash verwenden

Stash ermöglicht das temporäre Speichern von uncommitteten Änderungen, um Branches zu wechseln, etwas anderes zu tun, und dann zurückzukehren und deine Arbeit wiederherzustellen.

### Schritt 1: Uncommittete Änderungen

Du arbeitest an etwas, musst aber dringend den Branch wechseln. Du willst unfertige Arbeit nicht committen, aber auch nicht verlieren.

![Uncommittete Änderungen](images/25_uncommitted_changes.png)

### Schritt 2: Änderungen stashen

Gehe zu **Git → Stash** (oder drücke **Ctrl+Shift+S**). Gib optional eine Nachricht ein, die beschreibt, woran du gearbeitet hast, und klicke auf **Stash**.

![Änderungen stashen](images/26_stash_menu.png)

### Schritt 3: Änderungen gestasht

Dein Arbeitsverzeichnis ist jetzt sauber - die Änderungen sind sicher im Stash gespeichert. Du kannst nun frei Branches wechseln.

![Änderungen gestasht](images/27_after_stash.png)

> **Tipps:**
> - Du kannst mehrere Stashes haben
> - Verwende 'Stash → Apply', um Änderungen wiederherzustellen und den Stash zu behalten
> - Verwende 'Stash → Pop', um wiederherzustellen und den Stash zu entfernen


## 11. Historie erkunden

Die Verlaufsansicht ermöglicht das Durchsuchen aller Commits, Vergleichen von Änderungen und Verstehen der Projektentwicklung.

### Schritt 1: Commits durchsuchen

Der Verlauf-Tab zeigt alle Commits mit Nachricht, Autor und Datum. Klicke auf einen Commit, um Details und geänderte Dateien zu sehen.

![Commits durchsuchen](images/28_history_overview.png)

### Schritt 2: Commit-Details anzeigen

Wenn du einen Commit auswählst, zeigt das Detail-Panel die vollständige Commit-Nachricht, Autor-Informationen und eine Liste aller geänderten Dateien.

![Commit-Details anzeigen](images/29_commit_details.png)

> **Tipps:**
> - Doppelklicke auf eine Datei, um den Diff zu sehen
> - Rechtsklick auf einen Commit zeigt Aktionen wie Cherry-pick oder Revert

### Schritt 3: Commits vergleichen

Um zwei Commits zu vergleichen, wähle beide mit **Ctrl+Click** aus, dann Rechtsklick und **Vergleichen**. Dies zeigt alle Unterschiede zwischen diesen beiden Punkten.

![Commits vergleichen](images/30_compare_commits.png)


## 12. Zusammenfassung

Herzlichen Glückwunsch! Du hast die wesentlichen Git-Operationen mit PyGitMerge gelernt.

### Schritt 1: Was du gelernt hast

In diesem Tutorial hast du gelernt:

- **Repositories öffnen** und die Oberfläche navigieren
- **Commits erstellen** durch Stagen und Committen von Änderungen
- **Mit Branches arbeiten** - erstellen, wechseln und löschen
- **Branches mergen** und Konflikte lösen
- **Rebase verwenden** für eine sauberere Historie
- **Tags erstellen** für Releases
- **Stash verwenden** zum temporären Speichern von Arbeit
- **Historie erkunden** und Commits vergleichen

Übe diese Fähigkeiten weiter, und Git wird zur Selbstverständlichkeit!

![Was du gelernt hast](images/31_final_state.png)


---

## Nächste Schritte

Herzlichen Glückwunsch! Du hast das PyGitMerge-Tutorial abgeschlossen. Hier sind einige Ressourcen zum Weiterlernen:

- [Tastaturkürzel](../keyboard-shortcuts.md) - Beschleunige deinen Workflow
- [Branch-Verwaltung](../features/branches.md) - Fortgeschrittenes Branching
- [Merge-Editor](../features/merge-editor.md) - Details zur Konfliktlösung

*Viel Erfolg beim Programmieren mit PyGitMerge!*
