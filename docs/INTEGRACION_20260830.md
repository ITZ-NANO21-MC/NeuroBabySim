# Informe de Integración — CyclicEngine

**Fecha:** 2026-08-30
**Módulo:** `cyclic_engine`
**Ruta:** `cognition/learning/cyclic_engine.py`

## Descripción

Motor Cíclico para el Cerebro V4 (`0 + 1 = 1 - 1`). Expone el estado interno del agente (Energía) y su conocimiento previo (Potencial) de forma unificada y legible, como base de la integración del sistema reactivo (0) y deliberativo (1).

## Archivos afectados

| Archivo | Acción |
| :--- | :--- |
| `cognition/learning/cyclic_engine.py` | **Creado** (nuevo módulo) |

## Análisis del código

- **Imports/dependencias:** `typing` (stdlib), `collections.defaultdict` (stdlib), `networkx` (dependencia del proyecto, `requirements.txt`). Todas ya declaradas en el proyecto.
- **Componentes definidos:** clase `CyclicEngine` con métodos `total_energy()`, `energy_breakdown()`, `potential()`, `potential_summary()`, `__repr__()`.
- **Puntos de extensión:** el motor toma un agente con atributos `energy`, `energy_weights`, `q_table`, `semantic_graph` (compatible con `CyclicBabyAgent`).

## Ajustes de integración

- **No se modifica** `cognition/learning/__init__.py`: el patrón del proyecto usa imports directos (`from cognition.learning.reinforcement import QLearning`), no el `__init__`.
- **No se modifica** `main_v3.py` todavía: la integración del loop (punto `main_v3.py:236-240`) corresponde al paso 5 de la Tarea 1.2 en `tareas_opencode.md`, fuera del alcance de este `/integrate`.

## Correcciones aplicadas al escribir

El código fuente original tenía 2 errores de sintaxis en `__repr__` (comillas dobles anidadas dentro de f-strings). Se corrigieron a comillas simples:
- `summary["q_table_size"]` → `summary['q_table_size']`
- `summary["semantic_nodes"]` → `summary['semantic_nodes']`

## Validación

- **`python3 -m py_compile`:** ✅ sintaxis correcta.
- **Validación funcional** (con `networkx` falsificado por inyección en `sys.modules`, patrón usado en los tests del proyecto):
  - `total_energy()` = 1.47 ✅
  - `energy_breakdown()` ponderado correcto ✅
  - `potential()` = 0.8 (existente) / 0.0 (inexistente) ✅
  - `potential_summary()` ✅
  - `__repr__()` correcto ✅

## Dependencias / Entorno

`networkx` **no está instalado** en el entorno actual (es dependencia en `requirements.txt`). Para usar el módulo se debe instalar: `pip install -r requirements.txt`.

## Próximos pasos

1. Instalar dependencias.
2. Añadir `tests/test_cyclic_engine.py` (Tarea 1.2, paso 4 de `tareas_opencode.md`).
3. Integrar el loop en `main_v3.py:236-240` (Tarea 1.2, paso 5).
