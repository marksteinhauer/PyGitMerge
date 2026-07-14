# Distant Operations

**Distant Operations** ermöglichen die Zusammenarbeit mit anderen über zentrale Server wie GitHub, GitLab oder Bitbucket.

## Was sind Remotes?

Ein **Distant** ist eine Verbindung zu einem Dépôt auf einem Server. Der Standard-Distant heißt meist `origin`.

### Distant-Informationen anzeigen

Im Branche-Panneau siehst du:
- **Lokale Branches**: Deine lokalen Branches
- **Distant Branches**: Branches auf dem Server (z.B. `origin/main`)

## Fetch - Änderungen abrufen

**Fetch** holt Informationen vom Server, ohne deine lokalen Dateien zu ändern.

### Alle Remotes fetchen

1. **Git → Fetch** oder `Ctrl+Shift+F`
2. PyGitMerge holt alle neuen Commits und Branches

### Was Fetch macht

- Aktualisiert Distant-Branches (`origin/main`, etc.)
- Zeigt neue Commits dans der Historie
- Ändert NICHT deine lokalen Branches oder Dateien

## Pull - Änderungen integrieren

**Pull** = Fetch + Merge. Es holt Änderungen UND integriert sie dans deinen aktuellen Branche.

### Pull ausführen

1. **Git → Pull** (`Ctrl+Shift+L`) oder Toolbar-Button
2. Änderungen werden vom Distant geholt
3. Automatisch dans deinen Branche gemerged

### Bei Konflikten

Wenn deine lokalen Änderungen mit den Distant-Änderungen kollidieren:
1. Der Merge-Editor öffnet sich
2. Löse die Konflikte
3. Schließe den Merge ab

### Pull mit Rebase

Alternativ kannst du Pull mit Rebase verwenden:
1. **Git → Pull** und wähle "Rebase" Option
2. Deine lokalen Commits werden auf die Distant-Änderungen rebased
3. Erzeugt eine linearere Historie

## Push - Änderungen hochladen

**Push** lädt deine Commits zum Server hoch.

### Push ausführen

1. Stelle sicher, dass du Commits hast (nicht nur staged Änderungen)
2. **Git → Push** (`Ctrl+Shift+P`) oder Toolbar-Button
3. Deine Commits werden zum Distant hochgeladen

### Erster Push eines Branches

Bei neuen Branches:
1. Push wie gewohnt
2. PyGitMerge richtet das Tracking automatisch ein

### Push abgelehnt?

Wenn der Distant neuere Commits hat:
1. **Pull** zuerst die Distant-Änderungen
2. Löse eventuelle Konflikte
3. **Push** erneut

### Push-Optionen {#push-options}

Der Push-Dialog bietet drei wichtige Optionen:

#### Force push (--force)

⚠️ **Vorsicht! Kann Commits überschreiben**

- **Was es macht**: Überschreibt die Distant-Historie mit deiner lokalen Historie
- **Wann verwenden**:
  - Nach einem `git rebase`, wenn du die Historie neu geschrieben hast
  - Bei einem `git commit --amend`, wenn der Commit bereits gepusht war
- **Wann NICHT verwenden**:
  - Niemals auf Branches, wo andere Entwickler arbeiten!
  - Niemals auf `main`/`master` (außer du weißt genau was du tust)
- **Risiko**: Kann Commits anderer Entwickler überschreiben/löschen
- **Empfehlung**: Nur verwenden wenn du alleine am Branche arbeitest

**Beispiel-Szenario**:
```
Du hast rebased: feature/login
Remote hat alte Commits: A → B → C
Lokal hast du neue Commits: A → D → E (C wurde rebased)
→ Force Push nötig, um Remote zu aktualisieren
```

#### Set upstream (-u)

🔗 **Verbindet deinen lokalen Branche mit dem Distant-Branche**

- **Was es macht**: Richtet Tracking ein zwischen lokalem und Distant-Branche
- **Wann verwenden**:
  - **Beim ersten Push eines neuen Branches** (sehr empfohlen!)
  - Wenn der Branche bereits distant existiert, aber Tracking fehlt
- **Vorteil**: Nach dem Setup kannst du einfach `Pull` und `Push` ohne Distant-Namen benutzen
- **Erkennung**: `git branch -vv` zeigt ob Tracking gesetzt ist

**Mit Upstream Tracking**:
```bash
git pull          # Funktioniert automatisch
git push          # Funktioniert automatisch
```

