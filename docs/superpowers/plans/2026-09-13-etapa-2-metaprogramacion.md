# Etapa 2: Metaprogramación (mecanismo del ciclo) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dar al `CyclicBabyAgent` la capacidad de **componer, ejecutar, evaluar y conservar secuencias de primitivas** (`plan_table`): el agente genera planes candidatos con un `ActionComposer`, el ciclo por paso (`run_tick`) decide cada tick entre el paso del plan y la decisión libre, y al cerrarse la secuencia el resultado se consolida (o se abandona) en el `0` de secuencias.

**Architecture:** Tres piezas sobre la base intacta de la Etapa Puente: (1) `cognition/action_composer.py` — generador puro de secuencias aleatorias (2–5 pasos sobre `AVAILABLE_ACTIONS`, sin estado); (2) `plan_table` + estado de plan en `CyclicBabyAgent` — `defaultdict[estado][secuencia] -> recompensa media`, más `active_plan`/`active_plan_index`/`plan_reward_accum`/`plan_episode_rewards`/`plan_start_state`/`composer`; (3) puente en `run_tick` y `_close_plan` — competencia por activación entre paso del plan y decisión libre, consolidación por promedio móvil y abandono por recompensa acumulada negativa. `cyclic_engine.py`, `execute_action`, `perceive`, `compute_activation`, `select_action` NO se tocan.

**Tech Stack:** Python 3 (venv `/home/nano/Documentos/dev-env/bin/python`), `unittest` (stdlib), `networkx` (ya usado), `random` y `collections.defaultdict` (stdlib).

## Global Constraints

- Intérprete obligatorio: `/home/nano/Documentos/dev-env/bin/python`. **Nunca `python3` del sistema** (no existe symlink / daño de entorno).
- Código en inglés; docstrings/comentarios en español.
- Imports stdlib → third-party → internal, grupos con línea en blanco, rutas absolutas desde raíz (`from agents.cyclic_baby_agent import ...`).
- No relative imports. Constants `UPPER_SNAKE_CASE`. Type hints en código nuevo.
- Guard clauses que devuelven `None`/`False`; `ValueError` solo para validación.
- **No modificar** `cyclic_engine.py`, `outcome.py`, `execute_action`, `perceive`, `compute_activation`, `select_action`.
- `git add` específico por archivo, nunca `git add .`. Commits Conventional Commits.
- Trabajo en rama `feature/metaprogramming` (ya creada; la spec está commitada en `5d62c65`). `master` intacto hasta merge.

---

### Task 0: Verificar suite base verde (precondición)

**Files:**
- Create: (ninguno)
- Modify: (ninguno)
- Test: suite completa

**Interfaces:**
- Consumes: base actual en `master` (`df59208`) + spec de Etapa 2 (`5d62c65`).
- Produces: confirmación de que la base está verde antes de tocar nada.

- [ ] **Step 1: Verificar rama y suite base**

```bash
cd /home/nano/Documentos/NeuroBabySim && git branch --show-current && git log --oneline -3
```

Expected: rama `feature/metaprogramming`, HEAD en `5d62c65` (spec Etapa 2), base `df59208` detrás.

- [ ] **Step 2: Correr suite completa**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_*.py" 2>&1 | tail -5
```

Expected: `OK (skipped=7)` — 265 tests base. Si algo falla, **parar y reportar** (precondición). Nota: existe un flake conocido e intermitente en un test de simulación preexistente (no relacionado con esta rama); si aparece, re-ejecutar antes de reportar.

---

### Task 1: `ActionComposer` — generador puro de secuencias

**Files:**
- Create: `cognition/action_composer.py`
- Test: `tests/test_action_composer.py`

**Interfaces:**
- Consumes: nada del agente/mundo/motor (solo `random`, `typing`). El alfabeto se **inyecta** en el constructor (evita import circular con `agents.cyclic_baby_agent`).
- Produces:
  - `ActionComposer(alphabet: Tuple[str, ...], min_len: int = 2, max_len: int = 5)` — valida en `__init__`: `ValueError` si `min_len < 1`, `max_len < min_len`, o `alphabet` vacío.
  - `compose() -> Tuple[str, ...]` — secuencia de longitud uniforme en `[min_len, max_len]`, pasos muestreados de `alphabet`.
  - `compose_n(n: int) -> List[Tuple[str, ...]]` — lista de `n` candidatas; `ValueError` si `n < 1`.

- [ ] **Step 1: Escribir los tests que fallan**

Create `tests/test_action_composer.py`:

```python
# tests/test_action_composer.py
"""Pruebas del compositor de secuencias (ActionComposer)."""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.cyclic_baby_agent import AVAILABLE_ACTIONS
from cognition.action_composer import ActionComposer


class TestActionComposer(unittest.TestCase):
    """Tests de compose() y compose_n() del generador puro de secuencias."""

    def setUp(self):
        self.composer = ActionComposer(alphabet=AVAILABLE_ACTIONS)

    def test_compose_length_within_range(self):
        for _ in range(200):
            seq = self.composer.compose()
            self.assertGreaterEqual(len(seq), 2)
            self.assertLessEqual(len(seq), 5)

    def test_compose_steps_in_alphabet(self):
        seq = self.composer.compose()
        for step in seq:
            self.assertIn(step, AVAILABLE_ACTIONS)

    def test_compose_reaches_both_ends(self):
        # Con suficientes muestras, aparecen longitudes 2 y 5
        lengths = {len(self.composer.compose()) for _ in range(500)}
        self.assertIn(2, lengths)
        self.assertIn(5, lengths)

    def test_compose_n_returns_n_valid(self):
        seqs = self.composer.compose_n(7)
        self.assertEqual(len(seqs), 7)
        for seq in seqs:
            self.assertGreaterEqual(len(seq), 2)
            self.assertLessEqual(len(seq), 5)
            for step in seq:
                self.assertIn(step, AVAILABLE_ACTIONS)

    def test_compose_n_zero_raises(self):
        with self.assertRaises(ValueError):
            self.composer.compose_n(0)

    def test_compose_n_negative_raises(self):
        with self.assertRaises(ValueError):
            self.composer.compose_n(-1)

    def test_constructor_min_len_below_one_raises(self):
        with self.assertRaises(ValueError):
            ActionComposer(alphabet=AVAILABLE_ACTIONS, min_len=0)

    def test_constructor_max_len_below_min_raises(self):
        with self.assertRaises(ValueError):
            ActionComposer(alphabet=AVAILABLE_ACTIONS, min_len=4, max_len=2)

    def test_constructor_empty_alphabet_raises(self):
        with self.assertRaises(ValueError):
            ActionComposer(alphabet=())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Ejecutar los tests y verificar que fallan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_action_composer.py" 2>&1 | tail -15
