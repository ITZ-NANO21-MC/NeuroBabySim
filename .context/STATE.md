# STATE.md — NeuroBabySim

## Estado Actual

- **Fase activa:** Fase 5 — Cerebro Cíclico V4.
- **Módulo activo:** Motor Cíclico (integración sistema reactivo `0` + deliberativo `1`).
- **Última acción:** Commit `18958e2` — eliminación de `instrucciones_gemini.md` (obsoletas). Posteriormente: `ecc7f04` (versionar AGENTS.md), `c08c55f` (universos independientes en runners), `3f294a9` (contexto SDD).
- **Siguiente acción:** Tarea 1.2 — Crear `cognition/learning/cyclic_engine.py` (Motor Cíclico `0` y `1`), siguiendo `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md`.
- **Bloqueos:** Ninguno conocido en diseño. (Dependencias numpy/etc. no instaladas en el entorno actual, impiden ejecutar scripts headless.)

## Plan Fase 5 — Cerebro Cíclico V4 (Mes 1)

Referencia: `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md`

| # | Tarea | Descripción | Estado |
| :-- | :--- | :--- | :--- |
| 1.1 | Estructura Base | `agents/cyclic_baby_agent.py` — clase `CyclicBabyAgent` (Potencial 0 + Energía 1), queda quieto | ✅ Completada (commit `d3a98c4`) |
| 1.2 | Motor Cíclico `0` y `1` | Crear `cognition/learning/cyclic_engine.py` — unificar Potencial + Energía legible | ⬜ **Siguiente** |
| 1.3 | Ecuación Activación `0+1` | Decisión = Potencial × Energía (perfeccionar `compute_activation`) | ⬜ Pendiente |
| 1.4 | Disipación y Aprendizaje `1-1` | Actualización post-acción (reducir energía + aprender) | ⬜ Pendiente |

**Desglose de la tarea 1.2 (Motor Cíclico):**
1. Crear `cognition/learning/cyclic_engine.py` con la clase `CyclicEngine`.
2. Exponer lectura del estado interno (Energía total ponderada) y del conocimiento previo (Potencial: Q-table + grafo semántico).
3. Añadir tests (`tests/test_cyclic_engine.py`).
4. Integrar el loop en `main_v3.py:236-240` (punto V4 PREPARATION).

## Referencia de Línea Base V3

| Métrica | Valor |
| :--- | :--- |
| Supervivencia (1000 ticks) | 100% |
| Hambre promedio final | 14.1 |
| Energía promedio final | 87.5 |
| Etapa más frecuente | PREOPERATIONAL (8/10) |
| Q-Table promedio | 65 estados |
| Acciones más frecuentes | eat, rest, navigate_to_food |

*(Fuente: `doc/linea_base_v3.md`)*

## Repositorio

- **Rama:** `master` (única).
- **Remoto:** sin remoto configurado.
- **Commits recientes:** `18958e2` → `c08c55f` → `ecc7f04` → `fedda75` → `f672d07` → `f8202b4` → `d3a98c4` → `a8b24e8` → `c13fb55`.

## Pendiente / No trackeado

- `doc/Sprints_marzo/` y `doc/Sprints_abril/` (historia antigua, sin trackear por decisión del usuario).
- `saves/` (artefactos de persistencia) y `.coverage` — ignorados.
