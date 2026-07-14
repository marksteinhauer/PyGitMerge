# Stash

**Stash** le permite guardar temporalmente trabajo sin Commit sin hacer Commit. Es como un portapapeles para sus cambios.

## Cuándo usar Stash

### Cambiar de Branches
Está trabajando en un feature pero necesita arreglar rápidamente un bug en otro Branch. Haga Stash de su trabajo, arregle el bug, luego restaure su trabajo.

### Hacer Pull de actualizaciones
Tiene cambios locales pero necesita Pull del Remote. Stash, Pull, luego restaurar.

### Experimentar
¿Quiere probar algo pero mantener su trabajo actual seguro? Haga Stash primero.

### Limpiar
¿Necesita un directorio de trabajo limpio temporalmente? Haga Stash de todo.

## Hacer Stash de cambios

### Stash de todos los cambios

1. **Git → Stash...** (`Ctrl+Shift+S`), o
2. Haga clic en el botón **Stash** en la barra lateral

Todos sus archivos modificados se guardan en el Stash y su directorio de trabajo queda limpio.

### Stash con mensaje

Al hacer Stash, puede añadir una descripción:
1. Elija **Stash con mensaje**
2. Ingrese una descripción como "WIP: feature de perfil de usuario"
3. Haga clic en **Stash**

Los mensajes le ayudan a recordar qué contiene cada Stash.

### Qué se guarda en Stash

Por defecto:
- Archivos rastreados modificados ✓
- Cambios con stage ✓
- Archivos sin rastrear ✗ (opcional)
- Archivos ignorados ✗

Para incluir archivos sin rastrear, marque la opción "Incluir sin rastrear".

## El Panel de Stash

En la barra lateral izquierda, expanda **Stashes** para ver sus Stashes guardados:

```
Stashes
├── stash@{0}: WIP: feature de perfil de usuario
├── stash@{1}: Intento de arreglo rápido
└── stash@{2}: Cambios experimentales
```

El Stash más reciente está arriba (índice 0).

## Ver contenido del Stash

Antes de restaurar, puede ver qué hay en un Stash:

1. Haga clic en el Stash en el panel
2. Vea la lista de archivos modificados
3. Haga clic en un archivo para ver el diff

## Restaurar cambios guardados en Stash

### Apply (mantener Stash)

Restaura los cambios pero mantiene el Stash para después:

1. Clic derecho en el Stash
2. Seleccione **Apply**

Use esto cuando pueda necesitar los mismos cambios de nuevo.

### Pop (aplicar y eliminar)

Restaura los cambios y elimina el Stash:

1. Clic derecho en el Stash
2. Seleccione **Pop**

Use esto para escenarios normales de "restaurar mi trabajo".

### Diferencias

| Acción | Restaura cambios | Elimina Stash |
|--------|------------------|---------------|
| Apply | Sí | No |
| Pop | Sí | Sí |

## Eliminar Stashes

### Eliminar un Stash

1. Clic derecho en el Stash
2. Seleccione **Eliminar**
3. Confirme

### Limpiar todos los Stashes

1. Clic derecho en la cabecera **Stashes**
2. Seleccione **Limpiar todos los Stashes**
3. Confirme

> **Advertencia:** ¡Los Stashes eliminados no pueden recuperarse!

## Crear Branches desde Stashes

Si su Stash ha crecido en algo significativo:

1. Clic derecho en el Stash
2. Seleccione **Crear Branch desde Stash**
3. Ingrese un nombre de Branch
4. El Stash se aplica al nuevo Branch

Esto es útil cuando se da cuenta de que su "experimento rápido" debería ser un Feature Branch propio.

## Conflictos de Stash

Cuando aplica o hace Pop de un Stash, pueden ocurrir conflictos si:
- El archivo fue modificado tanto en el Stash como en su Branch actual
- El Stash fue creado en un Branch diferente

Resuelva conflictos como conflictos de Merge - se abrirá el Merge Editor.

## Flujos de trabajo comunes

### Cambio rápido de Branch

```
1. Trabajando en feature...
2. Llega reporte de bug urgente
3. Stash (guardar trabajo actual)
4. Cambiar a Branch main
5. Arreglar bug, Commit
6. Cambiar de vuelta a Feature Branch
7. Pop Stash (restaurar trabajo)
8. Continuar desarrollo del feature
```

### Pull seguro

```
1. Tiene cambios locales
2. Hacer Stash de cambios
3. Pull del Remote
4. Pop Stash
5. Resolver conflictos si hay
```

## Mejores prácticas

### Añadir mensajes
Siempre describa qué guardó en Stash. "WIP en feature de login" es mucho mejor que el predeterminado "WIP on branch-name: commit-message".

### No acumular Stashes
Los Stashes son almacenamiento temporal, no a largo plazo. Si tiene muchos Stashes, considere crear Branches propios en su lugar.

### Revisar antes de Pop
Ver contenido del Stash antes de restaurar. Asegúrese de aplicar el correcto.

### Hacer Stash frecuentemente
Al cambiar de contexto, haga Stash generosamente. Es rápido y reversible.

## Próximos pasos

- Aprenda sobre [Branches](../concepts/branches.md) para separación de trabajo a largo plazo
- Entienda la [Vista de Cambios](changes-view.md) para hacer Commit en lugar de Stash
- Explore [Atajos de teclado](../keyboard-shortcuts.md) para Stash rápido
