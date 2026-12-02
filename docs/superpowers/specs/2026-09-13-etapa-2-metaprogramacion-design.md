# Spec — Etapa 2: Metaprogramación (mecanismo del ciclo)

Fecha: 2026-09-13 · Fase 5 (Cerebro Cíclico V4) · Rama de trabajo: `feature/metaprogramming`

## Propósito

Convertir la Etapa Puente (ciclo vivo `0+1=1-1`, agente que come/duerme/mueve por acción individual) en un agente que **compone, ejecuta, evalúa y conserva sus propias secuencias de primitivas**. La metaprogramación es el mecanismo por el cual el agente genera su propio comportamiento: cuando el repertorio de acciones simples no basta, encadena primitivas en un plan, el ciclo lo evalúa contra el mundo, conserva los útiles y descarta los ineficientes.

El principio unificador no cambia: **hay un solo agente** que usa la metaprogramación para *implementar* el ciclo. No se introduce un "agente de secuencias" separado.

## Alcance

**Incluido:**
- `cognition/action_composer.py` (nuevo) — clase `ActionComposer`: genera secuencias candidatas encadenando `AVAILABLE_ACTIONS` (las 6 acciones atómicas ya existentes).
- `plan_table` en `agents/cyclic_baby_agent.py` — el potencial de secuencias (`0`): `defaultdict[estado][secuencia] -> recompensa media acumulada`.
- Lógica de decisión por tick en `run_tick`: el plan activo compite con la decisión libre; al cerrar la secuencia se consolida `plan_table`.
- `dissipate` ahora devuelve la recompensa (`float`) para poder acumular el resultado de la secuencia.
- Tests: `tests/test_action_composer.py` (nuevo) y `tests/test_metaprogramming.py` (nuevo).
- Headless comparativo: extensión de `test_scripts/test_cycle_headless.py` con sección de metaprogramación (secuencias compuestas/reutilizadas, plan_table final).

**Fuera de alcance (explícito):**
- Evolución por mutación/crossover de secuencias (sub-etapa futura del `docs/historial/diseno-v4.md`, decisión del usuario).
- Nuevas primitivas contextuales (`approach`, `flee`, `rest`) — se reutilizan las 6 acciones atómicas (`AVAILABLE_ACTIONS`). Las primitivas del `docs/historial/primitivas-v4.md` siguen siendo solo especificación.
- El `docs/historial/diseno-v4.md` como plan rector (referencia histórica; el ROADMAP manda). El alcance es el mínimo viable de 3 bullets del ROADMAP (primitivas, motor de composición, evaluación cíclica).
- Integración con `main_v3.py` / población V3 (queda para la Etapa 3: integración y validación).
- Modificación del `cyclic_engine.py` o de `execute_action`, `perceive`, `compute_activation`, `select_action` (se mantienen intactos y en verde).

## Arquitectura

Tres piezas; el ciclo por acción se mantiene intacto.

```
cognition/action_composer.py   → ActionComposer (generador puro de secuencias, sin estado)
agents/cyclic_baby_agent.py    → plan_table + active_plan + puente en run_tick + _close_plan
tests/test_action_composer.py  → tests del composer
tests/test_metaprogramming.py  → tests de la plan_table y la decisión por tick
test_scripts/test_cycle_headless.py → sección de metaprogramación (comparativa)
```

Flujo (0+1=1-1 con planes):
- `0` → `plan_table` + `q_table` + `semantic_graph`
- `1` → energía (curiosidad alta → composición; hambre/fatiga → pasos de homeostasis)
- `+` → si no hay plan bueno para el estado se compone/activa; si hay, se reactiva (`best_plan_for_state`)
- `=` → cada paso del plan se ejecuta como acción normal (el ciclo por paso sigue mandando)
- `-` → disipación por paso **y** evaluación al cerrar la secuencia (`_close_plan`)
- `0'` → `plan_table` actualizado

## ActionComposer (`cognition/action_composer.py`)

Clase única, sin estado, inyectable en el agente.

- `ActionComposer(min_len=2, max_len=5)` — rango de longitud de secuencia. Validación en `__init__`: `ValueError` si `min_len < 1` o `max_len < min_len`.
- `compose() -> Tuple[str, ...]` — genera una secuencia aleatoria: longitud uniforme en `[min_len, max_len]`, cada paso muestreado de `AVAILABLE_ACTIONS`.
- `compose_n(n: int) -> List[Tuple[str, ...]]` — genera `n` candidatas; `ValueError` si `n < 1`.

Sin dependencias del agente/mundo/motor. Los pasos son exactamente `AVAILABLE_ACTIONS` (decision Q3 del brainstorming): `("eat", "sleep", "move_up", "move_down", "move_left", "move_right")`.

El composer se inyecta en el agente (`self.composer = ActionComposer()`): el agente decide *cuándo y cuál* componer; el composer solo produce.

## plan_table y decisión del plan (en el agente)

