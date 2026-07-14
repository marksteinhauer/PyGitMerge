# Gestión de Branches

El **Panel de Branches** en la barra lateral izquierda le da control total sobre los Branches de su Repository.

---

## El flujo de trabajo de Feature Branch

Antes de entrar en detalles, aquí está el panorama general: Así es como la mayoría de los desarrolladores trabajan con Branches.

## El Panel de Branches

### Branches locales
Branches en su computadora. Puede crear, cambiar, renombrar y eliminar estos.

### Branches remotos
Branches en el servidor remoto (como GitHub). Estas son referencias de solo lectura que muestran lo que existe en el remoto.

### Branch actual
Resaltado con fuente en negrita y/o icono. Este es el Branch al que irán sus Commits.

## Cambiar de Branches

Para cambiar en qué Branch está trabajando:

1. **Doble clic** en el nombre del Branch, o
2. **Clic derecho** → **Checkout**

Sus archivos se actualizarán para coincidir con el contenido del Branch seleccionado.

### Si tiene cambios sin Commit

Git necesita un directorio de trabajo limpio para cambiar de Branches. Se le pedirá que:

- **Commit** - Guarde sus cambios primero
- **Stash** - Almacene cambios temporalmente
- **Descartar** - Deseche cambios (¡cuidado!)

## Crear Branches

### Desde el Branch actual

1. Haga clic en el botón **+ Nuevo Branch**
2. Ingrese un nombre descriptivo
3. Haga clic en **Crear**

El nuevo Branch comienza desde su posición actual y se convierte en el Branch activo.

### Desde otro Branch

1. Clic derecho en el Branch desde el que desea bifurcar
2. Seleccione **Crear Branch desde aquí**
3. Ingrese el nombre
4. Haga clic en **Crear**

### Consejos de nomenclatura de Branches

Use prefijos para categorizar:
- `feature/user-authentication`
- `bugfix/login-crash`
- `hotfix/security-patch`
- `experiment/new-algorithm`

Evite espacios y caracteres especiales. Use guiones o guiones bajos.

## Renombrar Branches

### Solo Branch local

1. Clic derecho en el Branch
2. Seleccione **Renombrar**
3. Ingrese el nuevo nombre
4. Presione Enter

### Renombrar con actualización de Remote

Al renombrar un Branch que ha sido pusheado al Remote:

1. Clic derecho en el Branch
2. Seleccione **Renombrar**
3. Ingrese el nuevo nombre
4. Marque **También renombrar en remote**
5. Presione Enter

## Eliminar Branches

### Branches locales

1. Primero cambie a un Branch diferente
2. Clic derecho en el Branch a eliminar
3. Seleccione **Eliminar Branch**
4. Confirme la eliminación

### Branches remotos

1. Clic derecho en el Branch remoto
2. Seleccione **Eliminar Branch Remoto**
3. Confirme (¡esto afecta al servidor!)

## Hacer Merge de Branches

Para hacer Merge de otro Branch en su Branch actual:

1. Asegúrese de estar en el Branch destino (ej. `main`)
2. Clic derecho en el Branch que desea hacer Merge
3. Seleccione **Merge en [Branch actual]**

Si hay conflictos, se abrirá el [Merge Editor](merge-editor.md).

## Estado de Tracking

### Indicador Ahead/Behind

El Panel de Branches muestra información de tracking:
- ↑2 - Tiene 2 Commits para Push (ahead)
- ↓3 - El Remote tiene 3 Commits que no tiene (behind)
- ↑2↓3 - Ambos (necesita Pull y Push)
- **Sin indicador** - El Branch no está siguiendo un Remote

### Configurar Tracking

Para nuevos Branches, el tracking se configura automáticamente en el primer Push.

## Menú de operaciones de Branch

Clic derecho en cualquier Branch para acciones disponibles:

| Acción | Descripción |
|--------|-------------|
| **Checkout** | Cambiar a este Branch |
| **Merge en...** | Merge de este Branch en el actual |
| **Rebase sobre...** | Rebase del Branch actual sobre este |
| **Crear Branch** | Crear nuevo Branch desde aquí |
| **Renombrar** | Cambiar nombre del Branch |
| **Eliminar** | Quitar el Branch |
| **Push** | Push de este Branch al Remote |
| **Establecer Upstream** | Establecer o cambiar el Branch Remote rastreado |
| **Copiar nombre** | Copiar nombre del Branch al portapapeles |

## Mejores prácticas

### Mantener Branches de corta duración
Terminar features rápidamente y hacer Merge. Los Branches de larga duración divergen y se vuelven difíciles de hacer Merge.

### Eliminar Branches ya mergeados
Después del Merge, eliminar Feature Branches para mantener la lista manejable.

### Pull antes de crear Branches
Iniciar nuevos Branches desde la última versión de `main` para minimizar conflictos futuros.

### Usar nombres descriptivos
Su yo futuro se lo agradecerá. `feature/user-profile-avatar-upload` es mejor que `branch3`.

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Enter` | Cambiar al Branch seleccionado |
| `Delete` | Eliminar Branch seleccionado |
| `F2` | Renombrar Branch seleccionado |

---

## Próximos pasos

- Aprenda sobre hacer [Merge](../concepts/merging.md) de Branches
- Maneje [Conflictos](../concepts/conflicts.md) cuando ocurran
- Explore [Stash](stash.md) para almacenamiento temporal de trabajo
