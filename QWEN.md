# NeuroBabySim — Project Context

## Project Overview

**NeuroBabySim** is a cognitive simulation project that implements a baby agent with biologically-inspired cognitive systems. The agent lives in a 2D simulated world, interacts with objects (apples, fire, water, beds, trees, rocks), and learns through experience using reinforcement learning, memory systems, and perception modules.

The project is structured as a research platform for studying cognitive development, memory formation, and learning in artificial agents. It's built in **Python** with **Pygame** for the 2D simulation rendering.

### Current State
- **Phase 1**: Basic simulation world and agent (completed)
- **Phase 2**: Full cognitive systems — episodic/semantic/working memory, visual perception, interoception, Q-learning, curiosity module, and cognitive visualization panel (completed)
- **Phase 3**: Planned — imitation learning, advanced emotions, developmental stages, basic communication

## Architecture

```
NeuroBabySim/
├── core/                    # Configuration and constants
│   ├── config.py            # Centralized config (window, colors, agent params)
│   └── constants.py         # Enums: ObjectType, ActionType, AgentState
├── world/                   # Simulated environment
│   ├── environment.py       # World class with spatial hashing, day/night cycle
│   └── objects.py           # WorldObjectFactory for creating objects
├── agents/                  # Agent implementations
│   ├── base_agent.py        # Base agent class (movement, needs, state)
│   ├── baby_agent_v2.py     # Phase 2 agent with full cognitive systems
│   └── legacy/              # Phase 1 legacy code
├── cognition/               # Cognitive systems (Phase 2)
│   ├── memory/
│   │   ├── episodic_memory.py   # Sequential experience storage (1000 events)
│   │   ├── semantic_memory.py   # Concept graph with networkx
│   │   └── working_memory.py    # Short-term attention (7±2 capacity)
│   ├── perception/
│   │   ├── vision.py            # 150px FOV, 8-sector resolution
│   │   └── interoception.py     # Internal sensations (hunger, pain, fatigue)
│   ├── learning/
│   │   ├── reinforcement.py     # Q-learning with experience replay
│   │   └── curiosity.py         # Novelty-based intrinsic motivation
│   └── drives/              # Internal drives
├── ui/                      # User interface
│   ├── simulation_view.py   # Pygame rendering, event handling, cognitive panel
│   └── memory_viewer.py     # Memory visualization with 5 views
├── tests/                   # Unit and integration tests
│   └── test_cognitive_systems.py
├── doc/                     # Technical documentation (Spanish)
├── legacys/                 # Legacy code from earlier phases
├── main_v2.py               # Main entry point — NeuroBabySimulatorV2
└── __main__.py              # Module entry point
```

## Key Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.x | Core language |
| Pygame | 2.5.0 | 2D rendering, event handling |
| NumPy | 1.24.0 | Numerical computations |
| NetworkX | 3.1 | Semantic memory graph |
| pandas | 2.0.0 | Data analysis |
| matplotlib | 3.7.0 | Visualization |
| python-igraph | 0.10.8 | Graph visualization |
| scikit-learn | 1.3.0 | ML utilities |
| PyYAML | 6.0 | Configuration |

## Building and Running

### Prerequisites
```bash
pip install -r requirements.txt
```

### Run Simulation
```bash
./run_sim.sh
# or directly:
python main_v2.py
```

### Run Tests
```bash
./run_tests.sh
# or:
python -m pytest tests/test_cognitive_systems.py -v
```

### Individual Test Scripts
```bash
python test_hunger.py        # Test hunger/metabolism system
```

## Controls (During Simulation)

| Key | Action |
|-----|--------|
| **SPACE** | Pause/Resume |
| **R** | Reset simulation |
| **M** | Toggle cognitive panel |
| **C** | Add apple at cursor |
| **F** | Add fire at cursor |
| **B** | Add bed at cursor |
| **W** | Add water at cursor |
| **T** | Add tree at cursor |
| **K** | Add rock at cursor |
| **ESC** | Quit |

## Agent Cognitive Systems

### Memory Systems
- **Episodic Memory**: Stores up to 1,000 experiences with similarity-based retrieval and consolidation
- **Semantic Memory**: Graph-based concept storage with innate concepts (sucking, crying, self, hunger) and learned relations
- **Working Memory**: Capacity-limited (7±2) attention buffer with activation decay

### Perception
- **Visual Perception**: 150px radius FOV, 8 angular sectors, change detection
- **Interoception**: Internal state mapping (hunger→sigmoid, fatigue→energy, pain→extremes) producing valence/arousal emotions

### Learning
- **Q-Learning**: Tabular RL with ε-greedy policy, experience replay (batch size 16), convergence tracking
- **Curiosity Module**: Novelty-based intrinsic reward, decays over time, encourages exploration

### Decision Flow
1. **Perceive** → visual + interoceptive input
2. **Query Memory** → retrieve similar experiences
3. **Q-Learning** → choose action with ε-greedy + curiosity bonus
4. **Execute** → perform action, calculate reward (extrinsic + intrinsic)
5. **Learn** → update Q-table, store in episodic memory
6. **Consolidate** → periodically transfer important memories to semantic memory

## Development Conventions

- **Language**: Code comments and documentation are primarily in **Spanish**
- **Structure**: Module-based architecture with clear separation of concerns (core, world, agents, cognition, ui)
- **Enums**: Uses Python `Enum` for type safety (ObjectType, ActionType, AgentState)
- **Configuration**: Centralized in `core/config.py` — all tunable parameters live there
- **Testing**: Unit tests use `unittest` framework; tests are in `tests/` directory
- **Logging**: Simulation outputs JSON log files (`simulation_log_YYYYMMDD_HHMMSS.json`) with agent stats, cognitive metrics, and timestamps
- **Versioning**: Agent versions are explicit (BabyAgentV2 vs base_agent)

## Important Notes

- The `__main__.py` file is empty; the main entry point is `main_v2.py`
- Simulation logs are saved as JSON in the project root
- The ROADMAP.md is managed by `pm-loop.mjs` and uses checkbox-style task tracking
- The `doc/` folder contains detailed technical documentation in Spanish for all phases
- Phase 3 documentation exists in `doc/` but the code is not yet implemented

## Qwen Added Memories
- Model-ia
- model-ia
- model-ia
- model
- ia
- Ia
