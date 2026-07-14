# Merging

**Merging** combina el trabajo de dos Branches en uno. Es cómo integra features completados de vuelta a su Branch principal.

## Cuándo hacer Merge

- Un feature está completo y probado
- Una corrección de bug está lista para desplegar
- Quiere obtener actualizaciones del Branch principal en su Feature Branch

## Cómo funciona el Merging

### Fast-Forward Merge
Cuando el Branch destino no ha cambiado desde que bifurcó, Git simplemente mueve el puntero hacia adelante. No se necesita un "Merge" real.

```
Antes:
main:     A---B
               \
feature:        C---D

Después (fast-forward):
main:     A---B---C---D
```

### Three-Way Merge
Cuando ambos Branches tienen nuevos Commits, Git crea un nuevo "Merge Commit" que combina ambos historiales.

```
Antes:
main:     A---B---E
               \
feature:        C---D

Después (Merge Commit M):
main:     A---B---E---M
               \     /
feature:        C---D
```

## Merging en PyGitMerge

### Hacer Merge de un Branch en el actual

1. **Cambie al Branch destino** (normalmente `main`)
   - Doble clic en `main` en la barra lateral

2. **Inicie el Merge**
   - Clic derecho en el Branch que desea hacer Merge
   - Seleccione **Merge en [Branch actual]**

   O use: **Git → Merge...**

3. **Revise el resultado**
   - Si es exitoso, se crea un Merge Commit
   - Si hay conflictos, se abre el [Merge Editor](../features/merge-editor.md)

### Qué sucede después del Merge

- Todos los Commits del Branch origen ahora son parte del Branch destino
- El Branch origen aún existe (elimínelo si ya terminó con él)
- El historial muestra dónde divergieron los Branches y se unieron

## Conflictos de Merge

A veces Git no puede combinar cambios automáticamente - esto se llama un **conflicto**. Esto sucede cuando:

- Ambos Branches modificaron las mismas líneas en un archivo
- Un Branch eliminó un archivo que otro modificó
- Ambos Branches añadieron un archivo con el mismo nombre pero contenido diferente

Vea [Resolver Conflictos](conflicts.md) para manejar estas situaciones.

## Estrategias de Merge

### Merge Commit (Por defecto)
Crea un Merge Commit que muestra el historial completo de ambos Branches. Mejor para preservar el historial del desarrollo de features.

### Squash and Merge
Combina todos los Commits del Feature Branch en un solo Commit en el Branch destino. Historial más limpio, pero pierde detalles de Commits individuales.

### Rebase and Merge
Reproduce los Commits del Feature Branch encima del Branch destino. Crea un historial lineal pero reescribe los hashes de Commits.

## Mejores prácticas

### Hacer Merge frecuentemente
Haga Merge de `main` frecuentemente en su Feature Branch. Esto detecta conflictos temprano cuando son más fáciles de resolver.

### Probar antes de hacer Merge
Asegúrese de que su Feature Branch funciona correctamente antes de hacer Merge en main.

### Hacer Pull antes de Merge
Antes de hacer Merge en `main`, haga Pull de los últimos cambios del remoto para asegurarse de tener la versión actual.

### Escribir buenos mensajes de Merge Commit
Los mensajes por defecto como "Merge branch 'feature'" están bien, pero puede añadir contexto sobre qué hace el feature.

## Deshacer un Merge

### Antes de Push
Si aún no ha hecho Push del Merge:
- Clic derecho en el Merge Commit → **Revert** para deshacer el Merge Commit
- Sus Branches vuelven a su estado previo al Merge

### Después de Push
Si ya hizo Push, necesitará:
1. Crear un nuevo Commit que revierte los cambios del Merge
2. O discutir con su equipo el enfoque más seguro

> **Advertencia:** Nunca haga Force Push a Branches compartidos a menos que sepa lo que está haciendo.

## Próximos pasos

- Aprenda a [resolver conflictos](conflicts.md) cuando ocurran
- Explore el [Merge Editor](../features/merge-editor.md) para resolución visual de conflictos
- Entienda [Repositories remotos](remotes.md) y hacer Push de cambios mergeados
