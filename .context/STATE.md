# STATE.md — NeuroBabySim

## Estado Actual

- **Fase activa:** Fase 5 — Cerebro Cíclico V4.
- **Módulo activo:** Motor Cíclico (integración sistema reactivo `0` + deliberativo `1`).
- **Última acción:** Etapa Puente (ciclo vivo) completada en rama `feature/cycle-live`: `955552c` (type hints del headless) → `ff51441` (headless 1000 ticks vs V3) → `7c6c7dc` (`run_tick` orquesta el ciclo `0+1=1-1`) → `b51a322` (`execute_action` construye el Outcome). Base en `master` `c0065e4` (plan). Cierre Etapa 1 (Tarea 1.4): `592138d`.
- **Siguiente acción:** Etapa 2 — Metaprogramación (mecanismo del ciclo): primitivas (`docs/historial/primitivas-v4.md`) y motor de composición de secuencias. Etapa 1 (Motor Cíclico de acciones) cerrada ✅; Etapa Puente (ciclo vivo) también completada ✅ — el ciclo `0+1=1-1` corre en vivo.
- **Bloqueos:** Ninguno conocido en diseño. El headless cíclico (`test_scripts/test_cycle_headless.py`) corre con éxito en el venv `/home/nano/Documentos/dev-env`; los scripts V3/experimentos que requieren numpy/pandas no están verificados en este entorno.

## Plan Fase 5 — Cerebro Cíclico V4 (Mes 1)

Referencia: `docs/historial/diseno-v4.md`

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

*(Fuente: `docs/historial/linea-base-v3.md`)*

## Repositorio

- **Rama activa:** `feature/metaprogramming` (Etapa Puente finalizada; siguiente trabajo: Etapa 2 — Metaprogramación).
- **Remoto:** sin remoto configurado.
- **Historial:** reescrito para purgar una clave de Gemini que había quedado expuesta. Los hashes de commits anteriores a esa limpieza ya no son válidos; las referencias de este documento son históricas.
- **Limpieza del repo:** secretos movidos a la variable de entorno `GEMINI_API_KEY`; artefactos y archivos de agentes fuera del índice (siguen en disco); `doc/` consolidado en `docs/historial/` y eliminado.

## Pendiente / No trackeado

- Contenido de `doc/` consolidado en `docs/historial/` y eliminado del repositorio (historia antigua, resumida por decisión del usuario).
- `saves/` (artefactos de persistencia) y `.coverage` — ignorados.

**Tareas**: Ver `.tasks/TASKS.md` para el detalle de tareas IA/Humano.
