# Reporte Técnico V1 — NeuroBabySim

## Arquitectura de Sistemas Cognitivos Integrados

**Versión:** 1.0
**Fecha:** Junio 2026
**Fase:** 4 (Completada) — Plataforma de Investigación Cognitiva Multi-Agente

---

## 1. Resumen

NeuroBabySim implementa un agente bebé virtual con sistemas cognitivos biológicamente inspirados. El agente percibe un mundo 2D, forma recuerdos, aprende por refuerzo, desarrolla teoría de la mente, y recibe estimulación lingüística desde un cuidador impulsado por IA. Este reporte describe el flujo de datos entre los cuatro sistemas fundamentales: Percepción, Memoria Semántica, Q-Learning e Integración con Gemini API.

---

## 2. Flujo de Procesamiento (Ciclo Principal)

Cada tick de simulación ejecuta:

```
Percepción → Memoria de Trabajo → Decisión (Q-Learning + Curiosidad)
    ↓                                                      ↓
Interocepción                                           Acción
    ↓                                                      ↓
Cómputo de reward ←────── Ejecución ←────── World/Agentes
    ↓
Aprendizaje (Q-table update + Experience Replay)
    ↓
Consolidación episódica → semántica (cada 1000 ticks)
```

---

## 3. Sistema de Percepción

### 3.1 Percepción Visual (`cognition/perception/vision.py`)

El agente posee un campo visual (FOV) de 150px de radio dividido en 8 sectores angulares (45° cada uno).

**Algoritmo:**
1. Para cada objeto del mundo dentro del FOV, se calcula distancia y ángulo relativo al agente.
2. Se asigna a uno de los 8 sectores según el ángulo.
3. Se calcula **prominencia** = `1 / (1 + distancia/50)` — objetos cercanos son más salientes.
4. Se mantiene un buffer visual de corto plazo con decaimiento (`memory_decay = 0.1`).
5. Se detectan cambios contra la percepción anterior.

**Salida:** Diccionario con objetos percibidos agrupados por sector, más metadatos de cambio.

### 3.2 Interocepción (`cognition/perception/interoception.py`)

Traduce el estado interno del agente (hambre, energía) en sensaciones corporales.

| Sensación | Cálculo |
|-----------|---------|
| Hambre | Sigmoid sobre nivel de hambre, umbral de dolor en 70% |
| Fatiga | Inversamente proporcional a energía, umbral de agotamiento en 20% |
| Dolor | Combinación de hambre extrema + energía crítica |
| Comodidad | `1.0 - discomfort`, donde discomfort = f(hambre, fatiga) |

**Salida:** Vector de 5 sensaciones continuas [0,1] que alimentan el cómputo de reward intrínseco.

---

## 4. Memoria Semántica (Grafo de Conceptos)

### 4.1 Estructura (`cognition/memory/semantic_memory.py`)

Implementada como un **grafo no dirigido** usando NetworkX.

**Nodos:** Conceptos con propiedades (categoría, propósito, valencia).
**Aristas:** Relaciones semánticas con dirección y fuerza (0.0–1.0).

### 4.2 Conceptos Innatos

El agente nace con 5 conceptos pre-programados:

| Concepto | Propiedades |
|----------|-------------|
| `sucking` | action=innate, purpose=feeding, category=reflex |
| `crying` | action=innate, purpose=get_attention, category=communication |
| `self` | entity=agent, category=identity |
| `hunger` | sensation=internal, valence=negative, category=need |
| `energy` | sensation=internal, valence=positive, category=resource |

### 4.3 Aprendizaje de Conceptos

- **Por consolidación:** Memorias episódicas importantes se abstraen en conceptos semánticos.
- **Por exposición directa:** El agente aprende relaciones observando co-ocurrencias (ej. "manzana" + "comer").
- **Activación:** Cada acceso incrementa la activación del concepto (decae 0.01 por tick sin uso).

### 4.4 Consultas

- `query(concepto, tipo_relación)` → devuelve vecinos en el grafo filtrados por tipo de relación.
- `find_similar(propiedades, threshold)` → búsqueda por similitud de propiedades.
- La similitud entre conjuntos de propiedades se calcula como proporción de claves coincidentes.

---

## 5. Q-Learning con Decaimiento de Exploración

### 5.1 Implementación (`cognition/learning/reinforcement.py`)

Algoritmo **Q-learning tabular** con las siguientes características:

| Parámetro | Valor | Propósito |
|-----------|-------|-----------|
| Tasa de aprendizaje (α) | 0.1 | Cuánto se actualiza Q por experiencia |
| Factor de descuento (γ) | 0.95 | Ponderación de rewards futuros |
| Exploración inicial (ε₀) | 0.3 | Probabilidad inicial de acción aleatoria |
| Decaimiento de ε | 0.9995 | 0.05% por actualización |
| ε mínima | 0.10 | Nunca explora menos del 10% |
| Batch replay | 32 | Experiencias muestreadas para replay |

### 5.2 Ecuación de Bellman

```
Q(s,a) ← Q(s,a) + α · [r + γ · max Q(s',a') - Q(s,a)]
```

### 5.3 Política ε-Greedy

```
acción = argmax Q(s,a)  con probabilidad 1-ε
acción = aleatoria       con probabilidad ε
```

### 5.4 Decaimiento Exponencial

Cada vez que se ejecuta `learn()`, la tasa de exploración decae:

```python
self.exploration_rate = max(min_ε, ε · 0.9995)
```

Esto produce una curva donde ε baja de 0.3 → ~0.15 en 2000 ticks → ~0.10 (mínimo) en ~2500 ticks.

### 5.5 Experience Replay

Mantiene un buffer de las últimas 1000 experiencias `(s, a, r, s', done)`. Periódicamente:

1. Muestrea 32 experiencias al azar.
2. Para cada una, calcula Q-target y actualiza Q-table.
3. Esto rompe correlaciones temporales y estabiliza el aprendizaje.

### 5.6 Mecanismo Anti-Estancamiento (C3.7)

Si el `success_rate` (proporción de rewards > 0 en últimas 200 experiencias) se mantiene bajo 20% por ≥500 actualizaciones consecutivas:
- Se resetea la Q-table a valores aleatorios pequeños.
- Se restaura ε al nivel inicial (0.3) para re-explorar.
- Esto evita que el agente quede atrapado en mínimos locales.

### 5.7 Función de Reward

```
reward_total = reward_extrínseco + reward_curiosidad
```

- **Reward extrínseco:** +1.0 por comer cuando hambriento, +0.5 por descansar, -0.5 por daño.
- **Reward de curiosidad:** Novedad del estado actual (0.0–1.0), decae con visitas repetidas.
- **Reward de supervivencia:** Bonus masivo (+5.0) por comer/descansar en estado crítico.

---

## 6. Inyección de Lenguaje Natural (Gemini API)

### 6.1 Arquitectura (`cognition/language/gemini_connector.py`)

El `CaregiverAgent` utiliza un conector asíncrono a la API de Gemini 1.5 Flash (Free Tier) para generar frases cortas contextuales.

**Flujo:**

```
Tick de simulación
    ↓
Caregiver ejecuta acción (ej. "give_food")
    ↓
20% de probabilidad: dispara petición a Gemini
    ↓
threading.Thread: petición HTTP POST asíncrona
    ↓
Gemini recibe prompt con contexto de la acción
    ↓
Respuesta: frase corta (≤4 palabras) en español
    ↓
Callback → CommunicationSystem.emit(SPEECH, text)
    ↓
BabyAgent recibe señal → la procesa como input lingüístico
```

### 6.2 Prompt Template

```
"Eres un cuidador hablándole a un bebé en una simulación. Contexto: 
{contexto}. Genera UNA frase corta (máximo 4 palabras) en español 
que dirías. Sin comillas ni explicaciones."
```

### 6.3 Fallback

Ante cualquier error (sin internet, rate limit, timeout), el conector retorna `"Toma, bebe"` como fallback seguro.

### 6.4 Integración con Sistemas de Lenguaje del Bebé

El bebé posee (`cognition/language/`):

| Módulo | Función |
|--------|---------|
| `Vocabulary` | Almacén de palabras conocidas con categorías |
| `GrammarEngine` | Generación de frases sujeto-verbo-objeto |
| `WordLearning` | Aprendizaje de nuevas palabras por exposición |
| `ProductionSystem` | Expresión de necesidades: "I want food", "I good" |
| `InstructionComprehension` | Comprensión de instrucciones simples |

El bebé aprende palabras cuando el cuidador las dice mientras realiza acciones (aprendizaje asociativo situado).

---

## 7. Integración de Sistemas: Ciclo Cognitivo Completo

```
1. PERCEPCIÓN
   Vision.perceive() → objetos en FOV + cambios
   Interoception.perceive() → hambre, fatiga, dolor, comodidad
   
2. MEMORIA DE TRABAJO
   WorkingMemory.update() → fusión percepción externa + interna
   WorkingMemory.get_attention_focus() → estado actual (7±2 items)
   
3. RECUPERACIÓN EPISÓDICA
   EpisodicMemory.retrieve_by_state(estado) → experiencias similares
   
4. CONSULTA SEMÁNTICA
   SemanticMemory.query(conceptos_activos) → relaciones y propiedades
   
5. DECISIÓN (Q-LEARNING)
   Estado = (distancia_comida, hambre, energía, peligro_cerca, ...)
   QLearning.choose_action(estado) → (índice, acción, es_exploración)
   CuriosityModule.calculate_novelty(estado) → bonus intrínseco
   
6. EJECUCIÓN
   agent.execute_action(acción, mundo) → (éxito, mensaje, reward)
   reward += novelty_bonus  # Curiosidad
   
7. APRENDIZAJE
   QLearning.learn(estado, acción, reward_total, estado_siguiente)
   QLearning.experience_replay(batch=32)  # Refuerzo periódico
   exploration_rate *= 0.9995  # Decaimiento
   
8. CONSOLIDACIÓN (cada 1000 ticks)
   EpisodicMemory.consolidate() → eventos importantes a semántica
   SemanticMemory.decay_activations() → olvido gradual
   
9. COMUNICACIÓN (Cuidador → Bebé, cada ~5 ticks)
   Caregiver: Gemini API → frase contextual (asíncrono)
   Bebé: WordLearning.try_learn(palabra_nueva, contexto)
```

---

## 8. Métricas de Rendimiento (2000 ticks, headless)

| Métrica | Valor |
|---------|-------|
| Supervivencia | 100% (hambre promedio 74, energía 91) |
| Q-learning success rate | >50% (post-exploration decay) |
| Uso de navegación | 435 veces |
| Exploración ε | 0.30 → 0.10 (decaimiento completo) |
| Tests | 100/100 pasando (7 suites) |

---

## 9. Limitaciones y Trabajo Futuro

- **Exploration decay fijo:** La tasa de decaimiento es constante; idealmente debería adaptarse al progreso del aprendizaje.
- **Semantic memory no persistente:** El grafo de conceptos no se serializa actualmente.
- **Gemini API key hardcodeada:** La API key está en el código fuente (`caregiver_agent.py:144`). Debe moverse a variable de entorno.
- **Ventana de consolidación fija:** 1000 ticks es arbitrario; podría ser dinámico según actividad cognitiva.
- **Sin transferencia de memoria episódica → semántica:** Actualmente la consolidación solo ocurre dentro de episódica.
