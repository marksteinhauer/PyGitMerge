# Comparar directorios

La función **Comparar directorios** es una **CARACTERÍSTICA ESTRELLA** que le permite comparar árboles de directorios completos de una vez, viendo exactamente qué archivos son idénticos, modificados o únicos en cada lado. Esta poderosa herramienta es **única de PyGitMerge** - herramientas populares como VS Code y GitKraken no ofrecen esta capacidad.

## Por qué Comparar directorios es especial

La mayoría de clientes de Git pueden comparar archivos individuales, pero comparar directorios completos es raro. Con la Comparación de directorios de PyGitMerge, puede:
- **Ver cientos de archivos a la vez** en una vista de árbol
- **Identificar diferencias instantáneamente** con iconos de estado codificados por color
- **Filtrar por estado** para enfocarse en lo que importa (archivos modificados, archivos faltantes, etc.)
- **Copiar archivos entre directorios** con un solo clic
- **Ver diffs** con opciones de preprocesamiento (normalizar espacios/mayúsculas, eliminar comentarios)
- **Obtener estadísticas** mostrando exactamente cuántos archivos difieren

Esto es invaluable para:
- Comparar Branches antes de hacer Merge
- Verificar migraciones o refactorizaciones
- Sincronizar directorios de respaldo
- Encontrar qué cambió después de hacer Pull de actualizaciones
- Auditar estructuras de directorios

## Cuándo usar Comparar directorios

Use esta función cuando necesite:
- **Comparar dos Branches** para ver todos los archivos modificados
- **Verificar un respaldo** que coincida con su directorio actual
- **Revisar una migración** para asegurar que todos los archivos se transfirieron correctamente
- **Encontrar archivos faltantes** entre dos versiones
- **Sincronizar directorios** copiando archivos entre ellos
- **Auditar diferencias** entre directorios de desarrollo y producción
- **Entender el alcance** de cambios antes de hacer Merge

**Nota:** Esto compara estructuras de directorios en disco. Para comparaciones de historial de Git, vea [Historial](history.md).

## Abrir el diálogo de Comparar directorios

Hay dos formas de abrir Comparar directorios:

### Desde el menú Herramientas
1. Vaya a **Herramientas → Comparar directorios...** (o presione `Ctrl+Shift+Alt+D`)
2. Seleccione los directorios a comparar
3. Haga clic en **Escanear**

### Desde el menú contextual (Futuro)
*El acceso por menú contextual desde el árbol de archivos está planeado para una actualización futura.*

## El diálogo de Comparar directorios

### Selección de directorios

**Directorio izquierdo** y **Directorio derecho**:
- Haga clic en el icono de carpeta 📁 para buscar directorios
- O escriba/pegue rutas de directorios directamente
- Los directorios pueden estar en cualquier lugar de su sistema (no solo en el Repository)
- Los directorios del Repository pueden usar rutas relativas

**Botón Intercambiar** (⇄):
- Haga clic para intercambiar directorios izquierdo y derecho
- Útil si los seleccionó en el orden incorrecto

**Botón Escanear**:
- Haga clic para comenzar a comparar directorios
- Muestra progreso durante el escaneo
- Carga automáticamente los resultados en la vista de árbol al completar

### La vista de árbol

Después de escanear, la vista de árbol muestra todos los archivos con su estado de comparación:

#### Iconos de estado

| Icono | Estado | Significado |
|-------|--------|-------------|
| ✓ | **Idéntico** | Los archivos son exactamente iguales (hash de contenido coincide) |
| ≠ | **Modificado** | Los archivos existen en ambos directorios pero el contenido difiere |
| ← | **Solo izquierdo** | El archivo existe solo en el directorio izquierdo |
| → | **Solo derecho** | El archivo existe solo en el directorio derecho |

**Código de colores:**
- ✅ **Verde**: Archivos idénticos
- 🟡 **Amarillo**: Archivos modificados (contenido diferente)
- 🔵 **Azul**: Archivos únicos en un lado

#### Estructura del árbol

La vista de árbol muestra la estructura completa del directorio:
- Las **carpetas** son expandibles/colapsables
- Los **archivos** muestran su icono de estado
- Las **rutas** se muestran relativas a los directorios seleccionados
- El **orden** es alfabético dentro de cada carpeta

### Panel de filtros

Enfóquese en lo que importa filtrando la vista:

#### Mostrar archivos idénticos
Muestra archivos que son iguales en ambos directorios.

