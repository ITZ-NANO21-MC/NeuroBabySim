# AGENTS.md — NeuroBabySim Development Guide

## Project Overview
Cognitive simulation of a baby agent with biologically-inspired systems (memory, perception, Q-learning, curiosity). Python + Pygame.

## Commands

### Setup
```bash
pip install -r requirements.txt
```

### Run Simulation
```bash
python main_v2.py         # or ./run_sim.sh
```

### Run Tests
```bash
# All tests (pytest or unittest):
python -m pytest tests/test_cognitive_systems.py -v
python -m unittest tests/test_cognitive_systems.py -v
./run_tests.sh

# Single test method:
python -m unittest tests/test_cognitive_systems.py::TestCognitiveSystems::test_q_learning_basic -v
python -m unittest tests/test_cognitive_systems.py -k test_q_learning_basic -v

# Standalone ad-hoc test:
python test_hunger.py
```

### Controls (during simulation)
SPACE=pause, R=reset, M=toggle cognitive panel, C/F/B/W/T/K=add objects, ESC=quit

## Architecture
```
core/          - Config, constants (ObjectType, ActionType, AgentState enums)
world/         - World class (spatial hashing, day/night), GameObject factory
agents/        - BaseAgent, BabyAgentV2 (cognitive systems)
cognition/     - memory/ (episodic, semantic, working), perception/ (vision, interoception),
               learning/ (Q-learning, curiosity), drives/
ui/            - SimulationView (Pygame), MemoryViewer
tests/         - unittest-based cognitive system tests
```

## Code Style

### Imports
- Group: stdlib → third-party → internal (blank line between groups)
- Use absolute imports from project root: `from core.config import Config`
- No relative imports (`from . import ...`)
- `sys.path` manipulation only in test files

### Formatting
- 4-space indentation, no tabs
- Blank line between methods (1 blank line)
- Module comment as first line: `# path/to/file.py`
- Mixed quotes allowed; no strict preference

### Naming
- Classes: `PascalCase` (e.g., `BabyAgentV2`, `EpisodicMemory`)
- Functions/methods: `snake_case` (e.g., `update_internal_state`)
- Variables/attributes: `snake_case` (e.g., `q_table`, `fov_radius`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `WINDOW_WIDTH`, `AGENT_METABOLISM`)
- Private methods: leading underscore (e.g., `_calculate_reward`)

### Types
- Type hints used in `cognition/` and `baby_agent_v2.py`; older code is untyped
- Import from `typing`: `Dict, List, Tuple, Optional, Any, Set`
- Use `@dataclass` for simple data containers (see `MemoryEvent`)
- New code should include type hints in method signatures

### Docstrings
- Spanish language, triple-quoted `"""..."""`
- One-liner describing purpose (class or method)
- No parameter/return documentation currently; keep it brief
- All comments in Spanish

### Error Handling
- No custom exceptions; use `ValueError` for explicit validation
- Guard clauses returning `False`/`None` preferred over raising
- Use `.get(key, default)` for safe dict access
- `try/except KeyboardInterrupt` only at top-level entry point
- No `logging` module — use `print()` for diagnostics

### Testing
- Framework: `unittest` (stdlib), no pytest dependency required
- Test class: `TestCognitiveSystems(unittest.TestCase)`
- No `setUp`/`tearDown`; each test creates its own objects
- Assertions: `assertEqual`, `assertIn`, `assertGreater`, `assertLessEqual`, `assertIsNotNone`
- Tests in `tests/` use `sys.path.append()` to add project root
- Ad-hoc tests at root level use `sys.modules` monkey-patching for pygame

## Key Notes
- Entry point: `main_v2.py` (Phase 2); `__main__.py` is empty
- No linter/formatter config (no ruff, flake8, black, pyproject.toml)
- No `.gitignore` — simulation JSON logs accumulate in project root
- Legacy code in `legacys/` and `agents/legacy/` — do not modify
- Phase 3 (imitation learning, emotions, developmental stages) is planned but not implemented
