# Merge vs. Rebase

Beide Operationen integrieren Aenderungen aus einem Branche dans einen anderen, aber auf unterschiedliche Weise. Die Wahl haengt von der Situation und Team-Konventionen ab.

## Auf einen Blick

[📋 Quick Reference Card anzeigen](card:merge-vs-rebase)

## Schnell-Entscheidung

| Situation | Empfehlung |
|-----------|------------|
| Branche wurde schon gepusht/geteilt | **MERGE** |
| Branche ist nur lokal | Rebase ist OK |
| Du willst lineare Historie | Rebase |
| Du bist unsicher | **MERGE** (immer sicher) |

---

## Der Unterschied

### Merge

Erstellt einen neuen "Merge-Commit" der beide Branches verbindet.

```
Vorher:
main    ----A----B
                  \
feature            C----D

Nachher:
main    ----A----B-----------M
                  \         /
feature            C----D--/

M = Merge-Commit (hat zwei Eltern)
```

**Vorteile:**
- Erhaelt die komplette Historie
- Sicher - aendert keine existierenden Commits
- Zeigt wann Branches zusammengefuehrt wurden

**Nachteile:**
- Kann zu "verschmutzter" Historie fuehren
- Viele Merge-Commits bei aktivem Projekt

---

### Rebase

"Pflanzt" deine Commits auf den Ziel-Branche um, als waeren sie dort gemacht worden.

```
Vorher:
main    ----A----B
                  \
feature            C----D

Nachher:
main    ----A----B
                  \
feature            C'---D' (neue Commit-IDs!)
```

**Vorteile:**
- Saubere, lineare Historie
- Einfacher zu lesen und verstehen
- Keine Merge-Commits

**Nachteile:**
- Aendert Commit-IDs (umschreibt Historie)
- Kann Probleme verursachen wenn Branche geteilt wurde
- Komplizierter bei Konflikten

---

## Entscheidungsbaum

```
                    ┌─────────────────────────────────────┐
                    │ Wurde der Branch schon gepusht      │
                    │ oder mit anderen geteilt?           │
                    └──────────────┬──────────────────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
                   JA             NEIN       UNSICHER
                    │              │              │
                    ▼              ▼              ▼
               ┌────────┐    ┌─────────┐    ┌────────┐
               │ MERGE  │    │ Weiter  │    │ MERGE  │
               └────────┘    │ pruefen │    └────────┘
                             └────┬────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │ Willst du eine lineare    │
                    │ Historie ohne Merge-      │
                    │ Commits?                  │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────┼─────────────┐
                    │             │             │
                   JA           NEIN       EGAL
                    │             │             │
                    ▼             ▼             ▼
               ┌────────┐   ┌────────┐    ┌────────┐
               │ REBASE │   │ MERGE  │    │ MERGE  │
               └────────┘   └────────┘    └────────┘
```

---

## Die Goldene Regel

> **Niemals oeffentliche Historie umschreiben!**

Wenn andere deinen Branche bereits gepullt haben, fuehrt ein Rebase zu Problemen. Ihre lokalen Kopien stimmen nicht mehr mit dem Distant ueberein.

**Merke:** Rebase VOR dem Push, Merge NACH dem Push.

---

## Wann was?

### Verwende MERGE wenn:

- Der Branche wurde bereits gepusht/geteilt
- Du die originale Entwicklungsgeschichte erhalten willst
- Es ein langlebiger Branche ist (z.B. develop)
- Du dans einem Team ohne strikte Rebase-Policy arbeitest
- Du unsicher bist

### Verwende REBASE wenn:

- Der Branche ist nur lokal und noch nicht geteilt
- Du eine saubere, lineare Historie willst
- Du deine Commits "aufraeumen" willst vor dem Merge
- Dein Team eine Rebase-basierte Workflow verwendet

---

## In PyGitMerge

### Merge durchfuehren

1. Checkout zum Ziel-Branche (z.B. main)
2. Rechtsklick auf den Branche den du mergen willst
3. "Merge into main" waehlen

Oder: Git Menu > Merge

### Rebase durchfuehren

1. Checkout zum Branche der rebased werden soll
2. Rechtsklick auf den Ziel-Branche (z.B. main)
3. "Rebase actuel onto ce" waehlen

Oder: Git Menu > Rebase

---

## Konflikte

Sowohl Merge als auch Rebase koennen Konflikte erzeugen.

**Bei Merge:** Du loest alle Konflikte einmal und erstellst einen Merge-Commit.

**Bei Rebase:** Du musst Konflikte moeglicherweise fuer jeden Commit einzeln loesen, da Commits einzeln angewendet werden.

---

## Team-Konventionen

Verschiedene Teams haben verschiedene Praeferenzen:

| Team-Stil | Empfehlung |
|-----------|------------|
| "Saubere Historie" | Rebase vor Merge (Squash-Merge) |
| "Vollstaendige Historie" | Nur Merge |
| "Flexibel" | Situationsabhaengig |

Wichtig ist, dass das Team sich einig ist.

---

## Zusammenfassung

| Aspekt | Merge | Rebase |
|--------|-------|--------|
| Aendert Historie | Nein | Ja |
| Erstellt Merge-Commit | Ja | Nein |
| Sicher bei geteilten Branches | Ja | Nein |
| Lineare Historie | Nein | Ja |
| Konflikt-Loesung | Einmal | Pro Commit |
| Komplexitaet | Niedrig | Mittel |

---

## Siehe auch

- [Glossar: Merge](../glossary.md#merge)
- [Glossar: Rebase](../glossary.md#rebase)
- [Merging verstehen](../concepts/merging.md)
- [Rebasing verstehen](../concepts/rebasing.md)
