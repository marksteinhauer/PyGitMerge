# Force-Push und Upstream-Rebase

## Was ist ein Force-Push?

Ein **Force-Push** (`git push --force` oder `git push -f`) liegt vor, wenn jemand die Historie eines Remote-Branches mit seiner eigenen Version überschreibt, auch wenn dadurch Commits entfernt werden, die zuvor auf dem Remote waren.

Dies passiert typischerweise, wenn jemand:
- Seinen Branch auf eine neuere Version von main/master rebaset
- Commits ändert, die bereits gepusht wurden
- Interactive Rebase verwendet, um Commits zu squashen, umzuordnen oder zu bearbeiten

## Warum ist das ein Problem?

Wenn ein Kollege einen Branch force-pusht, an dem du auch arbeitest, wird dein lokaler Branch "verwaist":

```
Vor dem Force-Push:
    Remote:  A -> B -> C -> D
    Lokal:   A -> B -> C -> D -> E (deine Arbeit)

Nach dem Force-Push des Kollegen:
    Remote:  A -> B' -> C' -> D' (rebasete Commits - andere SHAs!)
    Lokal:   A -> B -> C -> D -> E (noch basierend auf ALTEN Commits B, C, D)
```

Dein Commit E basiert auf Commit D, aber D existiert nicht mehr auf dem Remote! Git sieht dies als "Branches sind divergiert", erklärt aber nicht warum.

## Wie PyGitMerge dies erkennt

PyGitMerge erkennt Upstream-Rebases automatisch durch Prüfung von:

1. Ob dein lokaler Branch vom Remote divergiert ist (Commits vor UND hinter)
2. Ob die Parent-Commits deiner lokalen Commits noch in der Remote-Historie existieren
3. Wenn sie nicht existieren -> Upstream wurde rebaset/force-gepusht

Wenn erkannt, zeigt PyGitMerge dir:
- Eine klare Erklärung, was passiert ist
- Welche deiner lokalen Commits betroffen sind
- Welche neuen Commits auf dem Remote sind
- Sichere Optionen zur Lösung der Situation

## Lösungsoptionen

Wenn PyGitMerge einen Upstream-Rebase erkennt, hast du drei Optionen:

### 1. Remote-Version akzeptieren

**Am besten für:** Wenn du keine wichtige lokale Arbeit hast, oder deine Änderungen bereits in den rebaseten Commits enthalten sind.

**Was es tut:** Setzt deinen lokalen Branch zurück, um genau dem Remote zu entsprechen.

**Warnung:** Dies verwirft alle lokalen Commits, die nicht auf dem Remote sind!

### 2. Lokale Commits auf Remote rebasen

**Am besten für:** Wenn du lokale Commits hast, die du behalten und auf den neuen Remote-Zustand anwenden möchtest.

**Was es tut:** Wendet deine lokalen Commits erneut auf die neuen Remote-Commits an und erstellt dabei neue Commit-SHAs.

**Hinweis:** Dies kann Konfliktlösung erfordern, wenn sich deine Änderungen mit den rebaseten Commits überschneiden.

### 3. Backup erstellen, dann Remote akzeptieren (Sicherste Option)

**Am besten für:** Wenn du unsicher bist, was zu tun ist, oder deine Arbeit für spätere Überprüfung bewahren möchtest.

**Was es tut:**
1. Erstellt einen Backup-Branch (z.B. `feature-x-backup-2024-02-14`)
2. Setzt deinen lokalen Branch zurück, um dem Remote zu entsprechen

Du kannst dann den Backup-Branch überprüfen und alle benötigten Commits cherry-picken.

## Automatische Backup-Option

PyGitMerge bietet ein Kontrollkästchen "Automatisch Backup erstellen" (standardmäßig aktiviert), das vor jeder Auflösungsaktion einen Backup-Branch erstellt. Dies bietet ein Sicherheitsnetz, falls du deinen ursprünglichen Zustand wiederherstellen musst.

## Best Practices zur Vermeidung von Force-Push-Problemen

### Als Teammitglied:
1. **Kommunizieren:** Informiere Teammitglieder vor dem Force-Push auf einen geteilten Branch
2. **Zuerst pullen:** Hole immer die neuesten Änderungen vor dem Rebasen
3. **Feature-Branches verwenden:** Beschränke Force-Pushes auf persönliche Feature-Branches

### Als Reviewer/Maintainer:
1. **Merge-Commits verwenden** anstelle von Squash-and-Merge für geteilte Branches
2. **Protected Branches** in Betracht ziehen, die Force-Push verhindern
3. **Team-Workflows dokumentieren** rund um Rebasen und Force-Pushen

## Häufige Szenarien

### Szenario 1: Kollege hat rebaset, um von Main zu aktualisieren

Dein Kollege hat seinen Feature-Branch auf den neuesten Main-Branch rebaset und force-gepusht. Deine lokalen Commits basieren noch auf der alten Version.

**Empfohlen:** Rebase deine lokalen Commits auf den neuen Remote, oder erstelle zuerst ein Backup, wenn du unsicher bist.

### Szenario 2: Code-Review führte zu gesquashten Commits

Der Branch wurde im Rahmen des Code-Reviews gesquasht. Der Inhalt ist derselbe, aber die Commit-Struktur hat sich geändert.

**Empfohlen:** Remote-Version akzeptieren (deine Änderungen sind bereits dort, nur kombiniert).

### Szenario 3: Kollege hat versehentlich falschen Branch force-gepusht

Jemand hat versehentlich force-gepusht und deine Arbeit könnte verloren sein.

**Empfohlen:** Backup erstellen, dann Remote akzeptieren. Dein Backup-Branch bewahrt deine Arbeit für die Wiederherstellung.

## Technische Details

Der Erkennungsalgorithmus prüft, ob die Parent-Commits deiner lokalen Commits in der Historie des Remotes existieren, indem er:

1. Die Liste der Commits erhält, die "voraus" sind (lokale Commits nicht auf dem Remote)
2. Für jeden lokalen Commit prüft, ob seine Parent-Commits vom Remote-HEAD aus erreichbar sind
3. Wenn ein Parent nicht erreichbar ist, wurde der Upstream wahrscheinlich rebaset

Dies erfasst den häufigen Fall, in dem Commits mit anderen SHAs umgeschrieben wurden, auch wenn der Inhalt ähnlich ist.

## Siehe auch

- [Rebasing](rebasing.md) - Git-Rebase verstehen
- [Branches](branches.md) - Mit Branches arbeiten
- [Remotes](remotes.md) - Remote-Repositories verstehen