```

Expected: `ModuleNotFoundError: No module named 'cognition.action_composer'`. Si pasa, parar.

- [ ] **Step 3: Implementar `ActionComposer`**

Create `cognition/action_composer.py`:

```python
# cognition/action_composer.py
"""Compositor de secuencias de primitivas (Etapa 2 - metaprogramación).

Genera secuencias candidatas encadenando el alfabeto de acciones del agente.
Es un generador puro: sin estado, sin dependencias del agente/mundo/motor.
"""

from typing import List, Tuple

import random

DEFAULT_MIN_LEN = 2
DEFAULT_MAX_LEN = 5


class ActionComposer:
    """Genera secuencias aleatorias de primitivas.

    El alfabeto se inyecta en el constructor (el agente pasa AVAILABLE_ACTIONS)
    para evitar dependencias circulares con agents.cyclic_baby_agent.

    Attributes:
        alphabet: Lista de acciones permitidas (pasos de las secuencias).
        min_len: Longitud mínima de una secuencia (>= 1).
        max_len: Longitud máxima de una secuencia (>= min_len).
    """

    def __init__(
        self,
        alphabet: Tuple[str, ...],
        min_len: int = DEFAULT_MIN_LEN,
        max_len: int = DEFAULT_MAX_LEN,
    ):
        if not alphabet:
            raise ValueError("El alfabeto de primitivas no puede estar vacío")
        if min_len < 1:
            raise ValueError("min_len debe ser >= 1")
        if max_len < min_len:
            raise ValueError("max_len debe ser >= min_len")
        self.alphabet = list(alphabet)
        self.min_len = min_len
        self.max_len = max_len

    def compose(self) -> Tuple[str, ...]:
        """Genera una secuencia aleatoria de longitud uniforme en [min_len, max_len].

        Returns:
            Tupla de pasos, cada uno muestreado uniformemente del alfabeto.
        """
        length = random.randint(self.min_len, self.max_len)
        return tuple(random.choice(self.alphabet) for _ in range(length))

    def compose_n(self, n: int) -> List[Tuple[str, ...]]:
        """Genera n secuencias candidatas.

        Args:
            n: Número de secuencias a generar.

        Returns:
            Lista de n tuplas (secuencias aleatorias válidas).

        Raises:
            ValueError: Si n < 1.
        """
        if n < 1:
            raise ValueError("n debe ser >= 1")
        return [self.compose() for _ in range(n)]
```

- [ ] **Step 4: Ejecutar los tests y verificar que pasan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_action_composer.py" 2>&1 | tail -5
```

Expected: `OK` — 10 tests nuevos.

- [ ] **Step 5: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add cognition/action_composer.py tests/test_action_composer.py && git commit -m "feat(cognition): ActionComposer genera secuencias candidatas (metaprogramacion)"
```

---

### Task 2: `plan_table` + estado de plan + activación de planes en el agente

**Files:**
- Modify: `agents/cyclic_baby_agent.py` (imports, constantes, `__init__`, métodos nuevos de plan)
- Test: `tests/test_metaprogramming.py` (nuevo — clase parte A de activación)

**Interfaces:**
- Consumes: `ActionComposer` (Task 1), `AVAILABLE_ACTIONS`, `self.current_state`, `self.energy`.
- Produces (los usa Task 3):
  - Constantes: `COMPOSE_THRESHOLD = 0.6`, `PLAN_ALPHA = 0.2`, `MAX_PLAN_REWARDS = 20`, `PLAN_ABANDON_THRESHOLD = -0.5`, `COMPOSE_N_CANDIDATES = 5`.
  - Estado en `__init__`: `plan_table` (`defaultdict[estado][secuencia] -> float`), `active_plan: Optional[Tuple[str, ...]]`, `active_plan_index: int`, `plan_reward_accum: float`, `plan_episode_rewards: List[float]`, `plan_start_state: Optional[Tuple]`, `composer: ActionComposer`.
  - `compose_plan(curiosity: float) -> Optional[Tuple[str, ...]]`
  - `best_plan_for_state(state) -> Optional[Tuple[str, ...]]`
  - `_activate_plan(plan: Tuple[str, ...]) -> None`
  - `_next_plan_step() -> Optional[str]`
  - `_ensure_plan_for_state() -> None`
  - `select_current_plan() -> Optional[Tuple[str, ...]]` — getter para tests/headless.

- [ ] **Step 1: Escribir los tests que fallan**

Create `tests/test_metaprogramming.py` (parte A):

```python
# tests/test_metaprogramming.py
"""Pruebas de la Etapa 2 - Metaprogramación (plan_table, activación de planes)."""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.cyclic_baby_agent import (
    AVAILABLE_ACTIONS,
    COMPOSE_THRESHOLD,
    PLAN_ABANDON_THRESHOLD,
    PLAN_ALPHA,
    CyclicBabyAgent,
)


