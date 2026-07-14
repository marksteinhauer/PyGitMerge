# Explorador de historial de archivos

El **Explorador de historial de archivos** le permite ver el historial completo de un solo archivo, ver cómo cambió con el tiempo, comparar diferentes versiones y restaurar versiones anteriores.

---

## Resumen

El Explorador de historial de archivos muestra:
- **Línea temporal** de todos los Commits que modificaron el archivo
- **Vista previa de Diff** mostrando qué cambió en cada Commit
- **Filtros** para reducir Commits por fecha, autor, tipo o mensaje
- **Fijar y comparar** para comparar dos versiones cualesquiera
- **Restaurar** para recuperar versiones anteriores
- **Diff lado a lado** para comparación detallada

---

## Abrir historial de archivos

Hay **tres formas** de abrir el Historial de archivos para un archivo:

### Método 1: Desde la pestaña Archivos (Recomendado)
1. Vaya a la pestaña **Archivos**
2. **Clic derecho** en cualquier archivo del árbol
3. Seleccione **"📜 Ver historial del archivo..."**
4. O seleccione un archivo y presione **`Ctrl+H`**

### Método 2: Desde la pestaña Historial
1. Vaya a la pestaña **Historial**
2. **Clic derecho** en cualquier archivo en la lista de archivos del Commit
3. Seleccione **"📜 Ver historial del archivo..."**

### Método 3: Desde la pestaña Cambios
1. Vaya a la pestaña **Cambios**
2. **Clic derecho** en cualquier archivo modificado
3. Seleccione **"📜 Ver historial del archivo..."**

---

## Entender la interfaz

El diálogo de Historial de archivos tiene **tres áreas principales**:

```
┌────────────────────────────────────────────────────────────┐
│  🔍 Filtros: Buscar | Autor | Tipo | ☑Seguir renombrados  │
├──────────────────────┬─────────────────────────────────────┤
│  Línea temporal      │  Vista previa de Diff              │
│  ────────────────    │  ─────────────                     │
│                      │  📊 Diff lado a lado               │
│  ✨ abc1234         │  Comparar con fijado                │
│  feat: Add login    │  Restaurar esta versión             │
│  👤 Juan 🕐 hace 2h │                                     │
│  +25 / -3  [📍][Δ]  │  diff --git a/file.py b/file.py    │
│                      │  --- a/file.py                      │
│  🐛 def5678 📌      │  +++ b/file.py                      │
│  fix: Bug fix       │  @@ -10,5 +10,6 @@                 │
│  👤 María 🕐 hace 1d│  -línea antigua                     │
│  +2 / -8   [📌][Δ]  │  +línea nueva                       │
│                      │                                     │
├──────────────────────┴─────────────────────────────────────┤
│  42 commits | 2025-12-01 a 2026-02-05                     │
└────────────────────────────────────────────────────────────┘
```

### Panel izquierdo: Línea temporal de Commits
Muestra todos los Commits que modificaron el archivo, con:
- **Icono** indicando tipo de Commit (✨ Feature, 🐛 Bugfix, etc.)
- **SHA corto** (primeros 7 caracteres)
- **Mensaje de Commit** (primera línea)
- **Autor** y **fecha relativa** (ej. "hace 2 horas")
- **Estadísticas**: líneas añadidas (+) y eliminadas (-)
- **📍/📌 Botón de fijar** para marcar una versión para comparación
- **Δ Botón de comparar** para comparar con versión fijada

### Panel derecho: Vista previa de Diff
Muestra qué cambió en el Commit seleccionado:
- **Formato de diff unificado** (como `git diff`)
- **Resaltado de sintaxis**:
  - Fondo verde = líneas añadidas (`+`)
  - Fondo rojo = líneas eliminadas (`-`)
  - Fondo gris = encabezados de diff (`@@`)
  - Azul negrita = rutas de archivo (`---`, `+++`)
- **Botones de acción**:
  - **📊 Diff lado a lado**: Abrir diálogo de comparación detallada
  - **Comparar con fijado**: Comparar con versión fijada
  - **Restaurar esta versión**: Restaurar archivo a esta versión

### Inferior: Barra de estado
Muestra cantidad de Commits y rango de fechas: `"42 commits | 2025-12-01 a 2026-02-05"`

---

## Uso básico

### Ver cambios de un Commit

1. **Haga clic en cualquier Commit** en la línea temporal
2. La vista previa de diff se actualiza para mostrar qué cambió
3. Desplácese por el diff para ver todos los cambios

**Lo que ve:**
- Las líneas que fueron **añadidas** se muestran con `+` y fondo verde
- Las líneas que fueron **eliminadas** se muestran con `-` y fondo rojo
- Las líneas sin cambios (contexto) no tienen marca especial

### Entender los tipos de Commit

Los Commits se clasifican automáticamente por su mensaje:

