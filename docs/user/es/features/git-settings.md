# Configuración de Git

El diálogo **Configuración de Git** gestiona todos los ajustes relacionados con Git por separado de las [preferencias de la aplicación](settings.md). Esta separación garantiza que las Preferencias se abran instantáneamente, mientras que los ajustes de Git se cargan en segundo plano.

## Abrir la Configuración de Git

- **Menú:** Edit → Git Configuration...

Al abrir, aparece un diálogo de progreso mientras se leen los valores de configuración de Git desde `git config --global`. Esto evita bloqueos de la interfaz, especialmente en sistemas más lentos.

## Backend de Git

| Backend | Descripción |
|---------|-------------|
| **Auto** (por defecto) | Selección automática del mejor backend |
| **pygit2** | Biblioteca nativa de Python, más rápido |
| **Git CLI** | Usa la herramienta `git` instalada |

## Identidad

- **User Name**: Tu nombre para commits
- **User Email**: Tu dirección de correo electrónico (validación de formato activa)

> **Nota:** Lee y escribe `git config --global user.name / user.email`.

## Valores por Defecto del Repositorio

- **Default Branch**: Nombre de rama predeterminado para nuevos repositorios (por defecto: `main`)
- **Line Endings**: Conversión de finales de línea (`core.autocrlf`)
  - **(not set)** — Sin cambio
  - **true** — CRLF al checkout, LF al commit (Windows)
  - **input** — LF solo al commit (Linux/macOS)
  - **false** — Sin conversión

## Pull & Push

- **Pull Strategy**: Comportamiento de Pull (`pull.rebase`)
  - **false** — Merge (comportamiento predeterminado de Git)
  - **true** — Rebase sobre remoto
  - **merges** — Rebase pero preservar merges locales
- **Push Default**: Comportamiento de Push (`push.default`)
  - **simple** — Push rama actual a upstream
  - **current** — Push a rama remota del mismo nombre
  - **matching** — Push todas las ramas coincidentes

## Configuración de Clone

- **Default Clone Directory**: Directorio predeterminado para `git clone` (validación de ruta activa)

## Advertencias

- **Warn about uncommitted changes when switching branches**: Advertencia al cambiar de rama con cambios sin guardar (por defecto: activado)

## Git Aliases

Administra aliases globales de Git (`git config --global alias.*`):
- La tabla muestra todos los aliases configurados con nombre y comando
- **Add**: Añadir un nuevo alias
- **Remove**: Eliminar el alias seleccionado

Los aliases se escriben en la configuración de Git al guardar (OK).

## Restaurar Valores por Defecto

Haz clic en **Restore Defaults** para restablecer los ajustes de comportamiento (backend, rama, finales de línea, pull/push) a sus valores predeterminados.

> **Nota:** La identidad de Git y los Aliases de Git no se restablecen, ya que sería demasiado destructivo.

## Próximos Pasos

- Personaliza la apariencia y el editor en la [Configuración](settings.md)
- Explora los [Atajos de teclado](../keyboard-shortcuts.md)
- Conoce las [Operaciones remotas](remote-operations.md)
