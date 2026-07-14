# Vista de Archivos

La **Vista de Archivos** le permite navegar y editar todos los archivos en su Repository. Proporciona un explorador de archivos completo con un editor integrado.

## Resumen

La Vista de Archivos tiene dos secciones principales:

1. **Árbol de archivos** (izquierda) - Vista jerárquica de todos los archivos del Repository
2. **Contenido del archivo** (derecha) - Ver y editar contenido de archivos

## Búsqueda de Archivos {#file-search}

La barra de búsqueda en la parte superior de la Vista de Archivos permite encontrar archivos rápidamente usando patrones glob.

### Uso de Patrones Glob

Escriba un patrón en el cuadro de búsqueda para filtrar el árbol de archivos:

| Patrón | Coincide con |
|--------|--------------|
| `*.py` | Todos los archivos Python |
| `*test*.py` | Archivos Python con "test" en el nombre |
| `config.*` | Archivos llamados "config" con cualquier extensión |
| `src/**/*.json` | Archivos JSON en src/ y todos los subdirectorios |
| `*.{js,ts}` | Archivos JavaScript y TypeScript |

### Modos de Búsqueda

Use el desplegable **Modo** para cambiar entre:

- **Nombre de archivo** (predeterminado) - Buscar por nombre de archivo usando patrones glob
- **Contenido** - Buscar texto dentro de archivos

### Búsqueda de Contenido

En modo **Contenido**, la búsqueda examina el interior de los archivos para el texto que escriba:

| Búsqueda | Encuentra |
|----------|-----------|
| `TODO` | Archivos que contienen "TODO" |
| `class Foo` | Archivos que contienen "class Foo" |
| `_BW_` | Archivos que contienen "_BW_" |

**Características:**
- **Indicador de progreso** - Muestra cuántos archivos se han buscado
- **Botón de cancelación** - Detener una búsqueda larga
- **Toggle Regex** - Búsqueda usando expresiones regulares (ej: `TODO|FIXME`)
- **Toggle mayúsculas/minúsculas** - Coincidencia exacta de mayúsculas/minúsculas (desactivado por defecto)
- **Detección de archivos binarios** - Ignora automáticamente imágenes, ejecutables, etc.
- **Límite de tamaño** - Los archivos de más de 1 MB se omiten por rendimiento
- **Historial de búsqueda** - Haga clic en ▼ para ver sus búsquedas recientes (últimas 10)
- **Vista previa de coincidencias** - Al seleccionar un archivo, las coincidencias se resaltan y aparece una barra de navegación
- **Navegación de coincidencias** - Use los botones ◀/▶ o F3/Shift+F3 para saltar entre coincidencias
- **Búsqueda avanzada** - Haga clic en ⚙ para búsqueda combinada de nombre + contenido con filtros

### Búsqueda Avanzada

Haga clic en el botón **⚙** junto al campo de búsqueda para abrir el diálogo de Búsqueda Avanzada. Características:

- **Búsqueda combinada** - Filtrar por nombre de archivo Y contenido simultáneamente
- **Patrones Include/Exclude** - ej., incluir `*.py` pero excluir `*test*`
- **Filtros de fecha** - Encontrar archivos modificados después/antes de una fecha específica
- **Límite de tamaño configurable** - Ajustar el tamaño máximo de archivo a buscar (1-100 MB)

### Consejos

- La búsqueda se actualiza mientras escribe (con una pequeña demora para rendimiento)
- Limpie el cuadro de búsqueda para mostrar todos los archivos nuevamente
- Combine con el filtro **Mostrar:** para resultados más precisos
- La coincidencia de patrones no distingue mayúsculas/minúsculas para nombres de archivos
- La búsqueda de contenido se ejecuta en segundo plano, por lo que la interfaz permanece receptiva

### Ejemplos

**Encontrar archivos de prueba:**
1. Escriba `*test*.py` en el cuadro de búsqueda
2. Solo se muestran archivos Python con "test" en el nombre

