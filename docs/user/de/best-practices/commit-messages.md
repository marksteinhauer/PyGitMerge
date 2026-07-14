# Commit-Messages

Gute Commit-Messages erklären WARUM eine Änderung gemacht wurde, nicht nur WAS geändert wurde. Die Historie sollte eine Geschichte erzählen.

---

## Auf einen Blick

[Quick Reference Card anzeigen](card:commit-messages)

## Das Format

```
<typ>(<bereich>): <kurze zusammenfassung>

<ausführliche beschreibung - optional>

<footer - optional>
```

### Beispiel

```
feat(auth): Add two-factor authentication

Implement TOTP-based 2FA for user accounts. Users can now
enable 2FA in their security settings.

Closes #123
```

---

## Typen

| Typ | Bedeutung |
|-----|-----------|
| `feat` | Neues Feature für den Benutzer |
| `fix` | Bugfix für den Benutzer |
| `docs` | Nur Dokumentation geändert |
| `style` | Formatierung (keine Code-Änderung) |
| `refactor` | Code-Änderung ohne neue Features oder Bugfixes |
| `perf` | Performance-Verbesserung |
| `test` | Tests hinzugefügt oder korrigiert |
| `chore` | Build-Prozess oder Hilfswerkzeuge |

---

## Die Regeln

### 1. Erste Zeile max. 50 Zeichen

Die erste Zeile ist die Zusammenfassung. Sie wird in vielen Tools (GitHub, GitLab, PyGitMerge) abgeschnitten angezeigt.

**Gut:** `fix(auth): Prevent session timeout during upload`

**Schlecht:** `Fixed a bug where users would be logged out when uploading large files because the session timeout was...`

### 2. Zweite Zeile leer lassen

Eine leere Zeile trennt die Zusammenfassung von den Details. Ohne sie werden beide Teile zusammengezogen.

### 3. Body bei 72 Zeichen umbrechen

Der Body (optionale Details) sollte bei 72 Zeichen umgebrochen werden für bessere Lesbarkeit im Terminal.

### 4. Imperativ verwenden

Schreib so, als würdest du Git einen Befehl geben:
- "Add feature" nicht "Added feature"
- "Fix bug" nicht "Fixed bug"

Git selbst verwendet Imperativ: "Merge branch...", "Revert commit..."

### 5. Erkläre WARUM, nicht nur WAS

Das WAS sieht man im Diff. Das WARUM ist der Mehrwert der Commit-Message.

**Schlecht:** `Changed timeout from 30 to 60`

**Gut:** `Increase timeout to prevent failures on slow connections`

---

## Beispiele

### Schlecht

| Message | Problem |
|---------|---------|
| `fix` | Was wurde gefixt? |
| `WIP` | Sollte nicht committet werden |
| `asdfasdf` | Nichtssagend |
| `Changed stuff` | Was für stuff? |
| `Fixed bug in login that was causing users to...` | Zu lang für erste Zeile |

### Gut

```
fix(auth): Prevent session timeout during file upload

The upload process could take longer than the default session
timeout of 30 minutes for large files. Extended timeout for
upload requests to 2 hours.

Fixes #456
```

```
feat(search): Add fuzzy search for repository files

Implements Levenshtein distance algorithm for typo-tolerant
file search. Configurable threshold in settings.

Closes #789
```

```
refactor(ui): Extract commit list into separate component

Preparation for upcoming virtualized list feature.
No functional changes.
```

---

## Konventionen im Team

Wenn du in einem Team arbeitest:

1. **Ticket-Referenzen:** Viele Teams erwarten Ticket-Nummern
   ```
   feat(auth): Add 2FA support [JIRA-123]
   ```

2. **Co-Authored-By:** Bei Pair-Programming
   ```
   feat(ui): Add dark mode

   Co-Authored-By: Max Mustermann <max@example.com>
   ```

3. **Breaking Changes:**
   ```
   feat(api)!: Change authentication endpoint

   BREAKING CHANGE: /auth/login now requires JSON body
   instead of form data.
   ```

---

## In PyGitMerge

1. **Commit erstellen:**
   - Changes Tab > Nachricht eingeben > Commit Button
   - Oder: `Ctrl+Enter` wenn Nachricht fertig

2. **Commit-Message ändern:**
   - Interactive Rebase > Reword

3. **Templates (geplant):**
   - Settings > Git > Commit Template

---

## Commit-Häufigkeit

- **Oft committen:** Kleine, logische Einheiten
- **Atomic Commits:** Ein Commit = eine Änderung
- **Nicht committen:** WIP-Zustände oder kaputten Code

**Tipp:** Wenn du "und" in der Commit-Message brauchst, solltest du vielleicht zwei Commits machen.

---

## Siehe auch

- [Glossar: Commit](../glossary.md#commit)
- [Interactive Rebase](../concepts/rebasing.md) - Commits nachträglich ändern
