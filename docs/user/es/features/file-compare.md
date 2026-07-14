# Comparar archivos

La función **Comparar archivos** le permite ver diferencias lado a lado entre dos archivos cualesquiera, con potentes opciones de preprocesamiento para enfocarse en lo que importa. Perfecto para revisar cambios, comparar versiones o encontrar diferencias entre Branches.

## Cuándo usar Comparar archivos

Use esta función cuando necesite:
- **Comparar dos versiones** del mismo archivo de diferentes Branches o Commits
- **Revisar cambios** antes de hacer Commit o Merge
- **Encontrar diferencias** entre archivos de configuración
- **Comparar respaldos** con versiones actuales
- **Eliminar ruido** como espacios, cambios de mayúsculas o comentarios antes de la comparación
- **Detectar rápidamente** qué cambió realmente entre versiones de archivos

**Nota:** Esto es solo para ver diferencias. Para hacer Merge de archivos o resolver conflictos, use la función [Merge de archivos](merge-files.md).

## Abrir el diálogo de Comparar archivos

Hay tres formas de comparar archivos:

### Desde el menú Herramientas
1. Vaya a **Herramientas → Comparar archivos...** (o presione `Ctrl+Shift+D`)
2. Seleccione sus archivos en el diálogo
3. Elija opciones de preprocesamiento si es necesario
4. Haga clic en **Comparar**

### Desde el árbol de archivos (un archivo)
1. Haga clic derecho en cualquier archivo en el árbol de archivos
2. Seleccione **Comparar con otro archivo...**
3. Elija el segundo archivo para comparar
4. Haga clic en **Comparar**

### Desde el árbol de archivos (dos archivos)
1. Seleccione dos archivos usando `Ctrl+Clic`
2. Haga clic derecho en la selección
3. Seleccione **Comparar archivos seleccionados...**
4. Haga clic en **Comparar** (los archivos están pre-llenados)

### Desde comparaciones recientes
1. Abra el diálogo de Comparar archivos
2. Haga clic en un elemento en la lista de **Comparaciones recientes** para cargar archivos
3. O doble clic para cargar y comparar inmediatamente

## El diálogo de Comparar archivos

### Selección de archivos

**Archivo izquierdo** y **Archivo derecho**:
- Haga clic en el icono de carpeta 📁 para buscar archivos
- O escriba/pegue rutas de archivos directamente
- Los archivos pueden estar en cualquier lugar de su sistema (no solo en el Repository)
- Los archivos del Repository pueden usar rutas relativas (ej. `src/main.py`)

**Botón Intercambiar** (⇄):
- Haga clic para intercambiar archivos izquierdo y derecho
- Útil si los seleccionó en el orden incorrecto

### Opciones de preprocesamiento

Ajuste lo que ve preprocesando archivos antes de la comparación:

#### Normalizar espacios
Elimina diferencias de espacios quitando espacios iniciales/finales y colapsando múltiples espacios a uno solo antes de la comparación.

**Usar cuando:**
- Los archivos tienen diferentes estilos de indentación
- El reformateo cambió solo el espaciado
- Le importan los cambios de código, no el formato

**Nota técnica:** Los archivos se preprocesan para normalizar espacios, luego se comparan.

**Ejemplo:** `  print("hello")` y `    print("hello")` se tratan como idénticos.

#### Normalizar mayúsculas
Elimina diferencias de mayúsculas convirtiendo todo el texto a minúsculas antes de la comparación.

**Usar cuando:**
- Compara lenguajes insensibles a mayúsculas (SQL, atributos HTML)
- Los archivos tienen capitalización inconsistente
- Los cambios de mayúsculas no son significativos

**Nota técnica:** Los archivos se convierten a minúsculas antes de la comparación.

**Ejemplo:** `MyFunction` y `myfunction` se tratan como idénticos.

#### Eliminar comentarios
Elimina líneas que solo contienen comentarios de los archivos antes de la comparación.

**Usar cuando:**
- Los cambios de documentación no importan para su revisión
- Quiere enfocarse solo en cambios de lógica de código
- El formato de comentarios es ruidoso

**Lenguajes soportados:** Python, JavaScript, TypeScript, C++, C, Java, Go, Rust, PHP, Ruby, Perl, Shell, HTML, XML, CSS, SQL, Lua, MATLAB, R

**Auto-detección:** El lenguaje se detecta automáticamente de la extensión del archivo.

### Resaltado de sintaxis

Elija cómo mostrar los archivos:
- **Auto-detectar** (por defecto): Detecta el lenguaje de la extensión del archivo
- **Lenguaje específico**: Anule la auto-detección si es necesario
- **Texto plano**: Sin resaltado de sintaxis

### Comparaciones recientes

El diálogo recuerda sus últimas 10 comparaciones de archivos:
- **Clic** en un elemento para cargar esos archivos en los selectores
- **Doble clic** para cargar y comparar inmediatamente
- **Limpiar historial** elimina todas las comparaciones recientes

Las comparaciones recientes persisten entre sesiones de PyGitMerge.

## La vista de comparación

Después de hacer clic en **Comparar**, se abre el **Diálogo de Diff unificado** mostrando diferencias lado a lado.

### Entender la vista de Diff

**Panel izquierdo**: Su archivo "izquierdo" (a menudo la versión más antigua o entrante)
**Panel derecho**: Su archivo "derecho" (a menudo la versión más nueva o actual)

**Código de colores:**
- 🔴 **Rojo** resaltado: Contenido que fue eliminado o cambiado
- 🟢 **Verde** resaltado: Contenido que fue añadido o cambiado
- ⚪ **Blanco/neutral**: Contenido sin cambios mostrado como contexto

**Números de línea**: Se muestran en ambos lados para fácil referencia

