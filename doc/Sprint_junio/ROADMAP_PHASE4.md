# NeuroBabySim — Living Roadmap (Phase 4)

> Phase 1 ✅ — Basic world + reactive agent
> Phase 2 ✅ — Full cognitive systems (memory, perception, Q-learning, curiosity)
> Phase 3 ✅ — Social Interaction & Evolutionary Development (10 weeks, 70% criteria met)
> **Phase 4 ✅ — Complete Cognitive Research Platform (COMPLETED — API/Dashboard movidos a Fase 5)**

---

## Architecture Decision: 2D vs 3D

| Motor | Estado | Propósito |
|-------|--------|-----------|
| **Pygame 2D** (actual) | ✅ **SE MANTIENE** | Simulación ligera, investigación rápida, pruebas unitarias, headless |
| **Panda3D/PyBullet 3D** (nuevo) | 🚧 Planificado | Simulación inmersiva, manipulación de objetos, física realista, demos |

**Estrategia**: Ambos motores coexisten. El 2D sigue siendo el motor principal para investigación (más rápido, más reproducible, headless). El 3D es un módulo opcional para demos visuales y experimentos que requieren física/manipulación.

```
NeuroBabySim/
├── world/
│   ├── environment.py          # 2D world (ACTUAL, se mantiene)
│   └── environment_3d.py       # 3D world (NUEVO, opcional)
├── renderers/
│   ├── pygame_2d.py            # 2D renderer (ACTUAL, se mantiene)
│   └── panda3d_3d.py           # 3D renderer (NUEVO, opcional)
```

---

## Phase 4 Architecture Preview

```
NEURO_BABY_SIMULATOR_v4/
├── core/                          # Config, constants, enums
├── world/                         # 2D world (kept) + 3D world (new, optional)
├── agents/                        # Multi-agent population (Baby, Caregiver, Peer, Stranger)
├── cognition/                     # All cognitive systems from Phase 2-3
│   ├── memory/                    # Episodic, semantic, working
│   ├── perception/                # Vision, interoception
│   ├── learning/                  # Q-learning, curiosity
│   ├── social/                    # Social sensor, imitation, emotional, developmental, communication
│   └── [NEW] metacognition/       # Confidence, error monitoring, self-model
├── [NEW] language/                # Vocabulary, grammar, comprehension
├── [NEW] theory_of_mind/          # Belief/desire attribution, false belief
├── [NEW] experiments/             # Experiment designer, pre-built studies
├── ui/
│   ├── pygame_2d/                 # 2D simulation view (kept)
│   └── [NEW] experiment_ui/       # Visual experiment designer
├── tests/                         # All tests from Phase 1-3 + new
├── api/                           # [NEW] REST API for programmatic control
└── doc/                           # Full documentation
```

---

## Sprint 7 — Metacognition (Weeks 1-3)

### Goal
Agents think about their own thinking: estimate confidence, monitor errors, select strategies, and model their own capabilities.

