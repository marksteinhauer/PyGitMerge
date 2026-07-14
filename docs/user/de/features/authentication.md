# Authentifizierung

**Authentifizierung** ist der Prozess, mit dem du dich gegenueber einem Git-Server (wie GitHub, GitLab oder Bitbucket) identifizierst. PyGitMerge unterstuetzt verschiedene Authentifizierungsmethoden.

## Wann brauche ich Authentifizierung?

Du brauchst Authentifizierung fuer:
- **Push**: Aenderungen auf einen Server hochladen
- **Pull/Fetch von privaten Repositories**: Aenderungen von privaten Repos abrufen
- **Clone von privaten Repositories**: Private Repos herunterladen

Du brauchst **keine** Authentifizierung fuer:
- Clone/Pull/Fetch von oeffentlichen Repositories (nur lesen)

## Authentifizierungsmethoden

### 1. SSH-Schluessel (Empfohlen)

SSH ist die sicherste und bequemste Methode. Einmal eingerichtet, musst du nie wieder ein Passwort eingeben.

PyGitMerge unterstuetzt SSH nativ ueber die pygit2-Bibliothek. Das bedeutet:
- **Kein externes SSH-Tool erforderlich** - SSH funktioniert out-of-the-box
- **Automatische Schluessel-Erkennung** - Findet Schluessel in `~/.ssh/`
- **SSH-Agent-Unterstuetzung** - Nutzt vorhandene SSH-Agent-Sitzungen
- **Passphrase-Dialog** - Bei geschuetzten Schluesseln erscheint ein Dialog

#### Unterstuetzte Schluesseltypen

- **Ed25519** (empfohlen, modern und sicher)
- **RSA** (4096-bit empfohlen)
- **ECDSA**
- **DSA** (veraltet, nicht empfohlen)

#### Voraussetzungen

1. Ein SSH-Schluesselpaar auf deinem Computer
2. Der oeffentliche Schluessel muss beim Git-Server hinterlegt sein

#### SSH-Schluessel erstellen

**Linux/macOS (Terminal):**
```bash
ssh-keygen -t ed25519 -C "deine@email.de"
```

**Windows (PowerShell oder Git Bash):**
```bash
ssh-keygen -t ed25519 -C "deine@email.de"
```

Der Schluessel wird standardmaessig in `~/.ssh/id_ed25519` gespeichert.

#### Oeffentlichen Schluessel hinterlegen

1. Kopiere den Inhalt von `~/.ssh/id_ed25519.pub`
2. Fuege ihn bei deinem Git-Provider hinzu:
   - **GitHub**: Settings -> SSH and GPG keys -> New SSH key
   - **GitLab**: Preferences -> SSH Keys
   - **Bitbucket**: Personal settings -> SSH keys

#### SSH-URL verwenden

Verwende SSH-URLs beim Klonen:
```
git@github.com:username/repository.git
git@gitlab.com:username/repository.git
```

Statt HTTPS-URLs:
```
https://github.com/username/repository.git
```

#### SSH-Agent

Der SSH-Agent speichert deine entschluesselten Schluessel im Speicher, sodass du die Passphrase nur einmal eingeben musst.

**Linux:**
```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
```

**Windows (OpenSSH):**
Der OpenSSH Authentication Agent sollte als Dienst laufen.

**macOS:**
Der Schluesselring verwaltet SSH-Keys automatisch.

### 2. Personal Access Token (HTTPS)

Fuer HTTPS-URLs brauchst du ein Personal Access Token (PAT) statt deines Passworts.

#### Token erstellen

