# PyGitMerge – Tutorial Teil 2: Fortgeschritten

Dieses Tutorial baut auf [Teil 1 (Grundlagen)](TUTORIAL_PART1_INTRODUCTION.md) auf. Sie kennen bereits Commit, Branch, Merge, Pull und Push. Jetzt lernen Sie drei Werkzeuge kennen, die erfahrene Git-Nutzer täglich einsetzen – und vor allem: **wann Sie welches Werkzeug nutzen**.

**Voraussetzung:** Tutorial Teil 1 abgeschlossen
**Zeitaufwand:** ca. 35 Minuten (2 Übungen + 1 Wissensteil)

---

## Teil 4: Übung 4 – "Rebase: Branch aktualisieren" (15 Minuten)

In dieser Übung lernen Sie, wie Sie einen Feature-Branch mit Rebase auf den neuesten Stand bringen – ohne Merge-Commit.

### Was ist Rebase?

Stellen Sie sich vor: Sie arbeiten an einem Feature-Branch, aber in der Zwischenzeit hat ein Kollege neue Commits auf `main` gemacht. Ihr Branch ist jetzt "veraltet". Sie haben zwei Möglichkeiten:

- **Merge** (kennen Sie schon): Erzeugt einen Merge-Commit. Der Verlauf zeigt eine Gabelung.
- **Rebase** (neu!): "Verpflanzt" Ihre Commits ans Ende von `main`. Der Verlauf bleibt linear – als hätten Sie erst nach dem Kollegen angefangen.

### 4.1 Repo 04-Rebase öffnen

1. **Datei → Repository öffnen** (oder `Ctrl+O`)
2. Navigieren Sie zu `.../PyGitMerge-Training/04-Rebase`
3. Klicken Sie auf **Ordner auswählen**

### 4.2 Situation verstehen

Schauen Sie sich den **Verlauf-Tab** (`Ctrl+1`) an. Sie sehen:

- **main** hat seit der Erstellung des Feature-Branches drei neue Commits bekommen:
  - *"Sicherheitsrichtlinie hinzugefügt"*
  - *"Deployment-Anleitung erstellt"*
  - *"FAQ aktualisiert"*
- Der Branch **feature/glossar-erweitern** hat zwei eigene Commits:
  - *"Glossar um neue Begriffe erweitert"*
  - *"Glossar-Formatierung verbessert"*

Schauen Sie in das **Branches-Panel** auf der linken Seite. Sie sehen die Branches `main`, `feature/glossar-erweitern` und `feature/style-guide`.

**Wichtig:** Beachten Sie im Verlauf die **Gabelung** – die beiden Branches haben sich auseinanderentwickelt. Diese Gabelung werden wir gleich mit Rebase beseitigen.

### 4.3 Auf den Feature-Branch wechseln

1. **Doppelklicken** Sie auf `feature/glossar-erweitern` im Branches-Panel
2. Die Statusleiste unten zeigt jetzt: `feature/glossar-erweitern`

### 4.4 Rebase durchführen

Jetzt "verpflanzen" wir die Commits von `feature/glossar-erweitern` auf die Spitze von `main`:

1. **Rechtsklick** auf `main` im Branches-Panel
2. Wählen Sie **Aktuellen auf diesen rebasen...**
3. Es öffnet sich der **Rebase-Fortschritt**-Dialog
4. Der Rebase läuft automatisch durch – kein Konflikt!

### 4.5 Ergebnis prüfen

1. Wechseln Sie zum Tab **Verlauf** (`Ctrl+1`)
2. Schauen Sie sich den Verlauf an: **Die Gabelung ist verschwunden!**
3. Die Commits von `feature/glossar-erweitern` stehen jetzt **nach** den neuen `main`-Commits – als hätten Sie erst danach angefangen

**Das ist der Unterschied zu Merge:** Kein zusätzlicher Merge-Commit, kein "Diamant" im Verlauf. Alles ist linear und aufgeräumt.

> **Merken Sie sich:** Rebase schreibt die Geschichte um. Ihre Commits bekommen neue IDs (SHA-Hashes), weil sie ja jetzt auf einer anderen Basis stehen. Der Inhalt Ihrer Änderungen bleibt aber identisch.

### 4.6 Rebase mit Konflikt

Jetzt wird es spannender. Der Branch `feature/style-guide` hat eine Datei geändert, die auch auf `main` geändert wurde – das erzeugt bei einem Rebase einen Konflikt.

