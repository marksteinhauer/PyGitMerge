# Mensajes de Commit

Los buenos mensajes de Commit explican POR QUÉ se hizo un cambio, no solo QUÉ se cambió. El historial debería contar una historia.

---

## De un vistazo

[📋 Mostrar tarjeta de referencia rápida](card:commit-messages)

## El formato

```
<tipo>(<área>): <resumen corto>

<descripción detallada - opcional>

<footer - opcional>
```

### Ejemplo

```
feat(auth): Add two-factor authentication

Implement TOTP-based 2FA for user accounts. Users can now
enable 2FA in their security settings.

Closes #123
```

---

## Tipos

| Tipo | Significado |
|------|-------------|
| `feat` | Nueva funcionalidad para el usuario |
| `fix` | Corrección de bug para el usuario |
| `docs` | Solo cambios de documentación |
| `style` | Formateo (sin cambios de código) |
| `refactor` | Cambio de código sin nuevas funcionalidades ni correcciones |
| `perf` | Mejora de rendimiento |
| `test` | Tests añadidos o corregidos |
| `chore` | Proceso de build o herramientas auxiliares |

---

## Las reglas

### 1. Primera línea máximo 50 caracteres

La primera línea es el resumen. Se muestra truncada en muchas herramientas (GitHub, GitLab, PyGitMerge).

**Bueno:** `fix(auth): Prevent session timeout during upload`

**Malo:** `Fixed a bug where users would be logged out when uploading large files because the session timeout was...`

### 2. Dejar la segunda línea vacía

Una línea vacía separa el resumen de los detalles. Sin ella, ambas partes se unen.

### 3. Ajustar el cuerpo a 72 caracteres

El cuerpo (detalles opcionales) debe ajustarse a 72 caracteres para mejor legibilidad en la terminal.

### 4. Usar imperativo

Escriba como si estuviera dando un comando a Git:
- "Add feature" no "Added feature"
- "Fix bug" no "Fixed bug"

Git mismo usa imperativo: "Merge branch...", "Revert commit..."

### 5. Explique POR QUÉ, no solo QUÉ

El QUÉ se ve en el diff. El POR QUÉ es el valor añadido del mensaje de Commit.

**Malo:** `Changed timeout from 30 to 60`

**Bueno:** `Increase timeout to prevent failures on slow connections`

---

## Ejemplos

### Malo

| Mensaje | Problema |
|---------|----------|
| `fix` | ¿Qué se arregló? |
| `WIP` | No debería commitearse |
| `asdfasdf` | Sin sentido |
| `Changed stuff` | ¿Qué cosas? |
| `Fixed bug in login that was causing users to...` | Demasiado largo para la primera línea |

### Bueno

```
fix(auth): Prevent session timeout during file upload

The upload process could take longer than the default session
timeout of 30 minutes for large files. Extended timeout for
upload requests to 2 hours.

Fixes #456
```

```
feat(search): Add fuzzy search for repository files

Implements Levenshtein distance algorithm for typo-tolerant
file search. Configurable threshold in settings.

Closes #789
```

```
refactor(ui): Extract commit list into separate component

Preparation for upcoming virtualized list feature.
No functional changes.
```

---

## Convenciones de equipo

Cuando trabaja en un equipo:

1. **Referencias a tickets:** Muchos equipos esperan números de tickets
   ```
   feat(auth): Add 2FA support [JIRA-123]
   ```

2. **Co-Authored-By:** En programación en parejas
   ```
   feat(ui): Add dark mode

   Co-Authored-By: Max Mustermann <max@example.com>
   ```

3. **Breaking Changes:**
   ```
   feat(api)!: Change authentication endpoint

   BREAKING CHANGE: /auth/login now requires JSON body
   instead of form data.
   ```

---

## En PyGitMerge

1. **Crear Commit:**
   - Pestaña Changes > Ingresar mensaje > Botón Commit
   - O: `Ctrl+Enter` cuando el mensaje está listo

2. **Cambiar mensaje de Commit:**
   - Interactive Rebase > Reword

3. **Plantillas (planeado):**
   - Settings > Git > Commit Template

---

## Frecuencia de Commits

- **Commitear frecuentemente:** Unidades pequeñas y lógicas
- **Commits atómicos:** Un Commit = un cambio
- **No commitear:** Estados WIP o código roto

**Consejo:** Si necesita "y" en el mensaje de Commit, quizás debería hacer dos Commits.

---

## Véase también

- [Glosario: Commit](../glossary.md#commit)
- [Interactive Rebase](../concepts/rebasing.md) - Cambiar Commits después del hecho
