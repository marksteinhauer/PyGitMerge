# Fehlerbehebung bei häufigen Problemen

Diese Anleitung behandelt häufige Probleme und ihre Lösungen.

## Repository-Probleme

### "Kein Git Repository"

**Problem:** PyGitMerge meldet, dass der Ordner kein Git Repository ist.

**Lösungen:**
1. Stell sicher, dass du den richtigen Ordner ausgewählt hast
2. Prüfe, ob der Ordner einen `.git` Unterordner enthält
3. Bei neuem Projekt: **Datei → Repository initialisieren**, um eins zu erstellen

### "Repository beschädigt"

**Problem:** Git meldet Beschädigung oder fehlende Objekte.

**Lösungen:**
1. Versuche `git fsck` im Terminal, um Probleme zu identifizieren
2. Wenn du ein Remote hast, klone frisch und kopiere nicht committete Änderungen
3. Prüfe, ob der `.git` Ordner versehentlich modifiziert wurde

## Commit-Probleme

### "Nichts zu committen"

**Problem:** Keine Änderungen werden angezeigt, obwohl du Änderungen gemacht hast.

**Lösungen:**
1. Stell sicher, dass du die Dateien in deinem Editor gespeichert hast
2. Klicke auf **Aktualisieren** (`F5`), um die Ansicht zu aktualisieren
3. Prüfe, ob Dateien in `.gitignore` stehen
4. Verifiziere, dass du dich im richtigen Repository befindest

### "Commit fehlgeschlagen - Pre-commit Hook"

**Problem:** Ein Pre-commit Hook hat deinen Commit abgelehnt.

**Lösungen:**
1. Lies die Fehlermeldung des Hooks
2. Behebe die identifizierten Probleme (oft Linting/Formatierung)
3. Versuche erneut zu committen

### "Autor-Identität unbekannt"

**Problem:** Git weiß nicht, wer du bist.

**Lösungen:**
1. Gehe zu **Einstellungen → Git-Konfiguration**
2. Gib deinen Namen und deine E-Mail ein
3. Versuche erneut zu committen

## Branch-Probleme

### "Kann Branch nicht wechseln - Nicht committete Änderungen"

**Problem:** Git lässt dich nicht zu einem anderen Branch wechseln.

**Lösungen:**
1. **Committe** deine Änderungen, wenn sie fertig sind
2. **Stashe** deine Änderungen, wenn sie noch nicht fertig sind
3. **Verwirf** Änderungen, wenn du sie nicht brauchst

### "Kann Branch nicht löschen - Derzeit ausgecheckt"

**Problem:** Du versuchst, den Branch zu löschen, auf dem du dich befindest.

**Lösung:** Wechsle zuerst zu einem anderen Branch, dann lösche.

### "Branch existiert bereits"

**Problem:** Du versuchst, einen Branch mit einem bereits vergebenen Namen zu erstellen.

**Lösungen:**
1. Wähle einen anderen Namen
2. Lösche den bestehenden Branch, wenn er nicht mehr benötigt wird

## Push/Pull-Probleme

### "Push abgelehnt - Non-Fast-Forward"

**Problem:** Das Remote hat Commits, die du nicht hast.

**Lösungen:**
1. **Pull** zuerst, um Remote-Änderungen zu holen
2. Löse eventuelle Konflikte
3. **Push** erneut

### "Authentifizierung fehlgeschlagen"

**Problem:** Anmeldedaten wurden abgelehnt.

**Lösungen:**
1. Überprüfe Benutzername und Passwort/Token
2. Für GitHub: Verwende Personal Access Token, nicht Passwort
3. Prüfe, ob der Token die erforderlichen Berechtigungen hat
4. Generiere den Token neu, wenn er abgelaufen ist

### "Repository nicht gefunden"

**Problem:** Verbindung zum Remote Repository nicht möglich.

**Lösungen:**
1. Prüfe, ob die URL korrekt ist
2. Verifiziere, dass du Zugriff auf das Repository hast
3. Überprüfe deine Internetverbindung
4. Für private Repos: Stell sicher, dass Authentifizierung eingerichtet ist

### "Verbindungszeitüberschreitung"

**Problem:** Der Remote-Server ist nicht erreichbar.

**Lösungen:**
1. Überprüfe deine Internetverbindung
2. Verifiziere, dass der Server verfügbar ist
3. Prüfe, ob du hinter einem Proxy/Firewall bist

## Merge-Probleme

### "Merge-Konflikt"

**Problem:** Git kann Änderungen nicht automatisch zusammenführen.

**Lösung:** Verwende den [Merge Editor](../features/merge-editor.md), um Konflikte manuell zu lösen.

