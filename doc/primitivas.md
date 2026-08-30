# 🧠 Catálogo de Primitivas Físicas - NeuroBaby V4

Este documento define el **alfabeto de acciones básicas (primitivas)** del agente `BabyAgentV4`. El motor de metaprogramación (Fase 1 y 2) encadenará estas primitivas en secuencias para resolver problemas sin tener comportamientos cableados (hardcoded).

---

## 🏃‍♂️ 1. Primitivas de Movimiento y Espaciales

### `move(dx, dy)`
*   **Parámetros:** 
    *   `dx`: Desplazamiento horizontal (flotante entre `-Config.AGENT_SPEED` y `Config.AGENT_SPEED`).
    *   `dy`: Desplazamiento vertical (flotante entre `-Config.AGENT_SPEED` y `Config.AGENT_SPEED`).
*   **Requisitos:** La posición de destino debe ser válida en el mapa (dentro de los límites de ancho y alto, sin chocar con elementos no atravesables).
*   **Efecto:** Cambia las coordenadas `(self.x, self.y)` del agente. Consume una cantidad mínima de energía.

### `approach(object_type)`
*   **Parámetros:**
    *   `object_type`: Tipo de objeto al cual dirigirse (`'apple'`, `'water'`, `'bed'`).
*   **Requisitos:** El objeto objetivo debe haber sido percibido por el agente (debe estar en el diccionario de percepción).
*   **Efecto:** Usa el pathfinding o vector de dirección para mover al agente un paso hacia el objeto más cercano de ese tipo.

### `flee(object_type)`
*   **Parámetros:**
    *   `object_type`: Tipo de objeto del cual alejarse (`'fire'`).
*   **Requisitos:** El peligro debe estar en la percepción del agente.
*   **Efecto:** Mueve al agente un paso en la dirección opuesta al peligro.

### `approach_agent(agent_role)`
*   **Parámetros:**
    *   `agent_role`: Rol del otro agente a seguir (`'caregiver'`, `'peer'`).
*   **Requisitos:** El otro agente debe estar dentro del radio de percepción.
*   **Efecto:** Mueve al bebé hacia el agente objetivo.

---

## 🍎 2. Primitivas de Supervivencia y Estado

### `eat()`
*   **Parámetros:** Ninguno.
*   **Requisitos:** Debe haber una manzana (`apple`) a menos de 50px de distancia física.
*   **Efecto:** Reduce el hambre (`hunger`) del agente. Si la manzana está lejos, esta primitiva fallará (el motor de secuencias deberá anteponer un `approach`).

### `drink()`
*   **Parámetros:** Ninguno.
*   **Requisitos:** Debe haber una fuente de agua (`water`) a menos de 50px de distancia física.
*   **Efecto:** Reduce el nivel de sed/fatiga del agente.

### `rest()`
*   **Parámetros:** Ninguno.
*   **Requisitos:** Debe haber una cama (`bed`) a menos de 50px de distancia física.
*   **Efecto:** Incrementa la energía (`energy`) y fatiga de forma acelerada.

### `cry()`
*   **Parámetros:** Ninguno.
*   **Requisitos:** Ninguno.
*   **Efecto:** Reduce ligeramente la energía, pero emite una señal de comunicación global que alerta al cuidador (Wizard / Script) para que se aproxime a ayudar.

---

## 🎒 3. Primitivas de Manipulación (Inventario)

### `grab()`
*   **Parámetros:** Ninguno.
*   **Requisitos:** 
    *   El agente no debe tener ningún objeto en mano (`self.holding_object is None`).
    *   Debe haber un objeto interactuable (por ejemplo, una manzana o piedra) a menos de 50px de distancia que tenga la propiedad `grabbable = True`.
*   **Efecto:** Remueve el objeto físicamente del mapa del mundo y lo coloca en el inventario del agente (`self.holding_object = obj`).

### `drop()`
*   **Parámetros:** Ninguno.
*   **Requisitos:** El agente debe estar sosteniendo un objeto (`self.holding_object is not None`).
*   **Efecto:** Deposita el objeto en la posición actual del agente, reinsertándolo en el mapa físico del mundo.

### `give()`
*   **Parámetros:** Ninguno.
*   **Requisitos:** 
    *   El agente debe estar sosteniendo un objeto (`self.holding_object is not None`).
    *   Debe haber otro agente (por ejemplo, el cuidador) a menos de 80px de distancia.
*   **Efecto:** Transfiere la propiedad del objeto sostenido al inventario del agente objetivo (o lo suelta junto a él).

---

## 📝 4. Estructura de una Secuencia (Borrador de Gramática)

Una secuencia en V4 es una lista ordenada de pasos ejecutables. Cada paso contiene una primitiva física y sus parámetros evaluados.

### Representación en JSON/Diccionario de Python:
```python
secuencia_ejemplo = {
    "id": "seq_buscar_y_comer_01",
    "steps": [
        {"action": "approach", "params": {"object_type": "apple"}},
        {"action": "grab", "params": {}},
        {"action": "approach", "params": {"object_type": "bed"}},
        {"action": "drop", "params": {}},
        {"action": "eat", "params": {}}
    ],
    "current_step_index": 0,
    "state": "pending" # "pending", "running", "completed", "failed"
}
```
