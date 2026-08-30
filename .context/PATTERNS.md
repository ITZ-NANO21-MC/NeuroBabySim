# PATTERNS.md — NeuroBabySim

Guía de implementación y convenciones extraídas del código existente. Nuevo código debe seguir estas pautas.

## Estilo de Código

- **Comentarios y docstrings en español**, triple-quoted `"""..."""`.
- **Código y nombres en inglés**.
- **Imports:** stdlib → third-party → internal, en grupos separados por líneas en blanco.
- **Rutas absolutas desde la raíz:** `from core.config import Config`.
- **No imports relativos** (`from . import ...`). `sys.path.insert()` solo en archivos de test.
- **Naming:** Clases `PascalCase`, métodos `snake_case`, constantes `UPPER_SNAKE_CASE`.
- **Tipos:** Código nuevo con type hints (`typing.Dict, List, etc.`); código antiguo sin tipar.

## Manejo de Errores

- `ValueError` para validación de entrada.
- Guard clauses devolviendo `None` o `False` (preferencia sobre excepciones).
- **No usar módulo `logging`** — usar `print()`.

## Arquitectura por Capas

```
main_v3.py (orquestador)
├── core/      → Config, Constants, enums (sin lógica de negocio)
├── world/     → entorno, objetos, física
├── agents/    → entidades (baby, caregiver, peer, stranger), PopulationManager
├── cognition/ → sistemas cognitivos (memoria, percepción, aprendizaje, social, metacog, ToM, lenguaje, motor)
├── experiments/ → diseño de experimentos, recolección, AB, reportes
├── ui/        → frontend (Pygame view, MemoryViewer, Flask dashboard)
└── runners/   → ejecución headless y paralela
```

## Pruebas

- Framework **`unittest`** (stdlib), **no pytest** como dependencia en los tests.
- Cada archivo de test crea sus propios objetos (sin `setUp`/`tearDown` en la mayoría).
- `sys.path.insert(0, ...)` al inicio de cada test para añadir la raíz.
- Tests con dependencia Pygame usan monkey-patching de `sys.modules`.
- Testpaths: `./tests` (según `pytest.ini`), patrón `test_*.py`.
- Comandos de prueba:
  ```bash
  python3 -m unittest tests/test_cognitive_systems.py -v
  ./run_tests.sh
  ```
- Nunca usar `python`, siempre `python3`.

## Machine Learning / Aprendizaje

- Q-learning tabular (ε-greedy), con experiencia replay.
- Curiosidad como sistema de exploración.
- Persistencia del cerebro: `save_state()` / `load_state()` por universo (`.pkl`/`.json`).

## Sistema de Experimentos

- `ExperimentDesigner` (config YAML auto-generada), `DataCollector`, `ABTestRunner`, `ReportGenerator`.
- Resultados en `logs/experiments/` (JSON + CSV resumen).

## Estados de Persistencia

- Cerebro: `saves/Baby-*_brain.pkl`, `Baby-*_state.json`, `memory.db` (ignorados en git).
- Logs de simulación: `logs/` (ignorados en git).

## Notas

- **No modificar** `legacys/` ni `agents/legacy/`.
- `__main__.py` está vacío; la entrada es `main_v3.py`.
- Los roadmaps de contexto (`.context/`) complementan a `AGENTS.md` y a `doc/`.