class TestPlanInitialState(unittest.TestCase):
    """Estado inicial de la metaprogramación en el agente."""

    def test_plan_state_defaults(self):
        agent = CyclicBabyAgent()
        self.assertEqual(agent.plan_table, {})
        self.assertIsNone(agent.active_plan)
        self.assertEqual(agent.active_plan_index, 0)
        self.assertEqual(agent.plan_reward_accum, 0.0)
        self.assertEqual(agent.plan_episode_rewards, [])
        self.assertIsNone(agent.plan_start_state)
        self.assertIsNotNone(agent.composer)

    def test_plan_table_is_state_nested_dict(self):
        agent = CyclicBabyAgent()
        # Acceso crea el nivel de estado sin lanzar
        _ = agent.plan_table[(0, 0, 1)]
        self.assertIn((0, 0, 1), agent.plan_table)


class TestBestPlanForState(unittest.TestCase):
    """Búsqueda del mejor plan conocido para un estado."""

    def setUp(self):
        self.agent = CyclicBabyAgent()

    def test_none_when_no_plans(self):
        self.assertIsNone(self.agent.best_plan_for_state((1, 0, 1)))

    def test_none_when_state_has_no_plans(self):
        # Estado presente en plan_table pero sin secuencias
        _ = self.agent.plan_table[(0, 0, 0)]
        self.assertIsNone(self.agent.best_plan_for_state((0, 0, 0)))

    def test_returns_highest_reward_plan(self):
        self.agent.plan_table[(1, 0, 1)][("eat", "sleep")] = -0.1
        self.agent.plan_table[(1, 0, 1)][("move_up", "eat")] = 0.5
        best = self.agent.best_plan_for_state((1, 0, 1))
        self.assertEqual(best, ("move_up", "eat"))

    def test_none_state_guard(self):
        self.assertIsNone(self.agent.best_plan_for_state(None))


class TestComposePlan(unittest.TestCase):
    """Composición de planes según la energía de curiosidad."""

    def setUp(self):
        self.agent = CyclicBabyAgent()

    def test_no_compose_below_threshold(self):
        self.assertIsNone(self.agent.compose_plan(COMPOSE_THRESHOLD - 0.01))

    def test_compose_at_threshold(self):
        plan = self.agent.compose_plan(COMPOSE_THRESHOLD)
        self.assertIsNotNone(plan)
        self.assertGreaterEqual(len(plan), 2)
        self.assertLessEqual(len(plan), 5)
        for step in plan:
            self.assertIn(step, AVAILABLE_ACTIONS)

    def test_compose_above_threshold(self):
        plan = self.agent.compose_plan(COMPOSE_THRESHOLD + 0.2)
        self.assertIsNotNone(plan)
        for step in plan:
            self.assertIn(step, AVAILABLE_ACTIONS)


class TestActivatePlan(unittest.TestCase):
    """Activación de un plan y avance de su índice."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.current_state = (0, 0, 1)

    def test_activate_sets_index_and_start_state(self):
        self.agent._activate_plan(("eat", "sleep", "move_up"))
        self.assertEqual(self.agent.active_plan, ("eat", "sleep", "move_up"))
        self.assertEqual(self.agent.active_plan_index, 0)
        self.assertEqual(self.agent.plan_reward_accum, 0.0)
        self.assertEqual(self.agent.plan_start_state, (0, 0, 1))

    def test_next_plan_step_iterates(self):
        self.agent._activate_plan(("eat", "sleep"))
        self.assertEqual(self.agent._next_plan_step(), "eat")
        self.agent.active_plan_index = 1
        self.assertEqual(self.agent._next_plan_step(), "sleep")

    def test_next_plan_step_none_when_exhausted(self):
        self.agent._activate_plan(("eat", "sleep"))
        self.agent.active_plan_index = 2
        self.assertIsNone(self.agent._next_plan_step())

    def test_next_plan_step_none_without_plan(self):
        self.assertIsNone(self.agent._next_plan_step())


class TestEnsurePlanForState(unittest.TestCase):
    """Reactivación de planes conocidos vs. composición nueva."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.current_state = (0, 0, 1)

    def test_reactivates_known_plan_without_composing(self):
        self.agent.plan_table[(0, 0, 1)][("eat", "sleep")] = 0.3
        self.agent.energy["curiosity"] = 0.1  # por debajo del umbral: no compondría
        self.agent._ensure_plan_for_state()
        self.assertEqual(self.agent.active_plan, ("eat", "sleep"))
        self.assertEqual(self.agent.active_plan_index, 0)

    def test_composes_when_no_plan_and_high_curiosity(self):
        self.agent.energy["curiosity"] = 0.9
        self.agent._ensure_plan_for_state()
        self.assertIsNotNone(self.agent.active_plan)
        self.assertGreaterEqual(len(self.agent.active_plan), 2)
        self.assertLessEqual(len(self.agent.active_plan), 5)

    def test_stays_without_plan_when_no_plan_and_low_curiosity(self):
        self.agent.energy["curiosity"] = 0.1
        self.agent._ensure_plan_for_state()
        self.assertIsNone(self.agent.active_plan)

    def test_keeps_active_plan_untouched(self):
        self.agent.current_state = (0, 0, 1)
        plan = ("sleep", "move_left")
        self.agent._activate_plan(plan)
        self.agent.active_plan_index = 1
        # Con plan activo, _ensure_plan_for_state no debe reemplazarlo
        self.agent._ensure_plan_for_state()
        self.assertEqual(self.agent.active_plan, plan)
        self.assertEqual(self.agent.active_plan_index, 1)

    def test_no_active_plan_when_state_none(self):
        self.agent.current_state = None
        self.agent.energy["curiosity"] = 0.9
        self.agent._ensure_plan_for_state()
        self.assertIsNone(self.agent.active_plan)


class TestSelectCurrentPlan(unittest.TestCase):
    """Getter de uso público (headless, debug)."""

    def test_selector_returns_active_plan(self):
        agent = CyclicBabyAgent()
        agent._activate_plan(("eat", "sleep"))
        self.assertEqual(agent.select_current_plan(), ("eat", "sleep"))

    def test_selector_returns_none_without_plan(self):
        agent = CyclicBabyAgent()
        self.assertIsNone(agent.select_current_plan())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Ejecutar los tests y verificar que fallan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_metaprogramming.py" 2>&1 | tail -15
