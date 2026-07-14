# SSH-Konfiguration

Wenn du Code mit `git push` oder `git pull` über SSH überträgst, braucht Git
zwei Dinge: ein *SSH-Programm*, das die sichere Verbindung herstellt, und einen
*SSH-Schlüssel*, der dich gegenüber dem Server ausweist — ähnlich wie ein
digitaler Hausschlüssel.

## Das häufigste Problem auf Windows

Auf Windows gibt es zwei verschiedene SSH-Programme:

- **Git Bash SSH** (`Git\usr\bin\ssh.exe`): Kommt mit der Git-Installation.
  Läuft in Git Bash mit einem eigenen SSH-Agenten, der deinen Schlüssel geladen hat.
- **Windows-System-SSH** (`C:\Windows\System32\OpenSSH\ssh.exe`): In Windows
  eingebaut. Nutzt den Windows-OpenSSH-Dienst, der oft deaktiviert ist oder
  deinen Schlüssel nicht kennt.

Wenn du in **Git Bash** pushen kannst, aber in PyGitMerge oder der CMD-Box
die Fehlermeldung `Permission denied (publickey)` bekommst, liegt es daran,
dass Git das falsche SSH-Programm verwendet.

---

## SSH Programm {#ssh-programm}

Hier gibst du an, welches SSH-Programm Git verwenden soll.

**Wie finde ich den richtigen Pfad?**

Klicke auf **Automatisch erkennen** — PyGitMerge sucht selbstständig nach
dem besten SSH-Programm auf deinem Rechner.

Falls das nicht klappt: Öffne Git Bash und tippe:
```bash
which ssh
```
Der angezeigte Pfad (z.B. `/usr/bin/ssh` oder
`C:/Program Files/Git/usr/bin/ssh`) ist der richtige.

---

## SSH Schlüsseldatei {#ssh-key}

