# SSH Configuration

When you transfer code with `git push` or `git pull` over SSH, Git needs
two things: an *SSH program* that establishes the secure connection, and an
*SSH key* that identifies you to the server — similar to a digital house key.

## The Most Common Problem on Windows

On Windows there are two different SSH programs:

- **Git Bash SSH** (`Git\usr\bin\ssh.exe`): Comes with the Git installation.
  Runs in Git Bash with its own SSH agent that has your key loaded.
- **Windows System SSH** (`C:\Windows\System32\OpenSSH\ssh.exe`): Built into
  Windows. Uses the Windows OpenSSH service, which is often disabled or
  doesn't know your key.

If you can push in **Git Bash** but get `Permission denied (publickey)` in
PyGitMerge or the CMD window, it's because Git is using the wrong SSH program.

---

## SSH Program {#ssh-programm}

Here you specify which SSH program Git should use.

**How do I find the correct path?**

Click **Auto-Detect** — PyGitMerge will automatically search for the best
SSH program on your computer.

If that doesn't work: Open Git Bash and type:
```bash
which ssh
```
The displayed path (e.g. `/usr/bin/ssh` or
`C:/Program Files/Git/usr/bin/ssh`) is the correct one.

---

## SSH Key File {#ssh-key}

Your private SSH key is usually located at
`C:\Users\YOURNAME\.ssh\` (Windows) or `~/.ssh/` (Linux/macOS).

Typical file names:
- `id_ed25519` — recommended (modern, more secure)
- `id_rsa` — older format, but widely used
- `id_ecdsa`

Always select the file **without** the `.pub` extension. The `.pub` file is
your public key, which is stored on your Git server. The file without `.pub`
is your private key, which must never be shared.

This field is **optional** — if left empty, SSH will automatically look for
a matching key.

---

## Permissions {#permissions}

SSH is deliberately strict: if other users on your computer could access
your private key, SSH will refuse to use the key — even if everything else
is correct.

If PyGitMerge reports "permissions too open", click **Fix Permissions**.
PyGitMerge will automatically set the correct access rights (only you can
read the key).

---

## Test Connection {#connection-test}

Click **Test Connection** to check whether SSH authentication works with
the selected settings. PyGitMerge will show you directly whether the
connection succeeds or what went wrong.

---

## Auto-Detect {#auto-detect}

The **Auto-Detect** button automatically searches for:

1. The SSH installation from your Git installation (preferred)
2. Other SSH programs on your system
3. SSH keys in `~/.ssh/` (Ed25519 is preferred)

Both fields are then filled in automatically. You can always adjust the
values manually.

---

## Test Host {#test-host}

The "Test host" field in the connection test specifies which server the SSH
connection is checked against.

PyGitMerge automatically fills this field from the currently opened
repository — if you have a project from `git.example.com` open,
`git.example.com` is automatically used as the test host.

**When to adjust manually?**

- No repository open: PyGitMerge uses `github.com` as fallback. If your
  server is different, enter it manually.
- You want to test a specific server regardless of the open project.

**Format:** Enter only the hostname, without `git@` or path — e.g.
`git.example.com` instead of `git@git.example.com:team/project`.

---

## SSH Authentication Error {#ssh-fehler-dialog}

When you push or fetch and PyGitMerge shows the "SSH Authentication
Failed" dialog, Git could not establish an SSH connection to the server.
The most common reason on Windows: Git is using the wrong SSH program.

**What to do?**

Click "Open SSH settings" — PyGitMerge jumps directly to the SSH tab in
the Git Configuration. Click **Auto-Detect** there and then
**Test Connection**.

If the test succeeds, try the push again.

**If the test fails:**

- Check that your SSH key is registered with your Git server
  (GitHub → Settings → SSH Keys, GitLab → User Settings → SSH Keys)
- Check that your key permissions are correct (PyGitMerge shows a warning
  if not — click "Fix Permissions")
- See [Port 22 blocked](#port-blocked) if you work in an enterprise
  environment

---

## PuTTY and Pageant (Enterprise Environments) {#putty-pageant}

In some organizations — typically banks, insurance companies and
government agencies — **PuTTY** is the standard SSH client instead of
OpenSSH. Git then communicates via `plink.exe` (PuTTY Link) instead of
`ssh.exe`.

**How do I know?**

If PyGitMerge's "Auto-Detect" finds a path containing `plink` (e.g.
`C:\Program Files\PuTTY\plink.exe`), you are in a PuTTY environment.
PyGitMerge shows this directly below the executable field.

**What is Pageant?**

Pageant is PuTTY's SSH agent — it stores your decrypted private key in
memory so you don't need to enter your password for every push. It runs
as an icon in the Windows system tray.

**Loading a key into Pageant:**

1. Start **Pageant** — it appears as an icon in the Windows system tray
   (small computer with a hat)
2. Right-click the Pageant tray icon → **Add Key**
3. Select your `.ppk` private key file and enter the passphrase if prompted
4. The key stays loaded until you close Pageant or log off

> **Note:** Pageant only accepts keys in PuTTY's `.ppk` format. If you
> have an OpenSSH key (e.g. `id_ed25519` or `id_rsa`), you need to convert
> it first with **PuTTYgen**:
>
> 1. Open PuTTYgen → **Conversions** → **Import key**
> 2. Select your OpenSSH private key file
> 3. Click **Save private key** → save as `.ppk`

**Important with PuTTY/plink:**

- Pageant must be running and have your key loaded before you push
- The "SSH Key File" field in PyGitMerge is not relevant with PuTTY — key
  management is handled by Pageant
- PyGitMerge automatically detects `plink.exe` and uses the correct
  environment variable (`GIT_SSH` instead of `GIT_SSH_COMMAND`)

---

## Port 22 Blocked {#port-blocked}

If the connection test fails with "Connection refused" or a timeout,
port 22 may be blocked by a firewall. This is common in enterprise
environments.

**GitHub and GitLab** allow SSH alternatively over port 443:

```
# Add to ~/.ssh/config:
Host github.com
    Hostname ssh.github.com
    Port 443
    User git

Host gitlab.com
    Hostname altssh.gitlab.com
    Port 443
    User git
```

After this change, `git push` works over port 443 — even when port 22 is
blocked.

**Internal Git servers:** Ask your administrator whether SSH is offered on
a different port, or whether VPN is required.

---

## ~/.ssh/config Preview {#ssh-config-viewer}

The SSH tab in the Git Configuration shows the current content of your
`~/.ssh/config` file. This file is the proper tool for permanent
per-server SSH settings.

**What can ~/.ssh/config do?**

You can specify per Git server:
- Which SSH key to use
- Which port to connect on
- Which username to use

Example for two different servers with different keys:

```
Host github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github

Host git.example.com
    User git
    IdentityFile ~/.ssh/id_rsa_work
    Port 22
```

Entries in `~/.ssh/config` apply to **all SSH tools simultaneously** —
Git Bash, CMD, PyGitMerge, etc.

**Edit the file:**

Click "Open in text editor" — PyGitMerge opens the file in your system's
default text editor. If the file doesn't exist yet, PyGitMerge creates it
automatically.
