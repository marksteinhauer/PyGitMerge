# Trunk-Based Development

Trunk-Based Development es un workflow donde todos los desarrolladores trabajan directamente en el Branch principal (trunk/main). Requiere Feature Flags y excelente cobertura de tests.

---

## Resumen

| Aspecto | Detalles |
|---------|----------|
| Complejidad | Media (requiere disciplina) |
| Branches | main + Branches opcionales de corta duración |
| Ideal para | Equipos experimentados, Continuous Deployment |

---

## El principio

Todos los desarrolladores commitean directamente (o a través de Branches muy cortos) al Branch principal.

```
main  ----*----*----*----*----*----*----*----
           \  /      \  /
            *          *
         (1 día)    (1 día)
```

**¡Sin Branches de larga duración!**

---

## Requisitos previos

### 1. Excelente cobertura de tests

- Mínimo 80% de Code Coverage
- Tests automatizados en cada Commit
- Los tests deben ser rápidos (<10 min)

### 2. Feature Flags

- Las funcionalidades incompletas se ocultan detrás de flags
- Permite deployment de "Work in Progress"
- El código está en main, pero no activo

```python
if feature_flags.is_enabled("new_dashboard"):
    show_new_dashboard()
else:
    show_old_dashboard()
```

### 3. Pipeline CI/CD rápido

- Feedback en minutos
- Deployment automático con tests verdes
- Posibilidad de rollback

### 4. Equipo experimentado

- Buena cultura de Code Review
- Disciplina en calidad de Commits
- Reacción rápida ante problemas

---

## Branches de corta duración (Opcional)

Algunos equipos permiten Feature-Branches muy cortos:

**Reglas:**
- Máximo 1-2 días
- Solo un desarrollador
- Hacer Merge rápido

```
main  ----*----*----*----*----
           \  /
            *  (pocos Commits, 1 día)
```

---

## El workflow

### Sin Feature-Branches

1. **Pull** - Obtener último estado
2. **Develop** - Hacer cambio pequeño y completo
3. **Test local** - Asegurar que nada se rompe
4. **Commit & Push** - Directamente a main
5. **CI verifica** - Tests automáticos
6. **Deploy** - Automático tras tests verdes

### Con Branches de corta duración

1. **Crear Branch** desde main
2. **Desarrollar** (máx. 1-2 días)
3. **Rebase regularmente** sobre main
4. **Merge** lo más rápido posible
5. **Eliminar Branch**

---

## Feature Flags en detalle

### ¿Por qué?

- Funcionalidades incompletas pueden desplegarse
- A/B Testing posible
- Desactivación rápida ante problemas
- Rollout gradual

### Ejemplo

```python
# Verificar Feature Flag
if feature_flags.is_enabled("new_search"):
    return new_search_algorithm(query)
else:
    return old_search(query)
```

### Ciclo de vida

1. **Crear Flag** - `new_feature: false`
2. **Desarrollar funcionalidad** - Oculta detrás del flag
3. **Probar internamente** - Activar flag para desarrolladores
4. **Rollout gradual** - 10%, 50%, 100% de usuarios
5. **Eliminar Flag** - Limpiar código

---

## Ventajas

- **Integración rápida** - Sin infierno de Merges
- **Historial simple** - Lineal, fácil de entender
- **Feedback rápido** - Detectar problemas temprano
- **Continuous Deployment** - Release en cualquier momento

## Desventajas

- **Altos requisitos** - Buenos tests obligatorios
- **Feature Flags necesarios** - Infraestructura adicional
- **Disciplina requerida** - Malos Commits rompen todo
- **No para principiantes** - Se necesita experiencia

---

## ¿Cuándo usar Trunk-Based?

**Ideal para:**
- Equipos experimentados con buena cultura de tests
- Continuous Deployment (múltiples veces al día)
- Equipos que han implementado Feature Flags
- Productos con iteraciones rápidas

**No ideal para:**
- Equipos sin buen CI/CD
- Proyectos sin tests suficientes
- Equipos sin experiencia
- Software con ciclos de release largos

---

## Errores comunes

### 1. Sin Feature Flags

**Problema:** Funcionalidades incompletas en producción

**Solución:** Implementar Feature Flags ANTES de cambiar a Trunk-Based

### 2. Tests insuficientes

**Problema:** Bugs en producción

**Solución:** Llevar cobertura de tests a >80%

### 3. Branches demasiado largos

**Problema:** Branches que viven más de 1-2 días

**Solución:** Cumplir estrictamente con Branches cortos, dividir funcionalidades en partes más pequeñas

### 4. Sin CI rápido

**Problema:** Larga espera por feedback

**Solución:** Optimizar CI a <10 minutos

---

## Comparación con otros workflows

| Aspecto | Trunk-Based | GitHub Flow | GitFlow |
|---------|-------------|-------------|---------|
| Branches | ~0 | 2 | 5 |
| Duración de Branch | <2 días | Días/Semanas | Semanas |
| Feature Flags | Requerido | Opcional | Innecesario |
| Requisito de tests | Muy alto | Alto | Medio |
| Frecuencia de releases | Muy alta | Alta | Baja |

---

## Migración a Trunk-Based

1. **Mejorar tests** - Objetivo: 80%+ Coverage
2. **Acelerar CI** - Objetivo: <10 minutos
3. **Introducir Feature Flags** - Construir infraestructura
4. **Acortar Branches** - Reducir duración sucesivamente
5. **Capacitar al equipo** - Explicar nueva forma de trabajo

---

## Véase también

- [GitHub Flow](github-flow.md) - Workflow más simple
- [GitFlow](gitflow.md) - Workflow más estructurado
- [¿Qué workflow es adecuado?](choosing.md)
