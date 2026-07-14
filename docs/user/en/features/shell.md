# Git Shell

Die **Git Shell** ist eine integrierte Terminal-Konsole mit echtem Bash-Feeling. Sie bietet direkten Zugriff auf Git-Befehle mit Tab-Completion, History und Built-in Commands.

## Shell öffnen

- **Menü**: View → Shell
- **Tastenkürzel**: `Ctrl+Shift+T`
- **Tab**: Klick auf ">_ Shell" Tab im unteren Panel

## Übersicht

```
┌─────────────────────────────────────────────────────────────────────┐
│ [📋 Git Commands] [>_ Shell]                                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ~/PyGitMerge (main) $ git status                                   │
│  On branch main                                                     │
│  Changes not staged for commit:                                     │
│          modified:   src/auth.py                                    │
│          modified:   src/user.py                                    │
│                                                                     │
│  Untracked files:                                                   │
│          docs/README.md                                             │
│                                                                     │
│  ~/PyGitMerge (main *) $ █                                          │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## Eigenschaften

### Terminal-Look

- **Schwarzer Hintergrund** - Unabhängig vom App-Theme
- **Monospace Font** - Consolas, Monaco, oder Courier New
- **ANSI-Farben** - Rot für gelöschte Dateien, Grün für neue Dateien, etc.
- **Block-Cursor** - Wie in einem echten Terminal

### Intelligenter Prompt

Der Prompt zeigt den aktuellen Status an:

```
~/RepoName (branch *+) $
```

**Komponenten:**
- `~/RepoName` - Repository-Name (blau)
- `(branch)` - Aktueller Branch (cyan)
- `*` - Uncommitted changes (gelb)
- `+` - Staged changes (gelb)
- `↑3` - 3 Commits ahead (gelb)
- `↓2` - 2 Commits behind (gelb)
- `$` - Command-Prompt

**Beispiele:**
- `~/myapp (main) $` - Clean state auf main
- `~/myapp (feature *) $` - Feature-Branch mit unstaged changes
- `~/myapp (main +) $` - Staged changes auf main
- `~/myapp (main *+ ↑2) $` - Staged + unstaged, 2 commits ahead

## Git-Befehle ausführen

### Direkte Eingabe

Tippe Git-Befehle direkt nach dem Prompt:

```bash
git status
git log --oneline
git checkout -b feature
git add .
git commit -m "Add feature"
git push origin main
```

**Hinweis:** Das `git` Präfix ist optional für bekannte Subcommands:
```bash
status       # Wird zu: git status
checkout main  # Wird zu: git checkout main
```

### Farbiger Output

Git-Ausgaben werden automatisch mit Farben dargestellt:

- **Rot** - Gelöschte Dateien, unstaged changes
- **Grün** - Neue Dateien, staged changes
- **Gelb** - Modified files
- **Blau** - Branch-Namen
- **Cyan** - Commits, Tags

## Tab-Completion

Drücke `Tab` für intelligente Vervollständigung.

### Git-Commands

```bash
git ch<TAB>           → git checkout
git sta<TAB>          → git status
git co<TAB>           → git commit
```

### Branches

```bash
git checkout ma<TAB>  → git checkout main
git merge fea<TAB>    → git merge feature-login
```

### Flags

```bash
git commit --<TAB>    → Zeigt: --message, --amend, --all, ...
git log --one<TAB>    → git log --oneline
```

### Dateien

```bash
git add src/<TAB>     → Zeigt Dateien in src/
cat README<TAB>       → cat README.md
```

### Remotes

```bash
git push <TAB>        → Zeigt: origin, upstream, ...
git fetch or<TAB>     → git fetch origin
```

### Multiple Matches

Bei mehreren Matches öffnet sich ein Popup:

```bash
git checkout f<TAB>
┌──────────────────────────┐
│ feature-conflict         │
│ feature/logging-changes  │
│ feature/neuer-test       │
└──────────────────────────┘
```

Navigiere mit ↑/↓ und wähle mit Enter.

## Built-in Commands

Die Shell unterstützt viele Shell-Commands nativ:

### Dateisystem

| Command | Beschreibung | Beispiel |
|---------|--------------|----------|
| `ls [path]` | Liste Dateien | `ls src/` |
| `ll [path]` | Liste detailliert | `ll` |
| `cat <file>` | Zeige Dateiinhalt | `cat README.md` |
| `pwd` | Aktuelles Verzeichnis | `pwd` |
| `cd <dir>` | Verzeichnis wechseln | `cd src/` |
| `mkdir <dir>` | Verzeichnis erstellen | `mkdir docs/` |
| `rmdir <dir>` | Leeres Verzeichnis löschen | `rmdir tmp/` |
| `rm <file>` | Datei löschen | `rm test.txt` |
| `cp <src> <dst>` | Datei kopieren | `cp a.txt b.txt` |
| `mv <src> <dst>` | Datei verschieben | `mv old.txt new.txt` |
| `touch <file>` | Datei erstellen | `touch TODO.md` |

### Editor

| Command | Beschreibung | Beispiel |
|---------|--------------|----------|
| `vi <file>` | Editor öffnen | `vi src/main.py` |
| `vim <file>` | Editor öffnen | `vim README.md` |
| `nano <file>` | Editor öffnen | `nano config.json` |

**Hinweis:** Öffnet einen grafischen Editor-Dialog, nicht vim im Terminal.

### History & Hilfe

| Command | Beschreibung | Beispiel |
|---------|--------------|----------|
| `history` | Zeige Command-History | `history` |
| `history -c` | Lösche History | `history -c` |
| `aliases` | Zeige Git-Aliases | `aliases` |
| `help` | Zeige Hilfe | `help` |
| `clear` | Console leeren | `clear` |
| `echo <text>` | Text ausgeben | `echo "Hello"` |

### cd Command - Sicherheit

Das `cd` Command ist **auf das Repository beschränkt**:

```bash
cd src              ✓ Erlaubt - Unterverzeichnis
cd ..               ✓ Erlaubt - Zurück im Repo
cd                  ✓ Erlaubt - Zum Repo-Root
cd -                ✓ Erlaubt - Vorheriges Verzeichnis
cd /home/other      ✗ BLOCKIERT - Außerhalb des Repos
cd ../../..         ✗ BLOCKIERT - Würde Repo verlassen
```

**Fehler bei Versuch das Repo zu verlassen:**
```
cd: Cannot leave repository directory
```

## Command History

### Navigation

- **↑** - Vorheriger Command
- **↓** - Nächster Command
- **Wiederholte ↑** - Durch gesamte History navigieren

Die History wird in `~/.pygitmerge/console_history` gespeichert und bleibt über Sessions hinweg erhalten.

### History anzeigen

```bash
history
```

Zeigt alle Commands mit Nummern:

```
   1  git status
   2  git add .
   3  git commit -m "Initial commit"
   4  git push origin main
