# PyGitMerge – Tutorial Teil 1: Grundlagen

Diese Anleitung führt Sie Schritt für Schritt durch die ersten Übungen mit PyGitMerge. Am Ende haben Sie Ihren ersten Commit gemacht, einen Branch gemergt, einen Merge-Konflikt gelöst und im Team gearbeitet.

**Voraussetzung:** PyGitMerge ist installiert und startet ([Windows](GETTING_STARTED_WINDOWS.md) | [Linux](GETTING_STARTED_LINUX.md))
**Zeitaufwand:** ca. 30 Minuten (3 Übungen)

---

## Teil 1: Erster Start und Training vorbereiten (2 Minuten)

Beim ersten Start erscheint ein Dialog:

> **"Willkommen bei PyGitMerge! Möchten Sie Training-Repos erstellen?"**

### 1.1 Training-Repos erstellen

1. Klicken Sie auf **Training-Repos erstellen**
2. Wählen Sie einen Speicherort (z.B. einen Ordner in Ihrem Benutzerverzeichnis)
3. Übungs-Repositories werden automatisch erstellt:

   **Teil 1 – Grundlagen:**
   - **01-Grundlagen** – Dateien ansehen, ändern und committen
   - **02-Branches** – Branches wechseln, mergen und Konflikte lösen
   - **03-Teamarbeit** – Pull und Push mit einem simulierten Team

   **Teil 2 – Fortgeschritten:**
   - **04-Rebase** – Branch aktualisieren ohne Merge-Commit
   - **05-Cherry-Pick** – Einzelne Commits von anderen Branches holen

### 1.2 Erstes Repo öffnet sich automatisch

Das Repo "01-Grundlagen" wird automatisch geöffnet. Es erscheint die **Onboarding-Tour** – ein geführter Rundgang durch die Oberfläche.

**Klicken Sie sich durch die Tour** – sie zeigt Ihnen die wichtigsten Bereiche:
- **Toolbar** oben – Buttons für die häufigsten Aktionen
- **Branches-Panel** links – Ihre Branches anzeigen und wechseln
- **Tabs in der Mitte** – Änderungen, Verlauf und Dateien
- **Statusleiste** unten – Aktueller Branch und Repository-Pfad

---

## Teil 2: Übung 1 – "Mein erster Commit" (10 Minuten)

In dieser Übung lernen Sie den grundlegenden Git-Workflow: Eine Datei ändern, die Änderung stagen und committen.

### 2.1 Dateien durchstöbern

1. Klicken Sie auf den Tab **Dateien** (oder drücken Sie `Ctrl+3`)
2. Sie sehen die Verzeichnisstruktur des Projekts – klicken Sie sich durch die Ordner
3. Das Projekt enthält verschiedene Dateitypen: Markdown, YAML, JSON, HTML, CSS, Python, Shell-Scripts und CSV-Dateien

### 2.2 Commit-Verlauf ansehen

1. Klicken Sie auf den Tab **Verlauf** (oder `Ctrl+1`)
2. Sie sehen 12 Commits mit dem Verlauf des Projekts
3. Klicken Sie auf einzelne Commits – rechts sehen Sie die Details und geänderten Dateien

### 2.3 Eine Datei ändern

Sie haben zwei Möglichkeiten, eine Datei zu ändern:

**Variante A: Mit einem externen Editor**

1. Öffnen Sie Ihren Dateimanager und navigieren Sie zum Repo-Ordner (`.../PyGitMerge-Training/01-Grundlagen`)
2. Öffnen Sie die Datei **`README.md`** mit einem Texteditor Ihrer Wahl
3. Fügen Sie am Ende eine neue Zeile hinzu, z.B.:

```
## Meine Notizen

Das ist mein erster Test mit PyGitMerge!
```

4. Speichern und schließen Sie die Datei

**Variante B: Direkt in PyGitMerge**

1. Klicken Sie auf den Tab **Dateien** (oder `Ctrl+3`)
2. Klicken Sie auf **`README.md`** in der Dateiliste
3. Der Inhalt erscheint rechts im **Editor** – bearbeiten Sie die Datei direkt
4. Klicken Sie auf **Speichern** (oder `Ctrl+S`), um die Änderung zu sichern

### 2.4 Änderung in PyGitMerge sehen

1. Falls Sie **Variante A** (externen Editor) genutzt haben: Klicken Sie auf den **Aktualisieren**-Button (oben rechts) oder drücken Sie `F5`, damit PyGitMerge die externe Änderung erkennt. Bei **Variante B** ist das nicht nötig – das Speichern löst die Aktualisierung automatisch aus.
2. Klicken Sie auf den Tab **Änderungen** (oder `Ctrl+2`)
3. Sie sehen: `README.md` ist als **geändert** markiert
4. Klicken Sie auf die Datei – rechts erscheint der **Diff**: Ihre Änderung ist grün hervorgehoben

