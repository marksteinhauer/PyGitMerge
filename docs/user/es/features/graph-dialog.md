# Diálogo de Git Graph

El **Diálogo de Git Graph** proporciona una visualización interactiva y completa del historial de Commits de su Repository. Ofrece filtrado avanzado, capacidades de exportación e inspección detallada de Commits más allá de lo que proporciona la Vista de historial estándar.

## Abrir el diálogo de Graph

1. Cambie a la pestaña **Historial** en la ventana principal
2. Haga clic en el botón **Mostrar Graph** en la barra de herramientas

Se abre una nueva ventana de diálogo con una visualización interactiva del graph.

## Resumen

El Diálogo de Graph presenta su historial de Git como un canvas interactivo donde:

- Los **nodos de Commit** muestran cada Commit con su mensaje y metadatos
- Las **líneas de Graph** conectan Commits con sus padres, visualizando la estructura de Branches
- Los **iconos de GitFlow** identifican tipos de Branch de un vistazo (main, develop, feature, hotfix, release, bugfix)
- Los **colores** distinguen diferentes Branches y patrones de Merge
- Los **grupos de historia** organizan Commits relacionados de Branches de características

## Navegación interactiva

### Desplazar y hacer zoom

Navegue por historiales de Commits grandes fácilmente:

| Acción | Método |
|--------|--------|
| **Desplazar** | Clic de botón central y arrastrar o clic y arrastrar el canvas |
| **Acercar** | `Ctrl` + Rueda del ratón arriba |
| **Alejar** | `Ctrl` + Rueda del ratón abajo |
| **Restablecer vista** | Haga clic en el botón "Restablecer Zoom" en la barra de herramientas |

### Modos de vista

Cambie entre diferentes modos de visualización:

- **Vista estándar** - Graph de Git tradicional con todos los Commits
- **Vista de historia** - Agrupa Commits por Branches de características para mejor organización

Use el toggle de modo de vista en la barra de herramientas para cambiar.

## Información de Commit

### Ver detalles del Commit

**Doble clic** en cualquier Commit para abrir el **Diálogo de detalles del Commit** mostrando:

- Mensaje de Commit completo
- Nombre y email del autor
- Fecha y hora del Commit
- Hash SHA completo y abreviado
- Commit(s) padre
- Lista de archivos modificados con estado (Añadido, Modificado, Eliminado, Renombrado)

Desde el Diálogo de detalles del Commit, puede:
- **Ver archivo** - Ver contenido del archivo en este Commit
- **Comparar archivo** - Ver diff lado a lado para archivos modificados

### Acciones del menú contextual

**Clic derecho** en cualquier Commit para acceder a estas operaciones de Git:

| Acción | Descripción | Estado |
|--------|-------------|--------|
| **Ver detalles** | Abrir Diálogo de detalles del Commit | ✅ Disponible |
| **Crear Branch** | Crear un nuevo Branch comenzando desde este Commit | ✅ Disponible |
| **Crear Tag** | Etiquetar este Commit con una etiqueta de versión | ✅ Disponible |
| **Cherry-Pick** | Aplicar los cambios de este Commit a su Branch actual | ✅ Disponible |
| **Revert** | Crear un nuevo Commit que deshace estos cambios | ✅ Disponible |
| **Checkout** | Cambiar su directorio de trabajo a este Commit (Detached HEAD) | ✅ Disponible |
| **Copiar SHA** | Copiar el hash del Commit al portapapeles | ✅ Disponible |
| **Reset hasta aquí** | Mover el Branch actual a este Commit (soft/mixed/hard) | 🔮 Planeado |
| **Push hasta...** | Hacer Push de este Commit y todos los anteriores al Remote | 🔮 Planeado |

## Visualización de Branches GitFlow

El graph detecta y etiqueta automáticamente Branches GitFlow con iconos:

| Icono | Tipo de Branch | Patrones |
|-------|----------------|----------|
| ⭐ | **Main** | `main`, `master` |
| 🔧 | **Develop** | `develop`, `dev` |
| ✨ | **Feature** | `feature/*` |
| 🔥 | **Hotfix** | `hotfix/*` |
| 🚀 | **Release** | `release/*` |
| 🐛 | **Bugfix** | `bugfix/*`, `fix/*` |

