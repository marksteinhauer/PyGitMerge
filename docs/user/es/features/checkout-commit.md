# Checkout de Commit (Detached HEAD)

**Checkout de Commit** le permite ver su Repository en cualquier punto del historial. Sus archivos se actualizan para coincidir con un Commit antiguo, permitiéndole explorar, probar o crear Branches desde estados pasados.

## Referencia rápida

Cuando hace Checkout de un Commit (en lugar de un Branch), entra en estado **Detached HEAD** - un modo especial para ver el historial.

## Cuándo usar Checkout de Commit

### Explorar código antiguo
Quiere ver cómo funcionaba una característica en una versión anterior, o revisar código antes de un refactor importante.

### Probar un estado pasado
Verificar si un bug existía en una versión más antigua, o probar si una característica funcionaba antes de cambios recientes.

### Crear Branch desde el pasado
Iniciar un nuevo Branch desde un punto específico en el historial, quizás para crear un bugfix para un release antiguo.

### Investigar problemas
Encontrar cuándo se introdujo un bug haciendo Checkout de Commits y probando en cada punto (bisecting).

### Comparar implementaciones
Cambiar entre diferentes Commits para comparar cómo se implementó algo en diferentes momentos.

## Entender Detached HEAD

### Estado normal (en un Branch)
```
main ──> C1 ── C2 ── C3
                      ↑
                    HEAD apunta al Branch
```

Cuando está en un Branch, HEAD apunta al Branch, y los Commits avanzan el Branch hacia adelante.

### Estado Detached HEAD
```
main ──> C1 ── C2 ── C3
         ↑
       HEAD apunta directamente al Commit
```

Cuando hace Checkout de un Commit específico, HEAD apunta directamente a ese Commit en lugar de a un Branch. Está en estado "Detached HEAD".

### Qué significa esto

**Puede:**
- Ver archivos como estaban en ese Commit
- Ejecutar y probar el código antiguo
- Crear nuevos Branches desde este punto
- Explorar con seguridad sin afectar ningún Branch

**Pero:**
- Si hace Commits, no pertenecerán a ningún Branch
- Esos Commits pueden perderse si no crea un Branch
- No está "en" ningún Branch - está en un punto específico en el tiempo

## Hacer Checkout de un Commit

### Desde la Vista de Historial

1. Abra la pestaña **Historial**
2. Encuentre el Commit que desea ver
3. Clic derecho en el Commit
4. Seleccione **Checkout Commit**
5. Confirme si tiene cambios sin Commit

Sus archivos ahora coinciden con el estado de ese Commit.

### Indicador visual

En Detached HEAD:
- El panel de Branches muestra **"HEAD detached at [commit-hash]"**
- La barra de estado muestra el estado desacoplado
- El indicador de Branch actual muestra el hash del Commit en lugar del nombre del Branch

## Trabajar en Detached HEAD

### Actividades seguras

**Ver y probar**
- Leer archivos fuente
- Ejecutar la aplicación
- Ejecutar tests
- Verificar si existe una característica
- Verificar si un bug está presente

Estas son completamente seguras - solo está explorando.

### Hacer cambios

**Si quiere hacer cambios:**

1. **Cree un Branch primero** antes de hacer Commit:
   ```
   Clic derecho en Commit actual → Crear Branch
   ```

2. **O** haga cambios y Commits, luego cree un Branch antes de cambiar:
   ```
   Después de hacer Commit, crear Branch: Git → Crear Branch
   ```

**¿Por qué?** Los Commits hechos en Detached HEAD no están en ningún Branch. Si cambia sin crear un Branch, esos Commits se vuelven inalcanzables y serán eliminados por garbage-collection después de ~30 días.

## Volver a un Branch

### Hacer Checkout de cualquier Branch

1. Abra el panel de **Branches**
2. Doble clic en cualquier Branch (usualmente `main`)
3. Sus archivos se actualizan al último Commit de ese Branch
4. Ya no está en Detached HEAD

### Si hizo Commits

Si hizo Commits mientras estaba en Detached HEAD:

**Opción 1: Crear un Branch**
```
1. Antes de dejar Detached HEAD
2. Git → Crear Branch o clic derecho en el panel de Branches
3. Nombrar el Branch (ej. "resultados-experimento")
4. El Branch se crea en su posición actual
5. Sus Commits ahora están guardados en ese Branch
```

