# Copyright (C) 2026 Andreas Freyer
# This file is part of PyGitMerge.
#
# PyGitMerge is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# See https://www.gnu.org/licenses/gpl-3.0 for the full license.

"""Create training repositories for PyGitMerge onboarding.

Creates 3 progressively complex training repositories using pygit2:
1. Grundlagen (Basics) - Simple repo for first commit experience
2. Branches - Repo with branches for merge/conflict training
3. Teamarbeit (Teamwork) - Bare remote + clone for push/pull training

This module contains no GUI code and can be used from both
the in-app training dialog and the standalone script.
"""

import time
from pathlib import Path
from typing import Protocol

import pygit2


class ProgressCallback(Protocol):
    """Callback for reporting progress during repo creation."""

    def __call__(self, step: int, total: int, message: str) -> None: ...


def create_training_repos(
    base_dir: Path,
    progress_callback: ProgressCallback | None = None,
) -> dict[str, Path]:
    """Create all 3 training repositories.

    Args:
        base_dir: Directory where training repos will be created.
            A 'PyGitMerge-Training' subdirectory is created inside.
        progress_callback: Optional callback(step, total, message)
            for reporting progress.

    Returns:
        Dict mapping repo names to their paths:
        {"01-Grundlagen": Path, "02-Branches": Path, "03-Teamarbeit": Path}

    Raises:
        FileExistsError: If the training directory already exists.
        OSError: If the directory cannot be created.
    """
    training_dir = base_dir / "PyGitMerge-Training"

    if training_dir.exists():
        raise FileExistsError(
            f"Training-Verzeichnis existiert bereits: {training_dir}\n"
            "Bitte löschen Sie es zuerst oder wählen Sie einen anderen Speicherort."
        )

    training_dir.mkdir(parents=True)

    total_steps = 5

    def _report(step: int, message: str) -> None:
        if progress_callback:
            progress_callback(step, total_steps, message)

    # --- Teil 1: Grundlagen ---
    _report(1, "Erstelle Repo 1: Grundlagen...")
    repo1_path = _create_grundlagen_repo(training_dir / "01-Grundlagen")

    _report(2, "Erstelle Repo 2: Branches...")
    repo2_path = _create_branches_repo(training_dir / "02-Branches")

    _report(3, "Erstelle Repo 3: Teamarbeit...")
    repo3_path = _create_teamarbeit_repo(training_dir / "03-Teamarbeit")

    # --- Teil 2: Fortgeschritten ---
    _report(4, "Erstelle Repo 4: Rebase...")
    repo4_path = _create_rebase_repo(training_dir / "04-Rebase")

    _report(5, "Erstelle Repo 5: Cherry-Pick...")
    repo5_path = _create_cherry_pick_repo(training_dir / "05-Cherry-Pick")

    return {
        "01-Grundlagen": repo1_path,
        "02-Branches": repo2_path,
        "03-Teamarbeit": repo3_path,
        "04-Rebase": repo4_path,
        "05-Cherry-Pick": repo5_path,
    }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Simulated commit timestamps (spaced 1-2 days apart, starting ~2 weeks ago)
_BASE_TIME = int(time.time()) - 14 * 86400
_TIME_OFFSET = time.localtime().tm_gmtoff // 60  # Local timezone offset in minutes


def _sig(name: str, email: str, day_offset: int = 0) -> pygit2.Signature:
    """Create a pygit2 Signature with a realistic timestamp."""
    return pygit2.Signature(name, email, _BASE_TIME + day_offset * 86400, _TIME_OFFSET)


def _commit(
    repo: pygit2.Repository,
    message: str,
    author_name: str = "Anna Beispiel",
    author_email: str = "anna@beispiel.de",
    day_offset: int = 0,
) -> pygit2.Oid:
    """Stage all changes and create a commit."""
    repo.index.read()
    repo.index.add_all()
    repo.index.write()

    tree_id = repo.index.write_tree()
    sig = _sig(author_name, author_email, day_offset)

    parents = [repo.head.target] if not repo.head_is_unborn else []

    return repo.create_commit("HEAD", sig, sig, message, tree_id, parents)


def _write_file(repo_path: Path, relative_path: str, content: str) -> None:
    """Write a file relative to the repo root, creating directories as needed."""
    file_path = repo_path / relative_path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Repo 1: Grundlagen
# ---------------------------------------------------------------------------


