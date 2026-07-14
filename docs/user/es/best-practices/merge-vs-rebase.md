# Merge vs. Rebase

Ambas operaciones integran cambios de un Branch a otro, pero de manera diferente. La elección depende de la situación y las convenciones del equipo.

## De un vistazo

[📋 Mostrar tarjeta de referencia rápida](card:merge-vs-rebase)

## Decisión rápida

| Situación | Recomendación |
|-----------|---------------|
| Branch ya fue pusheado/compartido | **MERGE** |
| Branch es solo local | Rebase está OK |
| Quiere historial lineal | Rebase |
| Está inseguro | **MERGE** (siempre seguro) |

---

## La diferencia

### Merge

Crea un nuevo "Merge-Commit" que conecta ambos Branches.

```
Antes:
main    ----A----B
                  \
feature            C----D

Después:
main    ----A----B-----------M
                  \         /
feature            C----D--/

M = Merge-Commit (tiene dos padres)
```

**Ventajas:**
- Preserva el historial completo
- Seguro - no cambia Commits existentes
- Muestra cuándo se fusionaron los Branches

**Desventajas:**
- Puede llevar a un historial "contaminado"
- Muchos Merge-Commits en proyectos activos

---

### Rebase

"Transplanta" sus Commits al Branch objetivo, como si se hubieran hecho allí.

```
Antes:
main    ----A----B
                  \
feature            C----D

Después:
main    ----A----B
                  \
feature            C'---D' (¡nuevos IDs de Commit!)
```

**Ventajas:**
- Historial limpio y lineal
- Más fácil de leer y entender
- Sin Merge-Commits

**Desventajas:**
- Cambia IDs de Commits (reescribe el historial)
- Puede causar problemas si el Branch fue compartido
- Más complicado con conflictos

---

## Árbol de decisión

```
                    ┌─────────────────────────────────────┐
                    │ ¿El Branch ya fue pusheado          │
                    │ o compartido con otros?             │
                    └──────────────┬──────────────────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
                   SÍ             NO         INSEGURO
                    │              │              │
                    ▼              ▼              ▼
               ┌────────┐    ┌─────────┐    ┌────────┐
               │ MERGE  │    │ Seguir  │    │ MERGE  │
               └────────┘    │ evaluan.│    └────────┘
                             └────┬────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │ ¿Quiere un historial      │
                    │ lineal sin Merge-         │
                    │ Commits?                  │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────┼─────────────┐
                    │             │             │
                   SÍ            NO         IGUAL
                    │             │             │
                    ▼             ▼             ▼
               ┌────────┐   ┌────────┐    ┌────────┐
               │ REBASE │   │ MERGE  │    │ MERGE  │
               └────────┘   └────────┘    └────────┘
```

---

## La regla de oro

> **¡Nunca reescriba el historial público!**

Si otros ya hicieron Pull de su Branch, un Rebase causará problemas. Sus copias locales ya no coincidirán con el Remote.

**Recuerde:** Rebase ANTES del Push, Merge DESPUÉS del Push.

---

## ¿Cuándo usar qué?

### Use MERGE cuando:

- El Branch ya fue pusheado/compartido
- Quiere preservar el historial de desarrollo original
- Es un Branch de larga duración (ej. develop)
- Trabaja en un equipo sin política estricta de Rebase
- Está inseguro

### Use REBASE cuando:

- El Branch es solo local y no fue compartido
- Quiere un historial limpio y lineal
- Quiere "limpiar" sus Commits antes del Merge
- Su equipo usa un workflow basado en Rebase

---

## En PyGitMerge

### Realizar Merge

1. Checkout al Branch objetivo (ej. main)
2. Clic derecho en el Branch que quiere hacer Merge
3. Seleccionar "Merge into main"

O: Git Menu > Merge

### Realizar Rebase

1. Checkout al Branch que será rebased
2. Clic derecho en el Branch objetivo (ej. main)
3. Seleccionar "Rebase current onto this"

O: Git Menu > Rebase

---

## Conflictos

Tanto Merge como Rebase pueden generar conflictos.

**Con Merge:** Resuelve todos los conflictos una vez y crea un Merge-Commit.

**Con Rebase:** Puede que necesite resolver conflictos para cada Commit individualmente, ya que los Commits se aplican uno por uno.

---

## Convenciones de equipo

Diferentes equipos tienen diferentes preferencias:

| Estilo de equipo | Recomendación |
|------------------|---------------|
| "Historial limpio" | Rebase antes de Merge (Squash-Merge) |
| "Historial completo" | Solo Merge |
| "Flexible" | Dependiendo de la situación |

Lo importante es que el equipo esté de acuerdo.

---

## Resumen

| Aspecto | Merge | Rebase |
|---------|-------|--------|
| Cambia historial | No | Sí |
| Crea Merge-Commit | Sí | No |
| Seguro en Branches compartidos | Sí | No |
| Historial lineal | No | Sí |
| Resolución de conflictos | Una vez | Por Commit |
| Complejidad | Baja | Media |

---

## Véase también

- [Glosario: Merge](../glossary.md#merge)
- [Glosario: Rebase](../glossary.md#rebase)
- [Entender Merging](../concepts/merging.md)
- [Entender Rebasing](../concepts/rebasing.md)
