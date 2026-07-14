# Branche-Benennung

Gute Branche-Namen machen die Arbeit im Team einfacher. Sie zeigen sofort, woran gearbeitet wird und zu welchem Zweck der Branche existiert.

---

## Konventionen

### Feature-Branches

**Muster:** `feature/<ticket>-<kurze-beschreibung>`

**Beispiele:**
- `feature/JIRA-123-user-login`
- `feature/GH-45-add-dark-mode`
- `feature/implement-search`

**Wann:** Fuer neue Funktionalitaet

---

### Bugfix-Branches

**Muster:** `bugfix/<ticket>-<was-ist-kaputt>`

**Beispiele:**
- `bugfix/JIRA-456-button-alignment`
- `bugfix/fix-login-crash`
- `bugfix/GH-78-memory-leak`

**Wann:** Fuer nicht-kritische Fehlerbehebungen

---

### Hotfix-Branches

**Muster:** `hotfix/<ticket>-<kritisches-problem>`

**Beispiele:**
- `hotfix/JIRA-789-security-vulnerability`
- `hotfix/fix-production-crash`

**Wann:** Fuer kritische Fehler dans Produktion die sofort behoben werden muessen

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

**Wann:** Fuer explorative Arbeit die vielleicht verworfen wird

---

## Was du vermeiden solltest

| Schlecht | Problem | Besser |
|----------|---------|--------|
| `my-branch` | Wer ist "my"? Was wird gemacht? | `feature/add-user-settings` |
| `test` | Was wird getestet? Temporaer? | `experiment/new-login-flow` |
| `final-version` | Es gibt immer ein "final-final" | `release/1.0.0` |
| `fix` | Was wird gefixt? | `bugfix/JIRA-123-button-color` |
| `asdf` | Komplett nichtssagend | Beschreibenden Namen waehlen |
| `branch mit leerzeichen` | Leerzeichen nicht erlaubt | `branch-mit-bindestrichen` |

---

## Best Practices

1. **Nur Kleinbuchstaben verwenden**
   - Gut: `feature/add-login`
   - Schlecht: `Feature/Add-Login`

2. **Woerter mit Bindestrichen trennen**
   - Gut: `feature/add-dark-mode`
   - Schlecht: `feature/add_dark_mode`

3. **Namen kurz aber beschreibend halten**
   - Max. 50 Zeichen
   - Enthaelt das Wesentliche

4. **Ticket-Nummern inkludieren (wenn vorhanden)**
   - Ermoeglicht Rueckverfolgung
   - `feature/JIRA-123-user-auth`

5. **Branches nach dem Merge loeschen**
   - Haelt das Dépôt sauber
   - Die Commits bleiben erhalten

---

## In PyGitMerge

1. **Branche erstellen:**
   - Rechtsklick im Branche Panneau > Create Branche
   - Oder: `Ctrl+B`

2. **Branche umbenennen:**
   - Rechtsklick auf Branche > Rename

3. **Branche loeschen:**
   - Rechtsklick auf Branche > Delete

---

## Siehe auch

- [Workflows](workflows/) - Wie Branches dans verschiedenen Workflows verwendet werden
- [Glossar: Branche](../glossary.md#branche)