### "Automatischer Merge fehlgeschlagen"

**Problem:** Der Merge wurde gestartet, hat aber Konflikte.

**Lösungen:**
1. Löse Konflikte im Merge Editor
2. Schließe den Merge mit einem Commit ab
3. Oder brich den Merge ab, wenn nötig

### "Kann nicht mergen - Nicht committete Änderungen"

**Problem:** Du hast nicht committete Änderungen, die überschrieben werden würden.

**Lösungen:**
1. **Committe** zuerst deine Änderungen
2. **Stashe** deine Änderungen
3. Führe dann den Merge durch

## Stash-Probleme

### "Kann Stash nicht anwenden - Konflikt"

**Problem:** Der Stash steht in Konflikt mit aktuellen Änderungen.

**Lösung:** Löse Konflikte im Merge Editor nach dem Anwenden.

### "Stash nicht gefunden"

**Problem:** Der Stash, auf den du zugreifen möchtest, existiert nicht.

**Lösungen:**
1. Aktualisiere die Stash-Liste
2. Prüfe, ob du ihn bereits angewendet und gelöscht hast

## Performance-Probleme

### "Anwendung ist langsam"

**Problem:** PyGitMerge fühlt sich träge an.

**Lösungen:**
1. Sehr große Repositories brauchen länger - hab Geduld
2. Schließe nicht verwendete Tabs/Panels
3. Prüfe, ob ein Antivirenprogramm scannt
4. Stell ausreichend Festplattenspeicher sicher

### "Nicht genügend Speicher"

**Problem:** Anwendung stürzt ab oder friert bei großen Operationen ein.

**Lösungen:**
1. Schließe andere Anwendungen
2. Für sehr große Repos: Versuche Kommandozeilen-Git für spezifische Operationen
3. Teile große Commits in kleinere auf

## Datei-Probleme

### "Datei ist zu groß"

**Problem:** Git weigert sich, eine sehr große Datei hinzuzufügen.

**Lösungen:**
1. Prüfe, ob die Datei in `.gitignore` stehen sollte
2. Erwäge Git LFS für große Dateien
3. Komprimiere die Datei, wenn möglich

### "Binärdatei geändert"

**Problem:** Der Diff für Binärdateien kann nicht angezeigt werden.

**Erklärung:** Git kann keine Text-Diffs für Binärdateien (Bilder, PDFs, etc.) zeigen. Die Änderung wird aufgezeichnet, aber du kannst nur sehen, dass die Datei geändert wurde, nicht wie.

### "Dateien als geändert angezeigt, aber nichts geändert"

**Problem:** Dateien erscheinen als geändert (gelbes **M** Symbol), aber der Diff zeigt keine Änderungen oder der Dateiinhalt ist identisch mit HEAD.

**Ursache:** Nur der Zeitstempel der Datei hat sich geändert, nicht der Inhalt. Dies passiert häufig bei:
- Dateisynchronisationstools (OneDrive, Dropbox, Google Drive)
- Build-Tools, die Dateien "berühren"
- Git-Operationen wie Checkout oder Merge

**Lösungen:**
1. PyGitMerge erkennt diese automatisch als **M*** (grau) in der Änderungsansicht
2. Verwende den **Nur-Zeitstempel ausblenden** Filter, um sie aus der Liste zu verbergen
3. Rechtsklick → **Zeitstempel zurücksetzen**, um die Datei auf HEAD zurückzusetzen
4. Oder Rechtsklick → **Alle Nur-Zeitstempel-Änderungen zurücksetzen** für Massenrücksetzung

> **Hinweis:** Dies ist harmlos - du kannst diese Dateien sicher stagen und committen, oder sie zurücksetzen, um deinen Status zu bereinigen.

## Weitere Hilfe erhalten

### Logs prüfen

1. Gehe zu **Einstellungen → Erweitert**
2. Klicke auf **Log-Ordner öffnen**
3. Überprüfe aktuelle Log-Dateien auf Fehlerdetails

### Problem melden

Wenn du das Problem nicht lösen kannst:
1. **Hilfe → Problem melden**
2. Füge hinzu:
   - Was du versucht hast zu tun
   - Was stattdessen passiert ist
   - Schritte zur Reproduktion
   - Log-Dateien, falls relevant

## Nächste Schritte

- Durchstöbere das [Benutzerhandbuch](../index.md) für Funktionsdokumentation
- Lies [Erste Schritte](../getting-started.md) für Grundlagen
- Überprüfe [Tastenkürzel](../keyboard-shortcuts.md) für effizienten Workflow