**Encontrar archivos de configuración:**
1. Escriba `*.{json,yaml,yml,toml}` en el cuadro de búsqueda
2. Se muestran todos los archivos de configuración

**Encontrar archivos en una carpeta específica (modo Nombre de archivo):**
1. Escriba `docs/**/*.md` en el cuadro de búsqueda
2. Solo se muestran archivos Markdown en la carpeta docs/

**Encontrar archivos que contienen TODO (modo Contenido):**
1. Cambie al modo **Contenido**
2. Escriba `TODO` en el cuadro de búsqueda
3. Se muestran los archivos que contienen "TODO" (con indicador de progreso)

---

## Árbol de archivos

### Navegación

El árbol de archivos muestra la estructura de carpetas de su Repository:
- Haga clic en una **carpeta** para expandirla/colapsarla
- Haga clic en un **archivo** para ver su contenido
- Doble clic en un archivo para abrirlo

### Indicadores de estado de archivos

Los archivos con cambios muestran marcadores de estado:

| Marcador | Significado |
|----------|-------------|
| **[M]** (naranja) | Modificado |
| **[M*]** (gris) | Modificado (solo timestamp) - Contenido idéntico a HEAD |
| **[A]** (verde) | Añadido |
| **[D]** (rojo) | Eliminado |
| **[U]** (azul) | Sin seguimiento |
| **[R]** (púrpura) | Renombrado |

### Opciones de filtro

Use el desplegable **Mostrar:** para filtrar qué archivos se muestran:

| Filtro | Descripción |
|--------|-------------|
| **Todos los archivos** | Mostrar todos los archivos en el Repository |
| **Solo modificados** | Mostrar solo archivos modificados, añadidos, eliminados o sin seguimiento |
| **Modificados (ocultar solo timestamp)** | Mostrar archivos modificados, excluyendo aquellos con solo cambios de timestamp |
| **Solo conflictos** | Mostrar solo archivos con conflictos de Merge |

El filtro de solo timestamp es útil cuando trabaja con herramientas de sincronización de archivos (OneDrive, Dropbox) que cambian timestamps sin modificar el contenido.

### Menú contextual

Clic derecho en archivos o carpetas para opciones adicionales:

**En un archivo modificado (con estado [M], [A], [D], [R]):**
- **Ver comparación de archivo...** - Abrir diálogo de comparación lado a lado
- **Comparar con HEAD** - Ver cambios desde el último Commit
- **Comparar con Branch/Commit...** - Comparar con cualquier versión
- **Crear archivo en esta carpeta...** - Añadir un nuevo archivo

**En un archivo sin modificar:**
- **Comparar con HEAD** - Comparar con el último Commit
- **Comparar con Branch/Commit...** - Comparar con cualquier versión
- **Crear archivo en esta carpeta...** - Añadir un nuevo archivo

**En una carpeta:**
- **Crear archivo...** - Crear un nuevo archivo en esta carpeta

**En espacio vacío:**
- **Crear archivo...** - Crear un nuevo archivo en la raíz del Repository

## Diálogo de comparación de archivos

Para archivos modificados, seleccione **Ver comparación de archivo...** para abrir un diálogo de comparación dedicado mostrando HEAD vs sus cambios en el directorio de trabajo.

### Para archivos modificados
Muestra una **comparación lado a lado**:

| Panel izquierdo | Panel derecho |
|-----------------|---------------|
| **HEAD** - Última versión committed | **Directorio de trabajo** - Archivo actual |

**Características:**
- **Desplazamiento sincronizado** - Ambos paneles se desplazan juntos
- **Resaltado de diff** - Cambios de línea codificados por color (verde=añadido, rojo=eliminado, amarillo=modificado)
- **Resaltado de sintaxis** - Basado en el tipo de archivo
- **Soporte de temas** - Se adapta a temas Light y Dark del sistema

