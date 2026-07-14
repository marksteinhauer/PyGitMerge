# Repositories

Un **Repository** es un proyecto gestionado por Git. Contiene sus archivos y el historial completo de todos los cambios realizados.

## ¿Qué hay en un Repository?

### Sus archivos
Los archivos reales en los que está trabajando - código, documentos, imágenes, etc.

### La carpeta .git
Una carpeta oculta llamada `.git` que almacena:
- Historial completo de todos los cambios
- Información de Branches
- Configuraciones
- Información de conexión para Repositories remotos

> **Nota:** Nunca modifique la carpeta `.git` directamente. Deje que Git (o PyGitMerge) la gestione.

## Tipos de Repositories

### Repository local
Un Repository en su computadora. Tiene acceso completo a todos los archivos y el historial.

### Repository remoto
Un Repository en un servidor (como GitHub, GitLab o Bitbucket). Usado para:
- Respaldo
- Compartir con otros
- Colaboración

La mayoría de los flujos de trabajo usan ambos: trabaja en un Repository local y sincroniza con un remoto.

## Trabajar con Repositories en PyGitMerge

### Abrir un Repository existente
1. **Archivo → Abrir Repository** (`Ctrl+O`)
2. Navegue a la carpeta que contiene el Repository
3. Seleccione la carpeta y haga clic en Abrir

PyGitMerge lo reconocerá como un Repository Git si contiene una carpeta `.git`.

### Clonar un Repository remoto
Para obtener una copia del Repository de otra persona:
1. **Archivo → Clonar Repository**
2. Ingrese la URL (ej. `https://github.com/user/project.git`)
3. Elija dónde guardarlo
4. Haga clic en Clonar

Esto descarga el Repository a su computadora.

### Crear un nuevo Repository
Para comenzar a rastrear un nuevo proyecto:
1. **Archivo → Inicializar Repository**
2. Elija la carpeta para su proyecto
3. Haga clic en Inicializar

Git comenzará a rastrear los cambios en esa carpeta.

## Estados del Repository

Los archivos en un Repository pueden estar en varios estados:

| Estado | Significado |
|--------|-------------|
| **Untracked** | Archivo nuevo, Git aún no lo conoce |
| **Modified** | Cambiado desde el último Commit |
| **Staged** | Marcado para incluir en el próximo Commit |
| **Committed** | Guardado de forma segura en el historial de Git |

La vista de Cambios en PyGitMerge le muestra exactamente qué archivos están en qué estado.

## Mejores prácticas

### Un proyecto por Repository
Mantenga cada proyecto en su propio Repository. No mezcle código no relacionado.

### No rastrear archivos generados
Evite rastrear archivos que pueden regenerarse (como código compilado). Use un archivo `.gitignore` para excluirlos.

### Hacer Commit frecuentemente
Haga Commits pequeños y frecuentes en lugar de grandes e infrecuentes.

## Próximos pasos

- Aprenda sobre [Commits](commits.md) - guardar sus cambios
- Entienda [Branches](branches.md) - desarrollo paralelo
- Explore [Repositories remotos](remotes.md) - respaldo y colaboración
