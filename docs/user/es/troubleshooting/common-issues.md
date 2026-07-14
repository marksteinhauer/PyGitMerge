# Solución de problemas comunes

Esta guía cubre problemas comunes y sus soluciones.

## Problemas de Repository

### "No es un Git Repository"

**Problema:** PyGitMerge dice que la carpeta no es un Git Repository.

**Soluciones:**
1. Asegúrese de haber seleccionado la carpeta correcta
2. Verifique si la carpeta contiene una subcarpeta `.git`
3. Si es un proyecto nuevo: **Archivo → Inicializar Repository** para crear uno

### "Repository corrupto"

**Problema:** Git reporta corrupción u objetos faltantes.

**Soluciones:**
1. Intente ejecutar `git fsck` en la terminal para identificar problemas
2. Si tiene un Remote, clone de nuevo y copie los cambios no commiteados
3. Verifique si la carpeta `.git` fue modificada accidentalmente

## Problemas de Commit

### "Nada que commitear"

**Problema:** No aparecen cambios aunque usted hizo cambios.

**Soluciones:**
1. Asegúrese de haber guardado los archivos en su editor
2. Haga clic en **Actualizar** (`F5`) para actualizar la vista
3. Verifique si los archivos están en `.gitignore`
4. Confirme que está en el Repository correcto

### "Commit fallido - Pre-commit Hook"

**Problema:** Un pre-commit hook rechazó su Commit.

**Soluciones:**
1. Lea el mensaje de error del hook
2. Corrija los problemas identificados (frecuentemente linting/formateo)
3. Intente commitear de nuevo

### "Identidad del autor desconocida"

**Problema:** Git no sabe quién es usted.

**Soluciones:**
1. Vaya a **Preferencias → Configuración de Git**
2. Ingrese su nombre y correo electrónico
3. Intente commitear de nuevo

## Problemas de Branch

### "No puede cambiar Branch - Cambios no commiteados"

**Problema:** Git no le permite cambiar de Branch.

**Soluciones:**
1. **Commitee** sus cambios si están listos
2. **Stash** sus cambios si no están listos
3. **Descarte** los cambios si no los necesita

### "No puede eliminar Branch - Actualmente seleccionado"

**Problema:** Está intentando eliminar el Branch en el que se encuentra.

**Solución:** Cambie a un Branch diferente primero, luego elimine.

### "Branch ya existe"

**Problema:** Intenta crear un Branch con un nombre que ya está en uso.

**Soluciones:**
1. Elija un nombre diferente
2. Elimine el Branch existente si ya no se necesita

## Problemas de Push/Pull

### "Push rechazado - Non-Fast-Forward"

**Problema:** El Remote tiene Commits que usted no tiene.

**Soluciones:**
1. **Pull** primero para obtener cambios del Remote
2. Resuelva cualquier conflicto
3. **Push** de nuevo

### "Autenticación fallida"

**Problema:** Las credenciales fueron rechazadas.

**Soluciones:**
1. Verifique su nombre de usuario y contraseña/token
2. Para GitHub: Use personal access token, no contraseña
3. Verifique si el token tiene los permisos requeridos
4. Regenere el token si ha expirado

### "Repository no encontrado"

**Problema:** No puede conectar al Repository remoto.

**Soluciones:**
1. Verifique si la URL es correcta
2. Confirme que tiene acceso al Repository
3. Verifique su conexión a internet
4. Para repos privados: Asegúrese de que la autenticación está configurada

### "Tiempo de conexión agotado"

**Problema:** No puede alcanzar el servidor remoto.

**Soluciones:**
1. Verifique su conexión a internet
2. Confirme que el servidor está disponible
3. Verifique si está detrás de un proxy/firewall

## Problemas de Merge

### "Conflicto de Merge"

**Problema:** Git no puede combinar cambios automáticamente.

**Solución:** Use el [Editor de Merge](../features/merge-editor.md) para resolver conflictos manualmente.

