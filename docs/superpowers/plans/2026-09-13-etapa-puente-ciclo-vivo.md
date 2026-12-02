# Etapa Puente: Encender el Ciclo `0+1=1-1` (Ciclo Vivo) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dar al `CyclicBabyAgent` un método `run_tick(world_state)` que ejecute el ciclo completo (percibir → activar → decidir → ejecutar → disipar/aprender) contra un mundo mínimo, y un script headless que lo mida contra la línea base V3.

**Architecture:** Dos métodos nuevos en `agents/cyclic_baby_agent.py` — `execute_action(action, world_state)` (construye el `Outcome` a partir del mundo percibido, sin mutar energía) y `run_tick(world_state)` (orquesta el ciclo completo). `dissipate` sigue siendo el único mutador de energía y dispara `learn`. Un script `test_scripts/test_cycle_headless.py` corre 1000 ticks con un mundo mínimo periódico y reporta métricas comparables a V3.

**Tech Stack:** Python 3 (venv `/home/nano/Documentos/dev-env/bin/python`), `unittest` (stdlib), `networkx` (ya usado).

## Global Constraints

- Intérprete obligatorio: `/home/nano/Documentos/dev-env/bin/python`. **Nunca `python3` del sistema** (no existe symlink / daño de entorno).
- Código en inglés; docstrings/comentarios en español.
- Imports stdlib → third-party → internal, grupos con línea en blanco, rutas absolutas desde raíz (`from agents.cyclic_baby_agent import ...`).
- No relative imports. Constants `UPPER_SNAKE_CASE`. Type hints en código nuevo.
- Guard clauses que devuelven `None`/`False`; `ValueError` solo para validación.
- **No modificar** los métodos existentes (`derive_state`, `perceive`, `compute_activation`, `select_action`, `dissipate`) ni `cyclic_engine.py`, `outcome.py`.
- `git add` específico por archivo, nunca `git add .`. Commits Conventional Commits.
- Trabajo en rama `feature/cycle-live` (creada en Task 0). `master` intacto hasta merge.

---

### Task 0: Crear la rama y Setup

**Files:**
- Create: (ninguno)
- Modify: (ninguno)
- Test: (ninguno)

**Interfaces:**
- Consumes: nada.
- Produces: rama `feature/cycle-live` donde vivirán las Task 1-4.

- [ ] **Step 1: Crear la rama**

```bash
cd /home/nano/Documentos/NeuroBabySim && git checkout -b feature/cycle-live
```

Expected: `Switched to a new branch 'feature/cycle-live'`

