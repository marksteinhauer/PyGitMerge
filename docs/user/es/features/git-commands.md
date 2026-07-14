# Panel de Git Commands

El **Panel de Git Commands** muestra todas las operaciones de Git que PyGitMerge ejecuta. Es una poderosa herramienta de aprendizaje y depuración que ofrece transparencia completa sobre todas las actividades de Git.

## Abrir el panel

- **Menú**: Ver → Git Commands
- **Atajo de teclado**: `Ctrl+G`
- **Barra de estado**: Clic en "Git Commands"
- **Panel colapsable**: En la parte inferior de la vista principal

## Resumen

```
┌─────────────────────────────────────────────────────────────────┐
│ Git Commands       [Filtrar...] [Interno] [Ordenar ⬇] [Limpiar]│
├──────────────────────────────┬──────────────────────────────────┤
│ LISTA DE COMANDOS            │ PANEL DE OUTPUT                  │
│                              │                                  │
│ ✓ 14:32:05 git push (1.2s)  │ Enumerating objects: 5, done.   │
│   → Sube a origin            │ Counting objects: 100% (5/5)    │
│                              │ Writing objects: 100% (3/3)      │
│ ✗ 14:31:58 git merge (0.8s) │                                  │
│   ERROR → ¡Conflicto Merge!  │ To github.com:user/repo.git     │
│                              │    abc1234..def5678 main->main   │
│                              │                                  │
│                              │ [Copiar] [Guardar Log]           │
└──────────────────────────────┴──────────────────────────────────┘
```

## Características

### 1. Lista de comandos

Cada comando de Git se muestra con:

- **Timestamp** - Cuándo se ejecutó el comando (HH:MM:SS)
- **Comando** - El comando Git completo
- **Duración** - Cuánto tardó la ejecución
  - < 1s: `450ms` (normal)
  - < 5s: `3.2s` (normal)
  - < 10s: `8.5s` (amarillo)
  - ≥ 10s: `15.3s` (naranja/rojo)
- **Estado** - ✓ Éxito o ✗ Error
- **Backend** - `CLI` o `pygit2` (si se usó backend CLI)
- **Explicación** - Descripción de lo que hace el comando

### 2. Filtro

Busque comandos escribiendo en el campo de **Filtro**:

```
Filtro: "push"  → Muestra solo comandos con "push" en el nombre
Filtro: "main"  → Muestra solo comandos que contienen "main"
```

- **Limpiar**: El botón X en el campo de filtro lo limpia
- **Atajo de teclado**: `Escape` limpia el filtro

### 3. Toggle de ordenación

Ordene la lista de comandos:

- **Ordenar ⬇** - Más recientes primero (por defecto)
- **Ordenar ⬆** - Más antiguos primero

### 4. Toggle Interno

Mostrar u ocultar **comandos internos**:

- **Interno** (desactivado) - Solo mostrar acciones de usuario (push, pull, commit, merge, etc.)
- **Interno ✓** (activado) - También mostrar operaciones en segundo plano (status, list_branches, etc.)

**Comandos internos** son operaciones de lectura que PyGitMerge ejecuta automáticamente en segundo plano:
- `status` - Estado de Git al refrescar
- `list_branches` - Cargar lista de Branches
- `list_commits` - Cargar historial de Commits
- `list_tags` - Cargar Tags
- etc.

Estos se muestran en gris/atenuados.

### 5. Panel de Output

Muestra **stdout** y **stderr** del comando seleccionado:

- Clic en un comando en la lista
- El lado derecho muestra el output completo
- **stderr** se resalta en rojo
- En errores: Mensajes de error detallados

**Botones:**
- **Copiar** - Copia el output al portapapeles
- **Guardar Log** - Guarda el output como archivo `.txt` o `.log`

### 6. Resaltado de errores

Los comandos fallidos se resaltan visualmente:

- ✗ **Icono de estado rojo**
- **Tinte de fondo rojo** (ligeramente transparente)
- **Borde izquierdo rojo** (3px)
- **Etiqueta ERROR** en el texto

### 7. Menú contextual

**Clic derecho** en un comando abre el menú:

- **Copiar comando** - Copia el comando al portapapeles
- **Copiar output** - Copia el output
- **Seleccionar todo** - Selecciona todos los comandos
- **Limpiar todo** - Elimina todos los comandos

## Atajos de teclado

| Tecla | Función |
|-------|---------|
| **↑ / ↓** | Navegar por comandos |
| **Enter** | Mostrar output del comando seleccionado |
| **Escape** | Limpiar filtro |
| **Ctrl+C** | Copiar comando seleccionado |
| **Ctrl+A** | Seleccionar todos los comandos |

## Ejemplos

### Push exitoso

```
14:32:05  git push origin main (1.2s)  ✓ CLI
          Sube Commits a 'origin'

OUTPUT:
Enumerating objects: 5, done.
Counting objects: 100% (5/5), done.
Writing objects: 100% (3/3), 312 bytes | 312.00 KiB/s, done.
Total 3 (delta 2), reused 0 (delta 0)
To github.com:user/repo.git
   abc1234..def5678  main -> main
```

### Merge fallido

```
14:31:58  git merge feature (0.8s)  ✗
ERROR     ¡Conflicto de Merge!

OUTPUT (stderr):
CONFLICT (content): Merge conflict in src/main.py
Automatic merge failed; fix conflicts and then commit the result.
```

### Comando interno

```
14:30:12  status (0.3s)  ✓
          Muestra el estado del directorio de trabajo

[Mostrado en gris/atenuado cuando "Interno ✓" está activo]
```

## Ventajas

### 🎓 Aprendizaje

- Entienda qué comandos de Git corresponden a qué acciones
- Vea la sintaxis exacta de Git
- Facilita la transición posterior a la línea de comandos

### 🔍 Transparencia

- Visibilidad completa de todas las operaciones de Git
- Sin comportamiento de "caja negra"
- Perfecto para usuarios avanzados y desarrolladores

### 🐛 Depuración

- En problemas: Vea el error exacto en el output
- Análisis de rendimiento mediante visualización de duración
- Historial rastreable de todas las operaciones

### 📊 Rendimiento

- Identifique operaciones lentas (> 5s = amarillo/naranja)
- Compare rendimiento de backend CLI vs pygit2
- Optimice flujos de trabajo basándose en tiempos

## Consejos

- **Memoria**: El panel recuerda los últimos 100 comandos
- **Temas**: Se adapta automáticamente a los 5 temas
- **Tamaño del panel**: El splitter entre la lista de comandos y el output es ajustable
- **Colapsable**: El panel de output se puede colapsar
- **Info de backend**: La etiqueta `CLI` muestra cuándo se usó el backend CLI

## Limitaciones

- La captura de output funciona mejor con el backend CLI
- El backend pygit2 muestra mensajes sintéticos (no stdout/stderr reales)
- Los comandos muy antiguos se sobrescriben después de 100 entradas

## Integración con otras funciones

- **Vista de Changes**: Al refrescar se registran comandos `status`
- **Vista de Branches**: Los cambios de Branch se registran como `checkout`
- **Operaciones remotas**: `fetch`, `pull`, `push` se registran en detalle
- **Editor de Merge**: Los conflictos de Merge muestran output stderr detallado
