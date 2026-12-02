# AGENTS.md — NeuroBabySim Development Guide

Cognitive simulation of a baby agent with biologically-inspired systems (Phase 5: in progress — Cerebro Cíclico V4). Python + Pygame.

## Commands

```bash
# Setup (usa siempre el venv: el python3 del sistema no tiene las dependencias)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run simulation (current entrypoint)
python main_v3.py                  # or ./run_sim.sh

# Tests (intérprete del venv; usa PYTHONPATH=. si 'tests' colisiona con site-packages)
python -m unittest tests/test_cognitive_systems.py -v
python -m unittest tests/test_metacognition.py -v
python -m unittest tests/test_theory_of_mind.py -v
python -m unittest tests/test_social_systems.py -v
python -m unittest tests/test_emotional_systems.py -v
python -m unittest tests/test_survival_learning.py -v
python -m unittest tests/test_integration_f3.py -v
python -m unittest tests/test_cyclic_engine.py -v
python -m unittest tests/test_cyclic_baby_agent.py -v
python -m unittest tests/test_persistence_integration.py -v
python -m unittest tests/test_data_manager.py -v
python -m unittest tests/test_headless.py -v
./run_tests.sh                     # runs only test_cognitive_systems.py

# Headless experiments (no Pygame)
python test_scripts/run_experiment.py    # auto-generates YAML config
python test_scripts/run_ab_test.py       # demo: high vs low exploration
python test_scripts/run_report.py logs/experiments/result.json html
python test_scripts/test_hunger.py       # ad-hoc survival test
python test_scripts/test_v3_headless.py  # V3 headless benchmark (2000 ticks)
```

## Controls

| Key | Action |
|-----|--------|
| SPACE | Pause/Resume |
| R | Reset simulation |
| M | Toggle cognitive panel |
| C/F/B/W/T/K | Add apple/fire/bed/water/tree/rock |
| Arrows | Move caregiver (Wizard of Oz) |
| G / D / V | Caregiver: grab / drop / give to baby |
| ESC | Quit |

## Architecture

```
main_v3.py        → NeuroBabySimulatorV3 (multi-agent, Phase 3+4)
├── core/         → Config, Constants (ObjectType, ActionType, AgentState enums)
├── world/        → World (spatial hashing, day/night), GameObject factory
├── agents/       → BabyAgentV2, BabyAgentV3, CaregiverAgent, PeerAgent, StrangerAgent
│                  CyclicBabyAgent (V4, Fase 5) — cerebro cíclico 0+1=1-1
│                  PopulationManager handles multi-agent lifecycle
├── cognition/    → All cognitive systems
│   ├── memory/       → Episodic, Semantic, Working
│   ├── perception/   → Vision (FOV), Interoception (hunger, energy, fatigue)
│   ├── learning/     → Q-learning (tabular, ε-greedy, experience replay), Curiosity,
│   │                  CyclicEngine + Outcome (V4, Fase 5)
│   ├── drives/       → Internal drive regulation (empty)
│   ├── social/       → SocialSensor, ImitationLearner, EmotionalEngine,
│   │                  DevelopmentalStages, CommunicationSystem
│   ├── metacognition/ → Confidence, ErrorMonitor, StrategySelector, SelfModel
│   ├── theory_of_mind/ → Belief/Desire attribution, KnowledgeTracker, FalseBelief
│   ├── language/     → Vocabulary, Grammar, WordLearning, Production (Gemini connector)
│   └── motor/        → Pathfinding
├── ui/           → SimulationView (Pygame), MemoryViewer, Dashboard (Flask web)
├── experiments/  → ExperimentDesigner, DataCollector, ABTestRunner, ReportGenerator
├── test_scripts/ → Headless runners and ad-hoc tests (23 scripts)
├── .context/     → ROADMAP (única fuente de la verdad), STATE, PATTERNS, WORKFLOW
├── docs/historial/ → Curated historical summaries (ex doc/)
└── tests/        → unittest suites (12 files)
```

## Code Style

- **Comments/docstrings**: Spanish, triple-quoted `"""..."""`
- **Imports**: stdlib → third-party → internal (blank-line groups), absolute paths from root (`from core.config import Config`)
- **No relative imports** (`from . import ...`); `sys.path.insert()` only in test files
- **Naming**: Classes `PascalCase`, methods `snake_case`, constants `UPPER_SNAKE_CASE`
- **Types**: New code includes type hints (`typing.Dict, List, etc.`); older code untyped
- **Error handling**: `ValueError` for validation, guard clauses returning `None`/`False` preferred, no logging module — use `print()`
- **Linter**: `pyproject.toml` configura ruff (`E4`, `E7`, `E9`, `F`; línea 100); sin formateador automático

## Testing Conventions

- `unittest` framework (stdlib), no pytest dependency
- Each test file creates its own objects (no setUp/tearDown in most suites)
- Assertions: `assertEqual`, `assertIn`, `assertGreater`, `assertLessEqual`, `assertIsNotNone`
- `sys.path.insert(0, ...)` at top of each test file to add project root
- Tests with Pygame dependency use `sys.modules` monkey-patching

## Key Notes

- **Entry point**: `main_v3.py` (Phase 3+4). `main_v2.py` is in `legacys/`. `__main__.py` is empty.
- **Web dashboard** starts automatically on `main_v3.py` run (Flask, in `ui/dashboard/`). Browser auto-opens.
- **Population config**: Default 1 baby + 1 caregiver + 1 peer + 0 strangers (`main_v3.py:80`).
- **Logging**: JSON logs saved to `logs/` dir. Brain state persisted via `baby.save_state()` / `load_state()`.
- **Legacy code**: `legacys/` and `agents/legacy/` — do not modify.
- **Roadmap (única fuente de la verdad)**: `.context/ROADMAP.md` tracks progress. Curated historical summaries live under `docs/historial/` (former `doc/`) — use them only when the roadmap cites them. Phase 5 is in progress.
- **`.gitignore`** exists — logs, cache, venv, IDE dirs, and agent-instruction files are ignored.
- **Secrets**: never commit credentials. The Gemini key is read from `GEMINI_API_KEY` (`CaregiverAgent`); `.env` is ignored. Historical docs were curated into `docs/historial/`.