1. **Doppelklicken** Sie auf `feature/style-guide` im Branches-Panel, um dorthin zu wechseln
2. **Rechtsklick** auf `main` → **Aktuellen auf diesen rebasen...**
3. Der Rebase stoppt: Es erscheint der **Rebase-Fortschritt**-Dialog mit einer Meldung über **Konflikt-Dateien**

### 4.7 Rebase-Konflikt lösen

Im Rebase-Fortschritt-Dialog sehen Sie:

- Eine Liste der Dateien mit Konflikten
- Drei Buttons: **Fortsetzen**, **Commit überspringen** und **Rebase abbrechen**

**So gehen Sie vor:**

1. Öffnen Sie die Konflikt-Datei – der Merge-Editor zeigt die widersprüchlichen Änderungen
2. Lösen Sie den Konflikt (wie in Übung 2 aus Teil 1)
3. Klicken Sie auf **Fortsetzen** im Rebase-Fortschritt-Dialog
4. Es erscheint: **"Rebase erfolgreich abgeschlossen!"**

> **Unterschied zu Merge-Konflikten:** Bei einem Rebase werden Ihre Commits einzeln auf die neue Basis angewendet. Wenn mehrere Commits Konflikte verursachen, müssen Sie jeden Konflikt einzeln lösen – Commit für Commit. Bei einem Merge lösen Sie alle Konflikte auf einmal.

### 4.8 Was Sie gerade gelernt haben

- **Rebase** aktualisiert Ihren Branch, indem es Ihre Commits "umverpflanzt"
- Der Verlauf bleibt **linear** – kein Merge-Commit, keine Gabelung
- Bei Konflikten lösen Sie diese **pro Commit**
- Sie können einen Rebase jederzeit mit **Rebase abbrechen** rückgängig machen

---

## Teil 5: Übung 5 – "Cherry-Pick: Einzelnen Commit holen" (10 Minuten)

In dieser Übung lernen Sie, wie Sie einen einzelnen Commit von einem anderen Branch herauspicken – ohne den ganzen Branch zu mergen.

### Was ist Cherry-Pick?

Stellen Sie sich vor: Ein Kollege arbeitet auf einem Experiment-Branch. Zwischen seinen experimentellen Änderungen hat er einen **wichtigen Bugfix** gemacht. Sie brauchen diesen Bugfix auf `main`, aber nicht die ganzen Experimente.

**Cherry-Pick** kopiert genau einen Commit von einem Branch auf einen anderen – wie eine Kirsche vom Baum pflücken.

### 5.1 Repo 05-Cherry-Pick öffnen

1. **Datei → Repository öffnen** (oder `Ctrl+O`)
2. Navigieren Sie zu `.../PyGitMerge-Training/05-Cherry-Pick`
3. Klicken Sie auf **Ordner auswählen**

### 5.2 Situation verstehen

Schauen Sie sich den **Verlauf-Tab** (`Ctrl+1`) an und wechseln Sie zwischen den Branches:

- **main** hat das Basisprojekt mit Projektdaten und einem CSV-Export
- Der Branch **experiment/prototyp** hat vier Commits:
  1. *"Prototyp: Neues Layout getestet"* – experimentell
  2. *"Bugfix: Encoding-Problem in CSV-Export behoben"* – **das brauchen wir!**
  3. *"Prototyp: Farbschema geändert"* – experimentell
  4. *"Prototyp: Performance-Test hinzugefügt"* – experimentell

**Das Problem:** Wir brauchen nur den Bugfix (Commit 2), nicht die Experimente. Ein Merge würde alle 4 Commits übernehmen. Cherry-Pick löst genau dieses Problem.

### 5.3 Auf main wechseln

1. Stellen Sie sicher, dass Sie auf **main** sind (Statusleiste unten prüfen)
2. Falls nicht: **Doppelklicken** Sie auf `main` im Branches-Panel

### 5.4 Den richtigen Commit finden

1. Im **Verlauf-Tab**: Klicken Sie auf den Branch `experiment/prototyp` im Branches-Panel, um dessen Commits zu sehen
2. Suchen Sie den Commit *"Bugfix: Encoding-Problem in CSV-Export behoben"*
3. Klicken Sie auf diesen Commit – rechts sehen Sie die Details und die geänderten Dateien

### 5.5 Cherry-Pick ausführen

