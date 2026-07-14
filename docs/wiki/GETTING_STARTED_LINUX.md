# PyGitMerge – Erste Schritte (Linux)

Diese Anleitung beschreibt die Installation und Einrichtung von PyGitMerge unter Linux.

**Zeitaufwand:** ca. 5–10 Minuten

---

## Voraussetzungen

- **Python 3.10** oder höher
- **Git** installiert
- **libgit2** (wird von pygit2 benötigt)

### libgit2 installieren

**Ubuntu / Debian:**
```bash
sudo apt-get update
sudo apt-get install libgit2-dev
```

**Fedora / RHEL:**
```bash
sudo dnf install libgit2-devel
```

**Arch Linux:**
```bash
sudo pacman -S libgit2
```

---

## Installation

### 1. Repository klonen

```bash
git clone https://github.com/andreasfreyer/GITclient.git
cd GITclient
```

### 2. Virtual Environment erstellen

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

### 4. Starten

```bash
./run.sh
```

Alternativ:
```bash
source .venv/bin/activate
python -m pygitmerge
```

---

## Weiter mit dem Tutorial

PyGitMerge ist installiert! Starten Sie jetzt mit dem Tutorial:

**[Tutorial Teil 1: Grundlagen](TUTORIAL_PART1_INTRODUCTION.md)** – Commit, Branch, Merge, Pull & Push in 30 Minuten lernen.

---

## Training-Repos neu erstellen

Falls Sie die Übungen wiederholen möchten, können Sie die Training-Repos jederzeit neu erstellen:

1. Starten Sie PyGitMerge
2. Menü: **Hilfe → Training-Repos erstellen**
3. Speicherort wählen – fertig!

> **Tipp:** Beim ersten Start bietet PyGitMerge automatisch an, Training-Repos zu erstellen. Falls Sie das übersprungen haben, nutzen Sie den Menüpunkt.

---

## Hilfe und Support

- **Im Programm:** Hilfe-Menü, Assistent (`F9`), Hilfe-Buttons (`?`)
- **Probleme:** Starten Sie PyGitMerge über das Terminal – Fehlermeldungen werden direkt in der Konsole angezeigt
