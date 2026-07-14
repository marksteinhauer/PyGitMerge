# Erste Schritte mit PyGitMerge

Diese Anleitung hilft dir, PyGitMerge in wenigen Minuten einzurichten und zu verwenden.

## Repository öffnen

### Option 1: Bestehendes Repository öffnen

1. Klicke auf **Datei → Repository öffnen** (oder drücke `Ctrl+O`)
2. Navigiere zu einem Ordner, der ein Git-Repository enthält
3. Klicke auf **Ordner auswählen**

Das Repository wird geladen und zeigt den aktuellen Status deiner Dateien an.

### Option 2: Remote-Repository klonen

1. Klicke auf **Datei → Repository klonen**
2. Gib die Repository-URL ein (z.B. `https://github.com/user/repo.git`)
3. Wähle den Speicherort auf deinem Computer
4. Klicke auf **Clone**

### Option 3: Neues Repository initialisieren

Starte ein neues Projekt von Grund auf?

1. Klicke auf **Datei → Repository initialisieren** (oder drücke `Ctrl+Shift+N`)
2. Wähle einen leeren Ordner (oder einen bestehenden Projektordner)
3. Klicke auf **Ordner auswählen**

Dies erstellt ein neues Git-Repository in diesem Ordner, bereit für deinen ersten Commit.

## Die Benutzeroberfläche

Das Hauptfenster von PyGitMerge besteht aus mehreren Bereichen:

### Linke Seitenleiste
- **Repositories-Panel** - Schnellzugriff auf zuletzt geöffnete Repositories (ein-/ausblenden mit `Ctrl+Shift+R`)
- **Branches** - Branches anzeigen und wechseln, mit Such- und Filterfunktion
- **Stashes** - Zugriff auf temporär gespeicherte Änderungen

### Zentraler Bereich
- **Änderungen-Tab** - Geänderte Dateien anzeigen, Änderungen stagen, Commit-Nachricht schreiben
- **Verlauf-Tab** - Commit-Historie durchsuchen
- **Dateien-Tab** - Repository-Dateien durchsuchen und bearbeiten

### Unterer Bereich
- **Git-Befehle** - Ausgeführte Git-Kommandos anzeigen (ein-/ausblenden mit `Ctrl+G`)

### Rechte Seitenleiste
- **Assistent** - Integrierte Hilfe für Git und PyGitMerge (ein-/ausblenden mit `Ctrl+Shift+A`)

### Statusleiste
- Zeigt den aktuellen Branch und Repository-Pfad an

## Dein erster Commit

1. **Änderungen vornehmen** - Bearbeite Dateien in deinem Projekt mit deinem bevorzugten Editor
2. **Zurück zu PyGitMerge** - Du siehst die geänderten Dateien im Änderungen-Tab
3. **Dateien stagen** - Aktiviere die Checkboxen neben den Dateien, die du einschließen möchtest
4. **Nachricht schreiben** - Beschreibe, was du geändert hast und warum
5. **Commit klicken** - Deine Änderungen sind nun in der Git-Historie gespeichert

## Häufige Aufgaben

### Branch wechseln

1. Suche den Branch in der linken Seitenleiste
2. Doppelklicke, um zu ihm zu wechseln
3. Deine Dateien werden aktualisiert, um diesem Branch zu entsprechen

### Updates pullen

Um die neuesten Änderungen von einem Remote-Repository zu erhalten:
- Klicke auf **Git → Pull** oder drücke `Ctrl+Shift+L`

### Deine Arbeit pushen

Um deine Commits mit anderen zu teilen:
- Klicke auf **Git → Push** oder drücke `Ctrl+Shift+P`

## Nächste Schritte

- Erfahre mehr über [Branches](concepts/branches.md) und warum sie nützlich sind
- Verstehe, wie du [Konflikte lösen](concepts/conflicts.md) kannst, wenn sie auftreten
- Entdecke [Tastaturkürzel](keyboard-shortcuts.md) für schnelleres Arbeiten

## Hilfe benötigt?

- **Assistent** - Drücke `Ctrl+Shift+A` für den integrierten Assistenten, der alle deine PyGitMerge-Fragen beantwortet
- Drücke jederzeit `F1`, um dieses Hilfesystem zu öffnen
- Achte auf die `?`-Buttons in der Nähe von UI-Elementen für kontextspezifische Hilfe
- Siehe [Fehlerbehebung](troubleshooting/common-issues.md) für häufige Probleme
