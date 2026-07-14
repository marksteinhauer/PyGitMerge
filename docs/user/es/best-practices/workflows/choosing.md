# ¿Qué workflow es adecuado?

La elección del workflow de Git correcto depende de su equipo, proyecto y estrategia de releases.

---

## Decisión rápida

| Su situación | Recomendación |
|--------------|---------------|
| Solo o equipo pequeño, app web | [GitHub Flow](github-flow.md) |
| Releases planificados, fase QA | [GitFlow](gitflow.md) |
| Continuous Deployment, Feature Flags | [Trunk-Based](trunk-based.md) |
| Inseguro | GitHub Flow (inicio más simple) |

---

## Árbol de decisión

```
                    ┌─────────────────────────────────┐
                    │ ¿Con qué frecuencia hacen       │
                    │ releases?                       │
                    └───────────────┬─────────────────┘
                                    │
          ┌─────────────────────────┼─────────────────────────┐
          │                         │                         │
    Diario/                    Semanal/                  Mensual/
    Múltiples                  Cada 2 semanas            Trimestral
          │                         │                         │
          ▼                         ▼                         ▼
    ┌───────────┐             ┌───────────┐             ┌───────────┐
    │ ¿Feature  │             │           │             │           │
    │  Flags?   │             │ GitHub    │             │ GitFlow   │
    └─────┬─────┘             │ Flow      │             │           │
          │                   └───────────┘             └───────────┘
    ┌─────┼─────┐
   SÍ    NO
    │     │
    ▼     ▼
Trunk-  GitHub
Based   Flow
```

---

## Los tres workflows principales

### GitHub Flow

```
main    ----*----*----*----
             \      /
feature       *----*
```

**Para usted si:**
- Aplicación web o SaaS
- Continuous Deployment
- Equipo pequeño a mediano
- No necesita versiones paralelas

**Complejidad:** ★☆☆☆☆

---

### GitFlow

```
main     ----*-----------*----
              \         /
release        *---*---*
                  /
develop  ----*---*--------
              \
feature        *--*
```

**Para usted si:**
- Ciclos de release planificados
- Fase QA antes de producción
- Múltiples versiones en producción
- Equipo más grande

**Complejidad:** ★★★★☆

---

### Trunk-Based Development

```
main  ----*----*----*----*----
           \  /
            *  (muy corta duración)
```

**Para usted si:**
- Equipo experimentado
- Excelente cobertura de tests
- Feature Flags implementados
- Deploy múltiples veces al día

**Complejidad:** ★★☆☆☆ (pero requiere disciplina)

---

## Preguntas para decidir

### 1. ¿Qué tan grande es su equipo?

| Tamaño del equipo | Recomendación |
|-------------------|---------------|
| 1-3 personas | GitHub Flow |
| 4-10 personas | GitHub Flow o GitFlow |
| 10+ personas | GitFlow o Trunk-Based |

### 2. ¿Con qué frecuencia hacen releases?

| Frecuencia de releases | Recomendación |
|------------------------|---------------|
| Múltiples veces al día | Trunk-Based |
| Diario/Semanal | GitHub Flow |
| Mensual/Trimestral | GitFlow |

### 3. ¿Necesitan múltiples versiones?

| Versiones paralelas | Recomendación |
|---------------------|---------------|
| Sí (v1.x y v2.x) | GitFlow |
| No (solo actual) | GitHub Flow |

### 4. ¿Tienen Feature Flags?

| Feature Flags | Recomendación |
|---------------|---------------|
| Sí | Trunk-Based es posible |
| No | GitHub Flow o GitFlow |

### 5. ¿Qué tan buenos son sus tests?

| Cobertura de tests | Recomendación |
|--------------------|---------------|
| Excelente (>80%) | Trunk-Based posible |
| Buena (60-80%) | GitHub Flow |
| Moderada (<60%) | GitFlow (más control) |

---

## Tabla comparativa

| Aspecto | GitHub Flow | GitFlow | Trunk-Based |
|---------|-------------|---------|-------------|
| Branches | 2 | 5 | 1-2 |
| Complejidad | Baja | Alta | Media |
| Frecuencia de releases | Alta | Baja | Muy alta |
| Versiones paralelas | No | Sí | No |
| Curva de aprendizaje | Plana | Empinada | Plana |
| Requiere tests | Bueno | Moderado | Excelente |
| Requiere Feature Flags | No | No | Sí |

---

## Enfoques híbridos

Muchos equipos usan una mezcla:

### GitHub Flow + Release Tags

GitHub Flow, pero con Tags para releases importantes. Simple pero documentado.

### GitFlow Simplificado

GitFlow sin release-Branches. Features van a develop, develop se hace release directamente.

### Feature Branches + Feature Flags

Feature-Branches cortos como GitHub Flow, pero con Feature Flags para características más grandes.

---

## Cambio de workflow

¡Puede cambiar su workflow! Comience simplemente:

1. **De GitFlow a GitHub Flow:**
   - Haga Merge de develop a main
   - Elimine develop
   - Trabaje directamente con main + feature branches

2. **De GitHub Flow a GitFlow:**
   - Cree develop desde main
   - Defina el proceso de release
   - Capacite al equipo

---

## Conclusión

**En caso de duda: Comience con GitHub Flow.**

Es fácil de entender, funciona para la mayoría de proyectos, y puede cambiar a un workflow más complejo más tarde si es necesario.

---

## Véase también

- [GitHub Flow](github-flow.md)
- [GitFlow](gitflow.md)
- [Trunk-Based Development](trunk-based.md)
