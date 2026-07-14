# Welcher Workflow passt?

Die Wahl des richtigen Git-Workflows hängt von deinem Team, Projekt und deiner Release-Strategie ab.

---

## Schnell-Entscheidung

| Deine Situation | Empfehlung |
|----------------|------------|
| Solo oder kleines Team, Web-App | [GitHub Flow](github-flow.md) |
| Geplante Releases, QA-Phase | [GitFlow](gitflow.md) |
| Continuous Deployment, Feature Flags | [Trunk-Based](trunk-based.md) |
| Unsicher | GitHub Flow (einfachster Start) |

---

## Entscheidungsbaum

```
                    ┌─────────────────────────────────┐
                    │ Wie oft releast du?             │
                    └───────────────┬─────────────────┘
                                    │
          ┌─────────────────────────┼─────────────────────────┐
          │                         │                         │
    Täglich/                   Wöchentlich/             Monatlich/
    Mehrmals                   Alle 2 Wochen            Quartalsweise
          │                         │                         │
          ▼                         ▼                         ▼
    ┌───────────┐             ┌───────────┐             ┌───────────┐
    │ Feature   │             │           │             │           │
    │ Flags?    │             │ GitHub    │             │ GitFlow   │
    └─────┬─────┘             │ Flow      │             │           │
          │                   └───────────┘             └───────────┘
    ┌─────┼─────┐
   JA    NEIN
    │     │
    ▼     ▼
Trunk-  GitHub
Based   Flow
```

---

## Die drei Haupt-Workflows

### GitHub Flow

```
main    ----*----*----*----
             \      /
feature       *----*
```

**Für dich, wenn:**
- Web-Anwendung oder SaaS
- Continuous Deployment
- Kleines bis mittleres Team
- Keine parallelen Versionen nötig

**Komplexität:** ★☆☆☆☆

---

### GitFlow

```
main     ----*-----------*----
              \         /
release        *---*---*
                  /
develop  ----*---*--------
              \
feature        *--*
```

**Für dich, wenn:**
- Geplante Release-Zyklen
- QA-Phase vor Produktion
- Mehrere Versionen in Produktion
- Größeres Team

**Komplexität:** ★★★★☆

---

### Trunk-Based Development

```
main  ----*----*----*----*----
           \  /
            *  (sehr kurzlebig)
```

**Für dich, wenn:**
- Erfahrenes Team
- Exzellente Test-Abdeckung
- Feature Flags implementiert
- Mehrmals täglich deployen

**Komplexität:** ★★☆☆☆ (aber erfordert Disziplin)

---

## Fragen zur Entscheidung

### 1. Wie groß ist dein Team?

| Teamgröße | Empfehlung |
|-----------|------------|
| 1-3 Personen | GitHub Flow |
| 4-10 Personen | GitHub Flow oder GitFlow |
| 10+ Personen | GitFlow oder Trunk-Based |

### 2. Wie oft releast du?

| Release-Frequenz | Empfehlung |
|------------------|------------|
| Mehrmals täglich | Trunk-Based |
| Täglich/Wöchentlich | GitHub Flow |
| Monatlich/Quartalsweise | GitFlow |

### 3. Brauchst du mehrere Versionen?

| Parallele Versionen | Empfehlung |
|---------------------|------------|
| Ja (v1.x und v2.x) | GitFlow |
| Nein (nur aktuell) | GitHub Flow |

### 4. Hast du Feature Flags?

| Feature Flags | Empfehlung |
|---------------|------------|
| Ja | Trunk-Based ist möglich |
| Nein | GitHub Flow oder GitFlow |

### 5. Wie gut sind deine Tests?

| Test-Abdeckung | Empfehlung |
|----------------|------------|
| Exzellent (>80%) | Trunk-Based möglich |
| Gut (60-80%) | GitHub Flow |
| Mäßig (<60%) | GitFlow (mehr Kontrolle) |

---

## Vergleichstabelle

| Aspekt | GitHub Flow | GitFlow | Trunk-Based |
|--------|-------------|---------|-------------|
| Branches | 2 | 5 | 1-2 |
| Komplexität | Niedrig | Hoch | Mittel |
| Release-Frequenz | Hoch | Niedrig | Sehr hoch |
| Parallele Versionen | Nein | Ja | Nein |
| Lernkurve | Flach | Steil | Flach |
| Erfordert Tests | Gut | Moderat | Exzellent |
| Erfordert Feature Flags | Nein | Nein | Ja |

---

## Hybrid-Ansätze

Viele Teams verwenden eine Mischung:

### GitHub Flow + Release-Tags

GitHub Flow, aber mit Tags für wichtige Releases. Einfach, aber dokumentiert.

### Simplified GitFlow

GitFlow ohne release-Branches. Features gehen in develop, develop wird direkt released.

### Feature Branches + Feature Flags

Kurze Feature-Branches wie GitHub Flow, aber mit Feature Flags für größere Features.

---

## Wechsel des Workflows

Du kannst deinen Workflow ändern! Beginne einfach:

1. **Von GitFlow zu GitHub Flow:**
   - Merge develop in main
   - Lösche develop
   - Arbeite direkt mit main + feature branches

2. **Von GitHub Flow zu GitFlow:**
   - Erstelle develop von main
   - Definiere den release-Prozess
   - Schule das Team

---

## Fazit

**Im Zweifel: Starte mit GitHub Flow.**

Es ist einfach zu verstehen, funktioniert für die meisten Projekte, und du kannst später zu einem komplexeren Workflow wechseln, wenn nötig.

---

## Siehe auch

- [GitHub Flow](github-flow.md)
- [GitFlow](gitflow.md)
- [Trunk-Based Development](trunk-based.md)
