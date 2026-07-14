# Repositories

Ein **Repository** ist ein Projekt, das von Git verwaltet wird. Es enthält deine Dateien und die komplette Historie aller jemals vorgenommenen Änderungen.

## Was ist in einem Repository?

### Deine Dateien
Die eigentlichen Dateien, an denen du arbeitest - Code, Dokumente, Bilder usw.

### Der .git-Ordner
Ein versteckter Ordner namens `.git`, der Folgendes speichert:
- Komplette Historie aller Änderungen
- Branch-Informationen
- Konfigurationseinstellungen
- Verbindungsinformationen für Remote-Repositories

> **Hinweis:** Modifiziere den `.git`-Ordner niemals direkt. Lass Git (oder PyGitMerge) ihn verwalten.

## Arten von Repositories

### Lokales Repository
Ein Repository auf deinem Computer. Du hast vollen Zugriff auf alle Dateien und die Historie.

### Remote-Repository
Ein Repository auf einem Server (wie GitHub, GitLab oder Bitbucket). Verwendet für:
- Backup
- Teilen mit anderen
- Zusammenarbeit

Die meisten Workflows nutzen beides: Du arbeitest in einem lokalen Repository und synchronisierst mit einem Remote.

## Arbeiten mit Repositories in PyGitMerge

### Ein bestehendes Repository öffnen
1. **Datei -> Repository öffnen** (`Ctrl+O`)
2. Navigiere zum Ordner, der das Repository enthält
3. Wähle den Ordner und klicke auf Öffnen

PyGitMerge erkennt es als Git-Repository, wenn es einen `.git`-Ordner enthält.

### Ein Remote-Repository klonen
Um eine Kopie des Repository eines anderen zu erhalten:
1. **Datei -> Repository klonen**
2. Gib die URL ein (z.B. `https://github.com/user/project.git`)
3. Wähle, wo es gespeichert werden soll
4. Klicke auf Klonen

Dies lädt das Repository auf deinen Computer herunter.

### Ein neues Repository erstellen
Um ein neues Projekt zu verfolgen:
1. **Datei -> Repository initialisieren**
2. Wähle den Ordner für dein Projekt
3. Klicke auf Initialisieren

Git beginnt, Änderungen in diesem Ordner zu verfolgen.

## Repository-Zustände

Dateien in einem Repository können verschiedene Zustände haben:

| Zustand | Bedeutung |
|---------|-----------|
| **Untracked** | Neue Datei, Git kennt sie noch nicht |
| **Modified** | Geändert seit dem letzten Commit |
| **Staged** | Markiert für den nächsten Commit |
| **Committed** | Sicher in der Git-Historie gespeichert |

Die Änderungsansicht in PyGitMerge zeigt dir genau, welche Dateien sich in welchem Zustand befinden.

## Best Practices

### Ein Projekt pro Repository
Halte jedes Projekt in einem eigenen Repository. Vermische nicht zusammenhanglosen Code.

### Keine generierten Dateien tracken
Vermeide das Tracken von Dateien, die regeneriert werden können (wie kompilierter Code). Verwende eine `.gitignore`-Datei, um sie auszuschließen.

### Häufig committen
Mache kleine, häufige Commits anstelle von großen, seltenen.

## Nächste Schritte

- Erfahre mehr über [Commits](commits.md) - deine Änderungen speichern
- Verstehe [Branches](branches.md) - parallele Entwicklung
- Erkunde [Remote-Repositories](remotes.md) - Backup und Zusammenarbeit
