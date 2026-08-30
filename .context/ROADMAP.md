# ROADMAP.md — NeuroBabySim

## Progreso General

| Fase | Estado | Descripción |
| :--- | :--- | :--- |
| Fase 1–3 | ✅ Completada | Arquitectura base multi-agente (core/world/agents/cognition/ui). |
| Fase 4 | ✅ Completada | Sistema cognitivo completo: memoria, percepción, aprendizaje, metacog, ToM, social, lenguaje, motor. |
| Fase 5 | 🚧 En curso | Cerebro Cíclico V4: integración de sistema reactivo + deliberativo. |

---

## Fase 5 — Cerebro Cíclico V4 (en curso)

**Hipótesis central:** `0 + 1 = 1 - 1` — la integración de un sistema reactivo (`0`) y un sistema deliberativo (`1`) construye un self (`1`) que se diferencia del mundo (`1 - 1`).

Referencia de plan: `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md`

### Módulos
- [x] **Scaffolding inicial** — `agents/cyclic_baby_agent.py`, `cognition/motor/__init__.py`, tests base, `run_tests.sh`, `pytest.ini` (commit `d3a98c4`).
- [ ] **Motor Cíclico** — unidad que alterna/integra modos reactivo (`0`) y deliberativo (`1`). Reemplaza `result = agent.choose_action(perception)` en `main_v3.py`.
- [ ] **BrainState V4** — migración del estado del cerebro de `agents/baby_agent_v3.py` (clase `BabyAgentV3`).
- [ ] **Metaprogramación** — ver `doc/Sprint_agosto/NeuroBaby_V4_con_Metaprogramación.md`.
- [ ] **Análisis comparativo V3 vs V4** — medir el impacto del motor cíclico usando la línea base V3 (`doc/linea_base_v3.md`).

### Dependencias
- Línea base V3 registrada (referencia de comparación). ✅
- Scaffolding V4 creado. ✅

---

## Fase 4 — Sistema Cognitivo Completo (completada)

### Módulos
- Memoria episódica, semántica y de trabajo.
- Percepción: Visión (FOV), Interocepción (hambre, energía, fatiga).
- Aprendizaje: Q-learning tabular (ε-greedy, experiencia), Curiosidad.
- Social: SocialSensor, ImitationLearner, EmotionalEngine, DevelopmentalStages, CommunicationSystem.
- Metacognición: Confidence, ErrorMonitor, StrategySelector, SelfModel.
- Teoría de la Mente: Belief/Desire, KnowledgeTracker, FalseBelief.
- Lenguaje: Vocabulary, Grammar, WordLearning, Production (Gemini).
- Motor: Pathfinding.

---

## Fase 3 — Robustez y Refactorización (completada)

### Módulos
- Logging estructurado en `agents/baby_agent_v3.py` y `main_v3.py` (INFO/ERROR/WARNING con timestamps).
- Experimento de referencia V3 (`test_scripts/run_baseline_v3.py`).
- Análisis de resultados (`test_scripts/analyze_baseline.py` → `logs/experiments/baseline_summary.csv`).
- Documento `doc/linea_base_v3.md`.
- Preparación de puntos de entrada V4 (`main_v3.py`, `agents/baby_agent_v3.py`).

## Fase 1–2 — Base (completada)

### Módulos
- Tests para el módulo DataManager, HeadlessSimulator e integración de persistencia.
- Automatización de tests.
- Arquitectura multi-agente básica.