def _create_grundlagen_repo(repo_path: Path) -> Path:
    """Create a simple repo with ~15 files and 12 commits for basic training."""
    repo = pygit2.init_repository(str(repo_path), initial_head="main")

    # --- Commit 1: Projekt initialisiert ---
    _write_file(
        repo_path,
        "README.md",
        """\
# Projekt Alpha - Interne Dokumentation

Willkommen zum Projekt Alpha! Dieses Repository enthält die
gesamte Dokumentation und Konfiguration für unser Team.

## Inhalt

- `docs/` - Projektdokumentation
- `config/` - Konfigurationsdateien
- `scripts/` - Hilfsscripte
- `templates/` - Vorlagen
- `data/` - Beispieldaten
""",
    )
    _write_file(
        repo_path,
        ".gitignore",
        """\
# Python
__pycache__/
*.pyc
*.pyo

# OS
.DS_Store
Thumbs.db

# Editor
*.swp
*.bak
~*
""",
    )
    _commit(repo, "Projekt initialisiert", day_offset=0)

    # --- Commit 2: Dokumentation hinzugefügt ---
    _write_file(
        repo_path,
        "docs/anleitung.md",
        """\
# Anleitung

## Erste Schritte

1. Repository klonen
2. Konfiguration anpassen
3. Scripts ausführen

## Wichtige Hinweise

- Immer zuerst die neuesten Änderungen pullen
- Commit-Nachrichten aussagekräftig formulieren
- Vor dem Push alle Tests prüfen
""",
    )
    _write_file(
        repo_path,
        "docs/faq.md",
        """\
# Häufig gestellte Fragen

## Wie aktualisiere ich meine lokale Kopie?

Nutzen Sie den Pull-Button in PyGitMerge oder drücken Sie `Ctrl+Shift+L`.

## Was ist ein Branch?

Ein Branch ist ein unabhängiger Entwicklungszweig. Sie können
parallel an verschiedenen Features arbeiten, ohne sich gegenseitig
zu behindern.

## Wie löse ich einen Merge-Konflikt?

PyGitMerge öffnet automatisch den Merge-Editor, wenn ein Konflikt
auftritt. Dort können Sie die Änderungen vergleichen und die
gewünschte Version auswählen.
""",
    )
    _commit(repo, "Dokumentation hinzugefügt", day_offset=1)

    # --- Commit 3: Konfiguration erstellt ---
    _write_file(
        repo_path,
        "config/settings.yaml",
        """\
# Projekt-Einstellungen
projekt:
  name: "Projekt Alpha"
  version: "1.0.0"
  team: "Entwicklung"

datenbank:
  host: "db.intern.local"
  port: 5432
  name: "projekt_alpha"

logging:
  level: "INFO"
  datei: "logs/app.log"
""",
    )
    _write_file(
        repo_path,
        "config/users.json",
        """\
{
  "benutzer": [
    {
      "name": "Anna Beispiel",
      "email": "anna@beispiel.de",
      "rolle": "Entwicklerin"
    },
    {
      "name": "Max Muster",
      "email": "max@beispiel.de",
      "rolle": "Projektleiter"
    },
    {
      "name": "Lisa Schmidt",
      "email": "lisa@beispiel.de",
      "rolle": "Testerin"
    }
  ]
}
""",
    )
    _commit(repo, "Konfigurationsdateien erstellt", day_offset=2)

    # --- Commit 4: Scripts hinzugefügt ---
    _write_file(
        repo_path,
        "scripts/backup.sh",
        """\
#!/bin/bash
# Backup-Script für Projektdaten
# Verwendung: ./scripts/backup.sh

DATUM=$(date +%Y-%m-%d)
BACKUP_DIR="/backups/projekt-alpha"

echo "Starte Backup für $DATUM..."
mkdir -p "$BACKUP_DIR/$DATUM"

echo "Kopiere Konfiguration..."
cp -r config/ "$BACKUP_DIR/$DATUM/config/"

echo "Kopiere Dokumentation..."
cp -r docs/ "$BACKUP_DIR/$DATUM/docs/"

echo "Backup abgeschlossen: $BACKUP_DIR/$DATUM"
""",
    )
    _write_file(
        repo_path,
        "scripts/setup.py",
        """\
#!/usr/bin/env python3
\"\"\"Setup-Script für die Entwicklungsumgebung.\"\"\"

import os
import sys


def check_python_version():
    \"\"\"Prüft die Python-Version.\"\"\"
    if sys.version_info < (3, 10):
        print("Fehler: Python 3.10 oder höher erforderlich")
        sys.exit(1)
    print(f"Python {sys.version} - OK")


def create_directories():
    \"\"\"Erstellt benötigte Verzeichnisse.\"\"\"
    dirs = ["logs", "output", "temp"]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"Verzeichnis '{d}' erstellt")


if __name__ == "__main__":
    print("=== Projekt Alpha Setup ===")
    check_python_version()
    create_directories()
    print("Setup abgeschlossen!")
""",
    )
    _commit(repo, "Hilfsscripte hinzugefügt", day_offset=3)

    # --- Commit 5: Web-Templates ---
    _write_file(
        repo_path,
        "templates/report.html",
        """\
<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>Projektbericht</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>Projektbericht - Projekt Alpha</h1>
        <p class="datum">Erstellt am: <span id="datum"></span></p>
    </header>

    <main>
        <section>
            <h2>Zusammenfassung</h2>
            <p>Hier steht die Zusammenfassung des Projektfortschritts.</p>
        </section>

        <section>
            <h2>Nächste Schritte</h2>
            <ul>
                <li>Aufgabe 1</li>
                <li>Aufgabe 2</li>
                <li>Aufgabe 3</li>
            </ul>
        </section>
    </main>

    <footer>
        <p>&copy; 2026 Team Alpha</p>
    </footer>
</body>
</html>
""",
    )
    _write_file(
        repo_path,
        "templates/style.css",
        """\
/* Projektbericht Styles */

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
    color: #333;
    line-height: 1.6;
}

header {
    border-bottom: 2px solid #2c5aa0;
    padding-bottom: 10px;
    margin-bottom: 20px;
}

h1 {
    color: #2c5aa0;
}

h2 {
    color: #3a6bb5;
    border-bottom: 1px solid #ddd;
    padding-bottom: 5px;
}

.datum {
    color: #666;
    font-style: italic;
}

footer {
    margin-top: 40px;
    padding-top: 10px;
    border-top: 1px solid #ddd;
    color: #999;
    font-size: 0.9em;
}
""",
    )
    _commit(repo, "Berichtsvorlage mit Styling erstellt", day_offset=4)

    # --- Commit 6: Beispieldaten ---
    _write_file(
        repo_path,
        "data/kontakte.csv",
        """\
Name,Email,Abteilung,Telefon
Anna Beispiel,anna@beispiel.de,Entwicklung,+49 123 456-001
Max Muster,max@beispiel.de,Projektleitung,+49 123 456-002
Lisa Schmidt,lisa@beispiel.de,Qualitätssicherung,+49 123 456-003
Tom Weber,tom@beispiel.de,Entwicklung,+49 123 456-004
Sarah Klein,sarah@beispiel.de,Design,+49 123 456-005
""",
    )
    _write_file(
        repo_path,
        "data/meilensteine.csv",
        """\
Meilenstein,Datum,Status,Verantwortlich
Projektstart,2026-01-15,Abgeschlossen,Max Muster
Konzeptphase,2026-02-01,Abgeschlossen,Anna Beispiel
Prototyp,2026-02-15,In Arbeit,Tom Weber
Alpha-Release,2026-03-01,Geplant,Anna Beispiel
Beta-Release,2026-03-15,Geplant,Lisa Schmidt
Go-Live,2026-04-01,Geplant,Max Muster
""",
    )
    _commit(repo, "Beispieldaten für Kontakte und Meilensteine hinzugefügt", day_offset=5)

    # --- Commit 7: Architektur-Dokument ---
    _write_file(
        repo_path,
        "docs/architektur.md",
        """\
# Architektur-Übersicht

## Systemkomponenten

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend   │───▶│   Backend   │───▶│  Datenbank  │
└─────────────┘    └─────────────┘    └─────────────┘
```

## Technologie-Stack

| Komponente | Technologie |
|-----------|-------------|
| Frontend  | HTML/CSS/JS |
| Backend   | Python 3.12 |
| Datenbank | PostgreSQL  |
| CI/CD     | GitHub Actions |

## Verzeichnisstruktur

Die Dokumentation folgt einer klaren Struktur,
damit neue Teammitglieder sich schnell zurechtfinden.
""",
    )
    _commit(repo, "Architektur-Dokumentation erstellt", day_offset=6)

    # --- Commit 8: Changelog gestartet ---
    _write_file(
        repo_path,
        "CHANGELOG.md",
        """\
# Changelog

Alle wichtigen Änderungen an diesem Projekt werden hier dokumentiert.

## [1.0.0] - 2026-02-01

### Hinzugefügt
- Initiale Projektstruktur
- Dokumentation (Anleitung, FAQ, Architektur)
- Konfigurationsdateien (YAML, JSON)
- Hilfsscripte (Backup, Setup)
- Berichtsvorlage (HTML/CSS)
- Beispieldaten (CSV)
""",
    )
    _commit(repo, "Changelog gestartet", day_offset=7)

    # --- Commit 9: README erweitert ---
    _write_file(
        repo_path,
        "README.md",
        """\
# Projekt Alpha - Interne Dokumentation

Willkommen zum Projekt Alpha! Dieses Repository enthält die
gesamte Dokumentation und Konfiguration für unser Team.

## Inhalt

- `docs/` - Projektdokumentation
- `config/` - Konfigurationsdateien
- `scripts/` - Hilfsscripte
- `templates/` - Vorlagen
- `data/` - Beispieldaten

## Schnellstart

1. Repository mit PyGitMerge öffnen
2. Die Dateien im Dateien-Tab durchstöbern
3. Änderungen im Änderungen-Tab prüfen

## Team

| Name | Rolle |
|------|-------|
| Anna Beispiel | Entwicklerin |
| Max Muster | Projektleiter |
| Lisa Schmidt | Testerin |
| Tom Weber | Entwickler |
| Sarah Klein | Designerin |

## Lizenz

Internes Projekt - Nur für autorisierte Mitarbeiter.
""",
    )
    _commit(repo, "README mit Schnellstart und Team-Info erweitert", day_offset=8)

    # --- Commit 10: Glossar ---
    _write_file(
        repo_path,
        "docs/glossar.md",
        """\
# Glossar

## Fachbegriffe

| Begriff | Erklärung |
|---------|-----------|
| Branch | Unabhängiger Entwicklungszweig |
| Cherry-Pick | Einzelnen Commit von einem Branch auf einen anderen kopieren |
| Commit | Gespeicherter Änderungsstand |
| Diff | Vergleich zwischen zwei Versionen |
| Konflikt | Widersprüchliche Änderungen an der gleichen Stelle |
| Merge | Zusammenführen von Branches |
| Pull | Änderungen vom Server holen |
| Push | Eigene Änderungen hochladen |
| Rebase | Commits auf eine neue Basis "umverpflanzen" (linearer Verlauf) |
| Repository | Projektverzeichnis mit Git-Versionierung |
| Staging | Änderungen für den nächsten Commit vormerken |
""",
    )
    _commit(repo, "Glossar mit Git-Begriffen hinzugefügt", day_offset=9)

    # --- Commit 11: Umgebungsvariablen ---
    _write_file(
        repo_path,
        "config/environment.yaml",
        """\
# Umgebungsvariablen-Konfiguration
# ACHTUNG: Keine echten Passwörter hier speichern!

entwicklung:
  debug: true
  log_level: "DEBUG"
  api_url: "http://localhost:8080"

test:
  debug: false
  log_level: "INFO"
  api_url: "https://test.intern.local"

produktion:
  debug: false
  log_level: "WARNING"
  api_url: "https://api.intern.local"
""",
    )
    _commit(repo, "Umgebungskonfiguration für Dev/Test/Prod hinzugefügt", day_offset=10)

    # --- Commit 12: Notizen-Datei ---
    _write_file(
        repo_path,
        "docs/meeting-notizen.md",
        """\
# Meeting-Notizen

## Sprint Planning - KW 07/2026

**Teilnehmer:** Anna, Max, Lisa, Tom

### Besprochene Themen
- Projektstruktur finalisiert
- Git-Workflow festgelegt (Feature-Branches)
- Erste Meilensteine definiert

### Offene Punkte
- Zugriffsrechte für das Repository klären
- CI/CD Pipeline aufsetzen
- Code-Review-Prozess definieren

### Nächstes Meeting
- KW 08, Montag 10:00 Uhr
""",
    )
    _commit(repo, "Meeting-Notizen vom Sprint Planning hinzugefügt", day_offset=11)

    return repo_path


