# ROADMAP.md — NeuroBabySim

> **Fuente Única de la Verdad de la ruta del proyecto.**
> Los archivos `.md` bajo `doc/` se conservan en el repositorio como **referencias históricas y locales** (detalle, análisis, planes de origen), pero **no definen la ruta del proyecto**. Ante cualquier discrepancia, manda este documento.

---

## Principio Unificador (Fase 5)

La hipótesis del ciclo `0 + 1 = 1 - 1` es el **qué** (la estructura de aprendizaje y transformación).
La metaprogramación es el **cómo** (el mecanismo que permite que el agente genere su propio comportamiento).

**No son dos aplicaciones aisladas ni dos caminos separados. No hay un agente "del ciclo" y otro "de la metaprogramación": hay UN solo agente que usa la metaprogramación para implementar el ciclo.** Se integran y se potencian mutuamente:

- El **ciclo** es el motor de decisión: la energía interna (`1`) y el conocimiento (`0`) determinan qué acción o secuencia elegir.
- La **metaprogramación** es el mecanismo de creación: cuando el repertorio no basta, el agente genera una nueva secuencia encadenando primitivas, el ciclo la evalúa, conserva las útiles y descarta las ineficientes, expandiendo su propio potencial (`0`).

| Componente del ciclo | En el ciclo (qué) | En la metaprogramación (cómo) |
| :--- | :--- | :--- |
| `0` — Potencial | Q-table + grafo semántico + episodios | Espacio de búsqueda de secuencias generables |
| `1` — Energía | Hambre, fatiga, curiosidad, urgencia social, error | La fuerza que impulsa a probar secuencias nuevas y evaluar su utilidad |
| `+` — Activación | `compute_activation`: selección de acción por potencial × energía | Generación de una nueva secuencia combinando primitivas |
| `=` — Manifestación | La acción ejecutada en el entorno | La secuencia completa se ejecuta en el entorno |
| `-` — Disipación | `dissipate`: actualizar conocimiento según el resultado | Evaluar la secuencia, guardar las útiles, descartar las ineficientes |
| `0'` — Nuevo potencial | Q-table y grafo actualizados | Nuevo repertorio de secuencias disponibles |

---

## Progreso General

| Fase | Estado | Descripción |
| :--- | :--- | :--- |
| Fase 1–2 | ✅ Completada | Base del mundo + agente reactivo + sistemas cognitivos centrales. |
| Fase 3 | ✅ Completada | Interacción social, desarrollo y evolución (multi-agente). |
| Fase 4 | ✅ Completada | Plataforma de investigación cognitiva (metacog, ToM, lenguaje, experimentos, escalabilidad). |
| Fase 5 | 🚧 En curso | Cerebro Cíclico V4 (`0+1=1-1`) con metaprogramación integrada — un solo agente. |
| Fase 6 | 🔭 Futura | SynAI: asistente sobre la misma arquitectura — el agente vive en su mundo 2D/3D y actúa en el sistema real solo a petición. |

---

## Fase 5 — Cerebro Cíclico V4 (EN CURSO)

**Hipótesis central:** `0 + 1 = 1 - 1` — el potencial (`0`) y la energía (`1`) se integran (`+`) en una acción que se manifiesta (`=`) y se disipa (`-`) en aprendizaje, renovando el potencial (`0'`). La cognición emerge de esta interacción, no de acciones predefinidas.

### Etapas (capas que se integran en el mismo agente)

1. **Motor Cíclico de acciones** *(cerrada, Mes 1)* — estructura matemática del ciclo a nivel de acción. Tareas 1.1–1.4 del plan V4 Cíclico.
2. **Metaprogramación (mecanismo del ciclo)** *(en curso)* — primitivas, composición de secuencias, evaluación cíclica de secuencias y consolidación en el potencial.
3. **Integración y validación experimental** *(cierre)* — autonomía, emergencia y arena comparativa V3 vs V4 del mismo agente.

### Checklist de la Fase 5

**Etapa 1 — Motor Cíclico de acciones (Mes 1)**
- [x] **Tarea 1.1 — Estructura Base** — `agents/cyclic_baby_agent.py` (clase `CyclicBabyAgent`), scaffolding y tests base.
- [x] **Tarea 1.2 — El Motor Cíclico `0` y `1`** — `cognition/learning/cyclic_engine.py` (clase `CyclicEngine`: `total_energy`, `potential`, energía del agente), suite `tests/test_cyclic_engine.py`, integración en `main_v3.py`.
- [x] **Tarea 1.3 — Ecuación de Activación `0+1`** — `compute_activation` (potencial × energía) en `agents/cyclic_baby_agent.py`.
- [x] **Tarea 1.4 — Disipación y Aprendizaje `1-1`** — `dissipate` (reducir energía tras comer/dormir, actualizar potencial) en `agents/cyclic_baby_agent.py`.
- [x] **Etapa Puente (ciclo vivo)** — `execute_action` + `run_tick` encienden el ciclo `0+1=1-1` en vivo (`agents/cyclic_baby_agent.py`), comprobado headless 1000 ticks vs línea base V3 (`test_scripts/test_cycle_headless.py`), suite cíclica 33/33.

