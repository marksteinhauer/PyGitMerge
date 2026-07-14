# Stash

**Stash** ermöglicht das temporäre Speichern von uncommitteter Arbeit, ohne sie zu committen. Es ist wie eine Zwischenablage für deine Änderungen.

## Wann Stash verwenden

### Branches wechseln
Du arbeitest an einem Feature, musst aber schnell einen Bug auf einem anderen Branch beheben. Stashe deine Arbeit, behebe den Bug, dann stelle deine Arbeit wieder her.

### Updates pullen
Du hast lokale Änderungen, musst aber vom Remote pullen. Stashen, pullen, dann wiederherstellen.

### Experimentieren
Möchtest du etwas ausprobieren, aber deine aktuelle Arbeit sicher aufbewahren? Stashe sie zuerst.

### Aufräumen
Brauchst du vorübergehend ein sauberes Arbeitsverzeichnis? Stashe alles.

## Änderungen stashen

### Alle Änderungen stashen

1. **Git -> Stash...** (`Ctrl+Shift+S`), oder
2. Klicke die **Stash**-Schaltfläche in der Seitenleiste

Alle deine geänderten Dateien werden im Stash gespeichert und dein Arbeitsverzeichnis wird sauber.

### Stash mit Nachricht

Beim Stashen kannst du eine Beschreibung hinzufügen:
1. Wähle **Stash mit Nachricht**
2. Gib eine Beschreibung ein wie "WIP: Benutzerprofil-Feature"
3. Klicke **Stash**

Nachrichten helfen dir zu erinnern, was jeder Stash enthält.

### Was gestasht wird

Standardmäßig:
- Geänderte getrackte Dateien ✓
- Gestagte Änderungen ✓
- Ungetrackte Dateien ✗ (optional)
- Ignorierte Dateien ✗

Um ungetrackte Dateien einzuschließen, aktiviere die Option "Ungetrackte einschließen".

## Das Stash-Panel

In der linken Seitenleiste erweitere **Stashes**, um deine gespeicherten Stashes zu sehen:

```
Stashes
├── stash@{0}: WIP: Benutzerprofil-Feature
├── stash@{1}: Schneller Fix-Versuch
└── stash@{2}: Experimentelle Änderungen
```

Der neueste Stash ist oben (Index 0).

## Stash-Inhalt anzeigen

Vor dem Wiederherstellen kannst du sehen, was in einem Stash ist:

1. Klicke auf den Stash im Panel
2. Sieh die Liste der geänderten Dateien
3. Klicke auf eine Datei, um den Diff zu sehen

## Gestashte Änderungen wiederherstellen

### Apply (Stash behalten)

Stellt die Änderungen wieder her, behält aber den Stash für später:

1. Rechtsklick auf den Stash
2. **Apply** wählen

Verwende dies, wenn du die gleichen Änderungen möglicherweise erneut benötigst.

### Pop (Anwenden und Löschen)

Stellt die Änderungen wieder her und entfernt den Stash:

1. Rechtsklick auf den Stash
2. **Pop** wählen

Verwende dies für normale "stelle meine Arbeit wieder her"-Szenarien.

### Unterschiede

| Aktion | Stellt Änderungen wieder her | Entfernt Stash |
|--------|------------------------------|----------------|
| Apply | Ja | Nein |
| Pop | Ja | Ja |

## Stashes löschen

### Einen Stash löschen

1. Rechtsklick auf den Stash
2. **Löschen** wählen
3. Bestätigen

### Alle Stashes löschen

1. Rechtsklick auf **Stashes**-Überschrift
2. **Alle Stashes löschen** wählen
3. Bestätigen

> **Warnung:** Gelöschte Stashes können nicht wiederhergestellt werden!

## Branches aus Stashes erstellen

Wenn dein Stash zu etwas Bedeutendem gewachsen ist:

1. Rechtsklick auf den Stash
2. **Branch aus Stash erstellen** wählen
3. Branch-Namen eingeben
4. Der Stash wird auf den neuen Branch angewendet

Dies ist nützlich, wenn du realisierst, dass dein "schnelles Experiment" ein richtiger Feature-Branch sein sollte.

## Stash-Konflikte

Wenn du einen Stash anwendest oder poppst, können Konflikte auftreten, wenn:
- Die Datei sowohl im Stash als auch in deinem aktuellen Branch geändert wurde
- Der Stash auf einem anderen Branch erstellt wurde

Löse Konflikte wie Merge-Konflikte - der Merge-Editor wird geöffnet.

## Häufige Workflows

### Schneller Branch-Wechsel

```
1. Am Feature arbeiten...
2. Dringender Bug-Report kommt rein
3. Stash (aktuelle Arbeit speichern)
4. Zum main-Branch wechseln
5. Bug beheben, committen
6. Zurück zum Feature-Branch wechseln
7. Pop Stash (Arbeit wiederherstellen)
8. Feature-Entwicklung fortsetzen
```

### Sicherer Pull

```
1. Lokale Änderungen haben
2. Änderungen stashen
3. Vom Remote pullen
4. Stash poppen
5. Eventuelle Konflikte lösen
```

### Etwas Riskantes ausprobieren

```
1. Aktuellen guten Zustand stashen
2. Riskantes Experiment versuchen
3. Wenn es funktioniert: Fortfahren (optional Stash löschen)
4. Wenn es fehlschlägt: Änderungen verwerfen, Stash poppen
```

## Best Practices

### Nachrichten hinzufügen
Immer beschreiben, was du gestasht hast. "WIP am Login-Feature" ist viel besser als das Standard "WIP on branch-name: commit-message".

### Stashes nicht horten
Stashes sind temporärer Speicher, nicht langfristig. Wenn du viele Stashes hast, erwäge, richtige Branches zu erstellen.

### Vor dem Poppen prüfen
Stash-Inhalt vor dem Wiederherstellen ansehen. Stell sicher, dass du den richtigen anwendest.

### Häufig stashen
Beim Kontextwechsel großzügig stashen. Es ist schnell und reversibel.

## Tastaturkürzel

Konfiguriere in den Einstellungen, übliche Standards:

| Aktion | Beschreibung |
|--------|--------------|
| Stash | Aktuelle Änderungen im Stash speichern |
| Pop | Neuesten Stash wiederherstellen |

## Nächste Schritte

- Erfahre mehr über [Branches](../concepts/branches.md) für längerfristige Arbeitstrennung
- Verstehe die [Änderungsansicht](changes-view.md) für Committen statt Stashen
- Erkunde [Tastaturkürzel](../keyboard-shortcuts.md) für schnelles Stashen
