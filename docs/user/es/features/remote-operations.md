# Operaciones Remotas

Las **Operaciones Remotas** permiten la colaboración con otros a través de servidores centrales como GitHub, GitLab o Bitbucket.

## ¿Qué son los Remotes?

Un **Remote** es una conexión a un Repository en un servidor. El Remote por defecto normalmente se llama `origin`.

### Ver información del Remote

En el Panel de Branches verá:
- **Branches locales**: Sus Branches locales
- **Branches remotos**: Branches en el servidor (ej. `origin/main`)

## Fetch - Obtener cambios

**Fetch** obtiene información del servidor sin cambiar sus archivos locales.

### Fetch de todos los Remotes

1. **Git → Fetch** o `Ctrl+Shift+F`
2. PyGitMerge obtiene todos los nuevos Commits y Branches

### Qué hace Fetch

- Actualiza Branches remotos (`origin/main`, etc.)
- Muestra nuevos Commits en el historial
- NO cambia sus Branches locales ni archivos

## Pull - Integrar cambios

**Pull** = Fetch + Merge. Obtiene cambios Y los integra en su Branch actual.

### Ejecutar Pull

1. **Git → Pull** (`Ctrl+Shift+L`) o botón de la barra de herramientas
2. Los cambios se obtienen del Remote
3. Se hace Merge automático en su Branch

### En caso de conflictos

Si sus cambios locales colisionan con los cambios del Remote:
1. Se abre el Merge Editor
2. Resuelva los conflictos
3. Complete el Merge

### Pull con Rebase

Alternativamente puede usar Pull con Rebase:
1. **Git → Pull** y elija la opción "Rebase"
2. Sus Commits locales se rebasan sobre los cambios del Remote
3. Crea un historial más lineal

## Push - Subir cambios

**Push** sube sus Commits al servidor.

### Ejecutar Push

1. Asegúrese de tener Commits (no solo cambios con stage)
2. **Git → Push** (`Ctrl+Shift+P`) o botón de la barra de herramientas
3. Sus Commits se suben al Remote

### Primer Push de un Branch

Para nuevos Branches:
1. Push como de costumbre
2. PyGitMerge configura el tracking automáticamente

### ¿Push rechazado?

Si el Remote tiene Commits más nuevos:
1. **Pull** primero los cambios del Remote
2. Resuelva posibles conflictos
3. **Push** de nuevo

### Opciones de Push

El diálogo de Push ofrece tres opciones importantes:

#### Force push (--force)

⚠️ **¡Precaución! Puede sobrescribir Commits**

- **Qué hace**: Sobrescribe el historial del Remote con su historial local
- **Cuándo usar**:
  - Después de un `git rebase` cuando ha reescrito el historial
  - En un `git commit --amend` si el Commit ya estaba pusheado
- **Cuándo NO usar**:
  - ¡Nunca en Branches donde otros desarrolladores trabajan!
  - Nunca en `main`/`master` (a menos que sepa exactamente lo que hace)
- **Riesgo**: Puede sobrescribir/eliminar Commits de otros desarrolladores

#### Set upstream (-u)

🔗 **Conecta su Branch local con el Branch remoto**

- **Qué hace**: Configura el tracking entre Branch local y remoto
- **Cuándo usar**:
  - **En el primer Push de un nuevo Branch** (¡muy recomendado!)
  - Cuando el Branch ya existe remotamente pero falta el tracking
- **Ventaja**: Después de configurar puede usar `Pull` y `Push` sin especificar el nombre del Remote

#### Include tags (--tags)

🏷️ **Pushea los Tags de Git también**

- **Qué hace**: Sube todos los Tags locales al Remote
- **Cuándo usar**:
  - Cuando ha creado Tags de release (ej. `v1.0.0`, `v1.2.3`)
  - En releases versionados
- **Cuándo NO usar**: En Push de desarrollo normal (Tags se gestionan por separado)

## Estado de Tracking

### Indicador Ahead/Behind

En el Panel de Branches verá:
- **↑2** - Tiene 2 Commits que no han sido pusheados
- **↓3** - El Remote tiene 3 Commits que usted no tiene
- **↑2↓3** - Ambos (necesita hacer Pull y Push)

## Gestionar Branches Remotos

### Checkout de Branch Remoto

1. Clic derecho en Branch remoto (ej. `origin/feature/new`)
2. **Checkout** o **Crear Branch Local**
3. Se crea y hace Checkout de un Branch local

### Eliminar Branch Remoto

1. Clic derecho en Branch remoto
2. **Eliminar Branch Remoto**
3. Confirmar

> **Atención:** ¡Esto elimina el Branch del servidor!

## Gestionar Remotes

### Añadir Remote

1. **Git → Gestionar Remotes...**
2. Haga clic en **Añadir**
3. Ingrese un nombre (ej. `upstream`)
4. Ingrese la URL
5. Haga clic en **OK**

### Eliminar Remote

1. **Git → Gestionar Remotes...**
2. Seleccione el Remote
3. Haga clic en **Eliminar**
4. Confirmar

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Shift+F` | Fetch |
| `Ctrl+Shift+L` | Pull |
| `Ctrl+Shift+P` | Push |

## Solución de problemas

### "Authentication failed"

- ¿Token expirado? Crear uno nuevo
- ¿Permisos correctos? El Token necesita scope `repo`
- ¿Clave SSH correcta? Probar `ssh -T git@github.com`

### "Push rejected"

- Ejecutar Pull primero
- Resolver conflictos
- Pushear de nuevo

### "Repository not found"

- ¿URL correcta?
- ¿Acceso al Repository?
- ¿Repo privado? Verificar autenticación

## Próximos pasos

- Entienda [Remotes](../concepts/remotes.md) conceptualmente
- Aprenda a gestionar [Branches](branches.md)
- Explore [Merging](../concepts/merging.md) para resolución de conflictos