# ---------------------------------------------------------------------------
# Repo 2: Branches
# ---------------------------------------------------------------------------


def _create_branches_repo(repo_path: Path) -> Path:
    """Create a repo with branches for merge and conflict training."""
    repo = pygit2.init_repository(str(repo_path), initial_head="main")

    # --- Basis-Commits auf main ---
    _write_file(
        repo_path,
        "README.md",
        """\
# Team-Handbuch

Dieses Handbuch enthält alle wichtigen Informationen für unser Team.

## Kapitel

1. Einführung
2. Arbeitsweise
3. Werkzeuge

## Kontakt

Bei Fragen wenden Sie sich an das Team unter team@beispiel.de
""",
    )
    _write_file(
        repo_path,
        ".gitignore",
        """\
__pycache__/
*.pyc
.DS_Store
Thumbs.db
""",
    )
    _commit(repo, "Team-Handbuch initialisiert", day_offset=0)

    _write_file(
        repo_path,
        "kapitel/01-einfuehrung.md",
        """\
# Kapitel 1: Einführung

## Willkommen im Team!

Schön, dass Sie dabei sind. In diesem Handbuch finden Sie
alle Informationen, die Sie für einen erfolgreichen Start brauchen.

## Über das Projekt

Wir arbeiten gemeinsam an der Weiterentwicklung unserer
internen Werkzeuge und Prozesse.

## Wichtige Kontakte

- **Teamleitung:** Max Muster
- **Technik:** Anna Beispiel
- **Qualität:** Lisa Schmidt
""",
    )
    _write_file(
        repo_path,
        "kapitel/02-arbeitsweise.md",
        """\
# Kapitel 2: Arbeitsweise

## Täglicher Workflow

1. Morgens: Neueste Änderungen pullen
2. Tagsüber: An eigenen Aufgaben arbeiten
3. Abends: Änderungen committen und pushen

## Code-Review

Jede Änderung wird von mindestens einer Person geprüft,
bevor sie in den Hauptbranch aufgenommen wird.

## Kommunikation

- **Chat:** Für schnelle Fragen
- **E-Mail:** Für formelle Kommunikation
- **Meetings:** Jeden Montag um 10:00 Uhr
""",
    )
    _write_file(
        repo_path,
        "kapitel/03-werkzeuge.md",
        """\
# Kapitel 3: Werkzeuge

## Entwicklungsumgebung

Wir nutzen folgende Werkzeuge:

| Werkzeug | Zweck |
|----------|-------|
| PyGitMerge | Git-Versionskontrolle |
| VS Code | Code-Editor |
| Python | Programmiersprache |

## Git-Workflow

Wir arbeiten mit Feature-Branches:
1. Neuen Branch erstellen
2. Änderungen vornehmen
3. Branch mergen
""",
    )
    _commit(repo, "Drei Kapitel für das Handbuch erstellt", day_offset=1)

    _write_file(
        repo_path,
        "anhang/checkliste.md",
        """\
# Checkliste für neue Teammitglieder

- [ ] Zugang zum Repository erhalten
- [ ] PyGitMerge installiert
- [ ] Erste Schritte durchgeführt
- [ ] Team-Meeting besucht
- [ ] Mentor zugewiesen
""",
    )
    _commit(repo, "Checkliste für neue Teammitglieder hinzugefügt", day_offset=2)

    # Save the main branch tip for later
    main_tip = repo.head.target

    # --- Branch: feature/neues-kapitel (merges cleanly) ---
    repo.branches.local.create("feature/neues-kapitel", repo.get(main_tip))
    repo.checkout(repo.branches["feature/neues-kapitel"])

    _write_file(
        repo_path,
        "kapitel/04-sicherheit.md",
        """\
# Kapitel 4: Sicherheit

## Passwort-Richtlinien

- Mindestens 12 Zeichen
- Groß- und Kleinbuchstaben, Zahlen, Sonderzeichen
- Alle 90 Tage ändern
- Keine Wiederverwendung der letzten 5 Passwörter

## Datenschutz

- Keine personenbezogenen Daten im Repository speichern
- Zugangsdaten niemals committen
- Bei Unsicherheit: Teamleitung fragen

## Melden von Vorfällen

Sicherheitsvorfälle sofort an security@beispiel.de melden.
""",
    )
    _commit(
        repo,
        "Neues Kapitel 4: Sicherheit hinzugefügt",
        author_name="Max Muster",
        author_email="max@beispiel.de",
        day_offset=3,
    )

    _write_file(
        repo_path,
        "README.md",
        """\
# Team-Handbuch

Dieses Handbuch enthält alle wichtigen Informationen für unser Team.

## Kapitel

1. Einführung
2. Arbeitsweise
3. Werkzeuge
4. Sicherheit

## Kontakt

Bei Fragen wenden Sie sich an das Team unter team@beispiel.de
""",
    )
    _commit(
        repo,
        "README: Kapitel 4 im Inhaltsverzeichnis ergänzt",
        author_name="Max Muster",
        author_email="max@beispiel.de",
        day_offset=3,
    )

    # --- Back to main, add a commit so there's divergence for the conflict branch ---
    repo.checkout(repo.branches["main"])

    _write_file(
        repo_path,
        "kapitel/02-arbeitsweise.md",
        """\
# Kapitel 2: Arbeitsweise

## Täglicher Workflow

1. Morgens: Neueste Änderungen pullen
2. Tagsüber: An eigenen Aufgaben arbeiten
3. Abends: Änderungen committen und pushen

## Code-Review

Jede Änderung wird von mindestens einer Person geprüft,
bevor sie in den Hauptbranch aufgenommen wird.

**Wichtig:** Reviews innerhalb von 24 Stunden abschließen!

## Kommunikation

- **Chat:** Für schnelle Fragen
- **E-Mail:** Für formelle Kommunikation
- **Meetings:** Jeden Montag um 10:00 Uhr

## Meeting-Regeln

- Pünktlich erscheinen
- Agenda vorher lesen
- Ergebnisse protokollieren
""",
    )
    _commit(repo, "Arbeitsweise: Review-Frist und Meeting-Regeln ergänzt", day_offset=4)

    # --- Branch: feature/gleichzeitige-aenderung (creates conflict) ---
    # Create from the EARLIER main tip (before the last main commit)
    # so that both main and this branch modify the same file
    repo.branches.local.create("feature/gleichzeitige-aenderung", repo.get(main_tip))
    repo.checkout(repo.branches["feature/gleichzeitige-aenderung"])

    # Modify the SAME section of the same file that was changed on main
    _write_file(
        repo_path,
        "kapitel/02-arbeitsweise.md",
        """\
# Kapitel 2: Arbeitsweise

## Täglicher Workflow

1. Morgens: Neueste Änderungen pullen
2. Tagsüber: An eigenen Aufgaben arbeiten
3. Abends: Änderungen committen und pushen

## Code-Review

Jede Änderung wird von mindestens zwei Personen geprüft,
bevor sie in den Hauptbranch aufgenommen wird.

Reviews sind ein wichtiger Teil unserer Qualitätssicherung.

## Kommunikation

- **Chat:** Für schnelle Fragen und tägliche Abstimmung
- **E-Mail:** Für formelle Kommunikation
- **Meetings:** Jeden Montag und Donnerstag um 10:00 Uhr
- **Wiki:** Für dauerhafte Dokumentation
""",
    )
    _commit(
        repo,
        "Arbeitsweise: Review-Prozess und Kommunikationskanäle überarbeitet",
        author_name="Lisa Schmidt",
        author_email="lisa@beispiel.de",
        day_offset=4,
    )

    # Switch back to main
    repo.checkout(repo.branches["main"])

    return repo_path


