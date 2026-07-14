# Welcher Workflow passt?

Die Wahl des richtigen Git-Workflows haengt von deinem Team, Projekt und Release-Strategie ab.

---

## Schnell-Entscheidung

| Deine Situation | Empfehlung |
|-----------------|------------|
| Solo oder kleines Team, Web-App | [GitHub Flow](github-flow.md) |
| Geplante Releases, QA-Phase | [GitFlow](gitflow.md) |
| Continuous Deployment, Feature Flags | [Trunk-Based](trunk-based.md) |
| Unsicher | GitHub Flow (einfachster Start) |

---

## Entscheidungsbaum

```
                    ┌─────────────────────────────────┐
                    │ Wie oft released ihr?           │
                    └───────────────┬─────────────────┘
                                    │
          ┌─────────────────────────┼─────────────────────────┐
          │                         │                         │
    Taeglich/                   Woechentlich/             Monatlich/
    Mehrmals                    Alle 2 Wochen             Quartalsweise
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

**Fuer dich wenn:**
- Web-Anwendung oder SaaS
- Continuous Deployment
- Kleines bis mittleres Team
- Keine parallelen Versionen noetig

**Komplexitaet:** ★☆☆☆☆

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

**Fuer dich wenn:**
- Geplante Release-Zyklen
- QA-Phase vor Produktion
- Mehrere Versionen dans Produktion
- Groesseres Team

**Komplexitaet:** ★★★★☆

---

### Trunk-Based Development

```
main  ----*----*----*----*----
           \  /
            *  (sehr kurzlebig)
```

**Fuer dich wenn:**
- Erfahrenes Team
- Exzellente Test-Abdeckung
- Feature Flags implementiert
- Mehrmals taeglich deployen

**Komplexitaet:** ★★☆☆☆ (aber erfordert Disziplin)

---

## Fragen zur Entscheidung

### 1. Wie gross ist dein Team?

| Teamgroesse | Empfehlung |
|-------------|------------|
| 1-3 Personen | GitHub Flow |
| 4-10 Personen | GitHub Flow oder GitFlow |
| 10+ Personen | GitFlow oder Trunk-Based |

### 2. Wie oft released ihr?

| Release-Frequenz | Empfehlung |
|------------------|------------|
| Mehrmals taeglich | Trunk-Based |
| Taeglich/Woechentlich | GitHub Flow |
| Monatlich/Quartalsweise | GitFlow |

### 3. Braucht ihr mehrere Versionen?

| Parallele Versionen | Empfehlung |
|---------------------|------------|
| Ja (v1.x und v2.x) | GitFlow |
| Nein (nur aktuell) | GitHub Flow |

### 4. Habt ihr Feature Flags?

| Feature Flags | Empfehlung |
|---------------|------------|
| Ja | Trunk-Based ist moeglich |
| Nein | GitHub Flow oder GitFlow |

### 5. Wie gut sind eure Tests?

| Test-Abdeckung | Empfehlung |
|----------------|------------|
| Exzellent (>80%) | Trunk-Based moeglich |
| Gut (60-80%) | GitHub Flow |
| Maessig (<60%) | GitFlow (mehr Kontrolle) |

---

## Vergleichstabelle

| Aspekt | GitHub Flow | GitFlow | Trunk-Based |
|--------|-------------|---------|-------------|
| Branches | 2 | 5 | 1-2 |
| Komplexitaet | Niedrig | Hoch | Mittel |
| Release-Frequenz | Hoch | Niedrig | Sehr hoch |
| Parallele Versionen | Nein | Ja | Nein |
| Lernkurve | Flach | Steil | Flach |
| Erfordert Tests | Gut | Moderat | Exzellent |
| Erfordert Feature Flags | Nein | Nein | Ja |

---

## Hybrid-Ansaetze

Viele Teams verwenden eine Mischung:

### GitHub Flow + Release-Tags

GitHub Flow, aber mit Tags fuer wichtige Releases. Einfach aber dokumentiert.

### Simplified GitFlow

GitFlow ohne release-Branches. Features gehen dans develop, develop wird direkt released.

### Feature Branches + Feature Flags

Kurze Feature-Branches wie GitHub Flow, aber mit Feature Flags fuer groessere Features.

---

## Wechsel des Workflows

Du kannst deinen Workflow aendern! Beginne einfach:

1. **Von GitFlow zu GitHub Flow:**
   - Merge develop dans main
   - Loesche develop
   - Arbeite direkt mit main + feature branches

2. **Von GitHub Flow zu GitFlow:**
   - Erstelle develop von main
   - Definiere release-Prozess
   - Schule das Team

---

## Fazit

**Im Zweifel: Starte mit GitHub Flow.**

Es ist einfach zu verstehen, funktioniert fuer die meisten Projekte, und du kannst spaeter zu einem komplexeren Workflow wechseln wenn noetig.

---

## Siehe auch

- [GitHub Flow](github-flow.md)
- [GitFlow](gitflow.md)
- [Trunk-Based Development](trunk-based.md)