### "Merge automático fallido"

**Problema:** El Merge comenzó pero tiene conflictos.

**Soluciones:**
1. Resuelva conflictos en el Editor de Merge
2. Complete el Merge con un Commit
3. O aborte el Merge si es necesario

### "No puede hacer Merge - Cambios no commiteados"

**Problema:** Tiene cambios no commiteados que serían sobrescritos.

**Soluciones:**
1. **Commitee** primero sus cambios
2. **Stash** sus cambios
3. Luego realice el Merge

## Problemas de Stash

### "No puede aplicar Stash - Conflicto"

**Problema:** El Stash está en conflicto con los cambios actuales.

**Solución:** Resuelva conflictos en el Editor de Merge después de aplicar.

### "Stash no encontrado"

**Problema:** El Stash al que intenta acceder no existe.

**Soluciones:**
1. Actualice la lista de Stashes
2. Verifique si ya lo aplicó y eliminó

## Problemas de rendimiento

### "La aplicación está lenta"

**Problema:** PyGitMerge se siente lento.

**Soluciones:**
1. Repositories muy grandes toman más tiempo - sea paciente
2. Cierre pestañas/paneles no utilizados
3. Verifique si el antivirus está escaneando
4. Asegúrese de tener suficiente espacio en disco

### "Sin memoria"

**Problema:** La aplicación se bloquea o congela en operaciones grandes.

**Soluciones:**
1. Cierre otras aplicaciones
2. Para repos muy grandes: Intente Git de línea de comandos para operaciones específicas
3. Divida Commits grandes en más pequeños

## Problemas de archivos

### "Archivo demasiado grande"

**Problema:** Git se niega a agregar un archivo muy grande.

**Soluciones:**
1. Verifique si el archivo debería estar en `.gitignore`
2. Considere usar Git LFS para archivos grandes
3. Comprima el archivo si es posible

### "Archivo binario modificado"

**Problema:** No se puede ver diff para archivos binarios.

**Explicación:** Git no puede mostrar diffs de texto para binarios (imágenes, PDFs, etc.). El cambio se registra, pero solo puede ver que el archivo cambió, no cómo.

### "Archivos aparecen como modificados pero nada cambió"

**Problema:** Los archivos aparecen modificados (icono **M** amarillo) pero el diff no muestra cambios o el contenido del archivo es idéntico a HEAD.

**Causa:** Solo la marca de tiempo del archivo cambió, no su contenido. Esto comúnmente ocurre con:
- Herramientas de sincronización de archivos (OneDrive, Dropbox, Google Drive)
- Herramientas de build que "tocan" archivos
- Operaciones de Git como checkout o Merge

**Soluciones:**
1. PyGitMerge detecta automáticamente estos como **M*** (gris) en la Vista de cambios
2. Use el filtro **Ocultar solo-timestamp** para ocultarlos de la lista
3. Clic derecho → **Revertir timestamp** para restaurar el archivo a HEAD
4. O clic derecho → **Revertir todos los cambios solo-timestamp** para reversión masiva

> **Nota:** Esto es inofensivo - puede hacer Stage y Commit de estos archivos de forma segura, o revertirlos para limpiar su estado.

## Obtener más ayuda

### Revisar los logs

1. Vaya a **Preferencias → Avanzado**
2. Haga clic en **Abrir carpeta de logs**
3. Revise archivos de log recientes para detalles de errores

### Reportar un problema

Si no puede resolver el problema:
1. **Ayuda → Reportar problema**
2. Incluya:
   - Qué estaba intentando hacer
   - Qué pasó en su lugar
   - Pasos para reproducir
   - Archivos de log si son relevantes

## Próximos pasos

- Explore la [Guía del usuario](../index.md) para documentación de funcionalidades
- Consulte [Primeros pasos](../getting-started.md) para lo básico
- Revise los [atajos de teclado](../keyboard-shortcuts.md) para un flujo de trabajo eficiente