# ---------------------------------------------------------------------------
# Repo 3: Teamarbeit
# ---------------------------------------------------------------------------


def _create_teamarbeit_repo(repo_path: Path) -> Path:
    """Create a bare remote + cloned workspace for push/pull training."""
    remote_path = repo_path / "remote"
    local_path = repo_path / "lokal"

    # --- Create a temporary repo to build initial content ---
    temp_path = repo_path / "_temp"
    temp_repo = pygit2.init_repository(str(temp_path), initial_head="main")

    _write_file(
        temp_path,
        "README.md",
        """\
# Gemeinsames Projekt

Dies ist ein Teamprojekt. Mehrere Personen arbeiten gleichzeitig
an diesem Repository.

## Regeln

- Vor dem Arbeiten immer **Pull** ausführen
- Änderungen regelmäßig **committen**
- Am Ende des Tages **Push** ausführen
""",
    )
    _write_file(
        temp_path,
        ".gitignore",
        """\
__pycache__/
*.pyc
.DS_Store
Thumbs.db
""",
    )
    _write_file(
        temp_path,
        "projekt/status.md",
        """\
# Projektstatus

## Aktuelle Phase: Entwicklung

| Aufgabe | Zuständig | Status |
|---------|-----------|--------|
| Grundstruktur | Anna | Erledigt |
| Dokumentation | Max | In Arbeit |
| Tests | Lisa | Geplant |
""",
    )
    _write_file(
        temp_path,
        "projekt/notizen.md",
        """\
# Projekt-Notizen

## Offene Fragen

- Welches Framework verwenden wir?
- Wie organisieren wir das Testing?

## Entscheidungen

- Git als Versionskontrolle (einstimmig)
- PyGitMerge als Git-Client (einstimmig)
""",
    )
    _commit(temp_repo, "Gemeinsames Projekt gestartet", day_offset=0)

    _write_file(
        temp_path,
        "projekt/anforderungen.md",
        """\
# Anforderungen

## Funktionale Anforderungen

1. Benutzer können sich anmelden
2. Daten werden sicher gespeichert
3. Berichte können exportiert werden

## Nicht-funktionale Anforderungen

- Antwortzeit unter 2 Sekunden
- Verfügbarkeit 99,5%
- DSGVO-konform
""",
    )
    _commit(temp_repo, "Anforderungsdokument erstellt", day_offset=1)

    # --- Create bare remote from temp ---
    pygit2.clone_repository(str(temp_path), str(remote_path), bare=True)

    # --- Clone from remote to local ---
    pygit2.clone_repository(str(remote_path), str(local_path))

    # --- Add "colleague" commits directly to remote ---
    # We need to push from a temp working copy to the bare remote
    # Re-use temp_repo which already points to temp_path
    # Add remote pointing to our bare repo
    if "origin" not in [r.name for r in temp_repo.remotes]:
        temp_repo.remotes.create("origin", str(remote_path))
    else:
        temp_repo.remotes.set_url("origin", str(remote_path))

    # Set up the branch to track origin
    branch = temp_repo.branches.get("main") or temp_repo.branches.get("master")
    if branch:
        branch_name = branch.branch_name
    else:
        branch_name = "main"

    _write_file(
        temp_path,
        "projekt/status.md",
        """\
# Projektstatus

## Aktuelle Phase: Entwicklung

| Aufgabe | Zuständig | Status |
|---------|-----------|--------|
| Grundstruktur | Anna | Erledigt |
| Dokumentation | Max | Erledigt |
| Tests | Lisa | In Arbeit |
| Deployment | Tom | Geplant |
""",
    )
    _commit(
        temp_repo,
        "Status aktualisiert: Dokumentation fertig, Tests gestartet",
        author_name="Max Muster",
        author_email="max@beispiel.de",
        day_offset=3,
    )

    _write_file(
        temp_path,
        "projekt/testplan.md",
        """\
# Testplan

## Teststrategie

Wir testen auf drei Ebenen:

1. **Unit Tests** - Einzelne Funktionen
2. **Integrationstests** - Zusammenspiel der Komponenten
3. **Systemtests** - Gesamtes System

## Zeitplan

| Phase | Start | Ende |
|-------|-------|------|
| Unit Tests | KW 08 | KW 09 |
| Integration | KW 10 | KW 11 |
| System | KW 12 | KW 13 |

## Verantwortlich

Lisa Schmidt (QS-Leitung)
""",
    )
    _commit(
        temp_repo,
        "Testplan hinzugefügt",
        author_name="Lisa Schmidt",
        author_email="lisa@beispiel.de",
        day_offset=4,
    )

    # Push colleague commits to bare remote
    temp_repo.remotes["origin"].push([f"refs/heads/{branch_name}:refs/heads/{branch_name}"])

    # Clean up temp repo
    import shutil

    shutil.rmtree(temp_path)

    return repo_path


