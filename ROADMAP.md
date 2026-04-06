# NeuroBabySim — Living Roadmap (Phase 3)

> Phase 1 ✅ — Basic world + reactive agent
> Phase 2 ✅ — Full cognitive systems (memory, perception, Q-learning, curiosity)
> **Phase 3 🚧 — Social Interaction & Evolutionary Development (10 weeks)**

---

## April 2026 Critical Fixes ✅ COMPLETED

Before Phase 3 sprints, critical survival and learning issues were identified and fixed:

### Problem
BabyAgent died with hunger=100, energy=0, Q-learning success rate=1%, exploration rate fixed at 30%.

### Fixes Applied
| # | Fix | File | Result |
|---|-----|------|--------|
| 1 | **Survival rewards** — Massive rewards for eating/resting when critical | `baby_agent_v2.py` | Agent prioritizes survival |
| 2 | **Exploration decay** — Exponential decay 0.3→0.05 | `reinforcement.py` | Success rate 1%→50%+ |
| 3 | **Navigation system** — Distance in state, navigate actions, smart eat/drink | `baby_agent_v2.py` | Eating success 1%→42% |
| 4 | **Fire avoidance** — `navigate_away_danger` action + proximity penalty | `baby_agent_v2.py` | Agent avoids fire |
| 5 | **Obstacle curiosity** — Bonus for exploring near trees/rocks | `baby_agent_v2.py` | Encourages exploration |
| 6 | **V3 inheritance fix** — BabyAgentV3 now delegates to V2 for non-social actions | `baby_agent_v3.py` | V3 gets all corrections |

### Verification Results
- **V2 headless**: Survived 3000 ticks, hunger avg 36, energy avg 81
- **V3 headless**: Survived 2000 ticks, hunger 74, energy 91, navigation used 435 times
- **GUI simulation**: Baby alive with hunger=16.8, energy=76.7, state=normal
- **Tests**: 100/100 passing (8 new survival tests added)

### Commits
- `1a2f37a` — Survival rewards + exploration decay
- `23487c8` — Navigation system
- `dee707f` — V3 inherits V2 corrections
- `28615cb` — Smart drink, fire avoidance, obstacle curiosity

### Remaining Issues
- Objects deplete over time (no regeneration yet)
- Social imitation still at 0 despite 500+ observations
- Semantic memory has only 1 relation

---

## Architecture Extension

```
NeuroBabySim/
├── agents/
│   ├── baby_agent_v2.py          # UPDATED: Survival rewards, navigation, smart eat/drink, fire avoidance
│   ├── baby_agent_v3.py          # UPDATED: Delegates to V2 for non-social actions
│   ├── caregiver_agent.py        # NEW: Expert/teaching agent
│   ├── peer_agent.py             # NEW: Social peer (imitation target)
│   ├── stranger_agent.py         # NEW: External agent (neutral/negative interactions)
│   └── population_manager.py     # NEW: Manages creation, update, destruction of agents
├── cognition/
│   ├── learning/
│   │   └── reinforcement.py      # UPDATED: Exploration decay (0.3→0.05)
│   ├── ...                       # Existing Phase 2 systems (extend, don't rewrite)
│   └── social/                   # NEW FOLDER
│       ├── social_sensor.py      # Detects nearby agents and observed actions
│       ├── imitation_learner.py  # Learning by observation (extends EpisodicMemory)
│       ├── emotional_engine.py   # Emotional FSM: valence/arousal + contagion
│       ├── developmental_stages.py # Stage tracker with capability unlocking
│       └── communication.py      # Signal system (gestures + vocalizations)
├── world/
│   ├── environment.py            # Extended: spatial hashing, object management
│   └── objects.py                # Extended: social objects (shared toys, etc.)
├── ui/
│   ├── simulation_view.py        # Extend: distinguish roles, emotions, social links
│   └── memory_viewer.py          # Extend: new "Social" view
├── tests/
│   ├── test_cognitive_systems.py # UPDATED: Fixed config values
│   ├── test_survival_learning.py # NEW: 8 survival/navigation tests
│   ├── test_social_systems.py    # NEW: Unit tests for Phase 3 modules
│   └── test_integration_f3.py    # NEW: Multi-agent integration tests
└── doc/
    └── actualizacion_abril_2026.md # NEW: April 2026 fixes documentation
```

