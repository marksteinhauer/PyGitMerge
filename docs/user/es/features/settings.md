# Configuración

La **Configuración** (Preferences) permite personalizar PyGitMerge según tu forma de trabajar. El diálogo utiliza una navegación lateral con 5 páginas.

> **Nota:** La configuración relacionada con Git (identidad, aliases, comportamiento pull/push) se encuentra en un diálogo separado: [Configuración de Git](git-settings.md).

## Abrir Configuración

- **Menú:** Edit → Preferences
- **Atajo de teclado:** `Ctrl+,`

## Apariencia (Appearance)

### Tema

Elige el esquema de colores:
- **System** - Sigue la configuración del sistema (claro/oscuro)
- **Light** - Tema claro
- **Warm Light** - Tema cálido claro (por defecto)
- **Dark** - Tema oscuro
- **Midnight** - Tema muy oscuro

El tema se aplica en vivo. Al hacer clic en **Cancel** se restaura el tema anterior.

### Idioma

Elige el idioma de la interfaz:
- **English** - Inglés (por defecto)
- **Deutsch** - Alemán
- **Español** - Español
- **Français** - Francés

Los cambios de idioma se aplican inmediatamente a todas las etiquetas — no se requiere reinicio. Al hacer clic en **Cancel** se restaura el idioma anterior.

### Panel de Repositorios

- **Max Recent Repositories**: Número de repositorios en el Panel de Repositorios (5-200, por defecto: 20)

## Editor

### Editor de Código

- **Font**: Fuente monoespaciada para la visualización de código
- **Font Size**: Tamaño de fuente en puntos (6-72 pt, por defecto: 10)
- **Tab Width**: Número de espacios por carácter Tab (2-8, por defecto: 4)
- **Show line numbers**: Mostrar números de línea (por defecto: activado)
- **Syntax highlighting**: Resaltado de sintaxis (por defecto: activado)
- **Show whitespace characters**: Hacer visibles los caracteres de espacio en blanco
- **Auto-indent**: Sangría automática

### Editor de Merge

- **Show word-level differences**: Resaltar cambios a nivel de palabra dentro de líneas modificadas
- **Automatically stage files after saving**: Añadir automáticamente conflictos resueltos al área de staging (por defecto: activado)

### Rendimiento

- **Diff Cache Size**: Número máximo de diffs en caché (por defecto: 100)

> **Nota:** Esta configuración se aplica a todas las vistas de código: Visor de Diff, Vista de archivos y Editor de Merge.

## Atajos de teclado (Shortcuts)

Todos los atajos de teclado se pueden personalizar:

1. Selecciona una entrada en el árbol
2. Haz clic en el campo de atajo y presiona la combinación de teclas deseada
3. Haz clic en **Assign** para aplicar
4. Haz clic en **Reset** para restaurar un atajo individual

Los atajos modificados se muestran en **negrita**. Los cambios se aplican inmediatamente.

### Categorías

- **File**: Operaciones de archivo (Abrir, Cerrar, Salir)
- **Edit**: Editar (Deshacer, Rehacer, Preferencias)
- **View**: Vista (Alternar paneles)
- **Git**: Operaciones de Git (Commit, Fetch, Pull, Push)
- **Merge Editor**: Resolución de conflictos (Navegación, Acciones)

## Herramientas Externas

### Diff Tool

Programa externo para comparación de archivos. PyGitMerge detecta automáticamente las herramientas instaladas.

### Merge Tool

Programa externo para merges de tres vías.

### Editor Externo

Editor de texto externo (ej. `code`, `vim`, `nano`, `gedit`).

**Herramientas soportadas:**
- **meld** - Herramienta gráfica de Diff/Merge (recomendada)
- **kdiff3** - Herramienta de Diff/Merge de KDE
- **kompare** - Herramienta de Diff de KDE
- **diffuse** - Herramienta de Diff GTK
- **code** - Visual Studio Code
- **vimdiff** - Diff/Merge basado en Vim

## Avanzado (Advanced)

### Nivel de Log

| Nivel | Descripción |
|-------|-------------|
| **DEBUG** | Todos los detalles (para depuración) |
| **INFO** | Eventos normales (por defecto) |
| **WARNING** | Solo advertencias y errores |
| **ERROR** | Solo errores |

## Reconocer Valores Modificados

Las configuraciones que difieren de su valor predeterminado se marcan con una **etiqueta en negrita**. Esto permite ver de un vistazo qué valores han sido personalizados.

## Restaurar Valores por Defecto

Haz clic en **Restore Defaults** para restablecer la configuración de la página actual a sus valores predeterminados.

> **Nota:** Esto solo restablece la configuración de la aplicación de la página actual. La configuración de Git se gestiona por separado en [Configuración de Git](git-settings.md).

### Restablecer Toda la Configuración

1. Cierra PyGitMerge
2. Elimina el archivo de configuración:
   - **Linux**: `~/.config/PyGitMerge/PyGitMerge.conf`
   - **macOS**: `~/Library/Preferences/PyGitMerge.plist`
   - **Windows**: Registro o `%APPDATA%\PyGitMerge`
3. Reinicia PyGitMerge

## Próximos Pasos

- Configura la identidad de Git y los aliases en [Configuración de Git](git-settings.md)
- Explora los [Atajos de teclado](../keyboard-shortcuts.md)
- Conoce el [Editor de Merge](merge-editor.md)
- Lee los consejos de [Solución de problemas](../troubleshooting/common-issues.md)
