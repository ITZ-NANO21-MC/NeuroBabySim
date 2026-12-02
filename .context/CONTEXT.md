# CONTEXT.md — NeuroBabySim

## Visión Global

**NeuroBabySim** es una plataforma de simulación cognitiva multi-agente biológicamente inspirada. Un bebé virtual aprende, siente, recuerda y se desarrolla en un mundo 2D interactivo con cuidadores, pares, extraños y sistemas metacognitivos. El objetivo científico es modelar la adquisición de conocimiento y el desarrollo cognitivo mediante sistemas inspirados en la neurociencia.

La hipótesis central del proyecto actual (Fase 5 / V4) es el **Cerebro Cíclico**: la idea de que la cognición emerge de la interacción de un sistema reactivo (`0`) y un sistema deliberativo (`1`), cuya integración (`0 + 1 = 1 - 1`) produce una arquitectura en la que el yo (self) y el mundo se co-construyen.

## Stack Tecnológico

| Tecnología | Versión |
| :--- | :--- |
| Python | 3.10 / 3.12 |
| Pygame | 2.5.0 |
| NumPy | 1.24.0 |
| Pandas | 2.0.0 |
| Matplotlib | 3.7.0 |
| NetworkX | 3.1 |
| scikit-learn | 1.3.0 |
| PyYAML | 6.0 |
| python-igraph | 0.10.8 |
| Flask | (web dashboard, `ui/dashboard/`) |
| Gemini API | (producción de lenguaje en CaregiverAgent, vía `GEMINI_API_KEY`) |

## Estructura de Carpetas

```
NeuroBabySim/
├── main_v3.py          → Punto de entrada (NeuroBabySimulatorV3, Phase 3+4)
├── core/               → Config, Constants (ObjectType, ActionType, AgentState)
├── world/              → World (spatial hashing, day/night), GameObject factory
├── agents/             → BabyAgentV2/V3, CaregiverAgent, PeerAgent, StrangerAgent, PopulationManager
│   └── cyclic_baby_agent.py  → (Scaffolding V4)
├── cognition/          → Todos los sistemas cognitivos
│   ├── memory/         → Episodic, Semantic, Working
│   ├── perception/     → Vision (FOV), Interoception, Motor
│   ├── learning/       → Q-learning, Curiosity
│   ├── drives/         → Regulación de impulsos internos
│   ├── social/         → SocialSensor, ImitationLearner, EmotionalEngine, DevelopmentalStages, CommunicationSystem
│   ├── metacognition/  → Confidence, ErrorMonitor, StrategySelector, SelfModel
│   ├── theory_of_mind/ → Belief/Desire, KnowledgeTracker, FalseBelief
│   ├── language/       → Vocabulary, Grammar, WordLearning, Production (Gemini)
│   └── motor/          → Pathfinding
├── ui/                 → SimulationView (Pygame), MemoryViewer, Dashboard (Flask)
├── experiments/        → ExperimentDesigner, DataCollector, ABTestRunner, ReportGenerator
├── runners/            → HeadlessSimulator, ParallelSimulationRunner (universos independientes)
├── test_scripts/       → Runners headless y experimentos ad-hoc
├── tests/              → Suites unittest (10 archivos)
├── docs/historial/     → Resúmenes curados de documentación histórica (ex doc/)
├── legacys/            → Código legado (no modificar)
└── AGENTS.md           → Convenciones y comandos del proyecto
```

## Entidades de Datos Principales

- **Agentes**: `BabyAgent`, `CaregiverAgent`, `PeerAgent`, `StrangerAgent` (población gestionada por `PopulationManager`).
- **Mundo**: `World`, `GameObject` (apple, fire, bed, water, tree, rock), día/noche, física 2D.
- **Memoria**: episódica, semántica, de trabajo.
- **Q-Learning**: tabla Q por estados-acciones (numerosa en el agente de aprendizaje).
- **Persistencia**: cerebro del bebé (`.pkl`/`.json`) por universo independiente, base de datos SQLite (`memory.db`), logs JSON en `logs/`.

## Reglas de Negocio Fijas

- Código en inglés; comentarios y docstrings en **español** (triple-quoted).
- Imports: stdlib → third-party → internal; rutas absolutas desde la raíz.
- **Prohibido imports relativos** (`from . import ...`); `sys.path.insert()` solo en tests.
- Naming: `PascalCase` para clases, `snake_case` para métodos, `UPPER_SNAKE_CASE` para constantes.
- Tipado: código nuevo con type hints; código antiguo sin.
- Errores: `ValueError` para validación, guard clauses devolviendo `None`/`False`, `print()` (no módulo logging).
- Pruebas obligatorias con `unittest` (stdlib), sin pytest como dependencia directa en tests.
- Sin linter/formatter configurado (sin ruff/flake8/black/pyproject.toml).
- Entrada principal: `main_v3.py`. `main_v2.py` en `legacys/`. `__main__.py` vacío.
- Web dashboard (Flask) arranca automáticamente al ejecutar `main_v3.py`.

## Estado de Madurez

- Fase 1–4: **completadas** (línea base V3 registrada).
- Fase 5: **en curso** — implementación del Cerebro Cíclico V4.
- Release candidate v1.0 documentado; siguiente fase dirigida a integración de arquitectura V4.

## Documentación Histórica

El detalle de las fases 1-4 y los planes originales se resume en `docs/historial/` (índice en `docs/historial/README.md`). Estos resúmenes son referencia histórica; `.context/ROADMAP.md` sigue siendo la única fuente de la verdad.
