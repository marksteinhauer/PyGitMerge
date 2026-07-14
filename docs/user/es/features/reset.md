# Reset (Restablecer a Commit)

**Reset** mueve el puntero de su Branch actual a un Commit diferente, efectivamente "deshaciendo" Commits. Dependiendo del modo, puede mantener o descartar sus cambios.

## Referencia rápida

Reset es una herramienta poderosa para reescribir el historial. Úsela con cuidado, especialmente en Branches compartidos.

## Cuándo usar Reset

### Deshacer Commits recientes
Hizo Commit de algo por error o quiere rehacer sus últimos Commits. Reset le permite volver atrás en el tiempo.

### Reorganizar Commits
Tiene varios Commits pequeños pero quiere combinarlos en un Commit lógico. Haga Reset a antes de esos Commits, luego cree un solo nuevo Commit.

### Descartar experimentos locales
Probó algo que no funcionó. Haga Reset hard de vuelta a un estado conocido y funcional.

### Limpiar antes de Push
Tiene Commits locales que no están listos para compartir. Haga Reset para organizarlos mejor antes de hacer Push.

> **Advertencia:** Reset reescribe el historial. Nunca haga Reset de Commits que ya ha pusheado a un Branch compartido (como `main` en GitHub), a menos que coordine con su equipo.

## Entender los modos de Reset

Reset tiene tres modos que controlan qué sucede con sus archivos:

| Modo | Puntero de Branch | Área de Stage | Directorio de trabajo |
|------|-------------------|---------------|----------------------|
| **Soft** | Se mueve al destino | Sin cambios (mantiene staged) | Sin cambios (mantiene archivos) |
| **Mixed** | Se mueve al destino | Se restablece al destino | Sin cambios (mantiene archivos) |
| **Hard** | Se mueve al destino | Se restablece al destino | Se restablece al destino |

### Reset Soft
- **Mueve** el puntero del Branch
- **Mantiene** los cambios con stage (listos para Commit)
- **Usar cuando:** Quiere rehacer un Commit con mejor mensaje o combinar Commits

**Ejemplo:**
```
Antes:   C1 - C2 - C3 (HEAD)
Después: C1 (HEAD)
         Los cambios de C2 y C3 están con stage
```

### Reset Mixed (Por defecto)
- **Mueve** el puntero del Branch
- **Quita del stage** los cambios (no listos para Commit)
- **Mantiene** los archivos modificados
- **Usar cuando:** Quiere rehacer Commits y volver a hacer stage de archivos selectivamente

**Ejemplo:**
```
Antes:   C1 - C2 - C3 (HEAD)
Después: C1 (HEAD)
         Los cambios de C2 y C3 existen pero están sin stage
```

### Reset Hard
- **Mueve** el puntero del Branch
- **Descarta** todos los cambios
- **Restablece** el directorio de trabajo para coincidir con el Commit destino
- **Usar cuando:** Quiere abandonar completamente los cambios y volver a un estado limpio

**Ejemplo:**
```
Antes:   C1 - C2 - C3 (HEAD)
Después: C1 (HEAD)
         Los cambios de C2 y C3 se han perdido para siempre
```

> **Peligro:** Reset hard elimina permanentemente los cambios. Asegúrese de que no los necesita antes de proceder.

## Realizar un Reset

### Desde la Vista de Historial

1. Abra la pestaña **Historial**
2. Encuentre el Commit al que desea restablecer
3. Clic derecho en el Commit
4. Seleccione **Reset to This Commit**
5. Elija el modo de Reset:
   - **Soft** - Mantener cambios con stage
   - **Mixed** - Mantener cambios sin stage (por defecto)
   - **Hard** - Descartar todos los cambios
6. Confirme la operación

### Confirmación de Reset

Antes de restablecer, verá un diálogo de confirmación mostrando:
- Hash y mensaje del Commit destino
- Hash y mensaje del Commit actual
- Número de Commits que serán "deshechos"
- Modo de Reset seleccionado
- Advertencia si usa Reset hard

## Flujos de trabajo comunes

### Modificar múltiples Commits

Quiere combinar los últimos 3 Commits en uno:

```
1. Ver historial
2. Reset (soft) a 3 Commits atrás
3. Todos los cambios están con stage
4. Crear un solo Commit con los cambios combinados
```

### Corregir mensaje de Commit

Cometió un error tipográfico en el mensaje del último Commit:

```
1. Reset (soft) al Commit padre
2. Los cambios permanecen con stage
3. Hacer Commit de nuevo con el mensaje corregido
```

> **Nota:** Para solo el último Commit, use **Amend Last Commit** en su lugar - ¡es más simple!

### Reorganizar archivos

Hizo Commit de archivos pero quiere reorganizarlos:

```
1. Reset (mixed) a antes de los Commits
2. Los cambios existen pero están sin stage
3. Hacer stage de archivos en los grupos deseados
4. Crear nuevos Commits con mejor organización
```

### Abandonar trabajo experimental

Su experimento falló y quiere empezar de nuevo:

```
1. Reset (hard) a antes del experimento
2. El directorio de trabajo está limpio
3. Empezar fresco desde un estado conocido y funcional
```

## Verificaciones de seguridad

### Cambios sin Commit

Si tiene cambios sin Commit al hacer Reset:

- **Soft/Mixed:** Los cambios sin Commit se preservan (se combinan con los cambios del Reset)
- **Hard:** Se le advertirá que los cambios sin Commit se perderán

### Commits pusheados

