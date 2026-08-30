# STATE.md — NeuroBabySim

## Estado Actual

- **Fase activa:** Fase 5 — Cerebro Cíclico V4.
- **Módulo activo:** Motor Cíclico (integración sistema reactivo `0` + deliberativo `1`).
- **Última acción:** Commit `18958e2` — eliminación de `instrucciones_gemini.md` (obsoletas). Antes: `c08c55f` (universos independientes y reporte de cerebros en runners), `ecc7f04` (versionar AGENTS.md + trackear utilidades).
- **Siguiente acción:** Implementar el Motor Cíclico V4 (reemplazar `choose_action` reactivo en `main_v3.py`) siguiendo `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md`.
- **Bloqueos:** Ninguno conocido en diseño. (Dependencias numpy/etc. no instaladas en el entorno actual, impiden ejecutar scripts headless.)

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
