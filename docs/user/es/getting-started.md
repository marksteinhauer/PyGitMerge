# Primeros pasos con PyGitMerge

Esta guía le ayudará a configurar y utilizar PyGitMerge en pocos minutos.

## Abrir un Repository

### Opción 1: Abrir un Repository existente

1. Haga clic en **Archivo → Abrir Repository** (o presione `Ctrl+O`)
2. Navegue hasta una carpeta que contenga un repositorio Git
3. Haga clic en **Seleccionar carpeta**

El repositorio se cargará mostrando el estado actual de sus archivos.

### Opción 2: Clonar un Repository remoto

1. Haga clic en **Archivo → Clonar Repository**
2. Introduzca la URL del repositorio (ej. `https://github.com/user/repo.git`)
3. Elija dónde guardar el repositorio en su ordenador
4. Haga clic en **Clone**

### Opción 3: Inicializar un nuevo Repository

¿Comenzando un nuevo proyecto desde cero?

1. Haga clic en **Archivo → Inicializar Repository** (o presione `Ctrl+Shift+N`)
2. Seleccione una carpeta vacía (o una carpeta de proyecto existente)
3. Haga clic en **Seleccionar carpeta**

Esto crea un nuevo repositorio Git en esa carpeta, listo para su primer commit.

## La interfaz de usuario

La ventana principal de PyGitMerge tiene varias áreas clave:

### Barra lateral izquierda
- **Panel de Repositories** - Acceso rápido a repositories abiertos recientemente (mostrar/ocultar con `Ctrl+Shift+R`)
- **Branches** - Ver y cambiar entre branches, con funcionalidad de búsqueda y filtrado
- **Stashes** - Acceso a cambios guardados temporalmente

### Panel central
- **Pestaña Cambios** - Ver archivos modificados, hacer stage de cambios, escribir mensaje de commit
- **Pestaña Historial** - Navegar por commits anteriores
- **Pestaña Archivos** - Navegar y editar archivos del repositorio

### Panel inferior
- **Comandos Git** - Ver comandos Git ejecutados (mostrar/ocultar con `Ctrl+G`)

### Barra lateral derecha
- **Asistente** - Ayuda integrada para Git y PyGitMerge (mostrar/ocultar con `Ctrl+Shift+A`)

### Barra de estado
- Muestra el branch actual y la ruta del repositorio

## Su primer Commit

1. **Realizar cambios** - Edite archivos en su proyecto usando su editor preferido
2. **Volver a PyGitMerge** - Verá los archivos modificados en la pestaña Cambios
3. **Hacer stage de archivos** - Marque las casillas junto a los archivos que desea incluir
4. **Escribir un mensaje** - Describa qué cambió y por qué
5. **Hacer clic en Commit** - Sus cambios ahora están guardados en el historial de Git

## Tareas comunes

### Cambiar de Branch

1. Encuentre el branch en la barra lateral izquierda
2. Haga doble clic para cambiar a él
3. Sus archivos se actualizarán para coincidir con ese branch

### Obtener actualizaciones (Pull)

Para obtener los últimos cambios de un repositorio remoto:
- Haga clic en **Git → Pull** o presione `Ctrl+Shift+L`

### Enviar su trabajo (Push)

Para compartir sus commits con otros:
- Haga clic en **Git → Push** o presione `Ctrl+Shift+P`

## Próximos pasos

- Aprenda sobre [Branches](concepts/branches.md) y por qué son útiles
- Entienda cómo [resolver conflictos](concepts/conflicts.md) cuando ocurran
- Explore los [atajos de teclado](keyboard-shortcuts.md) para trabajar más rápido

## ¿Necesita ayuda?

- **Asistente** - Presione `Ctrl+Shift+A` para el asistente integrado que responde todas sus preguntas sobre PyGitMerge
- Presione `F1` en cualquier momento para abrir este sistema de ayuda
- Busque los botones `?` cerca de elementos de la interfaz para ayuda contextual
- Consulte [Solución de problemas](troubleshooting/common-issues.md) para problemas comunes