```

Expected: errores de import (constantes y métodos no existen todavía): `ImportError: cannot import name 'COMPOSE_THRESHOLD'` y/o `AttributeError`. Si pasa, parar.

- [ ] **Step 3: Implementar constantes, estado y métodos de plan**

Modify `agents/cyclic_baby_agent.py`:

3a. Imports (líneas 1–6 actuales). Reemplazar el bloque de imports third-party/internal:

```python
import random
from collections import defaultdict
from typing import List, Optional, Tuple
import networkx as nx

from cognition.action_composer import ActionComposer
from cognition.learning.cyclic_engine import CyclicEngine
from cognition.learning.outcome import Outcome
```

3b. Constantes — añadir tras `AVAILABLE_ACTIONS` (línea 12):

```python
# --- METAPROGRAMACIÓN: umbrales del ciclo de secuencias ---
COMPOSE_THRESHOLD = 0.6      # Curiosidad mínima para componer un plan
PLAN_ALPHA = 0.2             # Factor de promedio móvil para recompensa de plan
MAX_PLAN_REWARDS = 20        # Ventana de recompensas de planes cerrados
PLAN_ABANDON_THRESHOLD = -0.5  # Recompensa acumulada para abandonar el plan (tras >=2 pasos)
COMPOSE_N_CANDIDATES = 5     # Candidatas generadas por composición
```

3c. `__init__` — añadir el bloque de metaprogramación al final del `__init__`, tras `self.cyclic_engine = CyclicEngine(self)` (línea 54):

```python
        # ==========================================
        # METAPROGRAMACIÓN: el potencial de secuencias (0' de planes)
        # plan_table guarda qué secuencias funcionan bien por estado.
        # ==========================================
        self.plan_table = defaultdict(lambda: defaultdict(float))  # estado -> secuencia -> recompensa media
        self.active_plan: Optional[Tuple[str, ...]] = None          # Plan en curso (tupla de acciones)
        self.active_plan_index: int = 0                             # Siguiente paso del plan
        self.plan_reward_accum: float = 0.0                         # Recompensa acumulada del plan actual
        self.plan_episode_rewards: List[float] = []                 # Ventana de recompensas de planes cerrados
        self.plan_start_state: Optional[Tuple] = None               # Estado en que se activó el plan
        self.composer = ActionComposer(alphabet=AVAILABLE_ACTIONS)  # Generador de candidatas
```

3d. Métodos nuevos — añadir al final de la clase (tras `dissipate`, línea 242):

```python
    def compose_plan(self, curiosity: float) -> Optional[Tuple[str, ...]]:
        """Componer un plan nuevo si la curiosidad lo permite.

        Args:
            curiosity: Valor actual de la energía de curiosidad.

        Returns:
            Una secuencia aleatoria de `ActionComposer`, o None si la
            curiosidad está por debajo de COMPOSE_THRESHOLD.
        """
        if curiosity < COMPOSE_THRESHOLD:
            return None
        candidates = self.composer.compose_n(COMPOSE_N_CANDIDATES)
        return random.choice(candidates)

    def best_plan_for_state(self, state) -> Optional[Tuple[str, ...]]:
        """Busca la secuencia con mayor recompensa media para un estado.

        Args:
            state: Estado binarizado (tupla de 3 bits).

        Returns:
            La secuencia de plan_table[state] con mayor valor, o None si no hay.
        """
        if state is None:
            return None
        plans = self.plan_table.get(state)
        if not plans:
            return None
        return max(plans, key=plans.get)

    def _activate_plan(self, plan: Tuple[str, ...]) -> None:
        """Pone el plan como activo y resetea su índice y acumulador.

        Guarda el estado actual como plan_start_state (bajo el que se
        consolidará la evaluación al cerrar el plan).
        """
        self.active_plan = plan
        self.active_plan_index = 0
        self.plan_reward_accum = 0.0
        self.plan_start_state = self.current_state

    def _next_plan_step(self) -> Optional[str]:
        """Devuelve el siguiente paso pendiente del plan activo.

        Returns:
            La acción a ejecutar, o None si no hay plan o está agotado.
        """
        if self.active_plan is None:
            return None
        if self.active_plan_index >= len(self.active_plan):
            return None
        return self.active_plan[self.active_plan_index]

    def _ensure_plan_for_state(self) -> None:
        """Garantiza un plan activo para el estado actual si corresponde.

        Si ya hay plan activo no hace nada. Si el estado tiene un plan
        conocido y bueno, lo reactiva; si no, compone uno nuevo cuando la
        curiosidad lo permite. Con estado None no hace nada.
        """
        if self.active_plan is not None:
            return
        if self.current_state is None:
            return
        plan = self.best_plan_for_state(self.current_state)
        if plan is None:
            plan = self.compose_plan(self.energy.get("curiosity", 0.0))
        if plan is not None:
            self._activate_plan(plan)

    def select_current_plan(self) -> Optional[Tuple[str, ...]]:
        """Getter del plan activo (para tests, headless y debug)."""
        return self.active_plan
```

- [ ] **Step 4: Ejecutar los tests y verificar que pasan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_metaprogramming.py" 2>&1 | tail -5
```

Expected: `OK` — 20 tests (6+4+3+4+6+2). Cero errores.

- [ ] **Step 5: Regresión del agente cíclico**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -3
```

Expected: `OK (skipped=...)` — 33 tests, sin cambios (aún no se ha tocado `run_tick`/`dissipate`).

- [ ] **Step 6: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add agents/cyclic_baby_agent.py tests/test_metaprogramming.py && git commit -m "feat(agents): plan_table y activacion de planes (metaprogramacion, ciclo 0+)"
```

---

### Task 3: Evaluación (`_close_plan`), avance (`_plan_advance`) e integración en `run_tick`

