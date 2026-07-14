# Nomenclatura de Branches

Los buenos nombres de Branch hacen el trabajo en equipo más fácil. Muestran inmediatamente en qué se está trabajando y para qué propósito existe el Branch.

---

## Convenciones

### Feature-Branches

**Patrón:** `feature/<ticket>-<descripcion-corta>`

**Ejemplos:**
- `feature/JIRA-123-user-login`
- `feature/GH-45-add-dark-mode`
- `feature/implement-search`

**Cuándo:** Para nueva funcionalidad

---

### Bugfix-Branches

**Patrón:** `bugfix/<ticket>-<que-esta-roto>`

**Ejemplos:**
- `bugfix/JIRA-456-button-alignment`
- `bugfix/fix-login-crash`
- `bugfix/GH-78-memory-leak`

**Cuándo:** Para correcciones de errores no críticos

---

### Hotfix-Branches

**Patrón:** `hotfix/<ticket>-<problema-critico>`

**Ejemplos:**
- `hotfix/JIRA-789-security-vulnerability`
- `hotfix/fix-production-crash`

**Cuándo:** Para errores críticos en producción que deben corregirse inmediatamente

**Importante:** Los Hotfix-Branches se crean directamente desde main y se hacen Merge rápidamente.

---

### Release-Branches

**Patrón:** `release/<version>`

**Ejemplos:**
- `release/1.2.0`
- `release/v2.0`
- `release/2.1.0-beta`

**Cuándo:** Para preparación de un release

---

### Experiment-Branches

**Patrón:** `experiment/<que-se-prueba>`

**Ejemplos:**
- `experiment/new-algorithm`
- `experiment/react-migration`

**Cuándo:** Para trabajo exploratorio que quizás se descarte

---

## Qué evitar

| Malo | Problema | Mejor |
|------|----------|-------|
| `my-branch` | ¿Quién es "my"? ¿Qué se hace? | `feature/add-user-settings` |
| `test` | ¿Qué se prueba? ¿Temporal? | `experiment/new-login-flow` |
| `final-version` | Siempre hay un "final-final" | `release/1.0.0` |
| `fix` | ¿Qué se arregla? | `bugfix/JIRA-123-button-color` |
| `asdf` | Completamente sin sentido | Elegir nombre descriptivo |
| `branch con espacios` | Espacios no permitidos | `branch-con-guiones` |

---

## Mejores prácticas

1. **Usar solo minúsculas**
   - Bueno: `feature/add-login`
   - Malo: `Feature/Add-Login`

2. **Separar palabras con guiones**
   - Bueno: `feature/add-dark-mode`
   - Malo: `feature/add_dark_mode`

3. **Mantener nombres cortos pero descriptivos**
   - Máx. 50 caracteres
   - Contiene lo esencial

4. **Incluir números de ticket (si existen)**
   - Permite rastreo
   - `feature/JIRA-123-user-auth`

5. **Eliminar Branches después del Merge**
   - Mantiene el Repository limpio
   - Los Commits permanecen

---

## En PyGitMerge

1. **Crear Branch:**
   - Clic derecho en el Panel de Branches > Create Branch
   - O: `Ctrl+B`

2. **Renombrar Branch:**
   - Clic derecho en Branch > Rename

3. **Eliminar Branch:**
   - Clic derecho en Branch > Delete

---

## Véase también

- [Workflows](workflows/) - Cómo se usan los Branches en diferentes workflows
- [Glosario: Branch](../glossary.md#branch)
