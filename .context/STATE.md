# STATE.md — NeuroBabySim

## Estado Actual

- **Fase activa:** Fase 5 — Cerebro Cíclico V4.
- **Módulo activo:** Motor Cíclico (integración sistema reactivo `0` + deliberativo `1`).
- **Última acción:** Commit `592138d` — `dissipate` cierra el ciclo `1-1` (disipar energía + aprender) con tests (cierre Tarea 1.4 ✅). Tarea 1.4: `4259c10` (`CyclicEngine.learn`, Bellman + grafo semántico), `f21b3b9` (dataclass `Outcome`); plan y diseño en `48091c8`, `5221eb8`. Tarea 1.3: `cf0c777`. Motor Cíclico (Tarea 1.2): `d9693b9`, `34d7d79`, `c2f8904`.
- **Siguiente acción:** Etapa 2 — Metaprogramación (mecanismo del ciclo): primitivas (`doc/primitivas.md`) y motor de composición de secuencias. Etapa 1 (Motor Cíclico de acciones) cerrada ✅.
- **Bloqueos:** Ninguno conocido en diseño. (Dependencias numpy/etc. no instaladas en el entorno actual, impiden ejecutar scripts headless. venv: `/home/nano/Documentos/dev-env`.)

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

- **Rama:** `feature/tarea-1.4` (Tarea 1.4 finalizada; siguiente trabajo en ramas para Etapa 2 — Metaprogramación).
- **Remoto:** sin remoto configurado.
- **Commits recientes:** `592138d` → `4259c10` → `f21b3b9` (Tarea 1.4) → `48091c8` → `5221eb8` (plan/diseño) → `37eac9e` (Tarea 1.3 mergeada en `master`).

## Pendiente / No trackeado

- `doc/Sprints_marzo/` y `doc/Sprints_abril/` (historia antigua, sin trackear por decisión del usuario).
- `saves/` (artefactos de persistencia) y `.coverage` — ignorados.
