# ¿Qué es Git?

Git es un **sistema de control de versiones** - una herramienta que rastrea los cambios en sus archivos a lo largo del tiempo.

## ¿Por qué usar control de versiones?

Imagine que está escribiendo un documento. Sin control de versiones, podría:
- Guardar copias como `informe_v1.doc`, `informe_v2.doc`, `informe_final.doc`, `informe_final_FINAL.doc`
- Perder la pista de qué versión tiene qué cambios
- Tener dificultades para deshacer errores
- Tener problemas para trabajar con otros en los mismos archivos

Git resuelve todos estos problemas.

## Qué hace Git por usted

### Rastrea cada cambio
Git recuerda cada cambio que realiza. Siempre puede volver a cualquier versión anterior.

### Explica por qué se hicieron los cambios
Cada conjunto de cambios (llamado "Commit") incluye un mensaje explicando qué se hizo y por qué.

### Permite la colaboración
Varias personas pueden trabajar en el mismo proyecto. Git ayuda a combinar el trabajo de todos.

### Crea redes de seguridad
¿Cometió un error? Git facilita deshacer cambios, comparar versiones y recuperar trabajo perdido.

## Conceptos clave

### Repository
Un **Repository** (o "repo") es un proyecto rastreado por Git. Contiene todos sus archivos más el historial completo de cambios.

### Commit
Un **Commit** es una instantánea de sus archivos en un momento específico. Piense en ello como un punto de guardado en un videojuego - siempre puede volver a él.

### Branch
Un **Branch** es una línea de desarrollo separada. Podría tener un Branch principal para código estable y Branches de feature para trabajo en progreso.

### Remote
Un **Remote** es una copia de su Repository almacenada en un servidor (como GitHub). Esto permite respaldo y colaboración.

## Git vs. PyGitMerge

**Git** es la tecnología subyacente que rastrea los cambios. Normalmente se usa a través de comandos de línea de comandos como `git commit` o `git push`.

**PyGitMerge** es una interfaz gráfica para Git. En lugar de escribir comandos, usa botones, menús y herramientas visuales. El poder de Git, hecho accesible.

## Próximos pasos

- Aprenda más sobre [Repositories](repositories.md)
- Entienda cómo funcionan los [Commits](commits.md)
- Explore [Branches](branches.md) y por qué son útiles