# ---------------------------------------------------------------------------
# Repo 4: Rebase
# ---------------------------------------------------------------------------


def _create_rebase_repo(repo_path: Path) -> Path:
    """Create a repo with diverged branches for rebase training.

    Scenario:
    - main has 3 new commits after the branch point
    - feature/glossar-erweitern has 2 own commits (clean rebase)
    - feature/style-guide has 1 commit that conflicts with main (conflict rebase)
    """
    repo = pygit2.init_repository(str(repo_path), initial_head="main")

    # --- Basis-Commits auf main ---
    _write_file(
        repo_path,
        "README.md",
        """\
# Interne Wissensdatenbank

Willkommen in unserer Wissensdatenbank! Hier sammeln wir
alle wichtigen Informationen für das Team.

## Inhalt

- `leitfaden/` - Anleitungen und Richtlinien
- `glossar.md` - Fachbegriffe erklärt
- `style-guide.md` - Formatierungs-Richtlinien
""",
    )
    _write_file(
        repo_path,
        ".gitignore",
        """\
__pycache__/
*.pyc
.DS_Store
Thumbs.db
""",
    )
    _write_file(
        repo_path,
        "glossar.md",
        """\
# Glossar

| Begriff | Erklärung |
|---------|-----------|
| API | Schnittstelle für den Datenaustausch |
| Backend | Serverseitige Verarbeitung |
| Frontend | Benutzeroberfläche |
| Repository | Projektverzeichnis mit Versionierung |
""",
    )
    _write_file(
        repo_path,
        "style-guide.md",
        """\
# Style-Guide

## Allgemeine Regeln

- Überschriften in Title Case
- Aufzählungen mit Bindestrich (-)
- Code-Beispiele in Backticks

## Datei-Benennung

- Kleinbuchstaben
- Bindestriche statt Unterstriche
- Endung .md für Dokumentation
""",
    )
    _write_file(
        repo_path,
        "leitfaden/einstieg.md",
        """\
# Einstieg für neue Teammitglieder

## Erster Tag

1. Zugang zum Repository erhalten
2. Wissensdatenbank lesen
3. Glossar durchgehen

## Erste Woche

- Bestehende Dokumentation kennenlernen
- Ersten eigenen Beitrag schreiben
- Feedback vom Mentor einholen
""",
    )
    _commit(repo, "Wissensdatenbank initialisiert", day_offset=0)

    _write_file(
        repo_path,
        "leitfaden/git-workflow.md",
        """\
# Git-Workflow

## Branches

Wir arbeiten mit Feature-Branches:

1. Branch von main erstellen
2. Änderungen vornehmen und committen
3. Branch in main mergen (oder rebasen)

## Commit-Nachrichten

- Präsens verwenden ("Füge hinzu" statt "Hinzugefügt")
- Kurz und aussagekräftig
- Bei Bedarf Details im Body
""",
    )
    _commit(repo, "Git-Workflow-Leitfaden erstellt", day_offset=1)

    # Save the branch point for feature branches
    branch_point = repo.head.target

    # --- 3 neue Commits auf main (nach dem Branch-Point) ---
    _write_file(
        repo_path,
        "leitfaden/sicherheit.md",
        """\
# Sicherheitsrichtlinie

## Passwörter

- Mindestens 12 Zeichen
- Nicht im Repository speichern
- Passwort-Manager verwenden

## Zugriffsrechte

- Principle of Least Privilege
- Regelmäßige Überprüfung
- Sofortige Sperrung bei Austritt
""",
    )
    _commit(
        repo,
        "Sicherheitsrichtlinie hinzugefügt",
        author_name="Max Muster",
        author_email="max@beispiel.de",
        day_offset=3,
    )

    _write_file(
        repo_path,
        "leitfaden/deployment.md",
        """\
# Deployment-Anleitung

## Voraussetzungen

- Alle Tests bestanden
- Code-Review abgeschlossen
- Dokumentation aktualisiert

## Schritte

1. Release-Branch erstellen
2. Version erhöhen
3. Deployment starten
4. Smoke-Tests durchführen
""",
    )
    _commit(
        repo,
        "Deployment-Anleitung erstellt",
        author_name="Lisa Schmidt",
        author_email="lisa@beispiel.de",
        day_offset=4,
    )

    _write_file(
        repo_path,
        "leitfaden/einstieg.md",
        """\
# Einstieg für neue Teammitglieder

## Erster Tag

1. Zugang zum Repository erhalten
2. Wissensdatenbank lesen
3. Glossar durchgehen
4. Sicherheitsrichtlinie lesen

## Erste Woche

- Bestehende Dokumentation kennenlernen
- Ersten eigenen Beitrag schreiben
- Feedback vom Mentor einholen

## FAQ

**Wo finde ich die Deployment-Anleitung?**
Unter `leitfaden/deployment.md`.

**An wen wende ich mich bei Fragen?**
An Ihren Mentor oder an team@beispiel.de.
""",
    )
    _commit(
        repo,
        "FAQ aktualisiert",
        author_name="Max Muster",
        author_email="max@beispiel.de",
        day_offset=5,
    )

    # --- Branch: feature/glossar-erweitern (clean rebase, no conflict) ---
    repo.branches.local.create("feature/glossar-erweitern", repo.get(branch_point))
    repo.checkout(repo.branches["feature/glossar-erweitern"])

    _write_file(
        repo_path,
        "glossar.md",
        """\
# Glossar

| Begriff | Erklärung |
|---------|-----------|
| API | Schnittstelle für den Datenaustausch |
| Backend | Serverseitige Verarbeitung |
| Branch | Unabhängiger Entwicklungszweig |
| CI/CD | Automatisierte Integration und Auslieferung |
| Commit | Gespeicherter Änderungsstand |
| Deployment | Bereitstellung der Software |
| Frontend | Benutzeroberfläche |
| Merge | Zusammenführen von Branches |
| Repository | Projektverzeichnis mit Versionierung |
""",
    )
    _commit(repo, "Glossar um neue Begriffe erweitert", day_offset=3)

    _write_file(
        repo_path,
        "glossar.md",
        """\
# Glossar

## Fachbegriffe

| Begriff | Erklärung |
|---------|-----------|
| API | Schnittstelle für den Datenaustausch zwischen Systemen |
| Backend | Serverseitige Verarbeitung und Geschäftslogik |
| Branch | Unabhängiger Entwicklungszweig im Repository |
| CI/CD | Automatisierte Integration und Auslieferung von Software |
| Commit | Gespeicherter Änderungsstand mit Beschreibung |
| Deployment | Bereitstellung der Software in einer Umgebung |
| Frontend | Benutzeroberfläche, mit der Anwender interagieren |
| Merge | Zusammenführen zweier Branches zu einem gemeinsamen Stand |
| Repository | Projektverzeichnis mit vollständiger Git-Versionierung |

## Abkürzungen

| Kürzel | Bedeutung |
|--------|-----------|
| PR | Pull Request |
| MR | Merge Request |
| SHA | Secure Hash Algorithm (Commit-ID) |
""",
    )
    _commit(repo, "Glossar-Formatierung verbessert", day_offset=4)

    # --- Branch: feature/style-guide (conflicts with main) ---
    # Create from the branch point (before main's new commits)
    repo.checkout(repo.branches["main"])
    repo.branches.local.create("feature/style-guide", repo.get(branch_point))
    repo.checkout(repo.branches["feature/style-guide"])

    # Modify the same file that main changed (leitfaden/einstieg.md)
    _write_file(
        repo_path,
        "leitfaden/einstieg.md",
        """\
# Einstieg für neue Teammitglieder

## Vor dem ersten Tag

- VPN-Zugang beantragen
- Laptop einrichten
- Git und PyGitMerge installieren

## Erster Tag

1. Zugang zum Repository erhalten
2. Wissensdatenbank lesen
3. Glossar durchgehen
4. Mentor kennenlernen

## Erste Woche

- Bestehende Dokumentation kennenlernen
- Style-Guide lesen und verstehen
- Ersten eigenen Beitrag schreiben
- Feedback vom Mentor einholen

## Ansprechpartner

| Thema | Person |
|-------|--------|
| Technik | Anna Beispiel |
| Prozesse | Max Muster |
| Qualität | Lisa Schmidt |
""",
    )
    _commit(
        repo,
        "Einstiegs-Leitfaden erweitert: Vorbereitung und Ansprechpartner",
        author_name="Tom Weber",
        author_email="tom@beispiel.de",
        day_offset=4,
    )

    # Switch back to main
    repo.checkout(repo.branches["main"])

    return repo_path