- [ ] **Step 2: Verificar suite base verde antes de tocar nada**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -5
```

Expected: `OK (skipped=...)` — 22 tests del agente ciclico (posible 1 skip de pygame). Si algo falla, **parar y reportar** antes de continuar (es una precondición).

---

### Task 1: Constante `AVAILABLE_ACTIONS` + `execute_action`

**Files:**
- Modify: `agents/cyclic_baby_agent.py`
- Test: `tests/test_cyclic_baby_agent.py`

**Interfaces:**
- Consumes: `Outcome` (`from cognition.learning.outcome import Outcome`, ya importado), `self.energy`, `self.semantic_graph`, `self.derive_state()`.
- Produces: constante `AVAILABLE_ACTIONS: Tuple[str, ...]` (6 acciones); método `execute_action(self, action: str, world_state=None) -> Outcome`.

- [ ] **Step 1: Escribir los tests que fallan**

Add to `tests/test_cyclic_baby_agent.py`, at the end before `if __name__ == "__main__":`:

```python
class TestExecuteAction(unittest.TestCase):
    """Tests de execute_action (construye el Outcome desde el mundo percibido)."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.energy["hunger"] = 0.8
        self.agent.energy["fatigue"] = 0.5
        self.agent.energy["curiosity"] = 0.6

    def test_eat_outcome_next_state_reflects_hunger_halved(self):
        # hunger 0.8 → simulado 0.4 → bit hambre 0; fatiga 0.5 → bit 1; curiosidad 0.6 → bit 1
        outcome = self.agent.execute_action("eat", [])
        self.assertEqual(outcome.next_state, (0, 1, 1))
        # execute_action NO muta la energía real (dissipate lo hace)
        self.assertEqual(self.agent.energy["hunger"], 0.8)

    def test_sleep_outcome_next_state_reflects_fatigue_reduced(self):
        # fatigue 0.5 → simulado 0.1 → bit fatiga 0; hambre 0.8 → bit 1; curiosidad 0.6 → bit 1
        outcome = self.agent.execute_action("sleep", [])
        self.assertEqual(outcome.next_state, (1, 0, 1))
        self.assertEqual(self.agent.energy["fatigue"], 0.5)

    def test_unknown_action_returns_default_outcome(self):
        energy_before = dict(self.agent.energy)
        outcome = self.agent.execute_action("dance", [])
        self.assertIsInstance(outcome, Outcome)
        self.assertEqual(outcome.reward, 0.0)
        self.assertEqual(energy_before, self.agent.energy)

    def test_move_with_novel_object_has_positive_novelty(self):
        outcome = self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0}]
        )
        self.assertGreater(outcome.novelty, 0.0)
        self.assertEqual(outcome.surprise, outcome.novelty * 0.5)
        self.assertEqual(outcome.prediction_error, outcome.surprise)

    def test_move_with_empty_world_has_zero_novelty(self):
        outcome = self.agent.execute_action("move_up", [])
        self.assertEqual(outcome.novelty, 0.0)
        self.assertEqual(outcome.surprise, 0.0)
        self.assertEqual(outcome.prediction_error, 0.0)

    def test_execute_action_registers_perceived_objects_in_graph(self):
        self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0},
                        {"type": "water", "distance": 10.0}]
        )
        self.assertTrue(self.agent.semantic_graph.has_node("apple"))
        self.assertTrue(self.agent.semantic_graph.has_node("water"))

    def test_seen_object_is_not_novel_twice(self):
        first = self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0}]
        )
        second = self.agent.execute_action(
            "move_up", [{"type": "apple", "distance": 2.0}]
        )
        self.assertGreater(first.novelty, 0.0)
        self.assertEqual(second.novelty, 0.0)
```

- [ ] **Step 2: Ejecutar los tests y verificar que fallan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -15
```

Expected: `AttributeError: 'CyclicBabyAgent' object has no attribute 'execute_action'` (7 failures/errors). Si pasa, parar.

- [ ] **Step 3: Implementar la constante y el método**

Add the constant right below `NEARBY_DISTANCE = 5` (line 11 of the file):

```python
AVAILABLE_ACTIONS = ("eat", "sleep", "move_up", "move_down", "move_left", "move_right")
```

Add the method to the class, right after `select_action` (before `dissipate`):

```python
    def execute_action(self, action: str, world_state=None) -> Outcome:
        """Construye el Outcome de una acción a partir del mundo percibido.

        NO muta self.energy: disipa el efecto sobre una copia local para derivar
        el next_state; la mutación real la aplica dissipate. Las señales
        (novelty/surprise/prediction_error) salen del mundo percibido.
        """
        world_state = world_state or []
        outcome = Outcome()

        # Registrar objetos percibidos en el grafo semántico y medir novedad
        novel_count = 0
        total_count = 0
        for obj in world_state:
            obj_type = obj.get("type")
            if not obj_type:
                continue
            total_count += 1
            if not self.semantic_graph.has_node(obj_type):
                self.semantic_graph.add_node(obj_type)
                novel_count += 1

        # Señales del mundo (solo en acciones de movimiento)
        if action in ("move_up", "move_down", "move_left", "move_right"):
            if total_count > 0:
                outcome.novelty = novel_count / total_count
                outcome.surprise = outcome.novelty * 0.5
                outcome.prediction_error = outcome.surprise

        # next_state: efecto simulado en copia local (sin mutar el agente)
        sim_energy = dict(self.energy)
        if action == "eat":
            sim_energy["hunger"] = min(1.0, max(0.0, sim_energy.get("hunger", 0.0) * 0.5))
        elif action == "sleep":
            sim_energy["fatigue"] = min(1.0, max(0.0, sim_energy.get("fatigue", 0.0) * 0.2))
        threshold = 0.5
        outcome.next_state = (
            1 if sim_energy.get("hunger", 0.0) >= threshold else 0,
            1 if sim_energy.get("fatigue", 0.0) >= threshold else 0,
            1 if sim_energy.get("curiosity", 0.0) >= threshold else 0,
        )

        return outcome
```

Nota: este next_state deriva de `sim_energy` a mano porque `derive_state()` lee `self.energy` directamente (no parametrizable). Código repetido aceptado en beneficio de no tocar `derive_state`.

- [ ] **Step 4: Ejecutar los tests y verificar que pasan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -5
```

Expected: `OK (skipped=...)` — ahora con 29 tests (22 + 7 nuevos).

- [ ] **Step 5: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add agents/cyclic_baby_agent.py tests/test_cyclic_baby_agent.py && git commit -m "feat(agents): execute_action construye el Outcome desde el mundo percibido (ciclo 1-1)"
```

---

### Task 2: `run_tick` — orquestar el ciclo completo

**Files:**
- Modify: `agents/cyclic_baby_agent.py`
- Test: `tests/test_cyclic_baby_agent.py`

**Interfaces:**
- Consumes: `AVAILABLE_ACTIONS` (Task 1), `perceive`, `compute_activation`, `select_action`, `execute_action`, `dissipate` (existentes), `self.episodic_buffer`, `self.q_table`, `self.energy`.
- Produces: `run_tick(self, world_state) -> Optional[Outcome]`.

- [ ] **Step 1: Escribir los tests que fallan**

Add to `tests/test_cyclic_baby_agent.py`, after `TestExecuteAction`:

```python
class TestRunTick(unittest.TestCase):
    """Tests de run_tick (el latido completo del ciclo 0+1=1-1)."""

    def test_tick_with_apple_runs_full_cycle_and_records_episode(self):
        agent = CyclicBabyAgent()
        outcome = agent.run_tick([{"type": "apple", "distance": 2.0}])
        self.assertIsInstance(outcome, Outcome)
        self.assertEqual(len(agent.episodic_buffer), 1)
        self.assertIsNotNone(agent.semantic_graph)
        self.assertTrue(agent.semantic_graph.has_node("apple"))

    def test_tick_none_world_is_noop(self):
        agent = CyclicBabyAgent()
        energy_before = dict(agent.energy)
        buffer_before = len(agent.episodic_buffer)
        result = agent.run_tick(None)
        self.assertIsNone(result)
        self.assertEqual(agent.energy, energy_before)
        self.assertEqual(len(agent.episodic_buffer), buffer_before)

    def test_many_ticks_learn_into_q_table(self):
        agent = CyclicBabyAgent()
        # Mundo periódico: manzana cerca a ratos, resto lejos
        for i in range(200):
            if i % 10 == 0:
                world = [{"type": "apple", "distance": 2.0}]
            else:
                world = [{"type": "apple", "distance": 50.0}]
            agent.run_tick(world)
        # Al menos un estado con al menos una acción se ha aprendido (estructura no vacía)
        self.assertTrue(len(agent.q_table) > 0)
        self.assertGreater(len(agent.episodic_buffer), 0)

    def test_run_tick_returns_the_outcome_of_the_tick(self):
        agent = CyclicBabyAgent()
        outcome = agent.run_tick([{"type": "water", "distance": 3.0}])
        self.assertIsInstance(outcome, Outcome)
```

- [ ] **Step 2: Ejecutar los tests y verificar que fallan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -15
```

Expected: `AttributeError: 'CyclicBabyAgent' object has no attribute 'run_tick'` (4 errors más). Si pasa, parar.

- [ ] **Step 3: Implementar `run_tick`**

Add the method to the class, right after `execute_action` (before `dissipate`):

```python
    def run_tick(self, world_state) -> Optional[Outcome]:
        """EL LATIDO: ejecuta el ciclo completo 0+1=1-1 en un tick.

        percibir → activar → decidir → ejecutar → disipar/aprender.
        Devuelve el Outcome del tick, o None si el mundo es None/no hay acciones.
        """
        if world_state is None:
            return None

        # 1. Percibir: decaimiento de necesidades + curiosidad por comida cercana
        self.perceive(world_state)

        # 2. Activar el Potencial con la Energía
        activation = self.compute_activation(AVAILABLE_ACTIONS)
        if not activation:
            return None

        # 3. Decidir (con caos/libre albedrío basado en curiosidad)
        action = self.select_action(AVAILABLE_ACTIONS)

        # 4. Ejecutar: construir el Outcome desde el mundo percibido
        outcome = self.execute_action(action, world_state)

        # 5. Disipar + aprender: muta energía, Bellman, episodio
        self.dissipate(action, outcome)

        return outcome
```

- [ ] **Step 4: Ejecutar los tests y verificar que pasan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -5
```

Expected: `OK (skipped=...)` — ahora 33 tests (29 + 4 nuevos).

- [ ] **Step 5: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add agents/cyclic_baby_agent.py tests/test_cyclic_baby_agent.py && git commit -m "feat(agents): run_tick orquesta el ciclo completo 0+1=1-1"
```

---

### Task 3: Script headless + experimento vs línea base V3

**Files:**
- Create: `test_scripts/test_cycle_headless.py`
- Test: (script de ejecución, no unittest)

**Interfaces:**
- Consumes: `CyclicBabyAgent`, `AVAILABLE_ACTIONS` (Task 1), `run_tick` (Task 2), doc `docs/historial/linea-base-v3.md`.
- Produces: script ejecutable que imprime métricas finales del agente cíclico tras 1000 ticks.

- [ ] **Step 1: Escribir el script**

Create `test_scripts/test_cycle_headless.py`:

```python
#!/usr/bin/env python
# test_cycle_headless.py
"""Ejecuta CyclicBabyAgent en modo headless: 1000 ticks de ciclo 0+1=1-1.