PyGitMerge **le advierte** si está a punto de restablecer Commits que han sido pusheados a un Remote. Esto es peligroso porque:

- Otros miembros del equipo pueden haber basado trabajo en esos Commits
- Necesitará hacer force-push para actualizar el Remote (¡arriesgado!)
- Puede causar confusión y conflictos de Merge para los colaboradores

**Si debe restablecer Commits pusheados:**
1. Coordine con su equipo primero
2. Asegúrese de que nadie más está trabajando en el Branch
3. Después de restablecer, necesitará hacer force-push: `git push --force`

> **Mejor práctica:** Use `revert` en lugar de `reset` para Commits que han sido pusheados. Revert crea nuevos Commits que deshacen cambios, lo cual es más seguro para la colaboración.

## Recuperarse de errores

### "¡Hice Reset demasiado lejos!"

Si restableció al Commit equivocado, puede volver:

1. Abra la vista de **Historial**
2. Busque el Commit del cual accidentalmente restableció (todavía está en el Repository)
3. Haga Reset de vuelta a ese Commit
4. O use `git reflog` en una terminal para encontrar el SHA del Commit

Git mantiene los Commits durante aproximadamente 30 días incluso después de ser "eliminados" del Branch.

### "¡Hice Reset hard y perdí mis cambios!"

Desafortunadamente, si hace Reset hard y descarta cambios que no fueron commiteados:
- **Los cambios sin Commit se pierden para siempre** - nunca estuvieron en la base de datos de Git
- **Los cambios commiteados pueden recuperarse** - use reflog para encontrar el SHA del Commit antiguo

Por esto el diálogo de confirmación advierte fuertemente sobre Reset hard.

## Reset vs. otras operaciones

### Reset vs. Revert

| Operación | Historial | Seguro para Commits pusheados | Caso de uso |
|-----------|-----------|-------------------------------|-------------|
| **Reset** | Reescribe (elimina Commits) | No | Solo trabajo local |
| **Revert** | Añade nuevo Commit | Sí | Deshacer Commits pusheados |

**Reset** elimina Commits del historial. **Revert** mantiene todo el historial y añade un nuevo Commit que deshace los cambios.

### Reset vs. Checkout

| Operación | Cambia Branch | Cambia archivos de trabajo | Caso de uso |
|-----------|---------------|---------------------------|-------------|
| **Reset** | Sí (mueve puntero de Branch) | Opcional (depende del modo) | Deshacer Commits |
| **Checkout** | No (HEAD desacoplado) | Sí | Ver estado antiguo |

**Reset** mueve su Branch. **Checkout** deja su Branch solo y solo mira Commits antiguos.

### Reset vs. Amend

| Operación | Commits afectados | Caso de uso |
|-----------|-------------------|-------------|
| **Reset** | Múltiples Commits | Deshacer varios Commits |
| **Amend** | Solo último Commit | Corregir el Commit más reciente |

**Amend** es un atajo para restablecer un Commit y volver a hacer Commit. Use Amend para el último Commit, Reset para múltiples Commits.

## Mejores prácticas

### Siempre verifique primero
Antes de restablecer, revise:
- Qué Commits serán afectados
- Si esos Commits han sido pusheados
- Qué modo de Reset necesita

### Use Soft para limpieza de Commits
Reset soft es el más seguro - mantiene todo su trabajo, solo quita los Commits del stage.

### Evite Reset Hard a menos que esté seguro
Reset hard es destructivo. Úselo solo cuando esté seguro de que quiere descartar los cambios.

### No restablezca Branches compartidos
Nunca haga Reset de `main`, `develop`, o cualquier Branch en el que otros estén trabajando. Use `revert` en su lugar.

### Cree un Branch de respaldo
Antes de un Reset importante, cree un Branch de respaldo:
```
1. Crear Branch "backup-before-reset" en la posición actual
2. Realizar Reset
3. Si algo sale mal, checkout del Branch de respaldo
4. Eliminar Branch de respaldo cuando esté seguro
```

## Solución de problemas

### "Cannot reset: You have uncommitted changes"

Su directorio de trabajo tiene cambios que se perderían con Reset hard:
- Haga Commit o Stash de sus cambios primero
- O use Reset soft/mixed para preservar los cambios

### "Reset no deshizo los cambios que esperaba"

Verifique qué modo de Reset usó:
- Soft: Los cambios permanecen con stage
- Mixed: Los cambios permanecen pero están sin stage
- Hard: Los cambios se descartan

Los archivos podrían seguir modificados si usó Reset soft o mixed.

### "Hice Reset pero ahora no puedo hacer Push"

Si restableció Commits que ya fueron pusheados, Git rechaza el Push porque:
- Su Branch está ahora "detrás" del Remote
- Este es un mecanismo de seguridad

Para hacer Push de todos modos (coordine con el equipo primero):
```bash
git push --force
```

> **Advertencia:** Force push puede causar problemas a los colaboradores. ¡Use con precaución!

## Atajos de teclado

| Acción | Atajo |
|--------|-------|
| Reset (desde Historial) | `Ctrl+Shift+R` en el Commit seleccionado |

Configure atajos adicionales en [Configuración](settings.md).

## Próximos pasos

- Aprenda sobre [Revert](history.md#revert) para deshacer Commits pusheados de forma segura
- Entienda [Detached HEAD](checkout-commit.md) al explorar Commits antiguos
- Explore [Stash](stash.md) para guardar temporalmente trabajo sin Commit
- Lea sobre [mejores prácticas de Commit](../best-practices/commit-messages.md)