**Usar cuando:**
- Quiere verificar archivos coincidentes
- Verifica que archivos críticos están sincronizados
- Obtiene una imagen completa de todos los archivos

**Desactivar cuando:**
- Solo le importan las diferencias
- El directorio tiene miles de archivos idénticos (satura la vista)

#### Mostrar archivos modificados
Muestra archivos que existen en ambos directorios pero tienen contenido diferente.

**Usar cuando:**
- Busca archivos que cambiaron entre versiones
- Revisa qué necesita hacerse Merge
- Identifica archivos a actualizar

**Este es típicamente el filtro más importante.**

#### Mostrar solo izquierdo
Muestra archivos que existen solo en el directorio izquierdo.

**Usar cuando:**
- Busca archivos que fueron eliminados del directorio derecho
- Identifica archivos que necesitan añadirse al lado derecho
- Verifica archivos faltantes después de una migración

#### Mostrar solo derecho
Muestra archivos que existen solo en el directorio derecho.

**Usar cuando:**
- Busca nuevos archivos en el directorio derecho
- Identifica archivos que necesitan añadirse al lado izquierdo
- Ve qué se añadió desde la versión izquierda

### Pie de estadísticas

Las estadísticas en tiempo real se actualizan mientras escanea y filtra:

| Estadística | Significado |
|-------------|-------------|
| **Total de archivos** | Número total de archivos encontrados en ambos directorios |
| **Idénticos** | Archivos con contenido coincidente |
| **Modificados** | Archivos que difieren entre directorios |
| **Solo izquierdo** | Archivos únicos del directorio izquierdo |
| **Solo derecho** | Archivos únicos del directorio derecho |

Use las estadísticas para evaluar rápidamente el alcance de las diferencias.

### Acciones del menú contextual

Haga clic derecho en cualquier archivo para acceder a estas acciones:

#### Ver Diff
Abre una comparación lado a lado del contenido del archivo.

**Disponible para:** Archivos modificados (archivos que existen en ambos directorios)

**Características:**
- Resaltado de sintaxis completo
- Opciones de preprocesamiento (normalizar espacios/mayúsculas, eliminar comentarios)
- Resaltado de diff a nivel de palabra
- Controles de navegación (siguiente/anterior cambio)

Vea [Comparar archivos](file-compare.md) para detalles sobre la vista de diff.

#### Copiar a la derecha
Copia la versión izquierda del archivo al directorio derecho, sobrescribiendo si existe.

**Disponible para:** Archivos modificados y archivos Solo-Izquierdo

**Usar cuando:**
- Sincroniza el directorio derecho para que coincida con el izquierdo
- Restaura archivos del respaldo (izquierda) al directorio de trabajo (derecha)
- Actualiza producción (derecha) desde staging (izquierda)

**Advertencia:** Esto sobrescribe archivos sin confirmación. ¡Tenga cuidado!

#### Copiar a la izquierda
Copia la versión derecha del archivo al directorio izquierdo, sobrescribiendo si existe.

**Disponible para:** Archivos modificados y archivos Solo-Derecho

**Usar cuando:**
- Sincroniza el directorio izquierdo para que coincida con el derecho
- Respalda nuevos archivos del directorio de trabajo (derecha) al respaldo (izquierda)
- Trae cambios de producción (derecha) a staging (izquierda)

**Advertencia:** Esto sobrescribe archivos sin confirmación. ¡Tenga cuidado!

## Flujos de trabajo comunes

### Comparar dos Branches

**Escenario**: Está trabajando en un Branch de característica y quiere ver todos los archivos que difieren del Branch main.

1. Haga Checkout del Branch main en un directorio de trabajo separado (o use Git worktrees)
2. **Herramientas → Comparar directorios...** (`Ctrl+Shift+Alt+D`)
3. Directorio izquierdo: Ruta al directorio de trabajo del Branch main
4. Directorio derecho: Ruta al directorio de trabajo del Branch de característica
5. Haga clic en **Escanear**
6. Revise los archivos **Modificados** (estos son sus cambios)
7. Revise los archivos **Solo derecho** (estos son nuevos archivos que añadió)
8. Haga clic derecho en archivos modificados y **Ver Diff** para ver cambios específicos

**Resultado**: Resumen completo de todos los cambios en su Branch de característica.

### Verificar un respaldo

**Escenario**: Respaldó su directorio `src/` a `src_backup/` antes de hacer cambios. Ahora quiere verificar qué cambió.