1. **Rechtsklick** auf den Bugfix-Commit im Verlauf
2. Wählen Sie **Cherry-Pick auf main: Bugfix: Encoding-Problem in CSV-Export behoben**
3. Es erscheint eine Bestätigung: Der Commit wird von `experiment/prototyp` nach `main` kopiert
4. Bestätigen Sie mit **Ja**

### 5.6 Ergebnis prüfen

1. Wechseln Sie zurück zur Ansicht von **main** im Verlauf
2. Ganz oben sehen Sie: Der Bugfix-Commit ist jetzt auf `main`!
3. Die anderen drei Experiment-Commits sind **nicht** auf `main` – genau das wollten wir

> **Wichtige Beobachtung:** Schauen Sie sich die Commit-ID (SHA) an. Der Cherry-Pick-Commit auf `main` hat eine **andere ID** als das Original auf `experiment/prototyp`. Das liegt daran, dass Cherry-Pick den Commit **kopiert**, nicht verschiebt. Das Original bleibt unverändert auf dem Experiment-Branch.

### 5.7 Was Sie gerade gelernt haben

- **Cherry-Pick** kopiert einen einzelnen Commit auf den aktuellen Branch
- Der Original-Commit bleibt auf seinem Branch bestehen
- Der kopierte Commit bekommt eine **neue ID** (SHA)
- Perfekt, wenn Sie nur bestimmte Änderungen brauchen – z.B. einen Bugfix aus einem Feature-Branch

---

## Teil 6: Merge vs. Rebase vs. Cherry-Pick – Wann was?

Sie kennen jetzt drei Werkzeuge, um Änderungen zwischen Branches zu übertragen. Hier ist die entscheidende Frage: **Wann nutzen Sie welches?**

### 6.1 Die drei Werkzeuge im Überblick

| | **Merge** | **Rebase** | **Cherry-Pick** |
|---|---|---|---|
| **Was es tut** | Verbindet zwei Branches mit einem Merge-Commit | Verpflanzt Commits auf eine neue Basis | Kopiert einen einzelnen Commit |
| **Verlauf danach** | Gabelung sichtbar ("Diamant") | Linear, aufgeräumt | Commit existiert doppelt (Original + Kopie) |
| **Anzahl Commits** | Ganzen Branch | Ganzen Branch | Einzelne Commits |
| **Erzeugt neuen Commit?** | Ja (Merge-Commit) | Nein (bestehende Commits werden umgeschrieben) | Ja (Kopie mit neuer ID) |

### 6.2 Situation 1: "Feature ist fertig – ab in den Hauptbranch"

**→ Merge**

Ihr Feature-Branch ist fertig und getestet. Jetzt soll er in `main` integriert werden.

```
Vorher:                          Nachher (Merge):
main:    A─B─C                   main:    A─B─C───────M
              \                               \       /
feature:       D─E               feature:      D─E──┘
```

**Warum Merge?**
- Zeigt im Verlauf, dass hier ein Feature integriert wurde
- Sicher – ändert keine bestehenden Commits
- Standardwerkzeug für die endgültige Integration

**In PyGitMerge:** Rechtsklick auf den Feature-Branch → **Merge in aktuellen Branch** (kennen Sie aus Teil 1)

### 6.3 Situation 2: "Mein Branch ist veraltet – ich brauche die neuesten Änderungen"

**→ Rebase**

Sie arbeiten an einem Feature, aber `main` hat sich weiterentwickelt. Sie wollen die neuesten Änderungen in Ihren Branch holen, aber keinen Merge-Commit.

```
Vorher:                          Nachher (Rebase):
main:    A─B─C─F─G              main:    A─B─C─F─G
              \                                    \
feature:       D─E               feature:           D'─E'
```

**Warum Rebase statt Merge?**
- Hält den Verlauf sauber und linear
- Kein unnötiger Merge-Commit nur um aktuell zu bleiben
- Wenn Sie den Branch später in `main` mergen, ist der Verlauf übersichtlicher

**In PyGitMerge:** Auf den Feature-Branch wechseln → Rechtsklick auf `main` → **Aktuellen auf diesen rebasen...**

### 6.4 Situation 3: "Ich brauche nur diesen einen Commit"

**→ Cherry-Pick**

Ein Kollege hat auf seinem Branch einen Bugfix gemacht, der auch in Ihrem Branch gebraucht wird. Der Rest seiner Arbeit ist aber noch nicht fertig.

