# GitHub Flow

GitHub Flow es un workflow simple y ligero que es ideal para Continuous Deployment y aplicaciones web.

---

## Resumen

| Aspecto | Detalles |
|---------|----------|
| Complejidad | Baja |
| Branches | main + feature branches |
| Ideal para | Apps web, Continuous Deployment, equipos pequeños |

---

## Los Branches

### main

- **Siempre desplegable** - todo lo que está en main puede ir a producción en cualquier momento
- Protected Branch - sin Commits directos
- Merges solo a través de Pull Requests

### feature/*

- Para todos los cambios (Features, Bugfixes, etc.)
- Creado desde main
- Corta duración (días, no semanas)

---

## El proceso

```
1. Crear Branch          main ----*
                                   \
                         feature    *

2. Hacer Commits         main ----*
                                   \
                         feature    *----*----*

3. Pull Request          main ----*
                                   \
                         feature    *----*----*  [PR]

4. Review y discusión    (Feedback, cambios)

5. Probar deploy         (Opcional: desplegar Feature-Branch)

6. Merge                 main ----*-----------M
                                   \         /
                         feature    *----*--/

7. Deploy a producción   ¡main desplegado!
```

---

## Paso a paso en PyGitMerge

### 1. Crear Branch

1. Asegúrese de estar en main
2. Clic derecho en el Panel de Branches > Create Branch
3. Nombre: `feature/mi-feature` o `fix/mi-bugfix`

### 2. Trabajar y commitear

1. Haga sus cambios
2. Pestaña Changes > Stage > Commit
3. Repetir hasta terminar

### 3. Push al Remote

1. Toolbar > Botón Push
2. O: `Ctrl+Shift+P`

### 4. Crear Pull Request

(En GitHub/GitLab/etc.)

### 5. Después del review: Merge

1. Checkout a main: Doble clic en main
2. Pull para actualizar main
3. Clic derecho en feature-branch > Merge into main
4. Push

### 6. Limpiar Branch

1. Clic derecho en feature-branch > Delete
2. Eliminar Remote-Branch (en GitHub/GitLab)

---

## Reglas

1. **Todo en main es desplegable**
   - Nunca hacer Merge de código roto
   - Los tests deben pasar

2. **Elegir nombres de Branch descriptivos**
   - `feature/add-user-profile`
   - `fix/login-bug`

3. **Pull Requests para todo**
   - Permite Code Review
   - Documenta cambios

4. **Mantener Branches de corta duración**
   - Cuanto más vive un Branch, más difícil el Merge
   - Objetivo: Merge en pocos días

---

## Ventajas

- **Fácil de entender** - Solo dos tipos de Branch
- **Iteración rápida** - Ciclos de feedback cortos
- **Continuous Deployment** - main siempre está listo para release
- **Buena calidad de código** - A través de Pull Request Reviews

## Desventajas

- **Sin versiones paralelas** - Solo una versión de producción
- **Requiere buenos tests** - Ya que main siempre debe ser desplegable
- **Sin Staging-Branch** - Puede ser problemático para algunos equipos

---

## ¿Cuándo usar GitHub Flow?

**Ideal para:**
- Aplicaciones web
- Continuous Deployment (múltiples veces al día)
- Equipos pequeños a medianos
- Proyectos con buena cobertura de tests

**No ideal para:**
- Software con múltiples versiones en producción
- Ciclos de release largos
- Equipos sin tests automatizados

---

## Comparación con otros workflows

| Aspecto | GitHub Flow | GitFlow |
|---------|-------------|---------|
| Branches | 2 tipos | 5 tipos |
| Complejidad | Baja | Alta |
| Ciclo de release | Continuo | Planificado |
| Curva de aprendizaje | Plana | Empinada |

---

## Véase también

- [GitFlow](gitflow.md) - Workflow más estructurado
- [Trunk-Based](trunk-based.md) - Workflow aún más simple
- [¿Qué workflow es adecuado?](choosing.md)