Estos iconos aparecen junto a los nombres de Branch y le ayudan a entender rápidamente la estructura de flujo de trabajo de su Repository.

### Indicadores de Branch remoto

Los Branches que existen en Repositories remotos muestran indicadores adicionales para ayudarle a rastrear el estado de sincronización.

## Filtrar el Graph

La barra de herramientas de filtros en la parte superior proporciona formas poderosas de enfocarse en Commits específicos.

### Filtro de búsqueda

Busque en mensajes de Commit y autores:

1. Escriba en el **cuadro de búsqueda** en la parte superior
2. Los resultados se actualizan mientras escribe (filtrado en vivo)
3. Las coincidencias se resaltan en los campos de mensaje de Commit y autor

**Atajos de teclado:**
- `/` - Enfocar entrada de búsqueda
- `Ctrl+F` - Enfocar entrada de búsqueda (atajo estándar de Buscar)

### Filtro de tipo de Branch

Mostrar solo Commits de tipos de Branch específicos:

1. Haga clic en el desplegable **Tipo de Branch**
2. Seleccione un tipo: Todos, Main, Develop, Feature, Hotfix, Release, Bugfix, Otros
3. Solo se muestran Commits de Branches coincidentes

Esto es especialmente útil para:
- Revisar solo trabajo de características
- Rastrear hotfixes
- Entender la progresión del Branch main

### Solo Merges

Mostrar solo Commits de Merge:

1. Marque la casilla **"Mostrar solo merges"**
2. El graph muestra solo Commits con múltiples padres

Use esto para:
- Ver cuándo se integraron Branches
- Entender patrones de Merge
- Rastrear hitos de completado de características

### Filtro de rango de fechas

Filtrar Commits por fecha:

1. Haga clic en el campo **Fecha desde** y seleccione una fecha de inicio (o deje como "Cualquiera")
2. Haga clic en el campo **Fecha hasta** y seleccione una fecha de fin (o deje como "Cualquiera")
3. Solo se muestran Commits dentro del rango

Perfecto para:
- Revisar un sprint o período de release específico
- Analizar cambios recientes
- Auditorías históricas

### Limpiar todos los filtros

Haga clic en el botón **Limpiar filtros** para restablecer todos los filtros a sus valores predeterminados y mostrar todos los Commits de nuevo.

### Comportamiento de filtros

- Todos los filtros funcionan juntos (lógica AND)
- Los Commits filtrados se **compactan** - no aparecen grandes huecos en el graph
- La altura del canvas se ajusta automáticamente cuando cambian los filtros
- Los filtros persisten hasta que los limpia o cierra el diálogo

## Exportar el Graph

El menú Exportar (junto a la barra de herramientas de filtros) proporciona varias formas de compartir la visualización del graph.

### Exportar como PNG

Guardar todo el graph como un archivo de imagen PNG:

1. Haga clic en **Exportar** → **Exportar como PNG...**
2. Elija una ubicación y nombre de archivo
3. Se guarda el canvas completo (no solo la porción visible)

**Atajo de teclado:** `Ctrl+E`

El PNG exportado incluye:
- Todos los Commits visibles (respeta los filtros actuales)
- Líneas de graph completas y estructura de Branches
- Mensajes de Commit y metadatos
- Iconos de GitFlow
- Nivel de zoom actual

### Copiar al portapapeles

Copiar la imagen del graph directamente a su portapapeles:

1. Haga clic en **Exportar** → **Copiar al portapapeles**
2. El graph se copia como imagen
3. Pegue en cualquier aplicación (Slack, email, documentos, editores de imagen)

**Atajo de teclado:** `Ctrl+Shift+C`

Perfecto para:
- Compartir rápido en chats de equipo
- Incluir en documentación
- Añadir a presentaciones

## Rendimiento

El Diálogo de Graph está optimizado para Repositories grandes:

- **Renderizado virtualizado** - Solo se dibujan los Commits visibles
- **Desplazamiento suave** - Mejora de rendimiento 40-50x sobre versiones anteriores
- **Filtrado eficiente** - Actualizaciones instantáneas cuando cambian los filtros
- **Dimensionamiento inteligente del canvas** - Eficiente en memoria incluso con miles de Commits

Probado con Repositories que contienen 1000+ Commits con excelente rendimiento.

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `/` | Enfocar entrada de búsqueda |
| `Ctrl+F` | Enfocar entrada de búsqueda (alternativa) |
| `Ctrl+E` | Exportar graph como PNG |
| `Ctrl+Shift+C` | Copiar graph al portapapeles |
| `Ctrl` + Rueda del ratón | Acercar/alejar |
| `Escape` | Cerrar diálogo |

**Nota:** Presionar `Enter` en el cuadro de búsqueda **no** cierra el diálogo (por diseño).

## Soporte de temas

El Diálogo de Graph respeta su configuración de tema de PyGitMerge:

- **Tema Light** - Interfaz limpia y brillante
- **Tema Dark** - Fácil para los ojos en trabajo nocturno
- **Tema Midnight** - Tonos azul oscuro profundo
- **Tema Warm Light** - Colores cálidos y suaves

La barra de herramientas de filtros, colores del graph y todos los elementos de UI se adaptan automáticamente.

## Consejos y mejores prácticas

### Entender historiales complejos

- Use **Vista de historia** para agrupar trabajo de características relacionado
- Active **"Mostrar solo merges"** para ver puntos de integración
- Filtre por **rango de fechas** para enfocarse en un período específico
- Busque por **nombres de autor** para rastrear contribuciones individuales

### Trabajar con Repositories grandes

- Use filtros para reducir la complejidad visual
- Exporte vistas filtradas para documentación
- Aleje para ver la estructura general, acerque para detalles
- Use filtros de tipo de Branch para aislar flujos de trabajo específicos

### Flujos de trabajo colaborativos

- Exporte graphs para documentar estrategias de Merge
- Copie al portapapeles para discusiones rápidas de equipo
- Use el menú contextual para crear Branches desde Commits específicos
- Haga cherry-pick de Commits entre Branches visualmente

### Documentación y reportes

1. Aplique filtros para mostrar Commits relevantes
2. Ajuste el zoom para que quepa la porción importante
3. Exporte como PNG o copie al portapapeles
4. Incluya en reportes, wikis o presentaciones

## Flujos de trabajo comunes

### Revisar trabajo de características reciente

1. Abra Diálogo de Graph
2. Configure **Tipo de Branch** a "Feature"
3. Configure **Fecha desde** a la fecha de inicio del sprint
4. Revise todos los Commits de características en aislamiento

### Documentar un release

1. Filtre al período de tiempo del release
2. Active **"Mostrar solo merges"** para ver características integradas
3. Exporte como PNG
4. Incluya en las notas del release

### Investigar un bug

1. Busque palabras clave del reporte del bug
2. Identifique el Commit que introdujo el problema
3. Clic derecho → **Cherry-Pick** para aplicar fix a otros Branches
4. O **Revert** para deshacer el Commit problemático

## Integración con Vista de historial

El Diálogo de Graph complementa la Vista de historial estándar:

- **Vista de historial** - Navegación rápida, graph en línea, integrada con ventana principal
- **Diálogo de Graph** - Completo, exportable, filtrado avanzado, ventana dedicada

Use lo que mejor se adapte a su tarea actual:
- Verificaciones rápidas → Vista de historial
- Análisis profundo → Diálogo de Graph
- Compartir/Documentación → Diálogo de Graph con Exportar

## Próximos pasos

- Explore [Vista de historial](history.md) para navegación de Commits en línea
- Aprenda sobre [Branches](../concepts/branches.md) y flujos de trabajo de Git
- Use [Editor de Merge](merge-editor.md) cuando surjan conflictos
- Lea sobre [GitFlow](../best-practices/workflows/gitflow.md) para entender patrones de Branches

---

El Diálogo de Graph convierte su historial de Git en una poderosa herramienta visual para entender, documentar y gestionar la evolución de su Repository.
