# Amend (Modificar último Commit)

**Amend** le permite modificar el Commit más reciente en lugar de crear uno nuevo. Perfecto para corregir errores tipográficos, añadir archivos olvidados o mejorar mensajes de Commit.

## Referencia rápida

Amend reemplaza el último Commit completamente - cambia el SHA del Commit. Solo haga Amend de Commits que aún no se han pusheado.

## Cuándo usar Amend

### Corregir mensaje de Commit
Cometió un error tipográfico en el mensaje de Commit o quiere mejorar la descripción.

### Añadir archivos olvidados
Hizo Commit pero olvidó incluir un archivo que debería haber sido parte del mismo cambio lógico.

### Actualizar cambios
Hizo Commit demasiado pronto y quiere añadir más modificaciones al mismo Commit.

### Combinar pequeñas correcciones
Hizo una corrección rápida justo después de hacer Commit y quiere combinarlas en un solo Commit.

> **Importante:** Solo haga Amend de Commits que existen únicamente en su máquina local. Hacer Amend de Commits pusheados requiere force-push, lo que puede causar problemas a los colaboradores.

## Cómo funciona Amend

### Flujo normal de Commit
```
Antes:  C1 - C2 - C3 (HEAD)

Después: C1 - C2 - C3 - C4 (nuevo Commit)
```

### Flujo de Amend
```
Antes:  C1 - C2 - C3 (HEAD)
        Cambios con stage

Después: C1 - C2 - C3' (misma posición, diferente SHA)
         Cambios incorporados en C3
```

**Qué cambia:**
- SHA del Commit (los Commits son inmutables, así que Git crea uno nuevo)
- Contenido del Commit (archivos añadidos/modificados)
- Mensaje del Commit (si lo cambia)
- Timestamp del autor (se actualiza a la hora actual)

**Qué permanece:**
- Posición en el historial del Commit (sigue siendo el último Commit)
- Nombre del autor original
- Commit(s) padre

## Realizar un Amend

### Desde la Vista de Cambios

1. Haga sus cambios (corrija archivos, haga stage de archivos olvidados, etc.)
2. Haga stage de los cambios que desea añadir
3. Haga clic en el botón **Amend Last Commit**
4. Confirme la operación
5. Se abre el editor de mensaje de Commit con el mensaje anterior
6. Edite el mensaje si es necesario, o manténgalo igual
7. Haga clic en **Commit**

El último Commit se reemplaza con uno nuevo que contiene los cambios combinados.

### Confirmación de Amend

Antes de hacer Amend, verá un diálogo de confirmación:

```
┌─────────────────────────────────────────────┐
│ ¿Hacer Amend del último Commit?          [?]│
├─────────────────────────────────────────────┤
│ Commit actual:                              │
│   abc1234: Add user authentication          │
│   Autor: John Doe                           │
│   Fecha: 2026-01-30 14:30                   │
│                                             │
│ Esto hará:                                  │
│  • Reemplazar el último Commit              │
│  • Cambiar el SHA del Commit                │
│  • Añadir los cambios con stage actuales    │
│  • Abrir el editor de mensaje               │
│                                             │
│ ⚠️ Advertencia: ¡Solo haga Amend de Commits │
│   que no se han pusheado a un Branch        │
│   compartido!                               │
│                                             │
├─────────────────────────────────────────────┤
│                    [Cancelar]  [Hacer Amend]│
└─────────────────────────────────────────────┘
```

## Flujos de trabajo comunes

### Corregir error tipográfico en mensaje de Commit

```
1. Revise el último Commit - nota error: "Add authentification"
2. Haga clic en "Amend Last Commit" (no se necesitan cambios en archivos)
3. Confirme el Amend
4. Edite el mensaje: "Add authentication" ✓
5. Haga clic en Commit
6. El mensaje está corregido, mismos archivos incluidos
```

### Añadir archivo olvidado

```
1. Acaba de hacer Commit "Add login feature"
2. Se da cuenta de que olvidó login_helper.py
3. Haga cambios en login_helper.py (si es necesario)
4. Haga stage de login_helper.py
5. Haga clic en "Amend Last Commit"
6. Confirme el Amend
7. Mantenga o edite el mensaje de Commit
8. Haga clic en Commit
9. Ambos login.py y login_helper.py están ahora en el mismo Commit
```

### Mejorar cambios antes de Push

```
1. Hizo Commit "Implement user settings"
2. Lo prueba - encuentra un pequeño bug
3. Corrija el bug
4. Haga stage de la corrección
5. Haga clic en "Amend Last Commit"
6. Confirme el Amend
7. Mensaje: "Implement user settings (with bug fix)"
8. Haga clic en Commit
9. Commit limpio y completo listo para Push
```