| Icono | Tipo | Ejemplos |
|-------|------|----------|
| ✨ | **Feature** | feat:, add, implement, new |
| 🐛 | **Bugfix** | fix:, bug, hotfix, patch |
| ♻️ | **Refactor** | refactor:, restructure, reorganize |
| 📝 | **Docs** | docs:, documentation, comment |
| 🎨 | **Style** | style:, format, prettier |
| ✅ | **Test** | test:, tests, spec |
| 🔧 | **Chore** | chore:, build, deps |
| 🔀 | **Merge** | Merge pull request, Merge branch |
| ⏪ | **Revert** | revert:, rollback |
| 🎉 | **Initial** | Initial commit |

---

## Características avanzadas

### 1. Filtrar Commits

Use los filtros de la barra de herramientas para reducir Commits:

#### Filtro de búsqueda
- Escriba en el cuadro de **Búsqueda** para filtrar por mensaje de Commit
- Ejemplo: Escriba "login" para encontrar todos los Commits que mencionan "login"
- Insensible a mayúsculas, filtrado en tiempo real

#### Filtro de autor
- Haga clic en el desplegable **Autor**
- Seleccione un autor específico o "Todos los autores"
- Muestra solo Commits de ese autor

#### Filtro de tipo de Commit
- Haga clic en el desplegable **Tipo**
- Seleccione un tipo de Commit (Feature, Bugfix, etc.)
- Muestra solo Commits de ese tipo

#### Seguir renombrados
- **Activado (por defecto)**: Rastrea el archivo a través de renombrados
  - Si `user.py` fue renombrado de `person.py`, ve el historial completo
- **Desactivado**: Se detiene en el límite del renombrado
  - Solo muestra historial después del renombrado

#### Limpiar filtros
- Haga clic en el botón **"Limpiar filtros"** para restablecer todos los filtros
- Vuelve a la vista de historial completo

---

### 2. Flujo de trabajo Fijar y comparar

Compare dos versiones cualesquiera del archivo:

#### Paso 1: Fijar una versión
1. Encuentre la **versión más antigua** que quiere comparar
2. Haga clic en el **📍 botón de fijar** en ese Commit
3. El fondo se vuelve **amarillo**
4. El botón cambia a **📌** (fijado)

#### Paso 2: Comparar
1. Desplácese a un **Commit diferente** (usualmente más nuevo)
2. Haga clic en el **Δ botón de comparar** en ese Commit
3. **O** seleccione el Commit y haga clic en **"Comparar con fijado"** en el encabezado

#### Paso 3: Ver comparación
La vista previa de diff ahora muestra:
```
Comparando:
  DESDE: abc1234 feat: Versión antigua
  HASTA: def5678 feat: Versión nueva

diff --git a/file.py b/file.py
...
```

Esto muestra **todos los cambios entre las dos versiones**, no solo lo que cambió en un Commit.

#### Desfijar
- Haga clic en el botón **📌** de nuevo para desfijar
- Vuelve a la vista normal de "Commit vs padre"

---

### 3. Diálogo de Diff lado a lado

Para una comparación más detallada, use el Diff lado a lado:

1. Seleccione un Commit en la línea temporal
2. Haga clic en el botón **"📊 Diff lado a lado"**
3. Se abre un **nuevo diálogo** mostrando:

**Características:**
- **Panel izquierdo**: Versión padre (antes de este Commit)
- **Panel derecho**: Este Commit (después de los cambios)
- **Desplazamiento sincronizado**: Ambos paneles se desplazan juntos
- **Resaltado de sintaxis**: El código está resaltado (no solo marcadores +/-)
- **Navegación de cambios**: Use botones Anterior/Siguiente para saltar entre cambios
- **Código de colores**:
  - Fondo rojo = líneas eliminadas (panel izquierdo)
  - Fondo verde = líneas añadidas (panel derecho)
  - Fondo amarillo = líneas modificadas

**Atajos de teclado:**
- `F7` = Siguiente cambio
- `Shift+F7` = Cambio anterior
- `Esc` = Cerrar diálogo

---

### 4. Restaurar una versión anterior

Restaure el archivo a cualquier versión histórica:

#### Paso 1: Seleccionar versión
1. Encuentre el Commit con la versión que desea
2. Haga clic en él en la línea temporal para seleccionar

#### Paso 2: Restaurar
1. Haga clic en el botón **"Restaurar esta versión"**
2. Aparece un **diálogo de confirmación** mostrando:
   - SHA y mensaje del Commit
   - Autor y fecha
   - **Advertencia**: Esto sobrescribirá su archivo en el directorio de trabajo

#### Paso 3: Confirmar
1. Revise la información cuidadosamente
2. Haga clic en **"Sí"** para proceder, o **"No"** para cancelar

#### Paso 4: Resultado
Si tiene éxito:
- El archivo en su directorio de trabajo se **reemplaza** con la versión antigua
- El archivo restaurado se pone **automáticamente en stage** (listo para Commit)
- Ve un mensaje de éxito
- **Siguiente paso**: Haga Commit del cambio cuando esté listo

