# STATE.md — NeuroBabySim

## Estado Actual

- **Fase activa:** Fase 5 — Cerebro Cíclico V4.
- **Módulo activo:** Motor Cíclico (integración sistema reactivo `0` + deliberativo `1`).
- **Última acción:** Commit `cf0c777` — `select_action` con activación real + regresión completa en verde (cierre Tarea 1.3 ✅). Implementación previa: `ce0a37d`, `92bc058`, `0e63436`; diseño y plan en `5ca311d`, `18fdc37`. Motor Cíclico (Tarea 1.2): `d9693b9`, `34d7d79`, `c2f8904`.
- **Siguiente acción:** Tarea 1.4 — Disipación y Aprendizaje `1-1` (`dissipate`: reducir energía tras comer/dormir, actualizar potencial) en `agents/cyclic_baby_agent.py`.
- **Bloqueos:** Ninguno conocido en diseño. (Dependencias numpy/etc. no instaladas en el entorno actual, impiden ejecutar scripts headless. venv: `/home/nano/Documentos/dev-env`.)

## Plan Fase 5 — Cerebro Cíclico V4 (Mes 1)

Referencia: `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md`

| # | Tarea | Descripción | Estado |
| :-- | :--- | :--- | :--- |
| 1.1 | Estructura Base | `agents/cyclic_baby_agent.py` — clase `CyclicBabyAgent` (Potencial 0 + Energía 1), queda quieto | ✅ Completada (commit `d3a98c4`) |
| 1.2 | Motor Cíclico `0` y `1` | `cognition/learning/cyclic_engine.py` — unificar Potencial + Energía legible + tests + integración | ✅ Completada (`d9693b9`, `34d7d79`, `c2f8904`) |
| 1.3 | Ecuación Activación `0+1` | Decisión = Potencial × Energía (perfeccionar `compute_activation`) | ✅ Completada (`cf0c777`, con `ce0a37d`, `92bc058`, `0e63436`) |
| 1.4 | Disipación y Aprendizaje `1-1` | Actualización post-acción (reducir energía + aprender) | ⬜ **Siguiente** |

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

- **Rama:** `master` (Tarea 1.3 mergeada; siguiente trabajo en ramas `feature/tarea-x`).
- **Remoto:** sin remoto configurado.
- **Commits recientes:** `cf0c777` → `0e63436` → `92bc058` → `ce0a37d` → `18fdc37` → `5ca311d` (Tarea 1.3) → `d699341` → `f131483` → `87dc8d8` → `0a70533`.

## Pendiente / No trackeado

- `doc/Sprints_marzo/` y `doc/Sprints_abril/` (historia antigua, sin trackear por decisión del usuario).
- `saves/` (artefactos de persistencia) y `.coverage` — ignorados.
