# Merge vs. Rebase

Beide Operationen integrieren Änderungen aus einem Branch in einen anderen, aber auf unterschiedliche Weise. Die Wahl hängt von der Situation und Team-Konventionen ab.

## Auf einen Blick

[Quick Reference Card anzeigen](card:merge-vs-rebase)

## Schnell-Entscheidung

| Situation | Empfehlung |
|-----------|------------|
| Branch wurde schon gepusht/geteilt | **MERGE** |
| Branch ist nur lokal | Rebase ist OK |
| Du willst lineare Historie | Rebase |
| Du bist unsicher | **MERGE** (immer sicher) |

---

## Der Unterschied

### Merge

Erstellt einen neuen "Merge-Commit", der beide Branches verbindet.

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
- Erhält die komplette Historie
- Sicher - ändert keine existierenden Commits
- Zeigt, wann Branches zusammengeführt wurden

**Nachteile:**
- Kann zu "verschmutzter" Historie führen
- Viele Merge-Commits bei aktivem Projekt

---

### Rebase

"Pflanzt" deine Commits auf den Ziel-Branch um, als wären sie dort gemacht worden.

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
- Ändert Commit-IDs (umschreibt Historie)
- Kann Probleme verursachen, wenn Branch geteilt wurde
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
               └────────┘    │ prüfen  │    └────────┘
                             └────┬────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │ Willst du eine lineare     │
                    │ Historie ohne Merge-       │
                    │ Commits?                   │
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

> **Niemals öffentliche Historie umschreiben!**

Wenn andere deinen Branch bereits gepullt haben, führt ein Rebase zu Problemen. Deine lokalen Kopien stimmen nicht mehr mit dem Remote überein.

**Merk dir:** Rebase VOR dem Push, Merge NACH dem Push.

---

## Wann was?

### Verwende MERGE wenn:

- Der Branch wurde bereits gepusht/geteilt
- Du die originale Entwicklungsgeschichte erhalten willst
- Es ein langlebiger Branch ist (z.B. develop)
- Du in einem Team ohne strikte Rebase-Policy arbeitest
- Du unsicher bist

### Verwende REBASE wenn:

- Der Branch ist nur lokal und noch nicht geteilt
- Du eine saubere, lineare Historie willst
- Du deine Commits "aufräumen" willst vor dem Merge
- Dein Team einen Rebase-basierten Workflow verwendet

---

## In PyGitMerge

### Merge durchführen

1. Checkout zum Ziel-Branch (z.B. main)
2. Rechtsklick auf den Branch, den du mergen willst
3. "Merge into main" wählen

Oder: Git Menu > Merge

### Rebase durchführen

1. Checkout zum Branch, der rebased werden soll
2. Rechtsklick auf den Ziel-Branch (z.B. main)
3. "Rebase current onto this" wählen

Oder: Git Menu > Rebase

---

## Konflikte

Sowohl Merge als auch Rebase können Konflikte erzeugen.

**Bei Merge:** Du löst alle Konflikte einmal und erstellst einen Merge-Commit.

**Bei Rebase:** Du musst Konflikte möglicherweise für jeden Commit einzeln lösen, da Commits einzeln angewendet werden.

---

## Team-Konventionen

Verschiedene Teams haben verschiedene Präferenzen:

| Team-Stil | Empfehlung |
|-----------|------------|
| "Saubere Historie" | Rebase vor Merge (Squash-Merge) |
| "Vollständige Historie" | Nur Merge |
| "Flexibel" | Situationsabhängig |

Wichtig ist, dass das Team sich einig ist.

---

## Zusammenfassung

| Aspekt | Merge | Rebase |
|--------|-------|--------|
| Ändert Historie | Nein | Ja |
| Erstellt Merge-Commit | Ja | Nein |
| Sicher bei geteilten Branches | Ja | Nein |
| Lineare Historie | Nein | Ja |
| Konflikt-Lösung | Einmal | Pro Commit |
| Komplexität | Niedrig | Mittel |

---

## Siehe auch

- [Glossar: Merge](../glossary.md#merge)
- [Glossar: Rebase](../glossary.md#rebase)
- [Merging verstehen](../concepts/merging.md)
- [Rebasing verstehen](../concepts/rebasing.md)