1. **Herramientas → Comparar directorios...**
2. Directorio izquierdo: `src_backup/` (su respaldo)
3. Directorio derecho: `src/` (versión actual)
4. Haga clic en **Escanear**
5. Las estadísticas muestran los cambios totales
6. **Desactive** "Mostrar archivos idénticos" para enfocarse en diferencias
7. Revise archivos **Modificados** para ver sus cambios
8. Haga clic derecho en archivos y **Ver Diff** para revisar cambios
9. Si es necesario, **Copiar a la derecha** para restaurar archivos específicos del respaldo

**Resultado**: Comprensión clara de qué cambió, con restauración fácil.

### Sincronizar producción con staging

**Escenario**: Tiene un directorio staging con archivos de configuración actualizados, y quiere sincronizar archivos específicos a producción.

1. **Herramientas → Comparar directorios...**
2. Directorio izquierdo: `staging/config/`
3. Directorio derecho: `production/config/`
4. Haga clic en **Escanear**
5. Active **Mostrar modificados** y **Mostrar solo izquierdo**
6. Desactive **Mostrar idénticos** (no nos importan los archivos coincidentes)
7. Revise qué archivos difieren
8. Haga clic derecho en archivos específicos y **Ver Diff** para verificar que los cambios son correctos
9. Para archivos aprobados, **Copiar a la derecha** para actualizar producción
10. Las estadísticas confirman que todos los archivos están sincronizados

**Resultado**: Producción actualizada de forma segura con cambios verificados de staging.

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Shift+Alt+D` | Abrir diálogo de Comparar directorios |
| `Ctrl+R` | Re-escanear directorios (actualizar) |
| `Escape` | Cerrar diálogo |

Las acciones del menú contextual no tienen atajos pero se pueden acceder haciendo clic derecho en archivos.

## Consejos y mejores prácticas

### Desactive "Mostrar idénticos" para directorios grandes
Al comparar directorios con miles de archivos, desactivar "Mostrar archivos idénticos" reduce dramáticamente el desorden y acelera la vista.

### Use estadísticas para medir el alcance
Antes de profundizar en detalles, verifique el pie de estadísticas. Si ve 500 archivos modificados, sabe que tiene un conjunto grande de cambios para revisar.

### Filtre estratégicamente
Active solo los filtros que necesita. Por ejemplo:
- ¿Revisando cambios? Active solo **Mostrar modificados**.
- ¿Buscando archivos faltantes? Active **Mostrar solo izquierdo** o **Mostrar solo derecho**.
- ¿Auditoría completa? Active todos los filtros.

### Ver Diff antes de copiar
Siempre **Ver Diff** antes de usar **Copiar a izquierda/derecha**. ¡Asegúrese de que está copiando la versión correcta!

### Las acciones de copiar son inmediatas
**Copiar a izquierda** y **Copiar a derecha** se ejecutan inmediatamente sin confirmación. ¡No hay deshacer, así que tenga cuidado!

## Solución de problemas

### Error "Directorio no encontrado"

**Problema**: PyGitMerge no puede encontrar el directorio que seleccionó.

**Soluciones**:
- Verifique que la ruta del directorio es correcta
- Asegúrese de que el directorio no se ha movido o eliminado
- Para rutas relativas, asegúrese de que son relativas a la raíz del Repository
- Use rutas absolutas si compara directorios fuera del Repository

### El escaneo es muy lento

**Problema**: Escanear directorios toma muchos minutos.

**Explicación**: Directorios grandes con miles de archivos toman tiempo para hacer hash y comparar.

**Soluciones**:
- Asegúrese de que no está escaneando directorios con archivos enormes (videos, archivos comprimidos)
- Considere comparar subdirectorios en lugar de raíces de proyectos completas
- Verifique que su disco no se está quedando sin espacio (ralentiza I/O)
- Cierre otras aplicaciones que puedan estar accediendo a los directorios

### Demasiados archivos en la vista

**Problema**: Miles de archivos hacen la vista de árbol inutilizable.

**Soluciones**:
- Desactive **Mostrar idénticos** para ocultar archivos coincidentes
- Active solo filtros específicos (**Mostrar modificados** suele ser suficiente)
- Considere comparar subdirectorios más pequeños en su lugar

## Funciones relacionadas

- [Comparar archivos](file-compare.md) - Comparar archivos individuales con opciones de preprocesamiento
- [Merge de archivos](merge-files.md) - Hacer Merge de dos archivos
- [Vista de cambios](changes-view.md) - Ver qué cambió en su directorio de trabajo
- [Historial](history.md) - Explorar historial de archivos a través de Commits