**GitHub:**
1. Gehe zu [github.com/settings/tokens](https://github.com/settings/tokens)
2. "Generate new token (classic)"
3. Waehle Scopes: mindestens `repo`
4. Kopiere den Token (wird nur einmal angezeigt!)

**GitLab:**
1. Gehe zu User Settings -> Access Tokens
2. Erstelle einen Token mit `read_repository` und `write_repository`
3. Kopiere den Token

**Bitbucket:**
1. Gehe zu Personal settings -> App passwords
2. Erstelle ein App-Passwort mit Repository-Rechten

#### Token verwenden

Wenn PyGitMerge nach Credentials fragt:
- **Benutzername**: Dein Git-Benutzername
- **Passwort**: Der Token (NICHT dein echtes Passwort!)

#### Token speichern

PyGitMerge kann Tokens speichern:
1. Aktiviere "Credentials speichern" im Dialog
2. Der Token wird sicher im System-Keyring gespeichert:
   - **Windows**: Windows Credential Manager
   - **macOS**: Keychain
   - **Linux**: GNOME Keyring oder KWallet

### 3. Git Credential Manager

Wenn du Git for Windows installiert hast, ist der Git Credential Manager (GCM) dabei. Er speichert Credentials automatisch.

PyGitMerge nutzt den GCM, wenn er installiert ist:
1. Beim ersten Push/Pull oeffnet sich ein Browser-Fenster
2. Melde dich an
3. Die Credentials werden automatisch gespeichert

## Haeufige Szenarien

### Szenario 1: Erstes Push zu GitHub (HTTPS)

1. Du hast ein Repo geklont mit `https://github.com/...`
2. Du machst Aenderungen und willst pushen
3. PyGitMerge fragt nach Credentials
4. Gib deinen GitHub-Benutzernamen ein
5. Gib einen Personal Access Token als Passwort ein
6. Aktiviere "Credentials speichern"

### Szenario 2: SSH mit Passphrase

1. Dein SSH-Schluessel ist mit einer Passphrase geschuetzt
2. PyGitMerge fragt nach der Passphrase
3. Gib die Passphrase ein
4. Optional: "Fuer diese Sitzung merken"

### Szenario 3: Firmen-Repository hinter Proxy

1. Gehe zu **Bearbeiten -> Einstellungen -> Netzwerk**
2. Konfiguriere den Proxy:
   - Proxy-Adresse
   - Port
   - Optional: Benutzername/Passwort
3. PyGitMerge nutzt den Proxy fuer alle Remote-Operationen

### Szenario 4: Azure DevOps

Azure DevOps unterstuetzt:
- Personal Access Tokens (wie GitHub)
- Azure AD Authentifizierung (ueber Git Credential Manager)

Empfehlung: Installiere den [Git Credential Manager](https://github.com/git-ecosystem/git-credential-manager) fuer die beste Erfahrung.

## Fehlerbehebung

### "Authentication failed"

**Moegliche Ursachen:**
- Token abgelaufen -> Neuen Token erstellen
- Falsche Permissions -> Token braucht `repo` Scope
- Falscher Benutzername -> Pruefe Gross-/Kleinschreibung

**Loesung:**
1. Erstelle einen neuen Token
2. Loesche alte gespeicherte Credentials
3. Versuche es erneut

### "Permission denied (publickey)"

**Ursache:** SSH-Schluessel nicht erkannt

**Loesungen:**
1. Pruefe ob der SSH-Agent laeuft: `ssh-add -l`
2. Fuege den Schluessel hinzu: `ssh-add ~/.ssh/id_ed25519`
3. Pruefe ob der oeffentliche Schluessel hinterlegt ist
4. Teste die Verbindung: `ssh -T git@github.com`

### "Could not read from remote repository"

**Moegliche Ursachen:**
- Repository existiert nicht
- Kein Zugriff auf privates Repository
- URL ist falsch

**Loesung:**
1. Pruefe die Repository-URL
2. Stelle sicher dass du Zugriff hast
3. Pruefe deine Authentifizierung

### Gespeicherte Credentials loeschen

**Windows:**
1. Oeffne "Anmeldeinformationsverwaltung"
2. Suche nach `git:https://github.com`
3. Loesche den Eintrag

**macOS:**
1. Oeffne "Schluesselbundverwaltung"
2. Suche nach `github.com`
3. Loesche den Eintrag

**Linux (GNOME):**
1. Oeffne "Passwoerter und Schluessel" (Seahorse)
2. Suche nach dem Eintrag
3. Loesche ihn

## Best Practices

### Sicherheit

1. **Verwende SSH statt HTTPS** wenn moeglich
2. **Schuetze SSH-Schluessel mit Passphrase**
3. **Verwende Token statt Passwoerter** fuer HTTPS
4. **Beschraenke Token-Berechtigungen** auf das Noetige
5. **Setze Ablaufdatum fuer Tokens**
6. **Teile niemals SSH-Private-Keys oder Tokens**

### Bequemlichkeit

1. **Nutze den SSH-Agent** um Passphrases zu cachen
2. **Speichere Credentials** im System-Keyring
3. **Verwende Git Credential Manager** auf Windows
4. **Richte SSH-Config ein** fuer mehrere Keys

### SSH-Config Beispiel

Fuer mehrere Accounts (z.B. privat + Firma):

```
# ~/.ssh/config

# Privater GitHub Account
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_private

# Firmen GitHub Account
Host github-work
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_work
```

Dann klonen mit:
```
git clone git@github-work:firma/repo.git
```

## Tastaturkuerzel

| Aktion | Kuerzel |
|--------|---------|
| Push | `Strg+Shift+P` |
| Pull | `Strg+Shift+L` |
| Fetch | `Strg+Shift+F` |

## Naechste Schritte

- Lerne mehr ueber [Remote Operations](remote-operations.md)
- Verstehe [Remotes](../concepts/remotes.md) konzeptionell
- Siehe [Fehlerbehebung](../troubleshooting/common-issues.md) fuer weitere Hilfe
