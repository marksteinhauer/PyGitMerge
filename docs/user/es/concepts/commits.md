# Commits

Un **Commit** es una instantánea de su proyecto en un momento específico. Es como un punto de guardado - siempre puede volver a él más tarde.

## ¿Qué compone un Commit?

### Los cambios
Las modificaciones reales a los archivos - líneas añadidas, eliminadas o cambiadas.

### Un mensaje
Una descripción explicando qué se cambió y por qué. Los buenos mensajes hacen útil el historial.

### Metadatos
- **Autor**: Quién hizo el Commit
- **Fecha/Hora**: Cuándo se hizo
- **ID único**: Un hash como `a1b2c3d` que identifica este Commit

### Commit padre
Cada Commit (excepto el primero) apunta a su padre, formando una cadena de historial.

## Crear un Commit en PyGitMerge

### Paso 1: Hacer cambios
Edite archivos en su proyecto usando cualquier editor.

### Paso 2: Revisar cambios
En la pestaña Cambios, verá:
- **Cambios sin stage**: Archivos modificados aún no marcados para Commit
- **Cambios con stage**: Archivos listos para ser incluidos en el Commit

Haga clic en un archivo para ver exactamente qué cambió (el "diff").

### Paso 3: Hacer stage de archivos
Marque la casilla junto a cada archivo que desee incluir. No tiene que hacer Commit de todo a la vez - puede hacer stage solo de los archivos relacionados con un cambio lógico.

### Paso 4: Escribir un mensaje de Commit
En el cuadro de texto, describa sus cambios:

**Buenos mensajes:**
- "Fix botón de login no responde en móviles"
- "Add página de perfil de usuario con soporte de avatar"
- "Update dependencias por vulnerabilidad de seguridad"

**Malos mensajes:**
- "Cosas arregladas"
- "WIP"
- "asdfasdf"

### Paso 5: Hacer Commit
Haga clic en el botón **Commit**. Sus cambios ahora están guardados en el historial de Git.

## Ver el historial de Commits

La pestaña **Historial** muestra todos los Commits en su Repository:
- Los Commits más recientes arriba
- Haga clic en un Commit para ver sus detalles
- Vea qué archivos cambiaron y las modificaciones exactas

## Trabajar con Commits

### Ver un Commit pasado
Haga clic en cualquier Commit en la pestaña Historial para ver:
- El mensaje del Commit
- Los archivos que cambiaron
- Los cambios reales (diff)

### Deshacer el último Commit
Si hizo Commit por error:
1. Clic derecho en el Commit en Historial → **Revert**
2. Sus cambios vuelven al área de stage
3. Modifique y haga Commit de nuevo, o quite del stage por completo

### Cherry-Picking
Para aplicar un Commit específico a su Branch actual:
1. Encuentre el Commit en Historial
2. Clic derecho → **Cherry-pick**
3. Los cambios de ese Commit se aplican

## Mejores prácticas

### Hacer Commit frecuentemente
Commits pequeños y frecuentes son mejores que grandes y raros. Son más fáciles de entender y más seguros de deshacer.

### Un cambio lógico por Commit
Cada Commit debe representar un pensamiento completo:
- "Add feature de login" (bien - un feature)
- "Add login, arreglar typos, actualizar readme" (no ideal - tres cambios no relacionados)

### Escribir mensajes significativos
Su yo futuro se lo agradecerá. Incluya:
- **Qué** cambió (brevemente)
- **Por qué** cambió (si no es obvio)

### Revisar antes de hacer Commit
Siempre verifique los cambios en stage antes de hacer Commit. Asegúrese de no incluir archivos no deseados.

## Próximos pasos

- Aprenda sobre [Branches](branches.md) para desarrollo paralelo
- Entienda cómo hacer [Push](remotes.md) de Commits a un Repository remoto
- Explore [Merging](merging.md) para combinar Branches
