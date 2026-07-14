# Trunk-Based Development

Trunk-Based Development ist ein Workflow, bei dem alle Entwickler direkt auf dem Hauptbranch (trunk/main) arbeiten. Er erfordert Feature Flags und exzellente Testabdeckung.

---

## Übersicht

| Aspekt | Details |
|--------|---------|
| Komplexität | Mittel (erfordert Disziplin) |
| Branches | main + optionale kurzlebige Branches |
| Ideal für | Erfahrene Teams, Continuous Deployment |

---

## Das Prinzip

Alle Entwickler committen direkt (oder über sehr kurzlebige Branches) in den Hauptbranch.

```
main  ----*----*----*----*----*----*----*----
           \  /      \  /
            *          *
         (1 Tag)    (1 Tag)
```

**Keine langlebigen Branches!**

---

## Voraussetzungen

### 1. Exzellente Test-Abdeckung

- Mindestens 80% Code Coverage
- Automatisierte Tests bei jedem Commit
- Tests müssen schnell sein (<10 Min)

### 2. Feature Flags

- Unfertige Features werden hinter Flags versteckt
- Ermöglicht Deployment von "Work in Progress"
- Code ist in main, aber nicht aktiv

```python
if feature_flags.is_enabled("new_dashboard"):
    show_new_dashboard()
else:
    show_old_dashboard()
```

### 3. Schnelle CI/CD Pipeline

- Feedback innerhalb von Minuten
- Automatisches Deployment bei grünen Tests
- Rollback-Möglichkeit

### 4. Erfahrenes Team

- Gute Code-Review-Kultur
- Disziplin bei Commit-Qualität
- Schnelle Reaktion bei Problemen

---

## Kurzlebige Branches (Optional)

Manche Teams erlauben sehr kurzlebige Feature-Branches:

**Regeln:**
- Maximal 1-2 Tage
- Nur ein Entwickler
- Schnell mergen

```
main  ----*----*----*----*----
           \  /
            *  (wenige Commits, 1 Tag)
```

---

## Der Workflow

### Ohne Feature-Branches

1. **Pull** - Neuesten Stand holen
2. **Develop** - Kleine, fertige Änderung machen
3. **Test lokal** - Sicherstellen, dass nichts kaputt ist
4. **Commit & Push** - Direkt auf main
5. **CI prüft** - Automatische Tests
6. **Deploy** - Automatisch nach grünen Tests

### Mit kurzlebigen Branches

1. **Branch erstellen** von main
2. **Entwickeln** (max. 1-2 Tage)
3. **Regelmäßig rebasen** auf main
4. **Merge** so schnell wie möglich
5. **Branch löschen**

---

## Feature Flags im Detail

### Warum?

- Unfertige Features können deployed werden
- A/B Testing möglich
- Schnelles Abschalten bei Problemen
- Graduelles Rollout

### Beispiel

```python
# Feature Flag prüfen
if feature_flags.is_enabled("new_search"):
    return new_search_algorithm(query)
else:
    return old_search(query)
```

### Lebenszyklus

1. **Flag erstellen** - `new_feature: false`
2. **Feature entwickeln** - Hinter Flag versteckt
3. **Intern testen** - Flag für Entwickler aktivieren
4. **Graduelles Rollout** - 10%, 50%, 100% der User
5. **Flag entfernen** - Code aufräumen

---

## Vorteile

- **Schnelle Integration** - Keine Merge-Hölle
- **Einfache Historie** - Linear, leicht zu verstehen
- **Schnelles Feedback** - Probleme früh erkennen
- **Continuous Deployment** - Jederzeit releasen

## Nachteile

- **Hohe Anforderungen** - Gute Tests zwingend
- **Feature Flags nötig** - Zusätzliche Infrastruktur
- **Disziplin erforderlich** - Schlechte Commits brechen alles
- **Nicht für Anfänger** - Erfahrung nötig

---

## Wann Trunk-Based verwenden?

**Ideal für:**
- Erfahrene Teams mit guter Test-Kultur
- Continuous Deployment (mehrmals täglich)
- Teams, die Feature Flags implementiert haben
- Produkte mit schnellen Iterationen

**Nicht ideal für:**
- Teams ohne gute CI/CD
- Projekte ohne ausreichende Tests
- Unerfahrene Teams
- Software mit langen Release-Zyklen

---

## Häufige Fehler

### 1. Keine Feature Flags

**Problem:** Unfertige Features in Produktion

**Lösung:** Feature Flags implementieren BEVOR du zu Trunk-Based wechselst

### 2. Unzureichende Tests

**Problem:** Bugs in Produktion

**Lösung:** Test-Abdeckung auf >80% bringen

### 3. Zu lange Branches

**Problem:** Branches, die doch länger als 1-2 Tage leben

**Lösung:** Strikt auf kurze Branches achten, Features kleiner schneiden

### 4. Keine schnelle CI

**Problem:** Langes Warten auf Feedback

**Lösung:** CI auf <10 Minuten optimieren

---

## Vergleich mit anderen Workflows

| Aspekt | Trunk-Based | GitHub Flow | GitFlow |
|--------|-------------|-------------|---------|
| Branches | ~0 | 2 | 5 |
| Branch-Lebensdauer | <2 Tage | Tage/Wochen | Wochen |
| Feature Flags | Erforderlich | Optional | Unnötig |
| Test-Anforderung | Sehr hoch | Hoch | Mittel |
| Release-Frequenz | Sehr hoch | Hoch | Niedrig |

---

## Migration zu Trunk-Based

1. **Tests verbessern** - Ziel: 80%+ Coverage
2. **CI beschleunigen** - Ziel: <10 Minuten
3. **Feature Flags einführen** - Infrastruktur aufbauen
4. **Branches verkürzen** - Sukzessive kürzer werden
5. **Team schulen** - Neue Arbeitsweise erklären

---

## Siehe auch

- [GitHub Flow](github-flow.md) - Einfacherer Workflow
- [GitFlow](gitflow.md) - Strukturierterer Workflow
- [Welcher Workflow passt?](choosing.md)
