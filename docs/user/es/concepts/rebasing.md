# Rebasing

**Rebasing** es una alternativa al Merge para integrar cambios de un Branch a otro. "Reubica" sus Commits sobre una nueva base.

## ¿Qué es Rebasing?

En el Rebase, sus Commits se reescriben como si los hubiera creado sobre el estado más reciente del Branch destino.

### Antes (antes del Rebase)

```
main:     A---B---C
               \
feature:        D---E
```

### Después (después del Rebase)

```
main:     A---B---C
                   \
feature:            D'---E'
```

Los Commits D y E se recrean como D' y E' - con nueva marca de tiempo y basados en C.

## Rebase vs. Merge

| Aspecto | Merge | Rebase |
|---------|-------|--------|
| **Historial** | Muestra todas las bifurcaciones | Historial lineal |
| **Merge Commits** | Crea Merge Commits | Sin Commits adicionales |
| **Seguridad** | No cambia el historial | Reescribe Commits |
| **Para Branches compartidos** | Seguro | ¡Peligroso! |

## ¿Cuándo usar Rebase?

### Buenos casos de uso

- **Actualizar Feature Branches locales**: Antes de crear un Pull Request
- **Limpiar antes del Merge**: Crear un historial limpio y lineal
- **Combinar propios Commits**: Con Interactive Rebase

### Cuándo NO hacer Rebase

- **Branches ya pusheados**: Nunca hacer Rebase de Commits que otros ya tienen
- **Branches compartidos**: Si otros trabajan en el mismo Branch
- **En caso de duda**: Mejor hacer Merge - es más seguro

## Rebase en PyGitMerge

### Hacer Rebase de Feature Branch sobre main

1. Cambie a su Feature Branch
2. Clic derecho en `main` en el panel de Branches
3. Seleccione **Rebase onto main**
4. Resuelva posibles conflictos en el Merge Editor
5. Haga clic en **Continue Rebase** después de cada resolución de conflicto

### Abortar Rebase

Si algo sale mal:
- **Git → Abort** (durante el Rebase)
- O en la vista de conflictos: **Abort**

Su Branch se restablece al estado anterior al Rebase.

## Conflictos durante el Rebase

Como cada Commit se aplica individualmente, pueden surgir conflictos en cada Commit.

### Proceso con conflictos

1. El Rebase se detiene en el Commit problemático
2. Resuelva los conflictos en el Merge Editor
3. Haga stage de los archivos resueltos
4. Haga clic en **Continue Rebase**
5. Repita para más conflictos

### Omitir un Commit

Si un Commit ya no es relevante:
- Haga clic en **Skip** en el diálogo de conflicto de Rebase

El Commit se omite y el Rebase continúa.

## Interactive Rebase

Con Interactive Rebase puede editar, combinar o reordenar Commits.

### Acciones posibles

| Acción | Descripción |
|--------|-------------|
| **Pick** | Tomar el Commit sin cambios |
| **Reword** | Cambiar el mensaje del Commit |
| **Squash** | Combinar con el Commit anterior |
| **Drop** | Eliminar el Commit |

### Uso

1. Clic derecho en un Commit anterior
2. Seleccione **Interactive Rebase from here**
3. Elija la acción deseada para cada Commit
4. Confirme con **Start Rebase**

## La regla de oro

> **¡Nunca haga Rebase de Commits que ya ha pusheado!**

Si otros ya tienen sus Commits y usted los rebasa, se crean duplicados y caos en el Repository.

### Rebase seguro

- Solo hacer Rebase de Commits locales no pusheados
- Antes del Rebase verificar: ¿Está el Branch pusheado?
- En caso de duda: usar Merge

## Mejores prácticas

### Traer main al Feature Branch regularmente

```
1. git fetch origin
2. Rebase feature sobre origin/main
```

Así se mantiene actualizado y evita grandes conflictos después.

### Limpiar antes del Pull Request

Use Interactive Rebase para:
- Combinar Commits WIP
- Mejorar mensajes de Commit
- Eliminar Commits innecesarios

### Después del Rebase

Después de un Rebase debe hacer Push con `--force`:
- **Push → Force Push** (¡con precaución!)
- Solo en sus propios Branches no compartidos

## Resumen

| Situación | Recomendación |
|-----------|---------------|
| Actualizar Feature Branch | Rebase sobre main |
| Branch compartido | Usar Merge |
| Preparar Pull Request | Interactive Rebase |
| Ya pusheado | ¡Nunca hacer Rebase! |

## Próximos pasos

- Entienda [Merging](merging.md) como alternativa
- Aprenda a resolver [Conflictos](conflicts.md)
- Explore la [Gestión de Branches](../features/branches.md)
