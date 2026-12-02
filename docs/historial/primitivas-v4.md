# Catálogo de primitivas físicas (V4)

> **Referencia histórica / especificación.** Es insumo de la Etapa 2 de la Fase 5 (metaprogramación como mecanismo del ciclo), aún pendiente según `.context/ROADMAP.md`. El agente cíclico actual solo expone las 6 acciones atómicas de `AVAILABLE_ACTIONS`.

## Movimiento y espacio

| Primitiva | Descripción |
| :--- | :--- |
| `move(dx, dy)` | Desplazamiento acotado por `Config.AGENT_SPEED` y validación de destino. |
| `approach(object_type)` | Acercarse a `apple`, `water` o `bed`. |
| `flee(object_type)` | Huir de `fire`. |
| `approach_agent(agent_role)` | Acercarse a `caregiver` o `peer`. |

## Supervivencia

| Primitiva | Descripción |
| :--- | :--- |
| `eat()` | Comer una manzana a < 50 px. |
| `drink()` | Beber agua a < 50 px. |
| `rest()` | Descansar en la cama a < 50 px. |
| `cry()` | Emitir señal de alerta al cuidador. |

## Manipulación

| Primitiva | Descripción |
| :--- | :--- |
| `grab()` | Tomar un objeto `grabbable` con la mano vacía a < 50 px. |
| `drop()` | Soltar el objeto en la posición actual. |
| `give()` | Entregar el objeto a otro agente a < 80 px. |

## Gramática de secuencias

Una secuencia V4 es una lista ordenada de pasos:

```
{ id, steps: [ { action, params } ], current_step_index, state }
```

Los estados son `pending`, `running`, `completed` y `failed`. La composición encadena 2-5 primitivas (por ejemplo `move(0,50) → grab() → move(0,-50) → drop()`); el motor cíclico puntúa la secuencia según potencial × energía, la ejecuta y disipa el resultado guardándola si funcionó o descartándola si no.

**Fuentes originales:** `doc/primitivas.md` y `doc/Sprint_agosto/NeuroBaby_V4_con_Metaprogramación.md`.
