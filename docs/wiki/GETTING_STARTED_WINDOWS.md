# PyGitMerge – Erste Schritte (Windows)

Diese Anleitung beschreibt die Installation und Einrichtung von PyGitMerge unter Windows.

**Zeitaufwand:** ca. 5 Minuten

---

## Installation (2 Minuten)

### 1. ZIP-Datei holen

Kopieren Sie die Datei **PyGitMerge-Windows.zip** vom bereitgestellten Speicherort auf Ihren Rechner.

### 2. Entpacken

1. Rechtsklick auf die ZIP-Datei → **Alle extrahieren...**
2. Als Ziel **`C:\Tools`** wählen
3. Nach dem Entpacken gibt es ein Unterverzeichnis `PyGitMerge` im ZIP – kopieren Sie dessen Inhalt nach `C:\Tools\PyGitMerge`

**Ergebnis:** In `C:\Tools\PyGitMerge` liegen u.a. die Dateien `PyGitMerge.cmd` und der Ordner `python`.

### 3. Windows-Sicherheitssperre aufheben

Windows blockiert manchmal Dateien aus dem Internet:

1. Rechtsklick auf **`C:\Tools\PyGitMerge\PyGitMerge.cmd`**
2. **Eigenschaften** wählen
3. Unten bei "Sicherheit" die Checkbox **Zulassen** aktivieren
4. **OK** klicken

> **Tipp:** Falls beim Start eine Warnung "Windows hat Ihren PC geschützt" erscheint, klicken Sie auf **Weitere Informationen** → **Trotzdem ausführen**.

### 4. Verknüpfung erstellen (optional)

Rechtsklick auf `PyGitMerge.cmd` → **Senden an** → **Desktop (Verknüpfung erstellen)**

### 5. Starten

Doppelklick auf **`PyGitMerge.cmd`** (oder die Desktop-Verknüpfung).

---

## Weiter mit dem Tutorial

PyGitMerge ist installiert! Starten Sie jetzt mit dem Tutorial:

**[Tutorial Teil 1: Grundlagen](TUTORIAL_PART1_INTRODUCTION.md)** – Commit, Branch, Merge, Pull & Push in 30 Minuten lernen.

---

## Updates installieren

Wenn eine neue Version von PyGitMerge verfügbar ist, erhalten Sie ein **Delta-Paket** – eine kleine Datei mit nur den Änderungen.

### Update durchführen

1. **PyGitMerge schließen**
2. Doppelklick auf **`PyGitMerge-UpdateTool.cmd`** (im PyGitMerge-Ordner)
3. Wählen Sie den Ordner, in dem das Delta-Paket liegt
4. Das Tool erkennt automatisch, welche Updates nötig sind
5. Bestätigen und warten
6. **PyGitMerge neu starten** – fertig!

---

## Hilfe und Support

- **Im Programm:** Hilfe-Menü, Assistent (`F9`), Hilfe-Buttons (`?`)
- **Probleme:** Starten Sie PyGitMerge über `PyGitMerge-console.cmd` – so sehen Sie Fehlermeldungen im Konsolenfenster

---

## Training-Repos neu erstellen

Falls Sie die Übungen wiederholen möchten, können Sie die Training-Repos jederzeit neu erstellen:

1. Löschen Sie den Ordner `PyGitMerge-Training` (falls vorhanden)
2. Doppelklick auf **`PyGitMerge-Training.cmd`** (im PyGitMerge-Ordner)
3. Speicherort wählen – fertig!