### Combinar múltiples correcciones rápidas

```
1. Commit: "Update README"
2. Nota otro error tipográfico en README
3. Corríjalo y haga stage
4. Haga Amend del Commit
5. Nota un problema de formato
6. Corríjalo y haga stage
7. Haga Amend de nuevo
8. El Commit final incluye todas las mejoras del README
```

## Qué se incluye en el Amend

### Archivos

**Los cambios con stage actuales** se añaden (o reemplazan) al último Commit:
- Nuevos archivos con stage
- Modificaciones a archivos existentes
- Eliminaciones de archivos

**Los cambios sin stage** NO se incluyen (igual que en Commits normales).

### Mensaje de Commit

Puede:
- **Mantener** el mensaje original (haga clic en Commit sin editar)
- **Editar** el mensaje (modifique el texto antes de hacer clic en Commit)
- **Reemplazar completamente** el mensaje (borre y escriba nuevo texto)

### Metadatos

- **El SHA cambia** - Siempre (los Commits son inmutables)
- **Nombre del autor** - Permanece igual
- **Fecha del autor** - Se actualiza a la hora actual
- **Committer** - Se actualiza a usted y la hora actual

## Seguridad y advertencias

### Solo Commits no pusheados

**Seguro:** Hacer Amend de Commits locales que existen solo en su máquina
```
Local:   C1 - C2 - C3 (hacer Amend de esto ✓)
Remote:  C1 - C2
```

**Peligroso:** Hacer Amend de Commits que ya se han pusheado
```
Local:   C1 - C2 - C3 (hacer Amend de esto ✗)
Remote:  C1 - C2 - C3 (¡ya pusheado!)
```

Si hace Amend de un Commit pusheado:
- El SHA cambia localmente pero no en el Remote
- Necesitará hacer force-push para actualizar el Remote
- Los colaboradores tendrán conflictos
- Su trabajo puede verse interrumpido

### Advertencia de Commit pusheado

PyGitMerge le advierte si está a punto de hacer Amend de un Commit que ha sido pusheado:

```
⚠️ Advertencia: ¡Haciendo Amend de Commit pusheado!

El Commit que está modificando existe en el Remote.
Hacer Amend requerirá force-push y puede causar
problemas a los colaboradores.

¿Está seguro de que desea continuar?

[Cancelar]  [Hacer Amend de todos modos]
```

**Mejor práctica:** Si necesita corregir un Commit pusheado, use `revert` en su lugar, o coordine con su equipo antes de hacer force-push.

### Sin Commits para hacer Amend

Si aún no hay Commits (Repository vacío), el botón Amend está deshabilitado.

Necesita al menos un Commit antes de poder hacer Amend.

## Amend vs. otras operaciones

### Amend vs. nuevo Commit

| Aspecto | Amend | Nuevo Commit |
|---------|-------|--------------|
| Historial | Reemplaza el último Commit | Añade nuevo Commit |
| Cantidad de Commits | Permanece igual | Aumenta en 1 |
| SHA del último Commit | Cambia | Se añade nuevo SHA |
| Seguro para Commits pusheados | No | Sí |
| Usar cuando | Pequeña corrección al último Commit | Cambio lógico separado |

**Regla general:** Si el cambio pertenece lógicamente al último Commit, haga Amend. Si es un cambio separado, haga un nuevo Commit.

### Amend vs. Reset + Commit

| Aspecto | Amend | Reset Soft + Commit |
|---------|-------|---------------------|
| Pasos | Una operación | Dos operaciones |
| Conveniencia | Fácil, integrado | Más manual |
| Resultado | Igual | Igual |
| Mensaje | Auto-rellenado con el anterior | Empezar desde cero (a menos que se copie) |

**Amend es más simple** para el caso común de corregir el último Commit. Reset es más flexible para escenarios complejos (como combinar múltiples Commits).

### Amend vs. Rebase interactivo

| Aspecto | Amend | Rebase interactivo |
|---------|-------|-------------------|
| Commits afectados | Solo el último Commit | Cualquier Commit(s) |
| Complejidad | Simple | Avanzado |
| Curva de aprendizaje | Fácil | Más pronunciada |
| Usar cuando | Corrección rápida del último Commit | Reescribir múltiples Commits |

**Use Amend** para correcciones simples del último Commit. **Use Rebase interactivo** cuando necesite modificar Commits más antiguos o reorganizar el historial.

## Mejores prácticas

### Haga Amend antes de Push

Haga del Amend un hábito:
1. Haga Commit
2. Pruebe/revise los cambios
3. Corrija cualquier problema
4. Haga Amend antes de hacer Push

Esto mantiene su historial público limpio.

### Haga Amend múltiples veces

