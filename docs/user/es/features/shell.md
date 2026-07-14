# Git Shell

La **Git Shell** es una consola de terminal integrada con sensación real de Bash. Ofrece acceso directo a comandos de Git con Tab-Completion, historial y comandos integrados.

## Abrir Shell

- **Menú**: Ver → Shell
- **Atajo de teclado**: `Ctrl+Shift+T`
- **Pestaña**: Clic en la pestaña ">_ Shell" en el panel inferior

## Resumen

```
┌─────────────────────────────────────────────────────────────────────┐
│ [📋 Git Commands] [>_ Shell]                                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ~/PyGitMerge (main) $ git status                                   │
│  On branch main                                                     │
│  Changes not staged for commit:                                     │
│          modified:   src/auth.py                                    │
│          modified:   src/user.py                                    │
│                                                                     │
│  Untracked files:                                                   │
│          docs/README.md                                             │
│                                                                     │
│  ~/PyGitMerge (main *) $ █                                          │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## Propiedades

### Aspecto de terminal

- **Fondo negro** - Independiente del tema de la app
- **Fuente monoespaciada** - Consolas, Monaco, o Courier New
- **Colores ANSI** - Rojo para archivos eliminados, Verde para nuevos archivos, etc.
- **Cursor de bloque** - Como en un terminal real

### Prompt inteligente

El prompt muestra el estado actual:

```
~/RepoName (branch *+) $
```

**Componentes:**
- `~/RepoName` - Nombre del Repository (azul)
- `(branch)` - Branch actual (cyan)
- `*` - Cambios sin Commit (amarillo)
- `+` - Cambios con Stage (amarillo)
- `↑3` - 3 Commits ahead (amarillo)
- `↓2` - 2 Commits behind (amarillo)
- `$` - Prompt de comando

**Ejemplos:**
- `~/myapp (main) $` - Estado limpio en main
- `~/myapp (feature *) $` - Feature-Branch con cambios sin stage
- `~/myapp (main +) $` - Cambios con stage en main
- `~/myapp (main *+ ↑2) $` - Con stage + sin stage, 2 commits ahead

## Ejecutar comandos de Git

### Entrada directa

Escriba comandos de Git directamente después del prompt:

```bash
git status
git log --oneline
git checkout -b feature
git add .
git commit -m "Add feature"
git push origin main
```

**Nota:** El prefijo `git` es opcional para subcomandos conocidos:
```bash
status       # Se convierte en: git status
checkout main  # Se convierte en: git checkout main
```

### Output con colores

Las salidas de Git se muestran automáticamente con colores:

- **Rojo** - Archivos eliminados, cambios sin stage
- **Verde** - Nuevos archivos, cambios con stage
- **Amarillo** - Archivos modificados
- **Azul** - Nombres de Branch
- **Cyan** - Commits, Tags

## Tab-Completion

Presione `Tab` para completado inteligente.

### Comandos de Git

```bash
git ch<TAB>           → git checkout
git sta<TAB>          → git status
git co<TAB>           → git commit
```

### Branches

```bash
git checkout ma<TAB>  → git checkout main
git merge fea<TAB>    → git merge feature-login
```

### Flags

```bash
git commit --<TAB>    → Muestra: --message, --amend, --all, ...
git log --one<TAB>    → git log --oneline
```

### Archivos

```bash
git add src/<TAB>     → Muestra archivos en src/
cat README<TAB>       → cat README.md
```

### Remotes

```bash
git push <TAB>        → Muestra: origin, upstream, ...
git fetch or<TAB>     → git fetch origin
```

### Múltiples coincidencias

Con múltiples coincidencias se abre un popup:

```bash
git checkout f<TAB>
┌──────────────────────────┐
│ feature-conflict         │
│ feature/logging-changes  │
│ feature/neuer-test       │
└──────────────────────────┘
```

Navegue con ↑/↓ y seleccione con Enter.

## Comandos integrados

La Shell soporta muchos comandos de shell nativamente:

### Sistema de archivos

| Comando | Descripción | Ejemplo |
|---------|-------------|---------|
| `ls [path]` | Listar archivos | `ls src/` |
| `ll [path]` | Listar detallado | `ll` |
| `cat <file>` | Mostrar contenido | `cat README.md` |
| `pwd` | Directorio actual | `pwd` |
| `cd <dir>` | Cambiar directorio | `cd src/` |
| `mkdir <dir>` | Crear directorio | `mkdir docs/` |
| `rmdir <dir>` | Eliminar directorio vacío | `rmdir tmp/` |
| `rm <file>` | Eliminar archivo | `rm test.txt` |
| `cp <src> <dst>` | Copiar archivo | `cp a.txt b.txt` |
| `mv <src> <dst>` | Mover archivo | `mv old.txt new.txt` |
| `touch <file>` | Crear archivo | `touch TODO.md` |

### Editor

| Comando | Descripción | Ejemplo |
|---------|-------------|---------|
| `vi <file>` | Abrir editor | `vi src/main.py` |
| `vim <file>` | Abrir editor | `vim README.md` |
| `nano <file>` | Abrir editor | `nano config.json` |

**Nota:** Abre un diálogo de editor gráfico, no vim en el terminal.

### Historial y Ayuda

| Comando | Descripción | Ejemplo |
|---------|-------------|---------|
| `history` | Mostrar historial de comandos | `history` |
| `history -c` | Limpiar historial | `history -c` |
| `aliases` | Mostrar Git Aliases | `aliases` |
| `help` | Mostrar ayuda | `help` |
| `clear` | Limpiar consola | `clear` |
| `echo <text>` | Imprimir texto | `echo "Hello"` |

### Comando cd - Seguridad

El comando `cd` está **restringido al Repository**:

```bash
cd src              ✓ Permitido - Subdirectorio
cd ..               ✓ Permitido - Atrás en el repo
cd                  ✓ Permitido - A la raíz del repo
cd -                ✓ Permitido - Directorio anterior
cd /home/other      ✗ BLOQUEADO - Fuera del repo
cd ../../..         ✗ BLOQUEADO - Dejaría el repo
```

**Error al intentar salir del repo:**
```
cd: Cannot leave repository directory
```

## Historial de comandos

### Navegación

- **↑** - Comando anterior
- **↓** - Comando siguiente
- **↑ repetido** - Navegar por todo el historial

El historial se guarda en `~/.pygitmerge/console_history` y persiste entre sesiones.

### Mostrar historial

```bash
history
```

Muestra todos los comandos con números:

```
   1  git status
   2  git add .
   3  git commit -m "Initial commit"
   4  git push origin main
