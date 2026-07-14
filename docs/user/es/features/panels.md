# Paneles colapsables

PyGitMerge usa **paneles colapsables** para maximizar el espacio de trabajo mientras mantiene las herramientas esenciales accesibles. Los paneles se colapsan automáticamente a una franja delgada cuando se redimensionan, evitando pérdidas accidentales y proporcionando una forma clara de restaurarlos.

## Resumen

Dos paneles principales pueden colapsarse:

1. **Panel de Branches** (lado izquierdo) - Muestra Branches y Tags
2. **Panel de archivos modificados** (lado derecho, solo pestaña Historial) - Muestra archivos modificados en el Commit seleccionado

## Cómo funcionan los paneles

### Colapso automático

Cuando arrastra un manejador de splitter para redimensionar un panel:

- **Por debajo de 100px de ancho**: El panel se colapsa automáticamente a una **franja vertical de 28px**
- **La franja muestra**: Icono (🌳 para Branches, 📄 para Archivos modificados) y etiqueta de texto vertical
- **Retroalimentación visual**: La franja colapsada siempre es visible y clickeable

### Expandir paneles

Restaure un panel colapsado mediante:

1. **Clic en la franja colapsada** - Se expande al ancho predeterminado (250px)
2. **Use el menú Ver** - Seleccione "Panel de Branches" o "Panel de archivos modificados"
3. **Use atajos de teclado**:
   - `Ctrl+Shift+B` - Alternar panel de Branches
   - `Ctrl+E` - Alternar panel de archivos modificados (solo pestaña Historial)
4. **Arrastre el splitter** - Expanda manualmente arrastrando más allá de 100px

### Integración con menú

El menú **Ver** muestra la visibilidad de los paneles:

```
Ver
  ...
  ✓ Panel de Branches         Ctrl+Shift+B
  ✓ Panel de archivos         Ctrl+E
```

- **Marca de verificación** (✓) indica que el panel está expandido
- **Sin marca** indica que el panel está colapsado
- Las marcas se actualizan automáticamente cuando los paneles se colapsan/expanden

## Panel de Branches

### Ubicación
Lado izquierdo de la ventana principal (visible en todas las pestañas)

### Contiene
- Lista de Branches con indicador del Branch actual
- Sección de Tags
- Operaciones de Branch (checkout, crear, Merge, etc.)

### Atajo de teclado
`Ctrl+Shift+B` - Alternar visibilidad

### Cuándo colapsar
- Al ver detalles de Commit y necesitar más espacio horizontal
- Al enfocarse en cambios de archivos o conflictos de Merge
- Al trabajar con diffs anchos

### Cuándo expandir
- Al cambiar de Branches
- Al crear o gestionar Branches/Tags
- Al comparar Branches

## Panel de archivos modificados

### Ubicación
Lado derecho de la pestaña Historial (solo visible en vista de Historial)

### Contiene
- Lista de archivos modificados en el Commit seleccionado
- Indicadores de estado de archivo (añadido, modificado, eliminado)
- Acciones rápidas (ver, comparar, abrir en editor)

### Atajo de teclado
`Ctrl+E` - Alternar visibilidad

### Cuándo colapsar
- Al ver mensajes de Commit y el graph
- Al enfocarse en metadatos del Commit
- Al trabajar con pantallas estrechas

### Cuándo expandir
- Al revisar cambios del Commit
- Al comparar archivos entre Commits
- Al investigar modificaciones específicas de archivos

## Persistencia del estado del panel

Los estados de los paneles (expandido/colapsado) **no** se persisten entre sesiones. Todos los paneles comienzan expandidos cuando usted:
- Abre un Repository
- Inicia PyGitMerge
- Cambia de Repository

Esto asegura un punto de partida consistente y evita confusión por paneles ocultos.

## Consejos y mejores prácticas

### Indicadores visuales
Los paneles colapsados muestran **señales visuales claras**:
- Franja vertical delgada (28px de ancho)
- Icono grande en la parte superior (🌳 o 📄)
- Etiqueta de texto vertical
- El cursor del ratón cambia a puntero (clickeable)

### Gestión del espacio de trabajo
- **Panel de Branches**: Colapse cuando no necesite cambiar de Branches frecuentemente
- **Panel de archivos modificados**: Mantenga expandido al revisar historial de Commits
- **Atajos de teclado**: La forma más rápida de alternar paneles durante el trabajo

### Optimización del espacio de pantalla
Para pantallas estrechas o ventanas lado a lado:
1. Colapse el panel de Branches con `Ctrl+Shift+B`
2. Colapse el panel de archivos modificados con `Ctrl+E`
3. Use atajos de teclado para alternar cuando sea necesario
4. Los paneles se restauran a anchos predeterminados razonables

### Prevenir colapso accidental
Los paneles se colapsan automáticamente solo cuando se arrastran por debajo de 100px. Este umbral:
- Previene colapso accidental durante redimensionamiento normal
- Proporciona colapso intencional cuando se desea
- Asegura que los paneles no desaparezcan inesperadamente

### Encontrar paneles colapsados
Si un panel parece faltar:
1. Busque la **franja vertical de 28px** a la izquierda (Branches) o derecha (Archivos modificados)
2. Verifique las marcas del **menú Ver** para ver qué paneles están colapsados
3. Use **atajos de teclado** para restaurar paneles rápidamente
4. Haga clic directamente en la **franja colapsada**

## Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+Shift+B` | Alternar panel de Branches |
| `Ctrl+E` | Alternar panel de archivos modificados (solo pestaña Historial) |

## Solución de problemas

### El panel no se expande
- Asegúrese de estar en la pestaña correcta (Archivos modificados solo funciona en pestaña Historial)
- Intente usar el menú Ver en lugar del atajo de teclado
- Verifique que el Repository esté abierto (los paneles están deshabilitados sin repo)

### El panel sigue colapsándose
- No arrastre el splitter por debajo de 100px de ancho
- Use atajos de teclado para alternar en su lugar
- Establezca anchos de panel más amplios arrastrando antes de colapsar

### No encuentro la franja del panel colapsado
- Mire los bordes de la ventana principal (izquierda para Branches, derecha para Archivos modificados en Historial)
- La franja es delgada (28px) pero siempre visible cuando está colapsada
- Verifique el menú Ver para confirmar el estado del panel

## Ver también

- [Vista de historial](history.md) - Trabajar con historial de Commits
- [Branches](branches.md) - Gestionar Branches y Tags
- [Atajos de teclado](../keyboard-shortcuts.md) - Todos los atajos de teclado
- [Configuración](settings.md) - Personalizar PyGitMerge
