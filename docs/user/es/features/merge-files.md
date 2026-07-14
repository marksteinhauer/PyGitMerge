# Merge de archivos

La función **Merge de archivos** le permite hacer Merge de dos archivos cualesquiera, ya estén en su Repository de Git o no. Perfecto para combinar archivos de configuración, hacer Merge de respaldos o consolidar cambios de diferentes fuentes.

## Cuándo usar Merge de archivos

Use esta función cuando necesite:
- **Hacer Merge de dos archivos de configuración** de diferentes proyectos
- **Combinar un respaldo** con su versión actual
- **Consolidar cambios** de múltiples fuentes
- **Resolver conflictos** fuera de operaciones de Git
- **Hacer Merge de archivos no rastreados por Git** (como archivos generados o descargas)

**Nota:** Para conflictos de Merge de Git, el [Editor de Merge](merge-editor.md) se abre automáticamente. Esta función es para hacer Merge de archivos manualmente.

## Abrir el diálogo de Merge de archivos

Hay tres formas de comenzar a hacer Merge de archivos:

### Desde el menú Herramientas
1. Vaya a **Herramientas → Merge de archivos...** (o presione `Ctrl+Shift+M`)
2. Seleccione sus archivos en el diálogo
3. Haga clic en **Iniciar Merge**

### Desde el árbol de archivos (un archivo)
1. Haga clic derecho en cualquier archivo en el árbol de archivos
2. Seleccione **Merge con otro archivo...**
3. Elija el segundo archivo para hacer Merge
4. Haga clic en **Iniciar Merge**

### Desde el árbol de archivos (dos archivos)
1. Seleccione dos archivos usando `Ctrl+Clic`
2. Haga clic derecho en la selección
3. Seleccione **Merge de archivos seleccionados...**
4. Haga clic en **Iniciar Merge** (los archivos están pre-llenados)

## El diálogo de Merge de archivos

### Seleccionar archivos

**Archivo izquierdo** y **Archivo derecho**:
- Haga clic en el icono de carpeta 📁 para buscar archivos
- O escriba/pegue rutas de archivos directamente
- Los archivos pueden estar en cualquier lugar de su sistema (no solo en el Repository)

**Botón Intercambiar** (⇄):
- Haga clic para intercambiar archivos izquierdo y derecho
- Útil si los seleccionó en el orden incorrecto

### Estrategia de Merge

Elija cómo PyGitMerge debe hacer Merge de los archivos:

#### Merge de 2 vías (Por defecto)
Hace Merge de los dos archivos directamente sin una base común.

**Usar cuando:**
- No tiene un archivo ancestro común
- Está haciendo Merge de archivos independientes
- La mayoría de Merges de archivos de configuración

#### Merge de 3 vías (con archivo base)
Usa un archivo ancestro común para mejor detección de conflictos.

**Usar cuando:**
- Tiene el archivo original del que vinieron ambas versiones
- Quiere detección de conflictos más precisa
- Hace Merge de diferentes versiones del mismo archivo

**Archivo base**: Cuando se selecciona 3 vías, puede elegir el archivo ancestro común. Esto ayuda a PyGitMerge a entender qué cambios vinieron de qué lado.

## El proceso de Merge

Después de hacer clic en **Iniciar Merge**, se abre el [Editor de Merge](merge-editor.md) con sus archivos cargados:

### El diseño de tres paneles

**Panel izquierdo**: Su archivo izquierdo (versión entrante)
**Panel central**: El resultado del Merge que está construyendo
**Panel derecho**: Su archivo derecho (versión actual)

### Resolver diferencias

Use las herramientas del Editor de Merge para combinar los archivos:

| Control | Acción |
|---------|--------|
| **Aceptar izquierdo** (`Alt+Izquierda`) | Usar la versión izquierda para este cambio |
| **Aceptar derecho** (`Alt+Derecha`) | Usar la versión derecha para este cambio |
| **Aceptar ambos** (`Alt+B`) | Incluir ambas versiones |
| **Edición manual** | Escriba directamente para crear resolución personalizada |

Vea [Editor de Merge](merge-editor.md) para detalles completos sobre el uso de la interfaz de Merge.

## Guardar su resultado del Merge

Después de hacer Merge, haga clic en **Guardar resultado...** en la barra de herramientas. Aparece el diálogo **Guardar resultado del Merge** con opciones:

### Destinos de guardado