### 2.5 Datei stagen

1. **Doppelklicken** Sie auf `README.md` in der Änderungsliste (oder: Datei auswählen und auf **Ausgewählte stagen** klicken)
2. Die Datei wandert in den Bereich "Gestagte Änderungen" (Staged)

> **Was bedeutet "Stagen"?** Sie wählen damit aus, welche Änderungen in den nächsten Commit aufgenommen werden. So können Sie auch nur einen Teil Ihrer Änderungen committen.

### 2.6 Commit erstellen

1. Schreiben Sie eine **Commit-Nachricht** in das Textfeld, z.B.: `Meine Notizen zum README hinzugefügt`
2. Klicken Sie auf den **Commit**-Button

### 2.7 Ergebnis prüfen

1. Wechseln Sie zum Tab **Verlauf** (`Ctrl+1`)
2. Ganz oben sehen Sie Ihren neuen Commit!

**Herzlichen Glückwunsch – Sie haben Ihren ersten Commit gemacht!**

> **Hinweis:** Im normalen Arbeitsalltag würde jetzt ein **Push** folgen, um den Commit auf den Git-Server hochzuladen und mit dem Team zu teilen. Die Training-Repos in dieser Übung sind aber nicht mit einem Server verbunden – Push lernen Sie in Übung 3 (Teamarbeit).

---

## Teil 3: Übung 2 – "Branches und Merge" (15 Minuten)

In dieser Übung lernen Sie, wie Branches funktionieren und wie Sie einen Merge-Konflikt lösen.

### 3.1 Zweites Repo öffnen

1. **Datei → Repository öffnen** (oder `Ctrl+O`)
2. Navigieren Sie zu `.../PyGitMerge-Training/02-Branches`
3. Klicken Sie auf **Ordner auswählen**

### 3.2 Branches ansehen

Schauen Sie in das **Branches-Panel** auf der linken Seite. Sie sehen drei Branches:
- **main** (aktiv, fett markiert) – der Hauptbranch
- **feature/neues-kapitel** – ein Kollege hat ein neues Kapitel geschrieben
- **feature/gleichzeitige-aenderung** – ein Kollege hat die gleiche Datei bearbeitet

### 3.3 Zwischen Branches wechseln

1. **Doppelklicken** Sie auf `feature/neues-kapitel`
2. Beobachten Sie den **Dateien-Tab**: Es ist eine neue Datei `kapitel/04-sicherheit.md` aufgetaucht!
3. **Doppelklicken** Sie auf `main`, um zurückzuwechseln
4. Die Datei ist wieder verschwunden – jeder Branch hat seinen eigenen Stand

### 3.4 Sauberer Merge (ohne Konflikt)

Jetzt mergen wir den Branch `feature/neues-kapitel` in `main`:

1. Stellen Sie sicher, dass Sie auf dem Branch **main** sind (Statusleiste unten prüfen)
2. **Rechtsklick** auf `feature/neues-kapitel` im Branches-Panel
3. Wählen Sie **Merge in aktuellen Branch**
4. Bestätigen Sie den Merge

**Ergebnis:** Der Merge ist erfolgreich! Im Verlauf sehen Sie einen neuen Merge-Commit. Das neue Kapitel 4 ist jetzt auch auf `main` vorhanden. Gehen Sie auf "Dateien" (CTRL+3) und schauen in den Ordner Kapitel. Dort sehen Sie die Datei für Kapitel 4

**Ihr erster Merge – geschafft!**

### 3.5 Merge mit Konflikt

Jetzt wird es spannend: Auf `main` wurde die Datei `kapitel/02-arbeitsweise.md` geändert (Review-Frist und Meeting-Regeln). Der Branch `feature/gleichzeitige-aenderung` hat **dieselbe Datei an denselben Stellen** anders geändert – das erzeugt einen Konflikt.

1. **Rechtsklick** auf `feature/gleichzeitige-aenderung` im Branches-Panel
2. Wählen Sie **Merge in aktuellen Branch**
3. Es erscheint eine Meldung: **Merge-Konflikte erkannt!**

### 3.6 Konflikte im Überblick – das Merge-Resolution-Fenster

Es öffnet sich das **Merge-Resolution-Fenster**. Hier sehen Sie auf einen Blick:

- **Links:** Eine Liste aller Dateien mit Konflikten (in diesem Fall eine Datei)
- **Rechts:** Eine farbige Vorschau der Änderungen (Unified Diff)
  - Grün = hinzugefügte Zeilen (eingehende Version)
  - Rot = entfernte Zeilen (Ihre Version)

**So gehen Sie vor:**
1. Klicken Sie auf eine Datei in der Liste – rechts erscheint die Diff-Vorschau
2. Öffnen Sie den 3-Wege-Editor auf einem der drei Wege:
   - **Doppelklicken** Sie auf die Datei in der Konfliktliste
   - Klicken Sie auf den Button **Anzeigen / Auflösen – Merge-Editor öffnen** unter der Konfliktliste
   - Klicken Sie auf **Merge-Editor öffnen** oben rechts in der Diff-Vorschau

> **Tipp:** Bei mehreren Konflikten ist dieses Fenster besonders hilfreich – Sie sehen sofort, welche Dateien noch offen sind (Ungelöst) und welche bereits erledigt (Gelöst).

### 3.7 Merge-Konflikt lösen – der 3-Wege-Editor

Der **Merge-Editor** zeigt drei Bereiche:

| Links | Mitte | Rechts |
|-------|-------|--------|
| **Ihre Version** (main) | **Ergebnis** (was gespeichert wird) | **Eingehende Version** (feature-Branch) |

Die Konfliktstellen sind farbig markiert. Für jede Stelle können Sie:

- **Links übernehmen** – Ihre Version behalten
- **Rechts übernehmen** – Die eingehende Version nutzen
- **Beide übernehmen** – Beide Versionen zusammenfügen
- **Manuell bearbeiten** – Im mittleren Bereich direkt tippen

**Probieren Sie es aus:**
1. Klicken Sie bei einer Konfliktstelle auf den Button, der Ihnen am sinnvollsten erscheint
2. Wiederholen Sie das für alle Konfliktstellen
3. Klicken Sie auf **Speichern** (oder `Ctrl+S`)

### 3.8 Merge abschließen

Zurück im Merge-Resolution-Fenster sehen Sie, dass die Datei jetzt als **Gelöst** markiert ist. Wenn alle Konflikte gelöst sind:

1. Klicken Sie auf **Merge abschließen** (der grüne Button unten rechts)
2. Bestätigen Sie die Erstellung des Merge-Commits

**Sie haben gerade einen Merge-Konflikt gelöst – die Königsdisziplin!**

---

## Teil 4: Übung 3 – "Im Team arbeiten" (10 Minuten)

In dieser Übung lernen Sie den Team-Workflow: Änderungen vom Server holen (Pull) und eigene Änderungen hochladen (Push).

### 4.1 Drittes Repo öffnen

1. **Datei → Repository öffnen** (oder `Ctrl+O`)
2. Navigieren Sie zu `.../PyGitMerge-Training/03-Teamarbeit/lokal`
3. **Wichtig:** Öffnen Sie den Unterordner **`lokal`**, nicht den übergeordneten Ordner!

### 4.2 Neue Änderungen holen (Pull)

Ihre "Kollegen" (simuliert) haben bereits neue Commits erstellt, die Sie noch nicht haben.

1. Schauen Sie sich im **Verlauf-Tab** die dort befindlichen Commits an
2. Klicken Sie auf **Pull** in der Toolbar (oder `Ctrl+Shift+L`)
3. Warten Sie kurz
4. Im **Verlauf-Tab** sehen Sie jetzt neue Commits:
   - *"Status aktualisiert: Dokumentation fertig, Tests gestartet"* (von Max Muster)
   - *"Testplan hinzugefügt"* (von Lisa Schmidt)

**So kommen im echten Projekt die Änderungen Ihrer Kollegen zu Ihnen!**

### 4.3 Eigene Änderung machen und committen

**Variante A: Mit einem externen Editor**
1. Öffnen Sie die Datei `projekt/notizen.md` im Texteditor
2. Fügen Sie eine neue Entscheidung hinzu, z.B.:

```
- Tägliche Stand-up Meetings eingeführt (Mehrheitsentscheid)
```

3. Speichern, zurück zu PyGitMerge
4. Klicken Sie auf den **Aktualisieren**-Button (oben rechts) oder drücken Sie `F5`, damit PyGitMerge die externe Änderung erkennt.
5. Im **Änderungen-Tab**: Datei stagen (Doppel-Click)
6. Commit-Nachricht: `Neue Entscheidung dokumentiert`
7. **Commit** klicken
8. Es erscheint ein Dialog: **"Commit erstellt – Jetzt pushen?"** – Klicken Sie auf **Nein**, um den Push erst einmal aufzuschieben. Wir wollen uns den Commit vorher noch anschauen.

