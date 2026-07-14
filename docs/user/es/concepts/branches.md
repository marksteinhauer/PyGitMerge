# Branches

Un **Branch** es una línea de desarrollo independiente. Los Branches le permiten trabajar en diferentes features o correcciones sin afectar la base de código principal.

## ¿Por qué usar Branches?

### Aislamiento
Trabaje en un nuevo feature sin romper el código funcionando. Si algo sale mal, su Branch principal no se ve afectado.

### Desarrollo paralelo
Varias personas pueden trabajar en diferentes features simultáneamente, cada una en su propio Branch.

### Experimentación
Pruebe ideas en un Branch. Si no funcionan, elimine el Branch. Si funcionan, haga Merge.

## Entender los Branches

### El Branch principal
Cada Repository tiene un Branch principal (a menudo llamado `main` o `master`). Este típicamente contiene código estable y funcionando.

### Feature Branches
Se crean desde main para trabajar en algo específico:
- `feature/user-login`
- `bugfix/button-alignment`
- `experiment/new-algorithm`

### El puntero del Branch
Un Branch es solo un puntero a un Commit. Cuando hace un nuevo Commit en un Branch, el puntero avanza.

## Trabajar con Branches en PyGitMerge

### Ver Branches
La barra lateral izquierda muestra todos los Branches:
- **Branches locales**: En su computadora
- **Branches remotos**: En el servidor (como GitHub)

El Branch actual está resaltado.

### Crear un nuevo Branch

1. Haga clic en el botón **+ Nuevo Branch** en la barra lateral, o
2. Clic derecho en el Branch desde el que desea bifurcar
3. Seleccione **Crear Branch**
4. Ingrese un nombre descriptivo
5. Haga clic en Crear

Cambiará automáticamente al nuevo Branch.

### Cambiar de Branches

1. Doble clic en el Branch en la barra lateral, o
2. Clic derecho → **Checkout**

Sus archivos se actualizarán para coincidir con el Branch seleccionado.

> **Nota:** Puede necesitar hacer Commit o Stash de los cambios antes de cambiar. PyGitMerge le advertirá si hay cambios sin Commit.

### Renombrar un Branch

1. Clic derecho en el Branch
2. Seleccione **Renombrar**
3. Ingrese el nuevo nombre
4. Presione Enter

### Eliminar un Branch

1. Clic derecho en el Branch
2. Seleccione **Eliminar**
3. Confirme la eliminación

> **Advertencia:** No puede eliminar el Branch en el que está actualmente. Cambie a un Branch diferente primero.

## Flujos de trabajo comunes

### Flujo de trabajo de Feature Branch

1. Cree un Branch desde `main` para su feature
2. Haga Commits en su Feature Branch
3. Cuando esté completo, haga Merge del feature de vuelta a `main`
4. Elimine el Feature Branch

### Flujo de trabajo de Bugfix

1. Cree un Branch desde `main` llamado `bugfix/descripcion`
2. Corrija el bug y haga Commit
3. Haga Merge de vuelta a `main`
4. Elimine el Branch de bugfix

## Mejores prácticas para Branches

### Mantener nombres de Branch descriptivos
Use prefijos como `feature/`, `bugfix/`, `experiment/` para categorizar Branches.

### Mantener Branches de corta vida
Los Branches de larga duración divergen de main y se vuelven más difíciles de hacer Merge. Termine y haga Merge rápidamente.

### Eliminar Branches ya mergeados
Una vez hecho el Merge, elimine el Branch para mantener el orden. Los Commits se preservan en el Branch principal.

### Traer main a su Branch regularmente
Si está trabajando en un feature por un tiempo, periódicamente haga Merge de `main` a su Branch para mantenerse actualizado y detectar conflictos temprano.

## Manejar cambios sin Commit

Al cambiar de Branches, Git necesita que su directorio de trabajo esté limpio. Tiene opciones:

1. **Commit** sus cambios (si están listos)
2. **Stash** sus cambios (guardarlos temporalmente)
3. **Descartar** sus cambios (perderlos - ¡tenga cuidado!)

PyGitMerge le pedirá que elija.

## Próximos pasos

- Aprenda sobre hacer [Merge](merging.md) de Branches
- Maneje [Conflictos](conflicts.md) al hacer Merge
- Use [Stash](../features/stash.md) para guardar trabajo temporalmente
