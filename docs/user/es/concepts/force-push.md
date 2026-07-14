# Force-Push y Upstream Rebase

## ¿Qué es un Force-Push?

Un **Force-Push** (`git push --force` o `git push -f`) ocurre cuando alguien sobrescribe el historial de un Branch remoto con su propia versión, incluso si eso significa eliminar Commits que estaban previamente en el Remote.

Esto típicamente sucede cuando alguien:
- Hace Rebase de su Branch sobre una versión más nueva de main/master
- Modifica Commits que ya fueron pusheados
- Usa Interactive Rebase para hacer squash, reordenar o editar Commits

## ¿Por qué es un problema?

Cuando un colega hace Force-Push de un Branch en el que usted también está trabajando, su Branch local queda "huérfano":

```
Antes del Force-Push:
    Remote:  A → B → C → D
    Local:   A → B → C → D → E (su trabajo)

Después del Force-Push del colega:
    Remote:  A → B' → C' → D' (Commits rebaseados - ¡SHAs diferentes!)
    Local:   A → B → C → D → E (aún basado en los VIEJOS Commits B, C, D)
```

Su Commit E está basado en el Commit D, ¡pero D ya no existe en el Remote! Git ve esto como "los Branches han divergido" pero no explica por qué.

## Cómo PyGitMerge detecta esto

PyGitMerge detecta automáticamente los Rebases de upstream verificando:

1. Si su Branch local ha divergido del Remote (Commits adelante Y atrás)
2. Si los Commits padre de sus Commits locales aún existen en el historial del Remote
3. Si no existen → el upstream fue rebaseado/force-pusheado

Cuando se detecta, PyGitMerge le muestra:
- Una explicación clara de lo que sucedió
- Cuáles de sus Commits locales están afectados
- Qué nuevos Commits hay en el Remote
- Opciones seguras para resolver la situación

## Opciones de resolución

Cuando PyGitMerge detecta un Rebase de upstream, tiene tres opciones:

### 1. Aceptar versión del Remote

**Mejor para:** Cuando no tiene trabajo local importante, o sus cambios ya están incluidos en los Commits rebaseados.

**Qué hace:** Restablece su Branch local para coincidir exactamente con el Remote.

**Advertencia:** ¡Esto descartará cualquier Commit local que no esté en el Remote!

### 2. Hacer Rebase de Commits locales sobre el Remote

**Mejor para:** Cuando tiene Commits locales que desea conservar y aplicar encima del nuevo estado del Remote.

**Qué hace:** Re-aplica sus Commits locales encima de los nuevos Commits del Remote, creando nuevos SHAs de Commits.

**Nota:** Esto puede requerir resolución de conflictos si sus cambios se superponen con los Commits rebaseados.

### 3. Crear respaldo, luego aceptar Remote (Más seguro)

**Mejor para:** Cuando no está seguro qué hacer, o quiere preservar su trabajo para revisión posterior.

**Qué hace:**
1. Crea un Branch de respaldo (ej. `feature-x-backup-2024-02-14`)
2. Restablece su Branch local para coincidir con el Remote

Luego puede revisar el Branch de respaldo y hacer Cherry-pick de cualquier Commit que necesite.

## Opción de respaldo automático

PyGitMerge ofrece una casilla "Crear respaldo automáticamente" (activada por defecto) que crea un Branch de respaldo antes de cualquier acción de resolución. Esto proporciona una red de seguridad en caso de que necesite recuperar su estado original.

## Mejores prácticas para evitar problemas de Force-Push

### Como miembro del equipo:
1. **Comunicar:** Avise a los compañeros de equipo antes de hacer Force-Push de un Branch compartido
2. **Hacer Pull primero:** Siempre obtenga los últimos cambios antes de hacer Rebase
3. **Usar Feature Branches:** Limite los Force-Pushes a Branches de features personales

### Como revisor/mantenedor:
1. **Usar Merge Commits** en lugar de squash-and-merge para Branches compartidos
2. **Considerar Branches protegidos** que prevengan Force-Push
3. **Documentar flujos de trabajo del equipo** respecto a Rebase y Force-Push

## Escenarios comunes

### Escenario 1: Colega hizo Rebase para actualizar desde Main

Su colega hizo Rebase de su Feature Branch sobre el último Branch main y Force-Push. Sus Commits locales aún están basados en la versión antigua.

**Recomendado:** Haga Rebase de sus Commits locales sobre el nuevo Remote, o cree un respaldo primero si no está seguro.

### Escenario 2: Code Review resultó en Commits comprimidos

El Branch fue comprimido como parte del code review. El contenido es el mismo, pero la estructura de Commits cambió.

**Recomendado:** Aceptar versión del Remote (sus cambios ya están ahí, solo combinados).

### Escenario 3: Colega accidentalmente hizo Force-Push del Branch equivocado

Alguien hizo Force-Push por error y su trabajo podría estar perdido.

**Recomendado:** Crear respaldo, luego aceptar Remote. Su Branch de respaldo preserva su trabajo para recuperación.

## Detalles técnicos

El algoritmo de detección verifica si los Commits padre de sus Commits locales existen en el historial del Remote:

1. Obtiene la lista de Commits que están "adelante" (Commits locales no en el Remote)
2. Para cada Commit local, verifica si sus Commits padre son alcanzables desde el HEAD del Remote
3. Si un padre no es alcanzable, probablemente el upstream fue rebaseado

Esto captura el caso común donde los Commits fueron reescritos con diferentes SHAs, incluso si el contenido es similar.

## Véase también

- [Rebasing](rebasing.md) - Entender git rebase
- [Branches](branches.md) - Trabajar con Branches
- [Remotes](remotes.md) - Entender Repositories remotos