Dein privater SSH-Schlüssel liegt normalerweise unter
`C:\Users\DEINNAME\.ssh\` (Windows) oder `~/.ssh/` (Linux/macOS).

Typische Dateinamen:
- `id_ed25519` — empfohlen (moderner, sicherer)
- `id_rsa` — älteres Format, aber weit verbreitet
- `id_ecdsa`

Wähle immer die Datei **ohne** die `.pub`-Endung. Die `.pub`-Datei ist dein
öffentlicher Schlüssel, der bei deinem Git-Server hinterlegt ist. Die Datei
ohne `.pub` ist dein privater Schlüssel, der nie weitergegeben werden darf.

Dieses Feld ist **optional** — wenn leer, sucht SSH selbst nach einem
passenden Schlüssel.

---

## Berechtigungen {#permissions}

SSH ist bewusst streng: Wenn andere Benutzer auf deinem Rechner Zugriff auf
deinen privaten Schlüssel haben könnten, verweigert SSH die Nutzung des
Schlüssels — auch wenn alles andere korrekt wäre.

Wenn PyGitMerge "Berechtigungen zu offen" meldet, klicke auf
**Berechtigungen korrigieren**. PyGitMerge setzt die Zugriffsrechte
automatisch richtig (nur du darfst den Schlüssel lesen).

---

## Verbindung testen {#connection-test}

Klicke auf **Verbindung testen**, um zu prüfen, ob SSH-Authentifizierung
mit den gewählten Einstellungen funktioniert. PyGitMerge zeigt dir direkt,
ob die Verbindung klappt oder was schiefgelaufen ist.

---

## Automatisch erkennen {#auto-detect}

Der Button **Automatisch erkennen** sucht selbstständig:

1. Nach der SSH-Installation aus deiner Git-Installation (bevorzugt)
2. Nach anderen SSH-Programmen auf deinem System
3. Nach SSH-Schlüsseln in `~/.ssh/` (Ed25519 wird bevorzugt)

Danach werden beide Felder automatisch ausgefüllt. Du kannst die Werte
jederzeit manuell anpassen.

---

## Test-Host {#test-host}

Das Feld "Test-Host" im Verbindungstest gibt an, gegen welchen Server
die SSH-Verbindung geprüft wird.

PyGitMerge füllt dieses Feld automatisch aus dem aktuell geöffneten
Repository aus — wenn du also ein Projekt von `git.example.com` geöffnet
hast, wird automatisch `git.example.com` als Test-Host verwendet.

**Wann manuell anpassen?**

- Kein Repository geöffnet: PyGitMerge verwendet `github.com` als Fallback.
  Wenn dein Server ein anderer ist, trage ihn hier manuell ein.
- Du willst gezielt einen bestimmten Server testen, unabhängig vom
  geöffneten Projekt.

**Format:** Nur den Hostnamen eintragen, ohne `git@` oder Pfadangaben —
also z.B. `git.example.com` statt `git@git.example.com:team/project`.

---

## SSH-Fehler-Dialog {#ssh-fehler-dialog}

Wenn du pushst oder fetchst und PyGitMerge den Dialog "SSH-Authentifizierung
fehlgeschlagen" zeigt, konnte Git keine SSH-Verbindung zum Server aufbauen.
Der häufigste Grund auf Windows: Git verwendet das falsche SSH-Programm.

**Was jetzt tun?**

Klicke auf "SSH-Einstellungen öffnen" — PyGitMerge springt direkt auf den
SSH-Tab in der Git-Konfiguration. Klicke dort auf **Automatisch erkennen**
und danach auf **Verbindung testen**.

Wenn der Test erfolgreich ist, versuche den Push erneut.

**Wenn der Test fehlschlägt:**

- Prüfe ob dein SSH-Schlüssel bei deinem Git-Server hinterlegt ist
  (GitHub → Settings → SSH Keys, GitLab → User Settings → SSH Keys)
- Prüfe ob die Berechtigungen deines Schlüssels korrekt sind
  (PyGitMerge zeigt eine Warnung falls nicht — klicke dann auf
  "Berechtigungen korrigieren")
- Lies den Abschnitt [Port 22 gesperrt](#port-blocked) wenn du in einer
  Unternehmensumgebung arbeitest

---

## PuTTY und Pageant (Unternehmensumgebungen) {#putty-pageant}

In manchen Unternehmen — typisch in Banken, Versicherungen und Behörden —
ist **PuTTY** als Standard-SSH-Client installiert statt OpenSSH. Git
kommuniziert dann über `plink.exe` (PuTTY Link) statt `ssh.exe`.

**Woran erkenne ich das?**

Wenn PyGitMerge bei "Automatisch erkennen" einen Pfad findet, der `plink`
im Namen enthält (z.B. `C:\Program Files\PuTTY\plink.exe`), bist du in
einer PuTTY-Umgebung. PyGitMerge zeigt das direkt unter dem
Executable-Feld an.

**Was ist Pageant?**

Pageant ist der SSH-Agent von PuTTY — er speichert deinen entschlüsselten
privaten Schlüssel im Arbeitsspeicher, sodass du dein Passwort nicht bei
jedem Push eingeben musst. Er läuft als Icon in der Windows-Taskleiste.

**Schlüssel in Pageant laden:**

1. Starte **Pageant** — es erscheint als Icon in der Windows-Taskleiste
   (kleiner Computer mit Hut)
2. Rechtsklick auf das Pageant-Icon in der Taskleiste → **Add Key**
3. Wähle deine `.ppk`-Schlüsseldatei und gib die Passphrase ein, falls nötig
4. Der Schlüssel bleibt geladen, bis du Pageant schließt oder dich abmeldest

> **Hinweis:** Pageant akzeptiert nur Schlüssel im `.ppk`-Format von PuTTY.
> Falls du einen OpenSSH-Schlüssel hast (z.B. `id_ed25519` oder `id_rsa`),
> musst du ihn zuerst mit **PuTTYgen** konvertieren:
>
> 1. PuTTYgen öffnen → **Conversions** → **Import key**
> 2. Deine OpenSSH-Schlüsseldatei auswählen
> 3. **Save private key** klicken → als `.ppk` speichern

**Wichtig bei PuTTY/plink:**

- Pageant muss laufen und deinen Schlüssel geladen haben, bevor du pushst
- Das Feld "SSH Schlüsseldatei" in PyGitMerge ist bei PuTTY nicht relevant —
  die Key-Verwaltung übernimmt Pageant
- PyGitMerge erkennt `plink.exe` automatisch und verwendet die richtige
  Umgebungsvariable (`GIT_SSH` statt `GIT_SSH_COMMAND`)

---

## Port 22 gesperrt {#port-blocked}

Wenn der Verbindungstest mit "Connection refused" oder einem Timeout
scheitert, ist Port 22 möglicherweise durch eine Firewall gesperrt.
Das ist in Unternehmensumgebungen häufig.

**GitHub und GitLab** erlauben SSH alternativ über Port 443:

```
# In ~/.ssh/config eintragen:
Host github.com
    Hostname ssh.github.com
    Port 443
    User git

Host gitlab.com
    Hostname altssh.gitlab.com
    Port 443
    User git
```

Nach dieser Änderung funktioniert `git push` über Port 443 — auch wenn
Port 22 gesperrt ist.

**Firmeninterne Git-Server:** Frage deinen Administrator, ob SSH über
einen anderen Port angeboten wird, oder ob VPN erforderlich ist.

---

## ~/.ssh/config Vorschau {#ssh-config-viewer}

Der SSH-Tab in der Git-Konfiguration zeigt den aktuellen Inhalt deiner
`~/.ssh/config`-Datei. Diese Datei ist das eigentlich richtige Werkzeug
für dauerhafte SSH-Einstellungen pro Server.

**Was kann ~/.ssh/config?**

Du kannst dort pro Git-Server festlegen:
- Welcher SSH-Schlüssel verwendet wird
- Über welchen Port verbunden wird
- Unter welchem Benutzernamen

Beispiel für zwei verschiedene Server mit unterschiedlichen Schlüsseln:

```
Host github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github

Host git.example.com
    User git
    IdentityFile ~/.ssh/id_rsa_work
    Port 22
```

Einträge in `~/.ssh/config` wirken für **alle SSH-Tools gleichzeitig** —
Git Bash, CMD, PyGitMerge etc.

**Datei bearbeiten:**

Klicke auf "Im Texteditor öffnen" — PyGitMerge öffnet die Datei im
Standard-Texteditor deines Systems. Falls die Datei noch nicht existiert,
legt PyGitMerge sie automatisch an.
