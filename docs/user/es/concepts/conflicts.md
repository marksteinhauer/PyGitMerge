# Conflictos de Merge

Un **conflicto de Merge** ocurre cuando Git no puede combinar automáticamente cambios de dos Branches. Debe indicarle a Git qué cambios conservar.

## Por qué ocurren los conflictos

### Mismas líneas modificadas
Ambos Branches cambiaron las mismas líneas del mismo archivo. Git no sabe cuál versión es correcta.

```python
# Branch A cambió la línea 5 a:
def calculate(x):
    return x * 2

# Branch B cambió la línea 5 a:
def calculate(x):
    return x + 10
```

### Archivo eliminado vs. modificado
Un Branch eliminó un archivo que otro Branch modificó.

### Ambos añadieron el mismo archivo
Ambos Branches crearon un archivo con el mismo nombre pero diferente contenido.

## Reconocer conflictos

Cuando un Merge tiene conflictos, PyGitMerge muestra:
- Un mensaje de advertencia de que existen conflictos
- Archivos en conflicto resaltados en la vista de Cambios
- Un ícono de conflicto junto a cada archivo en conflicto

## Marcadores de conflicto

Si abre un archivo en conflicto en un editor de texto, verá marcadores:

```
<<<<<<< HEAD
Este es el código de su Branch actual (ours)
=======
Este es el código del Branch entrante (theirs)
>>>>>>> feature-branch
```

- **`<<<<<<< HEAD`** - Inicio de la versión de su Branch actual
- **`=======`** - Separador entre versiones
- **`>>>>>>> feature-branch`** - Fin, mostrando el nombre del Branch entrante

## Resolver conflictos en PyGitMerge

### Paso 1: Abrir el Merge Editor

1. En la vista de Cambios, clic derecho en un archivo en conflicto
2. Seleccione **Resolver Conflicto** o **Abrir en Merge Editor**

El [Merge Editor](../features/merge-editor.md) se abre con tres paneles:
- **Izquierda (Ours)**: La versión de su Branch actual
- **Centro (Result)**: El resultado final del Merge que está construyendo
- **Derecha (Theirs)**: La versión del Branch entrante

### Paso 2: Navegar conflictos

Use la barra de navegación para saltar entre conflictos:
- **Alt+Down** - Siguiente conflicto
- **Alt+Up** - Conflicto anterior

Cada conflicto está resaltado en el editor.

### Paso 3: Resolver cada conflicto

Para cada conflicto, tiene opciones:

| Acción | Teclado | Descripción |
|--------|---------|-------------|
| Accept Ours | `Alt+1` | Mantener la versión de su Branch actual |
| Accept Theirs | `Alt+2` | Tomar la versión del Branch entrante |
| Accept Both | `Alt+3` | Incluir ambas versiones |
| Edición manual | (escribir en panel central) | Crear una resolución personalizada |

### Paso 4: Guardar y marcar como resuelto

1. Haga clic en **Guardar** (`Ctrl+S`) cuando todos los conflictos estén resueltos
2. El archivo se marca como resuelto
3. Repita para otros archivos en conflicto

### Paso 5: Completar el Merge

Una vez resueltos todos los archivos:
1. Vuelva a la vista de Cambios
2. Los archivos resueltos deberían estar en stage
3. Haga clic en **Commit** para completar el Merge

## Estrategias de resolución

### Accept Ours
Elija esto cuando:
- Su versión es definitivamente correcta
- Los cambios entrantes deben descartarse

### Accept Theirs
Elija esto cuando:
- La versión entrante es correcta
- Sus cambios deben ser reemplazados

### Accept Both
Elija esto cuando:
- Ambos cambios deben conservarse
- Los cambios no conflictúan semánticamente (ej. dos declaraciones de import diferentes)

### Resolución manual
Elija esto cuando:
- Necesita combinar partes de ambas versiones
- Ninguna versión sola es correcta
- Necesita escribir algo completamente nuevo

## Sugerencias inteligentes

PyGitMerge puede detectar ciertos patrones y sugerir resoluciones:

- **Contenido idéntico**: Ambos lados hicieron el mismo cambio (tomar cualquiera)
- **Solo espacios en blanco**: Las diferencias son solo formato (elegir uno)
- **Declaraciones import**: Ambos añadieron imports (combinar y ordenar)

Busque el banner de sugerencia sobre el Merge Editor.

## Consejos para resolución de conflictos más fácil

### Prevenir conflictos
- Haga Merge de `main` en su Branch frecuentemente
- Coordine con compañeros de equipo quién cambia qué archivos
- Mantenga los cambios pequeños y enfocados

### Entender el contexto
- Mire el código circundante, no solo las líneas en conflicto
- Revise los mensajes de Commit para entender por qué se hicieron los cambios
- Vea la versión base (activar vista de 4 vías) para ver el original

### Probar después de resolver
- Ejecute sus pruebas después de resolver conflictos
- El código mergeado puede ser sintácticamente correcto pero lógicamente incorrecto

## Escenarios comunes

### El mismo fix aplicado dos veces
Ambos Branches corrigieron el mismo bug. Acepte cualquier versión - son idénticas.

### Cambios desactualizados
Su Branch modificó código que fue refactorizado en main. Puede necesitar rehacer sus cambios en la nueva estructura.

### Features en conflicto
Dos features tocaron la misma área. Necesitará combinarlos cuidadosamente, posiblemente reescribiendo partes.

## Próximos pasos

- Domine el [Merge Editor](../features/merge-editor.md) para resolución eficiente
- Aprenda sobre [Branches](branches.md) y cómo mantenerlos actualizados
- Explore [Stash](../features/stash.md) para guardar trabajo antes de Merges riesgosos
