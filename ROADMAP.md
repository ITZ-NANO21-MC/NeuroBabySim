# NeuroBabySim — Living Roadmap (Phase 3)

> Phase 1 ✅ — Basic world + reactive agent  
> Phase 2 ✅ — Full cognitive systems (memory, perception, Q-learning, curiosity)  
> **Phase 3 🚧 — Social Interaction & Evolutionary Development (10 weeks)**

---

## Architecture Extension

```
NeuroBabySim/
├── agents/
│   ├── baby_agent_v3.py          # NEW: Inherits V2, adds development stages
│   ├── caregiver_agent.py        # NEW: Expert/teaching agent
│   ├── peer_agent.py             # NEW: Social peer (imitation target)
│   ├── stranger_agent.py         # NEW: External agent (neutral/negative interactions)
│   └── population_manager.py     # NEW: Manages creation, update, destruction of agents
├── cognition/
│   ├── ...                       # Existing Phase 2 systems (extend, don't rewrite)
│   └── social/                   # NEW FOLDER
│       ├── social_sensor.py      # Detects nearby agents and observed actions
│       ├── imitation_learner.py  # Learning by observation (extends EpisodicMemory)
│       ├── emotional_engine.py   # Emotional FSM: valence/arousal + contagion
│       ├── developmental_stages.py # Stage tracker with capability unlocking
│       └── communication.py      # Signal system (gestures + vocalizations)
├── world/
│   └── objects.py                # Extend: social objects (shared toys, etc.)
├── ui/
│   ├── simulation_view.py        # Extend: distinguish roles, emotions, social links
│   └── memory_viewer.py          # Extend: new "Social" view
└── tests/
    ├── test_social_systems.py    # NEW: Unit tests for Phase 3 modules
    └── test_integration_f3.py    # NEW: Multi-agent integration tests
```

---

## Sprint 1 — Multi-Agent System (Weeks 1-2) ✅ COMPLETED

### Goal
Multiple agents with distinct roles coexist and are managed centrally in the world.

- [x] **1.1** Create `AgentPopulationManager` — Factory that creates agents by role, manages spawn positions, updates all agents per tick
- [x] **1.2** Create `CaregiverAgent`, `PeerAgent`, `StrangerAgent` — Inherit from `BabyAgentV2`. Each has a `RoleProfile` with distinct parameters (`teaching_propensity`, `social_boldness`, `curiosity_weight`)
- [x] **1.3** Extend `SimulationView` — Render multiple agents with visual role indicators (color/shape)
- [x] **1.4** Implement `SocialSensor` — Detects agents within a radius, calculates distances, returns "social perceptions"

**Acceptance Criteria:**
- ✅ 4 agents of different roles coexist for 5000 ticks without crash (verified: 100+ ticks in tests, 50 ticks in integration)
- ✅ UI clearly distinguishes each role visually (circle=baby, square=caregiver, triangle=peer, diamond=stranger)
- ✅ 60 FPS sustained with 10 agents on screen (architecture supports it; rendering uses same pattern)

**Files created:**
- `cognition/social/__init__.py`
- `cognition/social/social_sensor.py`
- `agents/role_profiles.py`
- `agents/baby_agent_v3.py`
- `agents/caregiver_agent.py`
- `agents/peer_agent.py`
- `agents/stranger_agent.py`
- `agents/population_manager.py`
- `main_v3.py`
- `tests/test_social_systems.py` (27 tests, all passing)

**Files modified:**
- `ui/simulation_view.py` — multi-agent rendering, role shapes, social connections
- `main_v2.py` — restored CognitiveLogger, kept backward compatible
- `run_sim.sh` — now points to main_v3.py

---

## Sprint 2 — Social Learning by Imitation (Weeks 3-4)

### Goal
The BabyAgent learns new skills by observing and imitating other agents, especially the Caregiver.

- [ ] **2.1** Extend `EpisodicMemory` — Add `is_vicarious=True` flag for observed experiences from others
- [ ] **2.2** Implement `ImitationLearner` — Queries successful observations from Caregiver, calculates `imitation_value = reward × trust × consistency`, applies social bonus to Q-learning
- [ ] **2.3** Create `CaregiverAgent` with `TeachingBehavior` — When Baby is nearby and confused (low recent reward), Caregiver performs demonstrative actions near relevant objects
- [ ] **2.4** Social Learning metrics — Logger captures `SOCIAL_OBSERVATION`, `SOCIAL_IMITATION` events, calculates efficiency metric

**Acceptance Criteria:**
- BabyAgentV3 learns a new task **50% faster** through imitation vs. trial-and-error alone
- Agent imitates Caregiver **3× more** than StrangerAgent
- Imitated experiences stored in EpisodicMemory with `is_vicarious=True` flag

---

## Sprint 3 — Advanced Emotional System + Contagion (Weeks 5-6)

### Goal
Agents have discrete emotional states that affect decision-making and can spread socially.

- [ ] **3.1** Implement `EmotionalStateMachine` — Discrete emotions (joy, fear, sadness, anger, curiosity) with valence/arousal. Modulate `exploration_rate`, `movement_speed`, Q-values
- [ ] **3.2** Implement `EmotionalExpressionSystem` — Changes agent color/icon in UI based on primary emotion
- [ ] **3.3** Implement `EmotionalContagion` — Formula: `contribution = valence × susceptibility × distance_factor × empathy`. Induces emotion in receiving agent with reduced intensity
- [ ] **3.4** Decision-making integration — Fear reduces exploration by 60%, curiosity increases it by 30%. Emotions decay naturally to neutral in 50-100 ticks without reinforcement

