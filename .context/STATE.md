# STATE.md — NeuroBabySim

## Estado Actual

- **Fase activa:** Fase 5 — Cerebro Cíclico V4.
- **Módulo activo:** Motor Cíclico (integración sistema reactivo `0` + deliberativo `1`).
- **Última acción:** Etapa Puente (ciclo vivo) completada en rama `feature/cycle-live`: `955552c` (type hints del headless) → `ff51441` (headless 1000 ticks vs V3) → `7c6c7dc` (`run_tick` orquesta el ciclo `0+1=1-1`) → `b51a322` (`execute_action` construye el Outcome). Base en `master` `c0065e4` (plan). Cierre Etapa 1 (Tarea 1.4): `592138d`.
- **Siguiente acción:** Etapa 2 — Metaprogramación (mecanismo del ciclo): primitivas (`doc/primitivas.md`) y motor de composición de secuencias. Etapa 1 (Motor Cíclico de acciones) cerrada ✅; Etapa Puente (ciclo vivo) también completada ✅ — el ciclo `0+1=1-1` corre en vivo.
- **Bloqueos:** Ninguno conocido en diseño. El headless cíclico (`test_scripts/test_cycle_headless.py`) corre con éxito en el venv `/home/nano/Documentos/dev-env`; los scripts V3/experimentos que requieren numpy/pandas no están verificados en este entorno.

## Plan Fase 5 — Cerebro Cíclico V4 (Mes 1)

Referencia: `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md`

| # | Tarea | Descripción | Estado |
| :-- | :--- | :--- | :--- |
| 1.1 | Estructura Base | `agents/cyclic_baby_agent.py` — clase `CyclicBabyAgent` (Potencial 0 + Energía 1), queda quieto | ✅ Completada (commit `d3a98c4`) |
| 1.2 | Motor Cíclico `0` y `1` | `cognition/learning/cyclic_engine.py` — unificar Potencial + Energía legible + tests + integración | ✅ Completada (`d9693b9`, `34d7d79`, `c2f8904`) |
| 1.3 | Ecuación Activación `0+1` | Decisión = Potencial × Energía (perfeccionar `compute_activation`) | ✅ Completada (`cf0c777`, con `ce0a37d`, `92bc058`, `0e63436`) |
| 1.4 | Disipación y Aprendizaje `1-1` | Actualización post-acción (reducir energía + aprender) | ✅ Completada (`f21b3b9`, `4259c10`, `592138d`) |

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

- **Rama:** `feature/cycle-live` (Etapa Puente finalizada; siguiente trabajo en ramas para Etapa 2 — Metaprogramación).
- **Remoto:** sin remoto configurado.
- **Commits recientes:** `955552c` → `ff51441` → `b5330a6` → `7c6c7dc` → `b51a322` (Etapa Puente, rama `feature/cycle-live`) → `c0065e4` (plan Etapa Puente, en `master`) → `9b636a0` → `ef75281` → `b706f88` → `bcbfbac` (cierre Tarea 1.4 en `master`).

## Pendiente / No trackeado

- `doc/Sprints_marzo/` y `doc/Sprints_abril/` (historia antigua, sin trackear por decisión del usuario).
- `saves/` (artefactos de persistencia) y `.coverage` — ignorados.