**⚠️ Notas importantes:**
- Esto **sobrescribe** su archivo actual
- Los cambios se ponen en **stage** automáticamente
- Puede **deshacer** con `git reset HEAD <archivo>` si es necesario
- Recuerde **hacer Commit** de la versión restaurada

---

## Flujos de trabajo comunes

### Flujo 1: Encontrar cuándo se introdujo un bug

1. Abra Historial de archivos para el archivo con bugs
2. Use **filtros** para reducir:
   - Filtre por **rango de fechas** si sabe aproximadamente cuándo
   - Filtre por **autor** si sospecha quién
3. Revise Commits en la línea temporal
4. Busque cambios sospechosos en la vista previa de diff
5. Use **Diff lado a lado** para inspección detallada
6. ¿Lo encontró? Anote el SHA del Commit para investigación adicional

### Flujo 2: Restaurar característica funcional

Algo se rompió y quiere volver a cuando funcionaba:

1. Abra Historial de archivos
2. Encuentre la **última versión funcional** (mire los mensajes de Commit)
3. Haga clic en **"Restaurar esta versión"**
4. Confirme la restauración
5. Pruebe el archivo restaurado
6. Si funciona: Haga Commit de la versión restaurada
7. Si no: Pruebe una versión diferente

### Flujo 3: Comparar dos versiones distantes

Vea qué cambió entre v1.0 y v2.0:

1. Abra Historial de archivos
2. Encuentre el **Commit v1.0** (más antiguo)
3. Haga clic en **📍** para fijarlo
4. Encuentre el **Commit v2.0** (más nuevo)
5. Haga clic en **Δ** en v2.0 para comparar
6. Revise todos los cambios entre las dos versiones
7. Use **Diff lado a lado** si necesita detalles

### Flujo 4: Rastrear historial de renombrado

Siga un archivo a través de renombrados:

1. Abra Historial de archivos para `user.py`
2. Asegúrese de que **"Seguir renombrados"** está **activado** (por defecto)
3. Busque Commits con **información de renombrado**:
   - La línea temporal muestra: `[person.py → user.py]`
4. El historial incluye Commits de **antes** del renombrado
5. Puede ver la evolución completa del archivo

---

## Consejos y trucos

### Atajos de teclado
- **`Ctrl+H`**: Abrir Historial de archivos (cuando el archivo está seleccionado)
- **`F7`**: Siguiente cambio (en Diff lado a lado)
- **`Shift+F7`**: Cambio anterior (en Diff lado a lado)
- **`Esc`**: Cerrar diálogo

### Consejos de rendimiento
- Use **filtros** para reducir la cantidad de Commits y carga más rápida
- La línea temporal muestra **100 Commits por defecto** (configurable)
- Los archivos grandes pueden tardar más en cargar

### Entender el Diff
- **Cada Commit** muestra cambios vs su **Commit padre**
- Esto es como ejecutar: `git show <commit>`
- Para el **primer Commit** (raíz), todo el archivo se muestra como "añadido"
- Si fija y compara, ve cambios **entre esos dos Commits**

---

## Solución de problemas

### "No se encontraron Commits"
**Causa**: El archivo aún no tiene historial (recién creado, no commiteado)
**Solución**: Haga Commit del archivo primero, luego vea su historial

### "Archivo no encontrado en el Commit"
**Causa**: El archivo no existía en ese Commit (eliminado o renombrado)
**Solución**:
- Active **"Seguir renombrados"** para rastrear a través de renombrados
- El archivo puede haber sido eliminado en este Commit

### La vista previa de diff está vacía
**Causa**: El Commit no cambió este archivo, o es un Commit raíz con contenido vacío
**Solución**: Seleccione un Commit diferente en la línea temporal

### No puedo restaurar una versión
**Error**: "El archivo tiene modificaciones locales"
**Solución**:
- Haga Commit o Stash de sus cambios actuales primero
- O use `git checkout <archivo>` para descartar cambios locales

---

## Funciones relacionadas

- **[Comparar archivos](file-compare.md)**: Comparar dos archivos cualesquiera
- **[Comparar directorios](directory-compare.md)**: Comparar directorios completos
- **[Vista de historial](history.md)**: Ver historial de Commits del Repository
- **[Checkout de Commit](checkout-commit.md)**: Hacer Checkout de un Commit completo

---

## FAQ

**P: ¿El Historial de archivos funciona para archivos binarios?**
R: Sí, pero los diffs no serán significativos. Verá información del Commit pero sin vista previa de contenido.

**P: ¿Puedo comparar versiones de diferentes Branches?**
R: No directamente en Historial de archivos. Use **Comparar archivos** o **Comparar directorios** para comparaciones entre Branches.

**P: ¿Restaurar un archivo afecta otros archivos?**
R: No, solo se restaura el archivo seleccionado. Los demás archivos permanecen sin cambios.

**P: ¿Puedo restaurar un archivo eliminado?**
R: ¡Sí! Abra Historial de archivos desde el último Commit donde existía, luego restaure desde ahí.