### Estado nuevo en `__init__`
- `self.plan_table = defaultdict(lambda: defaultdict(float))` — `plan_table[estado][secuencia] -> recompensa media acumulada`.
- `self.active_plan: Optional[Tuple[str, ...]] = None`
- `self.active_plan_index: int = 0`
- `self.plan_reward_accum: float = 0.0`
- `self.plan_episode_rewards: List[float] = []` — ventana de recompensas de planes cerrados.
- `self.composer = ActionComposer()`

### Métodos nuevos
- `compose_plan(curiosity: float) -> Optional[Tuple[str, ...]]` — compone un plan con la energía de curiosidad dada: si `curiosity < COMPOSE_THRESHOLD` no compone (retorna `None`); si compone, genera candidatas con `compose_n` del `ActionComposer` y devuelve una (aleatoria; la selección por recompensa previa queda para explotación vía `best_plan_for_state` en el caso de planes ya conocidos).
- `best_plan_for_state(state) -> Optional[Tuple[str, ...]]` — la secuencia de `plan_table[state]` con mayor recompensa media; `None` si no hay.
- `_close_plan() -> None` — evalúa la secuencia completa y actualiza `plan_table` (consolidar o abandonar) usando `plan_start_state` y `active_plan`; limpia el estado de plan.
- `_activate_plan(plan) -> None` — pone `active_plan`, resetea índice y acumulador, y guarda `plan_start_state = current_state` (el estado que disparó la activación). Este es el estado bajo el que se consolidará el plan.
- `plan_start_state: Optional[Tuple] = None` — estado de activación del plan (entrada a `_close_plan`).
- `_next_plan_step() -> Optional[str]` — el siguiente paso del plan activo si existe; `None` si no hay plan o si está agotado (`index == len`).

### Decisión por tick (en `run_tick`, sin cambiar firma)

Insertar la capa de plan después de `perceive` y alrededor del flujo actual (`compute_activation` / `select_action` / `execute_action` / `dissipate`):

1. Si `active_plan is not None`:
   - `paso_plan = _next_plan_step()`.
   - Si hay paso pendiente: comparamos su activación (`compute_activation({paso_plan})[paso_plan]`) contra la del mejor paso libre (`max(compute_activation(AVAILABLE_ACTIONS).values())`). Si gana → se ejecuta el paso del plan; si no → decisión libre (el plan **pierde el turno**: sigue activo, sin avanzar).
   - Si el plan está agotado (`index == len`) → `_close_plan()` (usa `plan_start_state` guardado), limpiar, y seguir como "sin plan" este tick.
2. Si no hay plan activo:
   - `plan = best_plan_for_state(state)` → si existe, `_activate_plan(plan)` y tratar este tick como plan activo con paso pendiente.
   - Si no hay plan conocido → `plan = compose_plan(curiosity)`; si compone, `_activate_plan(plan)` y igual.
   - Si nada → decisión libre.

3. Tras ejecutar la acción elegida: `reward = dissipate(action, outcome)`.
   - Si se ejecutó un **paso del plan**: `plan_reward_accum += reward` e `index += 1` (el plan avanza solo cuando ejecuta su propio paso).
   - Si hubo **decisión libre** mientras había plan activo: el reward NO se acumula al plan (es atribuible a la decisión libre, no al plan); el índice no avanza.

Detalle de comparación de activación: `compute_activation` ya aplica internamente el mismo default (`0.1 * (1 + curiosidad)`) tanto al paso del plan como a las acciones libres — no se favorece artificialmente al plan ni se modifica `compute_activation`.

**Abandono en vivo (regla de la Sección 4):** si el plan lleva ≥2 pasos ejecutados y `plan_reward_accum < PLAN_ABANDON_THRESHOLD`, se cierra `_close_plan` que descarta sin consolidar. Se comprueba tras cada paso ejecutado.

**Terminación:** cuando `index == len(plan)` tras ejecutar el último paso, `_close_plan()` consolida y limpia.

### Evaluación y abandono (`_close_plan`)

- `recompensa_media = plan_reward_accum / len(plan)`.
- `plan_episode_rewards.append(media)`; si supera `MAX_PLAN_REWARDS`, se descarta la más antigua.
- En `plan_table[state][plan]`: si ya existía valor → promedio móvil `v += PLAN_ALPHA * (media - v)`; si no → se asigna `media`.
- Limpia `active_plan=None`, `index=0`, `plan_reward_accum=0.0`.

**Abandono por ineficiencia:** si al acumular 2 o más pasos la `plan_reward_accum < PLAN_ABANDON_THRESHOLD` (`-0.5`), se cierra el plan **sin consolidar** `plan_table` (el plan fue peor que la decisión libre; descartado).

### Constantes nuevas (en `agents/cyclic_baby_agent.py`)
- `COMPOSE_THRESHOLD = 0.6` — curiosidad mínima para componer.
- `PLAN_ALPHA = 0.2` — factor de promedio móvil para la recompensa de plan.
- `MAX_PLAN_REWARDS = 20` — ventana de `plan_episode_rewards`.
- `PLAN_ABANDON_THRESHOLD = -0.5` — recompensa acumulada por debajo de la cual se abandona el plan (tras ≥2 pasos); al abandonar se descarta sin consolidar.

