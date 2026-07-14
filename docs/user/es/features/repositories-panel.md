# Panel de Repositories

El **Panel de Repositories** proporciona acceso rápido a sus Repositories de Git abiertos recientemente. Se desliza desde el lado izquierdo de la ventana, permitiendo cambiar rápidamente entre proyectos.

## Abrir el panel

Active el Panel de Repositories usando:
- **Menú Ver** → **Repositories**
- Atajo de teclado: `Ctrl+Shift+R`
- Haga clic en la franja colapsada en el borde izquierdo

## Estados del panel

### Colapsado
Cuando está colapsado, el panel se muestra como una franja vertical delgada (28px) en el borde izquierdo. Haga clic en cualquier parte de esta franja para expandir.

### Expandido
Cuando está expandido, el panel muestra:
- **Encabezado** con título "Repositories" y contador (muestra "X/Y" cuando está filtrado)
- **Cuadro de filtro** para buscar Repositories por nombre
- **Desplegable de ordenación** para organizar Repositories
- **Lista** de Repositories abiertos recientemente
  - Repository actual marcado con icono 📌 y texto más grande en negrita
  - **Nombre** del Repository con **Branch actual** en azul (ej. "RepoName (main)")
  - **Ruta** completa (texto más pequeño debajo)

## Usar el panel

### Filtrar Repositories

Use el **cuadro de filtro** en la parte superior para encontrar rápidamente Repositories por nombre:
- Escriba cualquier parte del nombre del Repository
- La lista se actualiza instantáneamente mientras escribe
- El contador muestra "X/Y" (visibles/total de Repositories)
- Haga clic en el botón ⊗ para limpiar el filtro

**Importante**: El Repository actualmente abierto (marcado con 📌) siempre es visible, incluso si no coincide con el filtro.

### Ordenar Repositories

Use el desplegable **Ordenar por** para organizar sus Repositories:

| Modo de ordenación | Descripción |
|--------------------|-------------|
| **Usados recientemente** | Por defecto - muestra repos en orden de último uso |
| **Nombre (A-Z)** | Alfabético por nombre del Repository |
| **Nombre (Z-A)** | Alfabético inverso |
| **Ruta (A-Z)** | Alfabético por ruta completa |

**Importante**: El Repository actualmente abierto siempre permanece en la posición 1, independientemente del modo de ordenación. Su preferencia de ordenación se guarda y persiste entre sesiones.

### Abrir un Repository

- **Doble clic** en un Repository para abrirlo
- O selecciónelo y presione **Enter**

El Repository actual está resaltado en la lista.

### Menú contextual

Clic derecho en un Repository para opciones adicionales:

| Acción | Descripción |
|--------|-------------|
| **Abrir Repository** | Abrir el Repository seleccionado |
| **Abrir en administrador de archivos** | Abrir carpeta en el explorador de archivos del sistema |
| **Copiar ruta** | Copiar la ruta del Repository al portapapeles |
| **Quitar de la lista** | Quitar de la lista de recientes (no elimina el repo) |

### Navegación por teclado

| Tecla | Acción |
|-------|--------|
| `Arriba/Abajo` | Navegar entre Repositories |
| `Enter` | Abrir Repository seleccionado |
| `Delete` | Quitar de la lista |

## Repositories recientes

El panel recuerda sus últimos 20 Repositories abiertos por defecto (configurable hasta 200 en Preferencias). Esta lista se almacena en la configuración de su aplicación y persiste entre sesiones.

El panel muestra cada Repository con:
- Nombre del Repository y **Branch actual** (ej. "MyProject (main)")
- Ruta completa al Repository
- Los nombres de Branch se muestran en azul para fácil identificación

Los Repositories se añaden automáticamente cuando usted:
- Abre un Repository via Archivo → Abrir
- Clona un nuevo Repository
- Inicializa un nuevo Repository

### Visualización del Branch

El Branch actual de Git para cada Repository se muestra junto al nombre del Repository entre paréntesis:
- Ejemplo: `MyProject (main)` o `WebApp (feature/login)`
- Los nombres de Branch están coloreados en azul para visibilidad
- Si no se puede determinar un Branch (ej. Detached HEAD), solo se muestra el nombre del Repository

**Actualizaciones automáticas:**
- Cuando cambia de Branch **dentro de PyGitMerge** (via Vista de Branch), la visualización del Branch se actualiza **automáticamente**
- No se necesita actualización manual para operaciones de Branch dentro de la aplicación

**Actualización manual:**
- Si cambia de Branch **fuera de PyGitMerge** (ej. via línea de comandos), haga clic en el botón Actualizar o reabra el Repository para actualizar el Branch mostrado

### Corrección automática de ruta

Si accidentalmente abre un subdirectorio dentro de un Repository de Git, PyGitMerge detecta y usa automáticamente la raíz del Repository. La ruta correcta se almacena en la lista de recientes.

## Persistencia del panel

El panel recuerda su estado (expandido/colapsado) entre sesiones. Su preferencia se guarda automáticamente.

## Configurar máximo de Repositories

Puede configurar cuántos Repositories se recuerdan en el panel:

1. Abra **Editar → Preferencias** (o presione `Ctrl+,`)
2. Vaya a la pestaña **Apariencia**
3. Bajo **Panel de Repositories**, ajuste **Máx. Repositories recientes** (5-200)
4. Haga clic en **OK** para guardar

El valor por defecto es 20 Repositories. Para flujos de trabajo más grandes con muchos proyectos, aumente esto a 50, 100 o más. Los cambios surten efecto después de reabrir Repositories o hacer clic en el botón Actualizar.

## Atajo de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Shift+R` | Alternar panel de Repositories |

## Consejos

### Cambio rápido de proyectos
Mantenga el panel expandido mientras trabaja en múltiples proyectos relacionados para cambio instantáneo.

### Encontrar Repositories rápidamente
Con muchos Repositories, use el cuadro de filtro para encontrar instantáneamente lo que necesita. Escriba solo unas pocas letras del nombre del Repository.

### Organizar su flujo de trabajo
Use la ordenación para adaptarse a su flujo de trabajo:
- **Usados recientemente**: Por defecto, mejor para proyectos activos
- **Nombre (A-Z)**: Cuando sabe el nombre exacto
- **Ruta (A-Z)**: Cuando los Repositories están organizados por estructura de directorios

### Repository actual siempre visible
El icono 📌 marca su Repository actual y lo mantiene en la parte superior. Esto previene confusión al filtrar u ordenar.

### Limpiar entradas antiguas
Quite Repositories con los que ya no trabaja haciendo clic derecho → Quitar de la lista.

### Modo compacto
Colapse el panel cuando necesite más espacio en pantalla. La franja delgada permanece visible para acceso rápido.

## Próximos pasos

- Aprenda sobre [abrir Repositories](../getting-started.md)
- Explore otras [características](../index.md)
