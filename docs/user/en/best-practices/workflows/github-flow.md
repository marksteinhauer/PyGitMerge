# GitHub Flow

GitHub Flow ist ein einfacher, leichtgewichtiger Workflow der sich ideal fuer Continuous Deployment und Web-Anwendungen eignet.

---

## Uebersicht

| Aspekt | Details |
|--------|---------|
| Komplexitaet | Niedrig |
| Branches | main + feature branches |
| Ideal fuer | Web-Apps, Continuous Deployment, kleine Teams |

---

## Die Branches

### main

- **Immer deploybar** - alles was in main ist, kann jederzeit in Produktion gehen
- Protected Branch - keine direkten Commits
- Merges nur ueber Pull Requests

### feature/*

- Fuer alle Aenderungen (Features, Bugfixes, etc.)
- Von main abgezweigt
- Kurzlebig (Tage, nicht Wochen)

---

## Der Prozess

```
1. Branch erstellen      main ----*
                                   \
                         feature    *

2. Commits machen        main ----*
                                   \
                         feature    *----*----*

3. Pull Request          main ----*
                                   \
                         feature    *----*----*  [PR]

4. Review & Diskussion   (Feedback, Aenderungen)

5. Deploy testen         (Optional: Feature-Branch deployen)

6. Merge                 main ----*-----------M
                                   \         /
                         feature    *----*--/

7. Deploy Production     main deployed!
```

---

## Schritt fuer Schritt in PyGitMerge

### 1. Branch erstellen

1. Stelle sicher, dass du auf main bist
2. Rechtsklick im Branch Panel > Create Branch
3. Name: `feature/mein-feature` oder `fix/mein-bugfix`

### 2. Arbeiten und committen

1. Mache deine Aenderungen
2. Changes Tab > Stage > Commit
3. Wiederhole bis fertig

### 3. Push zum Remote

1. Toolbar > Push Button
2. Oder: `Ctrl+Shift+P`

### 4. Pull Request erstellen

(In GitHub/GitLab/etc.)

### 5. Nach dem Review: Merge

1. Checkout zu main: Doppelklick auf main
2. Pull um main aktuell zu haben
3. Rechtsklick auf feature-branch > Merge into main
4. Push

### 6. Branch aufraumen

1. Rechtsklick auf feature-branch > Delete
2. Remote-Branch loeschen (in GitHub/GitLab)

---

## Regeln

1. **Alles in main ist deploybar**
   - Nie kaputten Code mergen
   - Tests muessen bestehen

2. **Branch-Namen beschreibend waehlen**
   - `feature/add-user-profile`
   - `fix/login-bug`

3. **Pull Requests fuer alles**
   - Ermoeglicht Code Review
   - Dokumentiert Aenderungen

4. **Branches kurzlebig halten**
   - Je laenger ein Branch lebt, desto schwerer der Merge
   - Ziel: Merge innerhalb weniger Tage

---

## Vorteile

- **Einfach zu verstehen** - Nur zwei Branch-Typen
- **Schnelle Iteration** - Kurze Feedback-Zyklen
- **Continuous Deployment** - main ist immer releasebar
- **Gute Code-Qualitaet** - Durch Pull Request Reviews

## Nachteile

- **Keine parallelen Versionen** - Nur eine Produktions-Version
- **Erfordert gute Tests** - Da main immer deploybar sein muss
- **Kein Staging-Branch** - Kann problematisch sein fuer manche Teams

---

## Wann GitHub Flow verwenden?

**Ideal fuer:**
- Web-Anwendungen
- Continuous Deployment (mehrmals taeglich)
- Kleine bis mittlere Teams
- Projekte mit guter Test-Abdeckung

**Nicht ideal fuer:**
- Software mit mehreren Versionen in Produktion
- Lange Release-Zyklen
- Teams ohne automatisierte Tests

---

## Vergleich mit anderen Workflows

| Aspekt | GitHub Flow | GitFlow |
|--------|-------------|---------|
| Branches | 2 Typen | 5 Typen |
| Komplexitaet | Niedrig | Hoch |
| Release-Zyklus | Kontinuierlich | Geplant |
| Lernkurve | Flach | Steil |

---

## Siehe auch

- [GitFlow](gitflow.md) - Strukturierterer Workflow
- [Trunk-Based](trunk-based.md) - Noch einfacherer Workflow
- [Welcher Workflow passt?](choosing.md)