**Files:**
- Modify: `agents/cyclic_baby_agent.py` (`dissipate` retorna `float`; `run_tick` integra la competencia; métodos `_decide_with_plan`, `_plan_advance`, `_close_plan`).
- Test: `tests/test_metaprogramming.py` (parte B — evaluación y ciclo integrado).

**Interfaces:**
- Consumes: Task 2 (constantes, estado, `compose_plan`, `best_plan_for_state`, `_activate_plan`, `_next_plan_step`, `_ensure_plan_for_state`), `execute_action`, `dissipate`, `compute_activation`, `select_action` (existentes, no modificados).
- Produces:
  - `dissipate(action: str, outcome: Optional[Outcome]) -> float` (antes `None`) — devuelve la recompensa interna calculada.
  - `run_tick(world_state) -> Optional[Outcome]` — misma firma; integra el plan guía.
  - `_decide_with_plan() -> Tuple[str, bool]` — (acción, `from_plan`: si la acción salió del paso del plan).
  - `_plan_advance(reward: float) -> None` — acumula y avanza; cierra el plan al terminarse o abandonarse.
  - `_close_plan() -> None` — evalúa la secuencia en `plan_table` o la descarta; limpia el estado.

- [ ] **Step 1: Escribir los tests que fallan**

Append to `tests/test_metaprogramming.py` (parte B) before `if __name__ == "__main__":` — reemplaza el bloque final `if __name__ == "__main__":` por estas clases + el bloque:

```python
class TestDissipateReturnsReward(unittest.TestCase):
    """dissipate ahora devuelve la recompensa (la usa el plan)."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.energy["hunger"] = 0.5
        self.agent.energy["fatigue"] = 0.3
        self.agent.current_state = (0, 0, 1)

    def test_dissipate_returns_float_reward(self):
        from cognition.learning.outcome import Outcome

        reward = self.agent.dissipate("eat", Outcome(novelty=0.0))
        self.assertIsInstance(reward, float)

    def test_dissipate_none_args_returns_zero(self):
        self.assertEqual(self.agent.dissipate(None, None), 0.0)
        self.assertEqual(self.agent.dissipate("eat", None), 0.0)
        self.assertEqual(self.agent.dissipate(None, object()), 0.0)


class TestClosePlan(unittest.TestCase):
    """Evaluación de la secuencia: consolidación o abandono."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.current_state = (1, 0, 1)
        self.agent._activate_plan(("eat", "sleep"))
        self.agent.plan_seen_rewards = []  # interna; ver nota

    def test_close_plan_consolidates_first_time(self):
        # Primer cierre de la secuencia: se asigna la media directamente
        self.agent.plan_reward_accum = -0.4
        self.agent.active_plan_index = 2
        self.agent._close_plan()
        expected = -0.4 / 2  # media de 2 pasos
        self.assertAlmostEqual(
            self.agent.plan_table[(1, 0, 1)][("eat", "sleep")], expected, places=5
        )
        self.assertIsNone(self.agent.active_plan)
        self.assertEqual(self.agent.active_plan_index, 0)
        self.assertEqual(self.agent.plan_reward_accum, 0.0)
        self.assertIsNone(self.agent.plan_start_state)

    def test_close_plan_moving_average_on_repeat(self):
        # Segunda vez: promedio móvil con PLAN_ALPHA
        self.agent.plan_table[(1, 0, 1)][("eat", "sleep")] = 0.5
        self.agent.plan_reward_accum = -0.4
        self.agent.active_plan_index = 2
        self.agent._close_plan()
        media = -0.4 / 2
        expected = 0.5 + PLAN_ALPHA * (media - 0.5)
        self.assertAlmostEqual(
            self.agent.plan_table[(1, 0, 1)][("eat", "sleep")], expected, places=5
        )

    def test_close_plan_records_episode_reward(self):
        self.agent.plan_reward_accum = -0.4
        self.agent.active_plan_index = 2
        self.agent._close_plan()
        self.assertEqual(len(self.agent.plan_episode_rewards), 1)
        self.assertAlmostEqual(self.agent.plan_episode_rewards[0], -0.2, places=5)

    def test_close_plan_no_plan_is_noop(self):
        self.agent.active_plan = None
        self.agent._close_plan()  # no debe lanzar
        self.assertIsNone(self.agent.active_plan)


class TestPlanAdvance(unittest.TestCase):
    """Avance del plan tras ejecutar un paso."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.current_state = (0, 0, 1)
        self.agent._activate_plan(("eat", "sleep", "move_up"))

    def test_advance_accumulates_and_increments(self):
        self.agent._plan_advance(-0.2)
        self.assertEqual(self.agent.active_plan, ("eat", "sleep", "move_up"))
        self.assertEqual(self.agent.active_plan_index, 1)
        self.assertAlmostEqual(self.agent.plan_reward_accum, -0.2, places=5)

    def test_advance_closes_on_last_step(self):
        self.agent._plan_advance(-0.2)   # index 1
        self.agent._plan_advance(-0.2)   # index 2
        self.agent._plan_advance(-0.2)   # index 3 == len: cierra
        self.assertIsNone(self.agent.active_plan)

    def test_advance_abandons_after_two_bad_steps(self):
        # Acumulando por debajo del umbral con >= 2 pasos ejecutados
        self.agent._plan_advance(PLAN_ABANDON_THRESHOLD / 2)  # -0.25, index 1
        self.agent._plan_advance(PLAN_ABANDON_THRESHOLD / 2)  # index 2, acum -0.5
        self.assertIsNone(self.agent.active_plan)
        # No debe quedar consolidado
        self.assertEqual(self.agent.plan_table[self.agent.plan_start_state], {})
        self.assertIsNone(self.agent.plan_start_state)

    def test_advance_without_plan_is_noop(self):
        self.agent.active_plan = None
        self.agent._plan_advance(-0.2)  # no debe lanzar
        self.assertEqual(self.agent.plan_reward_accum, 0.0)


class TestRunTickWithPlans(unittest.TestCase):
    """Ciclo integrado: el plan guía compite con la decisión libre."""

    def setUp(self):
        self.agent = CyclicBabyAgent()
        self.agent.energy["hunger"] = 0.2
        self.agent.energy["fatigue"] = 0.2
        self.agent.energy["curiosity"] = 0.1  # por debajo del umbral: sin composición espontánea
        self.agent.plan_table[(0, 0, 0)][("eat", "sleep")] = 0.4
        self.agent.plan_table[(0, 0, 0)][("sleep", "move_up")] = 0.1

    def test_tick_uses_known_plan_step(self):
        # Estado estable (0,0,0): curiosidad baja, hambre/fatiga < 0.5
        outcome = self.agent.run_tick([{"type": "water", "distance": 50.0}])
        self.assertIsNotNone(outcome)
        # Con plan activado, el siguiente paso es el primer paso del mejor plan
        self.assertEqual(self.agent.active_plan, ("eat", "sleep"))
        self.assertEqual(self.agent.active_plan_index, 1)
        self.assertEqual(len(self.agent.episodic_buffer), 1)

    def test_tick_completes_plan_and_consolidates(self):
        # Dos ticks con el mismo mundo: pasos eat (index->1) y sleep (index->2 == len)
        self.agent.run_tick([{"type": "water", "distance": 50.0}])
        self.agent.run_tick([{"type": "water", "distance": 50.0}])
        self.assertIsNone(self.agent.active_plan)
        # Consolidado bajo el estado de activación con promedio móvil:
        # valor previo 0.4 -> 0.4 + PLAN_ALPHA * (media - 0.4)
        self.assertIn(("eat", "sleep"), self.agent.plan_table[(0, 0, 0)])
        self.assertAlmostEqual(
            self.agent.plan_table[(0, 0, 0)][("eat", "sleep")],
            0.4,  # se conserva el orden de magnitud (media negativa suavizada)
        )

    def test_plan_preserves_homeostasis(self):
        agent = CyclicBabyAgent()
        agent.energy["hunger"] = 0.2
        agent.energy["fatigue"] = 0.2
        agent.energy["curiosity"] = 0.1
        agent.plan_table[(0, 0, 0)][("eat", "sleep")] = 0.5
        for _ in range(20):
            agent.run_tick([{"type": "water", "distance": 50.0}])
        # En cada ciclo el plan come y duerme: hambre y fatiga no se disparan
        self.assertLess(agent.energy["hunger"], 0.6)
        self.assertLess(agent.energy["fatigue"], 0.6)

    def test_none_world_is_noop_with_plan(self):
        state = {
            "active_plan": self.agent.active_plan,
            "index": self.agent.active_plan_index,
            "buffer": len(self.agent.episodic_buffer),
        }
        result = self.agent.run_tick(None)
        self.assertIsNone(result)
        self.assertEqual(self.agent.active_plan, state["active_plan"])
        self.assertEqual(self.agent.active_plan_index, state["index"])
        self.assertEqual(len(self.agent.episodic_buffer), state["buffer"])


if __name__ == "__main__":
    unittest.main()
```