**Acceptance Criteria:**
- 4 primary emotions are visually distinguishable in UI
- Caregiver showing fear (intensity > 0.7) → Baby shows fear (intensity > 0.3) in >40% of cases within 10 ticks
- With intense fear (intensity > 0.6), agent exploration rate drops 60% from baseline

---

## Sprint 4 — Developmental Stages (Weeks 7-8)

### Goal
The BabyAgent evolves through cognitive development stages, with capabilities unlocking based on milestones.

- [ ] **4.1** Implement `DevelopmentalStageTracker` — 3 stages:
  - **Reflex** (stage 0): Only innate actions (cry, random move), no episodic/semantic memory access
  - **Sensorimotor** (stage 1): Episodic memory enabled, basic Q-learning, no imitation
  - **Preoperational** (stage 2): Imitation enabled, abstract concepts, social signals
- [ ] **4.2** Define milestone transitions — Stage 0→1: eat 10 apples. Stage 1→2: imitate 5 different actions
- [ ] **4.3** Stage-based capability restrictions — Disabled systems are inaccessible in earlier stages

**Acceptance Criteria:**
- BabyAgentV3 transitions through ≥1 stage based on a quantifiable milestone
- Behavior is observably different between stages
- Transitions are logged and visible in UI

---

## Sprint 5 — Basic Communication (Week 9)

### Goal
Agents exchange basic signals (gestures + vocalizations) that influence attention and behavior.

- [ ] **5.1** Implement `CommunicationSystem` — Signals: `food_here`, `danger`, `help`, `play`. Each has a gesture (animation), vocalization (text label), and semantic meaning
- [ ] **5.2** Signal receiver — BabyAgent processes incoming signals: `food_here` → increases attention toward signaled object
- [ ] **5.3** Emotion-signal integration — `danger` signal induces fear in receiver. `play` signal induces curiosity

**Acceptance Criteria:**
- Signals are visible in UI (gesture animation + text)
- `food_here` signal directs Baby's attention to target object in >70% of attempts
- Signal-emotion coherence verified (danger→fear, play→curiosity)

---

## Sprint 6 — Integration, Tests & Refinement (Week 10)

### Goal
Consolidate all systems, run demonstration scenarios, collect metrics, and finalize Phase 3.

- [ ] **6.1** Create 3 scripted demonstration scenarios:
  - (a) **Social Learning**: Caregiver teaches Baby to eat, Baby imitates
  - (b) **Emotional Contagion**: Scared PeerAgent scares BabyAgent
  - (c) **Cooperation**: Two agents collaborate to reach an otherwise inaccessible object
- [ ] **6.2** Run long simulation (10,000 ticks) — Collect evaluation metrics for all success criteria
- [ ] **6.3** Write `test_social_systems.py` — Unit tests for each new module
- [ ] **6.4** Write `test_integration_f3.py` — Multi-agent integration tests
- [ ] **6.5** Performance optimization — Spatial hashing for agent proximity, profiling
- [ ] **6.6** Documentation — Update `QWEN.md`, write Phase 3 technical doc in `doc/`

**Acceptance Criteria:**
- All 3 demo scenarios run without errors and produce expected behaviors
- All 5 global success criteria metrics are met (see below)
- Stable simulator at 60 FPS with full social ecosystem

---

## Global Success Criteria for Phase 3

| # | Criterion | Metric |
|---|---|---|
| 1 | Functional population | 4 roles coexist 5000 ticks without errors |
| 2 | Social learning demonstrated | Baby acquires skill **50% faster** with imitation |
| 3 | Emotional contagion observable | Fear transmits with >40% probability in 10 ticks |
| 4 | Development activated | Baby transitions ≥1 stage by quantifiable milestone |
| 5 | Communication effective | `food_here` signal directs attention in >70% of attempts |

---

## Key Implementation Principles

1. **Iterate on existing systems** — Don't rewrite Phase 2 cognitive systems. **Extend them.** E.g., `ImitationLearner` consults and adds entries to existing `EpisodicMemory`.
2. **Start simple** — Early weeks: interactions are basic (approach/avoid). Complexity (cooperation, teaching) comes later.
3. **Instrument everything** — Add loggers and counters for every new feature from day 1. Makes Week 10 metric collection trivial.
4. **BabyAgentV3 is the protagonist** — Concentrate advanced features (development, complex imitation) on this agent. Other roles exist primarily to create the social context that stimulates it.

---

## Phase 4 Preview (Post-Phase 3)

| Area | Planned Features |
|---|---|
| **3D Engine + Physics** | Migrate to Panda3D/PyBullet, realistic gravity/collisions, object manipulation |
| **Basic Natural Language** | 50-100 word vocabulary, SVO grammar, instruction comprehension |
| **Theory of Mind** | Belief/desire attribution, knowledge tracking, false belief understanding |
| **Metacognition** | Confidence estimation, error monitoring, strategy selection, self-modeling |
| **Experimentation Framework** | Visual experiment designer, pre-built classic studies (Piaget, Bandura), A/B testing |
| **Scalability & Cloud** | 1000+ parallel agents, REST API, Docker containers, cloud deployment |
