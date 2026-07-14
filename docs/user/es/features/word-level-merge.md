# Merge a nivel de palabra

**Disponible desde**: v1.0.35

El Merge a nivel de palabra le permite hacer Merge de líneas largas dividiéndolas en "palabras" individuales basándose en un delimitador. Esto hace mucho más fácil resolver conflictos en datos estructurados como listas CSV, atributos XML o listas de rutas.

## Cuándo usar

El Merge a nivel de palabra es especialmente útil para:

- **Datos CSV/TSV**: Listas largas separadas por comas o tabulaciones
- **Atributos XML**: Listas de procesos o valores de configuración
- **Arrays JSON**: Arrays escritos en una sola línea
- **Variables de ruta**: `PATH`, `PYTHONPATH`, listas de import
- **Cualquier dato estructurado** donde las diferencias son difíciles de detectar en líneas largas

### Ejemplo del problema

Sin Merge a nivel de palabra, este conflicto es difícil de resolver:

```xml
OURS:   <processProperty>/Services/A.proc,/Services/B.proc,/Services/C.proc,/Services/D.proc</processProperty>
THEIRS: <processProperty>/Services/A.proc,/Services/C.proc,/Services/D.proc,/Services/E.proc</processProperty>
```

**Pregunta**: ¿Qué servicio se añadió? ¿Cuál se eliminó? ¿Se reordenó alguno?

### Con Merge a nivel de palabra

La misma línea dividida por coma se convierte en:

```
1. /Services/A.proc     ✓ Igual
2. /Services/B.proc     - Eliminado en THEIRS
3. /Services/C.proc     ✓ Igual
4. /Services/D.proc     ✓ Igual
5. /Services/E.proc     + Nuevo en THEIRS
```

Ahora es obvio: `B.proc` fue eliminado, `E.proc` fue añadido.

---

## Cómo usar

### Paso 1: Abrir Merge a nivel de palabra

En el Editor de Merge, haga clic derecho en una línea con conflicto:

1. Clic derecho en la línea que quiere hacer Merge
2. Seleccione **"Abrir Merge a nivel de palabra..."**
3. O use el atajo de teclado: `Ctrl+Shift+W`

### Paso 2: Elegir delimitador

Aparece un diálogo preguntando cómo dividir la línea:

**Delimitadores comunes**:
- **Coma** (`,`) - para CSV, listas de atributos XML
- **Punto y coma** (`;`) - para PATH de Windows
- **Barra** (`/`) - para rutas Unix
- **Espacio** - para listas de palabras simples
- **Tabulación** - para datos TSV
- **Barra vertical** (`|`) - para algunos archivos de configuración
- **Personalizado** - ingrese cualquier delimitador o regex

**Auto-detección**: PyGitMerge detecta automáticamente el delimitador más probable y lo resalta.

**Vista previa**: El diálogo muestra una vista previa de los primeros 10 elementos después de dividir, para que pueda verificar que el delimitador es correcto.

**Opciones**:
- **Preservar espacios**: Mantener espacios alrededor del delimitador (ej. `a, b` vs `a,b`)
- **Tratar consecutivos como uno**: Ignorar elementos vacíos entre delimitadores consecutivos

### Paso 3: Hacer Merge de palabras

Se abre el Editor de Merge a nivel de palabra con un diseño familiar de 3 paneles:

```
┌─────────────────────────────────────────────────────┐
│ Editor de Merge a nivel de palabra           [X]   │
│ Archivo: config.xml > Línea 42 > Delimitador: ','  │
├─────────────────────────────────────────────────────┤
│ OURS (5 items)    │ RESULTADO       │ THEIRS (6 it.)│
│                   │                 │               │
│ item1             │ item1           │ item1         │ ✓ Igual
│ item2             │ item2           │ item2         │ ✓ Igual
│ item3             │ [CONFLICTO]     │ [ELIMINADO]   │ - Eliminado
│ item4             │ item4           │ item4         │ ✓ Igual
│ (fantasma)        │ (fantasma)      │ item5         │ + Nuevo
│                   │                 │               │
├─────────────────────────────────────────────────────┤
│ [< Ant] [Sig >] [Tomar Ours] [Tomar Theirs]        │
│                                     [Cancelar] [OK]│
└─────────────────────────────────────────────────────┘
```

Use todas las funciones familiares de Merge:
- Navegue entre cambios con `Ctrl+[` / `Ctrl+]`
- **Tomar Ours** / **Tomar Theirs** para elementos individuales
- **Tomar ambos** para mantener ambas versiones
- **Eliminar** para quitar un elemento
- Edición manual en el panel de Resultado

### Paso 4: Guardar

Cuando termine de hacer Merge:

1. Haga clic en **Guardar** o presione `Ctrl+S`
2. Las palabras se unen de nuevo en una sola línea con el delimitador original
3. El resultado se inserta de vuelta en el Editor de Merge principal

---

## Casos de uso y ejemplos

### Datos CSV

**Línea original**:
```
name,email,phone,address,city,zip,country,status
```

**Delimitador**: `,`

**Resultado**: Cada campo se convierte en una línea separada para fácil comparación y Merge.

