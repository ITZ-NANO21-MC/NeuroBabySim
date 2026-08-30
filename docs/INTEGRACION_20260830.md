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
| `tests/test_cyclic_engine.py` | **Creado** (suite de pruebas, Tarea 1.2 paso 4) |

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

## Definición de pruebas

`tests/test_cyclic_engine.py` (clase `TestCyclicEngine`, 7 tests) verifica el motor con un `DummyAgent` ficticio que simula la interfaz de `CyclicBabyAgent`:
- `total_energy()` = 1.47.
- `energy_breakdown()` ponderado.
- `potential()` para pares existentes e inexistentes.
- `potential_summary()` (2 estados, 3 acciones, 2 nodos).
- Validación `ValueError` con agente inválido.
- `__repr__()` correcto.

## Validación

- **`python3 -m py_compile`:** ✅ sintaxis correcta.
- **Tests (`/home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_engine.py" -v`):** ✅ **7/7 tests OK** con dependencias reales (`networkx` 3.6.1).

## Nota sobre ejecución de tests en este entorno

Existe una **colisión de namespace** conocida: el venv `/home/nano/Documentos/dev-env` tiene un paquete de terceros llamado `tests` en `site-packages` que interfiere con `python -m unittest tests/...`. Este problema ya está documentado en `run_tests.sh` ("usamos `python3 -m pytest tests/` para evitar colisiones de namespace"). Soluciones:
- Ejecutar con `unittest discover`: `python -m unittest discover -s tests -p "test_cyclic_engine.py" -v`.
- O usar `pytest tests/` (como hace `run_tests.sh`).

## Dependencias / Entorno

Se requiere el entorno `/home/nano/Documentos/dev-env` (Python 3.12.3), que tiene instalados `networkx` 3.6.1 y `numpy` 2.4.3. `networkx` está disponible en el venv (no se requiere instalación adicional).

## Próximos pasos

1. ~~Instalar dependencias~~ — `networkx` ya disponible en el venv.
2. ~~Añadir `tests/test_cyclic_engine.py`~~ — ✅ completado (paso 4).
3. Integrar el loop en `main_v3.py:236-240` (Tarea 1.2, paso 5).
