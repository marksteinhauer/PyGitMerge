# Tags

Los Tags son referencias nombradas a Commits específicos, típicamente usados para marcar versiones de release como `v1.0.0` o `v2.3.1`.

## La sección de Tags

El **Panel de Branches** incluye una sección dedicada de **Tags** debajo de la lista de Branches. Los Tags se muestran con su nombre y el Commit al que apuntan.

### Tipos de Tags

| Tipo | Descripción | Icono |
|------|-------------|-------|
| **Lightweight** | Puntero simple a un Commit | Icono de Tag |
| **Annotated** | Incluye mensaje, autor y fecha | Icono de Tag con estrella |

Los Tags anotados se recomiendan para releases ya que contienen más metadatos.

## Ver Tags

Los Tags aparecen en la parte inferior del Panel de Branches:

- **Nombre del Tag** (ej. `v1.0.0`)
- **SHA corto** del Commit al que apunta
- **Indicador de anotado** para Tags con mensajes

Los Tags se ordenan por fecha de Commit (más recientes primero), no alfabéticamente.

### Detalles del Tag

Clic derecho en un Tag y seleccione **Ver detalles** para ver:
- SHA completo del Commit
- Mensaje del Tag (para Tags anotados)
- Nombre y fecha del creador
- Información del Commit asociado

## Crear Tags

### Desde la sección de Tags

1. Clic derecho en la sección de Tags
2. Seleccione **Crear Tag...**
3. Ingrese el nombre del Tag
4. Opcionalmente añada un mensaje (crea Tag anotado)
5. Haga clic en **Crear**

### Convenciones de nomenclatura de Tags

Patrones comunes:
- `v1.0.0` - Versionado semántico
- `v1.0.0-beta` - Pre-release
- `release-2024-01` - Releases basados en fecha

## Operaciones de Tags

### Checkout de Tag

1. Clic derecho en el Tag
2. Seleccione **Checkout**

Esto pone su Repository en estado "detached HEAD" - no está en ningún Branch. Esto es útil para:
- Probar releases antiguas
- Construir versiones específicas
- Revisar código histórico

> **Nota:** Los Commits hechos en estado detached HEAD pueden perderse. Cree un Branch si necesita hacer cambios.

### Eliminar Tag

**Eliminar solo localmente:**
1. Clic derecho en el Tag
2. Seleccione **Eliminar**
3. Confirme la eliminación

**Eliminar del Remote:**
1. Clic derecho en el Tag
2. Seleccione **Eliminar del Remote**
3. Confirme la eliminación

### Crear Branch desde Tag

1. Clic derecho en el Tag
2. Seleccione **Crear Branch desde aquí**
3. Ingrese nombre del Branch
4. Haga clic en **Crear**

Útil para:
- Crear Branches de hotfix desde releases
- Iniciar nuevos features desde un estado conocido

## Hacer Push de Tags

Los Tags no se pushean automáticamente con Pushes regulares. Para compartir Tags:

### Push de un solo Tag

1. Clic derecho en el Tag
2. Seleccione **Push al Remote**

### Push de todos los Tags

Use el Panel de Git Commands:
1. Expanda el panel (parte inferior de la ventana)
2. Ejecute `git push --tags`

## Acciones del menú contextual

| Acción | Descripción |
|--------|-------------|
| **Checkout** | Cambiar a este Tag (detached HEAD) |
| **Ver detalles** | Mostrar información del Tag |
| **Crear Branch desde aquí** | Iniciar nuevo Branch en este Tag |
| **Copiar** | Copiar nombre del Tag al portapapeles |
| **Eliminar** | Quitar el Tag localmente |
| **Eliminar del Remote** | Quitar el Tag del servidor remoto |
| **Push al Remote** | Push de este Tag al Remote |
| **Crear Tag...** | Crear un nuevo Tag |

## Mejores prácticas

### Usar Tags anotados para releases

```
Tag: v1.0.0
Mensaje: "Release 1.0.0 - Primer release estable"
```

Los Tags anotados preservan quién creó el Tag y cuándo.

### Seguir versionado semántico

- `MAJOR.MINOR.PATCH` (ej. `v2.1.3`)
- Incrementar MAJOR para cambios que rompen compatibilidad
- Incrementar MINOR para nuevos features
- Incrementar PATCH para correcciones de bugs

### Crear Tag después de hacer Merge a Main

Crear Tags de release en su Branch main después de que todos los features para ese release estén mergeados.

### No mover Tags

Una vez que un Tag se ha pusheado, trátelo como inmutable. Si necesita arreglar un release, cree una nueva versión (ej. `v1.0.1`).

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Enter` | Checkout del Tag seleccionado |
| `Delete` | Eliminar Tag seleccionado |

## Estado Detached HEAD

Cuando hace Checkout de un Tag, entra en estado "detached HEAD":

- No está en ningún Branch
- La barra de estado muestra el nombre del Tag o SHA del Commit
- Los Commits hechos aquí están "huérfanos" a menos que cree un Branch

### Volver a la normalidad

Para salir de detached HEAD:
1. Haga Checkout de cualquier Branch
2. O cree un nuevo Branch desde su posición actual

## Próximos pasos

- Aprenda sobre [Branches](branches.md) para trabajo continuo
- Explore [Operaciones remotas](remote-operations.md) para hacer Push de Tags
- Lea sobre [Commits](../concepts/commits.md) y versionado
