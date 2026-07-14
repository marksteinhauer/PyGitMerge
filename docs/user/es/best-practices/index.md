# Mejores prácticas de Git

Esta sección le ayuda a usar Git de forma efectiva y evitar errores típicos.

---

## Fundamentos

### [Nomenclatura de Branches](branch-naming.md)
Cómo nombrar Branches de manera significativa para que todo el equipo entienda en qué se está trabajando.

### [Mensajes de Commit](commit-messages.md)
Cómo escribir mensajes de Commit expresivos que sigan siendo comprensibles después de 6 meses.

### [Merge vs. Rebase](merge-vs-rebase.md)
Cuándo usar Merge y cuándo Rebase - con un árbol de decisión claro.

---

## Workflows

Diferentes equipos usan diferentes workflows de Git. Aquí encontrará los más comunes:

### [GitFlow](workflows/gitflow.md)
Workflow estructurado con Branches main, develop, feature, release y hotfix. Bueno para equipos con releases planificados.

### [GitHub Flow](workflows/github-flow.md)
Workflow simple con solo main y Feature-Branches. Ideal para Continuous Deployment.

### [Trunk-Based Development](workflows/trunk-based.md)
Todos trabajan directamente en main. Requiere Feature Flags y excelente cobertura de tests.

### [¿Qué workflow es adecuado?](workflows/choosing.md)
Ayuda para elegir el workflow correcto para su equipo.

---

## Referencia rápida

| Situación | Recomendación |
|-----------|---------------|
| Nueva característica | Branch `feature/descripcion` desde main |
| Bugfix | Branch `bugfix/ticket-descripcion` |
| Bug crítico en producción | `hotfix/descripcion` directo desde main |
| ¿Branch ya fue pusheado? | Usar MERGE |
| ¿Branch solo local? | Rebase está OK |
| ¿Inseguro? | MERGE es siempre seguro |

---

## Véase también

- [Glosario](../glossary.md) - Todos los términos de Git explicados
- [Solución de problemas](../troubleshooting/common-issues.md) - Resolver problemas
