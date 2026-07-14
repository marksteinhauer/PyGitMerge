# Glosario de Git

Este glosario explica todos los términos importantes de Git en palabras sencillas.

---

## A

### Ahead/Behind
Muestra cuántos Commits su Branch local está adelante (ahead) o atrás (behind) del Remote-Branch. En PyGitMerge lo ve en la barra de estado como `↑3 ↓2` (3 adelante, 2 atrás).

---

## B

### Branch
Una línea de desarrollo independiente. Los Branches le permiten trabajar en funcionalidades sin afectar el código principal. Técnicamente, un Branch es solo un puntero a un Commit.

**En PyGitMerge:** Panel de Branches en el lado izquierdo

**Véase también:** [Entender Branches](concepts/branches.md), [Gestión de Branches](features/branches.md)

### Bugfix-Branch
Un Branch que se crea para corregir un error. Convención: `bugfix/JIRA-123-button-color`

---

## C

### Cherry-Pick
Copiar un único Commit a otro Branch. Útil cuando solo necesita un cambio específico, no todo el Branch.

**En PyGitMerge:** Clic derecho en Commit > Cherry-pick

### Checkout
El cambio a otro Branch o Commit. Actualiza su Working Directory al estado del destino.

**En PyGitMerge:** Doble clic en Branch, o clic derecho > Checkout

### Clone
Crear una copia local de un Remote-Repository incluyendo el historial completo.

**En PyGitMerge:** File > Clone Repository (`Ctrl+Shift+C`)

### Commit
Una instantánea de sus archivos en un momento específico. Cada Commit tiene un ID único (SHA), un autor, una fecha y un mensaje.

**En PyGitMerge:** Pestaña Changes > Botón Commit

**Véase también:** [Entender Commits](concepts/commits.md)

### Commit-Message
La descripción que le da a un Commit. Debe explicar POR QUÉ se cambió algo, no solo QUÉ.

**Mejor práctica:** Primera línea máx. 50 caracteres, usar imperativo ("Add feature" no "Added feature")

