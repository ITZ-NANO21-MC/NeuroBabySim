# Diseño del Cerebro Cíclico V4 y la metaprogramación

> **Referencia histórica / diseño.** La Fase 5 está en curso; `.context/ROADMAP.md` y `.context/STATE.md` mandan sobre el estado de ejecución. Los planes de junio y agosto son la intención original, no un registro de lo ya implementado.

## Hipótesis `0 + 1 = 1 - 1`

`0` es el **potencial** (Q-table, grafo semántico, buffer episódico) y `1` es la **energía** (vector normalizado de hambre, fatiga, curiosidad, impulso social y activación por error). El ciclo se descompone en `0 → 0+1 → 1 → 1-1 → nuevo 0`. La decisión surge de `activation(action) = potential[action] · energy · weight`, con `potential_val = 0,7 · q_val + 0,3 · semantic_val`. La **disipación** reduce la energía según la acción (comer baja hambre, dormir baja fatiga) y actualiza el potencial por Q-learning con tasa modulada por `error_arousal`; la consolidación tipo "sueño" extrae conceptos y recorta el buffer a las últimas 20 experiencias.

La hipótesis experimental: un agente con esta estructura explícita muestra autonomía, aprendizaje más eficiente y emergencia de conductas emocionales/de conflicto frente a un control Q-learning estándar. Una validación exitosa apoyaría el principio de determinación (toda transformación requiere potencial **y** energía) y apuntaría a una **conciencia funcional** (autorreporte y gratificación retrasada), no fenomenal. Los propios documentos advierten que un simulador 2D no prueba que el ciclo sea la estructura del universo real.

## Arquitectura dual

El plan de junio proponía ejecutar V4 **en paralelo** a V3 sin romper lo existente: `agents/cyclic_baby_agent.py` hereda movimiento y visión pero vacía la decisión; `cognition/learning/cyclic_engine.py` aloja potencial y energía. El Mes 3 añadiría un selector de arquitectura para spawnear V3 o V4 por configuración.

El plan de agosto radicaliza la idea: el V4 no elige entre acciones fijas sino **qué programa ejecutar**. La metaprogramación no es una capa añadida sino el núcleo del agente; es el *cómo* del ciclo, no un camino separado. Hoy `.context/ROADMAP.md` lo refleja como **un solo agente** que usa la metaprogramación para implementar el ciclo.

## Plan V4 de tres meses (10 h/mes)

- **Mes 1 — Fundamentos:** T1.1 estructura base (agente spawnea quieto), T1.2 motor `0` y `1`, T1.3 ecuación de activación `0+1`, T1.4 disipación y aprendizaje `1-1`. Todas completadas según `.context/STATE.md`.
- **Mes 2 — NLP y NPC:** embeddings locales (`spacy` + `es_core_news_sm`), conexión del texto al estado interno («Ven» sube energía social, «Peligro» sube alerta) e input de chat en Pygame/dashboard.
- **Mes 3 — Laboratorio A/B:** selector de arquitectura, `run_evolution_benchmark.py` con V3 y V4 en el mismo mapa y comida limitada, y gráficas de potencial/energía en el dashboard.

## Metaprogramación (plan de agosto, septiembre 2026-febrero 2027)

- **Fase 0:** análisis y diseño de primitivas (catálogo en `primitivas-v4.md`).
- **Fase 1:** `cognition/action_composer.py` (`ActionComposer`), secuencias aleatorias de 2-5 primitivas y `execute_sequence(sequence)`.
- **Fase 2:** `cognition/cyclic_sequence_engine.py`: `compute_activation(sequence)` puntúa según potencial × energía (hambre alta favorece secuencias con `grab(food)`), `choose_action()` genera candidatas y `dissipate(sequence, outcome)` conserva las útiles.
- **Fase 3:** `mutate(sequence)` (cambia parámetros, añade/quita pasos), `crossover(seq1, seq2)` (fusiona mitades), incorporación al potencial y curiosidad que genera secuencias aleatorias.
- **Fase 4:** integración con flag `--agent-type v4-meta` y experimento de eficiencia.
- **Fase 5:** documentación de la arquitectura y demo.

## Validación prevista

Dos protocolos convergentes. El de junio: 10 simulaciones por condición, 5000 ticks sin intervención, métricas cada 100 ticks; variables dependientes = tiempo hasta satisfacer necesidades, diversidad de acciones, correlación entre autoinformes y estado interno, y gratificación retrasada (test del malvavisco). Escenario de conflicto: manzana lejana con hambre alta frente a cama cercana con fatiga moderada. El de agosto: eficiencia de recolección de comida en 1000 ticks, V3 vs V4, 10 repeticiones, gráficas y tabla comparativa.

La infraestructura ya existe (`ExperimentDesigner`, `ABTestRunner`, `DataCollector`, `ReportGenerator`; pruebas de Piaget, Bobo, Sally-Anne y malvavisco). El roadmap de Fase 4 añadió criterios como precisión de confianza > 70 %, Sally-Anne > 60 %, cumplimiento de instrucciones > 70 % y t-test con tamaño del efecto.

## Decisiones que siguen orientando la Fase 5

- **2D vs 3D:** Pygame 2D se mantiene como motor principal (rápido, reproducible, headless); Panda3D/PyBullet queda como módulo opcional para demos, con sincronía 2D↔3D. El Sprint 12 (3D) fue diferido.
- **NLP/NPC:** se priorizan embeddings locales ligeros sobre gramática SVO fija; el cuidador con SLM actúa como andamiaje, superando el *symbol grounding* al anclar palabras a variables físicas. La Fase 5 ya integró lenguaje híbrido con Gemini en `CaregiverAgent`.
- **Laboratorio A/B:** la arena V3 vs V4 y el dashboard con Potential/Energy en vivo son el puente entre investigación y presentación científica.

## Fuentes originales

- `doc/Sprint_junio/`: `ANALISIS_CICLO_01.md`, `PLAN_DE_IMPLEMENTACION_10H_MES.md`, `PLAN_IMPLEMENTACION_V4_CICLICO.md`, `RESUMEN_NUEVAS_IDEAS_DEL_PROYECTO_NEURO_BABY.md`, `ROADMAP_PHASE4.md`.
- `doc/Sprint_agosto/NeuroBaby_V4_con_Metaprogramación.md`.
- `doc/Sprints_abril/Plan_de_Implementación_fase_3.md` (base social sobre la que apoya V4).