### Lista de procesos XML

**Línea original**:
```xml
<processProperty>/Services/OMS/QueueListener.process,/Services/OMS/MockServer.process,/Services/Library/OnError.process</processProperty>
```

**Delimitador**: `,`

**Resultado**: Cada ruta de proceso en su propia línea, haciendo obvias las adiciones/eliminaciones.

### Variable PATH

**Línea original**:
```bash
PATH=/usr/bin:/usr/local/bin:/opt/bin:/home/user/bin
```

**Delimitador**: `:`

**Resultado**: Cada directorio en su propia línea.

### Array JSON (una línea)

**Línea original**:
```json
{"items": ["item1", "item2", "item3", "item4"]}
```

**Delimitador**: `, ` (coma + espacio)

**Resultado**: Cada elemento separado para comparación.

### Sentencias de import

**Línea original**:
```python
from module import ClassA, ClassB, ClassC, ClassD
```

**Delimitador**: `, `

**Resultado**: Cada clase importada en su propia línea.

---

## Características avanzadas

### Cambiar delimitador

Si eligió el delimitador incorrecto:

1. Haga clic en **Cambiar delimitador** en la barra de herramientas
2. El diálogo de delimitador se reabre
3. Seleccione un nuevo delimitador
4. El editor re-divide con el nuevo delimitador

### Delimitadores personalizados

Para delimitadores no estándar:

1. Seleccione **Personalizado** en el diálogo de delimitador
2. Ingrese su delimitador (puede ser múltiples caracteres)
3. Marque **Regex** si quiere usar una expresión regular
4. La vista previa se actualiza para mostrar el resultado

**Ejemplos de delimitadores personalizados**:
- `::` - separador de dos puntos dobles
- ` :: ` - dos puntos dobles con espacios
- `\s+` (regex) - cualquier espacio en blanco

### Opciones de espacios

**Preservar espacios**:
- ON: `a, b, c` divide a `["a", " b", " c"]` (espacios preservados)
- OFF: `a, b, c` divide a `["a", "b", "c"]` (espacios recortados)

**Tratar consecutivos como uno**:
- ON: `a,,b` se convierte en `["a", "b"]` (elemento vacío ignorado)
- OFF: `a,,b` se convierte en `["a", "", "b"]` (elemento vacío mantenido)

---

## Consejos y mejores prácticas

### Cuándo usar Merge a nivel de palabra

✅ **Bueno para**:
- Líneas con 10+ elementos estructurados
- Líneas donde las diferencias son difíciles de detectar
- Conflictos de Merge repetidos en el mismo tipo de archivo
- Datos que son lógicamente separados pero formateados como una línea

❌ **No necesario para**:
- Líneas cortas (<5 elementos)
- Líneas con diferencias visuales obvias
- Código donde los saltos de línea son naturales

### Consideraciones de rendimiento

- **< 100 elementos**: Rápido y responsivo
- **100-1000 elementos**: Ligero retraso al abrir
- **1000+ elementos**: Se muestra advertencia de rendimiento, considere dividir el archivo en su lugar

### Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Shift+W` | Abrir Merge a nivel de palabra para línea actual |
| `Ctrl+D` | Cambiar delimitador (dentro del Editor de Merge a nivel de palabra) |
| `Ctrl+[` | Cambio anterior |
| `Ctrl+]` | Siguiente cambio |
| `Ctrl+S` | Guardar y cerrar |
| `Esc` | Cancelar y cerrar |

---

## Solución de problemas

### Delimitador no detectado

**Problema**: La auto-detección selecciona el delimitador incorrecto.

**Solución**:
1. Seleccione manualmente el delimitador correcto de los botones de radio
2. O ingrese un delimitador personalizado
3. Verifique la vista previa para confirmar que es correcto

### Elementos vacíos después de dividir

**Problema**: La división resulta en muchos elementos vacíos.

**Solución**:
1. Active **"Tratar delimitadores consecutivos como uno"**
2. O elija un delimitador diferente
3. Verifique si la preservación de espacios está causando problemas

### Advertencia de línea muy larga

**Problema**: "La línea es muy larga, el Merge a nivel de palabra puede ser lento".

**Solución**:
- Proceda si la línea tiene <5000 elementos (debería estar bien)
- Para líneas más grandes, considere:
  - Dividir el archivo primero
  - Usar una herramienta externa
  - Hacer Merge en trozos más pequeños

### El resultado se ve incorrecto después de guardar

**Problema**: La línea unida no coincide con las expectativas.

**Solución**:
- Verifique la configuración de **Preservar espacios**
- Verifique el delimitador usado para unir
- Para delimitadores regex, el delimitador de unión podría diferir del patrón de división

---

## Funciones relacionadas

- [Editor de Merge](merge-editor.md) - Interfaz principal de Merge de 3 vías
- [Atajos de teclado](../keyboard-shortcuts.md) - Todos los atajos disponibles
- [Conflictos](../concepts/conflicts.md) - Entender conflictos de Merge

---

**¡El Merge a nivel de palabra es una característica única de PyGitMerge** que hace simples los Merges de líneas complejas. ¡Ningún otro cliente de Git ofrece esta capacidad!
