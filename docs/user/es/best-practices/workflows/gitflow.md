# GitFlow

GitFlow es un workflow estructurado con tipos de Branch claramente definidos y reglas. Es especialmente adecuado para software con ciclos de release planificados.

---

## Resumen

| Aspecto | Detalles |
|---------|----------|
| Complejidad | Alta |
| Branches | main, develop, feature, release, hotfix |
| Ideal para | Releases planificados, equipos grandes |

---

## Los Branches

### main

- Contiene solo **código de producción**
- Cada Commit es un release (con Tag)
- Solo Merges desde release o hotfix
- **¡Nunca commitear directamente!**

### develop

- **Branch de integración** para Features
- Base para nuevos Feature-Branches
- Siempre debe compilar/funcionar
- Desde aquí se crean los Release-Branches

### feature/*

- Para **nuevas funcionalidades**
- Crear desde: develop
- Hacer Merge a: develop
- Nomenclatura: `feature/JIRA-123-descripcion`

### release/*

- Para **preparación de release**
- Crear desde: develop
- Hacer Merge a: main Y develop
- Solo Bugfixes, sin nuevas funcionalidades
- Nomenclatura: `release/1.2.0`

### hotfix/*

- Para **correcciones críticas de producción**
- Crear desde: main
- Hacer Merge a: main Y develop
- Nomenclatura: `hotfix/critical-fix`

---

## Visualización

```
main     ----●-----------------------●---------●----
              \                     / \       /
hotfix         \                   /   ●-----/
                \                 /
release          \         ●----●
                  \       /      \
develop  ----------●-----●--------●---------●----
                    \   /
feature              ●-●
```

---

## El workflow

### Desarrollar Feature

1. **Crear Branch desde develop:**
   ```
   Checkout develop
   Create branch: feature/mi-feature
   ```

2. **Desarrollar y commitear**

3. **Hacer Merge a develop:**
   ```
   Checkout develop
   Merge feature/mi-feature
   Delete feature/mi-feature
   ```

### Preparar Release

1. **Crear Branch desde develop:**
   ```
   Checkout develop
   Create branch: release/1.2.0
   ```

2. **Últimos ajustes** (¡solo Bugfixes!)

3. **Hacer Merge a main Y develop:**
   ```
   Checkout main
   Merge release/1.2.0
   Tag: v1.2.0

   Checkout develop
   Merge release/1.2.0
   Delete release/1.2.0
   ```

### Hotfix (Emergencia)

1. **Crear Branch desde main:**
   ```
   Checkout main
   Create branch: hotfix/bug-critico
   ```

2. **Implementar corrección y probar**

3. **Hacer Merge a main Y develop:**
   ```
   Checkout main
   Merge hotfix/bug-critico
   Tag: v1.2.1

   Checkout develop
   Merge hotfix/bug-critico
   Delete hotfix/bug-critico
   ```

---

## En PyGitMerge

### Crear Feature-Branch

1. Checkout a develop
2. Clic derecho > Create Branch
3. Nombre: `feature/descripcion`

### Crear Release

1. Checkout a develop
2. Clic derecho > Create Branch
3. Nombre: `release/1.2.0`
4. Después de pruebas: Merge a main, luego a develop
5. Crear Tag: Clic derecho en Commit > Create Tag > `v1.2.0`

### Realizar Hotfix

1. Checkout a main
2. Create Branch: `hotfix/descripcion`
3. Fix, commit, test
4. Merge a main Y develop
5. Crear Tag

---

## Reglas

1. **No hacer Commits directos en main**
   - Solo Merges desde release o hotfix

2. **Features siempre desde develop**
   - Nunca directamente desde main

3. **Release-Branches son Feature-Freeze**
   - Solo Bugfixes, sin nuevas funcionalidades

4. **Taggear cada Merge a main**
   - Semantic Versioning: v1.2.3

5. **Hotfixes siempre a AMBOS**
   - main Y develop

---

## Ventajas

- **Estructura clara** - Todos saben dónde va qué
- **Releases paralelos** - Múltiples versiones posibles
- **main estable** - Código de producción siempre limpio
- **Fase QA** - Release-Branch para pruebas finales

## Desventajas

- **Complejidad** - Muchos tipos de Branch
- **Overhead** - Mucho Merging
- **Lento** - No para Continuous Deployment
- **Curva de aprendizaje** - Equipo debe entender las reglas

---

## ¿Cuándo usar GitFlow?

**Ideal para:**
- Equipos con ciclos de release planificados (mensual, trimestral)
- Software con múltiples versiones en producción
- Equipos grandes (>5 desarrolladores)
- Proyectos con fase QA antes de releases

**No ideal para:**
- Continuous Deployment
- Equipos pequeños o desarrolladores solo
- Apps web con actualizaciones constantes

---

## Comparación con GitHub Flow

| Aspecto | GitFlow | GitHub Flow |
|---------|---------|-------------|
| Branches | 5 tipos | 2 tipos |
| Complejidad | Alta | Baja |
| Ciclo de release | Planificado | Continuo |
| Versiones paralelas | Sí | No |
| Overhead | Alto | Bajo |

---

## Véase también

- [GitHub Flow](github-flow.md) - Workflow más simple
- [Nomenclatura de Branches](../branch-naming.md)
- [¿Qué workflow es adecuado?](choosing.md)
