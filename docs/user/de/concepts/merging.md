# Merging

**Merging** kombiniert die Arbeit aus zwei Branches zu einem. So integrierst du fertige Features zurück in deinen Haupt-Branch.

## Wann Mergen

- Ein Feature ist fertig und getestet
- Ein Bugfix ist bereit für das Deployment
- Du möchtest Updates vom Haupt-Branch in deinen Feature-Branch holen

## Wie Merging funktioniert

### Fast-Forward-Merge
Wenn der Ziel-Branch sich nicht geändert hat, seit du abgezweigt bist, bewegt Git einfach den Zeiger vorwärts. Kein tatsächlicher "Merge" ist nötig.

```
Vorher:
main:     A---B
               \
feature:        C---D

Nachher (fast-forward):
main:     A---B---C---D
```

### Three-Way-Merge
Wenn beide Branches neue Commits haben, erstellt Git einen neuen "Merge-Commit", der beide Historien kombiniert.

```
Vorher:
main:     A---B---E
               \
feature:        C---D

Nachher (Merge-Commit M):
main:     A---B---E---M
               \     /
feature:        C---D
```

## Merging in PyGitMerge

### Einen Branch in den aktuellen mergen

1. **Wechsle zum Ziel-Branch** (normalerweise `main`)
   - Doppelklick auf `main` in der Seitenleiste

2. **Starte den Merge**
   - Rechtsklick auf den Branch, den du mergen möchtest
   - Wähle **Merge in [aktueller Branch]**

   Oder verwende: **Git -> Merge...**

3. **Überprüfe das Ergebnis**
   - Bei Erfolg wird ein Merge-Commit erstellt
   - Bei Konflikten öffnet sich der [Merge-Editor](../features/merge-editor.md)

### Was nach dem Mergen passiert

- Alle Commits aus dem Quell-Branch sind jetzt Teil des Ziel-Branches
- Der Quell-Branch existiert weiterhin (lösche ihn, wenn du fertig bist)
- Die Historie zeigt, wo die Branches divergiert sind und sich wieder vereinigt haben

## Merge-Konflikte

Manchmal kann Git Änderungen nicht automatisch kombinieren - dies nennt man einen **Konflikt**. Dies passiert, wenn:

- Beide Branches dieselben Zeilen in einer Datei geändert haben
- Ein Branch eine Datei gelöscht hat, die der andere modifiziert hat
- Beide Branches eine Datei mit demselben Namen aber unterschiedlichem Inhalt hinzugefügt haben

Siehe [Konflikte lösen](conflicts.md) für den Umgang mit diesen Situationen.

## Merge-Strategien

### Merge-Commit (Standard)
Erstellt einen Merge-Commit, der die vollständige Historie beider Branches zeigt. Am besten geeignet, um die Feature-Entwicklungshistorie zu bewahren.

### Squash and Merge
Kombiniert alle Commits aus dem Feature-Branch zu einem einzigen Commit auf dem Ziel-Branch. Sauberere Historie, verliert aber individuelle Commit-Details.

### Rebase and Merge
Replayed Commits vom Feature-Branch auf den Ziel-Branch. Erstellt eine lineare Historie, schreibt aber Commit-Hashes um.

## Best Practices

### Häufig Mergen
Merge regelmäßig `main` in deinen Feature-Branch. Dies erkennt Konflikte früh, wenn sie leichter zu lösen sind.

### Vor dem Mergen testen
Stelle sicher, dass dein Feature-Branch korrekt funktioniert, bevor du in main mergst.

### Vor dem Mergen pullen
Bevor du in `main` mergst, pulle die neuesten Änderungen vom Remote, um sicherzustellen, dass du die aktuelle Version hast.

### Gute Merge-Commit-Nachrichten schreiben
Standard-Nachrichten wie "Merge branch 'feature'" sind in Ordnung, aber du kannst Kontext hinzufügen, was das Feature tut.

## Einen Merge rückgängig machen

### Vor dem Pushen
Wenn du den Merge noch nicht gepusht hast:
- Rechtsklick auf den Merge-Commit -> **Revert**, um den Merge-Commit rückgängig zu machen
- Deine Branches kehren in ihren Zustand vor dem Merge zurück

### Nach dem Pushen
Wenn du bereits gepusht hast, musst du:
1. Einen neuen Commit erstellen, der die Merge-Änderungen rückgängig macht
2. Oder mit deinem Team die sicherste Vorgehensweise besprechen

> **Warnung:** Führe niemals einen Force-Push auf geteilte Branches durch, es sei denn, du weißt, was du tust.

## Nächste Schritte

- Lerne, [Konflikte zu lösen](conflicts.md), wenn sie auftreten
- Erkunde den [Merge-Editor](../features/merge-editor.md) für visuelle Konfliktlösung
- Verstehe [Remote-Repositories](remotes.md) und das Pushen gemergter Änderungen
