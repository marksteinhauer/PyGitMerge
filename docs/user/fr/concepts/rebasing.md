# Rebasing

**Rebasing** ist eine Alternative zum Mergen, um Änderungen von einem Branche dans einen anderen zu integrieren. Es "verschiebt" deine Commits auf eine neue Basis.

## Was ist Rebasing?

Beim Rebasing werden deine Commits so umgeschrieben, als hättest du sie auf dem neuesten Stand des Ziel-Branches erstellt.

### Vorher (vor dem Rebase)

```
main:     A---B---C
               \
feature:        D---E
```

### Nachher (nach dem Rebase)

```
main:     A---B---C
                   \
feature:            D'---E'
```

Die Commits D und E werden als D' und E' neu erstellt - mit neuem Zeitstempel und basierend auf C.

## Rebase vs. Merge

| Aspekt | Merge | Rebase |
|--------|-------|--------|
| **Historie** | Zeigt alle Verzweigungen | Lineare Historie |
| **Merge-Commits** | Erzeugt Merge-Commits | Keine zusätzlichen Commits |
| **Sicherheit** | Verändert keine Historie | Schreibt Commits um |
| **Für geteilte Branches** | Sicher | Gefährlich! |

## Wann Rebase verwenden?

### Gute Anwendungsfälle

- **Lokale Feature-Branches aktualisieren**: Bevor du einen Pull Request erstellst
- **Aufräumen vor dem Merge**: Saubere, lineare Historie erstellen
- **Eigene Commits zusammenfassen**: Mit Interactive Rebase

### Wann NICHT rebasen

- **Bereits gepushte Branches**: Nie Commits rebasen, die andere bereits haben
- **Geteilte Branches**: Wenn andere am selben Branche arbeiten
- **Im Zweifel**: Lieber mergen - es ist sicherer

## Rebase dans PyGitMerge

### Feature-Branche auf main rebasen

1. Wechsle zu deinem Feature-Branche
2. Rechtsklick auf `main` im Branche-Panneau
3. Wähle **Rebase onto main**
4. Löse eventuelle Konflikte im Merge-Editor
5. Klicke **Continue Rebase** nach jeder Konfliktlösung

### Rebase abbrechen

Falls etwas schiefgeht:
- **Git → Abort** (during rebase)
- Oder dans der Konflikt-Ansicht: **Abort**

Dein Branche wird auf den Zustand vor dem Rebase zurückgesetzt.

## Konflikte beim Rebase

Da jeder Commit einzeln angewendet wird, können bei jedem Commit Konflikte auftreten.

### Ablauf bei Konflikten

1. Rebase stoppt beim problematischen Commit
2. Löse die Konflikte im Merge-Editor
3. Stage die gelösten Dateien
4. Klicke **Continue Rebase**
5. Wiederhole für weitere Konflikte

### Einen Commit überspringen

Wenn ein Commit nicht mehr relevant ist:
- Cliquez **Skip** dans le rebase conflict dialog

Der Commit wird ausgelassen und der Rebase fortgesetzt.

## Interactive Rebase

Mit Interactive Rebase kannst du Commits bearbeiten, zusammenfassen oder umsortieren.

### Mögliche Aktionen

| Aktion | Beschreibung |
|--------|--------------|
| **Pick** | Commit unverändert übernehmen |
| **Reword** | Commit-Message ändern |
| **Squash** | Mit vorherigem Commit zusammenfassen |
| **Drop** | Commit entfernen |

### Anwendung

1. Rechtsklick auf einen älteren Commit
2. Wähle **Interactive Rebase from here**
3. Wähle für jeden Commit die gewünschte Aktion
4. Bestätige mit **Start Rebase**

## Die goldene Regel

> **Rebase niemals Commits, die du bereits gepusht hast!**

Wenn andere deine Commits bereits haben und du sie rebased, entstehen Duplikate und Chaos im Dépôt.

### Sicheres Rebasen

- Nur lokale, nicht gepushte Commits rebasen
- Vor dem Rebase prüfen: Ist der Branche gepusht?
- Im Zweifel: Merge verwenden

## Best Practices

### Regelmäßig main dans Feature-Branche holen

```
1. git fetch origin
2. Rebase feature auf origin/main
```

So bleibst du aktuell und vermeidest große Konflikte später.

### Vor dem Pull Request aufräumen

Nutze Interactive Rebase um:
- WIP-Commits zusammenzufassen
- Commit-Messages zu verbessern
- Unnötige Commits zu entfernen

### Nach dem Rebase

Nach einem Rebase musst du mit `--force` pushen:
- **Push → Force Push** (mit Vorsicht!)
- Nur bei eigenen, nicht geteilten Branches

## Zusammenfassung

| Situation | Empfehlung |
|-----------|------------|
| Feature-Branche aktualisieren | Rebase auf main |
| Gemeinsamer Branche | Merge verwenden |
| Pull Request vorbereiten | Interactive Rebase |
| Bereits gepusht | Nie rebasen! |

## Nächste Schritte

- Verstehe [Merging](merging.md) als Alternative
- Lerne [Konflikte](conflicts.md) zu lösen
- Erkunde die [Branche-Verwaltung](../features/branches.md)
