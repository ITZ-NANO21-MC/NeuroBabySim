# Spec — Etapa Puente: Encender el Ciclo `0+1=1-1` (Ciclo Vivo)

Fecha: 2026-09-13 · Fase 5 (Cerebro Cíclico V4) · Rama de trabajo: `feature/cycle-live`

## Propósito

Convertir la Etapa 1 (Motor Cíclico, Tasks 1.1–1.4, math `0+1=1-1` probada en verde) en un agente que **vive su ciclo contra el mundo**: percepción → activación → decisión → acción → disipación→aprendizaje, en un bucle real y medible. Destraba la Etapa 2 (metaprogramación), que necesita un motor que corra end-to-end.

## Alcance

**Incluido:**
- `execute_action(action)` en `CyclicBabyAgent` — aplica el efecto de la acción y produce el `Outcome`.
- `run_tick(world_state)` en `CyclicBabyAgent` — orquesta el ciclo completo en un tick.
- Constante `AVAILABLE_ACTIONS` (6 acciones v4).
- Script headless `test_scripts/test_cycle_headless.py` — 1000 ticks con mundo mínimo, métricas vs línea base V3.
- Tests `TestExecuteAction` y `TestRunTick` en `tests/test_cyclic_baby_agent.py`.

**Fuera de alcance (explícito):**
- Integración con `main_v3.py` / población V3 (queda para después del experimento).
- Acciones V3 (`navigate_to_food`, `drink`, etc.) y `explore` (Etapa 2).
- Sistema de expectativas/predicciones reales (Etapa 2; `prediction_error = surprise` por ahora).
- Metaprogramación, composición de secuencias, LLM.
- No modifica los métodos existentes (`derive_state`, `perceive`, `compute_activation`, `select_action`, `dissipate`) ni el motor (`cyclic_engine.py`).

## Arquitectura

Añadir 2 métodos + 1 constante a `agents/cyclic_baby_agent.py`. Nada más se modifica.

```
run_tick(world_state) -> Optional[Outcome]:
    if world_state is None:
        return None
    perceive(world_state)
    activation = compute_activation(AVAILABLE_ACTIONS)
    if not activation:
        return None
    action = select_action(AVAILABLE_ACTIONS)
    outcome = execute_action(action)     # usa world_state para las señales
    dissipate(action, outcome)           # energía + Bellman + episodio
    return outcome
```

`execute_action(action, world_state) -> Outcome` — única lógica nueva. **No muta `self.energy`**: construye el `Outcome` a partir del mundo percibido y del efecto *simulado* de la acción (copia local). `dissipate` sigue siendo el único mutador real de energía (evita doble aplicación: `run_tick` encadena `execute_action → dissipate`, y ambos aplicarían el efecto).

## Semántica de `execute_action`

**Firma:** `execute_action(self, action: str, world_state=None) -> Outcome`

**Efecto simulado para `next_state`** (idéntico a `dissipate`, ya probado; sobre copia local, sin mutar el agente):

| Acción | Efecto (sobre copia) |
|--------|--------|
| `eat` | `hunger` × 0.5 (cota [0,1]) |
| `sleep` | `fatigue` × 0.2 (cota [0,1]) |
| `move_*` | sin efecto; `next_state` = estado actual |

**Señales del Outcome (Enfoque 3 — mundo percibido, sin sistema de expectativas):**

1. **`novelty`**: para `move_*` = proporción de objetos del mundo no conocidos (no en `semantic_graph`) sobre objetos totales (0.0–1.0). Para `eat`/`sleep` = 0.0. Con mundo vacío = 0.0.
2. **`surprise`** = `novelty * 0.5` (techo 0.5 para no apagar la curiosidad de golpe vía `dissipate`).
3. **`prediction_error`** = `surprise` (unificado; placeholder para Etapa 2).
4. **`next_state`** = derivación del estado tras aplicar el efecto *simulado* (copia local; el agente real muta en `dissipate`).
5. **`reward`** = 0.0 (sin uso; `learn` lo ignora — el reward interno lo calcula el motor).