Elija dónde guardar su resultado del Merge:

#### Sobrescribir archivo izquierdo
Reemplaza el archivo izquierdo con su resultado del Merge.

**Usar cuando:**
- El archivo izquierdo debe convertirse en la versión final
- Quiere actualizar el archivo entrante

**Respaldo**: Crea automáticamente un respaldo antes de sobrescribir (activado por defecto)

#### Sobrescribir archivo derecho
Reemplaza el archivo derecho con su resultado del Merge.

**Usar cuando:**
- El archivo derecho debe convertirse en la versión final
- Quiere actualizar su archivo actual

**Respaldo**: Crea automáticamente un respaldo antes de sobrescribir (activado por defecto)

#### Guardar en nuevo archivo (Por defecto)
Guarda el resultado del Merge en un nuevo archivo, dejando los originales sin tocar.

**Usar cuando:**
- Quiere mantener ambos archivos originales
- Está experimentando con el Merge
- Necesita revisar antes de reemplazar

Haga clic en el icono de carpeta 📁 para elegir dónde guardar el nuevo archivo.

#### Copiar al portapapeles
Copia el resultado del Merge a su portapapeles sin guardar un archivo.

**Usar cuando:**
- Quiere pegar el resultado en otro lugar
- Necesita procesar el resultado más
- Está haciendo Merge de fragmentos para comparación

### Opción de respaldo

Al sobrescribir archivos, la casilla **Crear respaldo antes de sobrescribir** está activada (marcada por defecto).

**Formato de respaldo**: `archivo.ext.backup-YYYYMMDD-HHMMSS`

**Ejemplo**: Sobrescribir `config.json` el 3 de febrero a las 14:30:52 crea:
```
config.json.backup-20260203-143052
```

El respaldo contiene el contenido completo del archivo original antes del Merge.

### Vista previa

El panel de vista previa muestra las primeras 20 líneas de su resultado del Merge, para que pueda verificar antes de guardar.

**Estadísticas** muestran:
- Total de líneas
- Total de caracteres
- Le ayuda a verificar si el Merge se ve correcto

## Flujos de trabajo comunes

### Hacer Merge de archivos de configuración

**Escenario**: Tiene `config.json` de producción y `config.local.json` de desarrollo. Quiere hacer Merge en un nuevo `config.merged.json`.

1. **Herramientas → Merge de archivos...** (`Ctrl+Shift+M`)
2. Seleccione `config.json` (izquierda) y `config.local.json` (derecha)
3. Mantenga **Merge de 2 vías** seleccionado (no se necesita archivo base)
4. Haga clic en **Iniciar Merge**
5. En el Editor de Merge:
   - Use **Aceptar izquierdo** para configuración de producción
   - Use **Aceptar derecho** para configuración de desarrollo
   - Edite manualmente cualquier conflicto
6. Haga clic en **Guardar resultado...**
7. Elija **Guardar en nuevo archivo**
8. Ingrese `config.merged.json`
9. Haga clic en **Guardar**

**Resultado**: `config.merged.json` contiene lo mejor de ambos archivos.

### Actualizar un archivo desde respaldo

**Escenario**: Hizo cambios a `script.py`, pero quiere hacer Merge de algunas partes de su respaldo `script.py.backup`.

1. Clic derecho en `script.py` en el árbol de archivos
2. Seleccione **Merge con otro archivo...**
3. Navegue a `script.py.backup`
4. Haga clic en **Iniciar Merge**
5. En el Editor de Merge:
   - Use **Aceptar derecho** para sus cambios actuales
   - Use **Aceptar izquierdo** para secciones del respaldo que quiere restaurar
6. Haga clic en **Guardar resultado...**
7. Elija **Sobrescribir archivo derecho** (actualiza `script.py`)
8. Asegúrese de que **Crear respaldo** esté marcado
9. Haga clic en **Guardar**

**Resultado**: `script.py` se actualiza con contenido del respaldo seleccionado. La versión anterior se guarda como `script.py.backup-[timestamp]`.

### Combinar dos versiones

**Escenario**: Dos miembros del equipo editaron `README.md` por separado. Tiene ambas versiones y necesita combinarlas.