**Opción 2: Hacer Merge en Branch existente**
```
1. Anotar el hash del Commit (mostrado en la barra de estado)
2. Checkout del Branch destino (ej. main)
3. Git → Cherry-Pick → Ingresar el hash del Commit
4. Los cambios se aplican a su Branch
```

**Opción 3: Descartar los Commits**
```
1. Simplemente haga Checkout de cualquier Branch
2. Git advierte: "Está dejando Detached HEAD con trabajo sin Commit"
3. Confirmar para descartar
4. Los Commits se abandonan (pero son recuperables via reflog durante ~30 días)
```

## Crear un Branch desde un Commit

Esta es una de las aplicaciones más útiles de Checkout de Commit.

### Flujo de trabajo

1. **Encuentre el Commit** en la vista de Historial
2. **Haga Checkout del Commit**
3. **Cree un nuevo Branch** desde este punto:
   ```
   Clic derecho en panel de Branches → Crear Branch
   Ingresar nombre: "hotfix-v2.0" o "feature-from-old-base"
   ```
4. **Haga sus cambios** en el nuevo Branch
5. **Haga Commit normalmente** - ahora está en un Branch regular

### Casos de uso

**Hotfix para release antiguo**
```
1. Checkout del Commit del release v2.0
2. Crear Branch "hotfix-2.0.1"
3. Corregir el bug
4. Commit y Tag como v2.0.1
5. Cherry-pick del fix a main si es necesario
```

**Característica basada en código antiguo**
```
1. Checkout del Commit antes del refactor importante
2. Crear Branch "feature-old-api"
3. Implementar característica usando arquitectura antigua
4. Hacer Merge o mantener separado para soporte legacy
```

## Seguridad y cambios sin Commit

### Advertencia de cambios sin Commit

Si intenta hacer Checkout de un Commit mientras tiene cambios sin Commit:

**Si los cambios serían sobrescritos:**
- Git previene el Checkout
- Advertencia: "Sus cambios locales serían sobrescritos"
- Debe hacer **Commit**, **Stash**, o **descartar** los cambios primero

**Si los cambios no entran en conflicto:**
- El Checkout procede
- Sus cambios sin Commit vienen con usted
- Aparecen como modificaciones en el Commit antiguo

### Mejor práctica

Antes de hacer Checkout de Commits:
1. **Haga Commit** de sus cambios, o
2. **Guarde en Stash** sus cambios, o
3. **Asegúrese de que el directorio de trabajo esté limpio**

Esto previene confusión y posible pérdida de datos.

## Flujos de trabajo comunes

### Verificar que bug existe en versión antigua

```
1. Checkout del Commit de antes del fix sospechoso
2. Ejecutar tests o reproducir escenario del bug
3. Confirmar que el bug existe (o no)
4. Checkout del Branch main para volver
5. Documentar hallazgos
```

### Explorar implementación histórica

```
1. Encontrar Commit relevante en el historial
2. Checkout del Commit
3. Leer archivos fuente
4. Tomar notas o copiar patrones útiles
5. Checkout del Branch actual
6. Aplicar aprendizajes al código actual
```

### Bisect para encontrar introducción de bug

```
1. Checkout de Commit antiguo (conocido que funciona)
2. Probar - funciona ✓
3. Checkout del Commit a mitad de camino
4. Probar - roto ✗
5. Reducir rango
6. Encontrar el Commit exacto que introdujo el bug
7. Checkout de main
8. Corregir el bug con contexto
```

### Rescatar código de versión antigua

```
1. Checkout del Commit con el código que necesita
2. Copiar el código/archivos relevantes
3. Checkout de main
4. Pegar e integrar código rescatado
5. Adaptar al codebase actual
```

## Checkout vs. otras operaciones

### Checkout de Commit vs. Reset

| Operación | Cambia puntero de Branch | Afecta historial | Seguro para Branches compartidos |
|-----------|-------------------------|------------------|----------------------------------|
| **Checkout** | No (Detached HEAD) | No | Sí ✓ |
| **Reset** | Sí (mueve Branch) | Sí | No ✗ |