**Variante B: Direkt in PyGitMerge**

1. Klicken Sie auf den Tab **Dateien** (oder `Ctrl+3`)
2. Wählen Sie die Datei `projekt/notizen.md` in der Dateiliste
3. Der Inhalt erscheint rechts im **Editor** – bearbeiten Sie die Datei direkt

```
- Tägliche Stand-up Meetings eingeführt (Mehrheitsentscheid)
```

4. Klicken Sie auf **Speichern** (oder `Ctrl+S`), um die Änderung zu sichern
5. Im **Änderungen-Tab**: Datei stagen (Doppel-Click)
6. Commit-Nachricht: `Neue Entscheidung dokumentiert`
7. **Commit** klicken
8. Es erscheint ein Dialog: **"Commit erstellt – Jetzt pushen?"** – Klicken Sie auf **Nein**, um den Push erst einmal aufzuschieben. Wir wollen uns den Commit vorher noch anschauen.

### 4.4 Ungepushten Commit erkennen

1. Wechseln Sie zum Tab **Verlauf** (`Ctrl+1`)
2. Ganz oben sehen Sie Ihren neuen Commit – er ist **farbig hinterlegt**, um ihn von bereits gepushten Commits zu unterscheiden
3. Außerdem zeigt die SHA-Spalte einen **Pfeil** vor der Commit-ID – das bedeutet: "Dieser Commit ist noch nicht auf dem Server"

> **So erkennen Sie immer auf einen Blick**, welche Ihrer Änderungen noch lokal sind und noch geteilt werden müssen.

### 4.5 Eigene Arbeit teilen (Push)

Jetzt pushen wir den Commit zum Server. Dafür gibt es mehrere Wege:

- **Toolbar:** Klicken Sie auf **Push** (oder `Ctrl+Shift+P`)
- **Kontextmenü:** Rechtsklick auf den ungepushten Commit im Verlauf → **Push**

Ihr Commit wird zum "Server" (dem simulierten Remote) hochgeladen. Schauen Sie danach nochmal in den **Verlauf** – die farbige Hervorhebung und der Pfeil sind verschwunden, der Commit ist jetzt synchronisiert.

**Glückwunsch – Sie beherrschen jetzt den täglichen Team-Workflow!**

---

## Teil 5: Nächste Schritte

Sie kennen jetzt die wichtigsten Git-Operationen. Hier sind Ihre nächsten Schritte:

### Einstellungen anpassen

Öffnen Sie die Einstellungen mit `Ctrl+,`:
- **Name und E-Mail** eintragen (wird bei Ihren Commits angezeigt)
- **Theme** wählen: System, Light, Warm Light, Dark oder Midnight
- **Sprache** auf Deutsch stellen (falls nicht bereits)

### Eigenes Projekt-Repository öffnen

1. **Datei → Repository öffnen** → Ihr Projektverzeichnis auswählen
2. Oder: **Datei → Repository klonen** → Repository-URL eingeben

### Täglicher Workflow

```
Pull → Arbeiten → Stage → Commit → Push
```

1. **Morgens:** Pull ausführen (neueste Änderungen holen)
2. **Tagsüber:** An Ihren Dateien arbeiten
3. **Regelmäßig:** Änderungen stagen und committen
4. **Abends:** Push ausführen (Arbeit mit dem Team teilen)

### Bereit für mehr? Tutorial Teil 2

Wenn Sie die Grundlagen beherrschen, lernen Sie in **[Tutorial Teil 2: Fortgeschritten](TUTORIAL_PART2_INTERMEDIATE.md)** drei weitere wichtige Werkzeuge:

- **Rebase** – Branch aktualisieren ohne Merge-Commit
- **Cherry-Pick** – Einzelnen Commit von einem anderen Branch holen
- **Merge vs. Rebase vs. Cherry-Pick** – Wann welches Werkzeug?

Die Training-Repos 04-Rebase und 05-Cherry-Pick wurden bereits mit erstellt.

### Hilfe im Programm

- **`F1`** – Öffnet die eingebaute Hilfe mit Anleitungen zu allen Funktionen
- **`F9`** – Öffnet den Assistenten – stellen Sie ihm Fragen zu Git auf Deutsch!

### Wichtige Tastenkürzel

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+O` | Repository öffnen |
| `Ctrl+1` / `2` / `3` | Tab Verlauf / Änderungen / Dateien |
| `Ctrl+Enter` | Commit erstellen |
| `Ctrl+Shift+L` | Pull |
| `Ctrl+Shift+P` | Push |
| `Ctrl+,` | Einstellungen |
| `F5` | Ansicht aktualisieren |
| `F1` | Hilfe |