- [x] **7.1** Implement `ConfidenceEstimator` — Agent estimates how confident it is in each Q-value or memory retrieval. Formula: `confidence = f(experience_count, reward_variance, recency)`
- [x] **7.2** Implement `ErrorMonitor` — Detects when agent's predictions/actions outcomes differ from expectations. Triggers learning rate increase and memory review.
- [x] **7.3** Implement `StrategySelector` — Agent chooses between exploration, exploitation, imitation, or help-seeking based on context and confidence.
- [x] **7.4** Implement `SelfModel` — Agent maintains an internal model of its own capabilities (what it knows, what it doesn't).
- [x] **7.5** Implement `LearningToLearn` — Agent optimizes its own learning parameters (learning rate, exploration rate, memory consolidation rate) based on performance.

**Acceptance Criteria:**
- Agent can report confidence level (0-1) for its top-3 actions
- Error detection triggers a measurable behavioral change (e.g., increased exploration)
- Strategy selection is context-sensitive (low confidence → seek help/imitate)
- Self-model is queryable: "Can I eat?" → Yes/No with confidence
- Learning parameters adapt over 5000 ticks

**Files to create:**
- `cognition/metacognition/__init__.py`
- `cognition/metacognition/confidence.py`
- `cognition/metacognition/error_monitor.py`
- `cognition/metacognition/strategy_selector.py`
- `cognition/metacognition/self_model.py`

**Files to modify:**
- `agents/baby_agent_v3.py` → integrate metacognitive systems
- `cognition/learning/reinforcement.py` → use confidence in Q-value selection
- `ui/simulation_view.py` → display confidence/confidence metrics
- `tests/test_metacognition.py`

---

## Sprint 8 — Theory of Mind (Weeks 4-6)

### Goal
Agents model the mental states of other agents: what they believe, what they want, what they know.

- [x] **8.1** Implement `BeliefAttribution` — Agent infers what other agents believe based on their observed actions. E.g., "Caregiver went to the apple → Caregiver believes apple is there."
- [x] **8.2** Implement `DesireAttribution` — Agent infers what other agents want based on their behavior patterns. E.g., "Caregiver always goes to food → Caregiver desires food."
- [x] **8.3** Implement `KnowledgeTracker` — Agent tracks what other agents have seen/experienced. "I saw the apple, and I saw Caregiver see the apple → Caregiver knows about the apple."
- [x] **8.4** Implement `FalseBeliefTest` — Agent can detect when another agent has a false belief (Sally-Anne test simplified). "I moved the apple, but Caregiver didn't see → Caregiver believes apple is in old location."
- [x] **8.5** Implement `VisualPerspectiveTaking` — Agent estimates what other agents can currently see based on position and orientation.

**Acceptance Criteria:**
- Agent can answer "What does X believe?" with a location/object
- Agent can answer "What does X want?" with a goal type
- False belief detection works in scripted scenarios
- Visual perspective taking is >70% accurate in 2D world
- Baby uses ToM to decide whether to ask Caregiver for help

**Files to create:**
- `cognition/theory_of_mind/__init__.py`
- `cognition/theory_of_mind/belief_attribution.py`
- `cognition/theory_of_mind/desire_attribution.py`
- `cognition/theory_of_mind/knowledge_tracker.py`
- `cognition/theory_of_mind/false_belief.py`
- `cognition/theory_of_mind/perspective_taking.py`

**Files to modify:**
- `agents/baby_agent_v3.py` → ToM integration in decision-making
- `cognition/social/social_sensor.py` → extend with ToM data
- `ui/simulation_view.py` → display ToM panel (what baby thinks etros. Este módulo evalúa continuamente el rendimiento del agente usando los otros sistemas metacognitivos:

Tasa de error alta (error_monitor): El agente aumenta temporalmente su learning_rate (alpha) para aprender más rápido de sus fallos y aumenta su exploration_rate (epsilon) para probar nuevas estrategias y salir de mínimos locales.
Confianza alta (confidence_estimator) + Éxito sostenido: El agente reduce su learning_rate (para no desestabilizar su Q-table cuando ya domina una tarea) y reduce la exploración para "explotar" el conocimiento consolidado.
Integración en BabyAgentV3:

Inicialicé LearningToLearn en el constructor del agente, pasándole las referencias de q_learning, error_monitor y confidence_estimator.
Añadí un bucle de actualización periódica en execute_action. Ahora el bebé reothers think)
- `tests/test_theory_of_mind.py`

---

## Sprint 9 — Basic Natural Language (Weeks 7-9)
**Goal:** Agent can understand and produce simple descriptive sentences.

**Tasks:**
- [x] 9.1 `Vocabulary`: 50-100 words categorized (nouns, verbs, adjectives, pronouns).
- [x] 9.2 `GrammarEngine`: SVO (Subject-Verb-Object) sentence construction and parsing.
- [x] 9.3 `InstructionComprehension`: Agent can parse and act on simple verbal instructions.
- [x] 9.4 `ProductionSystem`: Agent generates simple descriptions of its state (e.g., "I see apple", "I want sleep").
- [x] 9.5 `WordLearning`: Agent learns new words by associating them with perceived objects when Caregiver speaks.
- [x] 9.6 Integrate Language into `SimulationView` UI (chat log).

**Acceptance Criteria:**
- Vocabulary of ≥50 words functional
- SVO sentences parsed and generated correctly
- 3+ instructions comprehended and executed
- Agent produces ≥5 different sentence types
- New word learned after 3-5 co-occurrences

**Files to create:**
- `cognition/language/__init__.py`
- `cognition/language/vocabulary.py`
- `cognition/language/grammar.py`
- `cognition/language/instructions.py`
- `cognition/language/word_learning.py`

**Files to modify:**
- `agents/caregiver_agent.py` → caregiver speaks instructions
- `agents/baby_agent_v3.py` → baby comprehends and produces language
- `ui/simulation_view.py` → speech bubble display
- `tests/test_language.py`

---

## Sprint 10 — Experiment Framework (Weeks 10-12)

### Goal
Framework for designing and running scientific experiments: visual designer, pre-built classic studies, A/B testing, statistical analysis.

- [x] **10.1** Implement `ExperimentDesigner` — Python API for defining experiments: conditions, variables, metrics, hypotheses. Configurable via YAML/JSON.
- [x] **10.2** Implement `PreBuiltExperiments` — Classic psychology studies pre-configured:
  - [x] (a) **Piaget Object Permanence**: Hide object, check if baby searches
  - [x] (b) **Bandura Bobo Doll**: Baby observes aggressive/non-aggressive model, imitates
  - [x] (c) **Sally-Anne False Belief**: Track where baby thinks agent will look
  - [x] (d) **Marshmallow Test**: Immediate small reward vs delayed large reward
  - [ ] (e) **A-Not-B Error**: Object hidden at A repeatedly, then at B — check where baby searches
- [x] **10.3** Implement `ABTestRunner` — Run two conditions side-by-side, collect metrics, compute statistical significance (t-test, effect size).
- [x] **10.4** Implement `DataCollector` — Automated metric collection: action frequencies, emotion distributions, learning curves, social network graphs.
- [x] **10.5** Implement `ReportGenerator` — Generate experiment reports: summary statistics, graphs, conclusions, reproducibility notes.

**Acceptance Criteria:**
- 3+ pre-built experiments run without errors
- A/B test produces p-values and effect sizes
- Data collection is automated (no manual counting)
- Report is generated as HTML/PDF with graphs
- Experiment configuration is reproducible (YAML/JSON)

**Files to create:**
- `experiments/__init__.py`
- `experiments/designer.py`
- `experiments/prebuilt/` (piaget.py, bandura.py, sally_anne.py, marshmallow.py, a_not_b.py)
- `experiments/ab_test.py`
- `experiments/data_collector.py`
- `experiments/report.py`

**Files to modify:**
- `main_v3.py` → experiment mode flag
- `ui/simulation_view.py` → experiment control panel
- `tests/test_experiments.py`

---

## Sprint 11 — Scalability & API (Weeks 13-14)

### Goal
Support parallel simulations, REST API for programmatic control, profiling and optimization.

- [x] **11.1** Implement `ParallelSimulationRunner` — Run N simulations in parallel using multiprocessing. Aggregate results. **(COMPLETADO)**
- [ ] **11.2** Implement `REST API` — Flask/FastAPI endpoints: `/start`, `/stop`, `/tick`, `/status`, `/metrics`, `/experiment`. JSON request/response. **(Planificado para Fase 5 - Mes 5)**
- [ ] **11.3** Implement `ProfilingTools` — CPU/memory profiling, bottleneck detection, FPS monitoring.
- [x] **11.4** Optimize spatial hashing — Ensure O(1) proximity queries for 100+ agents. **(COMPLETADO)**
- [x] **11.5** Implement `HeadlessBatchRunner` — Run hundreds of simulations without GUI for parameter sweeps and hyperparameter optimization. **(COMPLETADO)**

**Acceptance Criteria:**
- 100 simulations run in parallel in <5 minutes
- API responds to all endpoints with correct JSON
- Profiling identifies top-3 bottlenecks
- 100 agents in 2D world at >10 ticks/sec
- Batch runner produces aggregate statistics CSV

**Files to create:**
- `api/__init__.py`
- `api/server.py` (FastAPI REST API)
- `api/routes.py`
- `utils/parallel.py`
- `utils/profiler.py`
- `utils/batch_runner.py`

**Files to modify:**
- `world/environment.py` → optimize spatial hashing
- `agents/population_manager.py` → support 100+ agents
- `tests/test_api.py`
- `tests/test_scalability.py`

---

## Sprint 12 — 3D Renderer (Optional, Weeks 15-16)

### Goal
Optional 3D visualization module using Panda3D. NOT a replacement for 2D — an alternative renderer for demos and physics experiments.

- [ ] **12.1** Implement `World3D` — Panda3D scene with same objects as 2D world (apples, fire, beds, trees, rocks, water).
- [ ] **12.2** Implement `Agent3DRenderer` — Render agents as 3D capsules with emotion-based colors and role-based shapes.
- [ ] **12.3** Implement `PhysicsIntegration` — Optional PyBullet for gravity, collisions, object manipulation.
- [ ] **12.4** Implement `2D3DSync` — Keep 2D logic and 3D rendering in sync. Same simulation state, different visual representation.
- [ ] **12.5** Create `Demo Scenarios` — 3-5 visually impressive demos showcasing 3D capabilities.

**Acceptance Criteria:**
- 3D world renders same state as 2D world
- Agents visible with correct colors and roles
- Basic physics (gravity, collision) working
- 30+ FPS in 3D with 4 agents
- 3 demo scenarios run without errors

**Files to create:**
- `renderers/panda3d_3d.py`
- `world/environment_3d.py`
- `physics/pybullet_wrapper.py`
- `demos/__init__.py`
- `demos/scenario_*.py`

**Note:** This sprint is **optional** and can be deferred if priorities are research capabilities over visual fidelity.

---

## Sprint 13 — Documentation & Launch (Week 16) ✅ COMPLETED

### Goal
Finalize documentation, write scientific paper outline, create tutorials, prepare for public release.

- [x] **13.1** Write `Phase 4 Technical Report` — Comprehensive document covering all new systems, architecture, evaluation results.
- [ ] **13.2** Create `Tutorials` — Step-by-step guides for: running simulations, designing experiments, using the API, interpreting results.
- [ ] **13.3** Write `Scientific Paper Outline` — Structure for submission to CogSci/ICDL/NeurIPS: abstract, intro, methods, results, discussion.
- [x] **13.4** Create `CONTRIBUTING.md` and `README.md` — Clear instructions for new contributors.
- [x] **13.5** Final `10,000+ tick evaluation` — Run comprehensive evaluation with all Phase 4 systems active, collect final metrics.

**Acceptance Criteria:**
- Phase 4 technical report ≥20 pages
- ≥3 tutorials written and tested
- Paper outline complete with all sections
- README updated with Phase 4 features
- Final evaluation shows ≥80% criteria met

**Files to create:**
- `doc/phase4_technical_report.md`
- `doc/tutorials/` (running_simulations.md, designing_experiments.md, using_api.md)
- `doc/scientific_paper_outline.md`
- `CONTRIBUTING.md`

---

## Global Success Criteria for Phase 4

| # | Criterion | Metric | Target |
|---|---|---|--------|
| 1 | Metacognition functional | Agent reports confidence, adapts strategy | Confidence accuracy >70% |
| 2 | Theory of Mind | Baby passes simplified Sally-Anne | >60% correct answers |
| 3 | Language comprehension | Agent follows 3+ instruction types | >70% compliance |
| 4 | Experiment framework | 3 pre-built experiments run | All 3 produce valid results |
| 5 | Scalability | 100 agents in parallel | >10 ticks/sec |
| 6 | API functional | All REST endpoints respond | 100% correct JSON |
| 7 | 3D renderer (optional) | Renders same state as 2D | Visual parity |
| 8 | Research ready | Can replicate 1 classic study | Piaget or Bandura |

---

## Key Implementation Principles for Phase 4

1. **Build on Phase 3** — Don't rewrite social systems. Extend them. E.g., ToM extends SocialSensor; Language extends CommunicationSystem.
2. **Test-driven** — Every new module has unit tests from day 1. Integration tests for cross-module interactions.
3. **Instrument everything** — All new systems expose metrics. Experiment framework uses these metrics automatically.
4. **2D first, 3D optional** — Research capability prioritizes reproducibility and speed over visual fidelity. 3D is a nice-to-have.
5. **API from the start** — Design programmatic interfaces before building UIs. UIs consume the same APIs as external users.

---

## Timeline Summary

| Sprint | Weeks | Duration | Focus |
|--------|-------|----------|-------|
| 7 | 1-3 | 3 weeks | Metacognition |
| 8 | 4-6 | 3 weeks | Theory of Mind |
| 9 | 7-9 | 3 weeks | Natural Language |
| 10 | 10-12 | 3 weeks | Experiment Framework |
| 11 | 13-14 | 2 weeks | Scalability & API |
| 12 | 15-16 | 2 weeks | 3D Renderer (optional) |
| 13 | 16 | 1 week | Documentation & Launch |
| **Total** | **1-16** | **16 weeks** | **Full Phase 4** |

---

## Phase 4 Dependencies

```
Sprint 7 (Metacognition)
  └── Depends on: Phase 3 (Q-learning, memory, emotional engine)

Sprint 8 (Theory of Mind)
  └── Depends on: Phase 3 (SocialSensor, communication)
  └── Sprint 7 (confidence helps belief attribution)

Sprint 9 (Language)
  └── Depends on: Phase 3 (CommunicationSystem)

Sprint 10 (Experiments)
  └── Depends on: Sprint 7, 8, 9 (needs systems to experiment with)

Sprint 11 (Scalability)
  └── No dependencies (infrastructure layer)

Sprint 12 (3D Renderer)
  └── No dependencies (visualization layer, optional)

Sprint 13 (Documentation)
  └── Depends on: All previous sprints
```

---

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Theory of Mind too complex | High | Start with simple attribution (action→goal), iterate |
| Language integration breaks existing systems | High | Use separate module, integrate through clean interfaces |
| 3D renderer diverts resources | Medium | Keep 2D as priority, 3D is stretch goal |
| Scalability bottlenecks | Medium | Profile early, optimize spatial hashing, use multiprocessing |
| Experiment framework too abstract | Low | Start with concrete examples (Piaget), generalize later |