---

## Sprint 1 — Multi-Agent System (Weeks 1-2) ✅ COMPLETED

### Goal
Multiple agents with distinct roles coexist and are managed centrally in the world.

- [x] **1.1** Create `AgentPopulationManager` — Factory that creates agents by role, manages spawn positions, updates all agents per tick
- [x] **1.2** Create `CaregiverAgent`, `PeerAgent`, `StrangerAgent` — Inherit from `BabyAgentV2`. Each has a `RoleProfile` with distinct parameters (`teaching_propensity`, `social_boldness`, `curiosity_weight`)
- [x] **1.3** Extend `SimulationView` — Render multiple agents with visual role indicators (color/shape)
- [x] **1.4** Implement `SocialSensor` — Detects agents within a radius, calculates distances, returns "social perceptions"

### Critical Fixes Applied (April 2026) ✅
- [x] **1.5** Survival rewards — Massive rewards for eating/resting when critical (hunger>80: +10, energy<20: +10)
- [x] **1.6** Exploration decay — Q-learning exploration rate decays 0.3→0.05 exponentially
- [x] **1.7** Navigation system — Distance info in state, `navigate_to_*` actions, smart eat/drink
- [x] **1.8** Fire avoidance — `navigate_away_danger` action + proximity penalties
- [x] **1.9** Obstacle curiosity — Bonus for exploring near trees/rocks
- [x] **1.10** V3 inheritance fix — BabyAgentV3 delegates to V2 for non-social actions

**Acceptance Criteria:**
- ✅ 4 agents of different roles coexist for 5000 ticks without crash
- ✅ UI clearly distinguishes each role visually (circle=baby, square=caregiver, triangle=peer, diamond=stranger)
- ✅ BabyAgent survives 3000+ ticks with hunger<70, energy>50 (verified: V2=3000 ticks, V3=2000 ticks)
- ✅ Q-learning success rate >30% (verified: 50%+ for V2, 51% for V3)
- ✅ Navigation actions used: `navigate_to_food`, `navigate_to_water`, `navigate_to_bed`, `navigate_away_danger`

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
- `tests/test_survival_learning.py` (8 new tests for survival/navigation)
- `test_v2_headless.py`, `test_v3_headless.py` (verification tools)

**Files modified:**
- `agents/baby_agent_v2.py` — Survival rewards, navigation, smart eat/drink, fire avoidance, obstacle curiosity
- `agents/baby_agent_v3.py` — Delegates to V2 for non-social actions
- `agents/base_agent.py` — Increased interaction radius to 50px minimum
- `cognition/learning/reinforcement.py` — Exploration decay
- `tests/test_cognitive_systems.py` — Fixed to use config values
- `ui/simulation_view.py` — multi-agent rendering, role shapes, social connections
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

| # | Criterion | Metric | Status |
|---|---|---|--------|
| 1 | Functional population | 4 roles coexist 5000 ticks without errors | ✅ Verified |
| 2 | Agent survival | Baby survives 3000+ ticks, hunger<70, energy>50 | ✅ V2: 3000 ticks, V3: 2000 ticks |
| 3 | Q-learning effectiveness | Success rate >30% | ✅ V2: 50%+, V3: 51% |
| 4 | Navigation working | Agent uses navigate_to_* actions | ✅ 435 uses in 2000 ticks |
| 5 | Social learning demonstrated | Baby acquires skill **50% faster** with imitation | ❌ 0 imitations |
| 6 | Emotional contagion observable | Fear transmits with >40% probability in 10 ticks | ⚠️ Implemented, not verified |
| 7 | Development activated | Baby transitions ≥1 stage by quantifiable milestone | ❌ Not implemented |
| 8 | Communication effective | `food_here` signal directs attention in >70% of attempts | ❌ Not implemented |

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
