# Resolución de Fusiones

La ventana **Merge Resolution** es el centro neurálgico de PyGitMerge para manejar conflictos de fusión. Te proporciona una visión general de todos los archivos en conflicto y te permite resolverlos uno por uno.

## Abrir la Ventana de Resolución de Fusiones

La ventana se abre automáticamente cuando una fusión produce conflictos. También puedes abrirla desde el menú cuando se detecta una fusión sin terminar.

## Diseño

La ventana está dividida en dos áreas principales:

### Panel Izquierdo: Lista de Conflictos

Una tabla que muestra todos los archivos en conflicto con:

| Columna | Descripción |
|---------|-------------|
| **Archivo** | Ruta del archivo en conflicto |
| **Tipo** | El tipo de conflicto (contenido, eliminación/modificación, etc.) |
| **Estado** | Si el conflicto está resuelto o aún está pendiente |

Los archivos resueltos se muestran con fondo verde, los pendientes con uno amarillo.

### Panel Derecho: Vista Previa de Diferencias

Cuando seleccionas un archivo en la lista de conflictos, el panel derecho muestra una vista previa de **diff unificado** — una vista codificada por colores de los cambios:

- **Líneas verdes** (`+`) — Contenido agregado
- **Líneas rojas** (`-`) — Contenido eliminado
- **Encabezados azules** (`@@`) — Marcadores de sección que muestran dónde ocurren los cambios

Esta vista previa te ayuda a comprender el conflicto antes de abrir el editor completo.

## Resolver Conflictos

### Vista Previa Rápida (Un Clic)

Haz clic en un archivo en la lista de conflictos para ver su diff unificado en el lado derecho. Esto te permite escanear rápidamente los conflictos.

### Abrir Merge Editor

Hay tres formas de abrir el [editor de merge de 3 vías](merge-editor.md) completo para un conflicto:

1. **Doble clic** en un archivo de la lista de conflictos
2. Clic en el botón **Ver / Resolver – Abrir editor de merge** debajo de la lista de conflictos
3. Clic en el botón **Abrir editor de merge** en la parte superior derecha de la vista previa del diff

En el editor de merge puedes:

- Ver ambas versiones lado a lado
- Aceptar cambios de cualquiera de los lados
- Editar manualmente el resultado
- Usar la versión base para contexto

Después de guardar en el Merge Editor, el conflicto se marca como resuelto y se prepara automáticamente.

## Barra de Herramientas

| Elemento | Descripción |
|----------|-------------|
| **Actualizar** | Recargar la lista de conflictos (por ejemplo, después de resolver un conflicto externamente) |
| **Barra de estado** | Muestra el progreso: "3/7 conflictos resueltos (4 restantes)" |
| **?** | Abrir esta página de ayuda |

La barra de estado se vuelve verde cuando todos los conflictos están resueltos.

## Botones Inferiores

### Abortar Fusión

Cancela toda la fusión y reinicia tu directorio de trabajo al estado anterior al inicio de la fusión. **Todas las resoluciones de conflictos se perderán.**

Úsalo cuando te des cuenta de que la fusión fue prematura o se fusionaron las ramas equivocadas.

### Completar Fusión

Disponible solo cuando **todos los conflictos están resueltos**. Crea el commit de fusión y termina la fusión.

Antes de completar, PyGitMerge solicita confirmación y muestra qué ramas se están fusionando.

## Flujo de Trabajo Típico

1. **Escanear** — Revisa la lista de conflictos para ver qué archivos están afectados
2. **Vista Previa** — Haz clic en los archivos para ver la vista previa de diferencias en el lado derecho
3. **Resolver** — Haz doble clic en cada archivo para abrir el Merge Editor y resolverlo
4. **Verificar** — Comprueba que la barra de estado muestra todos los conflictos resueltos
5. **Completar** — Haz clic en **Completar Fusión** para crear el commit de fusión

## Consejos

### Comienza con Conflictos Simples
Resuelve primero los conflictos fáciles (cambios de una sola línea, solo espacios en blanco) para ganar impulso.

### Usa la Vista Previa
La vista previa de diferencias te ayuda a priorizar — aborda primero los cambios más pequeños para reducir la lista rápidamente.

### No Entres en Pánico con Muchos Conflictos
Un gran número de conflictos a menudo incluye muchos triviales. La lista de conflictos te ayuda a trabajar a través de ellos de manera sistemática.

### Cierra de Forma Segura
Si cierras la ventana mientras quedan conflictos, PyGitMerge solicita confirmación. La fusión permanece en progreso — puedes reabrir la ventana de resolución más tarde para continuar.

## Temas Relacionados

- [Merge Editor](merge-editor.md) — El editor de 3 vías para resolver conflictos individuales
- [Conflictos](../concepts/conflicts.md) — Por qué ocurren los conflictos y cómo prevenirlos
- [Fusión](../concepts/merging.md) — Información general sobre la fusión en Git