**Ohne Upstream Tracking**:
```bash
git pull origin feature/login    # Musst Remote+Branch angeben
git push origin feature/login    # Musst Remote+Branch angeben
```

**Empfehlung**: Beim ersten Push eines Branches **immer aktivieren**!

#### Include tags (--tags)

🏷️ **Pusht Git-Tags mit**

- **Was es macht**: Lädt alle lokalen Tags zum Distant hoch
- **Wann verwenden**:
  - Wenn du Release-Tags erstellt hast (z.B. `v1.0.0`, `v1.2.3`)
  - Bei versionierten Releases
- **Wann NICHT verwenden**: Bei normalem Entwicklungs-Push (Tags werden separat verwaltet)
- **Alternative**: Tags einzeln pushen mit `git push origin v1.0.0`

**Beispiel**:
```
Du hast Tag v2.0.0 erstellt
Ohne --tags: Nur Commits werden gepusht
Mit --tags: Commits UND alle Tags werden gepusht
```

## Tracking-Status

### Ahead/Behind Anzeige

Im Branche-Panneau siehst du:
- **↑2** - Du hast 2 Commits, die nicht gepusht sind
- **↓3** - Der Distant hat 3 Commits, die du nicht hast
- **↑2↓3** - Beides (du musst Pull und Push machen)

### Tracking einrichten

Für neue Branches wird das Tracking beim ersten Push eingerichtet:
```
Branch 'feature/login' set up to track 'origin/feature/login'
```

## Distant Branches verwalten

### Distant Branche auschecken

1. Rechtsklick auf Distant-Branche (z.B. `origin/feature/new`)
2. **Checkout** oder **Create Local Branche**
3. Ein lokaler Branche wird erstellt und ausgecheckt

### Distant Branche löschen

1. Rechtsklick auf Distant-Branche
2. **Delete Distant Branche**
3. Bestätigen

> **Achtung:** Dies löscht den Branche auf dem Server!

## Remotes verwalten

### Distant hinzufügen

1. **Git → Manage Remotes...**
2. Klicke **Add**
3. Gib einen Namen ein (z.B. `upstream`)
4. Gib die URL ein
5. Klicke **OK**

### Distant entfernen

1. **Git → Manage Remotes...**
2. Wähle den Distant
3. Klicke **Remove**
4. Bestätigen

### Distant URL ändern

1. **Git → Manage Remotes...**
2. Wähle den Distant
3. Klicke **Modifier**
4. Ändere die URL
5. Speichern

## Authentifizierung

### HTTPS mit Token

Für GitHub, GitLab etc.:
1. Erstelle einen Personal Access Token
2. Beim ersten Push/Pull wirst du nach Credentials gefragt
3. Gib Benutzername und Token ein

### SSH-Schlüssel

Für SSH-URLs (`git@github.com:...`):
1. SSH-Schlüssel muss auf deinem System eingerichtet sein
2. Öffentlicher Schlüssel muss beim Distant hinterlegt sein

## Häufige Workflows

### Täglicher Workflow

```
1. Fetch (Ctrl+Shift+F) - Was gibt's Neues?
2. Pull (Ctrl+Shift+L) - Änderungen holen
3. Arbeiten und committen
4. Push (Ctrl+Shift+P) - Änderungen teilen
```

### Fork Workflow

```
1. Fork auf GitHub erstellen
2. Fork klonen
3. Upstream Remote hinzufügen
4. Von upstream pullen
5. Zu origin pushen
6. Pull Request erstellen
```

## Tastaturkürzel

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Shift+F` | Fetch |
| `Ctrl+Shift+L` | Pull |
| `Ctrl+Shift+P` | Push |

## Fehlerbehebung

### "Authentication failed"

- Token abgelaufen? Neuen erstellen
- Richtige Permissions? Token braucht `repo` Scope
- SSH-Schlüssel korrekt? `ssh -T git@github.com` testen

### "Push rejected"

- Pull zuerst ausführen
- Konflikte lösen
- Erneut pushen

### "Dépôt not found"

- URL korrekt?
- Zugriff auf das Dépôt?
- Private Repo? Authentifizierung prüfen

## Nächste Schritte

- Verstehe [Remotes](../concepts/remotes.md) konzeptionell
- Lerne [Branches](branches.md) zu verwalten
- Erkunde [Merging](../concepts/merging.md) für Konfliktlösung
