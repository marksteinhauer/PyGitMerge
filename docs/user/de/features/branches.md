# Branch-Verwaltung

Das **Branch-Panel** in der linken Seitenleiste gibt dir volle Kontrolle über die Branches deines Repository.

---

## Der Feature-Branch-Workflow

Bevor wir in die Details gehen, hier das Gesamtbild: So arbeiten die meisten Entwickler mit Branches.

## Das Branch-Panel

### Lokale Branches
Branches auf deinem Computer. Du kannst diese erstellen, wechseln, umbenennen und löschen.

### Remote-Branches
Branches auf dem Remote-Server (wie GitHub). Dies sind schreibgeschützte Referenzen, die zeigen, was auf dem Remote existiert.

### Aktueller Branch
Hervorgehoben mit fetter Schrift und/oder Icon. Dies ist der Branch, zu dem deine Commits gehen.

## Branches wechseln

Um zu ändern, an welchem Branch du arbeitest:

1. **Doppelklick** auf den Branch-Namen, oder
2. **Rechtsklick** -> **Checkout**

Deine Dateien werden aktualisiert, um dem Inhalt des ausgewählten Branches zu entsprechen.

### Bei uncommitteten Änderungen

Git benötigt ein sauberes Arbeitsverzeichnis, um Branches zu wechseln. Du wirst aufgefordert:

- **Committen** - Deine Änderungen zuerst speichern
- **Stashen** - Änderungen temporär speichern
- **Verwerfen** - Änderungen wegwerfen (vorsichtig!)

## Branches erstellen

### Vom aktuellen Branch

1. Klicke die **+ Neuer Branch**-Schaltfläche
2. Gib einen beschreibenden Namen ein
3. Klicke **Erstellen**

Der neue Branch startet von deiner aktuellen Position und wird zum aktiven Branch.

### Von einem anderen Branch

1. Rechtsklick auf den Branch, von dem du abzweigen möchtest
2. **Branch von hier erstellen** wählen
3. Namen eingeben
4. **Erstellen** klicken

### Branch-Benennungstipps

Verwende Präfixe zur Kategorisierung:
- `feature/user-authentication`
- `bugfix/login-crash`
- `hotfix/security-patch`
- `experiment/new-algorithm`

Vermeide Leerzeichen und Sonderzeichen. Verwende Bindestriche oder Unterstriche.

## Branches umbenennen

### Nur lokaler Branch

1. Rechtsklick auf den Branch
2. **Umbenennen** wählen
3. Neuen Namen eingeben
4. Enter drücken

### Umbenennen mit Remote-Update

Beim Umbenennen eines Branches, der zum Remote gepusht wurde:

1. Rechtsklick auf den Branch
2. **Umbenennen** wählen
3. Neuen Namen eingeben
4. **Auch auf Remote umbenennen** aktivieren
5. Enter drücken

## Branches löschen

### Lokale Branches

1. Zuerst zu einem anderen Branch wechseln
2. Rechtsklick auf den zu löschenden Branch
3. **Branch löschen** wählen
4. Löschung bestätigen

### Remote-Branches

1. Rechtsklick auf den Remote-Branch
2. **Remote-Branch löschen** wählen
3. Bestätigen (dies betrifft den Server!)

## Branches mergen

Um einen anderen Branch in deinen aktuellen zu mergen:

1. Stell sicher, dass du auf dem Ziel-Branch bist (z.B. `main`)
2. Rechtsklick auf den Branch, den du mergen möchtest
3. **Merge in [aktueller Branch]** wählen

Bei Konflikten öffnet sich der [Merge-Editor](merge-editor.md).

## Tracking-Status

### Ahead/Behind-Anzeige

Das Branch-Panel zeigt Tracking-Informationen:
- ↑2 - Du hast 2 Commits zum Pushen (ahead)
- ↓3 - Remote hat 3 Commits, die du nicht hast (behind)
- ↑2↓3 - Beides (du musst pullen und pushen)
- **Kein Indikator** - Branch trackt keinen Remote

### Tracking einrichten

Für neue Branches wird das Tracking automatisch beim ersten Push eingerichtet.

## Branch-Operationen-Menü

Rechtsklick auf einen beliebigen Branch für verfügbare Aktionen:

| Aktion | Beschreibung |
|--------|--------------|
| **Checkout** | Zu diesem Branch wechseln |
| **Merge in...** | Diesen Branch in aktuellen mergen |
| **Rebase auf...** | Aktuellen Branch auf diesen rebasen |
| **Branch erstellen** | Neuen Branch von hier erstellen |
| **Umbenennen** | Branch-Namen ändern |
| **Löschen** | Branch entfernen |
| **Push** | Diesen Branch zum Remote pushen |
| **Upstream setzen** | Getrackte Remote-Branch setzen oder ändern |
| **Name kopieren** | Branch-Namen in Zwischenablage kopieren |

## Best Practices

### Branches kurzlebig halten
Features schnell fertigstellen und mergen. Lang laufende Branches divergieren und werden schwer zu mergen.

### Gemergte Branches löschen
Nach dem Mergen Feature-Branches löschen, um die Liste übersichtlich zu halten.

### Vor dem Erstellen von Branches pullen
Neue Branches von der neuesten Version von `main` starten, um zukünftige Konflikte zu minimieren.

### Beschreibende Namen verwenden
Dein zukünftiges Ich wird dankbar sein. `feature/user-profile-avatar-upload` ist besser als `branch3`.

## Tastaturkürzel

| Kürzel | Aktion |
|--------|--------|
| `Enter` | Zum ausgewählten Branch wechseln |
| `Delete` | Ausgewählten Branch löschen |
| `F2` | Ausgewählten Branch umbenennen |

---

## Nächste Schritte

- Erfahre mehr über [Merging](../concepts/merging.md) von Branches
- Behandle [Konflikte](../concepts/conflicts.md), wenn sie auftreten
- Erkunde [Stash](stash.md) für temporäre Arbeitsspeicherung
