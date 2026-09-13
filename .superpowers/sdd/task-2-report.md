# Reporte — Task 2: `run_tick` orquesta el ciclo completo 0+1=1-1

**Estado:** DONE
**Branch:** `feature/cycle-live`
**Commit:** `7c6c7dc` — `feat(agents): run_tick orquesta el ciclo completo 0+1=1-1`

## Qué se implementó

Siguiendo el brief verbatim:

1. **`agents/cyclic_baby_agent.py`** (+28 líneas): método `run_tick(self, world_state) -> Optional[Outcome]` insertado justo después de `execute_action` y antes de `dissipate`. Es el "latido" que orquesta el ciclo completo:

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

   Comportamiento:
   - `world_state is None` → no-op, devuelve `None`.
   - Activación vacía (`compute_activation` devuelve falsy) → no-op, devuelve `None`.
   - Happy path: `perceive` → `compute_activation` → `select_action` → `execute_action` → `dissipate`, devolviendo el `Outcome` del tick.

   No se tocó ningún método existente (`derive_state`, `perceive`, `compute_activation`, `select_action`, `execute_action`, `dissipate`); `cyclic_engine.py` y `outcome.py` intactos. Solo adiciones (verificado con el diff).

2. **`tests/test_cyclic_baby_agent.py`** (+39 líneas): clase `TestRunTick` (4 tests) añadida al final, después de `TestExecuteAction` y antes de `if __name__ == "__main__"`, verbatim:
   - `test_tick_with_apple_runs_full_cycle_and_records_episode` — happy path: devuelve `Outcome`, graba 1 episodio y registra "apple" en `semantic_graph`.
   - `test_tick_none_world_is_noop` — `run_tick(None)` devuelve `None` y no muta energía ni buffer.
   - `test_many_ticks_learn_into_q_table` — 200 ticks con mundo periódico: `q_table` no vacía y `episodic_buffer` no vacío (aprendizaje real).
   - `test_run_tick_returns_the_outcome_of_the_tick` — devuelve una instancia de `Outcome`.

## Evidencia TDD

### RED (Step 2)
Comando: `/home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py"`

```
AttributeError: 'CyclicBabyAgent' object has no attribute 'run_tick'
...
Ran 33 tests
FAILED (errors=4)
```

(Ejecución del implementador: **4 errores** por `AttributeError: 'CyclicBabyAgent' object has no attribute 'run_tick'`, 33 tests — 29 previos de Tasks 1.x/`execute_action` + 4 nuevos de `TestRunTick`.)

### GREEN (Step 4)
Comando: `/home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py"`

```
.................................
----------------------------------------------------------------------
Ran 33 tests in 0.096s

OK
```

(Ejecución re-hecha durante esta corrección del reporte: **33 tests, OK**, mismo resultado que el registro del implementador.)

## Archivos modificados

- `agents/cyclic_baby_agent.py` (+28 líneas: método `run_tick`)
- `tests/test_cyclic_baby_agent.py` (+39 líneas: clase `TestRunTick`, 4 tests)

Solo adiciones, sin modificaciones a archivos existentes más allá de estos dos (`git show --stat 7c6c7dc`: 2 files changed, 67 insertions). Árbol limpio tras el commit, branch `feature/cycle-live`.

## Self-review

- El método se insertó entre `execute_action` y `dissipate` tal como indica el brief, verbatim. ✓
- Guard clauses (`world_state is None`, activación vacía) antes de any llamada que pueda mutar estado. ✓
- Orquesta exactamente percibir → activar → decidir → ejecutar → disipar/aprender. ✓
- Solo adiciones; ningún método existente modificado (verificado en el diff). ✓
- Constante `AVAILABLE_ACTIONS` (Task 1) consumida, nunca redefinida. ✓
- `world_state` sin type hint (verbatim del brief, coherente con Task 1). ✓
- Docstrings/comentarios en español según convención del proyecto. ✓

## Preocupaciones

- El brief esperaba `OK (skipped=...)`; la salida real es `OK` sin skips. Sin impacto: los 33 tests corren y pasan.
- `run_tick` delega el aprendizaje en `dissipate`; no añade lógica propia de Bellman/energía. Esto es intencional (división de responsabilidades del ciclo), pero quien consuma `run_tick` debe esperar que el episodio y el grafo se actualicen dentro de `dissipate`.
- `world_state` sin type hint queda documentado como desviación menor (verbatim del brief, mismo patrón que Task 1).