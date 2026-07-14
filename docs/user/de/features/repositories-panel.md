# Repositories-Panel

Das **Repositories-Panel** bietet schnellen Zugriff auf deine kürzlich geöffneten Git-Repositories. Es gleitet von der linken Seite des Fensters herein und ermöglicht schnelles Wechseln zwischen Projekten.

## Panel öffnen

Das Repositories-Panel umschalten mit:
- **Ansicht-Menü** → **Repositories**
- Tastenkürzel: `Ctrl+Shift+R`
- Klick auf den zugeklappten Streifen am linken Rand

## Panel-Zustände

### Zugeklappt
Wenn zugeklappt, zeigt das Panel einen dünnen vertikalen Streifen (28px) am linken Rand. Klicke irgendwo auf diesen Streifen, um zu erweitern.

### Erweitert
Wenn erweitert, zeigt das Panel:
- **Kopfzeile** mit "Repositories"-Titel und Anzahl (zeigt "X/Y" wenn gefiltert)
- **Filterfeld** zur Suche von Repositories nach Namen
- **Sortierung-Dropdown** zur Organisation von Repositories
- **Liste** der kürzlich geöffneten Repositories
  - Aktuelles Repository markiert mit 📌-Icon und größerer fetter Schrift
  - Repository-**Name** mit **aktuellem Branch** in blau (z.B. "RepoName (main)")
  - Vollständiger **Pfad** (kleinerer Text darunter)

## Das Panel verwenden

### Repositories filtern

Verwende das **Filterfeld** oben, um Repositories schnell nach Namen zu finden:
- Tippe einen beliebigen Teil des Repository-Namens
- Die Liste aktualisiert sich sofort während du tippst
- Zähler zeigt "X/Y" (sichtbare/gesamte Repositories)
- Klicke die ⊗-Schaltfläche, um den Filter zu löschen

**Wichtig**: Das aktuell geöffnete Repository (markiert mit 📌) ist immer sichtbar, auch wenn es nicht zum Filter passt.

### Repositories sortieren

Verwende das **Sortieren nach**-Dropdown zur Organisation deiner Repositories:

| Sortiermodus | Beschreibung |
|--------------|--------------|
| **Zuletzt verwendet** | Standard - zeigt Repos in Reihenfolge der letzten Verwendung |
| **Name (A-Z)** | Alphabetisch nach Repository-Name |
| **Name (Z-A)** | Umgekehrt alphabetisch |
| **Pfad (A-Z)** | Alphabetisch nach vollständigem Pfad |

**Wichtig**: Das aktuell geöffnete Repository bleibt immer auf Position 1, unabhängig vom Sortiermodus.

### Ein Repository öffnen

- **Doppelklick** auf ein Repository, um es zu öffnen
- Oder auswählen und **Enter** drücken

Das aktuelle Repository ist in der Liste hervorgehoben.

### Kontextmenü

Rechtsklick auf ein Repository für zusätzliche Optionen:

| Aktion | Beschreibung |
|--------|--------------|
| **Repository öffnen** | Das ausgewählte Repository öffnen |
| **Im Dateimanager öffnen** | Ordner im System-Dateiexplorer öffnen |
| **Pfad kopieren** | Repository-Pfad in Zwischenablage kopieren |
| **Aus Liste entfernen** | Aus der Liste der kürzlich verwendeten entfernen (löscht nicht das Repo) |

### Tastaturnavigation

| Taste | Aktion |
|-------|--------|
| `Hoch/Runter` | Durch Repositories navigieren |
| `Enter` | Ausgewähltes Repository öffnen |
| `Delete` | Aus Liste entfernen |

## Kürzlich verwendete Repositories

Das Panel merkt sich standardmäßig deine letzten 20 geöffneten Repositories (konfigurierbar bis 200 in den Einstellungen). Diese Liste wird in deinen Anwendungseinstellungen gespeichert und bleibt zwischen Sitzungen erhalten.

Das Panel zeigt jedes Repository mit:
- Repository-Name und **aktuellem Branch** (z.B. "MyProject (main)")
- Vollständiger Pfad zum Repository
- Branch-Namen werden blau für einfache Identifizierung angezeigt

Repositories werden automatisch hinzugefügt, wenn du:
- Ein Repository über Datei → Öffnen öffnest
- Ein neues Repository klonst
- Ein neues Repository initialisierst

## Maximale Repositories konfigurieren

Du kannst konfigurieren, wie viele Repositories im Panel gespeichert werden:

1. Öffne **Bearbeiten → Einstellungen** (oder drücke `Ctrl+,`)
2. Gehe zum **Erscheinungsbild**-Tab
3. Unter **Repositories-Panel** passe **Max. kürzlich verwendete Repositories** an (5-200)
4. Klicke **OK** zum Speichern

Der Standard ist 20 Repositories. Für größere Workflows mit vielen Projekten erhöhe auf 50, 100 oder mehr.

## Tastaturkürzel

| Kürzel | Aktion |
|--------|--------|
| `Ctrl+Shift+R` | Repositories-Panel umschalten |

## Tipps

### Schnelles Projektwechseln
Halte das Panel erweitert, während du an mehreren verwandten Projekten arbeitest, für sofortiges Wechseln.

### Repositories schnell finden
Bei vielen Repositories verwende das Filterfeld, um sofort zu finden, was du brauchst.

### Workflow organisieren
Verwende Sortierung passend zu deinem Workflow:
- **Zuletzt verwendet**: Standard, am besten für aktive Projekte
- **Name (A-Z)**: Wenn du den genauen Namen kennst
- **Pfad (A-Z)**: Wenn Repositories nach Verzeichnisstruktur organisiert sind

## Nächste Schritte

- Erfahre mehr über [Repositories öffnen](../getting-started.md)
- Erkunde andere [Funktionen](../index.md)