```

### History löschen

```bash
history -c
```

## Git Aliases

Aliases aus `~/.gitconfig` werden automatisch erkannt und ausgeführt.

### Aliases anzeigen

```bash
aliases
```

Zeigt alle konfigurierten Git-Aliases:

```
Git Aliases:
  co    → checkout
  ci    → commit
  st    → status
  br    → branch
  lg    → log --oneline --graph --decorate
```

### Aliases verwenden

```bash
co main         # Wird zu: git checkout main
ci -m "Fix"     # Wird zu: git commit -m "Fix"
st              # Wird zu: git status
```

## Tastenkürzel

| Taste | Funktion |
|-------|----------|
| **↑ / ↓** | Command-History navigieren |
| **Tab** | Tab-Completion |
| **Enter** | Command ausführen |
| **Ctrl+L** | Console leeren (clear) |
| **Ctrl+C** | Aktuelle Eingabe abbrechen |
| **Home** | Cursor zum Prompt-Ende |
| **End** | Cursor ans Zeilen-Ende |
| **Backspace** | Löschen (nicht über Prompt-Grenze) |
| **Escape** | Completion-Popup schließen |

## Beispiele

### Basis-Workflow

```bash
# Status checken
git status

# Branch erstellen
git checkout -b feature/login

# Dateien ansehen
ls src/
cat src/auth.py