**Etapa 2 — Metaprogramación (mecanismo del ciclo)**
- [ ] **Primitivas** — catálogo de acciones atómicas (`doc/primitivas.md`).
- [ ] **Motor de composición de secuencias** — generar secuencias candidatas encadenando primitivas.
- [ ] **Evaluación cíclica de secuencias** — el ciclo puntúa, conserva y descarta secuencias.

**Etapa 3 — Integración y validación experimental**
- [ ] **Integración** — acción y secuencia bajo el mismo `CyclicBabyAgent`.
- [ ] **Validación** — autonomía (supervivencia sin reset), emergencia de comportamientos no programados, y arena comparativa V3 vs V4 (línea base en `doc/linea_base_v3.md`).

### Dependencias
- Línea base V3 registrada (referencia de comparación). ✅
- Scaffolding V4 creado. ✅
- Motor Cíclico (Tarea 1.2) implementado, probado (7/7) e integrado en `main_v3.py`. ✅
- Etapa 1 — Motor Cíclico de acciones completa: activación `0+1` (Tarea 1.3), disipación y aprendizaje `1-1` (Tarea 1.4) implementados y probados en verde (suite completa: 254 tests, 0 fallos). ✅
- Etapa Puente (ciclo vivo) completada: ciclo `0+1=1-1` corriendo en vivo (`execute_action` + `run_tick`), headless 1000 ticks vs V3 (suite completa: 265 tests, 0 fallos). ✅

---

## Fase 6 (FUTURA) — SynAI: asistente sobre la misma arquitectura

> **Solo se aborda tras completar la Fase 5.** Reutiliza la arquitectura del Cerebro Cíclico sin reescribirla: el **ciclo es el qué** (motor de decisión), la **metaprogramación es el cómo** (generación de comportamiento), y el **LLM es solo la interfaz de lenguaje**. Un único agente vive en su mundo (2D hoy, 3D mañana) y actúa sobre el sistema real del usuario únicamente cuando este lo pide.

**Regla de oro:** el LLM traduce comandos del usuario a JSON (interfaz), **nunca decide**. Si decidiera, invalida la hipótesis del ciclo (el motor de decisión debe seguir siendo `0+1=1-1`).

### Dualidad interior / exterior (un solo agente)

| Fase | Dónde | Qué hace | Señal de recompensa |
| :--- | :--- | :--- | :--- |
| **Interior** | En su mundo 2D/3D | Ensaña, consolida, explora, se expresa — el mundo es su *casa*, nunca toca el sistema real del usuario | Intrínseca (curiosidad, utilidad de supervivencia) |
| **Exterior** | Mientras ejecuta una petición del usuario | Actúa en el sistema real del usuario | `OutcomeProvider` (C1/C2/C3, ver abajo) |

### Modelo de presencia del agente

Durante una tarea del usuario, el agente **no desaparece**: se queda **inmóvil con un estado visual de "trabajando"** (indicador de actividad y progreso). Esto preserva la continuidad de su mapa mental y da feedback al usuario. Se modela en dos niveles desacoplados:

1. **Presencia del agente** (independiente del render 2D/3D): modos `IDLE_2D` (explora/ensaya), `WORKING_DIGITAL` (tarea externa), `REORIENT` (retoma su rutina al terminar). Es un enum de estado (extiende `AgentState`).
2. **Presentación visual** (sustituible): en Pygame se verá translúcido/halo; en 3D (futuro, Godot/Panda3D) una proyección holográfica — misma semántica, otro render. **Migrar a 3D es cambiar solo esta capa.**

### Mundo ejecutable (estilo Minecraft)

El mundo deja de ser solo espejo/tablero de ensayo: el agente puede **construir, ordenar y expresarse físicamente** en él (refugios, almacenes, hitos de navegación, marcado de territorio, decoración según estado emocional). Cada artefacto es **memoria externalizada y medible**: el ciclo evalúa su utilidad (`=` y `-`), no solo su novedad.

