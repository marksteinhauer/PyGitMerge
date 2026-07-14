# Remote-Repositories

Ein **Remote** ist eine Kopie deines Repository, das auf einem Server gehostet wird. Remotes ermöglichen Backup, Zusammenarbeit und das Teilen deiner Arbeit mit anderen.

## Beliebte Remote-Hosting-Dienste

- **GitHub** - Am beliebtesten, im Besitz von Microsoft
- **GitLab** - Open-Source-Option, selbst hostbar
- **Bitbucket** - Atlassians Angebot, integriert sich mit Jira
- **Azure DevOps** - Microsofts Enterprise-Lösung

Alle funktionieren ähnlich mit PyGitMerge.

## Remotes verstehen

### Origin
Wenn du ein Repository klonst, erstellt Git automatisch einen Remote namens `origin`, der auf den Ort zeigt, von dem du geklont hast.

### Remote-Branches
Branches, die auf dem Remote existieren, werden in PyGitMerge als `origin/branch-name` angezeigt. Dies sind schreibgeschützte Referenzen - du kannst nicht direkt auf sie committen.

### Tracking-Branches
Ein lokaler Branch kann einen Remote-Branch "tracken". Dies erstellt eine Beziehung:
- `main` trackt `origin/main`
- `feature` trackt `origin/feature`

Beim Tracken weiß Git, wohin gepusht und von wo gepullt werden soll.

## Wichtige Operationen

### Fetch
**Lädt** Updates vom Remote herunter, wendet sie aber nicht an.

- Zeigt dir, was auf dem Remote neu ist
- Deine Arbeitsdateien werden nicht geändert
- Remote-Branches werden aktualisiert

Verwende: **Git -> Fetch** (`Ctrl+Shift+F`)

### Pull
**Lädt UND wendet** Updates vom Remote an.

- Holt neue Commits
- Mergt sie in deinen aktuellen Branch
- Deine Arbeitsdateien werden aktualisiert

Verwende: **Git -> Pull** (`Ctrl+Shift+L`)

### Push
**Lädt** deine Commits zum Remote hoch.

- Sendet deine neuen Commits zum Server
- Andere können jetzt deine Arbeit sehen
- Remote-Branch bewegt sich zu deinem neuesten Commit

Verwende: **Git -> Push** (`Ctrl+Shift+P`)

## Mit Remotes in PyGitMerge arbeiten

### Remote-Branches anzeigen
In der Seitenleiste erweitere den **Remotes**-Bereich, um zu sehen:
- Remote-Namen (normalerweise nur `origin`)
- Branches auf jedem Remote

### Updates pullen

1. Stelle sicher, dass du auf dem Branch bist, den du aktualisieren möchtest
2. **Git -> Pull** oder `Ctrl+Shift+L`
3. Bei Konflikten löse diese im Merge-Editor
4. Committe den Merge falls nötig

### Deine Arbeit pushen

1. Mache einige Commits auf deinem lokalen Branch
2. **Git -> Push** oder `Ctrl+Shift+P`
3. Gib Anmeldedaten ein, wenn du dazu aufgefordert wirst
4. Deine Commits sind jetzt auf dem Remote

### Einen Remote-Branch erstellen

Wenn du einen lokalen Branch pushst, der auf dem Remote nicht existiert:
1. Git erstellt den Remote-Branch
2. Richtet Tracking automatisch ein
3. Andere können jetzt deinen Branch sehen und pullen

### Einen Remote-Branch löschen

1. Rechtsklick auf den Remote-Branch
2. Wähle **Remote-Branch löschen**
3. Bestätige die Löschung

> **Warnung:** Dies löscht den Branch vom Server. Teammitglieder haben möglicherweise noch lokale Kopien.

## Häufige Workflows

### Neueste Änderungen holen

```
Fetch (sehen was neu ist) -> Überprüfen -> Pull (wenn sicher)
```

Oder einfach direkt Pullen, wenn du den eingehenden Änderungen vertraust.

### Deine Arbeit teilen

```
Commit -> Pull (neuestes holen) -> Konflikte lösen falls vorhanden -> Push
```

Pulle immer vor dem Pushen, um Ablehnung zu vermeiden.

### Arbeit an einem Remote-Branch beginnen

1. Fetche, um die neueste Branch-Liste zu erhalten
2. Finde den Branch unter Remotes
3. Doppelklicke, um ihn lokal auszuchecken

## Fehlerbehebung

### Push abgelehnt

**Ursache:** Remote hat Commits, die du nicht hast.

**Lösung:**
1. Pulle zuerst, um die Remote-Commits zu erhalten
2. Löse eventuelle Konflikte
3. Pushe erneut

### Authentifizierung fehlgeschlagen

**Ursache:** Ungültige Anmeldedaten oder abgelaufenes Token.

**Lösung:**
1. Überprüfe deinen Benutzernamen/Passwort oder Token
2. GitHub-Benutzer: Verwende Personal Access Token, nicht Passwort
3. Prüfe, ob 2FA erforderlich ist

### Kein Tracking-Branch

**Ursache:** Lokaler Branch ist nicht mit einem Remote-Branch verbunden.

**Lösung:**
1. Pushe mit `--set-upstream`-Flag (PyGitMerge macht dies automatisch beim ersten Push)
2. Oder setze Tracking manuell in den Branch-Einstellungen

## Best Practices

### Vor der Arbeit pullen
Hole die neuesten Änderungen, bevor du Modifikationen vornimmst.

### Häufig pushen
Sammle nicht zu viele lokale Commits an. Pushe regelmäßig für Backup und Sichtbarkeit.

### Aussagekräftige Branch-Namen verwenden
Remote-Branches sind für alle sichtbar. Verwende beschreibende Namen.

### Kein Force-Push auf geteilte Branches
Force-Pushing überschreibt die Historie und kann Probleme für andere verursachen. Tu es nur auf deinen eigenen Feature-Branches.

## Nächste Schritte

- Richte [Authentifizierung](../features/authentication.md) für deinen Remote ein
- Erfahre mehr über [Branches](branches.md) und Remote-Tracking
- Erkunde [Merging](merging.md) nach dem Pullen von Änderungen
