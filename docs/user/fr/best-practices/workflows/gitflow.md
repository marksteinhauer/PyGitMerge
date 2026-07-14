# GitFlow

GitFlow ist ein strukturierter Workflow mit klar definierten Branche-Typen und Regeln. Er eignet sich besonders fuer Software mit geplanten Release-Zyklen.

---

## Uebersicht

| Aspekt | Details |
|--------|---------|
| Komplexitaet | Hoch |
| Branches | main, develop, feature, release, hotfix |
| Ideal fuer | Geplante Releases, groessere Teams |

---

## Die Branches

### main

- Enthaelt nur **Produktionscode**
- Jeder Commit ist ein Release (mit Tag)
- Nur Merges von release oder hotfix
- **Nie direkt committen!**

### develop

- **Integrationsbranch** fuer Features
- Basis fuer neue Feature-Branches
- Sollte immer kompilieren/funktionieren
- Von hier werden Release-Branches abgezweigt

### feature/*

- Fuer **neue Funktionen**
- Abzweigen von: develop
- Mergen nach: develop
- Benennung: `feature/JIRA-123-beschreibung`

### release/*

- Zur **Release-Vorbereitung**
- Abzweigen von: develop
- Mergen nach: main UND develop
- Nur Bugfixes, keine neuen Features
- Benennung: `release/1.2.0`

### hotfix/*

- Fuer **kritische Produktions-Fixes**
- Abzweigen von: main
- Mergen nach: main UND develop
- Benennung: `hotfix/critical-fix`

---

## Visualisierung

```
main     ----●-----------------------●---------●----
              \                     / \       /
hotfix         \                   /   ●-----/
                \                 /
release          \         ●----●
                  \       /      \
develop  ----------●-----●--------●---------●----
                    \   /
feature              ●-●
```

---

## Der Workflow

### Feature entwickeln

1. **Von develop abzweigen:**
   ```
   Checkout develop
   Create branch: feature/mein-feature
   ```

2. **Entwickeln und committen**

3. **In develop mergen:**
   ```
   Checkout develop
   Merge feature/mein-feature
   Delete feature/mein-feature
   ```

### Release vorbereiten

1. **Von develop abzweigen:**
   ```
   Checkout develop
   Create branch: release/1.2.0
   ```

2. **Letzte Anpassungen** (nur Bugfixes!)

3. **In main UND develop mergen:**
   ```
   Checkout main
   Merge release/1.2.0
   Tag: v1.2.0

   Checkout develop
   Merge release/1.2.0
   Delete release/1.2.0
   ```

### Hotfix (Notfall)

1. **Von main abzweigen:**
   ```
   Checkout main
   Create branch: hotfix/kritischer-bug
   ```

2. **Fix implementieren und testen**

3. **In main UND develop mergen:**
   ```
   Checkout main
   Merge hotfix/kritischer-bug
   Tag: v1.2.1

   Checkout develop
   Merge hotfix/kritischer-bug
   Delete hotfix/kritischer-bug
   ```

---

## In PyGitMerge

### Feature-Branche erstellen

1. Checkout zu develop
2. Rechtsklick > Create Branche
3. Name: `feature/beschreibung`

### Release erstellen

1. Checkout zu develop
2. Rechtsklick > Create Branche
3. Name: `release/1.2.0`
4. Nach Tests: Merge dans main, dann dans develop
5. Tag erstellen: Rechtsklick auf Commit > Create Tag > `v1.2.0`

### Hotfix durchfuehren

1. Checkout zu main
2. Create Branche: `hotfix/beschreibung`
3. Fix, commit, test
4. Merge dans main UND develop
5. Tag erstellen

---

## Regeln

1. **Keine direkten Commits auf main**
   - Nur Merges von release oder hotfix

2. **Features immer von develop**
   - Nie direkt von main

3. **Release-Branches sind Feature-Freeze**
   - Nur Bugfixes, keine neuen Features

4. **Jeden Merge dans main taggen**
   - Semantic Versioning: v1.2.3

5. **Hotfixes immer dans BEIDE mergen**
   - main UND develop

---

## Vorteile

- **Klare Struktur** - Jeder weiss wo was hingehoert
- **Parallele Releases** - Mehrere Versionen moeglich
- **Stabiler main** - Produktionscode immer sauber
- **QA-Phase** - Release-Branche fuer finale Tests

## Nachteile

- **Komplexitaet** - Viele Branche-Typen
- **Overhead** - Viel Merging
- **Langsam** - Nicht fuer Continuous Deployment
- **Lernkurve** - Team muss Regeln verstehen

---

## Wann GitFlow verwenden?

**Ideal fuer:**
- Teams mit geplanten Release-Zyklen (monatlich, quartalsweise)
- Software mit mehreren Versionen dans Produktion
- Groessere Teams (>5 Entwickler)
- Projekte mit QA-Phase vor Releases

**Nicht ideal fuer:**
- Continuous Deployment
- Kleine Teams oder Solo-Entwickler
- Web-Apps mit staendigen Updates

---

## Vergleich mit GitHub Flow

| Aspekt | GitFlow | GitHub Flow |
|--------|---------|-------------|
| Branches | 5 Typen | 2 Typen |
| Komplexitaet | Hoch | Niedrig |
| Release-Zyklus | Geplant | Kontinuierlich |
| Parallele Versionen | Ja | Nein |
| Overhead | Hoch | Niedrig |

---

## Siehe auch

- [GitHub Flow](github-flow.md) - Einfacherer Workflow
- [Branche-Benennung](../branch-naming.md)
- [Welcher Workflow passt?](choosing.md)
