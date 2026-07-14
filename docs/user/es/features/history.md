# Vista de Historial

La **Vista de Historial** muestra el historial completo de Commits de su Repository. Explore cambios pasados, entienda quién hizo qué y navegue a través de la evolución de su proyecto.

## Abrir la Vista de Historial

Haga clic en la pestaña **Historial** en el panel principal para ver el historial de Commits.

## Entender el historial

### Lista de Commits

Cada fila representa un Commit mostrando:

| Columna | Descripción |
|---------|-------------|
| **Graph** | Representación visual del historial de Branches |
| **Mensaje** | Resumen del Commit (primera línea) |
| **Autor** | Quién hizo el Commit |
| **Fecha** | Cuándo se hizo el Commit |
| **Hash** | Identificador único del Commit (abreviado) |

### El Graph de Commits

El graph a la izquierda visualiza cómo se relacionan los Commits:
- **Líneas** conectan Commits padre e hijo
- **Puntos de bifurcación** muestran dónde divergieron los Branches
- **Puntos de Merge** muestran dónde se reunieron los Branches
- **Diferentes colores** representan diferentes Branches

## Ver detalles del Commit

Haga clic en cualquier Commit para ver sus detalles:

### Información del Commit
- Mensaje completo del Commit
- Nombre y email del autor
- Fecha y hora exacta
- Hash completo del Commit
- Commit(s) padre

### Archivos cambiados
Lista de archivos modificados en este Commit:
- Verde (A) - Archivos añadidos
- Rojo (D) - Archivos eliminados
- Naranja (M) - Archivos modificados
- Púrpura (R) - Archivos renombrados

Doble clic en un archivo o clic derecho → **Ver archivo** para abrir el diálogo del Visor de archivos.

## Filtrar historial

### Por Branch
Seleccione qué historial de Branch mostrar:
- Solo Branch actual
- Todos los Branches
- Branch específico

### Por autor
Filtre para mostrar Commits de un autor específico.

### Por rango de fechas
Muestre Commits de un período de tiempo específico.

### Por búsqueda
Busque mensajes de Commit por palabras clave.

## Acciones comunes

### Copiar hash del Commit
Clic derecho en un Commit → **Copiar hash**

Útil cuando necesita referenciar un Commit específico.

### Comparar Commits

Compare los cambios entre dos Commits cualesquiera:

1. **Seleccione el primer Commit** haciendo clic
2. **Ctrl+Clic en el segundo Commit** para añadirlo a la selección
3. **Clic derecho** → **Comparar**

## Cherry-Pick

Aplique los cambios de un Commit específico a su Branch actual:

1. Encuentre el Commit que desea
2. Clic derecho → **Cherry-Pick**
3. Los cambios se aplican a su Branch

Use esto cuando necesite un fix específico de otro Branch sin hacer Merge de todo.

## Revert

Deshaga un Commit creando un nuevo Commit que invierte sus cambios:

1. Encuentre el Commit a deshacer
2. Clic derecho → **Revert**
3. Confirme la operación
4. Se crea un nuevo Commit "Revert"

Esto es **seguro para Branches compartidos** porque añade historial en lugar de reescribirlo.

## Checkout

Vea su proyecto como estaba en cualquier Commit:

1. Encuentre el Commit
2. Clic derecho → **Checkout**
3. Los archivos se actualizan para coincidir con ese Commit

> **Nota:** Esto le pone en estado "detached HEAD". Cree un Branch si quiere hacer cambios.

## Navegación por teclado

| Tecla | Acción |
|-------|--------|
| `↑` / `↓` | Seleccionar Commit anterior/siguiente |
| `Enter` | Ver detalles del Commit |
| `C` | Cherry-pick del Commit seleccionado |

## Consejos

### Leer mensajes de Commit
Los buenos mensajes de Commit cuentan una historia. Léalos para entender por qué se hicieron los cambios.

### Seguir el graph
El graph le ayuda a entender trabajo paralelo y Merges. Siga las líneas para ver cómo evolucionaron los Branches.

### Revisar la fecha
Las fechas ayudan a dar contexto - ¿se hizo este fix antes o después del reporte del bug?

## Próximos pasos

- Aprenda más sobre [Commits](../concepts/commits.md)
- Explore [Branches](../concepts/branches.md) y el graph de Commits
- Use [Cherry-Pick](../concepts/merging.md) para cambios selectivos