```

### Limpiar historial

```bash
history -c
```

## Git Aliases

Los Aliases de `~/.gitconfig` se reconocen y ejecutan automáticamente.

### Mostrar Aliases

```bash
aliases
```

Muestra todos los Git Aliases configurados:

```
Git Aliases:
  co    → checkout
  ci    → commit
  st    → status
  br    → branch
  lg    → log --oneline --graph --decorate
```

### Usar Aliases

```bash
co main         # Se convierte en: git checkout main
ci -m "Fix"     # Se convierte en: git commit -m "Fix"
st              # Se convierte en: git status
```

## Atajos de teclado

| Tecla | Función |
|-------|---------|
| **↑ / ↓** | Navegar historial de comandos |
| **Tab** | Tab-Completion |
| **Enter** | Ejecutar comando |
| **Ctrl+L** | Limpiar consola (clear) |
| **Ctrl+C** | Cancelar entrada actual |
| **Home** | Cursor al final del prompt |
| **End** | Cursor al final de la línea |
| **Backspace** | Borrar (no más allá del prompt) |
| **Escape** | Cerrar popup de Completion |

## Ejemplos

### Flujo de trabajo básico

```bash
# Verificar estado
git status

# Crear Branch
git checkout -b feature/login

# Ver archivos
ls src/
cat src/auth.py