### Para archivos añadidos/eliminados
Muestra un solo panel con el contenido del archivo.

## Editor de archivos

Cuando selecciona un archivo, su contenido se muestra en el editor de la derecha.

### Barra de herramientas del editor

La barra de herramientas proporciona acceso rápido a acciones comunes:

| Botón | Atajo | Descripción |
|-------|-------|-------------|
| **Deshacer** | `Ctrl+Z` | Deshacer la última edición |
| **Rehacer** | `Ctrl+Y` | Rehacer una edición deshecha |
| **Guardar** | `Ctrl+S` | Guardar cambios en el archivo |
| **Descartar** | - | Descartar todos los cambios no guardados |

### Resaltado de sintaxis

El editor aplica automáticamente resaltado de sintaxis para tipos de archivo comunes:

- Python (`.py`)
- JavaScript/TypeScript (`.js`, `.ts`, `.jsx`, `.tsx`)
- HTML/CSS (`.html`, `.css`, `.scss`)
- JSON/YAML (`.json`, `.yml`, `.yaml`)
- Markdown (`.md`)
- Scripts de shell (`.sh`, `.bash`)
- SQL (`.sql`)
- C/C++ (`.c`, `.cpp`, `.h`)
- Java (`.java`)

### Edición de archivos

1. **Seleccione un archivo** en el árbol para verlo
2. **Haga cambios** directamente en el editor
3. **Guarde** con `Ctrl+S` o haga clic en el botón Guardar

Cuando tiene cambios no guardados:
- El título de la pestaña muestra un asterisco: **Contenido ***
- Los botones Guardar y Descartar se activan

### Descartar cambios

Si quiere deshacer todas sus ediciones y restaurar el archivo original:

1. Haga clic en **Descartar** en la barra de herramientas
2. Confirme cuando se le solicite
3. El archivo se recarga desde el disco

> **Nota:** Descartar revierte a la última versión *guardada* en disco, no al último Commit de Git.

## Crear nuevos archivos

Puede crear nuevos archivos directamente desde la Vista de Archivos:

1. **Clic derecho** en el árbol de archivos
2. Seleccione **Crear archivo...** (o **Crear archivo en esta carpeta...**)
3. Ingrese el nombre del archivo
4. El archivo se crea y se abre en el editor

El nuevo archivo aparecerá como "Sin seguimiento" hasta que haga stage y Commit.

## Pestañas

El área de contenido tiene dos pestañas:

### Contenido
Muestra el contenido actual del archivo con la barra de herramientas del editor.

### Diff
Muestra los cambios comparados con la última versión committed (solo disponible para archivos modificados).

## Detección de conflictos

Si un archivo contiene marcadores de conflicto de Git (`<<<<<<<`, `=======`, `>>>>>>>`), aparece un banner de advertencia:

> **¡Este archivo contiene marcadores de conflicto sin resolver!**

Haga clic en **Resolver conflicto...** para abrir el Merge Editor y resolver los conflictos correctamente.

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+F` | Enfocar campo de búsqueda |
| `Escape` | Limpiar búsqueda / desenfocar |
| `Ctrl+S` | Guardar archivo actual |
| `Ctrl+Z` | Deshacer |
| `Ctrl+Y` | Rehacer |

## Consejos

### Use para ediciones rápidas
El editor integrado es perfecto para correcciones rápidas. Para cambios más grandes, use su editor externo preferido.

### Observe los cambios no guardados
El asterisco (*) en el título de la pestaña le recuerda guardar antes de cambiar de archivo.

### Cree archivos de configuración
Use "Crear archivo" para añadir rápidamente `.gitignore`, `README.md`, u otros archivos de configuración.

## Próximos pasos

- Aprenda sobre la [vista de cambios](changes-view.md) para hacer stage de archivos
- Explore los [atajos de teclado](../keyboard-shortcuts.md)
