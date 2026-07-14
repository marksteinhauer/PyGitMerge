# Git Best Practices

Dieser Abschnitt hilft dir, Git effektiv zu nutzen und typische Fehler zu vermeiden.

---

## Grundlagen

### [Branch-Benennung](branch-naming.md)
Wie du Branches sinnvoll benennst, damit alle im Team verstehen woran gearbeitet wird.

### [Commit-Messages](commit-messages.md)
Wie du aussagekraeftige Commit-Messages schreibst die auch in 6 Monaten noch verstaendlich sind.

### [Merge vs. Rebase](merge-vs-rebase.md)
Wann du Merge verwenden solltest und wann Rebase - mit klarem Entscheidungsbaum.

---

## Workflows

Verschiedene Teams nutzen verschiedene Git-Workflows. Hier findest du die gaengigsten:

### [GitFlow](workflows/gitflow.md)
Strukturierter Workflow mit main, develop, feature, release und hotfix Branches. Gut fuer Teams mit geplanten Releases.

### [GitHub Flow](workflows/github-flow.md)
Einfacher Workflow mit nur main und Feature-Branches. Ideal fuer Continuous Deployment.

### [Trunk-Based Development](workflows/trunk-based.md)
Alle arbeiten direkt auf main. Erfordert Feature Flags und exzellente Testabdeckung.

### [Welcher Workflow passt?](workflows/choosing.md)
Hilfe bei der Wahl des richtigen Workflows fuer dein Team.

---

## Quick Reference

| Situation | Empfehlung |
|-----------|------------|
| Neues Feature | `feature/beschreibung` Branch von main |
| Bugfix | `bugfix/ticket-beschreibung` Branch |
| Kritischer Produktions-Bug | `hotfix/beschreibung` direkt von main |
| Branch schon gepusht? | MERGE verwenden |
| Branch nur lokal? | Rebase ist OK |
| Unsicher? | MERGE ist immer sicher |

---

## Siehe auch

- [Glossar](../glossary.md) - Alle Git-Begriffe erklaert
- [Troubleshooting](../troubleshooting/common-issues.md) - Probleme loesen