Nota del test: `self.agent.plan_seen_rewards` en `TestClosePlan.setUp` es una mancha que **no** debe implementarse (YAGNI); el test `test_close_plan_records_episode_reward` usa `plan_episode_rewards`, que es la única ventana. Retirar `plan_seen_rewards` de `setUp` al implementar (es un residuo de diseño; el test correspondiente ya no lo necesita).

- [ ] **Step 2: Ejecutar los tests y verificar que fallan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_metaprogramming.py" 2>&1 | tail -20
```

Expected: errores `AttributeError: 'CyclicBabyAgent' object has no attribute '_plan_advance'` / `'_close_plan'` / `'_decide_with_plan'`. Si pasa, parar.

- [ ] **Step 3: Implementar la evaluación, el avance y la integración**

Modify `agents/cyclic_baby_agent.py`:

3a. `dissipate` — cambiar firma y retornos (en Tarea 1.4 hoy devuelve `None`). Guard clauses y final:

```python
    def dissipate(self, action: str, outcome: Optional[Outcome]) -> float:
        """
        EL RETORNO (1 - 1):
        La acción altera el entorno y disipa la energía (ej. comer baja el hambre).
        El residuo se convierte en aprendizaje (el nuevo 0'): el motor actualiza
        la Q-table y el grafo semántico, y el ciclo vuelve a un nuevo equilibrio.

        Returns:
            float: La recompensa interna calculada (la usa la metaprogramación
            para acumular el resultado del plan).
        """
        # Guard clauses: sin acción o sin resultado no hay disipación que aplicar
        if action is None or outcome is None:
            return 0.0
        ...
        # 5. El residuo de la acción queda registrado como episodio (memoria)
        self.episodic_buffer.append(
            (self.current_state, action, reward, getattr(outcome, 'next_state', None))
        )
        # 6. Devolver la recompensa para el acumulador del plan
        return reward
```

(reemplazar solo las dos líneas `return None` — de hecho el original no tiene `return None` explícito en dissipate; el return implícito `None` está en el final. Añadir el `return reward` final.)

3b. `run_tick` — reemplazar el cuerpo actual (decisiones después de `perceive`) por la versión con plan guía:

```python
    def run_tick(self, world_state) -> Optional[Outcome]:
        """EL LATIDO: ejecuta el ciclo completo 0+1=1-1 en un tick.

        percibir → activar → decidir (paso del plan vs. decisión libre) →
        ejecutar → disipar/aprender. Devuelve el Outcome, o None si el mundo
        es None/no hay acciones.
        """
        if world_state is None:
            return None

        # 1. Percibir: decaimiento de necesidades + curiosidad por comida cercana
        self.perceive(world_state)

        # 2. Activar el Potencial con la Energía
        activation = self.compute_activation(AVAILABLE_ACTIONS)
        if not activation:
            return None

        # 3. Decidir: el paso del plan compite con la mejor acción libre
        action, from_plan = self._decide_with_plan()

        # 4. Ejecutar: construir el Outcome desde el mundo percibido
        outcome = self.execute_action(action, world_state)

        # 5. Disipar + aprender: muta energía, Bellman, episodio
        reward = self.dissipate(action, outcome)

        # 6. Si el tick ejecutó un paso del plan, acumular y avanzar
        if from_plan:
            self._plan_advance(reward)

        return outcome