- Se expresa con **primitivas de construcción** (`place_object`, `build_block`, `move_object`, etc.) — el mismo formato del catálogo de la Etapa 2, sin lógica nueva en el ciclo.
- Límite honesto: *nunca* altera el sistema real del usuario; es el espacio personal de práctica y expresión del agente.
- **Diferenciación científica:** "agente que explora/construye en un mundo tipo Minecraft con LLM" ya existe (Voyager, MineDojo, MineRL). La novedad de SynAI NO es el Minecraft-ness: es el **motor cíclico sin recompensa externa + metaprogramación con evaluación interna** en el mundo (validación de la Fase 5).

### Fase exterior: el problema de la recompensa digital (OutcomeProvider)

El dominio digital no tiene señal natural de recompensa como el mundo físico (hambre, energía). Se resuelve con un protocolo `OutcomeProvider` de **tres canales de recompensa externa**:

- **C1 — Heurísticas deterministas:** reglas verificables y automáticas (resultado esperado vs. obtenido, invariantes del sistema).
- **C2 — Confirmación explícita del usuario:** el usuario marca éxito/fracaso (la recompensa más fuerte).
- **C3 — Feedback implícito + curiosidad intrínseca:** el agente persiste en aprender sin señal externa inmediata.

Acompañantes:

- **Cuerpo digital:** catálogo de primitivas digitales (leer/escribir/crear/modificar archivos, llamar APIs, etc.) — el "motor" de la fase exterior.
- **Escalado:** apoyarse en grafo semántico + memoria episódica + embeddings, **no** en Q-table tabular cruda (no escala al dominio digital abierto).
- **LLM-como-proponedor en metaprogramación:** propone secuencias candidatas de primitivas; la evaluación final y la decisión quedan **siempre en el ciclo**.

### Primeros hitos sugeridos (cuando llegue el momento)
1. Piloto de recompensa externa: un entorno digital mínimo con `OutcomeProvider` C1/C2.
2. Fase interior mínima viable: **ensayo de secuencias en sandbox + consolidación ("sueño")** — la joya de la fase interior.
3. Mundo ejecutable en 3D (Godot/Panda3D) y catálogo de primitivas de construcción.

---

## Fases Completadas

### Fase 4 — Sistema Cognitivo Completo + Plataforma de Investigación (✅)
- **Sistemas:** memoria (episódica, semántica, trabajo), percepción (Visión FOV, Interocepción), aprendizaje (Q-learning, Curiosidad), social (SocialSensor, ImitationLearner, EmotionalEngine, DevelopmentalStages, CommunicationSystem), metacognición, Teoría de la Mente, lenguaje (Vocabulary, Grammar, WordLearning, Production), motor (Pathfinding).
- **Framework experimental:** ExperimentDesigner, DataCollector, ABTestRunner, ReportGenerator, pruebas psicológicas (Piaget, Bandura, Sally-Anne, Malvavisco).
- **Escalabilidad:** HeadlessSimulator, ParallelSimulationRunner (universos independientes), pathfinding A*.

### Fase 3 — Interacción Social y Desarrollo (✅)
- Multi-agente (cuidador, par, extraño), población gestionada, etapas de Piaget, contagio emocional, imitación.

### Fase 1–2 — Base (✅)
- Mundo 2D con objetos y día/noche, agente reactivo con memoria, percepción, Q-learning y curiosidad.

---

## Referencias Documentales (históricas / locales — NO definen la ruta)

| Archivo | Contenido |
| :--- | :--- |
| `doc/Sprint_junio/PLAN_IMPLEMENTACION_V4_CICLICO.md` | Detalle de tareas de la Etapa 1 (Mes 1). |
| `doc/Sprint_agosto/NeuroBaby_V4_con_Metaprogramación.md` | Detalle de la Etapa 2 (metaprogramación como mecanismo del ciclo). |
| `doc/Sprint_junio/ROADMAP_PHASE4.md` | Sprints 7–13 de la Fase 4 (cerrada). |
| `doc/Sprint_junio/PLAN_DE_IMPLEMENTACION_10H_MES.md` | Cierre F4 + planificación mensual histórica. |
| `doc/Sprint_junio/PLAN_PULIR_ANALIZAR_COMUNICAR.md` | Robustez/logging históricos. |
| `doc/Sprint_junio/ANALISIS_CICLO_01.md` | Diseño experimental del ciclo `0+1=1-1`. |
| `doc/primitivas.md` | Catálogo de primitivas físicas (insumo de la Etapa 2). |
| `doc/linea_base_v3.md` | Línea base de comparación V3. |