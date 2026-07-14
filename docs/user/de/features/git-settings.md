# Git-Konfiguration

Der **Git-Konfiguration**-Dialog verwaltet alle Git-bezogenen Einstellungen separat von den [Anwendungseinstellungen](settings.md). Diese Trennung stellt sicher, dass die Einstellungen sofort öffnen, während die Git-Werte im Hintergrund geladen werden.

## Git-Konfiguration öffnen

- **Menü:** Edit → Git Configuration...

Beim Öffnen erscheint ein Fortschrittsdialog, während die Git-Konfigurationswerte aus `git config --global` gelesen werden. Dies vermeidet UI-Hänger, besonders auf langsameren Systemen.

## Git Backend

| Backend | Beschreibung |
|---------|--------------|
| **Auto** (Standard) | Automatische Auswahl des besten Backends |
| **pygit2** | Native Python-Bibliothek, schneller |
| **Git CLI** | Verwendet das installierte `git` Tool |

## Identity

- **User Name**: Dein Name für Commits
- **User Email**: Deine E-Mail-Adresse (Formatprüfung aktiv)

> **Hinweis:** Liest und schreibt `git config --global user.name / user.email`.

## Repository Defaults

- **Default Branch**: Standard-Branch-Name für neue Repositories (Standard: `main`)
- **Line Endings**: Zeilenenden-Konvertierung (`core.autocrlf`)
  - **(not set)** — Keine Änderung
  - **true** — CRLF bei Checkout, LF bei Commit (Windows)
  - **input** — LF nur bei Commit (Linux/macOS)
  - **false** — Keine Konvertierung

## Pull & Push

- **Pull Strategy**: Pull-Verhalten (`pull.rebase`)
  - **false** — Merge (Standard-Git-Verhalten)
  - **true** — Rebase auf Remote
  - **merges** — Rebase mit Beibehaltung lokaler Merges
- **Push Default**: Push-Verhalten (`push.default`)
  - **simple** — Aktuellen Branch zu Upstream pushen
  - **current** — Zu gleichnamigem Remote-Branch pushen
  - **matching** — Alle passenden Branches pushen

## Clone Settings

- **Default Clone Directory**: Standard-Verzeichnis für `git clone` (Pfadprüfung aktiv)

## Warnungen

- **Warn about uncommitted changes when switching branches**: Warnung beim Branch-Wechsel mit ungespeicherten Änderungen (Standard: ein)

## Git Aliases

Verwalte globale Git-Aliases (`git config --global alias.*`):
- Tabelle zeigt alle konfigurierten Aliases mit Alias-Name und Kommando
- **Add**: Neuen Alias hinzufügen
- **Remove**: Ausgewählten Alias entfernen

Aliases werden beim Speichern (OK) in die Git-Konfiguration geschrieben.

## Standardwerte wiederherstellen

Klicke **Restore Defaults** um Verhaltenseinstellungen (Backend, Branch, Zeilenenden, Pull/Push) auf Standardwerte zurückzusetzen.

> **Hinweis:** Git Identity und Git Aliases werden nicht zurückgesetzt, da dies zu destruktiv wäre.

## Nächste Schritte

- Passe Erscheinungsbild und Editor in den [Einstellungen](settings.md) an
- Erkunde die [Tastaturkürzel](../keyboard-shortcuts.md)
- Lerne die [Remote-Operationen](remote-operations.md) kennen