Compara contra la línea base V3 (docs/historial/linea-base-v3.md): hambre 14.1 ≈ 0.141 en
escala [0,1], energía 87.5 ≈ 0.875, Q-table 65 estados.
"""
import sys
import os
from collections import Counter

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.cyclic_baby_agent import CyclicBabyAgent, AVAILABLE_ACTIONS

MAX_TICKS = 1000
APPLE_VISIBLE_EVERY = 10  # cada 10 ticks la manzana está cerca


def build_world(tick):
    """Mundo mínimo periódico: manzana cerca cada K ticks, lejos el resto."""
    if tick % APPLE_VISIBLE_EVERY == 0:
        return [{"type": "apple", "distance": 2.0}]
    return [{"type": "apple", "distance": 50.0}]


def energy_total(agent):
    return sum(agent.energy.values())


def main():
    agent = CyclicBabyAgent(name="Baby-V4-Cyclic")
    action_counter = Counter()

    print("=" * 70)
    print("NeuroBabySim V4 Cíclico - Verificación Headless (0+1=1-1)")
    print("=" * 70)

    outcomes = []
    for tick in range(MAX_TICKS):
        world = build_world(tick)
        outcome = agent.run_tick(world)
        if outcome is not None:
            outcomes.append(outcome)
        # Acción elegida = último episodio registrado
        if agent.episodic_buffer:
            last = agent.episodic_buffer[-1]
            action_counter[last[1]] += 1

    n_states = len(agent.q_table)
    n_q_entries = sum(len(d) for d in agent.q_table.values())
    avg_newton = 0.0
    if outcomes:
        avg_newton = sum(o.novelty for o in outcomes) / len(outcomes)

    print("\n--- Estado final del agente ---")
    print(f"Hambre:      {agent.energy['hunger']:.3f}  (V3: 0.141 final)")
    print(f"Fatiga:      {agent.energy['fatigue']:.3f}")
    print(f"Curiosidad:  {agent.energy['curiosity']:.3f}")
    print(f"Error:       {agent.energy['error_arousal']:.3f}")
    print(f"Energía tot: {energy_total(agent):.3f}  (V3: 0.875 en {len(agent.energy)} drives)")

    print("\n--- Aprendizaje ---")
    print(f"Estados Q:        {n_states}  (V3: 65 en 6+ acciones)")
    print(f"Entradas Q:       {n_q_entries}")
    print(f"Episodios:        {len(agent.episodic_buffer)}")
    print(f"Novedad media:    {avg_newton:.3f}")

    print("\n--- Acciones (frecuencia) ---")
    for action, count in action_counter.most_common():
        print(f"  {action:12s}: {count:4d}")

    print("\n--- Objetos conocidos (grafo semántico) ---")
    print(f"  {list(agent.semantic_graph.nodes)}")

    print("\n⚠️  Comparativa: V4 usa 'eat/sleep/move_*' (autoaprendizaje); V3 usa "
          "'eat/rest/navigate_to_food' (heurística Q-learning). La comparación es "
          "orientativa: miden la misma hambre/energía en escala [0,1].")

    return {
        "max_ticks": MAX_TICKS,
        "energy": dict(agent.energy),
        "energy_total": energy_total(agent),
        "q_states": n_states,
        "q_entries": n_q_entries,
        "episodes": len(agent.episodic_buffer),
        "actions": dict(action_counter),
        "known_objects": list(agent.semantic_graph.nodes),
        "avg_novelty": avg_newton,
    }


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Ejecutar el script**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python test_scripts/test_cycle_headless.py
```

Expected: termina sin errores en ~1000 ticks con el reporte de métricas. El agente sobrevive todos los ticks (no hay muerte en el agente cíclico aislado); la Q-table no debe quedar vacía (`q_states > 0`).

- [ ] **Step 3: Verificar consistencia (correr una vez más solo el script)**

Aunque el tick sea determinista con el mismo estado inicial, la Q-table debe crecer en ambas ejecuciones (el aprendizaje ocurre). Simplemente confirma que las dos corridas producen reportes similares en orden de magnitud (sin crash).

- [ ] **Step 4: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add test_scripts/test_cycle_headless.py && git commit -m "feat(test_scripts): headless del ciclo vivo comparado con linea base V3"
```

---

### Task 4: Suite completa + verificación final

**Files:**
- Modify: `.context/ROADMAP.md` (solo si procede según convención del repo)
- Modify: `.context/STATE.md` (reflejar etapa puente completada)
- Test: suite completa

**Interfaces:**
- Consumes: Tasks 1-3.
- Produces: estado verde verificado de toda la suite; docs actualizados.

- [ ] **Step 1: Correr la suite completa del repo**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_*.py" 2>&1 | tail -5
```

Expected: `OK (skipped=7)` (o `OK (skipped=N)` con el N de la línea base — 254+ tests previos; nota: existe un flake conocido e intermitente en un test de simulación, no relacionado con esta rama; si aparece, re-ejecutar antes de reportar).

- [ ] **Step 2: Correr también solo los tests del agente cíclico**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -3
```

Expected: `OK` con 33 tests.

- [ ] **Step 3: Actualizar docs si aplica**

Revisa `.context/ROADMAP.md` y `.context/STATE.md`. Si el repo mantiene la práctica de registrar cada tarea como cerrada en ROADMAP, añade una línea bajo Etapa 1 (o la sección correspondiente) anotando la "Etapa Puente (ciclo vivo) — run_tick implementado, headless vs V3". Mantén el estilo existente. Si ROADMAP ya tiene un lugar natural, úsalo; no inventes secciones nuevas.

- [ ] **Step 4: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add .context/ROADMAP.md .context/STATE.md && git commit -m "docs: registrar etapa puente (ciclo vivo) completada"
```

Solo añade los archivos que realmente cambiaste en el Step 3 (si no hubo cambios, omite este commit).

- [ ] **Step 5: Preparar merge (solo si el usuario lo pide explícitamente)**

Resumen entregable del orquestador: tests añadidos → Task1 (7), Task2 (4); suite completa verde; script headless funcional. NO hacer merge ni push sin instrucción explícita del usuario.