1. Seleccione ambos archivos en el árbol de archivos (`Ctrl+Clic`)
2. Clic derecho → **Merge de archivos seleccionados...**
3. Si tiene el `README.md` original, seleccione **Merge de 3 vías** y elíjalo como archivo base
4. Haga clic en **Iniciar Merge**
5. En el Editor de Merge:
   - Revise cada cambio
   - Use **Aceptar ambos** donde ambos añadieron contenido único
   - Resuelva manualmente cambios superpuestos
6. Haga clic en **Guardar resultado...**
7. Elija **Guardar en nuevo archivo**
8. Nómbrelo `README-merged.md`
9. Revise y renombre a `README.md` cuando esté satisfecho

**Resultado**: Un README combinado con contribuciones de ambas versiones.

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Shift+M` | Abrir diálogo de Merge de archivos |
| `Alt+Izquierda` | Aceptar cambio izquierdo en editor |
| `Alt+Derecha` | Aceptar cambio derecho en editor |
| `Alt+B` | Aceptar ambos cambios |
| `Ctrl+[` | Cambio anterior |
| `Ctrl+]` | Siguiente cambio |

Vea [Editor de Merge](merge-editor.md) para atajos de teclado completos durante el Merge.

## Consejos y mejores prácticas

### Siempre use respaldos al sobrescribir
La opción de respaldo está activada por defecto por buena razón. Si algo sale mal, puede restaurar desde `archivo.backup-[timestamp]`.

### Use Merge de 3 vías cuando sea posible
Si tiene el archivo ancestro común, use Merge de 3 vías. Proporciona mejor detección de conflictos y hace el Merge más fácil.

### Revise la vista previa antes de guardar
Siempre verifique el panel de vista previa antes de hacer clic en Guardar. Asegúrese de que el conteo de líneas y el contenido se ven razonables.

### Guarde en nuevo archivo primero
Cuando no esté seguro, guarde en un nuevo archivo primero. Revíselo, luego reemplace manualmente el original si está satisfecho.

### Use nombres de archivo descriptivos
Al crear nuevos archivos, use nombres claros como `config-merged.json` o `script-combined.py` para que recuerde qué son.

### Mantenga los respaldos organizados
Los archivos de respaldo se acumulan con el tiempo. Limpie periódicamente los archivos `.backup-*` antiguos que ya no necesite.

## Solución de problemas

### Error "Archivo no encontrado"

**Problema**: PyGitMerge no puede encontrar el archivo que seleccionó.

**Soluciones**:
- Verifique que la ruta del archivo es correcta
- Asegúrese de que el archivo no se ha movido o eliminado
- Para rutas relativas, asegúrese de que son relativas a la raíz del Repository

### Los archivos no hacen Merge

**Problema**: El editor de Merge no muestra diferencias o aparece vacío.

**Soluciones**:
- Verifique si ambos archivos son idénticos (nada que hacer Merge)
- Verifique que los archivos contienen texto (no datos binarios)
- Asegúrese de que los archivos están en una codificación soportada (UTF-8 recomendado)

### No se creó respaldo

**Problema**: No aparece ningún archivo de respaldo después de sobrescribir.

**Soluciones**:
- Asegúrese de que "Crear respaldo antes de sobrescribir" estaba marcado
- Verifique problemas de permisos en el directorio destino
- Busque el archivo de respaldo con el patrón `archivo.backup-YYYYMMDD-HHMMSS`

### Cambios perdidos después del Merge

**Problema**: Su contenido cuidadosamente combinado desapareció.

**Soluciones**:
- Busque archivos de respaldo (`*.backup-*`) en el mismo directorio
- El respaldo contiene el contenido original pre-Merge
- Restaure desde el respaldo e intente hacer Merge de nuevo

### No puedo guardar en nuevo archivo

**Problema**: Error "Permiso denegado" o similar al guardar en nuevo archivo.

**Soluciones**:
- Asegúrese de que tiene permisos de escritura en el directorio destino
- Verifique si otro programa tiene el archivo abierto
- Intente guardar en una ubicación diferente primero

## Funciones relacionadas

- [Editor de Merge](merge-editor.md) - La interfaz visual de Merge
- [Merge a nivel de palabra](word-level-merge.md) - Merge granular dentro de líneas
- [Historial](history.md) - Ver historial de archivos para encontrar buenos candidatos de Merge

## Recursos adicionales

- Vea [Configuración](settings.md) para configurar comportamiento de Merge
- Aprenda sobre [Git Commands](git-commands.md) para Merges basados en Git
- Explore [Vista de cambios](changes-view.md) para entender diferencias
