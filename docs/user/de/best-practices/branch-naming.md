# Branch-Benennung

Gute Branch-Namen machen die Arbeit im Team einfacher. Sie zeigen sofort, woran gearbeitet wird und zu welchem Zweck der Branch existiert.

---

## Konventionen

### Feature-Branches

**Muster:** `feature/<ticket>-<kurze-beschreibung>`

**Beispiele:**
- `feature/JIRA-123-user-login`
- `feature/GH-45-add-dark-mode`
- `feature/implement-search`

**Wann:** Für neue Funktionalität

---

### Bugfix-Branches

**Muster:** `bugfix/<ticket>-<was-ist-kaputt>`

**Beispiele:**
- `bugfix/JIRA-456-button-alignment`
- `bugfix/fix-login-crash`
- `bugfix/GH-78-memory-leak`

**Wann:** Für nicht-kritische Fehlerbehebungen

---

### Hotfix-Branches

**Muster:** `hotfix/<ticket>-<kritisches-problem>`

**Beispiele:**
- `hotfix/JIRA-789-security-vulnerability`
- `hotfix/fix-production-crash`

**Wann:** Für kritische Fehler in Produktion, die sofort behoben werden müssen

**Wichtig:** Hotfix-Branches werden direkt von main abgezweigt und schnell gemergt.

---

### Release-Branches

**Muster:** `release/<version>`

**Beispiele:**
- `release/1.2.0`
- `release/v2.0`
- `release/2.1.0-beta`

**Wann:** Zur Vorbereitung eines Releases

---

### Experiment-Branches

**Muster:** `experiment/<was-wird-probiert>`

**Beispiele:**
- `experiment/new-algorithm`
- `experiment/react-migration`

**Wann:** Für explorative Arbeit, die vielleicht verworfen wird

---

## Was du vermeiden solltest

| Schlecht | Problem | Besser |
|----------|---------|--------|
| `my-branch` | Wer ist "my"? Was wird gemacht? | `feature/add-user-settings` |
| `test` | Was wird getestet? Temporär? | `experiment/new-login-flow` |
| `final-version` | Es gibt immer ein "final-final" | `release/1.0.0` |
| `fix` | Was wird gefixt? | `bugfix/JIRA-123-button-color` |
| `asdf` | Komplett nichtssagend | Beschreibenden Namen wählen |
| `branch mit leerzeichen` | Leerzeichen nicht erlaubt | `branch-mit-bindestrichen` |

---

## Best Practices

1. **Nur Kleinbuchstaben verwenden**
   - Gut: `feature/add-login`
   - Schlecht: `Feature/Add-Login`

2. **Wörter mit Bindestrichen trennen**
   - Gut: `feature/add-dark-mode`
   - Schlecht: `feature/add_dark_mode`

3. **Namen kurz aber beschreibend halten**
   - Max. 50 Zeichen
   - Enthält das Wesentliche

4. **Ticket-Nummern inkludieren (wenn vorhanden)**
   - Ermöglicht Rückverfolgung
   - `feature/JIRA-123-user-auth`

5. **Branches nach dem Merge löschen**
   - Hält das Repository sauber
   - Die Commits bleiben erhalten

---

## In PyGitMerge

1. **Branch erstellen:**
   - Rechtsklick im Branch Panel > Create Branch
   - Oder: `Ctrl+B`

2. **Branch umbenennen:**
   - Rechtsklick auf Branch > Rename

3. **Branch löschen:**
   - Rechtsklick auf Branch > Delete

---

## Siehe auch

- [Workflows](workflows/) - Wie Branches in verschiedenen Workflows verwendet werden
- [Glossar: Branch](../glossary.md#branch)