### Controles de navegación

| Control | Acción |
|---------|--------|
| **Siguiente cambio** (`Ctrl+]`) | Saltar a la siguiente diferencia |
| **Cambio anterior** (`Ctrl+[`) | Saltar a la diferencia anterior |
| **Desplazamiento** | Ambos paneles se desplazan juntos |

## Flujos de trabajo comunes

### Comparar archivo entre Branches

**Escenario**: Hizo cambios a `config.py` en un Branch de característica y quiere comparar con la versión del Branch main antes de hacer Merge.

1. Haga Checkout de su Branch de característica
2. **Herramientas → Comparar archivos...** (`Ctrl+Shift+D`)
3. Para archivo izquierdo: Seleccione `config.py` del Branch main (use Git → Mostrar archivo en revisión)
4. Para archivo derecho: Seleccione `config.py` del directorio de trabajo
5. Active **Normalizar espacios** si reformateó el código
6. Haga clic en **Comparar**
7. Revise las diferencias para asegurar que solo existen los cambios intencionados

**Resultado**: Ve exactamente qué cambió, ignorando el ruido de formato.

### Revisar archivo modificado antes de Commit

**Escenario**: Editó `database.sql` y quiere revisar sus cambios antes de hacer Commit.

1. Haga clic derecho en `database.sql` en la vista de Cambios
2. Seleccione **Comparar con HEAD**
3. El diálogo se abre con la versión HEAD (izquierda) y versión del directorio de trabajo (derecha)
4. Active **Normalizar mayúsculas** (SQL es insensible a mayúsculas)
5. Active **Eliminar comentarios** para enfocarse en cambios reales del esquema
6. Haga clic en **Comparar**
7. Verifique que sus cambios son correctos

**Resultado**: Commit con confianza sin sorpresas.

### Encontrar diferencias en archivos de configuración

**Escenario**: Tiene `config.prod.json` y `config.dev.json` y quiere ver qué es diferente.

1. **Herramientas → Comparar archivos...**
2. Seleccione `config.prod.json` (izquierda) y `config.dev.json` (derecha)
3. Active **Normalizar espacios** (el formato JSON puede diferir)
4. Haga clic en **Comparar**
5. Revise las diferencias en la configuración
6. Note qué configuraciones difieren entre entornos

**Resultado**: Comprensión clara de la configuración específica del entorno.

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Shift+D` | Abrir diálogo de Comparar archivos |
| `Ctrl+[` | Cambio anterior en vista de diff |
| `Ctrl+]` | Siguiente cambio en vista de diff |
| `Escape` | Cerrar diálogo actual |

## Consejos y mejores prácticas

### Use las opciones de preprocesamiento generosamente
No tenga miedo de activar las opciones de preprocesamiento. Le ayudan a enfocarse en cambios significativos eliminando el ruido de la comparación.

### Comparar con Recientes hace rápidas las comparaciones repetidas
Si está iterando en cambios y comparando repetidamente, use Comparaciones recientes en lugar de seleccionar archivos cada vez.

### Auto-detectar funciona para la mayoría de archivos
La auto-detección de resaltado de sintaxis funciona para más de 25 lenguajes. Raramente necesita seleccionar manualmente el lenguaje.

### Los archivos del Repository usan rutas relativas
Para archivos en su Repository, puede usar rutas relativas como `src/main.py` en lugar de rutas absolutas completas.

### La selección de archivos es flexible
Puede comparar:
- Dos archivos en el Repository
- Archivo del Repository con archivo externo
- Dos archivos externos
- El mismo archivo en diferentes revisiones (use comandos Git para exportar)

### Limpie el historial reciente periódicamente
Si su lista de Comparaciones recientes se llena demasiado, haga clic en **Limpiar historial** para empezar fresco.

## Solución de problemas

### Error "Archivo no encontrado"

**Problema**: PyGitMerge no puede encontrar el archivo que seleccionó.

**Soluciones**:
- Verifique que la ruta del archivo es correcta (cuidado con errores tipográficos)
- Asegúrese de que el archivo no se ha movido o eliminado
- Para rutas relativas, asegúrese de que son relativas a la raíz del Repository
- Use rutas absolutas si está comparando archivos fuera del Repository

### Advertencia de archivo binario

**Problema**: Aparece error "No se puede comparar archivo binario".

**Explicación**: La comparación de texto solo funciona para archivos de texto. Los archivos binarios (imágenes, ejecutables, archivos comprimidos) no pueden compararse de esta manera.

**Soluciones**:
- Verifique que el archivo es realmente un archivo de texto
- Compruebe que la codificación del archivo es UTF-8 o ASCII
- Use herramientas especializadas para comparación binaria si es necesario

### No se muestran diferencias

**Problema**: La vista de comparación muestra que los archivos son idénticos, pero esperaba diferencias.

**Soluciones**:
- Verifique si las opciones de preprocesamiento están ocultando las diferencias
  - Desactive **Normalizar espacios** si las diferencias son solo de espaciado
  - Desactive **Normalizar mayúsculas** si las diferencias son solo de capitalización
  - Desactive **Eliminar comentarios** si los cambios son solo en comentarios
- Verifique que seleccionó los archivos correctos (verifique los nombres cuidadosamente)
- Asegúrese de que está comparando versiones diferentes (no el mismo archivo dos veces)

## Funciones relacionadas

- [Comparar directorios](directory-compare.md) - Comparar directorios completos de una vez
- [Merge de archivos](merge-files.md) - Hacer Merge de dos archivos
- [Editor de Merge](merge-editor.md) - Resolver conflictos de Merge visualmente
- [Vista de cambios](changes-view.md) - Ver qué cambió en su directorio de trabajo
- [Historial](history.md) - Explorar historial de archivos y comparar revisiones
