# Vista de Cambios

La **Vista de Cambios** es su centro de comando para hacer stage y commit de cambios. Muestra exactamente qué ha cambiado en su Repository y permite preparar Commits.

## Resumen

La Vista de Cambios tiene tres secciones principales:

1. **Cambios sin stage** - Archivos modificados aún no seleccionados para Commit
2. **Cambios con stage** - Archivos listos para ser incluidos en el Commit
3. **Mensaje de Commit** - Donde describe sus cambios

## Entender el estado de archivos

### Iconos de estado

| Icono | Significado |
|-------|-------------|
| **M** (amarillo) | Modified - Archivo fue cambiado |
| **M*** (gris) | Modified (solo timestamp) - Solo timestamp cambió, contenido idéntico a HEAD |
| **M~** (púrpura) | Modified (solo saltos de línea) - Solo saltos de línea cambiaron (conversión CRLF↔LF completa) |
| **A** (verde) | Added - Nuevo archivo siendo rastreado |
| **D** (rojo) | Deleted - Archivo fue eliminado |
| **R** (azul) | Renamed - Archivo fue renombrado |
| **?** (gris) | Untracked - Nuevo archivo, aún no añadido a Git |

### Ver cambios

Haga clic en cualquier archivo para ver el **diff** - una comparación que muestra:
- Líneas eliminadas (resaltadas en rojo)
- Líneas añadidas (resaltadas en verde)
- Líneas de contexto sin cambios

### Cambios de solo timestamp

A veces los archivos aparecen como modificados en Git aunque solo cambió su timestamp (contenido idéntico a HEAD). Esto ocurre comúnmente con:
- Herramientas de sincronización de archivos (OneDrive, Dropbox, Google Drive)
- Herramientas de build que tocan archivos
- Operaciones Git como checkout o merge

PyGitMerge detecta automáticamente estos archivos y los marca con **M*** en gris.

### Cambios de solo saltos de línea

Los archivos también pueden aparecer como modificados cuando solo cambiaron los saltos de línea (conversión CRLF↔LF). Esto ocurre comúnmente cuando:
- Trabaja entre Windows y Linux/macOS
- Configura la opción `core.autocrlf` de Git
- Usa editores con diferentes configuraciones de saltos de línea

PyGitMerge detecta conversiones de saltos de línea **completas** (donde todas las líneas usan consistentemente CRLF o LF) y las marca con **M~** en púrpura. Los cambios de saltos de línea parciales o inconsistentes se muestran como modificaciones normales.

**Filtrar archivos de solo saltos de línea:**
- Haga clic en **Ignorar Saltos de Línea** para ocultarlos de la lista
- En la pestaña Archivos, use la opción de filtro **Modificados (ign. Saltos Línea)**
- Combine con el filtro de timestamp: **Modificados (ign. Timestamps + Saltos)**

> **Nota:** Solo los archivos con saltos de línea consistentes (todos CRLF o todos LF en ambas versiones) se marcan como solo-saltos-de-línea. Los saltos de línea mixtos se tratan como modificaciones normales.

## Hacer stage de archivos

El stage le indica a Git qué cambios deben ir en el próximo Commit.

### Hacer stage de archivos individuales
- Marque la casilla junto a un archivo, o
- Clic derecho → **Hacer stage de archivo**

### Hacer stage de todos los archivos
- Haga clic en **Stage All**, o
- Use `Ctrl+A` cuando el foco esté en Cambios sin stage

### Hacer stage de parte de un archivo
Para control granular:
1. Haga clic en el archivo para ver su diff
2. Seleccione líneas o hunks específicos
3. Clic derecho → **Hacer stage de selección**

## Quitar stage de archivos

¿Cambió de opinión? Mueva archivos de vuelta a sin stage:
- Desmarque la casilla junto a un archivo con stage
- Clic derecho → **Quitar stage de archivo**
- Haga clic en **Quitar stage de todos** para quitar todo del stage

## Acciones del menú contextual

Clic derecho en un archivo para más opciones:

| Acción | Descripción |
|--------|-------------|
| **Ver comparación de archivo...** | Abrir diálogo de comparación lado a lado |
| **Stage/Unstage** | Mover archivo entre secciones |
| **Comparar con HEAD** | Mostrar diff vs último Commit |
| **Comparar con Staged** | Mostrar diff vs versión con stage |
| **Ver contenido del archivo** | Ver el archivo completo (no diff) |
| **Abrir en editor** | Abrir archivo en su editor predeterminado |
| **Descartar cambios** | Revertir a última versión committed |
| **Ignorar archivo** | Añadir a .gitignore (solo archivos untracked) |

## Escribir mensajes de Commit

Los buenos mensajes de Commit hacen útil su historial.

### Estructura

```
Resumen corto (50 caracteres o menos)

Descripción más larga si es necesario. Explique qué y por qué,
no cómo (el código muestra cómo). Ajuste a 72 caracteres.
```

### Consejos

- Use tiempo presente: "Add feature" no "Added feature"
- Sea específico: "Fix Login button crash on iOS" no "Fix bug"
- Explique por qué si no es obvio de los cambios

## Hacer un Commit

1. **Hacer stage de archivos** - Marque las casillas
2. **Escribir mensaje** - En el campo de mensaje de Commit
3. **Hacer clic en Commit** - O presione `Ctrl+Enter`

¡Sus cambios ahora están guardados en el historial de Git!

## Descartar cambios

> **Advertencia:** ¡Descartar cambios no puede deshacerse!

Para desechar cambios y restaurar la última versión committed:

1. Clic derecho en el archivo
2. Seleccione **Descartar cambios**
3. Confirme la acción

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Enter` | Commit de cambios con stage |
| `Ctrl+A` | Stage de todos los archivos |
| `F5` | Actualizar vista |

## Próximos pasos

- Aprenda más sobre [Commits](../concepts/commits.md)
- Explore [Atajos de teclado](../keyboard-shortcuts.md)
- Use [Stash](stash.md) para guardar trabajo temporalmente