# ---------------------------------------------------------------------------
# Repo 5: Cherry-Pick
# ---------------------------------------------------------------------------


def _create_cherry_pick_repo(repo_path: Path) -> Path:
    """Create a repo with an experiment branch for cherry-pick training.

    Scenario:
    - main has a project with CSV export functionality
    - experiment/prototyp has 4 commits, only commit 2 is a bugfix needed on main
    - feature/reports has 1 commit that conflicts with main (conflict cherry-pick)
    """
    repo = pygit2.init_repository(str(repo_path), initial_head="main")

    # --- Basis-Commits auf main ---
    _write_file(
        repo_path,
        "README.md",
        """\
# Daten-Export-Tool

Ein internes Tool zum Exportieren und Auswerten von Projektdaten.

## Funktionen

- CSV-Export von Projektdaten
- Statusberichte generieren
- Datenauswertung

## Nutzung

Die Exportdateien werden im Ordner `export/` abgelegt.
""",
    )
    _write_file(
        repo_path,
        ".gitignore",
        """\
__pycache__/
*.pyc
.DS_Store
Thumbs.db
export/*.csv
""",
    )
    _write_file(
        repo_path,
        "config.yaml",
        """\
# Export-Konfiguration
export:
  format: "csv"
  encoding: "latin-1"
  separator: ";"
  output_dir: "export/"

berichte:
  template: "templates/bericht.md"
  output_dir: "berichte/"
""",
    )
    _write_file(
        repo_path,
        "scripts/export.py",
        """\
#!/usr/bin/env python3
\"\"\"CSV-Export für Projektdaten.\"\"\"

import csv


def export_data(data, filename):
    \"\"\"Exportiert Daten als CSV-Datei.\"\"\"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerows(data)
    print(f"Export abgeschlossen: {filename}")


def read_config():
    \"\"\"Liest die Export-Konfiguration.\"\"\"
    # Hinweis: Encoding ist latin-1 (historisch bedingt)
    return {
        "encoding": "latin-1",
        "separator": ";",
    }
""",
    )
    _write_file(
        repo_path,
        "templates/bericht.md",
        """\
# Statusbericht

**Datum:** {datum}
**Ersteller:** {ersteller}

## Zusammenfassung

{zusammenfassung}

## Kennzahlen

| Metrik | Wert |
|--------|------|
| Offene Aufgaben | {offen} |
| Erledigte Aufgaben | {erledigt} |
| Fortschritt | {fortschritt}% |
""",
    )
    _write_file(
        repo_path,
        "data/projekte.csv",
        """\
Projekt;Status;Verantwortlich;Deadline
Alpha;In Arbeit;Anna;2026-03-01
Beta;Geplant;Max;2026-04-15
Gamma;Abgeschlossen;Lisa;2026-01-31
Delta;In Arbeit;Tom;2026-03-15
""",
    )
    _commit(repo, "Daten-Export-Tool initialisiert", day_offset=0)

    _write_file(
        repo_path,
        "scripts/auswertung.py",
        """\
#!/usr/bin/env python3
\"\"\"Auswertung der Projektdaten.\"\"\"


def berechne_fortschritt(projekte):
    \"\"\"Berechnet den Gesamtfortschritt.\"\"\"
    gesamt = len(projekte)
    erledigt = sum(1 for p in projekte if p["status"] == "Abgeschlossen")
    return round(erledigt / gesamt * 100) if gesamt > 0 else 0


def erstelle_zusammenfassung(projekte):
    \"\"\"Erstellt eine Zusammenfassung der Projekte.\"\"\"
    in_arbeit = sum(1 for p in projekte if p["status"] == "In Arbeit")
    geplant = sum(1 for p in projekte if p["status"] == "Geplant")
    return f"{in_arbeit} Projekte in Arbeit, {geplant} geplant"
""",
    )
    _commit(repo, "Auswertungsfunktionen hinzugefügt", day_offset=1)

    _write_file(
        repo_path,
        "berichte/vorlage-statusbericht.md",
        """\
# Statusbericht-Vorlage

Nutzen Sie diese Vorlage für wöchentliche Statusberichte.

## Pflichtfelder

- Datum
- Ersteller
- Zusammenfassung (max. 3 Sätze)
- Kennzahlen (aus der Auswertung)

## Hinweise

- Bericht jeden Freitag bis 16:00 Uhr
- Verteiler: Teamleitung + Projektmanagement
""",
    )
    _commit(repo, "Statusbericht-Vorlage erstellt", day_offset=2)

    # Save main tip for branches
    main_tip = repo.head.target

    # --- Branch: experiment/prototyp (4 commits, only #2 is the bugfix) ---
    repo.branches.local.create("experiment/prototyp", repo.get(main_tip))
    repo.checkout(repo.branches["experiment/prototyp"])

    # Commit 1: Experimental layout
    _write_file(
        repo_path,
        "templates/bericht-v2.md",
        """\
# Statusbericht (Neues Layout)

> **Prototyp** – Dieses Layout wird noch getestet!

**Projekt:** {projekt}
**Datum:** {datum}
**Status:** {status}

---

### Fortschritt

{fortschritt_grafik}

### Details

{details}

---
*Generiert mit dem Daten-Export-Tool v2 (Prototyp)*
""",
    )
    _commit(
        repo,
        "Prototyp: Neues Layout getestet",
        author_name="Tom Weber",
        author_email="tom@beispiel.de",
        day_offset=3,
    )

    # Commit 2: THE BUGFIX (this is the one to cherry-pick!)
    _write_file(
        repo_path,
        "scripts/export.py",
        """\
#!/usr/bin/env python3
\"\"\"CSV-Export für Projektdaten.\"\"\"

import csv


def export_data(data, filename):
    \"\"\"Exportiert Daten als CSV-Datei.\"\"\"
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerows(data)
    print(f"Export abgeschlossen: {filename}")


def read_config():
    \"\"\"Liest die Export-Konfiguration.\"\"\"
    # Encoding auf UTF-8 geändert (behebt Umlaute-Problem)
    return {
        "encoding": "utf-8",
        "separator": ";",
    }
""",
    )
    _write_file(
        repo_path,
        "config.yaml",
        """\
# Export-Konfiguration
export:
  format: "csv"
  encoding: "utf-8"
  separator: ";"
  output_dir: "export/"

berichte:
  template: "templates/bericht.md"
  output_dir: "berichte/"
""",
    )
    _commit(
        repo,
        "Bugfix: Encoding-Problem in CSV-Export behoben",
        author_name="Tom Weber",
        author_email="tom@beispiel.de",
        day_offset=4,
    )

    # Commit 3: Experimental color scheme
    _write_file(
        repo_path,
        "templates/style.css",
        """\
/* Prototyp: Neues Farbschema */

.bericht {
    font-family: 'Segoe UI', sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
}

.fortschritt {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 5px;
    height: 20px;
}

.fortschritt-bar {
    background: #4ade80;
    height: 100%;
    border-radius: 5px;
    transition: width 0.3s ease;
}
""",
    )
    _commit(
        repo,
        "Prototyp: Farbschema geändert",
        author_name="Tom Weber",
        author_email="tom@beispiel.de",
        day_offset=5,
    )

    # Commit 4: Performance test
    _write_file(
        repo_path,
        "tests/test_performance.py",
        """\
#!/usr/bin/env python3
\"\"\"Performance-Tests für den CSV-Export.\"\"\"

import time


def test_export_speed():
    \"\"\"Testet die Exportgeschwindigkeit mit großen Datenmengen.\"\"\"
    # Generiere 10.000 Testzeilen
    data = [[f"Projekt-{i}", "In Arbeit", f"Person-{i}", "2026-06-01"]
            for i in range(10000)]

    start = time.time()
    # Simulierter Export
    lines = [";".join(row) for row in data]
    result = "\\n".join(lines)
    duration = time.time() - start

    print(f"Export von {len(data)} Zeilen: {duration:.3f}s")
    assert duration < 1.0, "Export dauert zu lange!"


def test_memory_usage():
    \"\"\"Prüft den Speicherverbrauch bei großen Exporten.\"\"\"
    # Prototyp: Noch nicht implementiert
    pass
""",
    )
    _commit(
        repo,
        "Prototyp: Performance-Test hinzugefügt",
        author_name="Tom Weber",
        author_email="tom@beispiel.de",
        day_offset=6,
    )

    # Switch back to main
    repo.checkout(repo.branches["main"])

    return repo_path