**Trackeo de objetos vistos:** `execute_action` añade nodos de los objetos percibidos a `semantic_graph` (solo nodos, no aristas de política) para que un objeto visto dos veces ya no sea "nuevo". No toca la lógica de `learn`.

**Acción desconocida:** `Outcome()` por defecto (sin excepción, sin mutar energía).

## Manejo de bordes

- `world_state = None` → `run_tick` no-op (retorna None, energía y buffer intactos).
- `world_state = []` → procesado normal (como `perceive` ya tolera lista vacía).
- Acción desconocida en `execute_action` → `Outcome()` por defecto, nunca lanza.
- `energy` vacío al derivar `next_state` → `derive_state()` ya devuelve `(0,0,0)`.
- `compute_activation` vacío (sin acciones) → `run_tick` retorna None.

## Testing

Añadir a `tests/test_cyclic_baby_agent.py` (runner: `/home/nano/Documentos/dev-env/bin/python -m unittest discover -s tests -p "test_cyclic_baby_agent.py"`):

**`TestExecuteAction`:**
- `eat` produce un `Outcome` cuyo `next_state` refleja hunger×0.5 (estado simulado, sin mutar `self.energy`).
- `sleep` produce un `Outcome` cuyo `next_state` refleja fatigue×0.2 (sin mutar el agente).
- Acción desconocida → retorna `Outcome()` sin mutar energía.
- `move_up` con mundo con objeto nuevo → `novelty > 0`.
- `move_up` con mundo sin objetos → `novelty == 0.0`.
- `execute_action` llena `semantic_graph` con los nodos percibidos.

**`TestRunTick`:**
- Un tick con manzana cercana ejecuta la cadena completa y deja 1 episodio en `episodic_buffer`.
- Tick con `world_state=None` → no-op (energía y buffer intactos, retorna None).
- Tras N ticks con manzanas periódicas, `q_table` no está vacía.
- `run_tick` devuelve el `Outcome` del tick.

## Script headless

`test_scripts/test_cycle_headless.py`:
- Crea un `CyclicBabyAgent`, simula **1000 ticks** con un mundo mínimo y periódico (manzana cercana visible cada K ticks; aire/objetos lejanos el resto).
- Imprime métricas finales: hambre, fatiga, curiosidad, energía total, tamaño de Q-table, conteo de episodios, acciones más frecuentes.
- Compara contra la línea base V3 (`docs/historial/linea-base-v3.md`): hambre 14.1/100 ≈ 0.141, energía 87.5/100 ≈ 0.875, Q-table 65 estados — interpretadas en escala [0,1] del agente cíclico.
- Se espera que el agente sobreviva los 1000 ticks (no se muere: no hay muerte en el agente cíclico aislado) y que la Q-table crezca con el aprendizaje.

## Criterios de éxito

1. Suite `test_cyclic_baby_agent.py` completa en verde (22 existentes + ~9 nuevos).
2. Suite completa del repo en verde: `python -m unittest discover -s tests -p "test_*.py"` → 254 + nuevos, OK (skipped=7).
3. El script headless corre 1000 ticks sin error y produce métricas comparables a la línea base V3.
4. `master` intacto; trabajo en rama `feature/cycle-live` para merge.

## Notas para Etapa 2 (diferido, se registra aquí)

- Semántica de Q-negativas vs `compute_activation` (sentinel `potential_val == 0.0`): decidir clamp Q≥0 o detectar "nunca probado" por presencia en `q_table`. Sesgo de exploración perpetua sobre lo probado-malo.
- Redundancia `error_arousal` (`dissipate` clampa y guarda `prediction_error`; `learn` lo relee directo de outcome; >1 → lr descota).
- Límites de `surprise`/`prediction_error` al llegar sistema de expectativas real.