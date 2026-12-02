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

## 🧹 Linting y Calidad de Código

- **Linter principal:** [ruff](https://docs.astral.sh/ruff/) — configuración en `pyproject.toml` (`[tool.ruff]`).
  - Reglas activas: `E4`, `E7`, `E9`, `F` (errores reales); `E741` se ignora.
  - `line-length = 100`; en `tests/` y `test_scripts/` se ignoran `E501` y `E402` (el import posterior al `sys.path.insert()` es la convención del proyecto).
  - Se excluyen `legacys/` y `agents/legacy/` (código legado: no modificar).
  - `D` (docstrings) e `I` (orden de imports) están desactivados a propósito: los docstrings son en español y el orden de imports lo fija la convención del proyecto (stdlib → third-party → internal).
- **Markdown:** `.markdownlint.json` — reglas base; `MD013` (longitud), `MD033` (HTML inline) y `MD041` (primer título) desactivados por el estilo de la documentación.
- **YAML:** `.yamllint` — dialecto por defecto, `line-length` 120 con nivel `warning`.
- **Comandos:**
  ```bash
  # Lint completo
  /home/nano/Documentos/dev-env/bin/python -m ruff check .
  # Solo los paquetes tocados en la tarea actual
  /home/nano/Documentos/dev-env/bin/python -m ruff check agents/ cognition/
  # Diff de formato (opcional; no se reformatea en masa)
  /home/nano/Documentos/dev-env/bin/python -m ruff format --diff <archivo>
  ```
- **Regla de trabajo:** el lint se aplica al código **nuevo o modificado**. Los avisos heredados del código preexistente no se corrigen en masa (un reformateo global ahogaría la lógica en el diff); se corrigen solo dentro del archivo tocado.
- **Deuda heredada conocida:** `ruff check .` reporta ~311 avisos preexistentes en el código anterior a este proyecto (`F401` imports sin usar, `F541` f-strings sin placeholders, `E701`, `E402`, `F841`). No bloquean el trabajo: el gate real es `ruff check <archivos tocados>`.
- `pyproject.toml` no define `[project]` ni `[build-system]`: el proyecto no se instala como paquete, se ejecuta desde la raíz (`main_v3.py`).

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
- Los roadmaps de contexto (`.context/`) complementan a `AGENTS.md` y a `docs/historial/` (resúmenes históricos curados, antiguos `doc/`).