**Checkout** es solo visualización para Branches - no cambia ningún puntero de Branch. **Reset** reescribe el historial moviendo Branches.

### Checkout de Commit vs. Checkout de Branch

| Operación | Resultado | Uso típico |
|-----------|-----------|------------|
| **Checkout de Commit** | Detached HEAD | Ver historial |
| **Checkout de Branch** | En Branch | Trabajo regular |

**Checkout de Commit** es para explorar. **Checkout de Branch** es para hacer trabajo.

## Entender los mensajes de advertencia

### "HEAD is now at [commit-hash]"

Esto es normal al entrar en Detached HEAD. Le informa dónde apunta HEAD.

### "You are in 'detached HEAD' state"

Recordatorio de Git de que está viendo un Commit específico, no está en un Branch. El mensaje incluye instrucciones para crear un Branch si es necesario.

### "Warning: you are leaving [commits] behind"

Hizo Commits en Detached HEAD y está cambiando sin crear un Branch. Esos Commits se perderán a menos que cree un Branch primero.

## Mejores prácticas

### Use para solo visualización

Detached HEAD es perfecto para exploración de solo lectura. Para hacer cambios, cree un Branch primero.

### Cree Branch si hace cambios

Si se da cuenta de que quiere mantener el trabajo hecho en Detached HEAD:
1. Cree un Branch inmediatamente
2. No confíe en recordar crearlo después

### Anote los hashes de Commit

Cuando investiga problemas, anote los hashes de Commit de los que hace Checkout. Esto ayuda a documentar su proceso de investigación.

### Vuelva a un Branch cuando termine

No deje su Repository en estado Detached HEAD. Siempre haga Checkout de un Branch antes de cerrar PyGitMerge.

### Use nombres de Branch descriptivos

Cuando cree Branches desde Commits antiguos, use nombres que expliquen por qué:
- `hotfix-v1.2-login-bug`
- `feature-from-stable-api`
- `investigation-crash-march-2023`

## Avanzado: Commits en Detached HEAD

Si accidentalmente hizo Commits en Detached HEAD y cambió:

### Recuperación

1. **Encontrar el hash del Commit:**
   ```bash
   git reflog
   ```
   Busque entradas mostrando sus Commits de Detached HEAD

2. **Crear un Branch apuntando a él:**
   ```
   Clic derecho en historial (si es visible) → Crear Branch
   O: Git → Crear Branch → Ingresar hash del Commit
   ```

3. **O hacer cherry-pick de Commits específicos:**
   ```
   Checkout del Branch destino
   Clic derecho en Commit perdido → Cherry-Pick
   ```

Los Commits permanecen en la base de datos de objetos de Git durante ~30 días incluso si no están en ningún Branch.

## Solución de problemas

### "Cannot checkout: uncommitted changes"

Tiene cambios locales que serían sobrescritos:
- **Haga Commit** de ellos primero
- **Guarde en Stash** temporalmente
- **Descarte** si no los necesita

### "Advertencia de Detached HEAD en cada acción"

Esto es normal - Git le recuerda frecuentemente porque es un estado inusual. Cree un Branch o haga Checkout de un Branch para detener las advertencias.

### "Commits perdidos después de dejar Detached HEAD"

Los Commits hechos en Detached HEAD sin crear un Branch no se pierden inmediatamente:
- Use `git reflog` para encontrarlos
- Cree un Branch apuntando al Commit
- O haga cherry-pick a un Branch

### "No puedo hacer Push en Detached HEAD"

No puede hacer Push porque HEAD no apunta a un Branch:
1. Cree un Branch primero
2. Luego haga Push del Branch normalmente

## Atajos de teclado

| Acción | Atajo |
|--------|-------|
| Checkout de Commit | Clic derecho en Historial → Checkout |
| Crear Branch | `Ctrl+Shift+B` |
| Volver a Main | Doble clic en `main` en panel de Branches |

## Próximos pasos

- Aprenda sobre [Reset](reset.md) para mover punteros de Branch
- Entienda [Branches](branches.md) para crear y gestionar Branches
- Explore la [Vista de historial](history.md) para navegar Commits
- Lea sobre [Cherry-pick](history.md#cherry-pick) para aplicar Commits específicos