```
Vorher:                          Nachher (Cherry-Pick):
main:    A─B─C                   main:    A─B─C─D'  (Kopie von D)
              \                               \
feature:       D─E─F             feature:      D─E─F  (unverändert)
               ↑
          "Den brauche ich!"
```

**Warum Cherry-Pick statt Merge?**
- Sie brauchen nur einen bestimmten Commit, nicht den ganzen Branch
- Der Feature-Branch ist noch nicht fertig – ein Merge wäre verfrüht
- Typischer Anwendungsfall: Hotfix oder Bugfix gezielt übernehmen

**In PyGitMerge:** Im Verlauf den Commit finden → Rechtsklick → **Cherry-Pick auf main: ...**

### 6.5 Die goldene Regel: Rebase NIE auf geteilten Branches!

Das ist die wichtigste Regel in diesem Tutorial:

> **Rebase verändert die Commit-IDs.** Wenn andere Personen auf demselben Branch arbeiten, führt das zu Chaos – ihre Version und Ihre Version haben plötzlich unterschiedliche IDs für dieselben Änderungen.

| Situation | Sicher? |
|-----------|---------|
| Rebase auf Ihrem **eigenen**, noch nicht gepushten Branch | **Ja** |
| Rebase auf einem Branch, an dem **nur Sie** arbeiten | **Ja** |
| Rebase auf einem Branch, den **auch Kollegen** nutzen | **Nein!** → Merge verwenden |
| Rebase auf `main` direkt | **Nein!** → Merge verwenden |

**Faustregel:** Wenn der Branch schon gepusht wurde und andere damit arbeiten → **Merge**. Wenn es Ihr privater Branch ist → **Rebase** ist in Ordnung.

### 6.6 Entscheidungsbaum

```
Ich will Änderungen zwischen Branches übertragen.
│
├── Brauche ich den GANZEN Branch?
│   │
│   ├── JA, Feature ist FERTIG → integrieren
│   │   └── → MERGE
│   │
│   └── JA, aber nur um meinen Branch AKTUELL zu halten
│       │
│       ├── Arbeiten andere auch auf diesem Branch?
│       │   ├── JA  → MERGE
│       │   └── NEIN → REBASE (sauberer Verlauf)
│       │
│       └── → Im Zweifel: MERGE (ist immer sicher)
│
└── Brauche ich nur EINZELNE Commits?
    └── → CHERRY-PICK
```

### 6.7 Zusammenfassung: Ihr Spickzettel

```
┌─────────────────────────────────────────────────────────┐
│              Merge vs. Rebase vs. Cherry-Pick            │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  MERGE        Ganzen Branch integrieren                  │
│               ✓ Immer sicher                             │
│               ✓ Zeigt echte Projekt-Geschichte            │
│               ✗ Erzeugt Merge-Commits                    │
│                                                          │
│  REBASE       Eigenen Branch aktualisieren               │
│               ✓ Linearer, sauberer Verlauf               │
│               ✗ NUR auf eigenen, nicht geteilten Branches │
│               ✗ Ändert Commit-IDs                         │
│                                                          │
│  CHERRY-PICK  Einzelnen Commit herauspicken              │
│               ✓ Gezielt nur das übernehmen, was nötig ist │
│               ✓ Sicher (ändert nichts am Quell-Branch)    │
│               ✗ Commit existiert doppelt                  │
│                                                          │
│  IM ZWEIFEL → MERGE (ist nie falsch!)                    │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## Nächste Schritte

Sie beherrschen jetzt die drei wichtigsten Werkzeuge für die Arbeit mit Branches. Hier sind Tipps für den Alltag:

### Täglicher Workflow (erweitert)

```
Pull → Arbeiten → Stage → Commit → (Rebase auf main) → Push
                                         ↑
                              Optional: Hält Ihren Branch aktuell
```

### Training-Repos erneut erstellen

Falls Sie die Übungen wiederholen möchten:
1. Löschen Sie den Ordner `PyGitMerge-Training`
2. Erstellen Sie die Training-Repos neu (siehe Teil 1, Abschnitt 2.1)

### Hilfe im Programm

- **`F1`** – Eingebaute Hilfe mit Anleitungen zu Rebase und Cherry-Pick
- **`F9`** – Assistent: Fragen Sie ihn z.B. *"Wann soll ich Rebase statt Merge verwenden?"*

---

**Sie haben Tutorial Teil 2 abgeschlossen! Sie wissen jetzt, wann Merge, Rebase oder Cherry-Pick das richtige Werkzeug ist.**
