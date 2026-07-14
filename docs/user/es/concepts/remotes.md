# Repositories Remotos

Un **Remote** es una copia de su Repository alojada en un servidor. Los Remotes permiten respaldo, colaboración y compartir su trabajo con otros.

## Servicios populares de hosting remoto

- **GitHub** - El más popular, propiedad de Microsoft
- **GitLab** - Opción de código abierto, auto-hospedable
- **Bitbucket** - Oferta de Atlassian, se integra con Jira
- **Azure DevOps** - Solución empresarial de Microsoft

Todos funcionan de manera similar con PyGitMerge.

## Entender los Remotes

### Origin
Cuando clona un Repository, Git crea automáticamente un Remote llamado `origin` que apunta a donde clonó.

### Branches remotos
Los Branches que existen en el Remote se muestran como `origin/branch-name` en PyGitMerge. Estas son referencias de solo lectura - no puede hacer Commit directamente en ellos.

### Branches de seguimiento
Un Branch local puede "seguir" un Branch remoto. Esto crea una relación:
- `main` sigue a `origin/main`
- `feature` sigue a `origin/feature`

Al seguir, Git sabe a dónde hacer Push y de dónde hacer Pull.

## Operaciones clave

### Fetch
**Descarga** actualizaciones del Remote pero no las aplica.

- Le muestra qué hay de nuevo en el Remote
- Sus archivos de trabajo no cambian
- Los Branches remotos se actualizan

Use: **Git → Fetch** (`Ctrl+Shift+F`)

### Pull
**Descarga Y aplica** actualizaciones del Remote.

- Obtiene nuevos Commits
- Los hace Merge en su Branch actual
- Sus archivos de trabajo se actualizan

Use: **Git → Pull** (`Ctrl+Shift+L`)

### Push
**Sube** sus Commits al Remote.

- Envía sus nuevos Commits al servidor
- Otros ahora pueden ver su trabajo
- El Branch remoto se mueve a su último Commit

Use: **Git → Push** (`Ctrl+Shift+P`)

## Trabajar con Remotes en PyGitMerge

### Ver Branches remotos
En la barra lateral, expanda la sección **Remotes** para ver:
- Nombres de Remotes (normalmente solo `origin`)
- Branches en cada Remote

### Hacer Pull de actualizaciones

1. Asegúrese de estar en el Branch que desea actualizar
2. **Git → Pull** o `Ctrl+Shift+L`
3. Si hay conflictos, resuélvalos en el Merge Editor
4. Haga Commit del Merge si es necesario

### Hacer Push de su trabajo

1. Haga algunos Commits en su Branch local
2. **Git → Push** o `Ctrl+Shift+P`
3. Ingrese credenciales si se le solicita
4. Sus Commits ahora están en el Remote

### Crear un Branch remoto

Cuando hace Push de un Branch local que no existe en el Remote:
1. Git crea el Branch remoto
2. Configura el seguimiento automáticamente
3. Otros ahora pueden ver y hacer Pull de su Branch

### Eliminar un Branch remoto

1. Clic derecho en el Branch remoto
2. Seleccione **Eliminar Branch Remoto**
3. Confirme la eliminación

> **Advertencia:** Esto elimina el Branch del servidor. Los miembros del equipo pueden aún tener copias locales.

## Flujos de trabajo comunes

### Obtener últimos cambios

```
Fetch (ver qué hay de nuevo) → Revisar → Pull (si es seguro)
```

O simplemente haga Pull directamente si confía en los cambios entrantes.

### Compartir su trabajo

```
Commit → Pull (obtener lo último) → Resolver conflictos si hay → Push
```

Siempre haga Pull antes de Push para evitar rechazo.

### Comenzar trabajo en un Branch remoto

1. Haga Fetch para obtener la lista de Branches más reciente
2. Encuentre el Branch bajo Remotes
3. Doble clic para hacer Checkout localmente

## Solución de problemas

### Push rechazado

**Causa:** El Remote tiene Commits que usted no tiene.

**Solución:**
1. Haga Pull primero para obtener los Commits del Remote
2. Resuelva cualquier conflicto
3. Haga Push de nuevo

### Autenticación fallida

**Causa:** Credenciales inválidas o token expirado.

**Solución:**
1. Verifique su nombre de usuario/contraseña o token
2. Usuarios de GitHub: Use personal access token, no contraseña
3. Verifique si se requiere 2FA

### Sin Branch de seguimiento

**Causa:** El Branch local no está conectado a un Branch remoto.

**Solución:**
1. Haga Push con flag `--set-upstream` (PyGitMerge lo hace automáticamente en el primer Push)
2. O configure el seguimiento manualmente en los ajustes del Branch

## Mejores prácticas

### Hacer Pull antes de comenzar a trabajar
Obtenga los últimos cambios antes de hacer modificaciones.

### Hacer Push frecuentemente
No acumule demasiados Commits locales. Haga Push regularmente para respaldo y visibilidad.

### Usar nombres de Branch significativos
Los Branches remotos son visibles para todos. Use nombres descriptivos.

### No hacer Force Push en Branches compartidos
El Force Push reescribe el historial y puede causar problemas para otros. Solo hágalo en sus propios Feature Branches.

## Próximos pasos

- Configure [Autenticación](../features/authentication.md) para su Remote
- Aprenda sobre [Branches](branches.md) y seguimiento remoto
- Explore [Merging](merging.md) después de hacer Pull de cambios