### Conflict
Véase [Merge-Konflikt](#merge-konflikt)

---

## D

### Detached HEAD
Un estado en el que HEAD apunta directamente a un Commit, no a un Branch. **¡Atención:** ¡Los Commits en este estado pueden perderse!

**En PyGitMerge:** La barra de estado muestra "HEAD detached"

**Solución:** Crear Branch para asegurar el trabajo

### Diff
Las diferencias entre dos versiones de un archivo o entre Commits.

**En PyGitMerge:** Pestaña History > Seleccionar Commit > Doble clic en archivo

---

## F

### Fast-Forward
Un Merge sin Merge-Commit. Ocurre cuando el Branch objetivo no tiene Commits propios desde que el Feature-Branch se bifurcó.

### Feature-Branch
Un Branch que se crea para desarrollar una nueva funcionalidad. Convención: `feature/JIRA-123-user-login`

### Fetch
Descarga nuevos Commits del Remote, pero no cambia nada en sus Branches locales. Más seguro que Pull.

**En PyGitMerge:** Toolbar > Botón Fetch

### Fixup
Una opción de Commit en Interactive Rebase. Combina el Commit con el anterior, pero descarta el Commit-Message.

---

## G

### Git
Un sistema de control de versiones distribuido que rastrea cambios en archivos y permite la colaboración.

### GitFlow
Un workflow de Git estructurado con tipos de Branch definidos (main, develop, feature, release, hotfix). Bueno para equipos con ciclos de release.

**Véase también:** [Workflows](best-practices/workflows/)

### GitHub Flow
Un workflow de Git simple con solo main y Feature-Branches. Ideal para Continuous Deployment.

---

## H

### HEAD
Un puntero especial que indica dónde se encuentra actualmente en el historial de Git. Normalmente HEAD apunta a un Branch.

**Importante:** HEAD NO es automáticamente el Commit más reciente - es donde USTED está actualmente.

### Hotfix-Branch
Un Branch para errores críticos en producción. Se bifurca directamente desde main. Convención: `hotfix/critical-security-fix`

---

## I

### Index
Véase [Staging Area](#staging-area)

### Interactive Rebase
Permite editar Commits posteriormente: combinar, renombrar, eliminar, reordenar.

**En PyGitMerge:** Clic derecho en Commit > Interactive Rebase

**¡Atención:** ¡Solo usar en Commits locales que no han sido pusheados!

---

## M

### Main
El Branch principal de un Repository. Típicamente contiene el código estable y listo para producción. Anteriormente llamado "master".

### Master
El nombre antiguo para el Branch principal. Desde 2020 muchos proyectos usan "main" en su lugar.

### Merge
La combinación de dos Branches. Crea un Merge-Commit que tiene ambos Branches como padres.

**En PyGitMerge:** Git Menu > Merge, o clic derecho en Branch > Merge into...

**Véase también:** [Entender Merging](concepts/merging.md)

### Merge-Commit
Un Commit especial que se crea al hacer Merge y tiene dos padres.

### Merge-Konflikt
Ocurre cuando dos Branches modificaron el mismo lugar de manera diferente. Debe resolverse manualmente.

**En PyGitMerge:** Editor de Merge de 3 paneles con vista Left/Middle/Right

**Véase también:** [Resolver conflictos](concepts/conflicts.md)

---

## O

### Origin
El nombre convencional para el Remote principal (el Repository desde el que se clonó).

---

## P

### Pick
Una opción de Commit en Interactive Rebase. Mantiene el Commit sin cambios.

### Pull
Descarga Commits del Remote y los hace Merge automáticamente. Combinación de Fetch + Merge.

**En PyGitMerge:** Toolbar > Botón Pull (`Ctrl+Shift+L`)

### Push
Sube Commits locales al Remote.

**En PyGitMerge:** Toolbar > Botón Push (`Ctrl+Shift+P`)

---

## R

### Rebase
Transplanta Commits a una nueva base. Crea un historial lineal, pero cambia los IDs de Commit.

**En PyGitMerge:** Git Menu > Rebase, o clic derecho en Branch > Rebase

**Regla de oro:** ¡Nunca reescribir historial público!

**Véase también:** [Entender Rebasing](concepts/rebasing.md), [Merge vs. Rebase](best-practices/merge-vs-rebase.md)

### Release-Branch
Un Branch para preparar un release. Convención: `release/1.2.0`

### Remote
Un Repository remoto en un servidor (GitHub, GitLab, etc.).

**En PyGitMerge:** Diálogo de gestión de Remotes

### Repository
Una carpeta de proyecto gestionada por Git, incluyendo todos los archivos y el historial completo.

**Véase también:** [Entender Repositories](concepts/repositories.md)

### Reset
Restablece el Branch actual a un Commit anterior.

- **Soft Reset:** Mantiene cambios en la Staging Area
- **Hard Reset:** Descarta todos los cambios

### Reword
Una opción de Commit en Interactive Rebase. Solo cambia el Commit-Message.

---

## S

### SHA
El ID único de 40 caracteres de un Commit. A menudo solo se muestran los primeros 7 caracteres.

**Ejemplo:** `a1b2c3d`

### Squash
Combinar varios Commits en uno. Útil para tener un historial limpio.

**En PyGitMerge:** Interactive Rebase > Squash

### Stage / Staging
Agregar cambios a la Staging Area para el próximo Commit.

**En PyGitMerge:** Pestaña Changes > Botón + o Checkbox

### Staging Area
El área intermedia entre Working Directory y Repository. Aquí reúne cambios para el próximo Commit.

**En PyGitMerge:** Pestaña Changes > Área "Staged Changes"

### Stash
Guarda cambios no commiteados temporalmente y restablece el Working Directory. Perfecto para cambios rápidos de Branch.

**En PyGitMerge:** Git Menu > Stash (`Ctrl+Shift+S`)

**Véase también:** [Usar Stash](features/stash.md)

---

## T

### Tag
Un puntero con nombre a un Commit específico. Típicamente usado para releases (v1.0.0).

**En PyGitMerge:** Panel Tags, o clic derecho > Create Tag

**Véase también:** [Usar Tags](features/tags.md)

### Tracking Branch
El Remote-Branch que su Branch local "sigue". Determina hacia dónde va Push/Pull.

### Trunk-Based Development
Un workflow de Git donde todos los desarrolladores trabajan directamente en main. Requiere Feature Flags y excelente CI/CD.

---

## U

### Unstage
Quitar cambios de la Staging Area (de vuelta al Working Directory).

**En PyGitMerge:** Pestaña Changes > Botón - en archivo stageado

### Upstream
Véase [Tracking Branch](#tracking-branch)

---

## W

### Working Directory
La carpeta en su disco duro donde trabaja. Git compara esto con el último Commit para detectar cambios.

**En PyGitMerge:** Pestaña Files

---

## Recursos adicionales

- [Conceptos de Git](concepts/)
- [Mejores prácticas](best-practices/)
- [Tutoriales](tutorial/)
- [Solución de problemas](troubleshooting/)