```

3c. Métodos nuevos — añadir al final de la clase (tras `select_current_plan`):

```python
    def _decide_with_plan(self) -> Tuple[str, bool]:
        """Elige entre el paso del plan activo y la decisión libre.

        Cada tick, si hay plan activo con paso pendiente, su activación
        compite contra la mejor activación libre. Si el paso gana (o empata)
        se ejecuta; si pierde, el plan "pierde el turno" (sigue activo) y el
        ciclo decide libre.

        Returns:
            Tupla (acción, from_plan): from_plan True si la acción proviene
            del paso del plan (avanza el índice y acumula recompensa).
        """
        self._ensure_plan_for_state()
        paso = self._next_plan_step()
        if paso is None:
            return self.select_action(AVAILABLE_ACTIONS), False

        activ_paso = self.compute_activation((paso,))[paso]
        mejor_libre = max(self.compute_activation(AVAILABLE_ACTIONS).values())
        if activ_paso >= mejor_libre:
            return paso, True
        return self.select_action(AVAILABLE_ACTIONS), False

    def _plan_advance(self, reward: float) -> None:
        """Acumula la recompensa de un paso ejecutado del plan y avanza.

        Si el plan terminó (índice == longitud) se cierra consolidando.
        Si lleva >= 2 pasos ejecutados y la recompensa acumulada cae por debajo
        de PLAN_ABANDON_THRESHOLD, se abandona sin consolidar.
        """
        if self.active_plan is None:
            return
        self.plan_reward_accum += reward
        self.active_plan_index += 1
        if self.active_plan_index >= len(self.active_plan):
            self._close_plan()
        elif (
            self.active_plan_index >= 2
            and self.plan_reward_accum < PLAN_ABANDON_THRESHOLD
        ):
            self._close_plan(abandon=True)

    def _close_plan(self, abandon: bool = False) -> None:
        """Evalúa la secuencia recién terminada y limpia el estado de plan.

        En modo consolidación (abandon=False) registra la recompensa media en
        plan_episode_rewards y actualiza plan_table[plan_start_state][plan]
        con promedio móvil PLAN_ALPHA (o asigna la media en la primera vez).
        En modo abandono (abandon=True) no toca plan_table: la secuencia fue
        peor que la decisión libre y se descarta.
        """
        if self.active_plan is None:
            return
        plan = self.active_plan
        if not abandon and len(plan) > 0:
            media = self.plan_reward_accum / len(plan)
            self.plan_episode_rewards.append(media)
            if len(self.plan_episode_rewards) > MAX_PLAN_REWARDS:
                self.plan_episode_rewards.pop(0)
            if self.plan_start_state is not None:
                tabla = self.plan_table[self.plan_start_state]
                if plan in tabla:
                    tabla[plan] += PLAN_ALPHA * (media - tabla[plan])
                else:
                    tabla[plan] = media
        # Limpiar el estado de plan
        self.active_plan = None
        self.active_plan_index = 0
        self.plan_reward_accum = 0.0
        self.plan_start_state = None
```

- [ ] **Step 4: Ejecutar los tests y verificar que pasan**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_metaprogramming.py" 2>&1 | tail -8
```

Expected: `OK` — 20 (parte A) + ~16 (parte B).

- [ ] **Step 5: Regresión completa del agente cíclico y del composer**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -3 && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_action_composer.py" 2>&1 | tail -3
```

Expected: `OK` en ambas (33 y 10).

- [ ] **Step 6: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add agents/cyclic_baby_agent.py tests/test_metaprogramming.py && git commit -m "feat(agents): evaluacion de secuencias e integracion del plan guia en run_tick (ciclo 1-1)"
```

---

### Task 4: Headless comparativo con metaprogramación

**Files:**
- Modify: `test_scripts/test_cycle_headless.py`
- Test: (script de ejecución, no unittest)

**Interfaces:**
- Consumes: Tasks 1–3 (`CyclicBabyAgent` con `run_tick`, `plan_table`, `active_plan`, `plan_start_state`, `select_current_plan`).
- Produces: sección "Metaprogramación" en el reporte y contadores en el dict de retorno (`plans_composed`, `plans_activated`, `plans_reused`, `ticks_with_plan`, `homeostasis_with_plan`, `homeostasis_without_plan`).

- [ ] **Step 1: Añadir la sección de metaprogramación**

Modify `test_scripts/test_cycle_headless.py`:

1a. En `main()`, antes del bucle de ticks, inicializar contadores:

```python
    # ---- Metaprogramación: contadores y comparativa de homeostasis ----
    plans_activated = 0      # veces que se activó (reactivó o compuso) un plan
    plans_composed = 0       # activaciones donde el plan NO venía de plan_table
    plans_reused = 0         # activaciones donde el plan SÍ venía de plan_table
    ticks_with_plan = 0
    ticks_without_plan = 0
    homeostasis_with_plan = 0.0
    homeostasis_without_plan = 0.0
    active_before = None
```

1b. En el bucle, tras `outcome = agent.run_tick(world)`, extraer el estado de plan:

```python
        # Estado de plan del tick escuchado
        if agent.active_plan is not None:
            ticks_with_plan += 1
            homeostasis_with_plan += agent.energy.get("hunger", 0.0) + agent.energy.get("fatigue", 0.0)
            if active_before is None:
                plans_activated += 1
                in_known = (
                    agent.plan_start_state in agent.plan_table
                    and agent.active_plan in agent.plan_table[agent.plan_start_state]
                )
                if in_known:
                    plans_reused += 1
                else:
                    plans_composed += 1
        else:
            ticks_without_plan += 1
            homeostasis_without_plan += agent.energy.get("hunger", 0.0) + agent.energy.get("fatigue", 0.0)
        active_before = agent.active_plan
```

1c. Tras el bloque "Objetos conocidos", añadir la sección de reporte:

```python
    print("\n--- Metaprogramación (plan_table) ---")
    n_plan_states = len(agent.plan_table)
    n_plan_entries = sum(len(d) for d in agent.plan_table.values())
    print(f"Planes activados:        {plans_activated}")
    print(f"  compuestos nuevos:     {plans_composed}")
    print(f"  reutilizados:          {plans_reused}")
    print(f"Ticks con plan activo:   {ticks_with_plan}")
    print(f"Ticks sin plan:          {ticks_without_plan}")
    if ticks_with_plan > 0:
        avg_homeo_with = homeostasis_with_plan / ticks_with_plan
        print(f"Homeostasis media con plan:  {avg_homeo_with:.3f}")
    else:
        avg_homeo_with = 0.0
        print("Homeostasis media con plan:  n/d (no hubo ticks con plan)")
    if ticks_without_plan > 0:
        avg_homeo_without = homeostasis_without_plan / ticks_without_plan
        print(f"Homeostasis media sin plan:  {avg_homeo_without:.3f}")
    else:
        avg_homeo_without = 0.0
        print("Homeostasis media sin plan:  n/d")
    print(f"Estados con planes:      {n_plan_states}")
    print(f"Entradas en plan_table:  {n_plan_entries}")
    longitudes = [len(p) for d in agent.plan_table.values() for p in d]
    if longitudes:
        print(f"Longitudes de planes:    {sum(longitudes)/len(longitudes):.2f} media "
              f"(min {min(longitudes)}, max {max(longitudes)})")
```

1d. Añadir los nuevos campos al dict de retorno:

```python
        "plans_composed": plans_composed,
        "plans_activated": plans_activated,
        "plans_reused": plans_reused,
        "ticks_with_plan": ticks_with_plan,
        "homeostasis_with_plan": avg_homeo_with,
        "homeostasis_without_plan": avg_homeo_without,
        "plan_states": n_plan_states,
        "plan_entries": n_plan_entries,
```

(declarar `avg_homeo_with`/`avg_homeo_without`/`n_plan_states`/`n_plan_entries` antes del `return`).

- [ ] **Step 2: Ejecutar el script**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python test_scripts/test_cycle_headless.py
```

Expected: termina sin errores; imprime la sección "Metaprogramación (plan_table)". En el mundo mínimo periódico (manzana cada 10 ticks), se espera que el agente componga planes al principio (curiosidad inicial 0.8 ≥ umbral) y posiblemente los reutilice; independientemente del resultado empírico, se reporta el resultado honesto. Nota: con el mundo 1-objeto del headless, la señal de novedad es débil y las secuencias de movimiento aportan poco; no exigir mejora de homeostasis ahí, solo que el mecanismo compone/activa/reutiliza y que `plan_table` no queda vacía.

- [ ] **Step 3: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add test_scripts/test_cycle_headless.py && git commit -m "feat(test_scripts): seccion de metaprogramacion en el headless comparativo"
```

---

### Task 5: Suite completa + docs

**Files:**
- Modify: `.context/ROADMAP.md`, `.context/STATE.md`
- Test: suite completa

**Interfaces:**
- Consumes: Tasks 1–4.
- Produces: estado verde verificado de toda la suite; docs actualizados (Etapa 2 marcada progresivamente, deuda diferida registrada).

- [ ] **Step 1: Correr la suite completa del repo**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_*.py" 2>&1 | tail -5
```

Expected: `OK (skipped=7)` — 265 + ~36 nuevos = ~301. Flake conocido de un test de simulación: si aparece, re-ejecutar.

- [ ] **Step 2: Correr también las suites cíclica, composer y metaprogramación aisladas**

```bash
cd /home/nano/Documentos/NeuroBabySim && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_action_composer.py" 2>&1 | tail -3 && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_metaprogramming.py" 2>&1 | tail -3 && /home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py" 2>&1 | tail -3
```

Expected: `OK` en las tres (10, ~36, 33).

- [ ] **Step 3: Actualizar docs**

En `.context/ROADMAP.md`, bajo "Etapa 2 — Metaprogramación (mecanismo del ciclo)", actualizar el estado de los bullets (marcar los 3 como `[x]` con ruta de archivos) y añadir una línea en Dependencias registrando el mecanismo activo. Mantener estilo existente (similar a lo hecho con la Etapa Puente en `0035c4e`).

En `.context/STATE.md`:
- Actualizar "Última acción" (Etapa 2 — metaprogramación: `ActionComposer` + `plan_table` + plan guía en `run_tick`).
- Actualizar "Siguiente acción" (Etapa 3 — Integración y validación experimental; y el desglose diferido).
- Actualizar "Rama" (`feature/metaprogramming`).
- Añadir "Bloqueos" ó "Pendiente" con los hallazgos del headless (novedad débil en mundo 1-objeto; curiosidad saturada; mundo rico para Etapa 3).

- [ ] **Step 4: Commit**

```bash
cd /home/nano/Documentos/NeuroBabySim && git add .context/ROADMAP.md .context/STATE.md && git commit -m "docs: registrar etapa 2 (metaprogramacion) implementada"
```

Solo añade los archivos que realmente cambiaste en el Step 3.

- [ ] **Step 5: Preparar merge (solo si el usuario lo pide explícitamente)**

Resumen entregable del orquestador: tests añadidos → Task 1 (10), Task 2 (20), Task 3 (~16); suite completa verde; headless con sección de metaprogramación. **NO hacer merge ni push sin instrucción explícita del usuario.**

---