No dude en hacer Amend múltiples veces mientras perfecciona un Commit:
```
Commit → Probar → Corregir → Amend → Probar → Corregir → Amend → Push ✓
```

Cada Amend reemplaza el intento anterior hasta que esté satisfecho.

### Mensajes de Commit descriptivos

Cuando haga Amend para añadir archivos olvidados, actualice el mensaje para reflejar el cambio completo:
- Antes: "Add user model"
- Después: "Add user model and validation tests"

### Revise lo que va a modificar

Antes de hacer clic en Amend:
- Verifique qué está actualmente con stage (estos cambios se añadirán)
- Revise el mensaje del último Commit (puede mantenerlo o cambiarlo)
- Verifique que el último Commit no se ha pusheado

### No haga Amend de Commits de Merge

Aunque es técnicamente posible, hacer Amend de Commits de Merge puede ser confuso y propenso a errores. Si necesita corregir un Merge, considere:
- Hacer Revert del Merge y re-hacer el Merge
- Hacer un nuevo Commit con la corrección
- Usar Reset para deshacer y rehacer el Merge

## Solución de problemas

### El botón "Amend Last Commit" está deshabilitado

**Razones:**
- Aún no existen Commits (Repository vacío)
- El Repository está en un estado especial (rebasing, merging, etc.)

**Solución:**
- Haga su primer Commit normalmente
- Complete o cancele la operación en curso

### "Cannot amend: unpushed changes"

Esto no es realmente un error con Amend - probablemente tiene cambios sin stage que pretendía incluir:

**Solución:**
- Haga stage de los cambios que desea en el Commit modificado
- O guarde en Stash/descarte los cambios que no desea

### Después de Amend, Push es rechazado

Si hizo Amend de un Commit que ya estaba pusheado:

```
error: failed to push some refs
hint: Updates were rejected because the tip of your current branch is behind
```

**Opciones de solución:**

1. **Recomendado:** Deshaga el Amend y haga un nuevo Commit en su lugar
   ```
   Reset (soft) al Commit anterior
   Crear nuevo Commit con los cambios
   Push normalmente
   ```

2. **Si está coordinado con el equipo:** Force push
   ```
   git push --force
   ⚠️ Advertencia: ¡Solo haga esto si sabe lo que está haciendo!
   ```

### Hizo Amend del Commit equivocado accidentalmente

Si hizo Amend pero pretendía crear un nuevo Commit:

**Recuperación:**
```
1. Git → Reset Soft al Commit anterior
2. Crea nuevo Commit con los cambios
3. El Commit original se restaura
4. Los cambios siguen con stage
```

O use reflog para encontrar el SHA del Commit pre-amend y haga Reset a él.

### Amend cambió más de lo esperado

Amend reemplaza el Commit completo, no solo partes de él:
- Todos los cambios con stage previos van al Commit modificado
- Amend parcial no es posible directamente

**Solución:**
- Use Reset (soft) para deshacer el Amend
- Haga stage solo de los cambios que desea
- Haga Amend de nuevo (o cree nuevo Commit)

## Atajos de teclado

Aunque no hay un atajo de teclado predeterminado para Amend, el flujo de trabajo es:

1. `Ctrl+K` - Enfocar área de mensaje de Commit (si está configurado)
2. Haga clic en "Amend Last Commit"
3. Edite el mensaje
4. `Ctrl+Enter` - Commit (si está configurado)

Consulte [Configuración](settings.md) para configurar atajos de Commit.

## Detalles técnicos

### Cómo Git implementa Amend

Internamente, `git commit --amend`:
1. Toma el padre del Commit HEAD actual
2. Crea un nuevo Commit con ese padre
3. Incluye los cambios con stage más los cambios del HEAD actual
4. Mueve el puntero del Branch al nuevo Commit
5. El Commit antiguo se vuelve inalcanzable (se elimina por garbage collection después)

El Commit antiguo no se elimina inmediatamente - existe en la base de datos de objetos de Git durante ~30 días y puede recuperarse via reflog.

### Amend y Branches

Amend solo afecta al Branch actual:
```
main:    C1 - C2 - C3 (Amend a C3')
feature: C1 - C2 - C4

Después de Amend:
main:    C1 - C2 - C3'
feature: C1 - C2 - C4 (sin cambios)
```

Otros Branches apuntando al Commit antiguo no se ven afectados.

## Próximos pasos

- Aprenda sobre [Reset](reset.md) para modificar múltiples Commits
- Entienda [Stash](stash.md) para guardar trabajo antes de hacer Amend
- Explore [mejores prácticas de Commit](../best-practices/commit-messages.md)
- Lea sobre [Rebase interactivo](../concepts/rebasing.md) para edición avanzada del historial