## Cambio en `dissipate`

Devolver la recompensa calculada por `cyclic_engine.learn` en lugar de `None`:

- Guard clauses (`action is None`/`outcome is None`) → `return 0.0`.
- Final → `return reward`.

Es un cambio pequeño y no rompe funcionalidad: `learn` ya devuelve el reward y `run_tick` pasa a usarlo para el plan. Los tests existentes de `TestDissipate` comprueban energía/buffer/Q, no el retorno; verificar en la implementación que ninguno asume `None` como retorno.

## Cambios en `run_tick`

- Insertar la capa de plan descrita arriba manteniendo el flujo previo.
- El `start_state` para `_close_plan` ya queda guardado en `_activate_plan` (`plan_start_state`), sin registros adicionales por tick.
- Capturar `reward = dissipate(...)` y usarlo para `plan_reward_accum`.
- Retornar el `Outcome` como antes (sin cambio de contrato).

## Manejo de bordes

- `world_state = None` → `run_tick` no-op (retorna `None`, energía/buffer/plan intactos).
- Sin acciones disponibles / activación vacía → decisión libre existente.
- `best_plan_for_state` sin planes → `None` (no lanza).
- `compose_plan` con curiosidad por debajo del umbral → no compone (guard clause; `None`). Curiosidad baja y sin plan conocido → decisión libre, no se fuerza composición.
- `_close_plan` consolida siempre que el plan haya terminado (`index == len`). El abandono solo ocurre en vivo con ≥2 pasos ejecutados y recompensa acumulada por debajo del umbral.
- Plan activo que pierde turnos repetidos → sigue activo (no se cierra por perder competición); solo se cierra por terminación o por `plan_reward_accum` acumulado.

## Testing

Runner: `/home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_*.py"`.

### `tests/test_action_composer.py` (nuevo)
- `compose()` devuelve tupla con longitud en `[2, 5]` y todos los pasos dentro de `AVAILABLE_ACTIONS`.
- Distribución: con muchas llamadas aparecen ambos extremos de longitud.
- `compose_n(n)` devuelve lista de tamaño `n`, cada secuencia válida.
- Validación: `compose_n(0)` / `compose_n(-1)` → `ValueError`; `min_len<1` o `max_len<min_len` en el constructor → `ValueError`.

### `tests/test_metaprogramming.py` (nuevo)
- `best_plan_for_state` → `None` sin planes; mayor recompensa media si hay varios.
- `compose_plan(curiosity)` → compone con curiosidad ≥ umbral; no compone con curiosidad baja.
- Flujo integrado: tras terminar una secuencia de 2 pasos se consolida `plan_table[estado][("eat","sleep")]` con el promedio de recompensas reales.
- Reutilización: tras aprender un plan para un estado, al volver el mismo estado se reactiva ese plan (no se compone uno nuevo).
- Abandono: recompensas muy negativas → cierre sin registrar en `plan_table`.
- `dissipate` devuelve `float` (matar el contrato de retorno; los tests existentes de `TestDissipate` siguen en verde).
- Regresión: con metaprogramación, la suite `test_cyclic_baby_agent.py` completa sigue en verde.

### Headless comparativo (`test_scripts/test_cycle_headless.py`)
- Nueva sección "Metaprogramación": mismos 1000 ticks, reportar nº de secuencias compuestas, activadas y reutilizadas, longitud media, y `plan_table` final no vacía.
- Comparar homeostasis acumulada (media hambre+fatiga) con y sin plan activo (dentro del mismo run se cuenta por tick si había plan).
- Igual que el script actual: comparación orientativa contra la línea base V3; el resultado honesto (mejora o no) se documenta.

## Criterios de éxito

1. Suite completa del repo en verde (base 265 + nuevos, skipped=7): `python -m unittest discover -s tests -p "test_*.py"`.
2. Tests de metaprogramación nuevos (composer + plan_table) en verde.
3. El headless con metaprogramación compone y reutiliza secuencias (contadores > 0 en ambos) y termina con `plan_table` no vacía.
4. La homeostasis media con plan activo ≤ sin plan activo (no regresión; si no mejora en el mundo mínimo, se documenta el resultado honesto).
5. `master` intacto; trabajo en `feature/metaprogramming`. `cyclic_engine.py` sin cambios.

## Notas para Etapa 3 (diferido, se registra aquí)

- La arena de validación (Etapa 3) debe ir más allá del mundo 1-objeto: el colapso de estados a 2 y la saturación de curiosidad vistos en el headless del ciclo vivo limitan qué secuencias pueden ser *distinguibles*. Un mundo con varios objetos silenciados/relevantes dará señal de novedad útil a las secuencias.
- Las ideas del brainstorming previo para más adelante: (a) metacognición auto-creada (producir pensamientos como funciones sobre primitivas/estado), (b) LLM como hablante pedagógico con grounding (propone secuencias; la evaluación y decisión quedan siempre en el ciclo).