# Hacer cambios
vi src/auth.py
# (Se abre el editor)

# Hacer Commit
git add src/auth.py
git commit -m "Add login feature"

# Hacer Push
git push origin feature/login
```

### Con Tab-Completion

```bash
git che<TAB>out fea<TAB>     # → git checkout feature/login
git add s<TAB>auth<TAB>      # → git add src/auth.py
git pus<TAB> ori<TAB> fea<TAB>  # → git push origin feature/login
```

### Con Aliases

Aliases en `~/.gitconfig`:
```ini
[alias]
    co = checkout
    ci = commit
    st = status
    lg = log --oneline --graph --all
```

En la Shell:
```bash
co main          # checkout main
st               # status
lg               # log bonito
ci -m "Update"   # commit
```

### Usar editor

```bash
# Crear nuevo archivo y editar
touch TODO.md
vi TODO.md
# (Se abre el editor)

# Editar archivo existente
vim src/config.py
# (Se abre el editor)
```

### Navegación

```bash
# Cambiar a subdirectorio
cd src/
pwd                    # ~/myapp/src

# Listar archivos
ls
ll                     # detallado

# Volver a la raíz
cd
pwd                    # ~/myapp

# Al directorio anterior
cd -
pwd                    # ~/myapp/src
```

## Ventajas

### 🎓 Aprendizaje

- Aprenda comandos de Git escribiéndolos directamente
- Tab-Completion muestra opciones disponibles
- Transición más rápida a la línea de comandos después

### ⚡ Velocidad

- Más rápido que menús y botones
- Tab-Completion ahorra escritura
- El historial evita escribir repetidamente
- Sin movimientos de ratón necesarios

### 🔧 Flexibilidad

- Todos los comandos de Git disponibles (no solo los de la GUI)
- Combine comandos integrados con Git
- Use sus Git Aliases existentes

### 🎨 Familiaridad

- Se siente como Git Bash o Terminal
- Colores ANSI como de costumbre
- El prompt muestra estado del Branch como en la shell

## Consejos

- **Auto-Git-Prefix:** Comandos Git conocidos funcionan también sin prefijo `git`
- **Popup de Completion:** Con múltiples coincidencias aparece automáticamente un popup
- **Historial persistente:** Los comandos permanecen entre reinicios de la app
- **Seguridad cd:** No puede salir del Repository - sin operaciones `rm -rf` accidentales afuera
- **Diálogo de editor:** `vi/vim/nano` abren un editor gráfico, no la herramienta de terminal

## Limitaciones

- **Ligado al Repository:** La consola solo funciona cuando un Repository está abierto
- **Restricción cd:** No puede salir del Repository (característica de seguridad)
- **Sin piping:** Pipes de shell (`|`) y redirects (`>`) no son soportados
- **Sin variables:** Variables de shell (`$VAR`) no son soportadas
- **Sin scripting:** Loops, if/else, etc. no disponibles

## Nota sobre temas

La Shell tiene un **tema de terminal fijo** (fondo negro, texto claro), independiente del tema de la app elegido. Esto es intencional porque:

- Los terminales tienen un aspecto universal
- Los colores ANSI están optimizados para fondos oscuros
- Experiencia consistente en todos los temas

## Integración con GUI

La Shell está completamente integrada en la GUI:

- **Después de comandos:** Actualización automática de la Vista de Changes
- **Panel Git Commands:** Todos los comandos de Shell se registran
- **Diálogo de editor:** `vi/vim/nano` abren el editor gráfico
- **File Completion:** Conoce todos los archivos en el Repository

---

**Consejo:** ¡Para usuarios avanzados la Shell suele ser más rápida que la GUI. Use `Tab` y `↑` extensivamente!