# Änderungen machen
vi src/auth.py
# (Editor öffnet sich)

# Committen
git add src/auth.py
git commit -m "Add login feature"

# Pushen
git push origin feature/login
```

### Mit Tab-Completion

```bash
git che<TAB>out fea<TAB>     # → git checkout feature/login
git add s<TAB>auth<TAB>      # → git add src/auth.py
git pus<TAB> ori<TAB> fea<TAB>  # → git push origin feature/login
```

### Mit Aliases

Aliases in `~/.gitconfig`:
```ini
[alias]
    co = checkout
    ci = commit
    st = status
    lg = log --oneline --graph --all
```

In der Shell:
```bash
co main          # checkout main
st               # status
lg               # schöner log
ci -m "Update"   # commit
```

### Editor verwenden

```bash
# Neue Datei erstellen und bearbeiten
touch TODO.md
vi TODO.md
# (Editor öffnet sich)

# Bestehende Datei bearbeiten
vim src/config.py
# (Editor öffnet sich)
```

### Navigation

```bash
# In Unterverzeichnis wechseln
cd src/
pwd                    # ~/myapp/src

# Dateien auflisten
ls
ll                     # detailliert

# Zurück zum Root
cd
pwd                    # ~/myapp

# Zum vorherigen Verzeichnis
cd -
pwd                    # ~/myapp/src
```

## Vorteile

### 🎓 Lernen

- Lerne Git-Befehle durch direktes Tippen
- Tab-Completion zeigt verfügbare Optionen
- Schneller Übergang zur Kommandozeile später

### ⚡ Geschwindigkeit

- Schneller als Menüs und Buttons
- Tab-Completion spart Tipparbeit
- History vermeidet wiederholtes Tippen
- Keine Mausbewegungen nötig

### 🔧 Flexibilität

- Alle Git-Befehle verfügbar (nicht nur die in der GUI)
- Kombiniere Built-in Commands mit Git
- Nutze deine bestehenden Git-Aliases

### 🎨 Vertrautheit

- Fühlt sich an wie Git Bash oder Terminal
- ANSI-Farben wie gewohnt
- Prompt zeigt Branch-Status wie in der Shell

## Tipps

- **Auto-Git-Prefix:** Bekannte Git-Commands funktionieren auch ohne `git` Präfix
- **Completion-Popup:** Bei mehreren Matches erscheint automatisch ein Popup
- **Persistente History:** Commands bleiben über App-Neustarts erhalten
- **cd Sicherheit:** Du kannst das Repository nicht verlassen - keine versehentlichen `rm -rf` Operationen außerhalb
- **Editor-Dialog:** `vi/vim/nano` öffnen einen grafischen Editor, nicht das Terminal-Tool

## Limitierungen

- **Repository-gebunden:** Console funktioniert nur wenn ein Repository geöffnet ist
- **cd Beschränkung:** Kann Repository nicht verlassen (Sicherheits-Feature)
- **Kein Piping:** Shell-Pipes (`|`) und Redirects (`>`) werden nicht unterstützt
- **Keine Variablen:** Shell-Variablen (`$VAR`) werden nicht unterstützt
- **Keine Scripting:** Loops, if/else, etc. nicht verfügbar

## Theme-Hinweis

Die Shell hat ein **festes Terminal-Theme** (schwarzer Hintergrund, helle Schrift), unabhängig vom gewählten App-Theme. Das ist beabsichtigt, weil:

- Terminals haben einen universellen Look
- ANSI-Farben sind für dunkle Hintergründe optimiert
- Konsistente Erfahrung über alle Themes hinweg

## Integration mit GUI

Die Shell ist vollständig in die GUI integriert:

- **Nach Commands:** Automatischer Refresh der Changes View
- **Git Commands Panel:** Alle Shell-Commands werden geloggt
- **Editor-Dialog:** `vi/vim/nano` öffnen den grafischen Editor
- **File Completion:** Kennt alle Dateien im Repository

---

**Tipp:** Für Power-User ist die Shell oft schneller als die GUI. Nutze `Tab` und `↑` exzessiv!
