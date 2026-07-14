# Merge Editor

El **Merge Editor** es la herramienta visual de PyGitMerge para resolver conflictos de Merge. Proporciona una vista clara de los cambios en conflicto y hace la resolución intuitiva.

## Abrir el Merge Editor

El Merge Editor se abre automáticamente cuando:
- Un Merge produce conflictos
- Hace clic derecho en un archivo con conflicto y selecciona **Resolver conflicto**

## El diseño de tres paneles

### Panel izquierdo: Current (Ours)
La versión de su Branch actual. Esto es lo que tenía antes del Merge.

### Panel central: Result
El resultado mergeado que está construyendo. Esto es lo que se guardará cuando termine.

### Panel derecho: Incoming (Theirs)
La versión del otro Branch. Esto es lo que está intentando hacer Merge.

## El diseño de cuatro paneles (Vista Base)

Haga clic en **Mostrar Base** en la barra de herramientas para añadir un cuarto panel mostrando el ancestro común - la versión desde la que comenzaron ambos Branches. Esto ayuda a entender qué cambió cada Branch.

## Navegar cambios

El Merge Editor proporciona navegación a través de todas las diferencias, no solo conflictos.

### Indicadores visuales
Los cambios se resaltan con fondos coloreados:
- **Amarillo** - Líneas modificadas (cambiadas en un Branch)
- **Verde** - Líneas añadidas (contenido nuevo)
- **Rojo** - Líneas eliminadas (contenido removido)
- **Marcadores de conflicto** - Secciones donde ambos Branches cambiaron las mismas líneas

### Controles de navegación

| Control | Acción |
|---------|--------|
| Botón **< Prev** | Saltar al cambio anterior |
| Botón **Next >** | Saltar al cambio siguiente |
| `Ctrl+[` | Cambio anterior |
| `Ctrl+]` | Cambio siguiente |
| `F7` | Cambio anterior (alternativa) |
| `F8` | Cambio siguiente (alternativa) |
| `Tab` | Enfocar panel siguiente |
| `Shift+Tab` | Enfocar panel anterior |

## Resolver cambios

Para cada cambio o conflicto, tiene varias opciones:

### Accept Left (Alt+Left o Alt+1)
Usar la versión incoming (panel izquierdo) para este cambio.

### Accept Right (Alt+Right o Alt+2)
Usar la versión current (panel derecho) para este cambio.

### Accept Both (Alt+B)
Incluir ambas versiones, una después de la otra.

### Edición manual
Escriba directamente en el panel Result para crear una resolución personalizada.

### Opciones de aplicar todo
Use el desplegable **Aplicar todo ▼** para operaciones masivas:
- **Usar todo de la izquierda (Incoming)** - Reemplazar todo el resultado con versión incoming
- **Usar todo de la derecha (Current)** - Reemplazar todo el resultado con versión current
- **Usar izquierda para todos los conflictos** - Resolver todos los conflictos usando incoming
- **Usar derecha para todos los conflictos** - Resolver todos los conflictos usando current

## El panel Result

El panel central muestra su resultado mergeado. Puede:

- **Escribir directamente** - Hacer los cambios que necesite
- **Usar botones de resolución** - Aplicar cambios de izquierda o derecha
- **Copiar/pegar** - Traer código de cualquier panel

El resultado es lo que se guardará en el archivo.

## Modo multi-archivo

Cuando múltiples archivos tienen conflictos, el Merge Editor puede manejarlos todos:

### Barra lateral de archivos
Una barra lateral a la izquierda muestra todos los archivos con conflictos:
- ○ Archivos sin resolver
- ✓ Archivos resueltos

### Navegar archivos
- Haga clic en un archivo en la barra lateral para trabajar en él
- Use `Ctrl+PageUp/PageDown` para archivo anterior/siguiente
- El indicador de progreso muestra "3 de 7 resueltos"

### Completar el Merge
Cuando todos los archivos estén resueltos, haga clic en **Completar Merge** para terminar.

## Selección de algoritmo de diff

El Merge Editor soporta tres algoritmos de diff:

| Algoritmo | Mejor para | Descripción |
|-----------|------------|-------------|
| **Myers** (Predeterminado) | La mayoría de archivos | Rápido, distancia de edición óptima. Predeterminado de Git. |
| **Patience** | Código con bloques movidos | Mejor detectando secciones de código movidas. |
| **Histogram** | Archivos con patrones repetidos | Bueno para archivos con muchas líneas similares. |

## Word-Level Diff

Active **Word Diff** en la barra de herramientas para ver cambios a nivel de carácter dentro de líneas modificadas:
- Sin Word Diff: Líneas completas resaltadas
- Con Word Diff: Palabras/caracteres individuales cambiados resaltados

## Atajos de teclado

### Navegación
| Atajo | Acción |
|-------|--------|
| `Ctrl+[` | Cambio anterior |
| `Ctrl+]` | Cambio siguiente |
| `F7` | Cambio anterior (alternativa) |
| `F8` | Cambio siguiente (alternativa) |
| `Tab` | Enfocar panel siguiente |
| `Shift+Tab` | Enfocar panel anterior |

### Resolución
| Atajo | Acción |
|-------|--------|
| `Alt+Left` o `Alt+1` | Aceptar izquierda (incoming) para cambio actual |
| `Alt+Right` o `Alt+2` | Aceptar derecha (current) para cambio actual |
| `Alt+B` | Aceptar ambas versiones |
| `Ctrl+Z` | Deshacer última acción |
| `Ctrl+Y` | Rehacer última acción deshecha |

### General
| Atajo | Acción |
|-------|--------|
| `Ctrl+S` | Guardar resolución |
| `Ctrl+F` | Abrir barra de búsqueda |
| `Escape` | Cerrar barra de búsqueda o editor |

## Consejos para resolución efectiva

### Entender el contexto
Mire el código circundante, no solo las líneas en conflicto. Entender el panorama general ayuda a tomar la decisión correcta.

### Revisar la versión Base
Active la vista de 4 paneles para ver cómo era el original. Esto revela qué cambió realmente cada Branch.

### Probar después de resolver
El código mergeado puede ser sintácticamente correcto pero lógicamente incorrecto. Ejecute sus pruebas después de completar el Merge.

## Próximos pasos

- Aprenda sobre [Conflictos](../concepts/conflicts.md) y por qué ocurren
- Explore [Branches](../concepts/branches.md) para prevenir conflictos
- Use [Stash](stash.md) para guardar trabajo antes de Merges riesgosos
