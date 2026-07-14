# Tutorial de PyGitMerge

¡Bienvenido al tutorial de PyGitMerge! Esta guía le llevará a través de todas las operaciones esenciales de Git usando nuestra interfaz gráfica.

> **Nota:** Este tutorial fue generado automáticamente con capturas de pantalla reales de PyGitMerge. Si algo se ve diferente en su versión, la interfaz puede haber sido actualizada.

## Lo que aprenderá

Al final de este tutorial, sabrá cómo:

- [Abrir un Repository](#1-abrir-un-repository)
- [Entender la interfaz](#2-entender-la-interfaz)
- [Crear su primer Commit](#3-crear-su-primer-commit)
- [Trabajar con Branches](#4-trabajar-con-branches)
- [Hacer cambios en un Branch](#5-hacer-cambios-en-un-branch)
- [Hacer Merge de Branches](#6-hacer-merge-de-branches)
- [Resolver conflictos de Merge](#7-resolver-conflictos-de-merge)
- [Hacer Rebase](#8-hacer-rebase)
- [Trabajar con Tags](#9-trabajar-con-tags)
- [Usar Stash](#10-usar-stash)
- [Explorar el historial](#11-explorar-el-historial)
- [Resumen](#12-resumen)

## Requisitos previos

- PyGitMerge instalado y ejecutándose
- Comprensión básica de qué es Git (ver [¿Qué es Git?](../concepts/what-is-git.md))

---

## 1. Abrir un Repository

El primer paso es abrir un repositorio Git en PyGitMerge. Puede abrir un repositorio existente o clonar uno desde una URL remota.

### Paso 1: Iniciar PyGitMerge

Cuando abre PyGitMerge por primera vez, verá una ventana vacía. Para abrir un repositorio, vaya a **Archivo → Abrir Repository** o presione **Ctrl+O**.

![Iniciar PyGitMerge](images/01_empty_window.png)

### Paso 2: Repository abierto

Después de seleccionar la carpeta de su repositorio, PyGitMerge carga el repositorio. El título de la ventana muestra el nombre del repositorio, y puede ver sus branches en el panel izquierdo.

![Repository abierto](images/02_repository_opened.png)

> **Consejos:**
> - Los repositories recientes aparecen en Archivo → Recientes
> - También puede arrastrar y soltar una carpeta en la ventana


## 2. Entender la interfaz

Exploremos la interfaz de PyGitMerge. Entender estas áreas le ayudará a trabajar eficientemente con Git.

### Paso 1: Áreas de la ventana principal

La ventana de PyGitMerge está dividida en varias áreas:

1. **Barra de menú** - Acceso a todas las funciones y configuraciones
2. **Barra de herramientas** - Acceso rápido a acciones comunes (Fetch, Pull, Push, etc.)
3. **Panel de Branches** - Ver y gestionar branches y tags
4. **Área de contenido principal** - Muestra Cambios, Archivos o Historial según la pestaña seleccionada
5. **Barra de estado** - Muestra el branch actual y el estado del repositorio

![Áreas de la ventana principal](images/03_ui_overview.png)

### Paso 2: Pestaña Cambios

La pestaña **Cambios** muestra los archivos modificados en su directorio de trabajo. Aquí es donde hace stage de archivos y crea commits. Actualmente está vacía porque aún no hemos hecho ningún cambio.

![Pestaña Cambios](images/04_changes_tab.png)

### Paso 3: Pestaña Historial

La pestaña **Historial** muestra todos los commits en el repositorio. Puede ver el mensaje del commit, autor y fecha para cada commit. Haga clic en un commit para ver sus detalles y archivos modificados.

![Pestaña Historial](images/05_history_tab.png)

> **Consejos:**
> - Haga doble clic en un archivo en los detalles del commit para ver el diff
> - Clic derecho en un commit para opciones como Cherry-pick o Revert


## 3. Crear su primer Commit

Un commit es una instantánea de su proyecto en un momento específico. Creemos un nuevo archivo y hagamos commit al repositorio.

### Paso 1: Nuevo archivo detectado

Después de crear `hello.py`, PyGitMerge lo detecta como un nuevo archivo sin seguimiento. El archivo aparece en la sección **Cambios sin stage** con un indicador verde 'A' (de Added).

![Nuevo archivo detectado](images/06_new_file_unstaged.png)

### Paso 2: Hacer stage del archivo

Haga clic en el botón **+** junto al archivo (o selecciónelo y presione **Ctrl+A**) para hacer stage. Los archivos con stage se mueven a la sección **Cambios con stage** y se incluirán en el próximo commit.

![Hacer stage del archivo](images/07_file_staged.png)

> **Consejos:**
> - Puede hacer stage de todos los archivos a la vez con el botón 'Stage All'
> - Haga doble clic en un archivo para ver qué cambió

### Paso 3: Commit creado

Después de introducir un mensaje de commit y hacer clic en **Commit**, sus cambios se guardan. La pestaña Historial ahora muestra su nuevo commit en la parte superior.

![Commit creado](images/08_commit_created.png)

> **Consejos:**
> - Escriba mensajes de commit significativos que describan POR QUÉ hizo el cambio
> - La primera línea debe ser un resumen corto (50 caracteres o menos)


## 4. Trabajar con Branches

Los branches le permiten trabajar en diferentes funcionalidades o correcciones de forma aislada. El branch principal (normalmente llamado 'main') contiene su código estable.

### Paso 1: Panel de Branches

El Panel de Branches a la izquierda muestra todos los branches locales y remotos. El branch actual está resaltado. Clic derecho para ver las acciones disponibles.

![Panel de Branches](images/09_branch_panel.png)

### Paso 2: Crear un nuevo Branch

Haga clic derecho en el Panel de Branches y seleccione **Crear Branch**. Introduzca un nombre descriptivo como `feature/add-goodbye`. El nuevo branch se crea y se hace checkout automáticamente.

![Crear un nuevo Branch](images/10_new_branch_created.png)

> **Consejos:**
> - Use prefijos como feature/, bugfix/, hotfix/ para organizar branches
> - Los nombres de branches no pueden contener espacios - use guiones en su lugar


## 5. Hacer cambios en un Branch

Ahora hagamos algunos cambios en nuestro branch de feature, luego volvamos a main y hagamos cambios diferentes allí.

### Paso 1: Commit en Branch de Feature

Hemos añadido `goodbye.py` y hecho commit a nuestro branch de feature. Este commit solo existe en el branch `feature/add-goodbye`.

![Commit en Branch de Feature](images/11_feature_branch_commit.png)

### Paso 2: Volver a Main

Haga doble clic en **main** en el Panel de Branches para cambiar de branch. ¡Observe que `goodbye.py` desaparece - solo existe en el branch de feature!

![Volver a Main](images/12_switched_to_main.png)

> **Consejos:**
> - Siempre haga commit o stash de sus cambios antes de cambiar de branch
> - PyGitMerge le advertirá si tiene cambios sin commit

### Paso 3: Cambios diferentes en Main

Hemos actualizado `main.py` en el branch main. Ahora los dos branches han divergido - cada uno tiene cambios que el otro no tiene.

![Cambios diferentes en Main](images/13_main_branch_commit.png)


## 6. Hacer Merge de Branches

Cuando su funcionalidad está completa, hace merge en el branch main. Esto combina los cambios de ambos branches.

### Paso 1: Iniciar el Merge

Asegúrese de estar en el branch **main** (el branch EN el que quiere hacer merge). Haga clic derecho en **feature/add-goodbye** y seleccione **Merge en main**.

![Iniciar el Merge](images/14_before_merge.png)

### Paso 2: Merge completado

¡El merge fue exitoso! El Historial ahora muestra el commit de merge, que combina ambos branches. Observe cómo el gráfico muestra los branches uniéndose.

![Merge completado](images/15_after_merge.png)

> **Consejos:**
> - El commit de merge tiene dos commits padre - uno de cada branch
> - Puede eliminar el branch de feature después del merge


## 7. Resolver conflictos de Merge

A veces Git no puede hacer merge automáticamente porque ambos branches modificaron las mismas líneas. Esto se llama un conflicto de merge.

### Paso 1: Cambios en conflicto

Hemos creado una situación donde ambos branches modificaron la función `greet()` en `utils.py` de forma diferente. Cuando intentemos hacer merge, Git no sabrá qué versión mantener.

![Cambios en conflicto](images/16_before_conflict_merge.png)

### Paso 2: Conflicto detectado

PyGitMerge muestra el archivo en conflicto en la pestaña Cambios con un indicador especial de conflicto. El archivo contiene marcadores de conflicto que muestran ambas versiones del código en conflicto.

![Conflicto detectado](images/17_merge_conflict_detected.png)

### Paso 3: Resolver el conflicto

Para resolver el conflicto:

1. Haga doble clic en el archivo en conflicto para abrir el **Editor de Merge**
2. El editor muestra tres paneles: **Ours** (main), **Base** (ancestro común) y **Theirs** (feature)
3. Elija qué cambios mantener usando los botones **Accept**
4. O edite el resultado manualmente en el panel inferior
5. Haga clic en **Guardar** cuando termine

![Resolver el conflicto](images/18_conflict_in_changes.png)

> **Consejos:**
> - Use atajos de teclado: Alt+1 (Ours), Alt+2 (Theirs), Alt+3 (Both)
> - Alt+Up/Down navega entre conflictos

### Paso 4: Conflicto resuelto

Después de resolver todos los conflictos y hacer commit, el merge está completo. El Historial muestra el commit de merge, y los cambios de ambos branches están ahora combinados en main.

![Conflicto resuelto](images/19_conflict_resolved.png)


## 8. Hacer Rebase

Rebase es una alternativa a merge que crea un historial lineal. 'Reproduce' sus commits sobre otro branch.

### Paso 1: Antes del Rebase

Tenemos un branch de feature con dos commits. Queremos hacer rebase sobre main para crear un historial más limpio y lineal.

![Antes del Rebase](images/20_before_rebase.png)

### Paso 2: Iniciar Rebase

Haga clic derecho en el branch destino (main) y seleccione **Rebase del actual sobre este**. Esto reproducirá los commits de su branch de feature sobre main.

![Iniciar Rebase](images/21_rebase_menu.png)

> **Consejos:**
> - Nunca haga rebase de commits que ya se han enviado a un remote compartido
> - Rebase crea nuevos hashes de commit - los commits se recrean

### Paso 3: Rebase completado

Después del rebase, los commits aparecen como si se hubieran hecho directamente en main. Esto crea un historial más limpio y lineal sin commits de merge.

![Rebase completado](images/22_after_rebase.png)


## 9. Trabajar con Tags

Los tags marcan puntos específicos en el historial, típicamente usados para versiones de release como v1.0.0 o v2.1.0.

### Paso 1: Tags en el Panel de Branches

Los tags aparecen en el Panel de Branches debajo de los branches. Clic derecho para crear un nuevo tag o gestionar los existentes.

![Tags en el Panel de Branches](images/23_tags_section.png)

### Paso 2: Crear un Tag

Haga clic derecho en la sección de Tags y seleccione **Crear Tag**. Introduzca un nombre (como `v1.0.0`) y opcionalmente un mensaje. El tag ahora aparece en la lista.

![Crear un Tag](images/24_tag_created.png)

> **Consejos:**
> - Use versionado semántico: MAJOR.MINOR.PATCH
> - Los tags anotados (con mensajes) se recomiendan para releases


## 10. Usar Stash

Stash le permite guardar temporalmente cambios sin commit, cambiar de branch para hacer otra cosa, y luego volver y restaurar su trabajo.

### Paso 1: Cambios sin commit

Está trabajando en algo pero necesita cambiar de branch urgentemente. No quiere hacer commit de trabajo sin terminar, pero tampoco quiere perderlo.

![Cambios sin commit](images/25_uncommitted_changes.png)

### Paso 2: Hacer Stash de sus cambios

Vaya a **Git → Stash** (o presione **Ctrl+Shift+S**). Introduzca un mensaje opcional describiendo en qué estaba trabajando, luego haga clic en **Stash**.

![Hacer Stash de sus cambios](images/26_stash_menu.png)

### Paso 3: Cambios guardados en Stash

Su directorio de trabajo ahora está limpio - los cambios están guardados de forma segura en el stash. Ahora puede cambiar de branch libremente.

![Cambios guardados en Stash](images/27_after_stash.png)

> **Consejos:**
> - Puede tener múltiples stashes
> - Use 'Stash → Apply' para restaurar cambios manteniendo el stash
> - Use 'Stash → Pop' para restaurar y eliminar el stash


## 11. Explorar el historial

La vista de Historial le permite navegar por todos los commits, comparar cambios y entender cómo evolucionó su proyecto.

### Paso 1: Navegar por Commits

La pestaña Historial muestra todos los commits con su mensaje, autor y fecha. Haga clic en un commit para ver detalles y los archivos que cambiaron.

![Navegar por Commits](images/28_history_overview.png)

### Paso 2: Ver detalles del Commit

Cuando selecciona un commit, el panel de detalles muestra el mensaje completo del commit, información del autor y una lista de todos los archivos modificados.

![Ver detalles del Commit](images/29_commit_details.png)

> **Consejos:**
> - Haga doble clic en un archivo para ver el diff
> - Clic derecho en un commit para acciones como Cherry-pick o Revert

### Paso 3: Comparar Commits

Para comparar dos commits, seleccione ambos con **Ctrl+Click**, luego clic derecho y elija **Comparar**. Esto muestra todas las diferencias entre esos dos puntos.

![Comparar Commits](images/30_compare_commits.png)


## 12. Resumen

¡Felicitaciones! Ha aprendido las operaciones esenciales de Git con PyGitMerge.

### Paso 1: Lo que ha aprendido

En este tutorial, ha aprendido cómo:

- **Abrir repositories** y navegar por la interfaz
- **Crear commits** haciendo stage y commit de cambios
- **Trabajar con branches** - crear, cambiar y eliminar
- **Hacer merge de branches** y resolver conflictos
- **Usar rebase** para un historial más limpio
- **Crear tags** para releases
- **Usar stash** para guardar trabajo temporalmente
- **Explorar el historial** y comparar commits

¡Siga practicando estas habilidades y Git se volverá natural!

![Lo que ha aprendido](images/31_final_state.png)


---

## Próximos pasos

¡Felicitaciones! Ha completado el tutorial de PyGitMerge. Aquí hay algunos recursos para continuar aprendiendo:

- [Atajos de Teclado](../keyboard-shortcuts.md) - Acelere su flujo de trabajo
- [Gestión de Branches](../features/branches.md) - Branching avanzado
- [Editor de Merge](../features/merge-editor.md) - Detalles de resolución de conflictos

*¡Feliz programación con PyGitMerge!*
